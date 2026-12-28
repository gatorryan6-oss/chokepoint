/* Chokepoint — map + shock console interactivity. Deliberately thin: the
   SVG layers are rendered by the server (the same Jinja macros in every
   state), and every number shown here already exists in a view model the
   server computed. This script formats, swaps layers, and keeps the list
   of modifications the user is building; it computes nothing. */
"use strict";

const BASE = window.CHOKEPOINT;          // the baseline view model
const svg = document.getElementById("map");
const tooltip = document.getElementById("tooltip");
const panelEmpty = document.getElementById("panel-empty");
const panelReport = document.getElementById("panel-report");
const panelContent = document.getElementById("panel-content");
const panelTabs = document.getElementById("panel-tabs");
const statusEl = document.getElementById("console-status");

const LAYER_IDS = ["arcs", "delta-arcs", "ghost-arcs", "chokepoints", "nodes"];
const BASE_SVG = {};                      // the baseline layers, kept to restore
LAYER_IDS.forEach(id => { BASE_SVG[id] = document.getElementById(id).innerHTML; });
/* the same layers keyed the way the server names them, so one
   applyLayers() can take a set from anywhere: the page, /api/shock, or a
   month */
const BASE_LAYERS = {
  arcs: BASE_SVG["arcs"], delta_arcs: BASE_SVG["delta-arcs"],
  ghost_arcs: BASE_SVG["ghost-arcs"],
  chokepoints: BASE_SVG["chokepoints"], nodes: BASE_SVG["nodes"],
};
/* M27: the baseline's per-month layer sets, server-rendered like every
   other state of this map. `stationary` worlds ship ONE set (the
   undisturbed world is twelve identical months, measured not assumed), so
   every lookup clamps rather than indexing blindly. */
const BASE_MONTHS = window.CHOKEPOINT_MONTHS || null;

const state = {
  mods: [],          // the scenario being built, as engine-format modifications
  shocked: null,     // the last /api/shock response ({vm, svg, solve_ms})
  mode: "baseline",  // baseline | shocked | delta
  month: null,       // null = the whole year; 1..T = one month
  announced: null,   /* M37: when the world learns the scenario's truth.
     null = perfect foresight; 2..T = the surprise mode. POSTed with the
     modification list; the server does everything, this only selects. */
  believedEnd: null, /* M68: the month the world BELIEVES the shocks
     end. null = it knows. POSTed like `announced` (and composes with
     it); the server runs solve_duration_surprise and the stamp shows
     ITS words (vm.believed.stamp). */
  risk: null,        /* M75: the planner's risk preference, riding only
     with a contemplated fear; the stamp line follows vm.risk. */
  contemplate: null, /* M41: the hedge mode. null = the shocks are real;
     {probability, branch_month} = they are a FEARED future the world
     plans against. POSTed like `announced`; the server runs
     solve_hedged and the badge follows ITS answer (vm.contemplated). */
  rolling: null,     /* M49: the rolling mode. null = fear once or not at
     all; {hazard} = the shocks are dreaded EVERY month and the world
     re-decides monthly. POSTed like the other two; the badge follows
     the server's answer (vm.rolled). ~29 s a solve — the slowest mode
     by a wide margin, which is why the status line warns first. */
  sel: null,         // {kind, id} of the open panel, so a month change redraws it
};

/* Redraw whatever panel is open. A scrub changes the numbers on it, and a
   panel left showing another month while the map shows this one is the
   worst thing a scrubber can do. */
function reselect() {
  const s = state.sel;
  if (!s) { clearSelection(); return; }
  if (s.kind === "node") selectNode(s.id);
  else selectChokepoint(s.id);
}

/* ---------------- helpers ---------------- */

function esc(s) {
  return String(s).replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[ch]));
}

function fmt(x, dp) {
  if (x === null || x === undefined) return "—";
  const s = Number(x).toLocaleString("en-US", {
    minimumFractionDigits: dp === undefined ? 0 : dp,
    maximumFractionDigits: dp === undefined ? 1 : dp
  });
  return /^-0(\.0+)?$/.test(s) ? s.slice(1) : s;   /* no "minus nothing" */
}

/* M94.5: a price that is a range, both ends as the server sent them */
function fmtRange(r, dp) {
  return `${fmt(r[0], dp)} to ${fmt(r[1], dp)}`;
}

function signed(x, dp) {
  const s = fmt(x, dp);
  return x > 0 ? "+" + s : s;
}

function viaText(via, mode) {
  if (mode === "pipeline") return "by pipeline";
  /* M13: an overland lane is rail, road or pipe across a land border. It
     used to say "direct", which reads as a clear sail and is how a railway
     came to be carrying LNG. */
  if (mode === "overland") return "overland";
  return via && via.length ? "via " + via.join(", ") : "direct";
}

function cur() {
  /* the view model the map is currently showing */
  return (state.mode === "baseline" || !state.shocked)
    ? BASE : state.shocked.vm;
}

/* M27. The month's own record, or null when the map is showing the year.
   Clamped the same way the layer sets are, because a stationary world
   ships one month's data for all twelve. */
function curMonth() {
  if (state.month == null) return null;
  const mv = cur().months;
  if (!mv || !mv.months || !mv.months.length) return null;
  return mv.months[Math.min(state.month - 1, mv.months.length - 1)];
}

/* Tooltips index these by the `data-i` the SVG macro wrote, so they MUST
   come from the same array the drawn layer was rendered from — the month's
   when a month is drawn, the year's otherwise. Getting this wrong would
   label an arc with another arc's numbers. */
function curArcs() {
  const m = curMonth();
  return (m && m.arcs) || cur().arcs;
}

function curDeltaArcs() {
  const m = curMonth();
  return (m && m.delta_arcs) || cur().delta_arcs;
}

function setStatus(msg, isError) {
  statusEl.textContent = msg || "";
  statusEl.classList.toggle("err", !!isError);
}

/* ---------------- commodity filter ---------------- */

document.getElementById("filters").addEventListener("click", e => {
  const btn = e.target.closest("button");
  if (!btn) return;
  svg.dataset.filter = btn.dataset.commodity;
  document.querySelectorAll("#filters button")
    .forEach(b => b.classList.toggle("active", b === btn));
});

/* ---------------- tooltips (flow arcs and delta arcs) ---------------- */

svg.addEventListener("mousemove", e => {
  const el = e.target.closest(".arc");
  if (!el) { tooltip.hidden = true; return; }
  const vm = cur();
  let html;
  if (el.classList.contains("darc")) {
    const a = curDeltaArcs()[Number(el.dataset.i)];
    html =
      `<div class="t-head">${esc(a.from_name)} → ${esc(a.to_name)}</div>` +
      `<div>${esc(a.commodity_label)}: ${fmt(a.before)} → ` +
      `<strong>${fmt(a.after)} Mt/yr</strong> (${signed(a.delta)})</div>` +
      `<div class="t-dim">${esc(a.kind)} · ${esc(viaText(a.via))} · ` +
      `freight ${signed(a.freight_delta)}</div>`;
  } else {
    const a = curArcs()[Number(el.dataset.i)];
    const changed = a.kind && a.kind !== "unchanged"
      ? ` · ${esc(a.kind)}, was ${fmt(a.before)}` : "";
    html =
      `<div class="t-head">${esc(a.from_name)} → ${esc(a.to_name)}</div>` +
      `<div>${esc(a.commodity_label)}: <strong>${fmt(a.volume)} Mt/yr</strong></div>` +
      `<div class="t-dim">${esc(viaText(a.via, a.mode))} · ` +
      `freight ${fmt(a.freight)}${changed}</div>`;
  }
  tooltip.innerHTML = html;
  tooltip.hidden = false;
  const wrap = document.getElementById("mapwrap").getBoundingClientRect();
  let x = e.clientX - wrap.left + 14, y = e.clientY - wrap.top + 14;
  if (x + 290 > wrap.width) x -= 310;
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
});
svg.addEventListener("mouseleave", () => { tooltip.hidden = true; });

/* ---------------- panel plumbing ---------------- */

function showPanel(which) {
  panelEmpty.hidden = which !== "empty";
  panelReport.hidden = which !== "report";
  panelContent.hidden = which !== "content";
  panelTabs.hidden = !state.shocked;
  document.getElementById("tab-report").classList
    .toggle("active", which === "report");
  const detail = document.getElementById("tab-detail");
  detail.classList.toggle("active", which === "content");
  if (which === "content") detail.disabled = false;
}

function clearSelection() {
  state.sel = null;
  document.querySelectorAll(".node.sel, .cp.sel")
    .forEach(el => el.classList.remove("sel"));
  document.querySelectorAll(".arc.hl")
    .forEach(el => el.classList.remove("hl"));
  showPanel(state.shocked ? "report" : "empty");
}

document.getElementById("tab-report").addEventListener("click", () => {
  document.querySelectorAll(".node.sel, .cp.sel")
    .forEach(el => el.classList.remove("sel"));
  showPanel("report");
});
document.getElementById("tab-detail").addEventListener("click", () => {
  if (!panelContent.innerHTML) return;
  showPanel("content");
});

function highlightArcs(predicate) {
  const arcs = curArcs();
  document.querySelectorAll("#arcs .arc").forEach(el => {
    const a = arcs[Number(el.dataset.i)];
    el.classList.toggle("hl", !!a && predicate(a));
  });
}

svg.addEventListener("click", e => {
  const node = e.target.closest(".node");
  const cp = e.target.closest(".cp");
  if (node) { selectNode(node.dataset.id); return; }
  if (cp) { selectChokepoint(cp.dataset.id); return; }
  clearSelection();
});

function markSelected(selector, id) {
  document.querySelectorAll(".node.sel, .cp.sel")
    .forEach(el => el.classList.remove("sel"));
  const el = document.querySelector(`${selector}[data-id="${id}"]`);
  if (el) el.classList.add("sel");
}

function backlinkHtml() {
  return `<p><button class="backlink" id="back">← back</button></p>`;
}

function wireBack() {
  document.getElementById("back").addEventListener("click", clearSelection);
}

/* ---------------- node panel: a region's balance sheet ---------------- */

function priceHtml(c, label) {
  const p = c.price;
  if (!p || !p.determinate) {
    return `<div class="explainer">No local demand for
      ${esc(label.toLowerCase())}, so &ldquo;one more tonne here&rdquo; has
      no determinate price — the dual is a range, and showing a point in it
      would be fiction.</div>`;
  }
  const ch = c.change;
  let now = `${fmt(p.price, 2)} / t`;
  if (p.range) {
    now = `${fmtRange(p.range, 2)} / t`;
    if (ch && ch.comparable) {
      now = `<span class="before-after">${fmt(ch.price_before, 2)} →<br>${now}</span>`;
    }
  } else if (ch && ch.comparable && Math.abs(ch.price_delta) > 0.005) {
    const cls = ch.price_delta > 0 ? "delta-up" : "delta-down";
    now = `<span class="before-after">${fmt(ch.price_before, 2)} →
      ${fmt(p.price, 2)} / t
      <span class="${cls}">(${signed(ch.price_delta, 2)})</span></span>`;
  }
  let breakdown = "";
  if (!p.range && Math.abs(p.shortage_bound_dual) > 1e-9) {
    breakdown = `<div class="kv"><span class="k">…the sum of two duals</span>
      <span class="v">${fmt(p.dual, 2)} + ${fmt(p.shortage_bound_dual, 2)}</span></div>`;
  }
  /* M21: with tranched demand a cut-off node prices at what its own
     buyers would have paid, not at one flat penalty — so the pill states
     the condition and lets the price speak. */
  const cut = p.cut_off
    ? ` <span class="pill bad">cut off — nothing arrives</span>` : "";
  return `<div class="kv price-line"><span class="k">${
    c.price_label ? `price, ${esc(c.price_label)}` : "price proxy"}</span>
    <span class="v">${now}${cut}</span></div>` + breakdown;
}

/* ---- M27: the clock, on a node panel ---------------------------------
   Twelve figures, numbers only. The Phase 5 spec is explicit that no new
   chart machinery arrives while the visual redesign stays deferred, and
   the full curve stays queryable in `period_prices`. Every number here was
   computed in mapview.py; this formats and highlights. */

function monthStripHtml(cells, label, note) {
  if (!cells || !cells.length) return "";
  const tds = cells.map(c => {
    const sel = c.month === state.month ? " sel" : "";
    return `<td class="m${sel}" title="month ${c.month}">${c.text}</td>`;
  }).join("");
  const heads = cells.map(c =>
    `<th class="m${c.month === state.month ? " sel" : ""}">${c.month}</th>`
  ).join("");
  return `<div class="strip-label">${esc(label)}</div>
    <table class="strip"><tr>${heads}</tr><tr>${tds}</tr></table>` +
    (note ? `<div class="strip-note">${esc(note)}</div>` : "");
}

function priceStripHtml(c) {
  if (!c.price_strip || !c.price_strip.length) return "";
  return monthStripHtml(
    c.price_strip.map(p => ({
      month: p.month,
      text: !p.determinate ? "—" : !p.range ? fmt(p.price, 0)
        : `${fmt(p.range[0], 0)}<br>${fmt(p.range[1], 0)}`,
    })), c.price_strip.some(p => p.range)
      ? "price by month, / t (two figures: lowest, highest)"
      : "price by month, / t", c.price_note);
}

function storeHtml(c) {
  if (!c.stores || !c.stores.length) return "";
  let html = "";
  for (const st of c.stores) {
    const head = `<div class="kv"><span class="k">store &ldquo;${esc(st.store)}&rdquo;</span>
      <span class="v">${fmt(st.opening, 1)} Mt opening, ${fmt(st.capacity, 1)} Mt capacity
      ${st.headroom > 0.005 ? `(${fmt(st.headroom, 1)} Mt of room to build)`
        : "(full — no room to build)"}</span></div>`;
    const row = st.per_month.find(r => r.month === state.month);
    let now = "";
    if (row) {
      const moved = row.draw > 0.005
        ? `<span class="bad">drew ${fmt(row.draw, 2)} Mt</span>`
        : (row.fill > 0.005 ? `filled ${fmt(row.fill, 2)} Mt` : "flat");
      now = `<div class="kv"><span class="k">&nbsp;&nbsp;${monthLabel(row.month)}</span>
        <span class="v">${fmt(row.opening, 1)} → ${fmt(row.closing, 1)} Mt · ${moved}
        ${row.months_of_cover === null ? ""
          : `· <strong>${fmt(row.months_of_cover, 1)}</strong> months of cover`}</span></div>`;
    }
    /* M55: the mandate, revealed as sent — level, source, whether it
       BINDS this month, and the ATTRIBUTED shadow price where it does
       (the server applies the M51 attribution rule; a null price means
       this solve did not extract floor duals, and the panel says
       nothing rather than inventing a number). */
    let mandate = "";
    if (st.obligation) {
      const om = st.obligation.binds_by_month.find(
        r => r.month === state.month);
      const bindsNow = om && om.binds;
      const sp = om && om.shadow_price !== null && bindsNow
        ? ` · shadow price <strong>${fmt(om.shadow_price, 2)}</strong>/t (dual)`
        : "";
      mandate = `<div class="kv"><span class="k">&nbsp;&nbsp;mandate</span>
        <span class="v">${fmt(st.obligation.days, 0)} days of
        ${esc(st.obligation.basis.replace("_", " "))} =
        ${fmt(st.obligation.level, 2)} Mt${st.obligation.home_use === null ? ""
          : `, counted on ${fmt(st.obligation.home_use, 1)} Mt a year of fuel used at home`}
        · ${esc(st.obligation.src)} · data
        ${om ? (bindsNow ? `· <strong>BINDS this month</strong>${sp}`
                         : "· slack this month") : ""}</span></div>`;
    }
    html += head + mandate + now + monthStripHtml(
      st.per_month.map(r => ({month: r.month, text: fmt(r.closing, 0)})),
      "stock by month, Mt held") +
      monthStripHtml(
        st.per_month.map(r => ({
          month: r.month,
          text: r.months_of_cover === null ? "—" : fmt(r.months_of_cover, 1),
        })), "months of cover");
  }
  return html;
}

function routesTable(rows, dirWord) {
  if (!rows.length) return "";
  const tr = rows.map(r =>
    `<tr><td>${dirWord} ${esc(r.other_name)}</td>
     <td class="via">${esc(viaText(r.via, r.mode))}</td>
     <td class="num">${fmt(r.volume)}</td></tr>`).join("");
  return `<table>${tr}</table>`;
}

function selectNode(id) {
  const d = cur().panel[id];
  if (!d) return;
  state.sel = {kind: "node", id};
  markSelected(".node", id);
  highlightArcs(a => a.from === id || a.to === id);

  let html = `<h2>${esc(d.name)}</h2>`;
  let showedDualNote = false, showedRangeNote = false;
  let showedTrancheNote = false;
  let showedStoreNote = false;

  for (const [cid, c] of Object.entries(d.commodities)) {
    const active = c.production_capacity > 0 || c.consumption > 0 ||
                   c.imports.length || c.exports.length;
    if (!active) continue;

    html += `<h3><i class="swatch c-${cid}"></i>${esc(c.label)}</h3>`;
    html += `<div class="kv"><span class="k">produces</span>
      <span class="v">${fmt(c.production_used)} of ${fmt(c.production_capacity)} Mt capacity</span></div>`;
    html += `<div class="kv"><span class="k">consumes</span>
      <span class="v">${fmt(c.consumption)} Mt</span></div>`;
    if (c.shortage > 0 || (c.change && c.change.shortage_before > 0)) {
      const was = c.change && c.change.shortage_before > 0
        ? ` (was ${fmt(c.change.shortage_before)})` : "";
      html += `<div class="kv"><span class="k">goes short</span>
        <span class="v bad">${fmt(c.shortage)} Mt${was}</span></div>`;
      /* M21: who inside this nation goes without — the demand's value
         structure, computed by the engine; this only formats it. */
      if (c.tranches && c.tranches.length > 1) {
        showedTrancheNote = true;
        for (const t of c.tranches) {
          const state = t.unmet > 0
            ? `<span class="bad">unmet ${fmt(t.unmet)} of ${fmt(t.demand)} Mt</span>`
            : `served in full (${fmt(t.demand)} Mt)`;
          /* M77: a value the record BRACKETS shows its band beside it —
             the band is on the dataset leaf, the view model copies it,
             this only formats it */
          const band = t.band
            ? ` <span class="band" title="the sourced band this value was argued inside (${esc(t.band.floor_src || "")}): ${fmt(t.band.floor, 0)}–${fmt(t.band.ceiling, 0)}/t">[${fmt(t.band.floor, 0)}–${fmt(t.band.ceiling, 0)}]</span>`
            : "";
          html += `<div class="kv tranche-row"><span class="k">&nbsp;&nbsp;↳ ${esc(t.tranche)}
            <em>(worth ${fmt(t.value, 0)}/t${band})</em></span>
            <span class="v">${state}</span></div>`;
        }
      }
    }
    if (c.consumption > 0 && c.price && c.price.determinate) showedDualNote = true;
    if ((c.price && c.price.range) || (c.price_strip || []).some(p => p.range)) {
      showedRangeNote = true;
    }
    html += priceHtml(c, c.label);
    html += priceStripHtml(c);
    html += storeHtml(c);
    if (c.stores && c.stores.length) showedStoreNote = true;
    html += routesTable(c.imports, "from");
    html += routesTable(c.exports, "to");
  }

  if (showedTrancheNote) {
    html += `<p class="explainer">${esc(cur().explainers.tranche)}</p>`;
  }
  if (showedRangeNote) {
    html += `<p class="explainer">${esc(cur().explainers.range)}</p>`;
  }
  if (showedDualNote) {
    html += `<p class="explainer">${esc(cur().explainers.dual)}</p>`;
  }
  if (showedStoreNote) {
    html += `<p class="explainer">${esc(cur().explainers.store)}</p>`;
  }
  if (cur().periods > 1) {
    html += `<p class="explainer">${esc(cur().explainers.foresight)}</p>`;
  }
  html += backlinkHtml();
  panelContent.innerHTML = html;
  showPanel("content");
  wireBack();
}

/* ------------- chokepoint panel: the squeeze, itemised ------------- */

function selectChokepoint(id) {
  const vm = cur();
  const d = vm.chokepoint_panel[id];
  if (!d) return;
  state.sel = {kind: "cp", id};
  markSelected(".cp", id);
  highlightArcs(a => a.via.includes(d.name));

  const ch = d.change;
  let html = `<h2>${esc(d.name)}</h2>`;
  if (ch && ch.closed) {
    html += `<div class="verdict fail">CLOSED by this scenario —
      carried ${fmt(ch.used_before)} Mt/yr before</div>`;
    if (ch.reopen_saving > 0) {
      html += `<div class="kv"><span class="k">reopening it for one tonne
        would save</span><span class="v">${fmt(ch.reopen_saving, 2)}</span></div>
        <p class="explainer">That number is the dual on its (now zero)
        capacity — the same arithmetic as a congestion rent.</p>`;
    }
  }
  const thr = `${fmt(d.used)} of ${fmt(d.capacity)} Mt/yr
    (${fmt(d.utilization * 100)}%)`;
  const was = ch && !ch.closed && Math.abs(ch.used_before - d.used) > 0.05
    ? ` <span class="via">(was ${fmt(ch.used_before)})</span>` : "";
  html += `<div class="kv"><span class="k">throughput</span>
    <span class="v">${thr}${was}</span></div>`;
  html += `<div class="kv"><span class="k">congestion rent</span>
    <span class="v${d.congestion_rent > 0 ? " bad" : ""}">${fmt(d.congestion_rent, 2)} / t</span></div>`;
  html += `<p class="explainer">${esc(vm.explainers.rent)}</p>`;

  /* M15: a contested strait, and what a tonne actually pays to cross it.
     The two columns are different KINDS of number — the rent is the
     solver's dual (scarcity, discovered) and the premium is curated data
     (fear, supplied) — so they are shown side by side and added, never
     merged into one figure. Every value here is computed in mapview.py. */
  if (d.contested) {
    html += `<div class="verdict warn">CONTESTED at severity
      ${fmt(d.contested_severity, 2)} — the water is open and it costs</div>`;
    const rows = d.cost_of_passage.map(r =>
      `<tr><td>${esc(r.commodity_label)}</td>
       <td class="num">${fmt(r.rent, 2)}</td>
       <td class="num">${fmt(r.premium, 2)}</td>
       <td class="num">${fmt(r.total, 2)}</td></tr>`).join("");
    html += `<h3>the cost of passage, per tonne</h3>
      <table><tr><th></th><th class="num">rent<br><span class="via">scarcity
      · a dual</span></th><th class="num">war risk<br><span class="via">fear
      · data</span></th><th class="num">total</th></tr>${rows}</table>`;
    html += `<p class="explainer">${esc(vm.explainers.premium)}</p>`;
    html += `<p class="explainer">${esc(d.contest_note)}</p>`;
  }

  /* The ceiling, taken apart into the two halves it is made of (M8). Every
     number below exists in mapview.py first — this formats and reveals. */
  const ceilingKey = d.ceiling_is_scenario_modified
    ? "ceiling before this scenario" : "ceiling";
  html += `<div class="kv"><span class="k">${ceilingKey}</span>
    <span class="v">${d.share_is_structural
      ? `${fmt(d.capacity_real)} Mt/yr`
      : `${fmt(d.capacity_real)} × ${fmt(d.modelled_share_pct)}%
         = ${fmt(d.capacity_unshocked)} Mt/yr`}</span></div>`;
  html += `<div class="kv"><span class="k">kind of ceiling</span>
    <span class="v${d.capacity_basis === "observed_peak" ? " caveat" : ""}">${esc(d.capacity_basis_label)}</span></div>`;
  html += `<p class="explainer">${d.share_is_structural
    ? `No all-cargo capacity figure has been found for this passage, so its
       ceiling is already a crude/LNG/grain figure and no share is taken
       from it.`
    : esc(vm.explainers.ceiling)}</p>`;
  html += `<p class="explainer">${esc(d.capacity_basis_note)}</p>`;
  if (d.note) html += `<p class="explainer">${esc(d.note)}</p>`;

  /* M27: how full this strait ran in each month. Utilization is a RATIO,
     so it is the one figure on a scrubbed panel that needs no annualizing
     — used and capacity are both per-month and the ratio is the same
     number either way. */
  if (d.utilization_by_month && d.utilization_by_month.length) {
    const row = d.utilization_by_month.find(u => u.month === state.month);
    if (row) {
      html += `<div class="kv"><span class="k">${monthLabel(row.month)}</span>
        <span class="v">${fmt(row.pct, 1)}% full ·
        ${fmt(row.used)} of ${fmt(row.capacity)} Mt/yr
        ${row.congestion_rent > 1e-9
          ? `· rent ${fmt(row.congestion_rent, 2)} / t` : ""}</span></div>`;
    }
    html += monthStripHtml(
      d.utilization_by_month.map(u => ({month: u.month,
                                        text: fmt(u.pct, 0) + "%"})),
      "how full, by month");
  }

  if (d.lanes.length) {
    html += `<h3>what squeezes through</h3>`;
    const tr = d.lanes.map(l =>
      `<tr><td>${esc(l.from_name)} → ${esc(l.to_name)}</td>
       <td class="via">${esc(l.commodity_label)}</td>
       <td class="num">${fmt(l.volume)}</td></tr>`).join("");
    html += `<table>${tr}</table>`;
  }
  if (vm.periods > 1) {
    html += `<p class="explainer">${esc(vm.explainers.foresight)}</p>`;
  }
  html += backlinkHtml();
  panelContent.innerHTML = html;
  showPanel("content");
  wireBack();
}

/* ==================================================================== */
/*  THE SHOCK CONSOLE                                                    */
/* ==================================================================== */

const cpNames = {};
BASE.chokepoints.forEach(cp => { cpNames[cp.id] = cp.label; });
const nodeNames = {};
BASE.nodes.forEach(n => { nodeNames[n.id] = n.name; });

function modLabelBare(m) {
  /* a short human label for one modification chip (display only) */
  const pc = m.factor === undefined ? "" : ` ×${m.factor}`;
  switch (m.op) {
    case "close_chokepoint": return `close ${cpNames[m.chokepoint] || m.chokepoint}`;
    case "close_edge": {
      /* M94: a lane shut to ONE cargo must say which, or the chip claims
         the oil stopped too. */
      const [from, to] = String(m.edge).split("__");
      const what = !m.commodity || m.commodity === "all" || m.commodity === "*"
        ? "" : ` to ${m.commodity.replace("_", " ")}`;
      return `close ${nodeNames[from] || from} – ${nodeNames[to] || to}${what}`;
    }
    case "close_node": return `blockade ${nodeNames[m.node] || m.node}`;
    case "scale_capacity":
      return `${cpNames[m.chokepoint] || m.chokepoint || m.edge} capacity${pc}`;
    case "scale_production":
      return `${nodeNames[m.node] || m.node} ${m.commodity === undefined || m.commodity === "all" ? "" : m.commodity + " "}production${pc}`;
    case "scale_demand":
      return `${nodeNames[m.node] || m.node} ${m.commodity === undefined || m.commodity === "all" ? "" : m.commodity + " "}demand${pc}`;
    case "contest_chokepoint":
      /* "contest" never "close": the strait stays open and charges. */
      return `contest ${cpNames[m.chokepoint] || m.chokepoint} @ ${
        m.severity === undefined ? 1 : m.severity}`;
    /* M27: the one op that RELAXES rather than restricts. It is a
       permission, not an instruction, and the chip says so by naming the
       month it opens rather than a month it acts in. */
    case "authorize_drawdown":
      return `authorise ${fmt(m.volume, 1)} Mt from ${
        nodeNames[m.node] || m.node} “${m.store}”, ${monthLabel(m.from)}+`;
    default: return JSON.stringify(m);
  }
}

/* M27: a shock that names MONTHS has to say so on its chip. Without this a
   period-ranged closure is indistinguishable from a whole-year one, which
   is exactly the difference between M26's timed backtest and the frozen
   permanent-shock instrument it is deliberately not. Appended once here
   rather than in every branch above. */
function modLabel(m) {
  const when = m.periods ? ` (months ${m.periods[0]}–${m.periods[1]})` : "";
  return modLabelBare(m) + when;
}

function renderMods() {
  const row = document.getElementById("mods-row");
  const list = document.getElementById("mods-list");
  row.hidden = state.mods.length === 0 && !state.shocked;
  list.innerHTML = state.mods.map((m, i) =>
    `<span class="mod-chip">${esc(modLabel(m))}
     <button class="x" data-i="${i}" title="remove">×</button></span>`).join("");
  document.querySelectorAll("#cp-toggles .cp-toggle").forEach(btn => {
    const closed = state.mods.some(m =>
      m.op === "close_chokepoint" && m.chokepoint === btn.dataset.cp);
    btn.classList.toggle("active", closed);
  });
  document.getElementById("view-modes").hidden = !state.shocked;
}

document.getElementById("mods-list").addEventListener("click", e => {
  const x = e.target.closest(".x");
  if (!x) return;
  state.mods.splice(Number(x.dataset.i), 1);
  applyMods();
});

document.getElementById("mods-clear").addEventListener("click", () => {
  state.mods = [];
  applyMods();
});

document.getElementById("cp-toggles").addEventListener("click", e => {
  const btn = e.target.closest(".cp-toggle");
  if (!btn) return;
  const id = btn.dataset.cp;
  const i = state.mods.findIndex(m =>
    m.op === "close_chokepoint" && m.chokepoint === id);
  if (i >= 0) state.mods.splice(i, 1);
  else state.mods.push({op: "close_chokepoint", chokepoint: id});
  applyMods();
});

document.getElementById("scale-add").addEventListener("click", () => {
  const factor = Number(document.getElementById("scale-factor").value) / 100;
  if (!isFinite(factor) || factor < 0) {
    setStatus("the factor must be a percentage ≥ 0", true);
    return;
  }
  const mod = {
    op: document.getElementById("scale-op").value,
    node: document.getElementById("scale-node").value,
    factor: factor,
  };
  const commodity = document.getElementById("scale-commodity").value;
  if (commodity !== "all") mod.commodity = commodity;
  state.mods.push(mod);
  applyMods();
});

document.getElementById("contest-add").addEventListener("click", () => {
  const severity = Number(document.getElementById("contest-severity").value);
  if (!isFinite(severity) || severity < 0) {
    setStatus("severity must be a number ≥ 0 — a negative premium would pay "
              + "ships to sail into a war zone", true);
    return;
  }
  /* Severities STACK BY ADDITION in the engine (escalations compound), so
     the console does not merge or replace an existing contest on the same
     strait — it appends, and the engine's own arithmetic decides. Same
     rule as every other chip: this list is the whole state. */
  state.mods.push({
    op: "contest_chokepoint",
    chokepoint: document.getElementById("contest-cp").value,
    severity: severity,
  });
  applyMods();
});

/* ---------------- applying: POST, then swap the server's SVG -------- */

function applyLayers(svgLayers) {
  document.getElementById("arcs").innerHTML = svgLayers.arcs;
  document.getElementById("delta-arcs").innerHTML = svgLayers.delta_arcs;
  /* M43: month sets carry no ghost key — the annual ghosts persist under
     the scrub rather than flickering off */
  if (svgLayers.ghost_arcs !== undefined) {
    document.getElementById("ghost-arcs").innerHTML = svgLayers.ghost_arcs;
  }
  document.getElementById("chokepoints").innerHTML = svgLayers.chokepoints;
  document.getElementById("nodes").innerHTML = svgLayers.nodes;
}

/* M27. Which server-rendered layer set belongs on screen right now, given
   the view mode and the scrubber. Every branch returns SVG the SERVER
   built — the browser never draws an arc itself, in any state. */
function monthLayerSets() {
  const showingShock = state.shocked && state.mode !== "baseline";
  const ml = showingShock ? state.shocked.month_layers : BASE_MONTHS;
  return (ml && ml.sets && ml.sets.length) ? ml.sets : null;
}

function layerSetFor(month) {
  const sets = monthLayerSets();
  if (!sets) return null;
  /* a stationary world ships one set for all twelve months */
  return sets[Math.min(month - 1, sets.length - 1)];
}

function redrawLayers() {
  const perMonth = state.month == null ? null : layerSetFor(state.month);
  if (perMonth) { applyLayers(perMonth); return; }
  if (state.mode === "baseline" || !state.shocked) applyLayers(BASE_LAYERS);
  else applyLayers(state.shocked.svg);
}

function setMode(mode) {
  state.mode = mode;
  svg.dataset.mode = mode;
  redrawLayers();
  document.querySelectorAll("#view-modes button").forEach(b =>
    b.classList.toggle("active", b.dataset.mode === mode));
  updateHeader();
  updateMonthUI();
  reselect();
}

/* ---------------- M27: the clock on screen ---------------- */

const monthRow = document.getElementById("month-row");
const monthScrub = document.getElementById("month-scrub");
const monthYear = document.getElementById("month-year");
const monthReadout = document.getElementById("month-readout");
const monthNote = document.getElementById("month-note");

/* M33: the months' names, where the dataset earned them. The server
   computes the labels from `calendar_origin` (mapview._month_labels) and
   this only reveals them; a world with no origin ships labels: null and
   every site below falls back to "month N" exactly as before. */
function monthLabel(m) {
  const showingShock = state.shocked && state.mode !== "baseline";
  const ml = showingShock ? state.shocked.month_layers : BASE_MONTHS;
  const labels = ml && ml.labels;
  return (labels && labels[m - 1]) ? labels[m - 1] : `month ${m}`;
}

function setMonth(month) {
  state.month = month;
  redrawLayers();
  updateMonthUI();
  /* the panels carry per-month figures, so the open one has to be redrawn
     with the new month highlighted — otherwise the map and the panel would
     be showing two different months, which is the one thing a scrubber
     must never do */
  reselect();
}

function updateMonthUI() {
  if (!monthRow) return;
  const showingShock = state.shocked && state.mode !== "baseline";
  const ml = showingShock ? state.shocked.month_layers : BASE_MONTHS;
  const m = curMonth();
  if (monthYear) monthYear.classList.toggle("active", state.month == null);
  if (monthScrub && state.month != null) monthScrub.value = String(state.month);
  if (monthReadout) {
    if (state.month == null) {
      monthReadout.textContent = "the whole year";
    } else if (m) {
      const meta = m.meta;
      const parts = [monthLabel(state.month),
                     `${fmt(meta.unmet, 1)} Mt unmet`];
      if (meta.stock > 0) {
        parts.push(`${fmt(meta.stock, 0)} Mt in tanks`);
        if (meta.drawn > 0.005) parts.push(`${fmt(meta.drawn, 1)} Mt drawn`);
      }
      monthReadout.textContent = parts.join(" · ");
    } else {
      monthReadout.textContent = monthLabel(state.month);
    }
  }
  if (monthNote) {
    /* MEASURED, not assumed: the server says whether the months actually
       differ. Saying so is the honest thing — a scrubber that visibly does
       nothing otherwise reads as broken. */
    const flat = ml && ml.stationary;
    monthNote.textContent = (flat && state.month != null)
      ? "these twelve months are identical — the undisturbed world is stationary"
      : "";
  }
}

if (monthScrub) {
  monthScrub.addEventListener("input", () => {
    setMonth(Number(monthScrub.value));
  });
}
if (monthYear) {
  monthYear.addEventListener("click", () => setMonth(null));
}

document.getElementById("view-modes").addEventListener("click", e => {
  const btn = e.target.closest("button");
  if (btn) setMode(btn.dataset.mode);
});

function updateHeader() {
  const costEl = document.getElementById("stat-cost");
  const shortEl = document.getElementById("stat-shortage");
  const solveEl = document.getElementById("stat-solve");
  const solveLabel = document.getElementById("stat-solve-label");
  const vm = cur();
  const meta = vm.meta;
  if (state.shocked && state.mode !== "baseline") {
    const bill = state.shocked.vm.report.bill;
    const cls = bill.delta > 0 ? "delta-up" : "delta-down";
    costEl.innerHTML = `${fmt(bill.after)}
      <span class="${cls} bill-delta">${signed(bill.delta)}
      (${signed(bill.pct, 1)}%)</span>`;
    solveLabel.textContent = "re-solved in";
    solveEl.textContent = `${state.shocked.solve_ms} ms`;
  } else {
    costEl.textContent = fmt(BASE.meta.total_cost);
    solveLabel.textContent = "solved in";
    solveEl.textContent = `${BASE.meta.solve_ms} ms`;
  }
  if (meta.shortage_total > 0) {
    shortEl.textContent = `${fmt(meta.shortage_total)} Mt/yr`;
    shortEl.className = "stat-value bad";
  } else {
    shortEl.textContent = "none";
    shortEl.className = "stat-value good";
  }
  document.querySelectorAll("#filters button .mt").forEach(el => {
    const c = el.closest("button").dataset.commodity;
    el.textContent = `${fmt(meta.moved[c], 0)} Mt`;
  });
}

let applySeq = 0;
async function applyMods() {
  renderMods();
  if (state.mods.length === 0) {
    /* M68.5: an empty list SUPERSEDES any solve still in flight, exactly
       as a newer click does below — without this, a slow reply (a hedge
       is ~2.5 s, a roll ~29 s) lands after CLEAR ALL and paints the
       whole shocked world back over an empty shock list */
    ++applySeq;
    state.shocked = null;
    /* M68 / M68.5: every knowledge stamp describes a solve, and with no
       shocks there is none — so they ALL come down, and red
       leaves the baseline with them (DESIGN.md: red never appears on
       the undisturbed world). The knowledge controls stay
       selected, for the next shock to be solved under. A new stamp needs
       its line here: test_an_emptied_shock_list_takes_every_knowledge_
       stamp_down reads the template's stamps and checks. */
    updateSurpriseBadge(null);
    updateMisjudgedBadge(null);
    updateHedgedBadge(null);
    updateRolledBadge(null);
    setMode("baseline");
    setStatus("");
    renderMods();
    return;
  }
  const seq = ++applySeq;
  /* a rolled year is twelve hedged solves, ~29 s — say so before the
     wait rather than during it, or the page reads as hung */
  setStatus(state.rolling
            ? "rolling the year — twelve solves, about half a minute…"
            : "solving…");
  try {
    const resp = await fetch("/api/shock", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({modifications: state.mods,
                            announced: state.announced,
                            believed_end: state.believedEnd,
                            contemplate: state.contemplate,
                            risk: state.risk,
                            rolling: state.rolling}),
    });
    const data = await resp.json();
    if (seq !== applySeq) return;   // a newer click superseded this one
    if (!resp.ok) {
      setStatus(data.error || `apply failed (${resp.status})`, true);
      return;
    }
    state.shocked = data;
    updateSurpriseBadge(data.vm.announced);
    updateMisjudgedBadge(data.vm.believed);
    updateHedgedBadge(data.vm.contemplated, data.vm.risk);
    updateRolledBadge(data.vm.rolled);
    renderReport(data.vm.report);
    setMode(state.mode === "baseline" ? "shocked" : state.mode);
    setStatus(`re-solved in ${data.solve_ms} ms`);
    renderMods();
  } catch (err) {
    if (seq === applySeq) setStatus(`apply failed: ${err.message}`, true);
  }
}

/* ---------------- the impact report ---------------- */

/* M27: WHEN it happened — the impact report's timeline block. The same
   four figures the CLI prints, read off the same Diff accessors in
   mapview.py, so the console and the terminal cannot disagree. Clicking a
   row scrubs the map to that month. */
function timelineHtml(tl) {
  if (!tl) return "";
  let html = `<h3>the timeline — ${tl.periods} periods, solved as one programme</h3>`;
  html += `<div class="kv"><span class="k">months in shortage</span>
    <span class="v">${tl.months_in_shortage.length
      ? tl.months_in_shortage.join(", ") : "none"}</span></div>`;
  if (tl.worst_month) {
    html += `<div class="kv"><span class="k">worst month</span>
      <span class="v bad">${tl.worst_month.month}
      (${signed(tl.worst_month.shortage_delta)} Mt against the baseline)</span></div>`;
  }
  if (tl.has_stores) {
    html += `<div class="kv"><span class="k">stocks drawn</span>
      <span class="v">${fmt(tl.stocks_drawn, 1)} Mt gross, all months and stores</span></div>`;
    html += `<div class="kv"><span class="k">net drawdown</span>
      <span class="v">${fmt(tl.net_drawdown, 1)} Mt lower than the baseline ended</span></div>`;
  }
  const head = tl.has_stores
    ? `<tr><th>month</th><th class="num">moved</th><th class="num">unmet</th>
       <th class="num">stock</th><th class="num">drawn</th></tr>`
    : `<tr><th>month</th><th class="num">moved</th><th class="num">unmet</th></tr>`;
  const rows = tl.rows.map(row => {
    const sel = row.month === state.month ? ' class="sel"' : "";
    const cells = tl.has_stores
      ? `<td class="num">${fmt(row.moved, 1)}</td><td class="num${row.unmet > 0 ? " bad" : ""}">${fmt(row.unmet, 1)}</td>
         <td class="num">${fmt(row.stock, 1)}</td><td class="num">${fmt(row.drawn, 1)}</td>`
      : `<td class="num">${fmt(row.moved, 1)}</td><td class="num${row.unmet > 0 ? " bad" : ""}">${fmt(row.unmet, 1)}</td>`;
    return `<tr${sel} data-month="${row.month}">
      <td><button class="monthlink" data-month="${row.month}">${row.month}</button></td>${cells}</tr>`;
  }).join("");
  html += `<table class="timeline">${head}${rows}</table>`;
  html += `<p class="explainer">${esc(tl.explainer || cur().explainers.foresight)}</p>`;
  if (tl.has_stores) {
    html += `<p class="explainer">${esc(cur().explainers.store)}</p>`;
  }
  return html;
}

function renderReport(r) {
  let html = `<h2>${esc(r.scenario_name)}</h2>`;
  html += r.actions.map(a =>
    `<div class="report-action">· ${esc(a)}</div>`).join("");

  const cls = r.bill.delta > 0 ? "delta-up" : "delta-down";
  html += `<h3>the bill — total system cost</h3>
    <div class="kv"><span class="k">before</span><span class="v">${fmt(r.bill.before)}</span></div>
    <div class="kv"><span class="k">after</span><span class="v">${fmt(r.bill.after)}</span></div>
    <div class="kv"><span class="k">change</span>
      <span class="v ${cls}">${signed(r.bill.delta)} (${signed(r.bill.pct, 1)}%)</span></div>`;
  if (r.is_restriction) {
    html += r.monotonic_ok
      ? `<div class="verdict ok">monotonicity holds: this scenario only
         restricts or taxes the network, and cost did not fall</div>`
      : `<div class="verdict fail">MONOTONICITY VIOLATED — a smaller
         feasible set cannot hold a cheaper optimum, and raising a cost
         cannot lower it. The model is broken; trust nothing below.</div>`;
  } else {
    html += `<p class="explainer">Not a pure restriction — it changes demand
      or adds capacity — so cost is free to move either way.</p>`;
  }

  html += timelineHtml(r.timeline);

  html += `<h3>unmet demand</h3>`;
  if (r.shortage.new.length) {
    /* M21: the tranche composition rides along — WHO inside a nation goes
       without. The rows come fully computed from the engine; this only
       formats them. */
    let sawTranches = false;
    const tr = r.shortage.new.map(s => {
      let rows = `<tr><td>${esc(s.name)}${s.is_new ? ' <span class="pill bad">new</span>' : ""}</td>
       <td class="via">${esc(s.commodity_label)}</td>
       <td class="num before-after">${fmt(s.before)} → ${fmt(s.after)}</td></tr>`;
      if (s.tranches && s.tranches.length > 1) {
        sawTranches = true;
        rows += s.tranches.map(t => {
          const state = t.unmet > 0
            ? `<span class="bad">unmet ${fmt(t.unmet)}</span> of ${fmt(t.demand)}`
            : `served in full (${fmt(t.demand)})`;
          return `<tr class="tranche-row"><td class="via">&nbsp;&nbsp;↳ ${esc(t.tranche)}</td>
            <td class="via">worth ${fmt(t.value, 0)}/t</td>
            <td class="num via">${state}</td></tr>`;
        }).join("");
      }
      return rows;
    }).join("");
    html += `<table>${tr}</table>`;
    if (sawTranches) {
      html += `<p class="explainer">${esc(r.explainers.tranche)}</p>`;
    }
  } else if (r.shortage.after > 0) {
    html += `<p class="explainer">Unchanged at ${fmt(r.shortage.after)} Mt/yr.</p>`;
  } else {
    html += `<p class="explainer">None. Every region's demand is still met
      in full.</p>`;
  }

  if (r.stranded.length) {
    html += `<h3>production stranded</h3><table>` + r.stranded.map(q =>
      `<tr><td>${esc(q.name)}</td>
       <td class="via">${esc(q.commodity_label)}</td>
       <td class="num before-after">${fmt(q.before)} → ${fmt(q.after)}</td></tr>`).join("")
      + `</table>
      <p class="explainer">Output that could be produced but can no longer
      be sold — the producer's side of the damage, which no price or
      shortage figure captures.</p>`;
  }

  html += `<h3>who got hurt</h3>`;
  if (r.impact.length) {
    const tr = r.impact.map((e, i) => {
      const px = e.price_before === null ? "" :
        `<span class="before-after">${fmt(e.price_before, 2)} →
         ${e.price_after_range ? fmtRange(e.price_after_range, 2)
           : fmt(e.price_after, 2)}
         ${e.price_after_range || e.price_pct === null ? "" : `(${signed(e.price_pct, 0)}%)`}</span>`;
      const short = e.shortage_after > 0
        ? ` <span class="pill bad">${fmt(e.shortage_after)} Mt short</span>` : "";
      return `<tr><td><span class="rank">${i + 1}</span> ${esc(e.name)}${short}</td>
        <td class="via">${esc(e.worst_label || "")}<br>${px}</td>
        <td class="num">${e.extra_cost_range
          ? fmtRange(e.extra_cost_range).replace(" to ", " to<br>")
          : fmt(e.extra_cost)}</td></tr>`;
    }).join("");
    html += `<table><tr><th>region</th><th class="via">worst commodity,
      price before → after</th><th class="num">extra cost</th></tr>${tr}</table>`;
  } else {
    html += `<p class="explainer">Nobody. No region's marginal delivered
      cost rose.</p>`;
  }
  if (r.helped.length) {
    html += `<p class="explainer">Came out ahead: ` + r.helped.map(e =>
      `${esc(e.name)} (${e.extra_cost_range ? fmtRange(e.extra_cost_range)
        : fmt(e.extra_cost)})`).join(", ") + `.</p>`;
  }
  if (r.impact.concat(r.helped).some(e => e.extra_cost_range)) {
    html += `<p class="explainer">${esc(r.explainers.range)}</p>`;
  }
  html += `<p class="explainer">${esc(r.explainers.impact)}</p>`;

  html += `<h3>reroutes</h3>`;
  const k = r.reroutes.counts;
  const parts = [];
  if (k.closed) parts.push(`${k.closed} lanes abandoned`);
  if (k.opened) parts.push(`${k.opened} opened`);
  if (k.reversed) parts.push(`${k.reversed} reversed`);
  if (k.grew) parts.push(`${k.grew} grew`);
  if (k.shrank) parts.push(`${k.shrank} shrank`);
  html += `<p class="explainer">${parts.join(", ") || "nothing moved"}.
    ${fmt(r.reroutes.volume_rerouted)} Mt/yr found a different way round,
    changing the freight bill by ${signed(r.reroutes.freight_delta)}.</p>`;
  if (r.reroutes.top.length) {
    const tr = r.reroutes.top.map(t =>
      `<tr><td>${esc(t.direction || "")}</td>
       <td class="via">${esc(t.commodity_label)} · ${esc(t.kind)}</td>
       <td class="num before-after">${fmt(t.before)} → ${fmt(t.after)}</td></tr>`).join("");
    html += `<table>${tr}</table>`;
  }
  html += `<p class="explainer">${esc(r.explainers.reroute)}</p>`;
  html += `<p class="explainer">${esc(r.explainers.dual)}</p>`;

  panelReport.innerHTML = html;
}

/* ---------------- scenario files: load, stack, save ---------------- */

async function refreshScenarioList() {
  try {
    const resp = await fetch("/api/scenarios");
    const data = await resp.json();
    const sel = document.getElementById("scenario-select");
    const current = sel.value;
    sel.innerHTML = `<option value="">saved scenarios…</option>` +
      data.scenarios.map(s =>
        `<option value="${esc(s.stem)}" title="${esc(s.description)}">
         ${esc(s.name)} (${s.n_modifications})</option>`).join("");
    sel.value = current;
  } catch (err) {
    setStatus(`could not list scenarios: ${err.message}`, true);
  }
}

async function loadScenario(stack) {
  const stem = document.getElementById("scenario-select").value;
  if (!stem) { setStatus("pick a scenario to load first", true); return; }
  try {
    const resp = await fetch(`/api/scenarios/${encodeURIComponent(stem)}`);
    const data = await resp.json();
    if (!resp.ok) { setStatus(data.error, true); return; }
    state.mods = stack
      ? state.mods.concat(data.modifications)
      : data.modifications.slice();
    applyMods();
  } catch (err) {
    setStatus(`load failed: ${err.message}`, true);
  }
}

document.getElementById("scenario-load")
  .addEventListener("click", () => loadScenario(false));
document.getElementById("scenario-stack")
  .addEventListener("click", () => loadScenario(true));

document.getElementById("scenario-save").addEventListener("click", async () => {
  const stem = document.getElementById("scenario-name").value.trim();
  if (!stem) { setStatus("give the scenario a filename first", true); return; }
  if (!state.mods.length) { setStatus("nothing to save — add a shock first", true); return; }
  const save = async overwrite => fetch(
    `/api/scenarios/${encodeURIComponent(stem)}`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        name: stem.replace(/_/g, " "),
        modifications: state.mods,
        overwrite: overwrite,
      }),
    });
  try {
    let resp = await save(false);
    let data = await resp.json();
    if (resp.status === 409 && data.exists) {
      if (!window.confirm(`${stem}.json already exists. Overwrite it?`)) return;
      resp = await save(true);
      data = await resp.json();
    }
    if (!resp.ok) { setStatus(data.error, true); return; }
    setStatus(`saved scenarios/${data.saved}`);
    refreshScenarioList();
  } catch (err) {
    setStatus(`save failed: ${err.message}`, true);
  }
});

/* clicking a month in the timeline scrubs the map to it — the report and
   the map then agree by construction rather than by the reader's memory */
panelReport.addEventListener("click", e => {
  const btn = e.target.closest(".monthlink");
  if (!btn) return;
  setMonth(Number(btn.dataset.month));
  if (state.shocked) renderReport(state.shocked.vm.report);
});

refreshScenarioList();
updateMonthUI();


/* ---------------- M37: the surprise control ---------------- */
const learnsSelect = document.getElementById("learns-select");
const surpriseBadge = document.getElementById("surprise-badge");

function updateSurpriseBadge(announced) {
  /* the badge follows the SERVER's answer (vm.announced), never the
     select — the one source of truth is the solve that actually ran */
  if (surpriseBadge) surpriseBadge.hidden = !(announced && announced > 1);
}

if (learnsSelect) {
  learnsSelect.addEventListener("change", () => {
    state.announced = learnsSelect.value ? parseInt(learnsSelect.value, 10)
                                         : null;
    if (state.announced && state.contemplate) {
      // the knowledge modes cannot combine (the server refuses the
      // pair); picking one switches the others off visibly
      state.contemplate = null;
      if (fearsSelect) fearsSelect.value = "";
      syncFearsUI();
    }
    if (state.announced && state.rolling) {
      state.rolling = null;
      if (dreadsSelect) dreadsSelect.value = "";
      syncDreadsUI();
      updateRolledBadge(null);
    }
    if (state.mods.length) applyMods();   // re-solve under the new knowledge
    else updateSurpriseBadge(null);
  });
}


/* ---------------- M68: the duration control ---------------- */
const expectsSelect = document.getElementById("expects-select");
const misjudgedBadge = document.getElementById("misjudged-badge");

function updateMisjudgedBadge(believed) {
  /* the stamp follows the SERVER's answer (vm.believed) and prints the
     server's words — a belief that equals the truth comes back null,
     because it IS the ordinary solve, and the stamp stays hidden */
  if (!misjudgedBadge) return;
  misjudgedBadge.hidden = !believed;
  misjudgedBadge.textContent = believed ? believed.stamp : "";
  /* the hover slip: the rest of the server's sentence, including the
     honest denominator (compare with no belief, never the baseline) */
  misjudgedBadge.title = believed ? believed.detail : "";
}

function clearBelief() {
  /* a duration belief cannot ride with a hedge or a rolling fear (the
     server refuses the pair); picking one of those switches it off
     visibly, exactly as the other modes do each other */
  if (state.believedEnd === null) return;
  state.believedEnd = null;
  if (expectsSelect) expectsSelect.value = "";
  updateMisjudgedBadge(null);
}

if (expectsSelect) {
  expectsSelect.addEventListener("change", () => {
    state.believedEnd = expectsSelect.value
      ? parseInt(expectsSelect.value, 10) : null;
    if (state.believedEnd !== null && state.contemplate) {
      state.contemplate = null;
      if (fearsSelect) fearsSelect.value = "";
      syncFearsUI();
      updateHedgedBadge(null);
    }
    if (state.believedEnd !== null && state.rolling) {
      state.rolling = null;
      if (dreadsSelect) dreadsSelect.value = "";
      syncDreadsUI();
      updateRolledBadge(null);
    }
    if (state.mods.length) applyMods();   // re-solve under the belief
    else updateMisjudgedBadge(null);
  });
}


/* ---------------- M41: the fear control ---------------- */
const fearsSelect = document.getElementById("fears-select");
const fearsParams = document.getElementById("fears-params");
const fearsProb   = document.getElementById("fears-prob");
const fearsMonth  = document.getElementById("fears-month");
const hedgedBadge = document.getElementById("hedged-badge");
/* M75: the risk preference — a second caption line INSIDE the hedged
   stamp (it is a property of the hedge, not a fifth knowledge mode),
   so the M68.5 takedown rule needs no new updater: hiding the stamp
   hides the line, and updateHedgedBadge(null) does both. */
const riskSelect = document.getElementById("risk-select");
const riskParams = document.getElementById("risk-params");
const riskWeight = document.getElementById("risk-weight");
const hedgedRisk = document.getElementById("hedged-risk");

function updateHedgedBadge(contemplated, risk) {
  /* the badge follows the SERVER's answer (vm.contemplated — the hedged
     Solution's own branch records), never these inputs. A single
     certain branch is the ordinary solve, so only real hedges badge.
     The risk line follows vm.risk the same way — the stamp text is
     the server's (mapview builds it), the JS only reveals it. */
  if (hedgedBadge) {
    hedgedBadge.hidden = !(contemplated && contemplated.length >= 2);
  }
  if (hedgedRisk) {
    const on = !!(risk && risk.stamp && contemplated && contemplated.length >= 2);
    hedgedRisk.hidden = !on;
    hedgedRisk.textContent = on ? " · " + risk.stamp : "";
    hedgedRisk.title = on ? (risk.detail || "") : "";
  }
}

function syncRiskUI() {
  if (riskParams) riskParams.hidden = !riskSelect || !riskSelect.value;
}

function readRisk() {
  /* build state.risk from the inputs; it rides only with a contemplated
     fear (the server refuses it otherwise, in plain English). alpha is
     the scorecard's, carried on the input by the view model. */
  if (!riskSelect || !riskSelect.value || !state.contemplate) {
    state.risk = null;
    return;
  }
  state.risk = {
    alpha: parseFloat(riskWeight.dataset.alpha) / 100.0,
    weight: parseFloat(riskWeight.value) / 100.0,
  };
}

function syncFearsUI() {
  if (fearsParams) fearsParams.hidden = !fearsSelect || !fearsSelect.value;
}

function readFears() {
  /* build state.contemplate from the inputs; the server validates for
     real (probability bounds, branch month, past-rewriting branches)
     and refuses in plain English, which the status line shows */
  if (!fearsSelect || !fearsSelect.value) {
    state.contemplate = null;
    state.risk = null;                 // a dread needs a fear to ride on
    return;
  }
  state.contemplate = {
    probability: parseFloat(fearsProb.value) / 100.0,
    branch_month: parseInt(fearsMonth.value, 10),
  };
  readRisk();
  clearBelief();
  if (state.announced) {
    state.announced = null;
    if (learnsSelect) learnsSelect.value = "";
    updateSurpriseBadge(null);
  }
  if (state.rolling) {
    state.rolling = null;
    if (dreadsSelect) dreadsSelect.value = "";
    syncDreadsUI();
    updateRolledBadge(null);
  }
}

/* ---------------- M49: the rolling-fear control ---------------- */
const dreadsSelect = document.getElementById("dreads-select");
const dreadsParams = document.getElementById("dreads-params");
const dreadsHazard = document.getElementById("dreads-hazard");
const rolledBadge  = document.getElementById("rolled-badge");

function updateRolledBadge(rolled) {
  /* follows the SERVER's answer (vm.rolled — read off the rolled
     Solution's own hazard), never this input. A hazard of zero is the
     ordinary solve, so only a real roll badges. */
  if (rolledBadge) rolledBadge.hidden = !(rolled && rolled.hazard > 0);
}

function syncDreadsUI() {
  if (dreadsParams) {
    dreadsParams.hidden = !dreadsSelect || !dreadsSelect.value;
  }
}

function readDreads() {
  /* build state.rolling from the input; the server validates for real
     (hazard bounds, a feared scenario that changes nothing) and refuses
     in plain English, which the status line shows */
  if (!dreadsSelect || !dreadsSelect.value) { state.rolling = null; return; }
  state.rolling = {hazard: parseFloat(dreadsHazard.value) / 100.0};
  clearBelief();
  /* the three knowledge modes cannot combine; picking this one
     switches the other two off visibly, exactly as they do each other */
  if (state.contemplate) {
    state.contemplate = null;
    if (fearsSelect) fearsSelect.value = "";
    syncFearsUI();
    updateHedgedBadge(null);
  }
  if (state.announced) {
    state.announced = null;
    if (learnsSelect) learnsSelect.value = "";
    updateSurpriseBadge(null);
  }
}

if (dreadsSelect) {
  dreadsSelect.addEventListener("change", () => {
    readDreads();
    syncDreadsUI();
    if (state.mods.length) applyMods();
    else updateRolledBadge(null);
  });
  if (dreadsHazard) {
    dreadsHazard.addEventListener("change", () => {
      readDreads();
      if (state.mods.length && state.rolling) applyMods();
    });
  }
}

if (fearsSelect) {
  const onFears = () => {
    readFears();
    syncFearsUI();
    if (state.mods.length) applyMods();   // re-solve under the new fear
    else updateHedgedBadge(null);
  };
  fearsSelect.addEventListener("change", onFears);
  fearsProb.addEventListener("change", onFears);
  fearsMonth.addEventListener("change", onFears);
}

if (riskSelect) {
  const onRisk = () => {
    readRisk();
    syncRiskUI();
    if (state.mods.length && state.contemplate) applyMods();
    else if (!state.mods.length) updateHedgedBadge(null);
  };
  riskSelect.addEventListener("change", onRisk);
  if (riskWeight) riskWeight.addEventListener("change", onRisk);
}
