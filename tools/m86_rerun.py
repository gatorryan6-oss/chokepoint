"""m86_rerun.py - the M86 / M86.5 data round, before and after, scored against
the predictions committed in snapshots/pre_m86/EXPECTATIONS_M86_5.md.

    .venv\\Scripts\\python.exe tools/m86_rerun.py

The round: both sides of the LNG ledger come from GIIGNL 2026's trade matrix
and are NETTED to the modelled world, with each exporter's spare capacity
sourced (tools/m86_net.py). The first cut (imports moved, nothing netted) is
the middle column: it was scored against EXPECTATIONS.md, held 10 of 15, and
is kept as snapshots/pre_m86/naive_ledger_hardening.json.
Reads `snapshots/pre_m86/` and `snapshots/`, solves nothing, and writes
`snapshots/hardening_m86.json`. One file per round, as M84's was.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from m84_rerun import _load, _mid, _sweep                          # noqa: E402

SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m86"
OUT = SNAP / "hardening_m86.json"

# name, file, reader, prediction (EXPECTATIONS.md row), test of (before, after)
ROWS = [
    ("baseline bill", "current.json", lambda d: d["total_cost"],
     "no row: seen before the predictions were written (36,338.40)", None),
    ("strait total, spread across the binding storage cases (Mt)",
     "hormuz_2026_scorecard.json",
     lambda d: d["strait_mix"]["total_spread_mt"],
     "row 1: the strait identity holds", lambda b, a: a < 1e-9),
    ("south_korea's gas mandate (Mt)", "national_scorecard.json",
     lambda d: d["mandate_mt"],
     "row 2: 9 days of netted demand, about 1.097",
     lambda b, a: abs(a - 1.097) < 0.005),
    ("value of foresight, 2026 window (Mt unmet)", "foresight_scorecard.json",
     lambda d: d["hormuz_2026"]["headline"]["value_of_foresight_unmet_mt"],
     "row 3: between 26 and 36", lambda b, a: 26 <= a <= 36),
    ("value of foresight minus the all-commodity pre-build (Mt)",
     "fear_scorecard.json",
     lambda d: abs(d["plateau_identity"]["unmet_erased_mt"]
                   - d["plateau_identity"]["all_seam_gain_mt"]),
     "row 3: the identity holds", lambda b, a: a < 1e-3),
    ("implied fear (p)", "fear_scorecard.json", lambda d: _mid(d),
     "row 4: stays between 0.08 and 0.20",
     lambda b, a: 0.08 <= a <= 0.20),
    ("japan's own tanks at the implied fear (Mt)", "fear_scorecard.json",
     lambda d: d["rescore_at_implied_p"]["where_the_fear_sits"].get("japan", 0.0),
     "no row: recorded. A level read off a tie is not a finding (M84)", None),
    ("cost of pinning japan under foresight", "location_trial.json",
     lambda d: abs(d["rows"]["a1_foresight"]["penalty"]),
     "row 10: still a tie", lambda b, a: a < 1e-6),
    ("foresight LNG pre-build at the seam (Mt)", "location_trial.json",
     lambda d: d["rows"]["a1_foresight"]["free_seam_total"],
     "no row: recorded", None),
    ("duration asymmetry (too short over too long)", "duration_scorecard.json",
     lambda d: d["hormuz_2026"]["headline"]["asymmetry"],
     "row 5: stays above 10", lambda b, a: a > 10),
    ("2022 largest unmet under any belief (Mt)", "duration_scorecard.json",
     lambda d: d["spr_2022"]["largest_unmet_mt"],
     "row 5: 2022 still scores zero", lambda b, a: a < 1e-6),
    ("pooling premium", "national_ownership_scorecard.json",
     lambda d: d["rows"]["premium_foresight"]["premium"],
     "row 6: positive, between 300 and 900", lambda b, a: 300 <= a <= 900),
    ("pooling premium, four-way closure gap", "national_ownership_scorecard.json",
     lambda d: abs(d["rows"]["premium_foresight"]["closure_gap"]),
     "row 6: the closure holds", lambda b, a: a < 1e-6),
    ("implied rolling hazard", "rolling_scorecard.json",
     lambda d: sum(d["implied_hazard_interval"]) / 2,
     "row 7: moves by less than 0.002", lambda b, a: abs(a - b) < 2e-3),
    ("hormuz_closed unmet (Mt)", "stop_price_sweep.json",
     lambda d: _sweep(d, "hormuz_closed unmet_mt"),
     "row 8: falls to between 385 and 410", lambda b, a: 385 <= a <= 410),
    ("2022 gas backtest, LNG shed (Mt)", "tranche_sensitivity.json",
     lambda d: d["reference_conclusions_2022"]["unmet_total"],
     "row 9: lands between 8 and 20, below the test band",
     lambda b, a: 8 <= a <= 20),
    ("japan's address under every rule (cells that are a tie, of 12)",
     "holder_probe.json",
     lambda d: sum(c["address"] == "tie"
                   for c in d["foresight"]["rules"] + d["hedge"]["rules"]),
     "row 10: a tie in all twelve", lambda b, a: a == 12),
    ("remembered or derived leaves in the census", "leverage_census.json",
     lambda d: len(d["leaves"]), "no row: recorded", None),
]


# the rows that missed their prediction when the round was scored. The
# record's own test compares against this, so a silent re-score cannot
# change which predictions were wrong.
KNOWN_WRONG = ["cost of pinning japan under foresight", "pooling premium"]


def main():
    rows, wrong = [], []
    naive = {r["headline"]: r["after"] for r in
             _load(PRE, "naive_ledger_hardening.json")["rows"]}
    for name, fname, read, prediction, test in ROWS:
        b, a = read(_load(PRE, fname)), read(_load(SNAP, fname))
        held = None if test is None else bool(test(b, a))
        rows.append({"headline": name, "file": fname, "before": b,
                     "naive_cut": naive.get(name), "after": a,
                     "change": a - b, "prediction": prediction, "held": held})
        if held is False:
            wrong.append(name)
        print(f"{'  ' if held is None else 'OK' if held else 'XX'} "
              f"{name}: {b:.6g} -> {a:.6g}")

    cur_b, cur_a = _load(PRE, "current.json"), _load(SNAP, "current.json")

    def prices(d):
        return {key: rec["price"] for key, rec in d["prices"].items()
                if rec.get("determinate")}
    pb, pa = prices(cur_b), prices(cur_a)
    moved = sorted((k for k in pb if k in pa and abs(pb[k] - pa[k]) > 0.01),
                   key=lambda k: -abs(pa[k] - pb[k]))
    lng_moved = [k for k in moved if "lng" in k]
    held = bool(lng_moved)
    rows.append({"headline": "determinate baseline prices that moved by more than 0.01",
                 "file": "current.json", "before": 0, "after": len(moved),
                 "change": len(moved),
                 "prediction": "no row: recorded (demand moved at every importer)",
                 "held": None,
                 "note": {k: [round(pb[k], 3), round(pa[k], 3)] for k in moved[:12]}})
    print(f"   baseline prices moved: {len(moved)} "
          f"({len(lng_moved)} LNG)")

    scored = [r for r in rows if r["held"] is not None]
    out = {
        "what": __doc__.splitlines()[0],
        "round": "M86 and M86.5, 2026-12-26: the LNG ledger from GIIGNL 2026's "
                 "trade matrix, netted to the modelled world, spare sourced",
        "source": "data/m86_staging/giignl_net.json",
        "expectations": "snapshots/pre_m86/EXPECTATIONS_M86_5.md (commit "
                        "ee428ab, before the regeneration). 'before' is the "
                        "M84 world; 'naive_cut' is M86's first cut, scored "
                        "separately against EXPECTATIONS.md (10 of 15).",
        "regenerate": "python tools/m86_rerun.py",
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
