"""m97_rerun.py - the M97 oil round, before and after, scored against the
predictions committed in snapshots/pre_m97/EXPECTATIONS.md.

    .venv\\Scripts\\python.exe tools/m97_rerun.py

The round: crude demand from fuel use to refinery intake, crude capacity to
what was pumped plus named spare (data/m96_staging/oil_net.json). Gas and
grain data untouched. Reads `snapshots/pre_m97/`, `snapshots/` and the
dataset, and writes `snapshots/hardening_m97.json`.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from m84_rerun import _load                                        # noqa: E402
from m93_rerun import ROWS as M93_ROWS, _prices, _rent_bound       # noqa: E402

SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m97"
OUT = SNAP / "hardening_m97.json"

# earlier rounds' readers, by headline: the same question read the same way
_READ = {name: (fname, read) for name, fname, read, _p, _t in M93_ROWS}


def _near(limit):
    return lambda b, a: abs(a - b) <= limit


def _between(low, high):
    return lambda b, a: low <= a <= high


_AGAIN = [
    ("baseline bill", "no row: seen before the predictions", None),
    ("value of foresight, 2026 window (Mt unmet)",
     "no row: seen before the predictions (about 53.9)", None),
    ("hormuz_closed unmet (Mt)",
     "no row: seen before the predictions (484.4)", None),
    ("strait total, spread across the binding storage cases (Mt)",
     "row 1: under 1e-9", lambda b, a: a < 1e-9),
    ("storage cases that go short with room left in the strait",
     "row 1: none", lambda b, a: a == 0),
    ("south_korea's gas mandate (Mt)", "row 2: does not move", _near(1e-6)),
    ("implied fear (p)", "row 3: between 0.10 and 0.20", _between(.10, .20)),
    ("foresight LNG pre-build at the seam (Mt)", "row 4: between 11 and 16",
     _between(11, 16)),
    ("cost of pinning japan under foresight", "row 5: under 5",
     lambda b, a: a < 5),
    ("duration asymmetry (too short over too long)", "row 6: stays above 10",
     lambda b, a: a > 10),
    ("2022 largest unmet under any belief (Mt)", "row 6: still zero",
     lambda b, a: a < 1e-6),
    ("pooling premium", "row 7: between 40 and 200", _between(40, 200)),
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
     "row 11: between 60 and 110", _between(60, 110)),
    ("largest unmet of the other closure windows (Mt)",
     "row 11: between 10 and 45", _between(10, 45)),
    ("remembered or derived leaves in the census", "no row: recorded", None),
]


def _release(d):
    h = d["hormuz_2026"]["headline"]
    return max(abs(v) for v in h["release_identity_residual_by_a"].values())


def _spr(key):
    return lambda d: float(d["reference_conclusions"][key])


ROWS = [(name, *_READ[name], prediction, test)
        for name, prediction, test in _AGAIN] + [
    ("US release: worst residual at any announcement month (Mt)",
     "foresight_scorecard.json", _release, "row 12: under 1e-3",
     lambda b, a: a < 1e-3),
    ("2022: share of the release drawn", "spr_2022_scorecard.json",
     _spr("share_of_authorisation_taken"), "row 13: all of it",
     lambda b, a: abs(a - 1) < 1e-6),
    ("2022: month the release peaks", "spr_2022_scorecard.json",
     _spr("peak_month"), "row 13: still month 3", lambda b, a: a == 3),
    ("2022: unmet with the release (Mt)", "spr_2022_scorecard.json",
     _spr("unmet_total_authorised"), "row 13: none", lambda b, a: a < 1e-6),
    ("the clock alone, relative gap", "clock_neutrality.json",
     lambda d: abs(d["decomposition"]["clock_alone_relative"]),
     "row 14: under 1e-9", lambda b, a: a < 1e-9),
]

# rows that missed when the round was scored; the record's test compares
KNOWN_WRONG = ["implied fear (p)",
               "duration asymmetry (too short over too long)",
               "largest move in an undisturbed gas or grain price"]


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
    other = [k for k in both if "crude" not in k]
    if not other or len(other) == len(both):
        raise SystemExit("cannot tell crude prices from the rest: the price "
                         "keys changed, so row 15 would pass on nothing")
    moved = {k: [round(pb[k], 3), round(pa[k], 3)] for k in both
             if abs(pa[k] - pb[k]) > 0.01}
    worst = max(abs(pa[k] - pb[k]) for k in other)
    add("largest move in an undisturbed gas or grain price", "current.json",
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
        "round": "M97, 2026-12-28: crude netted to the modelled world on 2025 "
                 "refinery intake, output and spare capacity",
        "source": "data/m96_staging/oil_net.json",
        "expectations": "snapshots/pre_m97/EXPECTATIONS.md (committed before "
                        "the regeneration)",
        "regenerate": "python tools/m97_rerun.py",
        "rows": rows, "held": len(scored) - len(wrong), "scored": len(scored),
        "wrong": wrong}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(scored) - len(wrong)} of {len(scored)} checks held; wrote "
          f"{OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
