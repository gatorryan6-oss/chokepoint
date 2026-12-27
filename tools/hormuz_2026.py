"""hormuz_2026.py — what does a clock change about the contested strait?

Run:
    python tools/hormuz_2026.py            score, write the records
    python tools/hormuz_2026.py --show     score, write, and print the tables
    python tools/hormuz_2026.py --out PATH write somewhere else

WHY THIS EXISTS (Phase 5, M26)
`scenarios/hormuz_2026_timed.json` takes the frozen contested backtest's
ops — values untouched — and gives them the sourced March-June 2026 window.
Three things are scored, and a fourth is inherited from M25:

  (i)   CRUDE BRIDGING, against the honest denominator,
  (ii)  the LNG ASYMMETRY — does a clock close the Phase 4 overshoot, or
        merely date it,
  (iii) the FORWARD CURVE — contested months dear, reopened months cheap,
        spreads obeying the carry identity, read off the duals,
  (iv)  the DRAWDOWN SHAPE. M25 accepted a timing residual on the express
        grounds that this scenario is the retrial: an embargo reroutes
        and creates no scarcity, a throttled strait destroys capacity and
        does. So peak month, centre of mass and months drawn are reported
        here, not just the bridging volume.

THE HONEST DENOMINATOR IS THE ZERO-STORAGE TWIN — the identical timed
scenario in a world with no tanks at all. NOT the baseline (which blends
the disruption with the bridging) and NOT the permanent shock's 273.3 Mt
(a twelve-month figure for a twelve-month shock). The twin is instrumentation,
NOT scenario vocabulary: there is deliberately no `remove_storage` op,
because a diagnostic counterfactual is a thing a tool does to a world, not
a thing a scenario says about one.

THE LIKE-WITH-LIKE RULE. Everything comparable to a 2Q26 observation is
measured over the CONTESTED MONTHS. The blended-year figure is computed too,
and reported beside it, purely so the gap between them is on the record
rather than waiting to be rediscovered by someone reading the annual number
against a quarterly source.

This is a CONSUMER of the engine, never a part of it — the same side of the
boundary as mapview.py, snapshot.py, severity_sweep.py and spr_2022.py.
"""
import argparse
import copy
import dataclasses
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver              # noqa: E402
from engine.world import load                 # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
SCENARIO = ROOT / "scenarios" / "hormuz_2026_timed.json"
OUT_FILE = ROOT / "snapshots" / "hormuz_2026_scorecard.json"

EPS = solver.EPS
CHOKEPOINT = "hormuz"
BBL_PER_T = 7.33          # `jodi_conversion`, the dataset's own constant

# ===================================================================== #
#  SCORECARD SIDE — observed 2026 behaviour. Anchors nothing.
# ===================================================================== #
# `eia_steo_chokepoints` (quarterly Hormuz transit) and `eia_steo_global_oil`
# (global stock draws), both retrieved 2026-08-25. Monthly-resolution
# transit was NOT found; quarterly is what exists, so M26 scores at the
# resolution the data has.
OBSERVED = {
    "crude_through_hormuz_pct_2q26": -0.773,   # 21.6 -> 4.9 M b/d, via M10
    "lng_through_hormuz_pct_2q26": -0.932,     # 11.7 -> 0.8 Bcf/d
    "global_stock_draw_2q26_mbd": 4.2,         # est., eia_steo_global_oil
    "global_stock_draw_3q26_mbd": 3.8,         # forecast, still drawing
}
# 4.2 M b/d across a 91-day quarter, in Mt — the M22(f) headline that made
# this phase worth building: reality bridged 2026 with stocks at the scale
# the model's stores now carry.
OBSERVED_2Q26_DRAW_MT = 4.2 * 91 / BBL_PER_T


# ===================================================================== #
#  Worlds and scenarios
# ===================================================================== #
def _scenario_dict():
    return json.loads(SCENARIO.read_text(encoding="utf-8"))


def zero_storage(world):
    """THE TWIN: the identical world with no tanks at all.

    The Phase 5 spec calls this "every store's capacity zeroed", and the
    M23 probe is why it is not merely every store EMPTIED: an empty tank
    with its capacity intact simply fills in the month before a shock and
    draws in the shocked one, bridging it anyway. Emptying a store does not
    remove storage from the world; removing it does.

    Zeroing `capacity` alone is not enough either, and would be infeasible:
    a store's opening level is a floor in every period, so a store with
    capacity 0 and an opening level above it has a lower bound above its
    upper bound. "No storage" means the store is not there.
    """
    out = copy.copy(world)
    out.nodes = [copy.copy(n) for n in world.nodes]
    for n in out.nodes:
        n.stores = {}
    return out


def _without_authorisation(scn):
    """The middle world: tanks present, but no permission to draw below
    an opening level. Only stores with HEADROOM can act — in this dataset
    that is the SPR alone (M24 gave every other store a capacity equal to
    its opening level, because no tank size was published). Isolating this
    is what separates "spare tank capacity" from "an authorised release"."""
    out = copy.deepcopy(scn)
    out["modifications"] = [m for m in out["modifications"]
                            if m["op"] != "authorize_drawdown"]
    out["name"] = scn["name"] + " (no authorisation)"
    return out


def _windowed(scn, first, last):
    """The same scenario over a different window. The authorisation's
    `from` month rides with the window's start, because it is anchored on
    the announcement that opened the response."""
    out = copy.deepcopy(scn)
    for m in out["modifications"]:
        if "periods" in m:
            m["periods"] = [first, last]
        if m["op"] == "authorize_drawdown":
            m["from"] = first
    return out


def _scaled_carry(world, factor):
    w = copy.copy(world)
    w.nodes = [copy.copy(n) for n in world.nodes]
    for n in w.nodes:
        if n.stores:
            n.stores = {
                c: [dataclasses.replace(st, carry_cost=st.carry_cost * factor)
                    for st in v]
                for c, v in n.stores.items()}
    return w


# The IEA's 400 Mbbl covers 32 members and NO SOURCE GIVES ITS SPLIT, so
# this allocation is DERIVED: the non-US remainder spread across the model's
# other IEA-member crude stores in proportion to what each holds. It is a
# sensitivity case and never the headline, and it is labelled as derived
# wherever it is reported.
IEA_MEMBER_NODES = ("europe_nw", "europe_med", "norway", "united_kingdom",
                    "turkey", "japan", "south_korea")
IEA_TOTAL_MBBL = 400.0
US_MBBL = 172.0


def _iea_wide(world, scn):
    remainder = (IEA_TOTAL_MBBL - US_MBBL) / BBL_PER_T
    stores = []
    for n in world.nodes:
        if n.id in IEA_MEMBER_NODES:
            for st in (n.stores or {}).get("crude_oil", []):
                stores.append((n.id, st.label, st.initial))
    held = sum(s[2] for s in stores)
    out = copy.deepcopy(scn)
    first = min((m["from"] for m in out["modifications"]
                 if m["op"] == "authorize_drawdown"), default=1)
    for node, label, initial in stores:
        out["modifications"].append({
            "op": "authorize_drawdown", "node": node, "commodity": "crude_oil",
            "store": label, "volume": remainder * initial / held,
            "from": first})
    return out


# ===================================================================== #
#  Reading a solution
# ===================================================================== #
def _window(scn):
    spans = [m["periods"] for m in scn["modifications"] if "periods" in m]
    return (min(s[0] for s in spans), max(s[1] for s in spans))


def _unmet(sol, commodity=None):
    return sum(s["volume"] for s in sol.shortages
               if commodity is None or s["commodity"] == commodity)


def _through(world, sol, commodity, months=None):
    """Mt of one commodity across the chokepoint. `months` restricts to a
    span and returns the per-month figures; otherwise the annual total."""
    ids = {e.id for e in world.edges_through(CHOKEPOINT)}
    if months is None:
        return sum(f["volume"] for f in sol.flows
                   if f["edge"] in ids and f["commodity"] == commodity)
    lo, hi = months
    per = {}
    for f in sol.period_flows:
        if f["edge"] in ids and f["commodity"] == commodity:
            per[f["month"]] = per.get(f["month"], 0.0) + f["volume"]
    return [per.get(m, 0.0) for m in range(lo, hi + 1)]


def _spr_draw(sol, node="united_states", store="spr"):
    by_month = {}
    for r in sol.stock_levels:
        if r["node"] == node and r["store"] == store:
            by_month[r["month"]] = by_month.get(r["month"], 0.0) + r["draw"]
    return [by_month.get(m, 0.0) for m in range(1, sol.periods + 1)]


def _all_draw(sol):
    by_month = {}
    for r in sol.stock_levels:
        by_month[r["month"]] = by_month.get(r["month"], 0.0) + r["draw"]
    return [by_month.get(m, 0.0) for m in range(1, sol.periods + 1)]


def _peak_month(draw):
    if max(draw, default=0.0) <= EPS:
        return None
    return max(range(len(draw)), key=lambda i: draw[i]) + 1


def _centre_of_mass(draw):
    total = sum(draw)
    if total <= EPS:
        return None
    return sum((i + 1) * d for i, d in enumerate(draw)) / total


# ===================================================================== #
#  (i) bridging
# ===================================================================== #
def bridging(world, scn):
    """Three worlds, so the two channels separate: no tanks at all, tanks
    with no permission to draw below their opening level, and the sourced
    release. The twin drops the authorisation because a world with no tanks
    has nothing to authorise."""
    lo, hi = _window(scn)
    twin = solver.solve(shock.apply(zero_storage(world),
                                    _without_authorisation(scn)))
    noauth = solver.solve(shock.apply(world, _without_authorisation(scn)))
    auth = solver.solve(shock.apply(world, scn))

    authorised = sum(m["volume"] for m in scn["modifications"]
                     if m["op"] == "authorize_drawdown")
    spr = {r["month"]: r["closing"] for r in noauth.stock_levels
           if r["node"] == "united_states" and r["store"] == "spr"}
    prebuild = (max(spr.values()) - min(spr.values())) if spr else 0.0

    per_month = {}
    for label, sol in (("twin", twin), ("no_authorisation", noauth),
                       ("authorised", auth)):
        by_m = {}
        for s in sol.period_shortages:
            by_m[s["month"]] = by_m.get(s["month"], 0.0) + s["volume"]
        per_month[label] = [by_m.get(m, 0.0) for m in range(1, sol.periods + 1)]

    out = {
        "window": [lo, hi],
        "unmet_twin_mt": _unmet(twin),
        "unmet_no_authorisation_mt": _unmet(noauth),
        "unmet_authorised_mt": _unmet(auth),
        "erased_by_headroom_mt": _unmet(twin) - _unmet(noauth),
        "erased_by_release_mt": _unmet(noauth) - _unmet(auth),
        "erased_total_mt": _unmet(twin) - _unmet(auth),
        "erased_share_of_twin_gap": ((_unmet(twin) - _unmet(auth))
                                     / _unmet(twin) if _unmet(twin) > EPS
                                     else None),
        "authorised_mt": authorised,
        # THE IDENTITY: with the strait as the binding constraint, a tonne
        # of stock made available inside the window is a tonne of demand
        # served. Both channels should erase exactly their own volume.
        #
        # GENERALISED AT M57. M26 measured this where the gap was far
        # larger than the authorisation, so the release could always
        # spend itself in full. After M56's double-count fix the gap
        # without the release is 0.2393 Mt against a 23.4652 Mt
        # authorisation — a release cannot erase demand that is already
        # served. The identity's content is that a released tonne is
        # neither wasted nor double-counted, which is what min() states,
        # and it reduces to M26's form exactly whenever the gap binds.
        "release_identity_residual_mt": (_unmet(noauth) - _unmet(auth)
                                         - min(authorised, _unmet(noauth))),
        "release_identity_note": (
            "residual = erased - min(authorised, gap without the release); "
            "M57 generalised the denominator, see DATA_NOTES M57"),
        "prebuild_mt": prebuild,
        "prebuild_identity_residual_mt": (_unmet(twin) - _unmet(noauth)
                                          - prebuild),
        "months_still_short": [m for m, v in
                               enumerate(per_month["authorised"], 1)
                               if v > EPS],
        "unmet_per_month": per_month,
    }
    for c in sorted(world.commodities):
        out[f"unmet_{c}"] = {
            "twin": _unmet(twin, c),
            "no_authorisation": _unmet(noauth, c),
            "authorised": _unmet(auth, c),
            "erased_share": ((_unmet(twin, c) - _unmet(auth, c))
                             / _unmet(twin, c) if _unmet(twin, c) > EPS
                             else None),
        }
    # Does the sourced 2026 stock behaviour corroborate the direction?
    draw_2q = sum(_all_draw(auth)[3:6])       # months 4-6 = 2Q26
    out["stock_draw_2q26_model_mt"] = draw_2q
    out["stock_draw_2q26_observed_mt"] = OBSERVED_2Q26_DRAW_MT
    out["stock_draw_2q26_model_mbd"] = draw_2q * BBL_PER_T / 91.0
    out["stock_draw_2q26_observed_mbd"] = OBSERVED["global_stock_draw_2q26_mbd"]
    return out


# ===================================================================== #
#  (ii) the LNG asymmetry, and the like-with-like rule
# ===================================================================== #
def through_the_strait(world, scn):
    """Per-commodity transit, measured BOTH ways on purpose: over the
    contested months (comparable to a 2Q26 observation) and blended across
    the year (comparable to nothing, and reported so the gap is on the
    record)."""
    lo, hi = _window(scn)
    base = solver.solve(world)
    shocked_world = shock.apply(world, scn)
    sol = solver.solve(shocked_world)
    out = {"window": [lo, hi], "commodities": {}}
    for c in sorted(world.commodities):
        base_annual = _through(world, base, c)
        shock_annual = _through(shocked_world, sol, c)
        in_window = _through(shocked_world, sol, c, (lo, hi))
        base_window = _through(world, base, c, (lo, hi))
        pre = _through(shocked_world, sol, c, (1, lo - 1)) if lo > 1 else []
        post = (_through(shocked_world, sol, c, (hi + 1, sol.periods))
                if hi < sol.periods else [])
        bw = sum(base_window)
        out["commodities"][c] = {
            "in_window_mt": sum(in_window),
            "in_window_baseline_mt": bw,
            "in_window_pct": ((sum(in_window) - bw) / bw if bw > EPS else None),
            "blended_year_mt": shock_annual,
            "blended_year_baseline_mt": base_annual,
            "blended_year_pct": ((shock_annual - base_annual) / base_annual
                                 if base_annual > EPS else None),
            "per_month": _through(shocked_world, sol, c, (1, sol.periods)),
            "pre_window_mt": sum(pre),
            "post_window_mt": sum(post),
        }
    out["observed_2q26"] = {
        "crude_oil": OBSERVED["crude_through_hormuz_pct_2q26"],
        "lng": OBSERVED["lng_through_hormuz_pct_2q26"],
    }
    return out


def strait_mix(world, scn):
    """THE CEILING IDENTITY, and the sharpest thing M26 measured.

    M14 found that under a binding throttle the war-risk premium does not
    change how MUCH crosses the strait — the ceiling does — it changes
    WHICH cargo crosses. Storage turns out to do exactly the same thing,
    and this is where that is measured: the same window, four different
    amounts of storage, and the total through the strait pinned at the
    ceiling every time while the commodity mix moves.

    It also separates the geography, which is not obvious in advance: only
    stock held BEHIND the constraint (at buyers on the far side) frees
    capacity inside it. Atlantic-basin stock serves its own region and
    leaves the mix alone.
    """
    lo, hi = _window(scn)
    months = hi - lo + 1
    worlds = [
        ("twin (no tanks)", zero_storage(world), _without_authorisation(scn)),
        ("tanks, no release", world, _without_authorisation(scn)),
        ("US 172 Mbbl", world, scn),
        ("IEA-wide (DERIVED)", world, _iea_wide(world, scn)),
    ]
    rows = []
    for label, w, s in worlds:
        sw = shock.apply(w, s)
        sol = solver.solve(sw)
        ids = {e.id for e in sw.edges_through(CHOKEPOINT)}
        per = {}
        for f in sol.period_flows:
            if f["edge"] in ids and lo <= f["month"] <= hi:
                per[f["commodity"]] = per.get(f["commodity"], 0.0) + f["volume"]
        util = [u["utilization"] for u in sol.period_utilizations
                if u["chokepoint"] == CHOKEPOINT and lo <= u["month"] <= hi]
        drew = {}
        for r in sol.stock_levels:
            if r["draw"] > EPS:
                drew[f"{r['node']}/{r['store']}"] = (
                    drew.get(f"{r['node']}/{r['store']}", 0.0) + r["draw"])
        rows.append({
            "case": label,
            "mix_in_window_mt": {c: per.get(c, 0.0)
                                 for c in sorted(world.commodities)},
            "total_in_window_mt": sum(per.values()),
            "per_shocked_month_mt": sum(per.values()) / months,
            "unmet_in_window_mt": sum(r["volume"] for r in sol.period_shortages
                                      if lo <= r["month"] <= hi),
            "min_utilization": min(util) if util else None,
            "max_utilization": max(util) if util else None,
            "stores_that_drew_mt": dict(sorted(drew.items(),
                                               key=lambda kv: -kv[1])),
        })
    # THE IDENTITY IS CONDITIONAL, and M57 made the condition bite for
    # the first time, so it is now measured instead of assumed.
    #
    # "The ceiling pins the total" only means anything where the ceiling
    # BINDS — in every month of the window, not just the worst one. Until
    # M57 every case here was saturated in every month, so the condition
    # was invisible. With Europe's real emergency stocks in the dataset
    # (5.5x the old curation) the IEA-wide release hands Europe a large
    # Atlantic-basin draw, Europe stops pulling cargo through Hormuz at
    # all, and the strait falls to 14.6% used in its slackest month. The
    # total then drops BELOW the ceiling — which is not the identity
    # breaking but its precondition failing, and it is M26's geography
    # finding arriving from the other side: Atlantic-basin stock serves
    # its own region, and enough of it can empty the strait rather than
    # re-mix it.
    #
    # So the spread is taken over BINDING cases only, and the non-binding
    # ones are named rather than quietly averaged in.
    #
    # TIGHTENED AT M93: "binds" used to mean above 99%. The US-release case
    # rose from 97.7% to 99.46% of the ceiling, 0.11 Mt of it unused, and was
    # counted as full. Full now means full. That makes the spread close to
    # true by construction, so the claim that CAN fail is carried separately:
    # a case where somebody goes short must be using the whole strait.
    binding = [r for r in rows
               if r["min_utilization"] is not None
               and r["min_utilization"] > 1 - 1e-6]
    short_with_room = [r["case"] for r in rows
                       if r["unmet_in_window_mt"] > 1e-6 and r not in binding]
    slack = [r["case"] for r in rows if r not in binding]
    totals = [r["total_in_window_mt"] for r in binding]
    spread = (max(totals) - min(totals)) if len(totals) > 1 else 0.0
    return {
        "window": [lo, hi],
        "rows": rows,
        "binding_cases": [r["case"] for r in binding],
        "non_binding_cases": slack,
        "total_spread_mt": spread,
        "short_with_room_in_the_strait": short_with_room,
        "total_spread_all_cases_mt": (
            max(r["total_in_window_mt"] for r in rows)
            - min(r["total_in_window_mt"] for r in rows)),
        "condition_note": (
            "the spread is over cases where the ceiling binds in EVERY "
            "month (min_utilization is 1). A case listed in "
            "non_binding_cases has slack somewhere in the window, so the "
            "identity says nothing about it — see DATA_NOTES M57."),
        "verdict": ("the ceiling pins the total and storage picks the mix"
                    + (f" (in the {len(binding)} binding cases; "
                       f"{', '.join(slack)} has slack and is excluded)"
                       if slack else "")
                    if spread < 1e-3 else
                    "the total through the strait MOVED with storage even "
                    "among binding cases — this table is not the identity "
                    "it claims to be"),
    }


# ===================================================================== #
#  (iii) the forward curve
# ===================================================================== #
def forward_curve(world, scn, nodes=("united_states", "japan", "china",
                                     "europe_nw", "india")):
    """The contested months dear, the reopened months cheap — read off the
    duals, never computed beside them. Plus the carry identity: wherever a
    store carries stock and sits STRICTLY INSIDE its bounds, the next
    month's price must be this month's plus the carry."""
    lo, hi = _window(scn)
    sol = solver.solve(shock.apply(world, scn))
    curves = {}
    for nid in nodes:
        pp = {p["month"]: p["price"] for p in sol.period_prices
              if p["node"] == nid and p["commodity"] == "crude_oil"
              and p["determinate"]}
        if not pp:
            continue
        # PRE, IN and POST are kept apart on purpose. Lumping the months
        # before the window in with the months after it would hide the
        # milestone's own finding: with perfect foresight the ANTICIPATION
        # is priced too, so months 1-2 are nearly as dear as the shock
        # itself while the world fills its tanks, and only the reopened
        # months are cheap. One "out of window" average would report the
        # mean of those two opposite things and mean nothing.
        inw = [pp[m] for m in range(lo, hi + 1) if m in pp]
        pre = [pp[m] for m in range(1, lo) if m in pp]
        post = [pp[m] for m in range(hi + 1, sol.periods + 1) if m in pp]
        mean = lambda xs: (sum(xs) / len(xs)) if xs else None
        curves[nid] = {
            "per_month": [pp.get(m) for m in range(1, sol.periods + 1)],
            "mean_pre_window": mean(pre),
            "mean_in_window": mean(inw),
            "mean_post_window": mean(post),
            "ratio_in_over_post": (mean(inw) / mean(post)
                                   if inw and post and mean(post) else None),
            "ratio_pre_over_post": (mean(pre) / mean(post)
                                    if pre and post and mean(post) else None),
        }

    carry = None
    for n in world.nodes:
        if n.id == "united_states" and n.stores:
            for st in n.stores.get("crude_oil", []):
                if st.label == "spr":
                    carry = st.carry_cost
    per_month_carry = carry / world.periods
    pp = {p["month"]: p["price"] for p in sol.period_prices
          if p["node"] == "united_states" and p["commodity"] == "crude_oil"
          and p["determinate"]}
    rows = {r["month"]: r for r in sol.stock_levels
            if r["node"] == "united_states" and r["store"] == "spr"}
    checks = []
    for m in sorted(rows):
        r = rows[m]
        interior = (r["closing"] > r["floor"] + 1e-7
                    and r["closing"] < r["capacity"] - 1e-7)
        if not interior or (m + 1) not in pp or m not in pp:
            continue
        checks.append({"month": m, "level": r["closing"],
                       "price": pp[m], "next_price": pp[m + 1],
                       "gap": pp[m + 1] - pp[m] - per_month_carry})
    return {
        "curves": curves,
        "carry_per_tonne_month": per_month_carry,
        "spread_checks_where_interior": checks,
        "worst_spread_gap": (max((abs(c["gap"]) for c in checks), default=None)),
    }


# ===================================================================== #
#  (iv) the drawdown shape — M25's inheritance
# ===================================================================== #
def drawdown_shape(world, scn):
    lo, hi = _window(scn)
    sol = solver.solve(shock.apply(world, scn))
    spr = _spr_draw(sol)
    allst = _all_draw(sol)
    drawn_months = [m for m, v in enumerate(spr, 1) if v > EPS]
    return {
        "window": [lo, hi],
        "spr_draw_per_month_mt": spr,
        "all_stores_draw_per_month_mt": allst,
        "peak_month": _peak_month(spr),
        "centre_of_mass": _centre_of_mass(spr),
        "months_drawn": len(drawn_months),
        "drawn_months": drawn_months,
        "window_months": hi - lo + 1,
        "drew_in_every_shocked_month": all(
            spr[m - 1] > EPS for m in range(lo, hi + 1)),
        "draw_outside_window_mt": sum(v for m, v in enumerate(spr, 1)
                                      if m < lo or m > hi),
    }


# ===================================================================== #
#  Conclusions and sensitivity
# ===================================================================== #
def conclusions(world, scn):
    b = bridging(world, scn)
    t = through_the_strait(world, scn)
    s = drawdown_shape(world, scn)
    return {
        "erased_share_of_twin_gap": b["erased_share_of_twin_gap"],
        "crude_erased_share": b["unmet_crude_oil"]["erased_share"],
        "lng_erased_share": b["unmet_lng"]["erased_share"],
        "crude_in_window_pct": t["commodities"]["crude_oil"]["in_window_pct"],
        "lng_in_window_pct": t["commodities"]["lng"]["in_window_pct"],
        "grain_in_window_pct": t["commodities"]["grain"]["in_window_pct"],
        "peak_month": s["peak_month"],
        "centre_of_mass": s["centre_of_mass"],
        "months_drawn": s["months_drawn"],
        "drew_in_every_shocked_month": s["drew_in_every_shocked_month"],
        "months_still_short": b["months_still_short"],
    }


def _flips(ref, case):
    out = {}
    for k in ("peak_month", "months_drawn", "drew_in_every_shocked_month"):
        if ref[k] != case[k]:
            out[k] = {"reference": ref[k], "case": case[k]}
    for k, tol in (("erased_share_of_twin_gap", 0.02),
                   ("crude_erased_share", 0.02),
                   ("lng_erased_share", 0.02),
                   ("crude_in_window_pct", 0.02),
                   ("lng_in_window_pct", 0.02),
                   ("centre_of_mass", 0.5)):
        a, b = ref.get(k), case.get(k)
        if a is None or b is None:
            if a != b:
                out[k] = {"reference": a, "case": b}
        elif abs(a - b) > tol:
            out[k] = {"reference": a, "case": b}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--out", default=str(OUT_FILE))
    args = ap.parse_args(argv)

    world = load(str(WORLD_FILE))
    if world.periods < 2:
        print("this world has no clock (periods < 2) — M26 needs M24's "
              "dataset", file=sys.stderr)
        return 2
    scn = _scenario_dict()
    lo, hi = _window(scn)
    ref = conclusions(world, scn)

    data = {
        "what": ("M26 — the 2026 contested strait GIVEN ITS DURATION. "
                 "Bridging against a zero-storage twin, the LNG asymmetry, "
                 "the forward curve, and (inherited from M25) the drawdown "
                 "shape. Contested months are scored against 2Q26; the "
                 "blended year is reported beside them and compared to "
                 "nothing."),
        "scenario": SCENARIO.name,
        "world_periods": world.periods,
        "window": [lo, hi],
        "reference_conclusions": ref,
        "bridging": bridging(world, scn),
        "through_the_strait": through_the_strait(world, scn),
        "strait_mix": strait_mix(world, scn),
        "forward_curve": forward_curve(world, scn),
        "drawdown_shape": drawdown_shape(world, scn),
        "sensitivity": [],
    }

    cases = [("window 3-4 (length -2)", world, _windowed(scn, 3, 4)),
             ("window 3-8 (length +2)", world, _windowed(scn, 3, 8)),
             ("carry cost x0.8", _scaled_carry(world, 0.8), scn),
             ("carry cost x1.2", _scaled_carry(world, 1.2), scn),
             ("IEA-wide authorisation (DERIVED split)", world,
              _iea_wide(world, scn))]
    for label, w, s in cases:
        c = conclusions(w, s)
        data["sensitivity"].append({"case": label, "conclusions": c,
                                    "flips_vs_reference": _flips(ref, c)})

    out = Path(args.out)
    out.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"wrote {out}")
    if args.show:
        _print(data)
    return 0


def _print(data):
    b, t = data["bridging"], data["through_the_strait"]
    s, f = data["drawdown_shape"], data["forward_curve"]
    lo, hi = data["window"]
    print()
    print(f"(i) BRIDGING — window months {lo}-{hi}, against the "
          "ZERO-STORAGE TWIN")
    print(f"  unmet, no tanks at all      {b['unmet_twin_mt']:>9.4f} Mt")
    print(f"  unmet, tanks but no release {b['unmet_no_authorisation_mt']:>9.4f} Mt"
          f"   erased by headroom {b['erased_by_headroom_mt']:>8.4f}")
    print(f"  unmet, sourced release      {b['unmet_authorised_mt']:>9.4f} Mt"
          f"   erased by release  {b['erased_by_release_mt']:>8.4f}")
    print(f"  TOTAL ERASED                {b['erased_total_mt']:>9.4f} Mt "
          f"= {b['erased_share_of_twin_gap']:.2%} of the twin's gap")
    print(f"  identities: release {b['release_identity_residual_mt']:+.2e} Mt, "
          f"pre-build {b['prebuild_identity_residual_mt']:+.2e} Mt")
    print(f"  months still short: {b['months_still_short']}")
    for c in ("crude_oil", "lng", "grain"):
        k = b[f"unmet_{c}"]
        share = ("n/a" if k["erased_share"] is None
                 else f"{k['erased_share']:7.2%}")
        print(f"    {c:<10} twin {k['twin']:8.4f} -> {k['authorised']:8.4f} "
              f"  erased {share}")
    print(f"  2Q26 draw: model {b['stock_draw_2q26_model_mt']:.1f} Mt "
          f"({b['stock_draw_2q26_model_mbd']:.2f} M b/d) vs observed GLOBAL "
          f"{b['stock_draw_2q26_observed_mt']:.1f} Mt "
          f"({b['stock_draw_2q26_observed_mbd']:.1f} M b/d)")
    print()
    print("(ii) THROUGH THE STRAIT — like with like")
    print(f"  {'':<10} {'in window':>12} {'blended year':>14} {'observed 2Q26':>15}")
    for c in ("crude_oil", "lng", "grain"):
        k = t["commodities"][c]
        obs = t["observed_2q26"].get(c)
        print(f"  {c:<10} {k['in_window_pct']:>11.1%} {k['blended_year_pct']:>13.1%}"
              + (f" {obs:>14.1%}" if obs is not None else f" {'—':>14}"))
    print("  the blended figure answers a different question and is compared "
          "to nothing")
    print()
    m = data["strait_mix"]
    print("     THE CEILING IDENTITY — same window, four amounts of storage")
    print(f"     {'case':<20}" + "".join(f"{c:>11}" for c in
                                         sorted(m["rows"][0]["mix_in_window_mt"]))
          + f"{'TOTAL':>10}{'util':>8}")
    for r in m["rows"]:
        print(f"     {r['case']:<20}"
              + "".join(f"{v:>11.2f}" for _, v in
                        sorted(r["mix_in_window_mt"].items()))
              + f"{r['total_in_window_mt']:>10.3f}"
              + f"{r['max_utilization']:>8.4f}")
    print(f"     total spread across all four: {m['total_spread_mt']:.2e} Mt "
          f"— {m['verdict']}")
    print()
    print("(iii) FORWARD CURVE — crude, from the duals")
    print(f"  {'':<15} {'pre':>9} {'in window':>11} {'reopened':>10}"
          f" {'in/post':>10}")
    for nid, c in f["curves"].items():
        print(f"  {nid:<15} {c['mean_pre_window']:>9.2f} "
              f"{c['mean_in_window']:>11.2f} {c['mean_post_window']:>10.2f}"
              f" {c['ratio_in_over_post']:>9.1f}x")
    print("  the PRE months are dear too — perfect foresight prices the "
          "anticipation, not only the event")
    print(f"  carry identity: {len(f['spread_checks_where_interior'])} months "
          f"with the store strictly interior, worst gap "
          f"{f['worst_spread_gap']:.2e}")
    print()
    print("(iv) DRAWDOWN SHAPE — M25's retrial")
    print(f"  draw/month  " + " ".join(f"{d:6.2f}"
                                       for d in s["spr_draw_per_month_mt"]))
    print(f"  peak month {s['peak_month']}   centre of mass "
          f"{s['centre_of_mass']:.2f}   months drawn {s['months_drawn']} of "
          f"{s['window_months']} shocked")
    print(f"  drew in EVERY shocked month: {s['drew_in_every_shocked_month']}"
          f"   draw outside the window {s['draw_outside_window_mt']:.2e} Mt")
    print()
    print("SENSITIVITY")
    for r in data["sensitivity"]:
        flips = ", ".join(r["flips_vs_reference"]) or "nothing"
        print(f"  {r['case']:<40} erased "
              f"{r['conclusions']['erased_share_of_twin_gap']:.1%}   "
              f"flips: {flips}")


if __name__ == "__main__":
    raise SystemExit(main())
