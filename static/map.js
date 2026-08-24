/* Chokepoint — map interactivity. Deliberately thin: the SVG was rendered
   by the server from the engine's structured data, and every number this
   file shows already exists in window.CHOKEPOINT (the view model). This
   script only formats and reveals; it computes nothing new. */
"use strict";

const VM = window.CHOKEPOINT;
const svg = document.getElementById("map");
const tooltip = document.getElementById("tooltip");
const panelEmpty = document.getElementById("panel-empty");
const panelContent = document.getElementById("panel-content");

/* ---------------- helpers ---------------- */

function esc(s) {
  return String(s).replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[ch]));
}

function fmt(x, dp) {
  if (x === null || x === undefined) return "—";
  return Number(x).toLocaleString("en-US", {
    minimumFractionDigits: dp === undefined ? 0 : dp,
    maximumFractionDigits: dp === undefined ? 1 : dp
  });
}

function viaText(via, mode) {
  if (mode === "pipeline") return "by pipeline";
  return via && via.length ? "via " + via.join(", ") : "direct";
}

/* ---------------- commodity filter ---------------- */

document.getElementById("filters").addEventListener("click", e => {
  const btn = e.target.closest("button");
  if (!btn) return;
  svg.dataset.filter = btn.dataset.commodity;
  document.querySelectorAll("#filters button")
    .forEach(b => b.classList.toggle("active", b === btn));
});

/* ---------------- arc tooltips ---------------- */

svg.addEventListener("mousemove", e => {
  const arc = e.target.closest(".arc");
  if (!arc) { tooltip.hidden = true; return; }
  const a = VM.arcs[Number(arc.dataset.i)];
  tooltip.innerHTML =
    `<div class="t-head">${esc(a.from_name)} → ${esc(a.to_name)}</div>` +
    `<div>${esc(a.commodity_label)}: <strong>${fmt(a.volume)} Mt/yr</strong></div>` +
    `<div class="t-dim">${esc(viaText(a.via, a.mode))} · freight ${fmt(a.freight)}</div>`;
  tooltip.hidden = false;
  const wrap = document.getElementById("mapwrap").getBoundingClientRect();
  let x = e.clientX - wrap.left + 14, y = e.clientY - wrap.top + 14;
  if (x + 290 > wrap.width) x -= 310;
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
});
svg.addEventListener("mouseleave", () => { tooltip.hidden = true; });

/* ---------------- selection & highlighting ---------------- */

function clearSelection() {
  document.querySelectorAll(".node.sel, .cp.sel")
    .forEach(el => el.classList.remove("sel"));
  document.querySelectorAll(".arc.hl")
    .forEach(el => el.classList.remove("hl"));
  panelContent.hidden = true;
  panelEmpty.hidden = false;
}

function highlightArcs(predicate) {
  document.querySelectorAll(".arc").forEach(el => {
    const a = VM.arcs[Number(el.dataset.i)];
    el.classList.toggle("hl", predicate(a));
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

/* ---------------- node panel: a region's balance sheet ---------------- */

function priceHtml(c, label) {
  const p = c.price;
  if (!p || !p.determinate) {
    return `<div class="explainer">No local demand for
      ${esc(label.toLowerCase())}, so &ldquo;one more tonne here&rdquo; has
      no determinate price — the dual is a range, and showing a point in it
      would be fiction.</div>`;
  }
  let breakdown = "";
  if (Math.abs(p.shortage_bound_dual) > 1e-9) {
    breakdown = `<div class="kv"><span class="k">…the sum of two duals</span>
      <span class="v">${fmt(p.dual, 2)} + ${fmt(p.shortage_bound_dual, 2)}</span></div>`;
  }
  const cut = p.cut_off
    ? ` <span class="pill bad">cut off — paying the shortage penalty</span>` : "";
  return `<div class="kv price-line"><span class="k">price proxy</span>
    <span class="v">${fmt(p.price, 2)} / t${cut}</span></div>` + breakdown;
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
  const d = VM.panel[id];
  if (!d) return;
  markSelected(".node", id);
  highlightArcs(a => a.from === id || a.to === id);

  let html = `<h2>${esc(d.name)}</h2>`;
  let showedDualNote = false;

  for (const [cid, c] of Object.entries(d.commodities)) {
    const active = c.production_capacity > 0 || c.consumption > 0 ||
                   c.imports.length || c.exports.length;
    if (!active) continue;

    html += `<h3><i class="swatch c-${cid}"></i>${esc(c.label)}</h3>`;
    html += `<div class="kv"><span class="k">produces</span>
      <span class="v">${fmt(c.production_used)} of ${fmt(c.production_capacity)} Mt capacity</span></div>`;
    html += `<div class="kv"><span class="k">consumes</span>
      <span class="v">${fmt(c.consumption)} Mt</span></div>`;
    if (c.shortage > 0) {
      html += `<div class="kv"><span class="k">goes short</span>
        <span class="v bad">${fmt(c.shortage)} Mt</span></div>`;
    }
    if (c.consumption > 0 && c.price && c.price.determinate) showedDualNote = true;
    html += priceHtml(c, c.label);
    html += routesTable(c.imports, "from");
    html += routesTable(c.exports, "to");
  }

  if (showedDualNote) {
    html += `<p class="explainer">${esc(VM.explainers.dual)}</p>`;
  }
  html += `<p><button class="backlink" id="back">← back to the world</button></p>`;
  panelContent.innerHTML = html;
  panelContent.hidden = false;
  panelEmpty.hidden = true;
  document.getElementById("back").addEventListener("click", clearSelection);
}

/* ------------- chokepoint panel: the squeeze, itemised ------------- */

function selectChokepoint(id) {
  const d = VM.chokepoint_panel[id];
  if (!d) return;
  markSelected(".cp", id);
  highlightArcs(a => a.via.includes(d.name));

  let html = `<h2>${esc(d.name)}</h2>`;
  html += `<div class="kv"><span class="k">throughput</span>
    <span class="v">${fmt(d.used)} of ${fmt(d.capacity)} Mt/yr
    (${fmt(d.utilization * 100)}%)</span></div>`;
  html += `<div class="kv"><span class="k">congestion rent</span>
    <span class="v${d.congestion_rent > 0 ? " bad" : ""}">${fmt(d.congestion_rent, 2)} / t</span></div>`;
  html += `<p class="explainer">${esc(VM.explainers.rent)}</p>`;
  html += `<p class="explainer">${esc(d.capacity_basis)}</p>`;
  if (d.note) html += `<p class="explainer">${esc(d.note)}</p>`;

  if (d.lanes.length) {
    html += `<h3>what squeezes through</h3>`;
    const tr = d.lanes.map(l =>
      `<tr><td>${esc(l.from_name)} → ${esc(l.to_name)}</td>
       <td class="via">${esc(l.commodity_label)}</td>
       <td class="num">${fmt(l.volume)}</td></tr>`).join("");
    html += `<table>${tr}</table>`;
  }
  html += `<p><button class="backlink" id="back">← back to the world</button></p>`;
  panelContent.innerHTML = html;
  panelContent.hidden = false;
  panelEmpty.hidden = true;
  document.getElementById("back").addEventListener("click", clearSelection);
}
