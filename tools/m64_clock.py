"""M64: clock neutrality, corrected rather than retired.

M24 measured that the static world and the twelve-month world give the
same freight answer, and recorded it per scenario in
`snapshots/clock_neutrality.json`. Its precondition was stated in as
many words: **"no store may move"**. Phase 6 broke that precondition on
purpose — CYCLE stores exist whose entire job is to move stock (three at
Phase 6; M70.5 made the two European LNG tanks cycle stores too)
across months, and `World.collapsed()` strips the seasons as well — so
M58 re-read the identity, found a freight gap of 182.3, and wrote it up
as EXPIRED. Nothing was ever checking it.

**The measurement this tool exists for says the identity is not expired
at all; it was mis-stated.** Restore M24's own precondition on BOTH
sides — seasons stripped, every cycle store put back under the floor
rule — and the twelve-month world reproduces the static one's freight
to the solver's canonicalisation noise and no more: 9.8e-11 on a 12,127
figure when this was written, a relative 8e-15, and the same order as
the agreements M24's own table reported as neutrality. The clock, by
itself, still changes nothing. That is M23's containment property (a
world with one period and no storage IS the old snapshot, bit-exact)
holding at the other end of the range, and it is worth guarding.

The file states its own relative figure (`clock_alone_relative`) so
that claim never has to be remembered from here.

So what looked like one broken identity is really one exact identity
plus two named, quantified mechanisms:

    freight(seasonal, 12 months) - freight(static)
        = 0                     <- the clock alone
        + cycle stores          <- the Phase 6 stores (and M70.5's two) that move
        + seasons               <- the profiles, which collapsed() strips

This writes that decomposition, and — because M24's per-scenario table
was RIGHT and merely measured in the wrong world — it rewrites that
table too, on the flattened world where the claim is true, across every
shipped scenario rather than M24's eleven.

The companion direction test is
`test_the_clock_neutrality_record_still_describes_this_world` in
`tests/test_invariants.py`: it re-measures the decomposition live and
refuses to let this file go stale the way the leverage census did.

Run:  python tools/m64_clock.py            (writes the snapshot)
      python tools/m64_clock.py --quiet    (no per-scenario chatter)
"""
import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.world import load, Node                          # noqa: E402
from engine.solver import solve                              # noqa: E402
from engine.shock import (apply, load_scenario,               # noqa: E402
                          ScenarioError)

WORLD = ROOT / "data" / "world.json"
OUT = ROOT / "snapshots" / "clock_neutrality.json"
SCENARIOS = ROOT / "scenarios"


# ===================================================================== #
#  The two things Phase 6 added, removable one at a time
# ===================================================================== #

def unprofiled(world):
    """The same world with the SEASONS stripped but the clock kept.

    This is `collapsed()`'s own rule applied without collapsing, and it
    is exact rather than approximate for the reason collapsed() gives: a
    profile's mean is 1 by loader guarantee, so removing it leaves the
    annual figure meaning exactly what it meant.
    """
    if not any(n.production_profile or n.consumption_profile
               for n in world.nodes):
        return world
    nodes = [
        Node(id=n.id, name=n.name, xy=tuple(n.xy),
             production=n.production, consumption=n.consumption,
             tranches=n.tranches, stores=n.stores,
             production_by_period=n.production_by_period,
             consumption_by_period=n.consumption_by_period)
        if (n.production_profile or n.consumption_profile) else n
        for n in world.nodes]
    return replace(world, nodes=nodes)


def frozen(world):
    """The same world with every CYCLE store put back under M23's floor
    rule — which is M24's precondition, "no store may move", restored.

    `replace` rather than a hand-built Store on purpose: M52's audit
    found a test instrument that silently dropped two Store fields by
    constructing one by hand, and this is the same hazard.
    """
    nodes = []
    for n in world.nodes:
        cycles = [st for held in (n.stores or {}).values() for st in held
                  if st.boundary == "cycle"]
        if not cycles:
            nodes.append(n)
            continue
        stores = {c: [replace(st, boundary="floor")
                      if st.boundary == "cycle" else st for st in held]
                  for c, held in n.stores.items()}
        nodes.append(replace(n, stores=stores))
    return replace(world, nodes=nodes)


def freight(world):
    """The bill with the rent taken off.

    Freight is the comparable quantity across the clock: the static world
    has no tanks in its LP at all (a store emits no column at T=1), so it
    pays no carrying charge, and comparing totals would be comparing a
    world that pays rent against one that cannot.
    """
    sol = solve(world)
    return sol.total_cost - sol.carrying_charge


# ===================================================================== #
#  The decomposition
# ===================================================================== #

def decompose(world, verbose=True):
    static = freight(world.collapsed())
    both_removed = freight(frozen(unprofiled(world)))
    cycle_only = freight(unprofiled(world))      # cycle stores live
    as_shipped = freight(world)                  # both live
    seasons_only = freight(frozen(world))        # seasons live, tanks frozen

    clock_alone = both_removed - static
    cycle_term = cycle_only - both_removed
    season_term = as_shipped - cycle_only
    total = as_shipped - static

    if verbose:
        print()
        print("THE DECOMPOSITION — freight, with the rent taken off")
        print("=" * 72)
        print(f"  static (collapsed)                  {static:16,.6f}")
        print(f"  twelve months, BOTH removed         {both_removed:16,.6f}"
              f"   clock alone {clock_alone:+12.6f}")
        print(f"  + cycle stores                      {cycle_only:16,.6f}"
              f"   cycle       {cycle_term:+12.6f}")
        print(f"  + seasons  (= as shipped)           {as_shipped:16,.6f}"
              f"   seasons     {season_term:+12.6f}")
        print(f"  {'':52s}   TOTAL       {total:+12.6f}")
        print()
        print("  THE CLOCK ALONE CHANGES NOTHING — that is the identity")
        print("  M24 found and Phase 6 was thought to have broken. What")
        print("  Phase 6 added was two MECHANISMS, both named above.")
        print()
        print(f"  seasons with the cycle stores FROZEN {seasons_only:16,.6f}"
              f"   = {seasons_only - as_shipped:+,.1f} vs shipped")
        print("  — the cost of denying a seasonal world its seasonal")
        print("    stores: M30's per-store boundary rule, measured on the")
        print("    real dataset instead of the M29 toy.")

    return {
        "freight_static": static,
        "freight_both_removed": both_removed,
        "freight_cycle_stores_only": cycle_only,
        "freight_as_shipped": as_shipped,
        "freight_seasons_with_stores_frozen": seasons_only,
        "clock_alone": clock_alone,
        "cycle_stores_term": cycle_term,
        "seasons_term": season_term,
        "total_gap": total,
        "closes": abs(clock_alone + cycle_term + season_term - total),
        # the honest characterisation of "exact", computed rather than
        # asserted: M3.5's canonical tie-break drifts 1e-12..1e-10 by
        # its own measurement, so an absolute gap means nothing without
        # the magnitude it sits on.
        "clock_alone_relative": abs(clock_alone) / static,
        "tie_break_noise_floor": 1e-9,
        "frozen_cycle_penalty": seasons_only - as_shipped,
    }


# ===================================================================== #
#  M24's table, restated in the world where it is true
# ===================================================================== #

def scenario_table(world, verbose=True):
    """Every shipped scenario, static against twelve months, on the
    FLATTENED world — profiles stripped, floor rule everywhere.

    M24's table was not wrong; it was measured in a world that did not
    yet have seasons or cycle stores, and so it silently became a
    measurement of something else when Phase 6 arrived. This is the same
    claim asked in the world where it still holds.

    A TIMED scenario is a row, never a crash. M24's table had eleven
    scenarios because Phase 5's timed instruments did not exist yet;
    three now do, and the engine rightly REFUSES to apply a month range
    to a single-period world ("a month range here would read like a
    timed shock and behave like a permanent one"). There is no static
    twin to compare such a scenario against — that is a fact about the
    question, not a gap in the measurement — so it is recorded with the
    engine's own refusal on its face.
    """
    flat = frozen(unprofiled(world))
    rows = []
    for path in sorted(SCENARIOS.glob("*.json")):
        scn = load_scenario(path)
        timed = solve(apply(flat, scn))
        try:
            static = solve(apply(flat.collapsed(), scn))
        except ScenarioError as exc:
            rows.append({
                "scenario": path.stem,
                "comparable": False,
                "why": str(exc).replace(str(ROOT) + "\\", "")
                                .replace(str(ROOT) + "/", ""),
                "timed_freight": timed.total_cost - timed.carrying_charge,
                "carrying_charge": timed.carrying_charge,
                "unmet_timed": sum(s["volume"] for s in timed.shortages),
            })
            if verbose:
                print(f"  {path.stem:26s} NOT COMPARABLE — names months, so "
                      f"it has no static twin")
            continue
        tf = timed.total_cost - timed.carrying_charge
        unmet_t = sum(s["volume"] for s in timed.shortages)
        unmet_s = sum(s["volume"] for s in static.shortages)
        pt = {(p["node"], p["commodity"]): p["price"]
              for p in timed.prices if p["determinate"]}
        ps = {(p["node"], p["commodity"]): p["price"]
              for p in static.prices if p["determinate"]}
        price_gap = max((abs(pt[k] - v) for k, v in ps.items() if k in pt),
                        default=0.0)
        row = {
            "scenario": path.stem,
            "comparable": True,
            "static_freight": static.total_cost,
            "timed_freight": tf,
            "freight_gap": tf - static.total_cost,
            "carrying_charge": timed.carrying_charge,
            "unmet_static": unmet_s,
            "unmet_timed": unmet_t,
            "unmet_gap": unmet_t - unmet_s,
            "price_gap": price_gap,
        }
        rows.append(row)
        if verbose:
            print(f"  {path.stem:26s} freight gap {row['freight_gap']:12.3e}"
                  f"   price gap {price_gap:10.3e}   unmet gap "
                  f"{row['unmet_gap']:10.3e}")
    return rows


def build(verbose=True):
    world = load(WORLD)
    started = time.time()
    dec = decompose(world, verbose=verbose)
    if verbose:
        print()
        print("M24's TABLE, restated on the FLATTENED world")
        print("=" * 72)
    rows = scenario_table(world, verbose=verbose)

    cycle_stores = [f"{n.id}/{c}/{st.label}"
                    for n in world.nodes
                    for c, held in (n.stores or {}).items()
                    for st in held if st.boundary == "cycle"]
    profiles = sorted(
        f"{n.id}/{c}"
        for n in world.nodes
        for c in set(list((n.production_profile or {}).keys())
                     + list((n.consumption_profile or {}).keys())))

    return {
        "built": time.strftime("%Y-%m-%d"),
        "what": (
            "M64: clock neutrality CORRECTED, not retired. M24 recorded "
            "that the static and twelve-month worlds give the same "
            "freight answer, on its own stated precondition 'no store may "
            "move'. Phase 6 broke that precondition deliberately (three "
            "CYCLE stores move stock by design; collapsed() strips the "
            "seasons too) and M58 read the residue as an EXPIRED "
            "identity. Measured here: restore the precondition on BOTH "
            "sides and the gap falls to the solver's canonicalisation "
            "noise — see clock_alone and clock_alone_relative below, "
            "against the 249.8 and -69.3 the two mechanisms carry. The "
            "clock by itself still changes nothing. What Phase 6 added "
            "was two named mechanisms, decomposed below."),
        "supersedes": (
            "the per-scenario table M24 wrote on 2026-08-26, which was "
            "measured on the pre-Phase-6 world and had no direction test "
            "behind it. The table is kept, restated on the FLATTENED "
            "world where the claim is still true, and across every "
            "shipped scenario rather than M24's eleven."),
        "armed_by": (
            "tests/test_invariants.py::"
            "test_the_clock_neutrality_record_still_describes_this_world"),
        "regenerate": "python tools/m64_clock.py",
        "world": "data/world.json",
        "periods": world.periods,
        "decomposition": dec,
        "cycle_stores": cycle_stores,
        "profiles": profiles,
        "reading": (
            "The clock alone is exact. The cycle stores make the "
            "twelve-month world dearer in FREIGHT (they move cargo the "
            "static world never moves) and the seasons pull the other "
            "way. Freezing the cycle stores while the seasons still run "
            "costs the penalty recorded above — a seasonal world denied "
            "its seasonal stores starves, which is M30's per-store "
            "boundary decision measured on the real dataset."),
        "scenarios": rows,
        "seconds": round(time.time() - started, 1),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    data = build(verbose=not args.quiet)
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    rows = [r for r in data["scenarios"] if r["comparable"]]
    worst = max(abs(r["freight_gap"]) for r in rows)
    print()
    skipped = [r["scenario"] for r in data["scenarios"]
               if not r["comparable"]]
    print(f"  worst per-scenario freight gap on the flattened world: "
          f"{worst:.3e}  (over {len(rows)} scenarios)")
    if skipped:
        print(f"  {len(skipped)} name months and have no static twin: "
              f"{', '.join(skipped)}")
    print(f"wrote {OUT.relative_to(ROOT)} in {data['seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
