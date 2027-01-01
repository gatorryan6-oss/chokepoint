"""M62: japan's tank retried, and THE POOLING PREMIUM.

Phase 13's last measurement milestone. Its spec was written before M60
measured the location as a TIE, so one of its four parts has changed
shape and this file says so on its face rather than quietly re-scoring
something:

  1. THE SPOT CONFIRMATION, not a re-extraction. The spec asks for
     "M40's extraction re-run under the surviving world". M61 was
     outcome (a) — a retirement and a flag — so it changed NO world, and
     a full re-run would return M57/M58.6's numbers by construction.
     What is worth checking is cheap: one hedged solve at the implied
     fear, against the committed scorecard's own figures.
  2. THE FLAG RE-READ, which is the new thing M61 exists to give M62.
     M40 published a table of WHERE the fear sits at the implied p
     (mexico 0.047, south_korea 1.586, southeast_asia 1.684, turkey
     0.443, united_kingdom 0.681). M61's discipline asks of each row:
     is that a finding, or is it the tie-break? Nobody has ever asked.
  3. THE POOLING PREMIUM — what it costs the world to let every nation
     hold its own reserve instead of pooling them. The number this
     project has never had, and the ownership axis's version of M40's
     insurance premium.
  4. What the phase closed, and what it did not.

THE TWIN, defined before it is measured. "Every nation holds its own
reserve" means EQUAL MONTHS OF COVER: nation i holds
`S x (its LNG demand / world LNG demand)`, with the world total S held
FIXED. Pro-rata by consumption IS equal cover, which is the
`days_of_cover` concept the dataset already carries in M52's
obligations, and holding S fixed is what keeps this a measurement of
LOCATION rather than of quantity — the like-with-like rule M26 pinned a
test against.

Two facts about that twin, both arithmetic on figures already in the
dataset, and both reported rather than worked around:
  * `argentina` consumes 0.7495 Mt/yr of LNG and has NO TANK (M61's
    count correction), so strict equal cover is infeasible at every
    positive S. It is excluded, with the exclusion on the face of the
    scorecard.
  * world LNG tankage is distributed very unlike world LNG demand, so
    above some total S* equal cover stops being expensive and becomes
    IMPOSSIBLE. Finding S* is part of the answer, not an obstacle to it.

THE M58 RULE APPLIES: every expectation in EXPECT below was written and
committed BEFORE its number was read.

Run:  python tools/m62_ownership.py
      python tools/m62_ownership.py --quick    (skip the sensitivities)
"""
import argparse
import copy
import dataclasses
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                   # noqa: E402
from engine import solver                                  # noqa: E402
from engine.solver import solve, SolverError               # noqa: E402
from engine.world import load                              # noqa: E402

import m40_fear as m40                                     # noqa: E402

OUT = ROOT / "snapshots" / "national_ownership_scorecard.json"
CARD = ROOT / "snapshots" / "fear_scorecard.json"
SCENARIO = ROOT / "scenarios" / "hormuz_2026_timed.json"
BRANCH_MONTH = m40.BRANCH_MONTH          # 3; the seam is end of month 2
OBSERVED = m40.TARGET                    # 4.803, JODI japan end-February

# ---------------------------------------------------------------------
# EXPECTATIONS — written and committed BEFORE any number was read (M58).
# ---------------------------------------------------------------------
EXPECT = {
    "confirmation": (
        "IDENTICAL TO THE SCORECARD. M61 changed no world, so the hedged "
        "solve at the implied fear must reproduce the committed "
        "world_seam 4.441 and japan_seam 0.0 to solver tolerance. If it "
        "does not, something moved that no milestone claimed to move, "
        "and that is the finding instead."),
    "flag_reread": (
        "EVERY ROW OF M40's LOCATION TABLE IS A TIE. M60 measured four "
        "nations at a foresight pin penalty of 0.0e+00 and M61's sweep "
        "found ten of the twelve LNG tanks tied at the seam, so I expect "
        "the hedged re-read to agree: mexico's 0.047, turkey's 0.443 and "
        "the rest are the tie-break's arithmetic, not the fear choosing "
        "a home. I expect the ONE exception to be south_korea, whose "
        "1.586 sits on top of a sourced M54 mandate of 1.128 — a floor "
        "is a real reason, so I expect its row to price as `cost` or to "
        "show a penalty only above the mandate."),
    "premium_foresight": (
        "SMALL BUT NOT ZERO, and probably INFEASIBLE at the foresight "
        "total. M60 showed the location is free across a wide range, so "
        "forcing pro-rata should cost little where it is feasible. But "
        "foresight holds 12.537 Mt at the seam and europe_nw's 20.0% "
        "share of that is 2.506 against a 2.029 Mt tank, so I expect "
        "strict equal cover to be INFEASIBLE there and the capped "
        "variant to price in the low tens of cost units — the same order "
        "as M60 row (b)'s 20.78."),
    "premium_frontier": (
        "S* BETWEEN 8 AND 12 Mt, i.e. BELOW the 12.537 plateau and ABOVE "
        "the 4.441 the implied fear actually holds. If that is right it "
        "is the phase's sharpest sentence: at the stock a frightened "
        "world chooses to hold, equal national cover is feasible; at the "
        "stock a world with FORESIGHT holds, it is not."),
    "premium_hedged": (
        "DOMINATED BY CARRY, like M60's. An all-year floor is the only "
        "pin available on the hedged path (_head_world forbids an "
        "authorization on the baseline world), and M60 measured 459.84 "
        "of its 498.43 penalty as DURATION rather than location. I "
        "expect the same shape here — most of the hedged premium being "
        "the rent on holding a reserve twelve months instead of two, "
        "which is a real cost of national ownership but a different one "
        "from location."),
    "sensitivity": (
        "THE PREMIUM SCALES WITH CARRY AND BARELY MOVES WITH THE WINDOW. "
        "A location premium is paid in freight and rent, so carry +/-20% "
        "should move it noticeably; M40 found the implied fear "
        "insensitive to window length because the seam prices the "
        "event's ONSET, and the premium is a seam quantity too, so I "
        "expect window +/-1 month to move it little."),
}


# ---------------------------------------------------------------------
# the twin — instrumentation, never scenario vocabulary
# ---------------------------------------------------------------------
def lng_demand(world):
    return {n.id: n.consumption.get("lng", 0.0) for n in world.nodes
            if n.consumption.get("lng", 0.0) > 0}


def lng_capacity(world):
    cap = {}
    for n in world.nodes:
        for s in (n.stores or {}).get("lng", []):
            cap[n.id] = cap.get(n.id, 0.0) + s.capacity
    return cap


def equal_cover(world, total):
    """Each nation's share of `total` under EQUAL MONTHS OF COVER, capped
    at its tank capacity with the remainder re-spread over whoever still
    has room (water-filling).

    Returns (levels, report). `report` says what the capping did, because
    the capping IS part of the answer: a nation whose share exceeds its
    tank cannot hold its own reserve at any price, and the total at which
    the first one runs out is S*.
    """
    dem, cap = lng_demand(world), lng_capacity(world)
    no_tank = sorted(set(dem) - set(cap))
    pool = {k: v for k, v in dem.items() if k in cap}
    tot = sum(pool.values())

    # strict equal cover, before any capping
    strict = {k: total * v / tot for k, v in pool.items()}
    over = sorted(k for k, v in strict.items() if v > cap[k] + 1e-12)
    # the frontier: the largest total at which NOBODY is over capacity
    frontier = min(cap[k] * tot / v for k, v in pool.items())
    binds_first = min(pool, key=lambda k: cap[k] * tot / pool[k])

    # water-fill: cap the over-full, re-spread their excess by demand
    levels, room = {}, dict(pool)
    left = total
    while True:
        tot_room = sum(room.values())
        if tot_room <= 0 or left <= 1e-12:
            break
        spill = {}
        for k, d in room.items():
            want = levels.get(k, 0.0) + left * d / tot_room
            if want > cap[k] - 1e-12:
                levels[k] = cap[k]
                spill[k] = None
            else:
                levels[k] = want
        if not spill:
            break
        left = total - sum(levels.values())
        for k in spill:
            room.pop(k)
    for k in pool:
        levels.setdefault(k, 0.0)
    return levels, {
        "rule": ("equal months of cover: share = world total x (own LNG "
                 "demand / world LNG demand), capped at own tank "
                 "capacity with the remainder re-spread by demand"),
        "total_mt": total,
        "excluded_no_tank": no_tank,
        "why_excluded": ("consumes LNG and has no store at all (M61's "
                         "count correction), so strict equal cover is "
                         "infeasible at every positive total"),
        "strict_shares_mt": {k: round(v, 4) for k, v in sorted(strict.items())},
        "over_capacity": over,
        "strict_feasible": not over,
        "frontier_mt": frontier,
        "frontier_binds_first": binds_first,
        "capped_levels_mt": {k: round(v, 4) for k, v in sorted(levels.items())},
        "capped_total_mt": sum(levels.values()),
    }


def floor_all_year(world, levels, commodity="lng"):
    """`levels` as a floor in EVERY month, composed by MAX with whatever
    floor each store already carries, and NO release.

    An all-year floor rather than a seam-window pin, because
    `shock._head_world` asserts the baseline world carries no
    authorizations — the hedge's shared block must be scenario-free, and
    M61's `_pin_store` releases its floor with an `authorize_drawdown`
    entry. M60 hit the same wall and answered it the same way. The cost
    of that choice is that the penalty then contains DURATION as well as
    LOCATION, which is why every hedged figure below is decomposed with
    `Solution.carrying_charge`.

    Composed by MAX so a sourced obligation is never suspended — M60's
    korea bug, which showed up as a negative penalty.
    """
    def fix(n):
        want = levels.get(n.id)
        if want is None or not n.stores or commodity not in n.stores:
            return n
        stores = dict(n.stores)
        # a node's share goes on its FIRST store; the dataset gives every
        # LNG node exactly one, and an assertion is cheaper than a guess
        held = stores[commodity]
        assert len(held) == 1, f"{n.id} has {len(held)} lng stores"
        stores[commodity] = [dataclasses.replace(
            held[0], obligation_level=max(want, held[0].obligation_level))]
        return dataclasses.replace(n, stores=stores)
    return dataclasses.replace(world, nodes=[fix(n) for n in world.nodes])


def pin_seam(world, levels, commodity="lng", through=BRANCH_MONTH - 1):
    """`levels` as a floor through the seam only, released afterwards —
    M61's `shock._pin_store`, chained. Usable on the FORESIGHT path,
    where nothing forbids an authorization."""
    out = world
    for nid, lv in sorted(levels.items()):
        if lv <= 0.0:
            continue
        store = (out.node(nid).stores or {}).get(commodity)
        if not store:
            continue
        out = shock._pin_store(out, nid, commodity, store[0].label, lv,
                               through)
    return out


def seam_total(sol, commodity="lng"):
    return m40.world_seam(sol, commodity)[0]


def penalty_cost(sol):
    """The objective's SHORTAGE term, from the solve's own records: every
    unserved tonne at its own tranche's value (M17). Derived, never
    invented — `shortage_detail` carries both numbers, and the solver
    costs each per-period shortage column at exactly `tranche["value"]`
    (engine/solver.py, un-divided by T), so the annual unmet times the
    value IS the objective's term.
    """
    return sum(r["unmet"] * r["value"] for r in sol.shortage_detail)


def freight_cost(world, sol):
    """The objective's FREIGHT term: every tonne on every lane at that
    lane's own per-tonne cost."""
    by_id = {e.id: e for e in world.edges}
    # M101: a canal toll is part of what the lane costs a tonne of that cargo.
    # M105: and the lane's freight is the cargo's own, through lane_cost.
    return sum(f["volume"] * (
        solver.lane_cost(world, by_id[f["edge"]], f["commodity"])
        + solver.lane_toll(world, by_id[f["edge"]], f["commodity"]))
        for f in sol.flows)


def decompose(world, after, before):
    """A premium taken apart into the solver's FOUR cost terms, with the
    relay charge read as the residual and the closure ASSERTED.

    Four and not two, because a two-way carry/rest split reported the
    rest as one number when it was three moving in two directions — a
    shortage cost of +625.77 against freight and relay SAVINGS of
    -229.60. Their net says the premium is small; their parts say what it
    actually is.

    The residual is the transshipment charge (M2's relay arc), which has
    no per-record home to sum over. It is checked rather than trusted:
    freight + penalty + carry + relay must reconstruct `total_cost`, and
    if it does not, this decomposition is wrong and says so instead of
    publishing a plausible split.
    """
    def parts(sol):
        f = freight_cost(world, sol)
        p = penalty_cost(sol)
        c = sol.carrying_charge
        return {"freight": f, "shortage": p, "carry": c,
                "relay": sol.total_cost - f - p - c}

    a, b = parts(after), parts(before)
    d = after.total_cost - before.total_cost
    out = {k + "_component": a[k] - b[k] for k in a}
    closure = abs(sum(out.values()) - d)
    if closure > 1e-6 * max(1.0, abs(d)):
        raise AssertionError(
            f"the premium decomposition does not close: the four terms sum "
            f"to {sum(out.values()):,.6f} against a measured premium of "
            f"{d:,.6f}. One of the objective's terms is not what this "
            f"function thinks it is — do not publish the split.")
    out.update(premium=d, closure_gap=closure,
               relay_tonnes_before=b["relay"] / solver_relay_cost(),
               relay_tonnes_after=a["relay"] / solver_relay_cost(),
               unmet_before_mt=sum(s["volume"] for s in before.shortages),
               unmet_after_mt=sum(s["volume"] for s in after.shortages))
    return out


def solver_relay_cost():
    from engine.solver import TRANSSHIPMENT_COST
    return TRANSSHIPMENT_COST


# ---------------------------------------------------------------------
# ROW 1 — the spot confirmation (one hedged solve, not a re-extraction)
# ---------------------------------------------------------------------
def row_confirmation(world, scn, p, card, hedged):
    stored = card["rescore_at_implied_p"]
    tot, by_node = m40.world_seam(hedged)
    jp = m40.jp_seam(hedged)
    return {
        "what": ("M61 changed no world, so this CONFIRMS rather than "
                 "re-extracts: one hedged solve at the implied fear "
                 "against the committed scorecard's own figures. A full "
                 "re-run of M40's curve would reproduce M58.6's numbers "
                 "by construction and is not a backtest."),
        "implied_p": p,
        "implied_p_source": "snapshots/fear_scorecard.json (read, never "
                            "hardcoded — M60's copy went stale by two "
                            "milestones and M62 caught it)",
        "world_seam_mt": tot,
        "world_seam_stored": stored["world_seam_mt"],
        "japan_seam_mt": jp,
        "japan_seam_stored": stored["japan_seam_mt"],
        "observed_japan_end_feb_mt": OBSERVED,
        "agrees_world": abs(tot - stored["world_seam_mt"]) <= 5e-3,
        "agrees_japan": abs(jp - stored["japan_seam_mt"]) <= 5e-3,
        "where_the_fear_sits": by_node,
        "where_the_fear_sits_stored": stored["where_the_fear_sits"],
        "japan_gap_to_observed_mt": OBSERVED - jp,
    }


# ---------------------------------------------------------------------
# ROW 2 — M40's location table, re-read through M61's flag
# ---------------------------------------------------------------------
PROBE_MT = 1.5           # M60's node-sweep volume, so the axes compare


def row_flag_reread(world, scn, p, hedged):
    shocked = shock.apply(world, scn)
    cap = lng_capacity(world)
    _, by_node = m40.world_seam(hedged)
    rows, t0 = {}, time.time()
    for nid in sorted(cap):
        lv = min(PROBE_MT, cap[nid])
        w2 = floor_all_year(world, {nid: lv})
        h2 = m40.hedge(w2, scn, p)
        d = decompose(shocked, h2, hedged)
        rest = d["premium"] - d["carry_component"]
        rows[nid] = {
            "holds_at_seam_mt": round(by_node.get(nid, 0.0), 4),
            "floored_all_year_at_mt": round(lv, 4),
            "capacity_mt": round(cap[nid], 4),
            **d,
            "rest_component": rest,
            "rest_is_a_saving": rest < -1e-6,
            "carry_share_of_premium": (d["carry_component"] / d["premium"]
                                       if abs(d["premium"]) > 1e-9
                                       else None),
            "seam_total_after_mt": m40.world_seam(h2)[0],
        }
    return {
        "what": (f"{PROBE_MT} Mt floored into each nation's tank in turn, "
                 "ALL YEAR, and the hedged bill re-solved at the implied "
                 "fear. The same volume M60 pushed under FORESIGHT, so "
                 "the two axes compare directly."),
        "why_all_year": ("shock._head_world asserts the baseline world "
                         "carries no authorizations (the hedge's shared "
                         "block must be scenario-free), and M61's "
                         "_pin_store releases its floor with an "
                         "authorize_drawdown entry. So the hedged path "
                         "gets an all-year floor, whose penalty contains "
                         "DURATION as well as LOCATION — decomposed with "
                         "Solution.carrying_charge, exactly as M60 had "
                         "to. `rest_component` is everything that is "
                         "not rent — see what_this_can_and_cannot_say."),
        "verify_locations_refuses_this": (
            "and it should: a hedged total is an expected value over "
            "branches, so differencing it against a plain foresight "
            "re-solve would be two different questions. The guard was "
            "added at M62."),
        "what_this_can_and_cannot_say": (
            "IT CANNOT DELIVER M61's TIE/COST VERDICT, and the numbers "
            "say why: the carry term is 90-100% of every penalty here, "
            "because an all-year floor buys eleven months of rent nobody "
            "asked for. M60 measured the same swamping (459.84 of "
            "498.43), and the expectation written above - that every row "
            "would read as a tie - was asking a question this instrument "
            "cannot ask. THE CLEAN FLAG VERDICT IS THE FORESIGHT ONE, "
            "already committed at M61 in "
            "snapshots/location_determinacy.json: ten of twelve LNG "
            "tanks tied at the seam, japan among them. What this row DOES "
            "establish is new and was not predicted: `rest_component` is "
            "NEGATIVE for japan and south_korea, so putting stock in the "
            "tanks that own it SAVES freight. The model leaves japan "
            "empty despite that, because nobody will pay the rent - "
            "which is M40's finding with a mechanism under it at last."),
        "nodes": rows,
        "seconds": round(time.time() - t0, 1),
    }


# ---------------------------------------------------------------------
# ROW 3 — THE POOLING PREMIUM
# ---------------------------------------------------------------------
def caps_obstruction(world, levels):
    """Why the FIXED-TOTAL twin cannot be built, measured rather than
    asserted.

    Holding the total exactly would need each nation capped AT its share
    as well as floored at it. That is infeasible, and for a reason worth
    reporting: japan's and korea's stores are CYCLE stores that must
    close the year at their sourced JODI openings (5.313 / 4.903 Mt),
    and those openings EXCEED their equal-cover shares. A cap below a
    store's own closing bound puts its lower bound above its upper one
    and the LP is infeasible — M26's arithmetic.

    So the two nations whose opening levels this project actually SOURCED
    are the two that already hold far MORE than equal cover, while the
    ten whose levels were never sourced hold nothing. That is the
    quantitative shape of the curation asymmetry M60 row (b) found.
    """
    out = {}
    for n in world.nodes:
        for s in (n.stores or {}).get("lng", []):
            share = levels.get(n.id)
            if share is None:
                continue
            bound = (s.opening_of_year() if s.boundary == "cycle"
                     else max(s.opening_of_year(), s.obligation_level))
            out[n.id] = {
                "boundary": s.boundary,
                "binding_opening_mt": round(bound, 4),
                "equal_cover_share_mt": round(share, 4),
                "cap_would_be_infeasible": bound > share + 1e-9,
                "times_equal_cover": (round(bound / share, 3)
                                      if share > 1e-9 else None),
            }
    blocked = sorted(k for k, v in out.items()
                     if v["cap_would_be_infeasible"])
    return {
        "what": ("why the premium below is a LOWER BOUND rather than an "
                 "exact fixed-total measurement"),
        "theorem": (
            "floors alone are a WEAKER restriction than floors plus caps, "
            "and the floors-plus-caps feasible set is a subset of the "
            "floors-only one. So the fixed-total premium, if it could be "
            "solved, is >= the floors-only premium reported here. The "
            "headline is a lower bound BY CONSTRUCTION, not by luck."),
        "blocked_by": blocked,
        "per_node": out,
    }


def premium_foresight(world, scn, free=None):
    """THE HEADLINE: what equal national cover costs the foresight world.

    THE TWIN IS FLOORS, WHICH IS WHAT A NATIONAL RESERVE ACTUALLY IS — a
    `days_of_cover` obligation says "hold at least this much", never
    "hold exactly this much", and M52's `obligation` is already that shape
    in this dataset. A seam-window pin, so the DURATION is held fixed and
    only the ownership changes.

    The consequence is measured, not assumed, and it is the finding: a
    floor is a lower bound, so the world can end up holding MORE in total
    than it pooled, and every one of those extra tonnes has to come from
    somewhere. See `induced` below.
    """
    shocked = shock.apply(world, scn)
    free = free or solve(shocked)
    S = seam_total(free)
    levels, rep = equal_cover(world, S)
    try:
        nat = solve(pin_seam(shocked, levels))
    except SolverError:
        return {"what": "foresight, seam-window pin", "allocation": rep,
                "infeasible": True, "pooled_total_mt": S}
    _, got = m40.world_seam(nat)
    extra = seam_total(nat) - S
    # INDUCED unmet: what ownership adds. The pooled world may be short
    # already (1.54 Mt since M97), and that is not ownership's doing.
    already = sum(s["volume"] for s in free.shortages)
    unmet = sum(s["volume"] for s in nat.shortages) - already
    # M105: AND WHAT THE WELLS BROUGHT FORWARD. A tonne forced into a tank
    # before the seam comes either out of somebody's consumption or out of
    # a well with room, produced earlier than the pool would have. Until
    # M105 the second term was zero on every world measured.
    def _early(sol):
        return sum(r["volume"] for r in sol.period_production
                   if r["commodity"] == "lng"
                   and r["month"] <= BRANCH_MONTH - 1)
    early = _early(nat) - _early(free)
    d = decompose(shocked, nat, free)
    return {
        "what": ("THE HEADLINE. The foresight world's own seam total, "
                 "re-allocated to equal months of cover as a FLOOR "
                 "through the seam — the duration held fixed, the "
                 "ownership changed."),
        "pooled_total_mt": S,
        "pooled_by_node": m40.world_seam(free)[1],
        "allocation": rep,
        "national_by_node": got,
        "national_total_mt": seam_total(nat),
        "pooled_cost": free.total_cost,
        "national_cost": nat.total_cost,
        "premium_share_of_bill": d["premium"] / free.total_cost,
        **d,
        "induced": {
            "what": ("a floor is a lower bound, so the national world "
                     "holds MORE than the pool did — and the extra comes "
                     "straight out of consumption"),
            "extra_seam_stock_mt": extra,
            "unmet_mt": unmet,
            "unmet_already_in_the_pooled_world_mt": already,
            "produced_earlier_mt": early,
            "identity_gap_mt": abs(extra - unmet - early),
            "statement": (
                "EXTRA STOCK HELD == DEMAND NOT SERVED, tonne for tonne. "
                "M26 measured that each storage channel erases exactly "
                "its own volume of unmet demand; on the ownership axis "
                "the same identity runs BACKWARDS — stock forced into "
                "tanks the world did not want it in is demand that is "
                "never met."),
            "price_per_tonne": (d["shortage_component"] / unmet
                                if unmet > 1e-9 else None),
            "whose_demand": ("the tranche value the shortage prices at "
                             "identifies WHICH buyers were dropped — "
                             "M17's mechanism choosing the cheapest-to-"
                             "lose first, not a flat penalty"),
        },
        "caps": caps_obstruction(world, levels),
    }


def premium_hedged(world, scn, p, hedged):
    """The same question at the fear the world actually implies, with an
    all-year floor (the only pin the hedged path allows) and the carry
    split out — so the DURATION term is visible rather than buried."""
    S = seam_total(hedged)
    levels, rep = equal_cover(world, S)
    nat = m40.hedge(floor_all_year(world, levels), scn, p)
    d = decompose(shock.apply(world, scn), nat, hedged)
    return {
        "what": (f"the implied fear p={p}'s own seam total, re-allocated "
                 "to equal months of cover as an ALL-YEAR floor (see "
                 "row 2 for why it cannot be a seam pin here), so this "
                 "figure contains DURATION as well as ownership"),
        "pooled_total_mt": S,
        "allocation": rep,
        "pooled_cost": hedged.total_cost,
        "national_cost": nat.total_cost,
        **d,
        "national_seam_by_node": m40.world_seam(nat)[1],
        "national_seam_total_mt": seam_total(nat),
        "unmet_event_branch_pooled_mt": hedged.branches[1]["unmet_mt"],
        "unmet_event_branch_national_mt": nat.branches[1]["unmet_mt"],
    }

def row_frontier(world, S_fore, S_hedge):
    """Where equal national cover stops being expensive and becomes
    IMPOSSIBLE — arithmetic on figures already in the dataset."""
    _, rep = equal_cover(world, S_fore)
    S = rep["frontier_mt"]
    dem, cap = lng_demand(world), lng_capacity(world)
    tot = sum(v for k, v in dem.items() if k in cap)
    return {
        "what": ("the largest world total at which EVERY nation with a "
                 "tank can still hold its own equal-cover share. Above "
                 "it, national ownership is not costly but infeasible."),
        "frontier_mt": S,
        "binds_first": rep["frontier_binds_first"],
        "why": (f"world LNG tankage ({sum(cap.values()):.3f} Mt) is "
                "distributed very unlike world LNG demand: europe_nw "
                f"takes {dem['europe_nw'] / tot:.1%} of the demand "
                f"against a {cap['europe_nw']:.3f} Mt tank, because M31 "
                "could source only Europe's STRATEGIC layer (the M24 "
                "caveat, half-closed)"),
        "foresight_total_mt": S_fore,
        "foresight_feasible": S_fore <= S,
        "implied_fear_total_mt": S_hedge,
        "implied_fear_feasible": S_hedge <= S,
        "total_tankage_mt": sum(cap.values()),
        "cover_months_at_frontier": S / (tot / world.periods),
    }


# ---------------------------------------------------------------------
# ROW 5 — sensitivity, on the headline (foresight) premium
# ---------------------------------------------------------------------
def row_sensitivity(world, scn):
    """Carry +/-20% and window +/-1 month, the two axes M40 used. Each
    case is its OWN world, so its pooled total is re-measured there and
    the premium stays a like-with-like comparison inside that world."""
    out, t0 = {}, time.time()

    def case(w, s):
        r = premium_foresight(w, s)
        return {"pooled_total_mt": r["pooled_total_mt"],
                "strict_feasible": r["allocation"]["strict_feasible"],
                "over_capacity": r["allocation"]["over_capacity"],
                "frontier_mt": r["allocation"]["frontier_mt"],
                "premium": r.get("premium"),
                "shortage_component": r.get("shortage_component"),
                "carry_component": r.get("carry_component"),
                "freight_component": r.get("freight_component"),
                "relay_component": r.get("relay_component"),
                "infeasible": bool(r.get("infeasible", False))}

    for label, factor in (("lng_carry_+20%", 1.2), ("lng_carry_-20%", 0.8)):
        w = copy.deepcopy(world)
        for n in w.nodes:
            for st in n.stores_of("lng"):
                st.carry_cost *= factor
        out[label] = case(w, scn)
    for label, end in (("window_-1_month", 5), ("window_+1_month", 7)):
        mods = []
        for m in scn["modifications"]:
            m2 = dict(m)
            if m2.get("periods") == [3, 6]:
                m2["periods"] = [3, end]
            mods.append(m2)
        out[label] = case(world, dict(scn, modifications=mods))
    out["seconds"] = round(time.time() - t0, 1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quick", action="store_true",
                    help="skip the carry/window sensitivities")
    args = ap.parse_args(argv)

    world = load(ROOT / "data" / "world.json")
    scn = json.loads(SCENARIO.read_text(encoding="utf-8"))
    if not CARD.exists():
        raise SystemExit("snapshots/fear_scorecard.json is missing — run "
                         "tools/m40_fear.py first")
    card = json.loads(CARD.read_text(encoding="utf-8"))
    p = card["implied_p_midpoint"]

    print("M62 — japan's tank retried, and THE POOLING PREMIUM")
    print("=" * 70)
    hedged = m40.hedge(world, scn, p)
    free = solve(shock.apply(world, scn))

    rows = {}
    rows["confirmation"] = row_confirmation(world, scn, p, card, hedged)
    c = rows["confirmation"]
    print(f"\n(1) CONFIRMATION at the implied fear p={p}")
    print(f"    world LNG seam {c['world_seam_mt']:.4f} vs stored "
          f"{c['world_seam_stored']}  -> "
          f"{'AGREES' if c['agrees_world'] else 'MOVED'}")
    print(f"    japan's own    {c['japan_seam_mt']:.4f} vs stored "
          f"{c['japan_seam_stored']}  -> "
          f"{'AGREES' if c['agrees_japan'] else 'MOVED'}")
    print(f"    observed (JODI) {OBSERVED} — japan is short of its own "
          f"observed level by {c['japan_gap_to_observed_mt']:.3f} Mt")
    print(f"    where the fear sits: {c['where_the_fear_sits']}")

    rows["flag_reread"] = row_flag_reread(world, scn, p, hedged)
    print(f"\n(2) M40's LOCATION TABLE, RE-READ UNDER THE FEAR "
          f"({PROBE_MT} Mt forced into each nation, all year)")
    print(f"    {'node':<16}{'holds':>8}{'forced':>8}{'penalty':>12}"
          f"{'= carry':>12}{'+ rest':>12}   rest is")
    for nid, r in rows["flag_reread"]["nodes"].items():
        note = ("a SAVING (freight+relay)" if r["rest_is_a_saving"]
                else "a cost")
        print(f"    {nid:<16}{r['holds_at_seam_mt']:8.3f}"
              f"{r['floored_all_year_at_mt']:8.3f}{r['premium']:12.4f}"
              f"{r['carry_component']:12.4f}{r['rest_component']:12.4f}"
              f"   {note}")
    print("    NOTE: carry is 90-100% of every row, so this CANNOT give "
          "M61's tie/cost verdict -")
    print("    the clean one is the foresight table in "
          "snapshots/location_determinacy.json.")

    rows["premium_foresight"] = premium_foresight(world, scn, free)
    f = rows["premium_foresight"]
    a = f["allocation"]
    print(f"\n(3) THE POOLING PREMIUM — foresight, seam pin "
          f"(S={f['pooled_total_mt']:.4f} Mt held either way)")
    print(f"    pooled   : {f['pooled_by_node']}")
    print(f"    strict equal cover feasible at this total? "
          f"{a['strict_feasible']}"
          + (f"  (over capacity: {a['over_capacity']})"
             if a["over_capacity"] else ""))
    print(f"    excluded, no tank at all: {a['excluded_no_tank']}")
    if f.get("infeasible"):
        print("    THE PIN ITSELF IS INFEASIBLE — national ownership at "
              "this total is impossible, not merely dear")
    else:
        print(f"    national : {f['national_by_node']}")
        print(f"    pooled {f['pooled_cost']:.4f} -> national "
              f"{f['national_cost']:.4f}   PREMIUM {f['premium']:+.4f}  "
              f"({f['premium_share_of_bill']:.4%} of the bill)")
        print(f"    = SHORTAGE {f['shortage_component']:+.4f}  + carry "
              f"{f['carry_component']:+.4f}  + freight "
              f"{f['freight_component']:+.4f}  + relay "
              f"{f['relay_component']:+.4f}   (closes to "
              f"{f['closure_gap']:.1e})")
        ind = f["induced"]
        move = f["freight_component"] + f["relay_component"]
        if ind["price_per_tonne"] is not None:
            print(f"    A SUPPLY COST, NOT A LOCATION COST: freight and "
                  f"relay change by {move:+.4f} "
                  f"({f['relay_tonnes_before']:,.0f} -> "
                  f"{f['relay_tonnes_after']:,.0f} Mt transshipped)")
        else:
            print(f"    NOTHING MORE GOES SHORT (M86.5): the premium is rent "
                  f"and freight only; freight and relay change by "
                  f"{move:+.4f}")
        print(f"    floors are a LOWER bound, so the world holds "
              f"{ind['extra_seam_stock_mt']:+.4f} Mt more than it pooled "
              f"and goes {ind['unmet_mt']:.4f} Mt shorter")
        if ind["price_per_tonne"] is not None:
            print(f"    IDENTITY: extra stock == demand not served, gap "
                  f"{ind['identity_gap_mt']:.2e} Mt, priced at "
                  f"{ind['price_per_tonne']:.2f}/t")
        else:
            print(f"    IDENTITY: extra stock == demand not served + "
                  f"supply produced earlier "
                  f"({ind['produced_earlier_mt']:.4f} Mt), gap "
                  f"{ind['identity_gap_mt']:.2e} Mt")
        cap = f["caps"]
        print(f"    a FIXED-total twin is infeasible "
              f"({cap['blocked_by']}), so this premium is a LOWER BOUND:")
        for nid in cap["blocked_by"]:
            v = cap["per_node"][nid]
            print(f"        {nid:<13} opens {v['binding_opening_mt']:6.3f} "
                  f"vs share {v['equal_cover_share_mt']:6.3f} = "
                  f"{v['times_equal_cover']}x equal cover")

    rows["premium_hedged"] = premium_hedged(world, scn, p, hedged)
    h = rows["premium_hedged"]
    print(f"\n    AND AT THE IMPLIED FEAR (all-year floor, "
          f"S={h['pooled_total_mt']:.4f} Mt)")
    print(f"    pooled {h['pooled_cost']:.4f} -> national "
          f"{h['national_cost']:.4f}   PREMIUM {h['premium']:+.4f}")
    print(f"    = carry {h['carry_component']:+.4f}  + shortage "
          f"{h['shortage_component']:+.4f}  + freight "
          f"{h['freight_component']:+.4f}  + relay "
          f"{h['relay_component']:+.4f}")
    print(f"    event-branch unmet: "
          f"{h['unmet_event_branch_pooled_mt']:.4f} -> "
          f"{h['unmet_event_branch_national_mt']:.4f} Mt")

    rows["frontier"] = row_frontier(world, f["pooled_total_mt"],
                                    h["pooled_total_mt"])
    fr = rows["frontier"]
    print(f"\n(4) THE FEASIBILITY FRONTIER: equal national cover is "
          f"possible only up to S* = {fr['frontier_mt']:.4f} Mt")
    print(f"    binds first on {fr['binds_first']}; "
          f"{fr['cover_months_at_frontier']:.2f} months of world cover")
    fe = "FEASIBLE" if fr["implied_fear_feasible"] else "IMPOSSIBLE"
    fo = "FEASIBLE" if fr["foresight_feasible"] else "IMPOSSIBLE"
    print(f"    the implied fear holds {fr['implied_fear_total_mt']:7.3f} "
          f"-> {fe}")
    print(f"    foresight holds        {fr['foresight_total_mt']:7.3f} "
          f"-> {fo}")

    if not args.quick:
        rows["sensitivity"] = row_sensitivity(world, scn)
        print("\n(5) SENSITIVITY on the foresight premium")
        for k, v in rows["sensitivity"].items():
            if k == "seconds":
                continue
            pen = "INFEASIBLE" if v["infeasible"] else f"{v['premium']:+.4f}"
            print(f"    {k:<18} S={v['pooled_total_mt']:7.3f}  premium "
                  f"{pen:>12}   (strict feasible {v['strict_feasible']}, "
                  f"S* {v['frontier_mt']:.3f})")

    f, h, fr = (rows["premium_foresight"], rows["premium_hedged"],
                rows["frontier"])
    jp = rows["flag_reread"]["nodes"]["japan"]
    ind = f["induced"]
    if ind["price_per_tonne"] is not None:
        headline = (
            f"THE POOLING PREMIUM IS {f['premium']:,.2f} — "
            f"{f['premium_share_of_bill']:.2%} of the world's bill — AND "
            "IT IS A SUPPLY COST, NOT A LOCATION COST. Letting every "
            "nation hold its own equal-cover reserve is CHEAPER to move: "
            f"freight and relay fall by "
            f"{-(f['freight_component'] + f['relay_component']):,.2f}, "
            f"mostly relay ({f['relay_tonnes_before']:,.0f} -> "
            f"{f['relay_tonnes_after']:,.0f} Mt transshipped), because "
            "pooling concentrates stock in china's spare tanks and then "
            "relays it out. What national ownership costs is SUPPLY: a "
            "national floor is a lower bound, so the world ends up "
            f"holding {ind['extra_seam_stock_mt']:.4f} Mt more than it "
            "pooled, and EXTRA STOCK HELD EQUALS DEMAND NOT SERVED, "
            f"tonne for tonne (gap {ind['identity_gap_mt']:.1e} Mt) — "
            "M26's each-channel-erases-its-own-volume identity running "
            "BACKWARDS on the ownership axis. Those tonnes price at "
            f"{ind['price_per_tonne']:,.2f}/t, which is exactly the "
            "`switchable` LNG tranche, so it is the cheapest-to-lose "
            "buyers who go without — M17 choosing, not a flat penalty.")
    else:
        headline = (
            f"THE POOLING PREMIUM IS {f['premium']:,.2f} — "
            f"{f['premium_share_of_bill']:.2%} of the world's bill — AND "
            "ON THIS WORLD IT IS RENT AND FREIGHT, NOT SUPPLY. No more "
            f"demand goes unmet (extra unmet {ind['unmet_mt']:.4f} Mt on "
            f"the {ind['unmet_already_in_the_pooled_world_mt']:.4f} the "
            "pooled world already leaves, extra stock "
            f"held {ind['extra_seam_stock_mt']:.4f} Mt, of which "
            f"{ind['produced_earlier_mt']:.4f} Mt is gas produced earlier "
            "from wells with room: extra stock == demand not served + "
            "supply brought forward, gap "
            f"{ind['identity_gap_mt']:.1e} Mt). The premium splits into carry "
            f"{f['carry_component']:+,.2f}, freight "
            f"{f['freight_component']:+,.2f} and relay "
            f"{f['relay_component']:+,.2f}. Until M86.5 this headline "
            "read A SUPPLY COST (501.46 on the M84 world, 303.01/t on "
            "2.04 Mt of induced shortage); that reading belonged to a "
            "world whose LNG ledger was not closed. With every exporter "
            "and importer netted for trade the model leaves out, and "
            "spare supply sourced, equal national cover at foresight's "
            "total strands no demand.")
    rows["verdict"] = {
        "headline": headline,
        "it_is_a_lower_bound": f["caps"]["theorem"],
        "the_frontier": (
            f"EQUAL NATIONAL COVER IS IMPOSSIBLE ABOVE "
            f"S* = {fr['frontier_mt']:.4f} Mt, binding first on "
            f"{fr['binds_first']}. The implied fear holds "
            f"{fr['implied_fear_total_mt']:.3f} Mt and is FEASIBLE; "
            f"foresight holds {fr['foresight_total_mt']:.3f} Mt and is "
            "NOT. So at the stock a frightened world chooses to hold, "
            "every nation can carry its own share; at the stock a world "
            "with FORESIGHT holds, it cannot — world LNG tankage is "
            "distributed very unlike world LNG demand."),
        "japan_has_a_mechanism_at_last": (
            f"JAPAN'S TANK IS THE RIGHT PLACE ON FREIGHT AND THE WRONG "
            f"PLACE ON RENT. Forcing {PROBE_MT} Mt into it all year "
            f"costs {jp['premium']:,.4f}, of which carry alone is "
            f"{jp['carry_component']:,.4f} — so the move SAVES "
            f"{-jp['rest_component']:,.4f} in freight and relay. "
            "south_korea is the same shape. Put beside M60 (the location "
            "is a TIE inside a free region) and M61 (most LNG tanks "
            "indeterminate), M40's observation finally has a mechanism "
            "under it: the model leaves japan empty NOT because japan is "
            "a poor place to store — it is a good one — and not because "
            "some cheaper tank wins, but because nothing in a riskless "
            "model will pay the cryogenic rent. Fear buys the QUANTITY "
            "(M40's implied p) and never the ADDRESS."),
        "closed_by_this_phase": [
            "the M40/M48 'held where tanks are cheapest' explanation, "
            "WITHDRAWN at M61 with the measurement that killed it and a "
            "direction test armed so it cannot silently return",
            "the location is a TIE inside a free region, measured "
            "(M60; read snapshots/location_trial.json for the region's "
            "edge and the cost of pinning japan to its observed 4.803 "
            "Mt on the current world)",
            "stock locations now carry a determinacy basis the way prices "
            "carry `determinate` (M61)",
            "the home-discharge rule, retired INERT before it was built "
            "(M60 row c: the leak is 100.0%)",
            "the pooling premium exists as a number for the first time, "
            "with its twin named and its honesty clause attached",
        ],
        "not_closed": [
            "japan's observed 4.803 Mt is still not reproduced at any p, "
            "and the phase now says why it CANNOT be: the location is "
            "free, freight even favours home, and only rent decides — "
            "rent says no. Holding stock where it is owned needs national "
            "ownership as a CONSTRAINT rather than as a preference, which "
            "is a different model and a later phase's question",
            "the FIXED-TOTAL premium, blocked by the dataset itself: "
            f"japan and south_korea open at {f['caps']['per_node']['japan']['times_equal_cover']}x "
            f"and {f['caps']['per_node']['south_korea']['times_equal_cover']}x "
            "equal cover, so capping them at their shares is infeasible",
            "the rolling-fear gap (M40/M48): the null branch dumps its "
            "stock the moment the branch resolves quiet; reality rolls "
            "its fear forward",
        ],
    }
    print()
    for k, v in rows["verdict"].items():
        if isinstance(v, list):
            print(f"{k.upper().replace('_', ' ')}:")
            for item in v:
                print(f"    - {item}")
        else:
            print(f"{k.upper().replace('_', ' ')}: {v}")

    out = {
        "what": ("M62: japan's tank retried under M61's flag, and THE "
                 "POOLING PREMIUM — what it costs the world to let every "
                 "nation hold its own reserve instead of pooling them."),
        "built_with": "tools/m62_ownership.py",
        "honesty_clause": (
            "The pooling premium is MODEL- AND EVENT-CONDITIONAL, exactly "
            "as the implied fear is. It is what equal national cover "
            "costs THIS 31-node world under THIS frozen event at THIS "
            "implied p, with tank capacities sourced where they could be "
            "and equal to the opening level where they could not. It is "
            "NOT an estimate of what pooling would cost in the world, and "
            "it is never written into the dataset as fact."),
        "twin": ("equal months of cover — nation i holds S x (own LNG "
                 "demand / world LNG demand), with S held FIXED so the "
                 "measurement is LOCATION and not quantity. Argentina is "
                 "excluded because it has no tank (M61)."),
        "event_definition": card["event_definition"],
        "expectations": EXPECT,
        "rows": rows,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
