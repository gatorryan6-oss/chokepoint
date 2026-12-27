"""M87.5 - why does fear pin japan's tank when foresight does not?

    .venv\\Scripts\\python.exe tools/m87_why.py

M87: with world-wide contracts, capping japan's LNG tank costs 0.46 under
the hedge and nothing under foresight. The idea on trial is SCARCITY OF
STOCK (data/m87_staging/expectations_why.md, committed at bf104f1 before
this file existed).

  A. the fear sweep: the hedge at fears 0.05 to 0.99.
  B. foresight on a stock budget: one extra row, the world's LNG in store
     at the end of month 2 may not exceed X.

Instrumentation only. Writes snapshots/exposure_why.json.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock, solver                                  # noqa: E402
from engine.world import load                                     # noqa: E402
import m72_probe as m72                                            # noqa: E402
import m85_probe as m85                                            # noqa: E402
import m87_probe as m87                                            # noqa: E402

OUT = ROOT / "snapshots" / "exposure_why.json"
PROBE = ROOT / "snapshots" / "exposure_probe.json"
FEARS = [0.05, 0.0985, 0.16362, 0.3, 0.5, 0.7, 0.9, 0.99]


def budget_solve(lp, budget=None, cap_japan=False):
    """Foresight with the world's LNG seam stock held to a budget."""
    seam = {k: col for k, col in lp.stock_cols.items()
            if k[1] == "lng" and k[3] == m85.SEAM_T}
    if not seam:
        raise SystemExit("no LNG store column at the seam month")
    bounds = list(lp.bounds)
    if cap_japan:
        m85.pin(bounds, m85.japan_cols(lp), 0, cap=0.0)
    A_ub, b_ub = lp.A_ub, lp.b_ub
    if budget is not None:
        row = csr_matrix((np.ones(len(seam)), (np.zeros(len(seam), dtype=int),
                                               list(seam.values()))),
                         shape=(1, lp.n_cols))
        A_ub = vstack([A_ub, row]).tocsr()
        b_ub = np.concatenate([b_ub, [budget]])
    res = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=A_ub, b_ub=b_ub,
                  bounds=bounds, method="highs")
    if not res.success:
        raise solver.SolverError(f"budget {budget}: {res.message}")
    x = res.x
    japan = sum(x[c] for k, c in seam.items() if k[0] == "japan")
    short = 0.0
    for c in lp.short_cols.values():
        short += float(x[c]) if np.isscalar(c) else float(sum(x[list(c)]))
    return {"bill": float(res.fun), "japan_seam_mt": float(japan),
            "world_lng_seam_mt": float(sum(x[c] for c in seam.values())),
            "unmet_mt": short}


def main():
    t0 = time.perf_counter()
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(str(m87.SCN))
    _, allc = m87.read_contracts(world)
    shocked = shock.apply(world, scn)
    factors = m87.majeure_factors(world, shocked)
    rec = json.loads(PROBE.read_text(encoding="utf-8"))
    hedge_held = next(r["world_lng_seam_mt"] for r in rec["hedge"]["rows"]
                      if r["world"] == "world-wide, suspend" and r["rule"] == "none")
    out = {"what": __doc__.splitlines()[0],
           "expectations": "data/m87_staging/expectations_why.md (commit bf104f1)",
           "world": "world-wide contracts, suspend form, hormuz_2026_timed"}

    # ---- B: foresight on a stock budget
    lp = m87.contracted_lp(solver._build(shocked), allc, factors, "suspend")
    free = budget_solve(lp)
    rows = []
    for X in [None, 9.0, 7.0, hedge_held, 4.0, 2.0]:
        a = budget_solve(lp, X)
        b = budget_solve(lp, X, cap_japan=True)
        rows.append({"budget_mt": X, "bill": a["bill"],
                     "cost_of_the_budget": a["bill"] - free["bill"],
                     "world_lng_seam_mt": a["world_lng_seam_mt"],
                     "japan_seam_mt": a["japan_seam_mt"], "unmet_mt": a["unmet_mt"],
                     "japan_cap_penalty": b["bill"] - a["bill"],
                     "capped_unmet_mt": b["unmet_mt"]})
        print(f"  foresight budget {str(X):>8s} bill {a['bill']:10.2f} world "
              f"{a['world_lng_seam_mt']:6.3f} japan {a['japan_seam_mt']:6.3f} "
              f"unmet {a['unmet_mt']:.3f} cap {rows[-1]['japan_cap_penalty']:10.3e}")
    out["B_foresight_on_a_budget"] = rows

    # ---- A: the fear sweep
    asm = m72.assemble(world, [None, scn], [0.5, 0.5], m87.BRANCH_MONTH)
    a = m87.contracted_asm(asm, allc, factors, "suspend")
    sweep = []
    for p in FEARS:
        pr = [1 - p, p]
        cell = m85.hedge_cell(a, pr)
        capd = m85.hedge_cell(a, pr, cap=0.0)
        pen = capd["objective"] - cell["objective"]
        sweep.append({"fear": p, "japan_seam_mt": cell["japan_seam"],
                      "world_lng_seam_mt": cell["seam_lng"],
                      "japan_cap_penalty": pen, "penalty_if_the_event_comes": pen / p,
                      "event_unmet_mt": cell["unmet"][1],
                      "cap_penalty_by_block_unweighted": {
                          "shared_months_1_2": capd["head_cost"] - cell["head_cost"],
                          "quiet_branch": capd["tails"][0] - cell["tails"][0],
                          "event_branch": capd["tails"][1] - cell["tails"][1]},
                      "capped_world_lng_seam_mt": capd["seam_lng"]})
        print(f"  hedge fear {p:7.4f} world {cell['seam_lng']:6.3f} japan "
              f"{cell['japan_seam']:6.3f} cap {pen:9.4f} per event {pen / p:8.4f} blocks "
              f"{[round(v, 2) for v in sweep[-1]['cap_penalty_by_block_unweighted'].values()]} "
              f"capped world {capd['seam_lng']:.3f}")
    out["A_fear_sweep"] = sweep

    # the block split shuffles cost between the shared months and a branch
    # by tie; the PATH (shared months + one branch) is what a future costs
    for r in sweep:
        b = r["cap_penalty_by_block_unweighted"]
        r["cap_costs_the_event_future"] = b["shared_months_1_2"] + b["event_branch"]
        r["cap_costs_the_quiet_future"] = b["shared_months_1_2"] + b["quiet_branch"]
        closes = (r["fear"] * r["cap_costs_the_event_future"]
                  + (1 - r["fear"]) * r["cap_costs_the_quiet_future"])
        if abs(closes - r["japan_cap_penalty"]) > 1e-6:
            raise SystemExit(f"the two-future split does not close at fear "
                             f"{r['fear']}: {closes} against {r['japan_cap_penalty']}")
    by = {r["budget_mt"]: r for r in rows}
    at = lambda p: next(r for r in sweep if abs(r["fear"] - p) < 1e-9)
    pens = [r["japan_cap_penalty"] for r in rows]
    v = {"1_budget_shows_the_penalty": by[hedge_held]["japan_cap_penalty"] > 0.5
                                       and abs(by[None]["japan_cap_penalty"]) < 1e-6,
         "2_budget_is_monotone": all(b >= a - 1e-6 for a, b in zip(pens, pens[1:])),
         "3_fades_at_high_fear": at(0.99)["penalty_if_the_event_comes"]
                                 < 0.1 * at(0.16362)["penalty_if_the_event_comes"],
         "4_high_fear_stores_like_foresight":
             abs(at(0.99)["world_lng_seam_mt"] - free["world_lng_seam_mt"]) < 1.0}
    out["verdicts"], out["held"], out["scored"] = v, sum(map(bool, v.values())), len(v)
    lo, hi = at(0.0985), at(0.9)
    out["readings"] = {
        "scarcity": ("NOT THE REASON. Foresight held to the hedge's stock "
                     "(%.3f Mt), or to 2 Mt, still caps japan's tank for "
                     "nothing (worst %.1e)." % (hedge_held, max(abs(x) for x in pens))),
        "what_it_is": ("THE TWO FUTURES. The cap's cost always falls on one "
                       "future or the other, never on neither. At fear %.4f it "
                       "costs the event future %.2f and the quiet future %.2f; "
                       "at fear %.2f it costs the event future %.2f and the "
                       "quiet future %.2f. With one future (foresight) there "
                       "is always another tank that does as well. With two, "
                       "no other tank is as good in both." % (
                           lo["fear"], lo["cap_costs_the_event_future"],
                           lo["cap_costs_the_quiet_future"], hi["fear"],
                           hi["cap_costs_the_event_future"],
                           hi["cap_costs_the_quiet_future"])),
        "size": ("Largest at fear 0.3 (%.2f a year), %.4f at 0.99. Japan holds "
                 "1.09 to 1.57 Mt from fear 0.164 up." % (
                     at(0.3)["japan_cap_penalty"], at(0.99)["japan_cap_penalty"])),
        "not_measured": ("WHY japan's tank is the one that serves both futures "
                         "(a guess, unmeasured: japan can burn unneeded stock "
                         "itself in place of spot cargo, and it is where the "
                         "suspended contract cargo is missed)."),
    }
    out["foresight_free_seam_mt"] = free["world_lng_seam_mt"]
    out["hedge_held_mt"] = hedge_held
    out["seconds"] = time.perf_counter() - t0
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for k, x in v.items():
        print(f"  {'OK' if x else 'XX'} {k}")
    print(f"{out['held']} of {out['scored']} held; wrote {OUT.relative_to(ROOT)} "
          f"in {out['seconds']:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
