"""M66: the reduction, PROVED rather than asserted.

The Phase 14 spec's containment rule (M23's, M30's, M39's, M61's): the
absent parameter must reduce to today's behaviour BIT-EXACT, shown by a
zero-difference snapshot. `shock.solve_duration_surprise` with no belief,
or with a belief equal to the truth, must BE the shipped solve — the
ordinary foresight solve at announced=1, `solve_surprise` later.

Two checks per pair, because they are different claims:
  * `tools/snapshot.py`'s own `compare` — the project's standing diff,
    at its standing 1e-9 tolerance: ZERO differences.
  * an EXACT pass with no tolerance at all — every float in every locked
    shape compared with `==`. The reduction is a delegation, so nothing
    less than identical is acceptable, and the largest gap is printed.

Writes nothing: the property is pinned in tests/test_invariants.py, so a
record file here would only be one more artifact to go stale (M64).
Exits non-zero on any difference.  Run:  python tools/m66_reduction.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import snapshot                                           # noqa: E402
from engine import shock, solver                          # noqa: E402
from engine.world import load                             # noqa: E402

SCENARIO = ROOT / "scenarios" / "hormuz_2026_timed.json"


def shaped(sol, label):
    """A Solution in `snapshot.take`'s shape, so `snapshot.compare` can
    diff two solves of the same world."""
    return {
        "meta": {"label": label, "world_sha256": "same world"},
        "total_cost": sol.total_cost,
        "flows": {f'{f["edge"]}|{f["commodity"]}': f["volume"]
                  for f in sol.flows},
        "prices": {f'{p["node"]}|{p["commodity"]}': {
            "price": p["price"], "determinate": bool(p["determinate"])}
            for p in sol.prices},
        "shortages": {f'{s["node"]}|{s["commodity"]}': s["volume"]
                      for s in sol.shortages},
        "production_used": {f'{p["node"]}|{p["commodity"]}': p["volume"]
                            for p in sol.production_used},
        "utilizations": {u["chokepoint"]: {
            "used": u["used"], "capacity": u["capacity"],
            "utilization": u["utilization"]} for u in sol.utilizations},
        "carrying_charge": sol.carrying_charge,
        "period_flows": {f'{f["edge"]}|{f["commodity"]}|{f["month"]}':
                         f["volume"] for f in sol.period_flows},
        "period_shortages": {f'{s["node"]}|{s["commodity"]}|{s["month"]}':
                             s["volume"] for s in sol.period_shortages},
        "stock_levels": {f'{r["node"]}|{r["commodity"]}|{r["store"]}|'
                         f'{r["month"]}': r["closing"]
                         for r in sol.stock_levels},
        "census": {},
    }


def exact_gap(a, b):
    """The largest absolute difference between two shaped snapshots with
    NO tolerance, over every float they hold; inf if their keys differ."""
    worst = abs(a["total_cost"] - b["total_cost"])
    worst = max(worst, abs(a["carrying_charge"] - b["carrying_charge"]))
    for key in ("flows", "shortages", "production_used", "period_flows",
                "period_shortages", "stock_levels"):
        if set(a[key]) != set(b[key]):
            return float("inf")
        worst = max([worst] + [abs(a[key][k] - b[key][k]) for k in a[key]])
    if set(a["prices"]) != set(b["prices"]):
        return float("inf")
    worst = max([worst] + [abs(a["prices"][k]["price"]
                               - b["prices"][k]["price"])
                           for k in a["prices"]])
    return worst


def main():
    world = load(shock.DEFAULT_WORLD)
    truth = shock.load_scenario(SCENARIO)
    S, E = shock.physical_window(world, truth)
    pairs = [
        ("no belief, full warning   vs  solve(apply(world, scenario))",
         lambda: solver.solve(shock.apply(world, truth)),
         lambda: shock.solve_duration_surprise(world, truth)),
        (f"belief == truth ({E}), full warning  vs  the same",
         lambda: solver.solve(shock.apply(world, truth)),
         lambda: shock.solve_duration_surprise(world, truth, E)),
        (f"belief == truth ({E}), announced 2   vs  solve_surprise(.., 2)",
         lambda: shock.solve_surprise(world, truth, 2),
         lambda: shock.solve_duration_surprise(world, truth, E, 2)),
        (f"no belief, announced {S}          vs  solve_surprise(.., {S})",
         lambda: shock.solve_surprise(world, truth, S),
         lambda: shock.solve_duration_surprise(world, truth, None, S)),
    ]
    failed = False
    for title, shipped, new in pairs:
        a, b = shaped(shipped(), "shipped"), shaped(new(), "M66")
        n = snapshot.total_changes(snapshot.compare(a, b))
        gap = exact_gap(a, b)
        ok = n == 0 and gap == 0.0
        failed = failed or not ok
        print(f"{'PASS' if ok else 'FAIL'}  {title}")
        print(f"      snapshot differences: {n}   exact gap, no tolerance: "
              f"{gap:.1e}   bill {b['total_cost']:.6f}")
    print()
    print("THE REDUCTION IS BIT-EXACT." if not failed else
          "THE REDUCTION IS BROKEN — the absent belief is not today's solve.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
