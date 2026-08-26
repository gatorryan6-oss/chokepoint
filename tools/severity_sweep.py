"""severity_sweep.py — how much fear does it take to stop a cargo sailing?

Run:
    python tools/severity_sweep.py                 sweep and write the records
    python tools/severity_sweep.py --show          sweep, write, and print the table
    python tools/severity_sweep.py --out PATH      write somewhere else

WHY THIS EXISTS (Phase 3, M14)
The contested backtest answers one question at one severity: what does the
sourced 2Q26 war-risk rate do to a throttled Hormuz? The more useful question
is the shape of the curve around it — at what premium does each cargo stop
sailing, and how far is the real 2Q26 level from that tipping point? That is
a sweep, and the answer is a data product, not a sentence: re-solve the
throttled world at a ladder of severities and record what crossed the strait
at each one.

STORE, DON'T JUST DRAW. The records go to JSON so a later phase (or the
console, someday) can re-plot the tipping point without re-solving, and so
the table in DATA_NOTES.md is drawn FROM data rather than being the only
copy of it.

WHERE THE FILE LIVES, AND WHY NOT IN data/
`data/` is input the app loads at startup, and it is in verify.py's
SERVED_SOURCES — writing there would make a running server stale (M6's
reasoning). This is an OUTPUT nothing serves, so it lives beside the
snapshots.

THE GRID IS FINE WHERE IT MATTERS. The flip is sharp: LNG goes from flowing
to zero between two adjacent hundredths of a severity point. A uniform grid
coarse enough to reach severity 2.0 would step straight over it, so the
ladder is dense from 0 to 0.2 and coarse above — and the exact flip is then
BISECTED rather than read off the grid, because a tipping point quoted from
a grid is really a statement about the grid.

This is a CONSUMER of the engine, never a part of it — the same side of the
boundary as mapview.py and snapshot.py, and for the same reason.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver          # noqa: E402
from engine.world import load             # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
# M19: the default output is the TRANCHED engine's sweep (v2). The M14
# file, snapshots/severity_sweep.json, is a FROZEN HISTORICAL DOCUMENT of
# the uniform-penalty engine — the record of the bang-bang cliff — and
# this tool now refuses to overwrite it, because regenerating it on the
# tranched engine would replace the phase's before-measurement with its
# after and call the result history.
OUT_FILE = ROOT / "snapshots" / "severity_sweep_tranched.json"
HISTORICAL_FILE = ROOT / "snapshots" / "severity_sweep.json"

# The throttle the 2026 backtest uses, unchanged from M10. The sweep varies
# ONLY the severity, so every row is comparable to `hormuz_2026.json` at
# severity 0 and to `hormuz_2026_contested.json` at severity 1.0.
CHOKEPOINT = "hormuz"
THROTTLE_FACTOR = 0.1578

# Dense where the flip is, coarse where it is not. See the module docstring.
GRID = ([round(0.01 * i, 2) for i in range(0, 21)]          # 0.00 .. 0.20
        + [0.25, 0.3, 0.4, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0])

# How small a volume counts as "not sailing". Flows are in Mt/yr, so this is
# a hundred tonnes a year — comfortably solver noise, nowhere near cargo.
GONE = 1e-6


def _mods(severity):
    mods = [{"op": "scale_capacity", "chokepoint": CHOKEPOINT,
             "factor": THROTTLE_FACTOR}]
    if severity > 0:
        mods.append({"op": "contest_chokepoint", "chokepoint": CHOKEPOINT,
                     "severity": severity})
    return mods


def _through(world, sol, cp_id, commodity):
    """Total volume of one commodity across every lane transiting cp_id."""
    ids = {e.id for e in world.edges_through(cp_id)}
    return sum(f["volume"] for f in sol.flows
               if f["edge"] in ids and f["commodity"] == commodity)


def _solve_at(world, severity):
    shocked = shock.apply(world, {"name": f"severity {severity}",
                                  "modifications": _mods(severity)})
    return shocked, solver.solve(shocked)


def sweep(world, grid=GRID):
    """One record per severity step. Volumes are Mt/yr through the strait."""
    commodities = sorted(world.commodities)
    base = solver.solve(world)
    baseline = {c: _through(world, base, CHOKEPOINT, c) for c in commodities}

    records = []
    for severity in grid:
        shocked, sol = _solve_at(world, severity)
        util = sol.utilization_of(CHOKEPOINT)
        rec = {
            "severity": severity,
            "premium_per_tonne": {
                c: round(world.war_risk_premium.get(c, 0.0) * severity, 6)
                for c in commodities},
            "through_chokepoint": {
                c: round(_through(shocked, sol, CHOKEPOINT, c), 6)
                for c in commodities},
            "total_cost": round(sol.total_cost, 4),
            "unmet_demand": round(
                sum(s["volume"] for s in sol.shortages), 4),
            "utilization": round(util["utilization"], 6) if util else None,
        }
        rec["pct_change_vs_baseline"] = {
            c: (None if baseline[c] == 0 else
                round((rec["through_chokepoint"][c] - baseline[c])
                      / baseline[c], 6))
            for c in commodities}
        rec["still_sailing"] = sorted(
            c for c in commodities
            if rec["through_chokepoint"][c] > GONE)
        records.append(rec)
    return baseline, records


def bisect_flip(world, commodity, lo, hi, rounds=32):
    """The severity at which `commodity` stops crossing, to solver precision.

    `lo` must be a severity where it still sails and `hi` one where it does
    not. Bisected rather than read off the grid: a tipping point quoted from
    a grid is a statement about the grid.
    """
    def sails(sev):
        shocked, sol = _solve_at(world, sev)
        return _through(shocked, sol, CHOKEPOINT, commodity) > GONE

    if not sails(lo):
        return None                       # already gone at the low end
    if sails(hi):
        return None                       # still sailing at the high end
    for _ in range(rounds):
        mid = (lo + hi) / 2
        if sails(mid):
            lo = mid
        else:
            hi = mid
    return hi


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Sweep war-risk severity on a throttled chokepoint and "
                    "record what still crosses it.")
    ap.add_argument("--world", default=str(WORLD_FILE))
    ap.add_argument("--out", default=str(OUT_FILE))
    ap.add_argument("--show", action="store_true",
                    help="print the table as well as writing it")
    args = ap.parse_args(argv)

    if Path(args.out).resolve() == HISTORICAL_FILE.resolve():
        raise SystemExit(
            f"{HISTORICAL_FILE} is the frozen M14 record of the "
            "uniform-penalty engine and must not be regenerated — the "
            "tranched engine measuring itself into that file would erase "
            "the phase's before/after. Write to the default "
            f"({OUT_FILE.name}) or another path.")

    # M24: the sweep is a measurement OF THE STATIC ENGINE — both stored
    # records were made on it, and their live-agreement tests replay them.
    # Collapsing the clock keeps this instrument asking the question it was
    # built to ask instead of quietly becoming a measurement of whatever
    # the twelve-month world does next. The dataset is annual either way,
    # and at one period a store emits no column, so this IS the pre-clock
    # world rather than a conversion of it.
    world = load(args.world).collapsed()
    if not world.war_risk_premium:
        raise SystemExit(
            "this world carries no war-risk premium schedule, so every "
            "severity would be a no-op and the sweep would be a flat line "
            "that looks like a finding. Check data/world.json's war_risk "
            "block.")

    baseline, records = sweep(world)

    # Where each cargo stops sailing: find the grid interval that brackets
    # the flip, then bisect inside it.
    flips = {}
    for c in sorted(world.commodities):
        prev = None
        for rec in records:
            if prev is not None and c in prev["still_sailing"] \
                    and c not in rec["still_sailing"]:
                sev = bisect_flip(world, c, prev["severity"], rec["severity"])
                if sev is not None:
                    flips[c] = {
                        "severity": round(sev, 8),
                        "premium_per_tonne": round(
                            world.war_risk_premium[c] * sev, 4),
                        "bracketed_by": [prev["severity"], rec["severity"]],
                        # How many times this flip premium the real 2Q26
                        # rate was. >1 means reality was well past the point
                        # where this model stops sailing the cargo.
                        "sourced_2q26_is_this_many_times_the_flip":
                            round(1.0 / sev, 2),
                    }
                break
            prev = rec

    out = {
        "what": "war-risk severity sweep on a throttled chokepoint "
                "(M14 design; M19 run on the tranched-demand engine)",
        "chokepoint": CHOKEPOINT,
        "throttle_factor": THROTTLE_FACTOR,
        "severity_1_means": "the sourced 2Q26 Hormuz war-risk rate — 3% of "
                            "hull value per transit, hull cover only "
                            "(DATA_NOTES M11/M12)",
        "premium_at_severity_1": {c: world.war_risk_premium.get(c)
                                  for c in sorted(world.commodities)},
        "baseline_through_chokepoint": {c: round(v, 6)
                                        for c, v in baseline.items()},
        "flip_points": flips,
        "records": records,
    }
    path = Path(args.out)
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(records)} records -> {path}")
    for c, f in sorted(flips.items()):
        print(f"  {c:<10} stops crossing at severity {f['severity']:.4f} "
              f"= {f['premium_per_tonne']:,.2f}/t — the sourced 2Q26 rate "
              f"is {f['sourced_2q26_is_this_many_times_the_flip']:.1f}x that")

    if args.show:
        comms = sorted(world.commodities)
        print()
        head = f"{'sev':>6}" + "".join(f"{c[:5]+' /t':>11}" for c in comms) \
            + "".join(f"{c[:5]+' Mt':>11}" for c in comms)
        print(head)
        for r in records:
            print(f"{r['severity']:>6.2f}"
                  + "".join(f"{r['premium_per_tonne'][c]:>11,.2f}"
                            for c in comms)
                  + "".join(f"{r['through_chokepoint'][c]:>11,.1f}"
                            for c in comms))


if __name__ == "__main__":
    main()
