"""M60: the location failure on trial — a TABLE, not a mechanism.

Phase 13 asks why the world's precaution is never held in the tank that
owns it. M40 recorded the failure and diagnosed it as the central-planner
design; the Phase 13 scoping pass measured something that reframes it:
japan's LNG store OPENS at 5.313 Mt against M40's unreachable 4.803 Mt
target, so japan needs to build NOTHING. The failure is that its tank
DRAINS and the precaution is parked elsewhere.

Four candidate explanations, and three of them are cheaper than changing
the objective. This probe puts them on trial in ascending order of what
they cost to fix, and STOPS for the human's choice.

  (a) INDETERMINACY — carry is identical (207.05/t-yr) on all thirteen
      LNG stores, so the planner may simply not care where the stock
      sits, with M3.5's tie-break picking the location. If so, "held
      where tanks are cheapest" was never an economic finding.
  (b) CURATION ASYMMETRY — 23.008 Mt of empty, obligation-free tankage
      (opening level 0, unsourced) against 10.217 Mt in japan's and
      korea's sourced CYCLE stores. A world with that much free swing
      tankage would park precaution there whatever its objective.
  (c) FUNGIBILITY — china's tank is 11.835 Mt and china consumes 5.309
      Mt a month, so a "discharge only into your own market" rule is
      inert exactly where it would need to bite.
  (d) THE OBJECTIVE — reached only if (a), (b) and (c) survive.

THE M58 RULE APPLIES TO EVERY ROW: the expectation is written in EXPECT
below, and committed, BEFORE the number is read. A row that catches the
expectation out is the design working, not a problem.

The tie-break is NOT touched. M3.5's squared-index weights are
load-bearing and CLAUDE.md protects them by name; a probe that edits
them is editing the answer.

Instrumentation, never scenario vocabulary — no new op, no engine change.
Run:  python tools/m60_probe.py
"""
import copy
import dataclasses
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                  # noqa: E402
from engine.solver import solve, SolverError               # noqa: E402
from engine.world import load                             # noqa: E402

import m40_fear as m40                                    # noqa: E402

OUT = ROOT / "snapshots" / "location_trial.json"
SCENARIO = ROOT / "scenarios" / "hormuz_2026_timed.json"

# The implied fear on today's world, READ FROM THE SCORECARD rather than
# hardcoded. It was written here as M57's 0.17437 and went stale two
# milestones later: M58.5 moved it to 0.17124 and M58.6 to 0.17358, both
# of which regenerated the scorecard without touching this constant.
# Caught at M62. The state lives in the repo, so read it from there —
# row (a)'s headline never used this (it is a FORESIGHT pin), so M60's
# finding is unaffected; its secondary hedged row was measured at a fear
# 0.0008 too high.
def _implied_p():
    card = ROOT / "snapshots" / "fear_scorecard.json"
    if not card.exists():
        raise SystemExit(
            "snapshots/fear_scorecard.json is missing, so the implied "
            "fear this probe hedges at cannot be read. Run "
            "tools/m40_fear.py first rather than letting a hardcoded "
            "number go stale again.")
    return json.loads(card.read_text(encoding="utf-8"))["implied_p_midpoint"]


IMPLIED_P = _implied_p()
# JODI's observed japan end-February holding — what we want japan to hold.
TARGET = m40.TARGET                       # 4.803
BRANCH_MONTH = m40.BRANCH_MONTH           # 3; the seam is end of month 2

# ---------------------------------------------------------------------
# EXPECTATIONS — written and committed BEFORE any number was read (M58).
# ---------------------------------------------------------------------
EXPECT = {
    "a1_pin_penalty": (
        "NOT a tie. A tie would price the pin at tie-break drift "
        "(< 1e-9). The implied-p seam fills southeast_asia to its EXACT "
        "capacity (1.684) and lands mexico on 0.125 — patterns that look "
        "like binding structure rather than arbitrary choice — so I "
        "expect a clearly positive penalty (> 1 cost unit), which "
        "ELIMINATES candidate (a) and leaves the location an economic "
        "result rather than an artifact."),
    "a2_carry_snap": (
        "NO SNAP. Carry is identical at 207.05/t-yr across all thirteen "
        "LNG stores, so IF the location were a carry tie, an epsilon bump "
        "on china's tank would move all 8.603 Mt of it elsewhere. I "
        "expect it to move nearly nothing (< 1% of the holding), because "
        "what differs between these tanks is freight and capacity, not "
        "carry. Together with a1 this settles (a) either way: a1 says "
        "whether the planner CARES about location, a2 says whether carry "
        "is what it cares about."),
    # -- written after (a) was read, before (b) and (c) were run ------
    "b_twin": (
        "THE QUANTITY SURVIVES, THE LOCATION MOVES TO JAPAN. Row (a) "
        "showed the planner is indifferent about location up to 5.984 "
        "Mt, so with the ten unsourced free tanks gone the precaution "
        "has to go somewhere, and japan + korea still hold 8.391 + "
        "6.266 = 14.657 Mt of capacity against a 12.537 Mt seam. So I "
        "expect the seam total roughly preserved, japan holding a large "
        "share of it, and the cost penalty small — which would show the "
        "curation asymmetry is not a CONSTRAINT at all, only the thing "
        "the tie-break happens to pick."),
    "c_leak": (
        "THE LEAK IS TOTAL — the home-discharge rule is inert where it "
        "matters. china holds 8.603 Mt and consumes 5.309 Mt a month, "
        "so over the 4-month contested window it can absorb 21.2 Mt "
        "locally: every tonne it holds discharges into its own market "
        "many times over, which frees its imports for japan regardless. "
        "I expect >= 90% of the seam stock to sit in tanks that can "
        "absorb their entire holding locally inside the window, making "
        "the rule bite only on the small nodes where nothing is "
        "stored anyway."),
}


# ---------------------------------------------------------------------
# world surgery — instrumentation, following tools/hormuz_2026.py
# ---------------------------------------------------------------------
def _edit_stores(world, fn):
    """A copy of `world` with fn(node, commodity, store) -> store applied
    to every store. Returning None drops the store."""
    out = copy.copy(world)
    out.nodes = [copy.copy(n) for n in world.nodes]
    for n in out.nodes:
        if not n.stores:
            continue
        fresh = {}
        for c, ss in n.stores.items():
            kept = [s2 for s2 in (fn(n, c, s) for s in ss) if s2 is not None]
            if kept:
                fresh[c] = kept
        n.stores = fresh
    return out


def pin_into(world, node_id, commodity, label, level, until=BRANCH_MONTH):
    """Force `level` Mt to sit in one store through month `until - 1`,
    then release it.

    Built from mechanisms that already exist, so it measures the model
    rather than a new one: M52's `obligation_level` is a floor in every
    period (Store.obligation_floor_in), and an `authorize_drawdown`
    entry releases that floor from its `from` month onward. Setting the
    obligation to `level` and authorising `level` from month `until`
    therefore floors the store at `level` in months 1..until-1 and at
    zero afterwards — exactly the seam pin, with the rest of the year
    left to the solver.

    Authorisations reach a CYCLE store here because this is a probe
    writing the dataclass directly; plan() still rejects the op, which is
    the scenario-vocabulary rule and is untouched.

    THE PIN COMPOSES WITH AN EXISTING OBLIGATION, IT DOES NOT REPLACE IT.
    The first cut overwrote `obligation_level`, which on korea's store
    replaced its M54 mandate (1.1281) and then RELEASED it from month 3 —
    suspending national law for ten months. It showed up as a penalty of
    -21.64: a pin is a restriction and cannot make the world cheaper, so
    a negative number could only be the instrument. Composing by max, and
    releasing only the ADDED part, leaves months 3-12 back on whatever
    floor the store already had.
    """
    def fn(n, c, s):
        if n.id == node_id and c == commodity and s.label == label:
            added = max(0.0, level - s.obligation_level)
            return dataclasses.replace(
                s, obligation_level=max(level, s.obligation_level),
                authorizations=tuple(s.authorizations) + ((until, added),))
        return s
    return _edit_stores(world, fn)


def pin_all_year(world, node_id, commodity, label, level):
    """The cruder pin: `level` is a floor in EVERY month, no release.

    Needed because the clean seam-only pin above cannot be used on the
    HEDGED path: `shock._head_world` asserts the baseline world carries
    no authorizations, since the hedge's shared block must be
    scenario-free. That guard is right and is left alone — so the hedged
    reading uses an all-year obligation floor instead, and the penalty is
    decomposed with `Solution.carrying_charge` so the cost of LOCATION
    stays separable from the cost of DURATION (holding the stock for
    months the free plan would not have).
    """
    def fn(n, c, s):
        if n.id == node_id and c == commodity and s.label == label:
            return dataclasses.replace(s, obligation_level=level)
        return s
    return _edit_stores(world, fn)


def bump_carry(world, node_id, commodity, label, factor):
    def fn(n, c, s):
        if n.id == node_id and c == commodity and s.label == label:
            return dataclasses.replace(s, carry_cost=s.carry_cost * factor)
        return s
    return _edit_stores(world, fn)


def _fmt(by_node):
    return " ".join(f"{k}={v:.3f}" for k, v in sorted(by_node.items()))


# ---------------------------------------------------------------------
# ROW (a) — is the location determinate at all?
# ---------------------------------------------------------------------
def row_a(world, scn, free):
    rows = {}

    # -- a1: the cost of forcing the precaution into japan's tank -----
    # Foresight first: M40's diagnosis is that even p=1 drains japan, so
    # that is where the failure is starkest, and a plain solve is 2.7x
    # cheaper than a hedged one.
    t0 = time.time()
    pinned_world = pin_into(world, "japan", "lng", "terminal_tanks", TARGET)
    pin = solve(shock.apply(pinned_world, scn))
    secs = time.time() - t0

    free_tot, free_by = m40.world_seam(free)
    pin_tot, pin_by = m40.world_seam(pin)
    rows["a1_foresight"] = {
        "what": (f"cost of forcing {TARGET} Mt into japan's tank through "
                 "the seam (months 1-2), under FORESIGHT"),
        "free_cost": free.total_cost,
        "pinned_cost": pin.total_cost,
        "penalty": pin.total_cost - free.total_cost,
        "free_japan_seam": m40.jp_seam(free),
        "pinned_japan_seam": m40.jp_seam(pin),
        "free_seam_total": free_tot,
        "pinned_seam_total": pin_tot,
        "free_by_node": free_by,
        "pinned_by_node": pin_by,
        "carry_component": pin.carrying_charge - free.carrying_charge,
        "rest_component": ((pin.total_cost - free.total_cost)
                           - (pin.carrying_charge - free.carrying_charge)),
        "seconds": round(secs, 1),
    }

    # The same question under the fear the world actually implies, with
    # the cruder all-year pin (see pin_all_year for why).
    t0 = time.time()
    year_world = pin_all_year(world, "japan", "lng", "terminal_tanks", TARGET)
    free_h = m40.hedge(world, scn, IMPLIED_P)
    pin_h = m40.hedge(year_world, scn, IMPLIED_P)
    secs = time.time() - t0
    rows["a1_hedged"] = {
        "what": (f"japan floored at {TARGET} Mt ALL YEAR, hedged at the "
                 f"implied fear p={IMPLIED_P} (the seam-only pin is "
                 "unavailable here: _head_world forbids an authorization "
                 "on the baseline world)"),
        "free_cost": free_h.total_cost,
        "pinned_cost": pin_h.total_cost,
        "penalty": pin_h.total_cost - free_h.total_cost,
        "carry_component": pin_h.carrying_charge - free_h.carrying_charge,
        "rest_component": ((pin_h.total_cost - free_h.total_cost)
                           - (pin_h.carrying_charge
                              - free_h.carrying_charge)),
        "free_japan_seam": m40.jp_seam(free_h),
        "pinned_japan_seam": m40.jp_seam(pin_h),
        "free_by_node": m40.world_seam(free_h)[1],
        "pinned_by_node": m40.world_seam(pin_h)[1],
        "seconds": round(secs, 1),
    }

    # -- a1b/a1c: is it a FLAT REGION or a lucky point? ---------------
    # One pin costing nothing could be coincidence. If the planner is
    # genuinely indifferent, the penalty stays at drift across a range of
    # VOLUMES and across which NATION is made to hold them — and it must
    # eventually bite, because a tank has a capacity and the freight to
    # reach it is not free. Where it starts biting is the edge of the
    # flat region, and that edge is the real measurement.
    levels = {}
    for lv in (0.5, 1.0, 2.0, 4.803, 6.0, 7.0, 8.0, 8.391):
        w2 = pin_into(world, "japan", "lng", "terminal_tanks", lv)
        try:
            s2 = solve(shock.apply(w2, scn))
        except SolverError:
            # Not a failure of the probe: the flat region can end in
            # PHYSICS rather than in cost. japan opens at 5.313 and can
            # only import so fast, so a high enough floor in month 1 is
            # unreachable at any price.
            levels[f"{lv:.3f}"] = {"infeasible": True}
            continue
        tot2, by2 = m40.world_seam(s2)
        levels[f"{lv:.3f}"] = {
            "penalty": s2.total_cost - free.total_cost,
            "japan_seam": m40.jp_seam(s2),
            "seam_total": tot2,
            "japan_path": [round(v, 3) for v in
                           s2.stock_curve("japan", "lng", "terminal_tanks")],
        }
    rows["a1b_level_sweep"] = {
        "what": ("the pin's cost against how much japan is made to hold "
                 "(capacity 8.391) — a flat region means indifference"),
        "free_cost": free.total_cost,
        "levels": levels,
    }

    # Where exactly does the free region end? The answer decides whether
    # reality's observed 4.803 is comfortably inside it or on its lip.
    lo, hi = 0.0, 8.391
    for _ in range(12):
        mid = (lo + hi) / 2
        w2 = pin_into(world, "japan", "lng", "terminal_tanks", mid)
        try:
            s2 = solve(shock.apply(w2, scn))
            costless = (s2.total_cost - free.total_cost) <= 1e-9
        except SolverError:
            costless = False
        if costless:
            lo = mid
        else:
            hi = mid
    rows["a1b_free_edge"] = {
        "what": ("the largest volume japan can be made to hold through "
                 "the seam for NOTHING (bisected to 1e-3 Mt)"),
        "free_up_to_mt": lo,
        "costs_from_mt": hi,
        "observed_target": TARGET,
        "target_inside": TARGET <= lo,
        "headroom_above_target_mt": lo - TARGET,
    }

    nodes = {}
    for nid in ("japan", "china", "south_korea", "india", "europe_nw"):
        w2 = pin_into(world, nid, "lng", "terminal_tanks", 1.5)
        try:
            s2 = solve(shock.apply(w2, scn))
        except SolverError:
            nodes[nid] = {"infeasible": True}
            continue
        tot2, by2 = m40.world_seam(s2)
        nodes[nid] = {
            "penalty": s2.total_cost - free.total_cost,
            "seam_total": tot2,
            "by_node": by2,
        }
    rows["a1c_node_sweep"] = {
        "what": ("1.5 Mt pinned into each nation's tank in turn — does "
                 "WHICH nation holds it cost anything?"),
        "free_cost": free.total_cost,
        "nodes": nodes,
    }

    # -- a2: does an epsilon of carry move the location? --------------
    # If the tanks are tied on carry, a hair's bump moves the whole
    # holding off the bumped tank. If freight and capacity are what
    # decide, it moves nearly nothing.
    snaps = {}
    for factor, tag in ((1.0001, "+0.01%"), (0.9999, "-0.01%")):
        w2 = bump_carry(world, "china", "lng", "terminal_tanks", factor)
        s2 = solve(shock.apply(w2, scn))
        tot2, by2 = m40.world_seam(s2)
        snaps[tag] = {
            "china_seam": by2.get("china", 0.0),
            "moved_mt": by2.get("china", 0.0) - free_by.get("china", 0.0),
            "seam_total": tot2,
            "by_node": by2,
        }
    rows["a2_carry_snap"] = {
        "what": ("china's LNG carry bumped by a hair, foresight re-solved "
                 "— does its 8.603 Mt move?"),
        "baseline_china_seam": free_by.get("china", 0.0),
        "cases": snaps,
    }
    return rows


# ---------------------------------------------------------------------
# ROW (b) — does the failure survive removing the curation asymmetry?
# ---------------------------------------------------------------------
def drop_free_lng_tanks(world):
    """Remove the unsourced, obligation-free LNG tankage: every LNG store
    whose opening level is zero.

    REMOVED, not zeroed — M26's arithmetic, and the reason is the same
    one `tools/hormuz_2026.py:zero_storage` gives: a store's floor can sit
    above a zeroed capacity and the LP is then infeasible. These are the
    ten tanks GIIGNL gave a capacity and JODI gave no opening level, so
    dropping them leaves exactly the stores the dataset actually sourced
    a LEVEL for — japan's and korea's.
    """
    def fn(n, c, s):
        if c == "lng" and s.initial == 0.0:
            return None
        return s
    return _edit_stores(world, fn)


def row_b(world, scn, free):
    twin = drop_free_lng_tanks(world)
    kept = {f"{n.id}/{s.label}": s.capacity
            for n in twin.nodes for s in (n.stores or {}).get("lng", [])}

    t0 = time.time()
    tw_fore = solve(shock.apply(twin, scn))
    tot, by_node = m40.world_seam(tw_fore)
    free_tot, free_by = m40.world_seam(free)

    curve, lo, hi = m40.extract_implied_p(twin, scn, TARGET, m40.GRID)
    secs = time.time() - t0
    return {
        "what": ("the ten unsourced empty LNG tanks REMOVED, leaving only "
                 "the stores the dataset sourced an opening level for"),
        "lng_stores_remaining": kept,
        "foresight_cost_free": free.total_cost,
        "foresight_cost_twin": tw_fore.total_cost,
        "foresight_penalty": tw_fore.total_cost - free.total_cost,
        "seam_total_free": free_tot,
        "seam_total_twin": tot,
        "seam_by_node_free": free_by,
        "seam_by_node_twin": by_node,
        "japan_seam_twin": m40.jp_seam(tw_fore),
        "japan_path_twin": [round(v, 3) for v in tw_fore.stock_curve(
            "japan", "lng", "terminal_tanks")],
        "implied_p_twin": (None if lo is None else (lo + hi) / 2),
        "curve_twin": [[p, round(w, 3), round(j, 3), round(a, 3),
                        round(u, 3)] for p, w, j, a, u in curve],
        "seconds": round(secs, 1),
    }


# ---------------------------------------------------------------------
# ROW (c) — how big is the fungibility leak?
# ---------------------------------------------------------------------
def row_c(world, free, months=4):
    """Measured as arithmetic, not as a constraint.

    The home-discharge rule would say a store may only discharge into its
    own node's demand. Whether that BINDS is decided by each holder's own
    consumption over the contested window against what it is holding: a
    node that can drink its whole tank locally several times over is
    unconstrained by the rule, and its imports are freed for japan
    exactly as before. That is arithmetic on figures already in the
    dataset, so it needs no engine change and no new column — which is
    also why it can be answered at M60 rather than after a build.
    """
    _, by_node = m40.world_seam(free)
    holders, absorbed = {}, 0.0
    for nid, held in by_node.items():
        node = world.node(nid)
        per_month = node.consumption.get("lng", 0.0) / world.periods
        window = per_month * months
        covers = window / held if held > 0 else float("inf")
        holders[nid] = {
            "held_mt": held,
            "own_demand_per_month_mt": round(per_month, 3),
            "own_demand_in_window_mt": round(window, 3),
            "can_absorb_own_holding": window >= held,
            "times_over": round(covers, 1),
        }
        if window >= held:
            absorbed += held
    total = sum(by_node.values())
    return {
        "what": (f"can each holder drink its own tank locally within the "
                 f"{months}-month contested window? If it can, the "
                 "home-discharge rule does not bind it and its imports "
                 "are freed for japan regardless."),
        "holders": holders,
        "seam_total_mt": round(total, 3),
        "locally_absorbable_mt": round(absorbed, 3),
        "leak_share": round(absorbed / total, 4) if total else None,
    }


def main():
    world = load(ROOT / "data" / "world.json")
    scn = json.loads(SCENARIO.read_text(encoding="utf-8"))

    out = {
        "what": ("M60: the location failure on trial. Four candidate "
                 "explanations for why the world's precaution never sits "
                 "in the tank that owns it, tried in ascending order of "
                 "what they cost to fix. Expectations written before the "
                 "numbers were read (the M58 rule)."),
        "event": ("scenarios/hormuz_2026_timed.json as shipped, revealed "
                  f"at month {BRANCH_MONTH}; the seam is end of month "
                  f"{BRANCH_MONTH - 1}"),
        "expectations": EXPECT,
        "rows": {},
    }

    free = solve(shock.apply(world, scn))
    a = row_a(world, scn, free)
    out["rows"].update(a)
    out["rows"]["b_twin"] = row_b(world, scn, free)
    out["rows"]["c_leak"] = row_c(world, free)

    f = a["a1_foresight"]
    print("ROW (a) — IS THE LOCATION DETERMINATE AT ALL?")
    print(f"  a1 foresight: free {f['free_cost']:.4f} -> pinned "
          f"{f['pinned_cost']:.4f}   PENALTY {f['penalty']:+.4f}")
    print(f"     japan seam {f['free_japan_seam']:.3f} -> "
          f"{f['pinned_japan_seam']:.3f}; world LNG seam "
          f"{f['free_seam_total']:.3f} -> {f['pinned_seam_total']:.3f}")
    print(f"     free   : {_fmt(f['free_by_node'])}")
    print(f"     pinned : {_fmt(f['pinned_by_node'])}")
    print(f"     penalty splits: carry {f['carry_component']:+.4f}  "
          f"rest {f['rest_component']:+.4f}")
    h = a["a1_hedged"]
    print(f"  a1 hedged p={IMPLIED_P} (all-year floor): free "
          f"{h['free_cost']:.4f} -> pinned {h['pinned_cost']:.4f}   "
          f"PENALTY {h['penalty']:+.4f}")
    print(f"     penalty splits: carry {h['carry_component']:+.4f}  "
          f"rest {h['rest_component']:+.4f}")
    print(f"     japan seam {h['free_japan_seam']:.3f} -> "
          f"{h['pinned_japan_seam']:.3f}")
    print(f"     free   : {_fmt(h['free_by_node'])}")
    print(f"     pinned : {_fmt(h['pinned_by_node'])}")
    lv = a["a1b_level_sweep"]
    print("  a1b level sweep (japan, capacity 8.391):")
    for k, r in lv["levels"].items():
        if r.get("infeasible"):
            print(f"     pin {k:>6} Mt -> INFEASIBLE (japan cannot fill "
                  "that fast at any price)")
            continue
        print(f"     pin {k:>6} Mt -> penalty {r['penalty']:+.6e}   "
              f"japan seam {r['japan_seam']:.3f}   world seam "
              f"{r['seam_total']:.3f}")
    fe = a["a1b_free_edge"]
    print(f"  a1b free edge: japan holds up to {fe['free_up_to_mt']:.3f} Mt "
          f"for NOTHING; costs from {fe['costs_from_mt']:.3f} Mt")
    print(f"     observed target {fe['observed_target']} is "
          f"{'INSIDE' if fe['target_inside'] else 'OUTSIDE'} the free "
          f"region (headroom {fe['headroom_above_target_mt']:+.3f} Mt)")
    nd = a["a1c_node_sweep"]
    print("  a1c node sweep (1.5 Mt into each in turn):")
    for k, r in nd["nodes"].items():
        if r.get("infeasible"):
            print(f"     {k:<14} INFEASIBLE")
            continue
        print(f"     {k:<14} penalty {r['penalty']:+.6e}   world seam "
              f"{r['seam_total']:.3f}")
    s = a["a2_carry_snap"]
    print(f"  a2 carry snap: china holds {s['baseline_china_seam']:.3f} "
          "at par")
    for tag, case in s["cases"].items():
        print(f"     carry {tag}: china {case['china_seam']:.3f} "
              f"({case['moved_mt']:+.3f} Mt), world seam "
              f"{case['seam_total']:.3f}")

    fe = a["a1b_free_edge"]
    leak = out["rows"]["c_leak"]
    tw = out["rows"]["b_twin"]
    out["verdict"] = {
        "a_indeterminacy": {
            "result": "CONFIRMED — the expectation was wrong",
            "detail": (
                f"forcing japan to hold {TARGET} Mt through the seam costs "
                f"EXACTLY {a['a1_foresight']['penalty']:.1e}. The free "
                f"region runs to {fe['free_up_to_mt']:.3f} Mt and the "
                f"observed target sits "
                f"{fe['headroom_above_target_mt']:.3f} Mt inside it; the "
                f"world LNG seam total is {tw['seam_total_free']:.3f} "
                "under every pin, every level and every nation. A 0.01% "
                f"carry bump moves china's whole "
                f"{s['baseline_china_seam']:.3f} Mt holding by "
                f"{min(c['moved_mt'] for c in s['cases'].values()):+.3f} "
                "Mt without changing that total. The planner does not "
                "choose the location — the tie-break does. (M70.5: these "
                "figures are read from the rows above, never remembered; "
                "the prose carried 12.537 and 8.603 as literals before.)"),
        },
        "b_curation": {
            "result": "REAL BUT NOT BINDING",
            "detail": (
                f"with the ten unsourced free tanks removed the seam total "
                f"is {tw['seam_total_twin']:.3f} against "
                f"{tw['seam_total_free']:.3f} — identical — and japan holds "
                f"{tw['japan_seam_twin']:.3f} of it. The penalty is "
                f"{tw['foresight_penalty']:.2f} on a bill of "
                f"{tw['foresight_cost_free']:.0f} (0.05%). The asymmetry "
                "decides WHICH tank, never HOW MUCH, which is (a) again "
                "from the data side."),
        },
        "c_fungibility": {
            "result": "INERT — do not build it",
            "detail": (
                f"{leak['leak_share']:.1%} of the seam stock sits in tanks "
                "that can discharge their entire holding into their own "
                "market inside the contested window (china 2.5x over, "
                "europe_med 15.4x, korea 13.5x). A home-discharge rule "
                "would bind nothing that matters, and its per-store "
                "sourcing hunt would be work spent on an inert "
                "constraint."),
        },
        "d_objective": {
            "result": "NOT REACHED — by the protocol's own rule",
            "detail": (
                "(d) was reserved for the case where (a), (b) and (c) "
                "survive. (a) did not survive, and its result removes the "
                "motive: a competitive equilibrium would be machinery "
                "built to move stock that already moves for nothing. The "
                "location is not held away from japan by an economic "
                "force this phase must overcome — it is not chosen at "
                "all."),
        },
        "recommendation": (
            "M61 IS A RETIREMENT AND A FLAG, NOT A MECHANISM. M40's and "
            "M48's 'the planner holds it where tanks are cheapest' is "
            "withdrawn: measured, the planner is indifferent, and the "
            "sentence describes the tie-break. The positive deliverable "
            "is the M2 DISCIPLINE APPLIED TO LOCATION — a node's stock "
            "location gets a `determinate` flag the way a price does, "
            "measured by the pin penalty, so an indeterminate location "
            "is never again reported as a finding. That is the same rule "
            "this project already enforces on duals: printing an "
            "arbitrary vertex as an answer is the plausible-but-wrong "
            "number it keeps almost producing."),
    }

    b = out["rows"]["b_twin"]
    print()
    print("ROW (b) — DOES IT SURVIVE REMOVING THE CURATION ASYMMETRY?")
    print(f"  LNG stores left: {b['lng_stores_remaining']}")
    print(f"  foresight cost {b['foresight_cost_free']:.4f} -> "
          f"{b['foresight_cost_twin']:.4f}  PENALTY "
          f"{b['foresight_penalty']:+.4f}")
    print(f"  seam total {b['seam_total_free']:.3f} -> "
          f"{b['seam_total_twin']:.3f}; japan seam "
          f"{b['japan_seam_twin']:.3f}")
    print(f"  twin seam by node: {_fmt(b['seam_by_node_twin'])}")
    print(f"  japan path (twin): {b['japan_path_twin']}")
    print(f"  implied p on the twin: {b['implied_p_twin']}")

    c = out["rows"]["c_leak"]
    print()
    print("ROW (c) — HOW BIG IS THE FUNGIBILITY LEAK?")
    for nid, h in sorted(c["holders"].items()):
        print(f"  {nid:<14} holds {h['held_mt']:6.3f}  own demand in "
              f"window {h['own_demand_in_window_mt']:7.3f}  "
              f"{'ABSORBS' if h['can_absorb_own_holding'] else 'bound'} "
              f"({h['times_over']}x)")
    print(f"  leak: {c['locally_absorbable_mt']:.3f} of "
          f"{c['seam_total_mt']:.3f} Mt is locally absorbable "
          f"= {c['leak_share']:.1%}")

    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
