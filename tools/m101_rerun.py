"""m101_rerun.py - the M101 pipes and tolls round, before and after, scored
against the predictions committed in snapshots/pre_m101/EXPECTATIONS.md.

    .venv\\Scripts\\python.exe tools/m101_rerun.py

The round: the Saudi line ends on the Red Sea at Yanbu's loading capacity,
five pipes added, Baku-Ceyhan at BOTAS's figure, Canada's crude held to its
two tanker outlets, and a canal toll on crude and grain at Suez and Panama.
Reads `snapshots/pre_m101/`, `snapshots/` and the dataset, and writes
`snapshots/hardening_m101.json`.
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
PRE = SNAP / "pre_m101"
OUT = SNAP / "hardening_m101.json"

# earlier rounds' readers, by headline: the same question read the same way
_READ = {name: (fname, read) for name, fname, read, _p, _t in M97_ROWS}


def _near(limit):
    return lambda b, a: abs(a - b) <= limit


def _between(low, high):
    return lambda b, a: low <= a <= high


_AGAIN = [
    ("baseline bill", "no row: seen before the predictions", None),
    ("hormuz_closed unmet (Mt)",
     "no row: seen before the predictions (463.7)", None),
    ("strait total, spread across the binding storage cases (Mt)",
     "row 1: under 1e-9", lambda b, a: a < 1e-9),
    ("storage cases that go short with room left in the strait",
     "row 1: none", lambda b, a: a == 0),
    ("south_korea's gas mandate (Mt)", "row 2: does not move", _near(1e-6)),
    ("implied fear (p)", "row 3: between 0.06 and 0.16", _between(.06, .16)),
    ("value of foresight, 2026 window (Mt unmet)",
     "row 4: between 25 and 50", _between(25, 50)),
    ("duration asymmetry (too short over too long)", "row 5: rises above 3",
     lambda b, a: a > 3),
    ("2022 largest unmet under any belief (Mt)", "row 6: still zero",
     lambda b, a: a < 1e-6),
    ("pooling premium", "row 7: between 30 and 150", _between(30, 150)),
    ("pooling premium, four-way closure gap", "row 7: closes to 1e-6",
     lambda b, a: a < 1e-6),
    ("implied rolling hazard", "row 8: moves by under 0.01", _near(.01)),
    ("2022 gas backtest, LNG shed (Mt)", "row 9: moves by no more than 0.5",
     _near(.5)),
    ("japan's address under every rule (cells that are a tie, of 12)",
     "row 10: a tie in all twelve", lambda b, a: a == 12),
    ("months 1-4 is the worst window (1 = yes)", "row 11: yes",
     lambda b, a: a == 1),
    ("unmet when a four-month closure lands in months 1-4 (Mt)",
     "row 11: between 30 and 70", _between(30, 70)),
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
    ("foresight LNG pre-build at the seam (Mt)", "row 17: between 9 and 14",
     _between(9, 14)),
    ("cost of pinning japan under foresight", "no row: recorded", None),
    ("remembered or derived leaves in the census", "no row: recorded", None),
]

ROWS = [(name, *_READ[name], prediction, test)
        for name, prediction, test in _AGAIN]

# rows that missed when the round was scored; the record's test compares
KNOWN_WRONG = ["duration asymmetry (too short over too long)"]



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
    gas = [k for k in both if "lng" in k]
    if not gas or len(gas) == len(both):
        raise SystemExit("cannot tell gas prices from the rest: the price "
                         "keys changed, so row 15 would pass on nothing")
    moved = {k: [round(pb[k], 3), round(pa[k], 3)] for k in both
             if abs(pa[k] - pb[k]) > 0.01}
    worst = max(abs(pa[k] - pb[k]) for k in gas)
    add("largest move in an undisturbed gas price", "current.json",
        None, worst, "row 15: no more than 0.01", worst <= 0.01)
    add("undisturbed prices that moved by more than 0.01", "current.json",
        None, len(moved), "no row: recorded", None, note=moved)
    low, room = _rent_bound()
    add("room between the worst monthly grain price and the rent bound",
        "data/world.json", None, room, "row 16: never negative",
        room >= -1e-6, note={"lowest monthly grain price": low})

    scored = [r for r in rows if r["held"] is not None]
    wrong = [r["headline"] for r in scored if not r["held"]]
    OUT.write_text(json.dumps({
        "what": __doc__.splitlines()[0],
        "round": "M101, 2026-12-31: the pipes and their real endings, "
                 "Canada's two tanker outlets, and the canal tolls on crude "
                 "and grain",
        "source": "data/m99_staging/pipes.json, data/m101_staging/tolls.json",
        "expectations": "snapshots/pre_m101/EXPECTATIONS.md (committed "
                        "before the regeneration)",
        "regenerate": "python tools/m101_rerun.py",
        "rows": rows, "held": len(scored) - len(wrong), "scored": len(scored),
        "wrong": wrong}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(scored) - len(wrong)} of {len(scored)} checks held; wrote "
          f"{OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
