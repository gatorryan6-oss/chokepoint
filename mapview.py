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
import json
import math
import pathlib

from engine.ranges import price_range
from engine.solve import (DUAL_EXPLAINER, FORESIGHT_EXPLAINER,
                          GRAIN_PRICE_EXPLAINER, GRAIN_PRICE_LABEL,
                          RANGE_EXPLAINER,
                          PREMIUM_EXPLAINER, RENT_EXPLAINER, STORE_EXPLAINER,
                          TRANCHE_EXPLAINER)

CANVAS_W, CANVAS_H = 1240, 700
# M83: the map FILLS its canvas. The dataset's nodes occupy only x 19-88 and
# y 17-78 of the 0-100 square, so drawing the whole square left the map in
# the middle half of its frame. These are the drawn extents and the room
# kept around them for labels (left, top, right, bottom). Display only.
XY_X, XY_Y = (19.0, 88.0), (17.0, 78.0)
MARGIN_L, MARGIN_T, MARGIN_R, MARGIN_B = 62, 38, 88, 62
EPS = 1e-9

COMMODITY_LABELS = {"crude_oil": "Crude oil", "lng": "LNG", "grain": "Grain"}

# M49: the console's default dread, and it is a MEASUREMENT, not a
# preference — the implied per-month hazard M48 extracted by asking what
# renewing fear holds the world's LNG at the observed winter level
# (snapshots/rolling_scorecard.json). It lives here rather than in the
# template because every on-screen number starts life in this file (the
# M4 rule); M41 hardcoded its 10.3% in the markup, which is the older
# habit. IMPLIED, model- and event-conditional, and never written into
# the dataset as fact. M70.5: READ FROM THE SCORECARD, as the fear below
# is — M62.5 left this one hardcoded ("stale only in the fifth
# decimal"), and one data round later it was 5.93% on screen against a
# measured 5.87%. The fallback is used only when the artifact is missing.
IMPLIED_HAZARD_FALLBACK = 0.05932


def _implied_hazard():
    card = (pathlib.Path(__file__).resolve().parent / "snapshots"
            / "rolling_scorecard.json")
    try:
        lo, hi = json.loads(card.read_text(encoding="utf-8"))[
            "implied_hazard_interval"]
        return (lo + hi) / 2
    except (OSError, KeyError, ValueError, TypeError):
        return IMPLIED_HAZARD_FALLBACK


IMPLIED_HAZARD = _implied_hazard()

# M62: the console's default FEAR, and it is the same KIND of number as
# the dread above — M40's one-shot implied probability
# (snapshots/fear_scorecard.json). It is READ FROM THE SCORECARD rather
# than written here, which is the third time this project has been bitten
# by a hardcoded copy of a measured figure: M41 put 10.3% in the markup
# when M40 had just measured 0.10327, and M53/M57/M58.5/M58.6 then moved
# it to 0.10229, 0.17437, 0.17124 and 0.17358 with nobody updating the
# console — so the page went on calling 17.4% "10.3%, the implied fear".
# (The same habit left a stale IMPLIED_P in tools/m60_probe.py, caught in
# the same session.) A MEASURED figure belongs to the artifact that
# measured it; the fallback below is used only when that artifact is
# missing. Implied, model- and event-conditional, never written into the
# dataset as fact.
IMPLIED_FEAR_FALLBACK = 0.17358


def _implied_fear():
    card = (pathlib.Path(__file__).resolve().parent / "snapshots"
            / "fear_scorecard.json")
    try:
        return json.loads(card.read_text(encoding="utf-8"))[
            "implied_p_midpoint"]
    except (OSError, KeyError, ValueError):
        return IMPLIED_FEAR_FALLBACK


IMPLIED_FEAR = _implied_fear()

# M75: the console's default RISK WEIGHT, and the alpha it is read at —
# the M74 backtest's quoted row (the risk weight at which a planner who
# fears a 10% chance holds what japan held), READ from
# snapshots/risk_scorecard.json, never written here (the M62.5 rule,
# applied before it can be broken). The fallback is used only when the
# artifact is missing. Model- and event-conditional, never a measured
# preference of any planner.
IMPLIED_RISK_WEIGHT_FALLBACK = 0.056
RISK_ALPHA_FALLBACK = 0.9


def _implied_risk():
    card = (pathlib.Path(__file__).resolve().parent / "snapshots"
            / "risk_scorecard.json")
    try:
        doc = json.loads(card.read_text(encoding="utf-8"))
        return (float(doc["d_curve"]["quoted"]["l_at_p_0.10"]["implied_l"]),
                float(doc["event"]["alpha"]))
    except (OSError, KeyError, ValueError, TypeError):
        return IMPLIED_RISK_WEIGHT_FALLBACK, RISK_ALPHA_FALLBACK


IMPLIED_RISK_WEIGHT, RISK_ALPHA = _implied_risk()

# Perpendicular offset (px) per commodity, so three flows on one lane read
# as three parallel metro lines rather than one smear.
# M83: 12 rather than 5, because the bands are now OPAQUE — the offset has to
# clear half of the widest crude band or grain would hide the oil under it.
LANE_OFFSET = {"crude_oil": 0.0, "lng": 12.0, "grain": -12.0}

# M83: which way "sideways" is at each strait (a unit vector, y downward).
# One direction per strait, shared by every lane through it, so the three
# commodities run side by side down a shared corridor. Before this each lane
# used its own end-to-end direction, so two lanes through Malacca could shift
# opposite ways and cross. Each is the across-the-water direction, averaged
# between the way in and the way out. Display only, like DISPLAY_NUDGE.
STRAIT_SIDE = {
    "hormuz": (-0.34, 0.94),
    "malacca": (0.57, 0.82),
    "suez": (-0.97, 0.24),
    "bab_el_mandeb": (-0.43, 0.90),
    "bosphorus": (-1.0, 0.0),
    "panama": (-0.71, 0.71),
    # M101: a terminal, not a strait; only crude passes it, so the side
    # never has to separate two cargoes. Across the lane out of Canada.
    "westridge": (0.0, 1.0),
}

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
    "saudi_red_sea": "Yanbu",
    "europe_nw": "Europe NW",
    "europe_med": "Europe Med",
    "united_kingdom": "UK",
    "uae": "UAE",
}
CP_SHORT_NAMES = {
    "saudi_red_sea": "Yanbu",
    "hormuz": "Hormuz", "suez": "Suez", "malacca": "Malacca",
    "bab_el_mandeb": "Bab el-Mandeb", "panama": "Panama",
    "bosphorus": "Bosphorus", "westridge": "Westridge",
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

MAX_ARC_WIDTH = 15.0   # px, for the single biggest flow on the map
MIN_ARC_WIDTH = 2.0    # px, so the smallest real flow is still a line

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
    fx = (x - XY_X[0]) / (XY_X[1] - XY_X[0])
    fy = (y - XY_Y[0]) / (XY_Y[1] - XY_Y[0])
    return (MARGIN_L + fx * (CANVAS_W - MARGIN_L - MARGIN_R),
            MARGIN_T + fy * (CANVAS_H - MARGIN_T - MARGIN_B))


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
        sides = [STRAIT_SIDE.get(cp, perp) for cp in cps]
        points = ([points[0]]
                  + [(x + sx * offset, y + sy * offset)
                     for (x, y), (sx, sy) in zip(points[1:-1], sides)]
                  + [points[-1]])
        if len(points) == 2:
            # a straight lane bows gently instead, so parallel commodities
            # separate: quadratic through an offset midpoint
            mid = ((points[0][0] + points[1][0]) / 2 + perp[0] * offset * 2,
                   (points[0][1] + points[1][1]) / 2 + perp[1] * offset * 2)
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
                "range": _range(price_range(p)),
            },
            # M93: what a price is measured FROM. Grain only: its prices can
            # dip below zero, and the panel has to say what zero is.
            "price_label": GRAIN_PRICE_LABEL if c == "grain" else None,
            "price_note": GRAIN_PRICE_EXPLAINER if c == "grain" else None,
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
                 "unmet": round(t["unmet"], 2),
                 # M77: the sourced BAND a value was argued inside (M70's
                 # crude core, M76's LNG switchable) — read off the
                 # dataset leaf, so the panel can say "bracketed" where
                 # the value itself is still a recollection. None where
                 # no band is carried.
                 "band": _tranche_band(node, c, t["tranche"])}
                for t in sol.shortage_detail_at(node.id, c)],
            # M27: the clock, on the panel. Twelve figures, numbers only —
            # the redesign stays deferred, so no new chart machinery — and
            # the full curve stays queryable in `period_prices`.
            "price_strip": (_price_strip(sol, node.id, c)
                            if sol.periods > 1 else []),
            "stores": (_stock_lines(world, sol, node, c)
                       if sol.periods > 1 else []),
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
        # M27: how full this strait ran in each month. Utilization is a
        # RATIO, so it is the one figure on a scrubbed panel that needs no
        # annualizing — used and capacity are both per-month and the ratio
        # is the same number either way.
        "utilization_by_month": [
            {"month": u["month"],
             "used": round(u["used"] * sol.periods, 1),
             "capacity": round(u["capacity"] * sol.periods, 1),
             "utilization": round(u["utilization"], 4),
             "pct": round(u["utilization"] * 100, 1),
             "congestion_rent": round(u["congestion_rent"], 4)}
            for u in sorted((u for u in sol.period_utilizations
                             if u["chokepoint"] == cp.id),
                            key=lambda u: u["month"])
        ] if sol.periods > 1 else [],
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


def view_model(world, sol, solve_ms=None, vmax=None, with_months=True):
    """Everything the map page needs, as one JSON-friendly dict.

    `vmax` fixes the volume that gets the maximum arc width. The baseline
    page leaves it None (the biggest baseline flow); a shocked view passes
    the max across BOTH solves, so an arc keeps the same width before and
    after unless its volume actually changed.

    `with_months=False` is used by `shock_view_model`, which needs its
    delta arcs built before the per-month layers can reference them; it
    builds `months` itself, once, rather than paying for two passes."""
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
        r = round(5.0 + 9.0 * math.sqrt(t / tmax), 1)
        side, dy = LABEL_POS.get(n.id, ("middle", 0))
        if dy == "above":
            label_x, label_y = 0, -(r + 6)
        elif dy == "below":
            # below the dot but left-aligned at its edge, for a wide label
            # that must not spill sideways into a neighbour
            label_x, label_y = -r, r + 15
        elif side == "middle":
            label_x, label_y = 0, r + 15
        else:
            label_x = (r + 6) if side == "start" else -(r + 6)
            label_y = 4.5 + dy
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
            "label_y": -17 if cp.id in CP_LABEL_ABOVE else 27,
            "x": round(x, 1), "y": round(y, 1),
            "used": round(u["used"], 1),
            "capacity": round(u["capacity"], 1),
            "utilization": round(u["utilization"], 4),
            "pct": round(u["utilization"] * 100, 1),
            "congestion_rent": round(u["congestion_rent"], 4),
            # M101: a TERMINAL never takes the "high" level, because
            # "high" prints in the alarm colour and red may not appear on
            # the undisturbed map. Westridge runs full in an ordinary year
            # (one terminal, and the model fills it); the figure beside it
            # still says 100%.
            "level": ("high" if u["utilization"] >= 0.8
                      and getattr(cp, "kind", "strait") == "strait" else
                      "mid" if u["utilization"] >= 0.5 else "low"),
            "kind": getattr(cp, "kind", "strait"),
            "capacity_basis": cp.capacity_basis,
        })

    moved = {c: round(sum(f["volume"] for f in sol.flows
                          if f["commodity"] == c), 1)
             for c in sorted(world.commodities)}

    vm = {
        "canvas": {"w": CANVAS_W, "h": CANVAS_H},
        # M43: absence drawn — populated by shock_view_model (a baseline
        # has nothing to ghost); present here so every consumer may index.
        "ghost_arcs": [],
        "meta": {
            "baseline_year": world.raw.get("baseline_year"),
            "unit": world.raw.get("unit"),
            "total_cost": round(sol.total_cost, 1),
            "shortage_total": round(sum(s["volume"]
                                        for s in sol.shortages), 2),
            "solve_ms": None if solve_ms is None else round(solve_ms),
            "tie_broken": sol.tie_broken,
            "moved": moved,
            # M102: a region is a node that produces or uses something.
            # Yanbu is a pipe's end and is not counted as one.
            "n_nodes": sum(1 for n in world.nodes
                           if any(n.production.values())
                           or any(n.consumption.values())),
            "n_edges": len(world.edges),
            # M102: straits only; Westridge is a loading terminal and is
            # counted beside them, not among them.
            "n_chokepoints": sum(1 for c in world.chokepoints
                                 if getattr(c, "kind", "strait") == "strait"),
            "n_terminals": sum(1 for c in world.chokepoints
                               if getattr(c, "kind", "strait") != "strait"),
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
            "range": RANGE_EXPLAINER,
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
            # M27: the clock's own two warnings, taken from engine/solve.py
            # so the console and the CLI cannot drift apart.
            "foresight": FORESIGHT_EXPLAINER,
            "store": STORE_EXPLAINER,
            "annualized": (
                "A month's arcs are drawn at their ANNUALIZED rate (x12), so "
                "they share the baseline's width scale and an arc only "
                "changes width when the world's actual rate of shipping "
                "changed. Stock levels are never annualized — a level is "
                "tonnes held, not tonnes per year."),
        },
        "commodity_labels": COMMODITY_LABELS,
        "periods": sol.periods,
        "implied_hazard_pct": IMPLIED_HAZARD * 100.0,
        "implied_fear_pct": IMPLIED_FEAR * 100.0,
        "implied_risk_weight_pct": IMPLIED_RISK_WEIGHT * 100.0,
        "risk_alpha_pct": RISK_ALPHA * 100.0,
    }
    if with_months and sol.periods > 1:
        vm["months"] = months_view(world, sol, vmax, vm)
    return vm


# ===================================================================== #
#  M27 — the clock on screen
# ===================================================================== #
#
# THE ONE RULE THAT MAKES A SCRUBBER READABLE: a drawn month's flows are
# ANNUALIZED (x T). A month's tonnage is 1/T of an annual one, so drawing
# it raw would collapse every arc on the map to its minimum width the
# instant the scrubber moved, and the eye would read that as the world
# shutting down. Multiplying back by T puts each month on the SAME scale
# the baseline map is drawn in, so an arc's width changes only when the
# world's actual rate of shipping changed — which is the only comparison a
# scrubber is for.
#
# LEVELS ARE NEVER ANNUALIZED. Stock is Mt held, not Mt per year; scaling
# it by twelve would be nonsense. Flows are rates and get x T; stock
# levels, draws and fills are reported as themselves. Months of cover
# divides a level by a monthly rate (annual consumption / T) and so comes
# out in months, which is the unit policymakers actually quote.

def _rows_by_month(rows, periods):
    out = {m: [] for m in range(1, periods + 1)}
    for r in rows:
        out.setdefault(r["month"], []).append(r)
    return out


def month_arcs(world, sol, rows, vmax):
    """Arcs for ONE month, on the annual scale. `rows` are that month's
    `period_flows` records, which carry the same keys an annual flow does
    plus `month`, so the M4 geometry is reused unchanged."""
    arcs = []
    T = sol.periods
    for f in sorted(rows, key=lambda f: -f["volume"]):
        annual = f["volume"] * T
        if annual <= EPS:
            continue
        arcs.append({
            "edge": f["edge"],
            "mode": world.edge(f["edge"]).mode,
            "commodity": f["commodity"],
            "commodity_label": COMMODITY_LABELS.get(f["commodity"]),
            "from": f["from"], "from_name": world.node(f["from"]).name,
            "to": f["to"], "to_name": world.node(f["to"]).name,
            # the month's own tonnage AND the annualized rate, both named,
            # because a scrubbed map shows one and a panel may quote the
            # other and the two must never be silently interchangeable
            "volume_month": round(f["volume"], 3),
            "volume": round(annual, 2),
            "freight": round(f["cost"] * T, 1),
            "via": [world.chokepoint(cp).name for cp in f["chokepoints"]],
            "width": _width(annual, vmax),
            "path": _rounded_path(arc_points(world, f)),
        })
    return arcs


def month_nodes(world, sol, month, base_nodes, short_rows):
    """The node layer for one month. Only `has_shortage` varies with the
    calendar — position and radius are facts about the dataset, not the
    solve — so the geometry is copied rather than recomputed."""
    short = {s["node"] for s in short_rows if s["volume"] > EPS}
    out = []
    for n in base_nodes:
        out.append(dict(n, has_shortage=n["id"] in short))
    return out


def month_chokepoints(world, sol, base_cps, util_rows, closed_ids=()):
    """The chokepoint layer for one month: same badges, that month's fill."""
    by_id = {u["chokepoint"]: u for u in util_rows}
    out = []
    for cp in base_cps:
        u = by_id.get(cp["id"])
        if u is None:
            out.append(dict(cp))
            continue
        closed = cp["id"] in closed_ids or u["capacity"] <= EPS
        out.append(dict(
            cp,
            used=round(u["used"] * sol.periods, 1),
            capacity=round(u["capacity"] * sol.periods, 1),
            utilization=round(u["utilization"], 4),
            pct=round(u["utilization"] * 100, 1),
            congestion_rent=round(u["congestion_rent"], 4),
            closed=closed,
            level=("closed" if closed else
                   "high" if u["utilization"] >= 0.8
                   and cp.get("kind", "strait") == "strait" else
                   "mid" if u["utilization"] >= 0.5 else "low"),
        ))
    return out


def _lane_geometry(world, *flow_sets):
    """Arc geometry per (lane, commodity), built ONCE from real flow
    records and reused for all twelve months — a lane's shape is a fact
    about the dataset, not about the calendar.

    It has to come from flow records rather than from the change records
    it will be used with: `period_flow_changes` carries `edge` and
    `commodity` but no `from`/`to`, since a change is about a lane rather
    than about a shipment. Earlier sets win, so the shocked world's own
    direction is preferred and a lane that stopped running entirely still
    finds its old shape."""
    geom = {}
    for flows in flow_sets:
        for f in flows:
            key = (f["edge"], f["commodity"])
            if key in geom or f.get("from") is None:
                continue
            geom[key] = {
                "from_name": world.node(f["from"]).name,
                "to_name": world.node(f["to"]).name,
                "via": [world.chokepoint(cp).name for cp in f["chokepoints"]],
                "path": _rounded_path(arc_points(world, f)),
            }
    return geom


def month_delta_arcs(world, d, month, dmax, geom):
    """The changes-only layer for one month, from `d.period_flow_changes`.
    Same geometry and the same classes as the annual delta layer, so
    scrubbing the 'changes only' view stays the same picture.

    Volumes are annualized like every other drawn flow, so a month's
    change and the annual change share one width scale."""
    T = max(d.periods, 1)
    rows = [r for r in d.period_flow_changes
            if r["month"] == month and abs(r["delta"]) * T > 1e-6]
    arcs = []
    for r in sorted(rows, key=lambda r: -abs(r["delta"])):
        g = geom.get((r["edge"], r["commodity"]))
        if g is None:
            continue
        cls = ("rev" if r["kind"] == "reversed"
               else "up" if r["delta"] > 0 else "down")
        arcs.append({
            "edge": r["edge"],
            "commodity": r["commodity"],
            "commodity_label": COMMODITY_LABELS.get(r["commodity"]),
            "cls": cls,
            "kind": r["kind"],
            "from_name": g["from_name"], "to_name": g["to_name"],
            "before": round(r["before"] * T, 2),
            "after": round(r["after"] * T, 2),
            "delta": round(r["delta"] * T, 2),
            "via": g["via"],
            "width": (_width(abs(r["delta"]) * T, dmax) if dmax
                      else MIN_ARC_WIDTH),
            "path": g["path"],
        })
    return arcs


def months_view(world, sol, vmax, base_vm, d=None, base_sol=None):
    """One drawable view per month, plus the measured question the console
    actually needs answered: ARE the months different at all?

    `stationary` is MEASURED, never assumed — the largest gap between any
    month's flows and month 1's. On the undisturbed world it comes back
    True and the page can ship ONE layer set instead of twelve; on a
    shocked world it comes back False and all twelve are rendered. Nothing
    here decides that by asking whether a scenario exists; it looks at the
    numbers.

    THE TOLERANCE IS SOLVER NOISE, and it is a measurement rather than a
    preference. M24 established the undisturbed twelve-month world as
    stationary with a tonnage spread of 3.65e-07 Mt across the months —
    below the project's own "one tonne a year" floor (1e-6 Mt), which is
    where M24 already found a lane straddling the EPS threshold. So the
    bar is 1e-6 and not the 1e-9 used for exact identities. The raw
    measurement rides along as `stationary_drift` either way, so the flag
    can never hide the number it was derived from.
    """
    STATIONARY_TOL = 1e-6
    T = sol.periods
    flows = _rows_by_month(sol.period_flows, T)
    shorts = _rows_by_month(sol.period_shortages, T)
    utils = _rows_by_month(sol.period_utilizations, T)

    # measure stationarity against month 1, on the flows the map draws
    def key(rows):
        return {(f["edge"], f["commodity"], f["direction"]): f["volume"]
                for f in rows}
    first = key(flows.get(1, []))
    drift = 0.0
    for m in range(2, T + 1):
        other = key(flows.get(m, []))
        for k in set(first) | set(other):
            drift = max(drift, abs(first.get(k, 0.0) - other.get(k, 0.0)))
    stationary = drift <= STATIONARY_TOL

    closed_ids = set()
    for cp in base_vm.get("chokepoints", []):
        if cp.get("closed"):
            closed_ids.add(cp["id"])

    geom, dmax = {}, 0.0
    if d is not None:
        geom = _lane_geometry(world, sol.period_flows,
                              (base_sol.period_flows if base_sol else []),
                              sol.flows,
                              (base_sol.flows if base_sol else []))
        dmax = max((abs(r["delta"]) * T for r in d.period_flow_changes),
                   default=0.0)

    months = []
    for m in range(1, T + 1):
        entry = {
            "month": m,
            "arcs": month_arcs(world, sol, flows.get(m, []), vmax),
            "nodes": month_nodes(world, sol, m, base_vm["nodes"],
                                 shorts.get(m, [])),
            "chokepoints": month_chokepoints(world, sol, base_vm["chokepoints"],
                                             utils.get(m, []), closed_ids),
            "delta_arcs": (month_delta_arcs(world, d, m, dmax, geom)
                           if d is not None else []),
        }
        entry["meta"] = {
            "moved": {c: round(sum(f["volume"] for f in entry["arcs"]
                                   if f["commodity"] == c), 1)
                      for c in sorted(world.commodities)},
            "unmet": round(sum(s["volume"] for s in shorts.get(m, [])), 2),
            "stock": round(sum(r["closing"] for r in sol.stock_levels
                               if r["month"] == m), 1),
            "drawn": round(sum(r["draw"] for r in sol.stock_levels
                               if r["month"] == m), 2),
        }
        months.append(entry)
    return {"periods": T, "stationary": stationary,
            "stationary_drift": drift, "labels": _month_labels(world, T),
            "months": months}


_MONTH_NAMES = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _month_labels(world, T):
    """The months' NAMES — where the dataset has earned them (M33).

    M27 refused month names because the dataset made no calendar claim,
    and inventing "March" for period 3 would have been a claim the data
    does not make. M31's `calendar_origin` IS the dataset making that
    claim (harvest profiles and dated store openings are phase-sensitive,
    so the loader requires it of any seasonal dataset), and this reverses
    M27's decision deliberately, per the Phase 6 kickoff's decision 5:
    names only if an origin landed as data. A world without an origin
    returns None and the console says "month 3" exactly as before."""
    origin = getattr(world, "calendar_origin", None)
    if not origin:
        return None
    m0 = int(origin[5:7])
    return [_MONTH_NAMES[(m0 - 1 + i) % 12] for i in range(T)]


def _tranche_band(node, commodity, label):
    """The band on a tranche leaf, as the loader carried it (floor,
    ceiling, their sources), or None. The value's own provenance is on
    the leaf too; the panel shows the band so a recollection the record
    brackets reads as bracketed rather than as a bare number."""
    for t in (node.tranches or {}).get(commodity, []) or []:
        if t.get("label") == label and t.get("band"):
            b = t["band"]
            return {"floor": round(float(b["floor"]), 2),
                    "ceiling": round(float(b["ceiling"]), 2),
                    "floor_src": b.get("floor_src"),
                    "ceiling_src": b.get("ceiling_src")}
    return None


def _range(ends, places=2):
    """A price range for the screen, or None (M94.5). Ends that round to the
    same figure are shown as that one figure."""
    if not ends:
        return None
    low, high = (round(v + 0.0, places) + 0.0 for v in ends)
    return [low, high] if high > low else None


def _price_strip(sol, node_id, commodity):
    """Twelve figures, numbers only. The Phase 5 spec is explicit that no
    new chart machinery arrives while the visual redesign stays deferred —
    the full curve stays queryable in `period_prices`."""
    rows = sorted((p for p in sol.period_prices
                   if p["node"] == node_id and p["commodity"] == commodity),
                  key=lambda p: p["month"])
    # M31: each month carries its DEMAND beside its price, because the
    # annual price is the demand-share-weighted mean of the strip (the
    # M30 identity) and the panel must ship everything that identity
    # needs — a strip that averaged plainly would quote a different
    # price than the figure above it wherever a profile shapes the year.
    return [{"month": p["month"],
             "price": round(p["price"], 2) if p["determinate"] else None,
             "demand": round(p["demand"], 4),
             "determinate": bool(p["determinate"]),
             "range": _range(price_range(p))}
            for p in rows]


def _stock_lines(world, sol, node, commodity):
    """Opening -> closing, draw and fill, by month — plus months of cover.

    Months of cover is the level divided by that month's CONSUMPTION RATE
    (annual demand / T), which is the figure policymakers quote and the one
    M24's curation was checked against (US crude 1.7 months, Japan 3.7,
    China grain 7.6). Where a node holds stock but consumes none of that
    commodity the ratio is undefined rather than infinite, and says so."""
    stores = (node.stores or {}).get(commodity) or []
    if not stores:
        return []
    T = sol.periods
    monthly_demand = node.consumption.get(commodity, 0.0) / T
    out = []
    for st in stores:
        rows = sorted((r for r in sol.stock_levels
                       if r["node"] == node.id and r["commodity"] == commodity
                       and r["store"] == st.label),
                      key=lambda r: r["month"])
        # M55: the mandate on the panel, server-computed (the M4 rule).
        # The shadow price is the ATTRIBUTED dual (the M51 rule: the
        # column dual belongs to whichever bound governs, so a raw dual
        # would price the law at the year-end rebuild's cost in
        # December). Shown per month where the mandate BINDS; the
        # Solution's store_floor_duals is empty on solves that do not
        # extract lower marginals, and the panel then shows the mandate
        # without prices rather than inventing them.
        obligation = None
        ob = getattr(st, "obligation", None)
        if ob is not None:
            fd = {r["month"]: r for r in
                  getattr(sol, "store_floor_duals", [])
                  if r["node"] == node.id and r["commodity"] == commodity
                  and r["store"] == st.label}
            level = st.obligation_level
            obligation = {
                "days": ob.get("days"),
                "basis": ob.get("basis"),
                "src": ob.get("src"),
                "level": round(level, 3),
                # M97: the fuel use the days count against, where the law's
                # base is not this node's demand (refineries also export)
                "home_use": (round(ob["home_use"]["value"], 1)
                             if ob.get("home_use") else None),
                "binds_by_month": [
                    {"month": r["month"],
                     "binds": abs(r["closing"] - level) < 1e-6
                              and level > r["floor"] - 1e-9,
                     "shadow_price": (round(fd[r["month"]]["mandate_dual"], 2)
                                      if r["month"] in fd else None)}
                    for r in rows],
            }
        out.append({
            "store": st.label,
            "capacity": round(st.capacity, 2),
            "opening": round(st.initial, 2),
            "carry_cost": round(st.carry_cost, 2),
            "src": st.src,
            "obligation": obligation,
            "headroom": round(st.capacity - st.initial, 2),
            "per_month": [
                {"month": r["month"],
                 "opening": round(r["opening"], 2),
                 "closing": round(r["closing"], 2),
                 "draw": round(r["draw"], 3),
                 "fill": round(r["fill"], 3),
                 "floor": round(r["floor"], 2),
                 "months_of_cover": (round(r["closing"] / monthly_demand, 1)
                                     if monthly_demand > EPS else None)}
                for r in rows],
        })
    return out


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


def _cargo(commodity):
    """A commodity inside a sentence: "crude oil", "grain", "LNG"."""
    label = COMMODITY_LABELS.get(commodity, commodity)
    return label if label.isupper() else label.lower()


def _lane_name(world, edge_id):
    e = world.edge(edge_id)
    return (f"{world.node(e.frm).name} – {world.node(e.to).name}"
            + (" (pipeline)" if e.mode == "pipeline"
               else " (overland)" if e.mode == "overland" else ""))


def _action_text(world, a):
    """One scenario action as a plain-English line for the console, with
    the months it covers when it does not cover the whole year (M98: a
    four-month closure used to read like a permanent one here)."""
    names = (_month_labels(world, world.periods)
             or [f"month {m + 1}" for m in range(world.periods)])
    if a["kind"] == "store_authorization":
        what = _cargo(a["commodity"])
        return (f"{world.node(a['target']).name}: may release up to "
                f"{a['value']:,.1f} Mt of stored {what} from "
                f"{names[a['from'] - 1]} on; whether it does is the "
                "solver's choice")
    text = _change_text(world, a)
    span = a.get("periods")
    if not span:
        return text
    start, end = (names[m - 1] for m in span)
    return f"{text}, {start} to {end}" if end != start else f"{text}, {start} only"


def _change_text(world, a):
    """What changed, without its months."""
    if a["kind"] == "chokepoint_contest":
        name = world.chokepoint(a["target"]).name
        prem = ", ".join(
            f"{_cargo(c)} +{v:,.1f}/t"
            for c, v in a["premiums_per_tonne"].items())
        return (f"{name}: CONTESTED — war-risk severity {a['value']:.2f} "
                f"({prem})")
    if a["kind"] == "chokepoint_capacity":
        name = world.chokepoint(a["target"]).name
        tail = "CLOSED" if a["value"] <= EPS else f"{a['value']:,.1f} Mt/yr"
        return f"{name}: capacity {a['was']:,.1f} → {tail}"
    if a["kind"] == "edge_commodity":
        return (f"{_lane_name(world, a['target'])}: "
                f"CLOSED to {_cargo(a['commodity'])}, open to the rest")
    if a["kind"] == "edge_capacity":
        head = "uncapped" if a["was"] is None else f"{a['was']:,.1f}"
        tail = "CLOSED" if a["value"] <= EPS else f"{a['value']:,.1f} Mt/yr"
        return f"{_lane_name(world, a['target'])}: capacity {head} → {tail}"
    return (f"{world.node(a['target']).name}: {_cargo(a['commodity'])} {a['kind']} "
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


def _ghost_arcs(world, d, base_sol, vmax):
    """M43: absence, drawn. A lane that carried cargo in the baseline and
    carries none in the shocked world prints as a hatched ghost band along
    its OLD route at its OLD width (the shared vmax, so the ghost is the
    exact width the cargo used to be). The M3 intent — 'Suez greyed out
    rather than vanish' — finally reaching the lanes themselves. Decoration
    for the shocked view only; the delta view and the report carry the
    numbers, so ghosts take no pointer events and no tooltip."""
    fb = {(f["edge"], f["commodity"]): f for f in base_sol.flows}
    ghosts = []
    for r in d.flow_changes:
        if r["before"] > EPS and r["after"] <= EPS:
            f = fb.get((r["edge"], r["commodity"]))
            if not f:
                continue
            ghosts.append({
                "edge": r["edge"],
                "commodity": r["commodity"],
                "width": _width(r["before"], vmax) if vmax else MIN_ARC_WIDTH,
                "path": _rounded_path(arc_points(world, f)),
            })
    return ghosts


def _report(world, d, actions, scenario, restriction, shocked_sol=None,
            carrying_charge=0.0, carrying_charge_before=0.0):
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
            "extra_cost_range": _range(e["extra_cost_range"], 1),
            "price_after_range": _range(e["worst_price_after_range"]),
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

    # Each bill loses its OWN world's rent. A shock moves the stock, so the
    # two rents differ (M31), and until M98 the baseline was charged the
    # shocked one: one undisturbed world read as many different freights.
    _carry = float(carrying_charge or 0.0)
    _freight_before = d.total_cost_before - float(carrying_charge_before or 0.0)
    _freight_after = d.total_cost_after - _carry
    return {
        "scenario_name": scenario.get("name") or "(unnamed)",
        "actions": [_action_text(world, a) for a in actions],
        "is_restriction": restriction,
        "monotonic_ok": (d.total_cost_delta >= -1e-6) if restriction else None,
        # M24: the bill is no longer all freight. With the world's tanks in
        # the dataset, most of it is RENT on stock nobody has authorised
        # anyone to touch — 57% of the baseline at M24 — and that part
        # hardly moves with a shock, so it inflates the denominator of
        # `pct`. The decomposition therefore lives here,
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
            # Not rounded to the shown digit: 7.549 went to 7.55 here and then
            # to 7.6 on the page, where the terminal prints 7.5 (M98).
            "pct": round(d.total_cost_pct * 100, 6),
            "carrying_charge": round(_carry, 1),
            "freight_before": round(_freight_before, 1),
            "freight_after": round(_freight_after, 1),
            "freight_pct": round(
                100.0 * (_freight_after - _freight_before) / _freight_before, 2)
            if abs(_freight_before) > 1e-9 else 0.0,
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
        "timeline": _timeline(d, shocked_sol),
        "explainers": {
            "impact": IMPACT_EXPLAINER,
            "reroute": REROUTE_EXPLAINER,
            "dual": DUAL_EXPLAINER,
            "range": RANGE_EXPLAINER,
            "rent": RENT_EXPLAINER,
            "premium": PREMIUM_EXPLAINER,
            "tranche": TRANCHE_EXPLAINER,
            "foresight": FORESIGHT_EXPLAINER,
            "store": STORE_EXPLAINER,
        },
    }


def _timeline(d, shocked_sol):
    """M27: the impact report's timeline block — WHEN it happened, which is
    the whole reason the world got a clock.

    Deliberately the same four figures the M3/M23 CLI report prints, read
    off the same Diff accessors, so the console and the terminal cannot
    disagree by construction. `None` where there is no clock (or where the
    two solves have different horizons and a month-by-month comparison
    would be meaningless), which is what keeps a single-period result
    exactly the report this project has always shown."""
    if d.periods <= 1 or not d.periods_comparable:
        return None
    worst = d.worst_month()
    moved, unmet, stock, drawn = {}, {}, {}, {}
    T = d.periods
    # NOT annualized, deliberately, and this is the one place on the page
    # where that is true. The map annualizes a month's arcs so widths stay
    # comparable to the baseline's; this table is the CLI's timeline block
    # rendered in the browser, and the checkpoint is that the two agree to
    # the digit. A table that quietly multiplied by twelve would read as
    # the console and the terminal disagreeing.
    for r in d.period_flow_changes:
        moved[r["month"]] = moved.get(r["month"], 0.0) + r["after"]
    for r in d.period_shortage_changes:
        unmet[r["month"]] = unmet.get(r["month"], 0.0) + r["after"]
    for r in d.stock_changes:
        stock[r["month"]] = stock.get(r["month"], 0.0) + r["closing_after"]
        drawn[r["month"]] = drawn.get(r["month"], 0.0) + r["draw_after"]
    return {
        "periods": T,
        "worst_month": (None if worst is None else
                        {"month": worst["month"],
                         "shortage_delta": round(worst["shortage_delta"], 2)}),
        "months_in_shortage": d.months_in_shortage(),
        "stocks_drawn": round(d.stocks_drawn(), 2),
        "net_drawdown": round(d.net_drawdown(), 2),
        "has_stores": bool(stock),
        "rows": [{"month": m,
                  "moved": round(moved.get(m, 0.0), 1),
                  "unmet": round(unmet.get(m, 0.0), 2),
                  "stock": round(stock.get(m, 0.0), 1),
                  "drawn": round(drawn.get(m, 0.0), 2)}
                 for m in range(1, T + 1)],
    }


def shock_view_model(world, base_sol, shocked_world, shocked_sol, d,
                     actions, scenario, restriction):
    """Everything the console needs after an apply: the shocked world drawn
    like any world (same width scale as the baseline, so only real changes
    change an arc), the delta arcs, before/after enrichment on every panel,
    and the impact report — all as data, none of it computed in JS."""
    vmax = max((f["volume"] for f in list(base_sol.flows)
                + list(shocked_sol.flows)), default=0.0)
    vm = view_model(shocked_world, shocked_sol, vmax=vmax, with_months=False)
    # M37: which month the world learned this scenario's truth — None
    # for an ordinary (perfect-foresight) solve, 1..T for a surprise
    # solve. Server-computed like every on-screen number; the JS only
    # shows the badge.
    vm["announced"] = getattr(shocked_sol, "announced", None)
    # M41: the hedge's futures — None for every ordinary solve, the
    # Solution's own branch records for a hedged one (name, probability,
    # branch_month, realized cost, unmet). The badge follows THIS, the
    # server's answer, never the console's inputs.
    vm["contemplated"] = getattr(shocked_sol, "branches", None)
    # M75: the planner's risk preference — None for every solve without
    # one; for a risk-averse hedge the Solution's own parameters and the
    # two figures the objective blends, with the stamp's TEXT built here
    # (the JS computes nothing). A stamp is a caption (DESIGN.md): the
    # decomposition goes on the hover slip, the caption names the tail
    # and the weight. Follows the SERVER's answer, never the inputs.
    risk = getattr(shocked_sol, "risk", None)
    if risk:
        ew = (shocked_sol.branches[1]["effective_weight"]
              if len(shocked_sol.branches) == 2 else None)
        vm["risk"] = {
            "alpha": risk["alpha"], "weight": risk["weight"],
            "objective": shocked_sol.total_cost,
            "expected_cost": shocked_sol.expected_cost,
            "cvar": shocked_sol.cvar,
            "effective_weights": [b["effective_weight"]
                                  for b in shocked_sol.branches],
            "stamp": (f"RISK-AVERSE — the worst {1 - risk['alpha']:.0%} of "
                      f"futures weighted {risk['weight']:.2f}"),
            "detail": (
                f"The bill is the planner's OBJECTIVE: (1 − {risk['weight']:.2f}) × "
                f"expected {shocked_sol.expected_cost:,.1f} + {risk['weight']:.2f} × "
                f"tail {shocked_sol.cvar:,.1f}."
                + (f" With two futures this is the plain hedge at a "
                   f"risk-adjusted probability of {ew:.4f} (M72's theorem)."
                   if ew is not None else "")
                + " A parameter of the question, not a measured preference."),
        }
    else:
        vm["risk"] = None
    # M47/M49: the roll. None for every other mode; for a rolled solve,
    # the hazard the world carried and what each roll committed. Like
    # the two badges above this follows the SERVER's answer — the solve
    # that actually ran — never the console's inputs.
    vm["rolled"] = (
        None if not getattr(shocked_sol, "hazard", None) else {
            "hazard": shocked_sol.hazard,
            "feared_name": getattr(shocked_sol, "feared_name", None),
            "learned_at": getattr(shocked_sol, "learned_at", None),
            "rolls": [{"month": r["month"],
                       "seam_stock": round(r.get("seam_stock") or 0.0, 3)}
                      for r in getattr(shocked_sol, "rolls", [])],
        })

    # M68: the duration belief. None for every solve that was not wrong
    # about the shock's length — including a belief that equals the
    # truth, which M66 delegates to the ordinary solve. Like the three
    # above it follows the SERVER's answer (the Solution's own
    # believed_end / true_end / learned_at), never the console's select,
    # and the stamp's TEXT is built here because the JS computes
    # nothing. Months carry their names where the dataset earned them
    # (M33). `believed_end` is tested first: a ROLLED solve also carries
    # a `learned_at`, and must not light this stamp.
    #
    # TWO texts, because a stamp is a caption and not a paragraph
    # (DESIGN.md, "Stamps"; its siblings run ~60 characters). `stamp`
    # says what happened — the belief, the truth, which way it was
    # wrong. `detail` rides on it as the hover slip and carries the rest:
    # the month it learned, that earlier months are the believed plan,
    # and the phase's honest denominator — the cost of the MISTAKE is
    # this bill against the same shocks with no belief (M66's
    # same-true-window twin), never the change against the baseline,
    # which also contains the shocks themselves.
    believed = None
    if (getattr(shocked_sol, "believed_end", None) is not None
            and getattr(shocked_sol, "learned_at", None) is not None):
        T = getattr(shocked_sol, "periods", 1)
        names = _month_labels(shocked_world, T)
        say = (lambda m: names[m - 1]) if names else (lambda m: f"month {m}")
        b, e, l = (shocked_sol.believed_end, shocked_sol.true_end,
                   shocked_sol.learned_at)
        short = b < e
        verdict = "caught out" if short else "over-prepared"
        believed = {
            "believed_end": b, "true_end": e, "learned_at": l,
            "direction": "too_short" if short else "too_long",
            "stamp": (f"MISJUDGED — expected to end in {say(b)}; "
                      f"{'it ran on to' if short else 'it ended in'} "
                      f"{say(e)}: {verdict}"),
            "detail": (
                f"The world expected these shocks to end in {say(b)}; they "
                f"{'ran on to' if short else 'ended in'} {say(e)}. It was "
                f"{verdict}, learned the truth in {say(l)} — the first "
                "month reality contradicted the belief — and re-planned "
                f"from there. Months before {say(l)} show the plan it "
                "believed, priced by that plan's duals. The cost of the "
                "mistake is this bill less the same shocks' bill with no "
                "belief (its same-true-window twin). The change against "
                "the baseline also contains the shocks themselves, and a "
                "world told the believed window from the start is a "
                "different event."),
        }
    vm["believed"] = believed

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
    vm["ghost_arcs"] = _ghost_arcs(world, d, base_sol, vmax)
    vm["report"] = _report(world, d, actions, scenario, restriction,
                           shocked_sol=shocked_sol,
                           carrying_charge=getattr(shocked_sol,
                                                   "carrying_charge", 0.0),
                           carrying_charge_before=base_sol.carrying_charge)
    # Built here rather than inside view_model because the per-month delta
    # layer needs the diff, and building it twice would double the cost of
    # every shock for nothing.
    if shocked_sol.periods > 1:
        vm["months"] = months_view(world, shocked_sol, vmax, vm, d=d,
                                   base_sol=base_sol)
    return vm
