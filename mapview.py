"""mapview.py — turn a solved world into drawing geometry.

This module is the bridge between the engine's structured data and the SVG
the browser shows. It imports NO Flask: everything here is plain Python that
takes a World and a Solution and returns a JSON-friendly dict (the "view
model"). app.py hands that dict to a Jinja template; the template draws it.
That keeps the invariant intact: the map is a CONSUMER of the solve's data,
never its owner — every number on screen exists in the view model first,
where a test can read it.

Geometry decisions, in plain English:

- Node and chokepoint positions come from the dataset's `xy` fields (0-100
  map coordinates, set at M1), scaled to the SVG canvas. Nothing here
  invents a position.
- A flow arc is routed THROUGH its chokepoints: the edge's chokepoint list
  is in transit order from the edge's `from` end (checked against the
  dataset at M4), so the waypoints are simply from-node, each strait in
  order, to-node — reversed when the solver sent the cargo backward along
  the lane. This is the whole point of the schematic: every lane visibly
  squeezes through its strait.
- Arc width grows with the SQUARE ROOT of volume, not linearly. The kickoff
  says "width proportional to volume", but volumes span 0.1 to 184 Mt/yr:
  linear widths make nine-tenths of the world's plumbing invisible. The
  legend on the page says so.
- Lanes shared by two commodities get a small perpendicular offset per
  commodity so the arcs sit side by side like metro lines instead of
  covering each other.
"""
import math

from engine.solve import (DUAL_EXPLAINER, PREMIUM_EXPLAINER,
                          RENT_EXPLAINER, TRANCHE_EXPLAINER)

CANVAS_W, CANVAS_H = 1240, 700
MARGIN_X, MARGIN_Y = 50, 40
EPS = 1e-9

COMMODITY_LABELS = {"crude_oil": "Crude oil", "lng": "LNG", "grain": "Grain"}

# Perpendicular offset (px) per commodity, so three flows on one lane read
# as three parallel metro lines rather than one smear.
LANE_OFFSET = {"crude_oil": 0.0, "lng": 5.0, "grain": -5.0}

# DISPLAY-ONLY nudges, in the dataset's 0-100 units. Metro maps displace
# geography for legibility; the Persian Gulf cluster (seven nodes plus the
# Hormuz badge inside ~6 map units) is unreadable at true positions. The
# DATASET's xy is untouched — these apply to dots and arc endpoints alike,
# so lanes still land exactly on their nodes.
DISPLAY_NUDGE = {
    "kuwait": (58.8, 41.0),
    "iran": (65.3, 38.0),
    "qatar": (60.4, 44.3),
    "uae": (63.0, 46.3),
    "oman": (66.2, 47.3),
    "saudi_arabia": (59.0, 45.8),
    "turkey": (56.0, 36.6),
    "southeast_asia": (79.8, 54.8),
    "east_africa": (56.3, 56.5),
}

# Short labels for the map itself; panels and tooltips keep the full
# dataset names. Anything not listed falls back to the name with its
# parenthetical stripped ("West Africa (Nigeria, ...)" -> "West Africa").
SHORT_NAMES = {
    "europe_nw": "Europe NW",
    "europe_med": "Europe Med",
    "united_kingdom": "UK",
    "uae": "UAE",
}
CP_SHORT_NAMES = {
    "hormuz": "Hormuz", "suez": "Suez", "malacca": "Malacca",
    "bab_el_mandeb": "Bab el-Mandeb", "panama": "Panama",
    "bosphorus": "Bosphorus",
}
# Chokepoints whose name sits ABOVE the badge because nodes crowd below it.
CP_LABEL_ABOVE = {"hormuz", "malacca", "panama"}

# Where a node's label sits relative to its dot: (side, dy). Side "start"
# puts the text to the right, "end" to the left, "middle" underneath
# (the default). Chosen by measuring collisions in the rendered page.
LABEL_POS = {
    "iraq": ("middle", "above"),
    "kuwait": ("end", 0),
    "iran": ("start", -1),
    "qatar": ("middle", "above"),
    "uae": ("start", 0),
    "saudi_arabia": ("start", "below"),
    "india": ("start", 0),
    "japan": ("start", 0),
    "south_korea": ("end", 0),
    "southeast_asia": ("start", 0),
}


def _short_name(node):
    return SHORT_NAMES.get(node.id, node.name.split(" (")[0])


def _node_xy(node):
    return DISPLAY_NUDGE.get(node.id, node.xy)

MAX_ARC_WIDTH = 11.0   # px, for the single biggest flow on the map
MIN_ARC_WIDTH = 1.1    # px, so the smallest real flow is still a line

# Shown on an idle chokepoint so 0% does not read as a bug (M2 deferral):
# the model carries crude, LNG and grain on hand-curated lanes, and some
# straits earn their fame on cargo outside that set.
IDLE_NOTE = (
    "Idle in this solve. Real traffic here is dominated by cargo this "
    "model does not carry (containers, refined products) or by routings "
    "its curated lanes do not use — expected, not a bug."
)


# M8: what KIND of ceiling a chokepoint's capacity rests on. The panel used
# to show one blanket "this is derived" caveat on all six; now the caveat is
# specific, because three of them are weaker than the other three and saying
# so is the whole point of the field.
BASIS_LABELS = {
    "authority": "stated by the operating authority",
    "study": "from a published study",
    "observed_peak": "inferred from observed traffic",
}
BASIS_NOTES = {
    "authority": ("This is an engineering ceiling: the canal authority "
                  "publishes what the locks can sustain. The strongest "
                  "capacity basis in the dataset."),
    "study": ("This ceiling comes from a published study rather than from "
              "the operator, and it sits at observed traffic with no "
              "headroom above it — so it is conservative."),
    "observed_peak": ("NO capacity figure has been found for this passage. "
                      "The ceiling is inferred from the highest observed "
                      "traffic, which is what the water carried, not what it "
                      "could carry. The honest weak point of the dataset "
                      "(see DATA_NOTES.md)."),
}


def _px(xy):
    """Dataset 0-100 coordinates -> canvas pixels."""
    x, y = xy
    return (MARGIN_X + x / 100.0 * (CANVAS_W - 2 * MARGIN_X),
            MARGIN_Y + y / 100.0 * (CANVAS_H - 2 * MARGIN_Y))


def _unit_perp(p0, p1):
    """Unit vector perpendicular to the line p0 -> p1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1.0
    return (-dy / length, dx / length)


def _rounded_path(points, corner=14.0):
    """An SVG path through `points`: straight segments with the elbows cut
    into quadratic curves, which is what makes it read as a metro line
    rather than a jagged wire."""
    if len(points) == 2:
        (x0, y0), (x1, y1) = points
        return f"M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}"
    d = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for i in range(1, len(points) - 1):
        prev, here, nxt = points[i - 1], points[i], points[i + 1]
        len_in = math.hypot(here[0] - prev[0], here[1] - prev[1])
        len_out = math.hypot(nxt[0] - here[0], nxt[1] - here[1])
        r_in = min(corner, len_in / 2)
        r_out = min(corner, len_out / 2)
        # entry point: back off along the incoming segment
        ex = here[0] - (here[0] - prev[0]) / (len_in or 1) * r_in
        ey = here[1] - (here[1] - prev[1]) / (len_in or 1) * r_in
        # exit point: ahead along the outgoing segment
        sx = here[0] + (nxt[0] - here[0]) / (len_out or 1) * r_out
        sy = here[1] + (nxt[1] - here[1]) / (len_out or 1) * r_out
        d.append(f"L {ex:.1f} {ey:.1f}")
        d.append(f"Q {here[0]:.1f} {here[1]:.1f} {sx:.1f} {sy:.1f}")
    d.append(f"L {points[-1][0]:.1f} {points[-1][1]:.1f}")
    return " ".join(d)


def arc_points(world, flow):
    """The pixel waypoints a flow's arc passes through, in travel order:
    origin node, each chokepoint on the lane (transit order, reversed for a
    backward flow), destination node. Offset sideways per commodity so
    shared lanes stay readable."""
    edge = world.edge(flow["edge"])
    cps = list(edge.chokepoints)
    if flow.get("direction") == "backward":
        cps = cps[::-1]
    points = [_px(_node_xy(world.node(flow["from"])))]
    points += [_px(world.chokepoint(cp).xy) for cp in cps]
    points.append(_px(_node_xy(world.node(flow["to"]))))

    offset = LANE_OFFSET.get(flow["commodity"], 0.0)
    if offset and len(points) >= 2:
        perp = _unit_perp(points[0], points[-1])
        # endpoints stay pinned to their nodes; only the middle shifts
        points = ([points[0]]
                  + [(x + perp[0] * offset, y + perp[1] * offset)
                     for x, y in points[1:-1]]
                  + [points[-1]])
        if len(points) == 2:
            # a straight lane bows gently instead, so parallel commodities
            # separate: quadratic through an offset midpoint
            mid = ((points[0][0] + points[1][0]) / 2 + perp[0] * offset * 3,
                   (points[0][1] + points[1][1]) / 2 + perp[1] * offset * 3)
            points = [points[0], mid, points[1]]
    return points


def _width(volume, vmax):
    return round(MIN_ARC_WIDTH
                 + (MAX_ARC_WIDTH - MIN_ARC_WIDTH)
                 * math.sqrt(volume / vmax), 2) if vmax > 0 else MIN_ARC_WIDTH


def _node_panel(world, sol, node):
    """One region's balance sheet, per commodity: production (used vs
    capacity), consumption, shortage, the price proxy with its two duals,
    and imports/exports by route. Everything the click-through panel shows
    is computed HERE, where a test can read it — the JS only formats."""
    used = {(r["node"], r["commodity"]): r["volume"]
            for r in sol.production_used}
    short = {(r["node"], r["commodity"]): r["volume"] for r in sol.shortages}
    price = {(r["node"], r["commodity"]): r for r in sol.prices}

    commodities = {}
    for c in sorted(world.commodities):
        imports = sorted(
            [{"other": f["from"], "other_name": world.node(f["from"]).name,
              "volume": round(f["volume"], 2),
              "mode": world.edge(f["edge"]).mode,
              "via": [world.chokepoint(cp).name for cp in f["chokepoints"]]}
             for f in sol.flows
             if f["commodity"] == c and f["to"] == node.id],
            key=lambda r: -r["volume"])
        exports = sorted(
            [{"other": f["to"], "other_name": world.node(f["to"]).name,
              "volume": round(f["volume"], 2),
              "mode": world.edge(f["edge"]).mode,
              "via": [world.chokepoint(cp).name for cp in f["chokepoints"]]}
             for f in sol.flows
             if f["commodity"] == c and f["from"] == node.id],
            key=lambda r: -r["volume"])
        p = price.get((node.id, c))
        commodities[c] = {
            "label": COMMODITY_LABELS.get(c, c),
            "production_capacity": round(node.production.get(c, 0.0), 2),
            "production_used": round(used.get((node.id, c), 0.0), 2),
            "consumption": round(node.consumption.get(c, 0.0), 2),
            "shortage": round(short.get((node.id, c), 0.0), 2),
            # the price proxy IS the sum of the two duals (M3.5); both parts
            # ride along so the number on screen can be taken apart
            "price": None if p is None else {
                "price": round(p["price"], 2),
                "dual": round(p["dual"], 4),
                "shortage_bound_dual": round(p["shortage_bound_dual"], 4),
                "determinate": bool(p["determinate"]),
                "cut_off": bool(p.get("cut_off", False)),
            },
            "imports": imports,
            "exports": exports,
            # M21: the demand's value structure, and who inside it went
            # without. Empty for untranched demand that is fully served;
            # the engine emits all rows (served included) for explicitly
            # tranched demand, so "the captive core was fed" is on the
            # panel, not inferred by the JS.
            "tranches": [
                {"tranche": t["tranche"],
                 "share": round(t["share"], 4),
                 "value": round(t["value"], 2),
                 "demand": round(t["demand"], 2),
                 "served": round(t["served"], 2),
                 "unmet": round(t["unmet"], 2)}
                for t in sol.shortage_detail_at(node.id, c)],
        }
    return {"id": node.id, "name": node.name, "commodities": commodities}


def _chokepoint_panel(world, sol, cp, util_rec):
    """What a chokepoint badge opens into: how full, what the squeeze is
    worth, and the lanes that pass through it, biggest first."""
    lanes = sorted(
        [{"from": f["from"], "from_name": world.node(f["from"]).name,
          "to": f["to"], "to_name": world.node(f["to"]).name,
          "commodity": f["commodity"],
          "commodity_label": COMMODITY_LABELS.get(f["commodity"]),
          "volume": round(f["volume"], 2)}
         for f in sol.flows if cp.id in f["chokepoints"]],
        key=lambda r: -r["volume"])
    return {
        "id": cp.id, "name": cp.name,
        "used": round(util_rec["used"], 1),
        "capacity": round(util_rec["capacity"], 1),
        "utilization": round(util_rec["utilization"], 4),
        "congestion_rent": round(util_rec["congestion_rent"], 4),
        # M8: the ceiling, taken apart into the two halves it is made of.
        # `capacity` above is what the solver consumed; these say where it
        # came from, so a saturation claim always names its own evidence.
        "capacity_basis": cp.capacity_basis,
        "capacity_basis_label": BASIS_LABELS.get(cp.capacity_basis, "unknown"),
        "capacity_basis_note": BASIS_NOTES.get(cp.capacity_basis, ""),
        "capacity_real": round(cp.capacity_real, 1),
        "modelled_share": round(cp.modelled_share, 3),
        "modelled_share_pct": round(cp.modelled_share * 100, 1),
        # A published capacity covers all cargo; this model carries three
        # commodities. Where no all-cargo figure exists the ceiling is
        # already three-commodity and the share is 1.0 by construction —
        # a different statement, so it gets different words.
        "share_is_structural": cp.modelled_share >= 1.0,
        # The two halves multiplied out, computed HERE. The browser formats
        # and reveals; it must never do the arithmetic itself, or the number
        # on screen would stop being one this file can be tested on.
        "capacity_unshocked": round(cp.capacity_real * cp.modelled_share, 1),
        # The product identity holds in the dataset, but a scenario can
        # throttle the effective ceiling without changing the strait or its
        # cargo mix. When that happens the panel must not claim the two
        # halves still multiply out to what is on screen.
        "ceiling_is_scenario_modified": abs(
            util_rec["capacity"] - cp.capacity_real * cp.modelled_share) > 1e-3,
        "lanes": lanes,
        "note": IDLE_NOTE if util_rec["used"] <= EPS else None,
        # M15: the contest, and the decomposition of what a tonne pays to
        # cross. Computed HERE, like every other number on the panel — the
        # browser formats and reveals, it never does the arithmetic.
        **_contest_panel(world, cp, util_rec),
    }


def _contest_panel(world, cp, util_rec):
    """What a CONTESTED chokepoint adds to its panel (M15).

    THE COST OF PASSAGE IS TWO DIFFERENT KINDS OF NUMBER, and the panel's
    job is to keep them apart:

      * the congestion rent is an OUTPUT — the dual on this chokepoint's
        capacity, discovered by solving. It is the same for every commodity,
        because the ceiling is one queue they all stand in.
      * the war-risk premium is an INPUT — a curated per-tonne figure with
        provenance, handed to the solver before it starts, and it differs by
        commodity because a hull's value and its cargo differ.

    Added together they are what one more tonne of that commodity pays to
    cross. Presented as one number they would be untraceable, which is the
    thing this project keeps refusing to do.

    An uncontested chokepoint gets `contested: False` and nothing else, so
    the baseline panel is exactly what it was before M15.
    """
    severity = getattr(cp, "contested_severity", 0.0) or 0.0
    if severity <= 0:
        return {"contested": False}

    rent = util_rec["congestion_rent"]
    schedule = world.war_risk_premium or {}
    passage = []
    for c in sorted(world.commodities):
        premium = schedule.get(c, 0.0) * severity
        passage.append({
            "commodity": c,
            "commodity_label": COMMODITY_LABELS.get(c, c),
            "premium": round(premium, 4),
            "premium_at_severity_1": round(schedule.get(c, 0.0), 4),
            "rent": round(rent, 4),
            "total": round(rent + premium, 4),
        })
    return {
        "contested": True,
        "contested_severity": round(severity, 4),
        "cost_of_passage": passage,
        # The one sentence that names the mechanism, so a reader who opens
        # this panel cold knows what they are looking at.
        "contest_note": (
            f"A contest does not narrow this strait — it charges for "
            f"crossing it. The water is passable and every tonne through "
            f"pays a war-risk premium at severity {severity:.2f}; severity "
            f"1.00 is the sourced 2Q26 Hormuz rate, 3% of hull value per "
            f"transit. Any change to the ceiling above came from a "
            f"different modification."),
    }


def view_model(world, sol, solve_ms=None, vmax=None):
    """Everything the map page needs, as one JSON-friendly dict.

    `vmax` fixes the volume that gets the maximum arc width. The baseline
    page leaves it None (the biggest baseline flow); a shocked view passes
    the max across BOTH solves, so an arc keeps the same width before and
    after unless its volume actually changed."""
    if vmax is None:
        vmax = max((f["volume"] for f in sol.flows), default=0.0)

    arcs = []
    for f in sorted(sol.flows, key=lambda f: -f["volume"]):
        points = arc_points(world, f)
        arcs.append({
            "edge": f["edge"],
            "mode": world.edge(f["edge"]).mode,
            "commodity": f["commodity"],
            "commodity_label": COMMODITY_LABELS.get(f["commodity"]),
            "from": f["from"], "from_name": world.node(f["from"]).name,
            "to": f["to"], "to_name": world.node(f["to"]).name,
            "volume": round(f["volume"], 2),
            "freight": round(f["cost"], 1),
            "via": [world.chokepoint(cp).name for cp in f["chokepoints"]],
            "width": _width(f["volume"], vmax),
            "path": _rounded_path(points),
        })

    short_nodes = {s["node"] for s in sol.shortages if s["volume"] > EPS}
    tmax = max((sum(n.production.values()) + sum(n.consumption.values())
                for n in world.nodes), default=1.0)
    nodes = []
    for n in world.nodes:
        x, y = _px(_node_xy(n))
        t = sum(n.production.values()) + sum(n.consumption.values())
        r = round(4.0 + 9.0 * math.sqrt(t / tmax), 1)
        side, dy = LABEL_POS.get(n.id, ("middle", 0))
        if dy == "above":
            label_x, label_y = 0, -(r + 6)
        elif dy == "below":
            # below the dot but left-aligned at its edge, for a wide label
            # that must not spill sideways into a neighbour
            label_x, label_y = -r, r + 11
        elif side == "middle":
            label_x, label_y = 0, r + 11
        else:
            label_x = (r + 5) if side == "start" else -(r + 5)
            label_y = 3.5 + dy
        nodes.append({
            "id": n.id, "name": n.name,
            "label": _short_name(n),
            "x": round(x, 1), "y": round(y, 1),
            "r": r,
            "anchor": "middle" if dy == "above" else side,
            "label_x": round(label_x, 1), "label_y": round(label_y, 1),
            "has_shortage": n.id in short_nodes,
        })

    util_by_id = {u["chokepoint"]: u for u in sol.utilizations}
    chokepoints = []
    for cp in world.chokepoints:
        x, y = _px(cp.xy)
        u = util_by_id[cp.id]
        chokepoints.append({
            "id": cp.id, "name": cp.name,
            "label": CP_SHORT_NAMES.get(cp.id, cp.name),
            "label_y": -20 if cp.id in CP_LABEL_ABOVE else 27,
            "x": round(x, 1), "y": round(y, 1),
            "used": round(u["used"], 1),
            "capacity": round(u["capacity"], 1),
            "utilization": round(u["utilization"], 4),
            "pct": round(u["utilization"] * 100, 1),
            "congestion_rent": round(u["congestion_rent"], 4),
            "level": ("high" if u["utilization"] >= 0.8 else
                      "mid" if u["utilization"] >= 0.5 else "low"),
            "capacity_basis": cp.capacity_basis,
        })

    moved = {c: round(sum(f["volume"] for f in sol.flows
                          if f["commodity"] == c), 1)
             for c in sorted(world.commodities)}

    return {
        "canvas": {"w": CANVAS_W, "h": CANVAS_H},
        "meta": {
            "baseline_year": world.raw.get("baseline_year"),
            "unit": world.raw.get("unit"),
            "total_cost": round(sol.total_cost, 1),
            "shortage_total": round(sum(s["volume"]
                                        for s in sol.shortages), 2),
            "solve_ms": None if solve_ms is None else round(solve_ms),
            "tie_broken": sol.tie_broken,
            "moved": moved,
            "n_nodes": len(world.nodes),
            "n_edges": len(world.edges),
            "n_chokepoints": len(world.chokepoints),
        },
        "arcs": arcs,
        "nodes": nodes,
        "chokepoints": chokepoints,
        "panel": {n.id: _node_panel(world, sol, n) for n in world.nodes},
        "chokepoint_panel": {
            cp.id: _chokepoint_panel(world, sol, cp, util_by_id[cp.id])
            for cp in world.chokepoints},
        "explainers": {
            "dual": DUAL_EXPLAINER,
            "rent": RENT_EXPLAINER,
            "premium": PREMIUM_EXPLAINER,
            "tranche": TRANCHE_EXPLAINER,
            "width": ("Arc width grows with the square root of volume — "
                      "linear widths would make most of the world's "
                      "plumbing invisible next to the biggest lanes."),
            "ceiling": ("A chokepoint's ceiling is a real all-cargo capacity "
                        "times the share of it this model's three commodities "
                        "can claim. A published capacity covers containers, "
                        "cars and ore too — handing the solver the raw figure "
                        "would mean nothing here ever saturates again."),
        },
        "commodity_labels": COMMODITY_LABELS,
    }


# ===================================================================== #
#  M5 — the shock console's view of a before/after pair
# ===================================================================== #

# Shown with the who-got-hurt ranking, because the column genuinely does
# not sum to the change in the bill and someone will add it up (M3).
IMPACT_EXPLAINER = (
    "Extra cost = a region's demand x the rise in its marginal delivered "
    "cost. It does NOT sum to the change in the total bill, and is not "
    "meant to: a price is what the LAST tonne costs, the bill is what ALL "
    "of them cost, and the gap is inframarginal rent."
)
REROUTE_EXPLAINER = (
    "Trust the freight change over the tonnage: some lanes are exact ties "
    "in the hand-estimated distances, and cargo swapping between equally "
    "cheap routes moves tonnes at a freight change of zero."
)


def _action_text(world, a):
    """One scenario action as a plain-English line for the console."""
    if a["kind"] == "chokepoint_contest":
        name = world.chokepoint(a["target"]).name
        prem = ", ".join(
            f"{COMMODITY_LABELS.get(c, c).lower()} +{v:,.1f}/t"
            for c, v in a["premiums_per_tonne"].items())
        return (f"{name}: CONTESTED — war-risk severity {a['value']:.2f} "
                f"({prem})")
    if a["kind"] == "chokepoint_capacity":
        name = world.chokepoint(a["target"]).name
        tail = "CLOSED" if a["value"] <= EPS else f"{a['value']:,.1f} Mt/yr"
        return f"{name}: capacity {a['was']:,.1f} → {tail}"
    if a["kind"] == "edge_commodity":
        e = world.edge(a["target"])
        what = COMMODITY_LABELS.get(a["commodity"], a["commodity"])
        return (f"{world.node(e.frm).name} – {world.node(e.to).name}: "
                f"CLOSED to {what.lower()}, open to the rest")
    if a["kind"] == "edge_capacity":
        e = world.edge(a["target"])
        lane = (f"{world.node(e.frm).name} – {world.node(e.to).name}"
                + (" (pipeline)" if e.mode == "pipeline"
                   else " (overland)" if e.mode == "overland" else ""))
        head = "uncapped" if a["was"] is None else f"{a['was']:,.1f}"
        tail = "CLOSED" if a["value"] <= EPS else f"{a['value']:,.1f} Mt/yr"
        return f"{lane}: capacity {head} → {tail}"
    what = COMMODITY_LABELS.get(a["commodity"], a["commodity"]).lower()
    return (f"{world.node(a['target']).name}: {what} {a['kind']} "
            f"{a['was']:,.1f} → {a['value']:,.1f} Mt/yr")


def _delta_arcs(world, d, base_sol, shocked_sol):
    """One arc per lane/commodity whose flow CHANGED: the geometry of the
    reroute. Width scales with the size of the change; the classes are
    up (grew/opened), down (shrank/closed) and rev (direction flipped).
    Routed exactly like normal arcs, so a change through Suez visibly
    passes Suez."""
    fb = {(f["edge"], f["commodity"]): f for f in base_sol.flows}
    fa = {(f["edge"], f["commodity"]): f for f in shocked_sol.flows}
    changes = [r for r in d.flow_changes
               if abs(r["delta"]) > 1e-6 or r["kind"] == "reversed"]
    dmax = max((abs(r["delta"]) for r in changes), default=0.0)
    arcs = []
    for r in sorted(changes, key=lambda r: -abs(r["delta"])):
        key = (r["edge"], r["commodity"])
        # geometry follows where the cargo runs NOW; a closed lane has no
        # "now", so it is drawn along its old direction
        f = fa.get(key) or fb.get(key)
        cls = ("rev" if r["kind"] == "reversed"
               else "up" if r["delta"] > 0 else "down")
        arcs.append({
            "edge": r["edge"],
            "commodity": r["commodity"],
            "commodity_label": COMMODITY_LABELS.get(r["commodity"]),
            "kind": r["kind"],
            "cls": cls,
            "from_name": world.node(f["from"]).name,
            "to_name": world.node(f["to"]).name,
            "before": round(r["before"], 2),
            "after": round(r["after"], 2),
            "delta": round(r["delta"], 2),
            "freight_delta": round(r["cost_delta"], 1),
            "via": [world.chokepoint(cp).name for cp in f["chokepoints"]],
            "width": _width(abs(r["delta"]), dmax) if dmax else MIN_ARC_WIDTH,
            "path": _rounded_path(arc_points(world, f)),
        })
    return arcs


def _report(world, d, actions, scenario, restriction, shocked_sol=None,
            carrying_charge=0.0):
    """The impact report as data — the same content as the M3 CLI report,
    for the right-hand panel to format. `shocked_sol` supplies the
    per-tranche shortage composition (M21); None keeps the report usable
    without it."""
    new_short = sorted((s for s in d.shortage_changes if s["delta"] > EPS),
                       key=lambda s: -s["delta"])
    stranded = sorted((q for q in d.production_changes if q["delta"] < -EPS),
                      key=lambda q: q["delta"])
    hurt = [e for e in d.impact if e["extra_cost"] > EPS]
    helped = sorted((e for e in d.impact if e["extra_cost"] < -EPS),
                    key=lambda e: e["extra_cost"])
    names = {n.id: n.name for n in world.nodes}

    def impact_row(e):
        return {
            "node": e["node"], "name": names.get(e["node"], e["node"]),
            "extra_cost": round(e["extra_cost"], 1),
            "worst_commodity": e["worst_commodity"],
            "worst_label": COMMODITY_LABELS.get(e["worst_commodity"]),
            "price_before": None if e["worst_price_before"] is None
            else round(e["worst_price_before"] + 0.0, 2),
            "price_after": None if e["worst_price_after"] is None
            else round(e["worst_price_after"] + 0.0, 2),
            "price_pct": None if e["worst_price_pct"] is None
            else round(e["worst_price_pct"] * 100, 1),
            "shortage_after": round(e["shortage_after"], 1),
        }

    kinds = {}
    for r in d.flow_changes:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    top_reroutes = sorted(
        (r for r in d.flow_changes if abs(r["delta"]) > 1e-6),
        key=lambda r: -abs(r["delta"]))[:10]

    _carry = float(carrying_charge or 0.0)
    return {
        "scenario_name": scenario.get("name") or "(unnamed)",
        "actions": [_action_text(world, a) for a in actions],
        "is_restriction": restriction,
        "monotonic_ok": (d.total_cost_delta >= -1e-6) if restriction else None,
        # M24: the bill is no longer all freight. With the world's tanks in
        # the dataset, most of it is RENT on stock nobody has authorised
        # anyone to touch — 57% of the baseline — and that part is a
        # constant, so it inflates the denominator of `pct` without ever
        # being what a shock moved. The decomposition therefore lives here,
        # in the view model, where a test can read it: `carrying_charge` is
        # the rent, `freight_*` is the bill with the rent taken out, and
        # `freight_pct` is the percentage a reader actually wants. The
        # console does not SHOW these yet — putting the clock on screen is
        # M27's milestone — but the numbers exist rather than the screen
        # quietly diluting every percentage it prints.
        "bill": {
            "before": round(d.total_cost_before, 1),
            "after": round(d.total_cost_after, 1),
            "delta": round(d.total_cost_delta, 1),
            "pct": round(d.total_cost_pct * 100, 2),
            "carrying_charge": round(_carry, 1),
            "freight_before": round(d.total_cost_before - _carry, 1),
            "freight_after": round(d.total_cost_after - _carry, 1),
            "freight_pct": round(
                100.0 * d.total_cost_delta / (d.total_cost_before - _carry), 2)
            if abs(d.total_cost_before - _carry) > 1e-9 else 0.0,
        },
        "shortage": {
            "before": round(d.shortage_before, 1),
            "after": round(d.shortage_after, 1),
            "new": [{"node": s["node"],
                     "name": names.get(s["node"], s["node"]),
                     "commodity": s["commodity"],
                     "commodity_label": COMMODITY_LABELS.get(s["commodity"]),
                     "before": round(s["before"], 1),
                     "after": round(s["after"], 1),
                     "is_new": s["new"],
                     # M21: WHO inside this nation goes without — the
                     # tranche composition, from the engine's own records.
                     "tranches": ([
                         {"tranche": t["tranche"],
                          "value": round(t["value"], 2),
                          "demand": round(t["demand"], 2),
                          "served": round(t["served"], 2),
                          "unmet": round(t["unmet"], 2)}
                         for t in shocked_sol.shortage_detail_at(
                             s["node"], s["commodity"])]
                         if shocked_sol is not None else []),
                     } for s in new_short[:10]],
        },
        "stranded": [{"node": q["node"],
                      "name": names.get(q["node"], q["node"]),
                      "commodity": q["commodity"],
                      "commodity_label": COMMODITY_LABELS.get(q["commodity"]),
                      "before": round(q["before"], 1),
                      "after": round(q["after"], 1),
                      "capacity": round(q["capacity"], 1)}
                     for q in stranded[:10]],
        "impact": [impact_row(e) for e in hurt[:12]],
        "helped": [impact_row(e) for e in helped[:5]],
        "reroutes": {
            "counts": kinds,
            "volume_rerouted": round(d.volume_rerouted, 1),
            "freight_delta": round(d.freight_delta, 1),
            "top": [{"commodity_label": COMMODITY_LABELS.get(r["commodity"]),
                     "direction": (r["direction_after"]
                                   or r["direction_before"]),
                     "kind": r["kind"],
                     "before": round(r["before"], 1),
                     "after": round(r["after"], 1),
                     "delta": round(r["delta"], 1)}
                    for r in top_reroutes],
        },
        "explainers": {
            "impact": IMPACT_EXPLAINER,
            "reroute": REROUTE_EXPLAINER,
            "dual": DUAL_EXPLAINER,
            "rent": RENT_EXPLAINER,
            "premium": PREMIUM_EXPLAINER,
            "tranche": TRANCHE_EXPLAINER,
        },
    }


def shock_view_model(world, base_sol, shocked_world, shocked_sol, d,
                     actions, scenario, restriction):
    """Everything the console needs after an apply: the shocked world drawn
    like any world (same width scale as the baseline, so only real changes
    change an arc), the delta arcs, before/after enrichment on every panel,
    and the impact report — all as data, none of it computed in JS."""
    vmax = max((f["volume"] for f in list(base_sol.flows)
                + list(shocked_sol.flows)), default=0.0)
    vm = view_model(shocked_world, shocked_sol, vmax=vmax)

    # tag each shocked arc with how it changed, for tooltips
    by_key = {(r["edge"], r["commodity"]): r for r in d.flow_changes}
    for a in vm["arcs"]:
        r = by_key.get((a["edge"], a["commodity"]))
        a["kind"] = r["kind"] if r else "unchanged"
        a["before"] = round(r["before"], 2) if r else a["volume"]

    # chokepoint badges learn their before-state and closure
    cp_change = {c["chokepoint"]: c for c in d.chokepoint_changes}
    for cp in vm["chokepoints"]:
        c = cp_change[cp["id"]]
        cp["closed"] = c["closed"]
        cp["pct_before"] = round(c["utilization_before"] * 100, 1)
        cp["binding_now"] = c["binding_now"]
        if c["closed"]:
            cp["level"] = "closed"
    for cp_id, panel in vm["chokepoint_panel"].items():
        c = cp_change[cp_id]
        panel["change"] = {
            "closed": c["closed"],
            "used_before": round(c["used_before"], 1),
            "utilization_before": round(c["utilization_before"], 4),
            "rent_before": round(c["rent_before"], 4),
            "rent_after": round(c["rent_after"], 4),
            # a closed chokepoint's capacity dual: what reopening it for
            # one tonne would save the world
            "reopen_saving": round(c["rent_after"], 2) if c["closed"] else None,
        }

    # node panels learn before -> after prices and shortages
    price_change = {(p["node"], p["commodity"]): p for p in d.price_changes}
    short_change = {(s["node"], s["commodity"]): s
                    for s in d.shortage_changes}
    for nid, panel in vm["panel"].items():
        for c, entry in panel["commodities"].items():
            pc = price_change.get((nid, c))
            sc = short_change.get((nid, c))
            entry["change"] = {
                "comparable": bool(pc and pc["comparable"]),
                "price_before": (round(pc["before"], 2)
                                 if pc and pc["comparable"] else None),
                "price_delta": (round(pc["delta"], 2)
                                if pc and pc["comparable"] else None),
                "shortage_before": round(sc["before"], 2) if sc else 0.0,
            }

    vm["delta_arcs"] = _delta_arcs(world, d, base_sol, shocked_sol)
    vm["report"] = _report(world, d, actions, scenario, restriction,
                           shocked_sol=shocked_sol,
                           carrying_charge=getattr(shocked_sol,
                                                   "carrying_charge", 0.0))
    return vm
