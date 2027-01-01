"""m105_rerun.py - the M105 freight round, before and after, scored against
the predictions committed in snapshots/pre_m105/EXPECTATIONS.md.

    .venv\\Scripts\\python.exe tools/m105_rerun.py

The round: every sea lane charges each cargo its own sourced 2025 freight
rate (oil 1.59, grain 2.61, gas 3.04 per tonne per 1,000 km, from 1.0 for
all), canal tolls are charged for both passages, and gas pays them.
Reads `snapshots/pre_m105/`, `snapshots/` and the dataset, and writes
`snapshots/hardening_m105.json`.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from m84_rerun import _load                                        # noqa: E402
from m93_rerun import _prices, _rent_bound                         # noqa: E402
from m97_rerun import ROWS as M97_ROWS                             # noqa: E402

SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m105"
OUT = SNAP / "hardening_m105.json"

# earlier rounds' readers, by headline: the same question read the same way
_READ = {name: (fname, read) for name, fname, read, _p, _t in M97_ROWS}


def _near(limit):
    return lambda b, a: abs(a - b) <= limit


def _between(low, high):
    return lambda b, a: low <= a <= high


_AGAIN = [
    ("baseline bill", "no row: seen before the predictions", None),
    ("hormuz_closed unmet (Mt)", "no row: seen before the predictions", None),
    ("strait total, spread across the binding storage cases (Mt)",
     "row 1: under 1e-9", lambda b, a: a < 1e-9),
    ("storage cases that go short with room left in the strait",
     "row 1: none", lambda b, a: a == 0),
    ("south_korea's gas mandate (Mt)", "row 2: does not move", _near(1e-6)),
    ("implied fear (p)", "row 3: rises, to between 0.10 and 0.16",
     _between(.10, .16)),
    ("value of foresight, 2026 window (Mt unmet)",
     "row 4: moves by under 2", _near(2)),
    ("duration asymmetry (too short over too long)",
     "row 5: between 2 and 4", _between(2, 4)),
    ("2022 largest unmet under any belief (Mt)", "row 6: still zero",
     lambda b, a: a < 1e-6),
    ("pooling premium", "row 7: rises, to between 60 and 200",
     _between(60, 200)),
    ("pooling premium, four-way closure gap", "row 7: closes to 1e-6",
     lambda b, a: a < 1e-6),
    ("implied rolling hazard", "row 8: moves by under 0.01", _near(.01)),
    ("2022 gas backtest, LNG shed (Mt)", "row 9: moves by no more than 1",
     _near(1)),
    ("japan's address under every rule (cells that are a tie, of 12)",
     "row 10: a tie in all twelve", lambda b, a: a == 12),
    ("months 1-4 is the worst window (1 = yes)", "row 11: yes",
     lambda b, a: a == 1),
    ("unmet when a four-month closure lands in months 1-4 (Mt)",
     "row 11: moves by under 3", _near(3)),
    ("largest unmet of the other closure windows (Mt)",
     "row 11: under 25", lambda b, a: a < 25),
    ("US release: worst residual at any announcement month (Mt)",
     "row 12: under 1e-3", lambda b, a: a < 1e-3),
    ("2022: share of the release drawn", "row 13: all of it",
     lambda b, a: abs(a - 1) < 1e-6),
    ("2022: month the release peaks", "row 13: still month 3",
     lambda b, a: a == 3),
    ("2022: unmet with the release (Mt)", "row 13: none",
     lambda b, a: a < 1e-6),
    ("the clock alone, relative gap", "row 14: under 1e-9",
     lambda b, a: a < 1e-9),
    ("foresight LNG pre-build at the seam (Mt)", "row 16: between 9 and 14",
     _between(9, 14)),
    ("cost of pinning japan under foresight",
     "row 17: rises, to between 2 and 6", _between(2, 6)),
    ("remembered or derived leaves in the census", "no row: recorded", None),
]

ROWS = [(name, *_READ[name], prediction, test)
        for name, prediction, test in _AGAIN]


def _silos_ahead(d):
    """How many counted silos track their readings better than one that
    never moved."""
    return sum(1 for s in d["silo_cycles"].values()
               if s["mean_error_mt"] < s["mean_error_if_the_silo_never_moved_mt"])


def _black_sea_share(d):
    """The dearest four-month Black Sea closure, as a share of the
    undisturbed bill."""
    return (d["summary"]["today"]["dearest_rise"]
            / d["undisturbed_bill_january_year"])


ROWS += [
    ("grain silos that beat one that never moves (of seven)",
     "seasons_scorecard.json", _silos_ahead, "row 19: six",
     lambda b, a: a == 6),
    ("month the US grain silo is lowest", "seasons_scorecard.json",
     lambda d: d["us_grain_cycle"]["trough_month"], "row 20: August",
     lambda b, a: a == 8),
    ("Black Sea closure: most grain unmet in any month it lands (Mt)",
     "grain_window_sweep.json",
     lambda d: max(s["most_unmet_grain_mt"] for s in d["summary"].values()),
     "row 21: none", lambda b, a: a < 1e-6),
    ("Black Sea closure: dearest month, share of the bill",
     "grain_window_sweep.json", _black_sea_share, "row 21: under 1%",
     lambda b, a: a < 0.01),
]

# rows that missed when the round was scored; the record's test compares
KNOWN_WRONG = ["implied fear (p)", "largest FALL in an undisturbed price"]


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
    if len(both) < 50:
        raise SystemExit("too few comparable prices: the price keys "
                         "changed, so row 18 would pass on nothing")
    fell = {k: [round(pb[k], 3), round(pa[k], 3)] for k in both
            if pa[k] - pb[k] < -0.5}
    drop = max(0.0, max(pb[k] - pa[k] for k in both))
    add("largest FALL in an undisturbed price", "current.json", None, drop,
        "row 18: no more than 0.5", drop <= 0.5, note=fell)
    for cargo in ("crude_oil", "lng", "grain"):
        ks = [k for k in both if cargo in k]
        if not ks:
            raise SystemExit(f"no {cargo} prices found by key")
        rises = sorted(pa[k] - pb[k] for k in ks)
        add(f"{cargo}: median change in an undisturbed price", "current.json",
            None, rises[len(rises) // 2], "no row: recorded", None,
            note={"smallest": round(rises[0], 3),
                  "largest": round(rises[-1], 3), "prices": len(ks)})
    low, room = _rent_bound()
    add("room between the worst monthly grain price and the rent bound",
        "data/world.json", None, room, "row 15: never negative",
        room >= -1e-6, note={"lowest monthly grain price": low})

    scored = [r for r in rows if r["held"] is not None]
    wrong = [r["headline"] for r in scored if not r["held"]]
    OUT.write_text(json.dumps({
        "what": __doc__.splitlines()[0],
        "round": "M105, 2027-01-01: sea freight by cargo at sourced 2025 "
                 "rates, canal tolls for both passages, and gas paying them",
        "source": "data/m103_staging/freight.json, "
                  "data/m101_staging/tolls.json",
        "expectations": "snapshots/pre_m105/EXPECTATIONS.md (committed "
                        "before the regeneration)",
        "regenerate": "python tools/m105_rerun.py",
        "rows": rows, "held": len(scored) - len(wrong), "scored": len(scored),
        "wrong": wrong}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(scored) - len(wrong)} of {len(scored)} checks held; wrote "
          f"{OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
