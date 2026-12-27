"""m93_rerun.py - the M93 grain round, before and after, scored against the
predictions committed in snapshots/pre_m93/EXPECTATIONS.md.

    .venv\\Scripts\\python.exe tools/m93_rerun.py

The round: every grain crop and grain use from one USDA table, netted to the
modelled world, and seven counted silos with harvest seasons
(data/m93_staging/psd_net.json). Oil and gas data untouched.
Reads `snapshots/pre_m93/`, `snapshots/` and the dataset, and writes
`snapshots/hardening_m93.json`. It solves the undisturbed world once, for
prediction 16. One file per round, as M84's and M86's were.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from m84_rerun import _load, _mid, _sweep                          # noqa: E402
from m86_rerun import ROWS as M86_ROWS                             # noqa: E402

SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m93"
OUT = SNAP / "hardening_m93.json"

# M86's readers, by headline: the same question read the same way
_M86 = {name: (fname, read) for name, fname, read, _p, _t in M86_ROWS}

# headline (a key of _M86), prediction (EXPECTATIONS.md row), test
_AGAIN = [
    ("baseline bill", "no row: seen before the predictions were written", None),
    ("strait total, spread across the binding storage cases (Mt)",
     "row 1: the strait identity holds (first read 0.1099: the tool counted "
     "a strait 99.46% full as full; the tool now requires 100%)",
     lambda b, a: a < 1e-9),
    ("south_korea's gas mandate (Mt)", "row 2: does not move",
     lambda b, a: abs(a - b) < 1e-6),
    ("value of foresight, 2026 window (Mt unmet)", "row 3: between 22 and 31",
     lambda b, a: 22 <= a <= 31),
    ("implied fear (p)", "row 4: between 0.13 and 0.20",
     lambda b, a: 0.13 <= a <= 0.20),
    ("foresight LNG pre-build at the seam (Mt)", "row 5: moves by under 0.5",
     lambda b, a: abs(a - b) < 0.5),
    ("cost of pinning japan under foresight", "row 6: under 5",
     lambda b, a: a < 5),
    ("duration asymmetry (too short over too long)", "row 7: stays above 10",
     lambda b, a: a > 10),
    ("2022 largest unmet under any belief (Mt)", "row 7: still zero",
     lambda b, a: a < 1e-6),
    ("pooling premium", "row 8: between 40 and 90",
     lambda b, a: 40 <= a <= 90),
    ("pooling premium, four-way closure gap", "row 8: closes to 1e-6",
     lambda b, a: a < 1e-6),
    ("implied rolling hazard", "row 9: moves by under 0.003",
     lambda b, a: abs(a - b) < 3e-3),
    ("hormuz_closed unmet (Mt)", "row 10: rises to between 397 and 408",
     lambda b, a: 397 <= a <= 408),
    ("2022 gas backtest, LNG shed (Mt)", "row 11: moves by no more than 0.5",
     lambda b, a: abs(a - b) <= 0.5),
    ("japan's address under every rule (cells that are a tie, of 12)",
     "row 12: a tie in all twelve", lambda b, a: a == 12),
    ("remembered or derived leaves in the census", "no row: recorded", None),
]


def _sweep_shape(d):
    """(is months 1-4 the worst window, the largest unmet of the others)"""
    w = d["window_sweep"]
    others = [r["unmet_total_mt"] for k, r in w["sweep"].items()
              if k != "months_1-4"]
    return w["worst_window"] == "months_1-4", max(others)


def _point(label):
    return lambda d: d["us_grain_cycle"]["points"][label]["error_pct"]


ROWS = [(name, *_M86[name], prediction, test)
        for name, prediction, test in _AGAIN] + [
    ("unmet when a four-month closure lands in months 1-4 (Mt)",
     "seasons_scorecard.json",
     lambda d: d["window_sweep"]["sweep"]["months_1-4"]["unmet_total_mt"],
     "no row: recorded", None),
    ("largest unmet of the other closure windows (Mt)",
     "seasons_scorecard.json", lambda d: _sweep_shape(d)[1],
     "row 13: under 5", lambda b, a: a < 5),
    ("months 1-4 is the worst window (1 = yes)", "seasons_scorecard.json",
     lambda d: int(_sweep_shape(d)[0]), "row 13: yes", lambda b, a: a == 1),
    ("storage cases that go short with room left in the strait",
     "hormuz_2026_scorecard.json",
     lambda d: len(d["strait_mix"].get("short_with_room_in_the_strait", [])),
     "row 1, the half that can fail (added at scoring)",
     lambda b, a: a == 0),
    ("month the US grain silo is lowest", "seasons_scorecard.json",
     lambda d: d["us_grain_cycle"]["trough_month"], "row 14: August",
     lambda b, a: a == 8),
    ("US silo error, June 1 (%)", "seasons_scorecard.json",
     _point("Jun 1 2026"), "no row: seen before the predictions", None),
    ("US silo error, September 1 (%)", "seasons_scorecard.json",
     _point("Sep 1 2025"),
     "no row: seen before the predictions (-17.2 then). Partly a tie: read "
     "it as a range, never as this one number", None),
]

# rows that missed when the round was scored; the record's test compares
KNOWN_WRONG = ["largest move in an undisturbed oil or gas price"]


def _prices(d):
    return {k: r["price"] for k, r in d["prices"].items()
            if r.get("determinate")}


def _rent_bound():
    """Row 16: the worst monthly grain price, and how far it sits above the
    lowest that storage rent can explain (negative = bound broken)."""
    from engine.solver import solve
    from engine.world import load
    world = load(ROOT / "data" / "world.json")
    rent = max(s.carry_cost for n in world.nodes
               for s in (n.stores or {}).get("grain", []))
    sol = solve(world)
    T = sol.periods
    recs = [p for p in sol.period_prices
            if p["commodity"] == "grain" and p["determinate"]]
    return (min(p["price"] for p in recs),
            min(p["price"] + rent * (T - p["month"]) / T for p in recs))


def main():
    rows = []

    def add(name, fname, b, a, prediction, held, **extra):
        rows.append({"headline": name, "file": fname, "before": b, "after": a,
                     "change": None if b is None else a - b,
                     "prediction": prediction, "held": held, **extra})
        print(f"{'  ' if held is None else 'OK' if held else 'XX'} {name}: "
              f"{'-' if b is None else format(b, '.6g')} -> {a:.6g}")

    for name, fname, read, prediction, test in ROWS:
        b, a = read(_load(PRE, fname)), read(_load(SNAP, fname))
        add(name, fname, b, a, prediction,
            None if test is None else bool(test(b, a)))

    pb = _prices(_load(PRE, "current.json"))
    pa = _prices(_load(SNAP, "current.json"))
    both = [k for k in pb if k in pa]
    if not both or not any("grain" not in k for k in both):
        raise SystemExit("no comparable oil or gas prices found: the price "
                         "keys changed, so row 15 would pass on nothing")
    worst = max(abs(pa[k] - pb[k]) for k in both if "grain" not in k)
    add("largest move in an undisturbed oil or gas price", "current.json",
        None, worst, "row 15: no more than 0.01", worst <= 0.01)
    moved = {k: [round(pb[k], 3), round(pa[k], 3)] for k in both
             if "grain" in k and abs(pa[k] - pb[k]) > 0.01}
    add("undisturbed grain prices that moved by more than 0.01",
        "current.json", None, len(moved), "no row: recorded", None, note=moved)
    low, room = _rent_bound()
    add("room between the worst monthly grain price and the rent bound",
        "data/world.json", None, room, "row 16: never negative",
        room >= -1e-6, note={"lowest monthly grain price": low})

    scored = [r for r in rows if r["held"] is not None]
    wrong = [r["headline"] for r in scored if not r["held"]]
    OUT.write_text(json.dumps({
        "what": __doc__.splitlines()[0],
        "round": "M93, 2026-12-27: grain netted to the modelled world on USDA "
                 "2025/26, seven counted silos with harvest seasons",
        "source": "data/m93_staging/psd_net.json",
        "expectations": "snapshots/pre_m93/EXPECTATIONS.md (commit 959a99c, "
                        "before the regeneration)",
        "regenerate": "python tools/m93_rerun.py",
        "rows": rows, "held": len(scored) - len(wrong), "scored": len(scored),
        "wrong": wrong}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(scored) - len(wrong)} of {len(scored)} checks held; wrote "
          f"{OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
