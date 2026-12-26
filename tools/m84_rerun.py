"""m84_rerun.py - the M84 data round, before and after, scored against the
expectations that were committed before any scorecard was regenerated.

    .venv\\Scripts\\python.exe tools/m84_rerun.py

Reads `snapshots/pre_m84/` (every scorecard as it stood before the round)
and the regenerated files beside it, and writes
`snapshots/hardening_m84.json`: one row per headline with its before, its
after, the prediction from `snapshots/pre_m84/EXPECTATIONS.md`, and whether
the prediction held. It solves nothing: it only reads committed records, so
it finishes in a second and can be re-run at any time.

The round: all eleven LNG exporters taken from GIIGNL Annual Report 2026,
"Source of LNG imports in 2025" (data/m84_staging/giignl_exports.json).

M71's `hardening_scorecard.json` is left as the dated record of ITS round;
this file is M84's, in the same spirit, deliberately not merged into it.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m84"
OUT = SNAP / "hardening_m84.json"


def _load(folder, name):
    path = folder / name
    if not path.exists():
        raise SystemExit(f"{path} is missing - the round's archive or a "
                         "regenerated scorecard is gone; nothing to compare")
    return json.loads(path.read_text(encoding="utf-8"))


def _sweep(card, name):
    for h in card["headlines"]:
        if (h.get("name") or h.get("headline")) == name:
            return h["values"]["carried"]
    raise SystemExit(f"stop_price_sweep.json has no headline {name!r}")


def _mid(card, key=None):
    iv = (card["sensitivity"][key]["implied_p_interval"] if key
          else card["implied_p_interval"])
    return sum(iv) / 2


# name, file, reader, prediction (EXPECTATIONS.md row), test of (before, after)
ROWS = [
    ("baseline bill", "current.json", lambda d: d["total_cost"],
     "seen before the expectations were committed (36,955.34); not a prediction",
     None),
    ("strait total, spread across the binding storage cases (Mt)",
     "hormuz_2026_scorecard.json",
     lambda d: d["strait_mix"]["total_spread_mt"],
     "row 1: the strait identity is unchanged", lambda b, a: a < 1e-9),
    ("hormuz_closed unmet (Mt)", "stop_price_sweep.json",
     lambda d: _sweep(d, "hormuz_closed unmet_mt"),
     "row 2: rises by about 0.6 Mt", lambda b, a: 0.3 < a - b < 0.9),
    ("value of foresight, 2026 window (Mt unmet)", "foresight_scorecard.json",
     lambda d: d["hormuz_2026"]["headline"]["value_of_foresight_unmet_mt"],
     "row 3: moves by less than 1 Mt", lambda b, a: abs(a - b) < 1.0),
    ("value of foresight minus the all-commodity pre-build (Mt)",
     "fear_scorecard.json",
     lambda d: abs(d["plateau_identity"]["unmet_erased_mt"]
                   - d["plateau_identity"]["all_seam_gain_mt"]),
     "row 3: the identity holds exactly", lambda b, a: a < 1e-3),
    ("pooling premium, four-way closure gap", "national_ownership_scorecard.json",
     lambda d: abs(d["rows"]["premium_foresight"]["closure_gap"]),
     "row 3: the closure holds", lambda b, a: a < 1e-6),
    ("implied fear (p)", "fear_scorecard.json", lambda d: _mid(d),
     "row 4 (informed, not blind): falls, to between 0.10 and 0.15",
     lambda b, a: a < b and 0.10 <= a <= 0.15),
    ("japan's own tanks at the implied fear (Mt)", "fear_scorecard.json",
     lambda d: d["rescore_at_implied_p"]["where_the_fear_sits"].get("japan", 0.0),
     "row 4: still 0.0", lambda b, a: a < 1e-6),
    ("cost of pinning japan under foresight", "location_trial.json",
     lambda d: abs(d["rows"]["a1_foresight"]["penalty"]),
     "row 5: still a tie (0.0)", lambda b, a: a < 1e-6),
    ("foresight LNG pre-build at the seam (Mt)", "location_trial.json",
     lambda d: d["rows"]["a1_foresight"]["free_seam_total"],
     "no row: not predicted. Recorded because two tools had it hardcoded",
     None),
    ("duration asymmetry (too short over too long)", "duration_scorecard.json",
     lambda d: d["hormuz_2026"]["headline"]["asymmetry"],
     "row 6: stays between 10 and 45", lambda b, a: 10 <= a <= 45),
    ("2022 largest unmet under any belief (Mt)", "duration_scorecard.json",
     lambda d: d["spr_2022"]["largest_unmet_mt"],
     "row 6: 2022 still scores zero", lambda b, a: a < 1e-6),
    ("2022 gas backtest, LNG shed (Mt)", "tranche_sensitivity.json",
     lambda d: d["reference_conclusions_2022"]["unmet_total"],
     "row 7: moves by less than 1 Mt", lambda b, a: abs(a - b) < 1.0),
    ("remembered or derived leaves in the census", "leverage_census.json",
     lambda d: len(d["leaves"]),
     "row 9: north_africa and norway LNG production leave the list",
     lambda b, a: a <= b - 2),
    ("pooling premium", "national_ownership_scorecard.json",
     lambda d: d["rows"]["premium_foresight"]["premium"],
     "row 10: same sign, moves by less than 15%",
     lambda b, a: a > 0 and abs(a - b) / b < 0.15),
    ("implied rolling hazard", "rolling_scorecard.json",
     lambda d: sum(d["implied_hazard_interval"]) / 2,
     "no row: not predicted. It did not move, and that is real: the tool "
     "re-ran on the new world (its bills and stock paths changed) and the "
     "hazard is a threshold set by the tank's rent against the switchable "
     "value, neither of which this round touched", None),
]


def main():
    rows, wrong = [], []
    for name, fname, read, prediction, test in ROWS:
        b, a = read(_load(PRE, fname)), read(_load(SNAP, fname))
        held = None if test is None else bool(test(b, a))
        rows.append({"headline": name, "file": fname, "before": b, "after": a,
                     "change": a - b, "prediction": prediction, "held": held})
        if held is False:
            wrong.append(name)
        print(f"{'  ' if held is None else 'OK' if held else 'XX'} "
              f"{name}: {b:.6g} -> {a:.6g}")

    # Row 8 (prices) is scored from the snapshot diff, which found NO
    # determinate baseline price moved. The prediction said European LNG
    # would get dearer and Asian cheaper. It was wrong, and it stays wrong.
    cur_b, cur_a = _load(PRE, "current.json"), _load(SNAP, "current.json")
    def prices(d):
        return {key: rec["price"] for key, rec in d["prices"].items()
                if rec.get("determinate")}
    pb, pa = prices(cur_b), prices(cur_a)
    moved = sorted(k for k in pb if k in pa and abs(pb[k] - pa[k]) > 1e-6)
    rows.append({"headline": "determinate baseline prices that moved",
                 "file": "current.json", "before": 0, "after": len(moved),
                 "change": len(moved),
                 "prediction": "row 8: LNG dearer in Europe, a little cheaper "
                               "in Asia; no crude or grain price moves",
                 "held": False if not moved else None,
                 "note": ("WRONG. No price moved at all. Supply outside the "
                          "Gulf was redistributed, not removed, and the "
                          "marginal supplier at every importer is unchanged.")
                         if not moved else f"{len(moved)} moved: {moved[:8]}"})
    if not moved:
        wrong.append("determinate baseline prices that moved")
    print(f"{'XX' if not moved else '  '} baseline prices moved: {len(moved)}")

    scored = [r for r in rows if r["held"] is not None]
    out = {
        "what": __doc__.splitlines()[0],
        "round": "M84, 2026-12-26: eleven LNG exporters from GIIGNL 2026",
        "source": "data/m84_staging/giignl_exports.json",
        "expectations": "snapshots/pre_m84/EXPECTATIONS.md (commit 4d78a2c, "
                        "before any regeneration)",
        "regenerate": "python tools/m84_rerun.py",
        "rows": rows,
        "held": sum(r["held"] for r in scored),
        "scored": len(scored),
        "wrong": wrong,
    }
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{out['held']} of {out['scored']} predictions held; wrote "
          f"{OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
