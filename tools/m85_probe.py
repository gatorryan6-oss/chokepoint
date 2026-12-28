"""M85 probe - what would put LNG in japan's own tank: a floor, or a limit on buying?

    .venv\\Scripts\\python.exe tools/m85_probe.py           the toy, then the real world
    .venv\\Scripts\\python.exe tools/m85_probe.py --toy     the hand-checked toy only

Phase 18's one experiment. Four phases ended at the same wall: japan's
observed 4.803 Mt of end-February LNG is reproduced by no fear (M40), no
renewing fear (M48), no risk weight (M72) and no rule about where drawn
stock may go (M78). Two ideas were left. Both are tried here, in the form
the brief asked for AND in the strongest form the logic admits (the Phase
17 rule), on the sourced 2026 Hormuz window, under foresight and under the
hedge at the implied fear.

THE INSTRUMENTS (defined in data/m85_staging/expectations.md, which was
committed before this file existed):

  FLOOR(L)      japan's LNG tank closes month 2 (the seam) at L or more.
  NODE RULE(k)  in the shocked months each importer's total LNG inflow is
                at most k x its own baseline inflow that month.
  LANE RULE(s)  in the shocked months each LNG lane carries at most its
                baseline flow that month + s x the receiving node's
                baseline inflow that month. s = 0 is contracts only.
  CAP           japan's tank closes month 2 at zero. A restriction: a
                penalty of 0.0 is a tie, a positive one means the address
                was CHOSEN (M72's instrument).

Everything is instrumentation: bounds tightened and rows appended on the
solver's own LP. The engine is not touched; VALID_OPS stays 8.

Writes snapshots/holder_probe.json. Scores its own committed expectations.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import vstack

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock, solver                                  # noqa: E402
from engine.solver import FORWARD, BACKWARD                       # noqa: E402
from engine.world import load                                     # noqa: E402
import m62_ownership as m62                                        # noqa: E402
import m72_probe as m72                                            # noqa: E402
import m78_probe as m78                                            # noqa: E402

OUT = ROOT / "snapshots" / "holder_probe.json"
SCN = ROOT / "scenarios" / "hormuz_2026_timed.json"
FEAR_CARD = ROOT / "snapshots" / "fear_scorecard.json"
OWN_CARD = ROOT / "snapshots" / "national_ownership_scorecard.json"
SOURCES = ROOT / "data" / "m85_staging" / "sources.json"
BRANCH_MONTH = 3
SEAM_T = BRANCH_MONTH - 2          # 0-based index of month 2, the seam closing
JAPAN = ("japan", "lng")
OBSERVED = 4.803                   # JODI end-February; M40's target, by construction here
DIRS = {"forward": FORWARD, "backward": BACKWARD}


# --------------------------------------------------------------------------
# the toy, worked by hand in expectations.md
# --------------------------------------------------------------------------

def toy(rule=None, cap_j=False):
    """X (16 a month) and G (6, closed to J in month 3) feed J and C (10 a
    month each). Baseline lanes by fiat: G->J 6, X->J 4, X->C 10."""
    names = ["gj", "xj", "xc", "sJ", "sC", "shJ", "shC"]
    k, T = len(names), 3
    col = lambda t, nm: t * k + names.index(nm)
    n = T * k
    c = np.zeros(n)
    A_eq, b_eq, A_ub, b_ub, bounds = [], [], [], [], []
    for t in range(T):
        for nm, v in (("gj", 1), ("xj", 1), ("xc", 1), ("sJ", .1), ("sC", .1),
                      ("shJ", 100), ("shC", 100)):
            c[col(t, nm)] = v
        r = np.zeros(n)
        r[col(t, "gj")] = r[col(t, "xj")] = r[col(t, "shJ")] = 1
        r[col(t, "sJ")] = -1
        if t:
            r[col(t - 1, "sJ")] = 1
        A_eq.append(r); b_eq.append(10.0)
        r = np.zeros(n)
        r[col(t, "xc")] = r[col(t, "shC")] = 1
        r[col(t, "sC")] = -1
        if t:
            r[col(t - 1, "sC")] = 1
        A_eq.append(r); b_eq.append(10.0)
        r = np.zeros(n)
        r[col(t, "xj")] = r[col(t, "xc")] = 1
        A_ub.append(r); b_ub.append(16.0)
        shock_month = t == 2
        ub = {"gj": 0.0 if shock_month else 6.0, "xj": None, "xc": None,
              "sJ": 0.0 if (cap_j and t == 1) else 20.0, "sC": 20.0,
              "shJ": 10.0, "shC": 10.0}
        if shock_month and rule == "lane":      # s = 0: baseline lanes only
            ub["xj"], ub["xc"] = 4.0, 10.0
        bounds += [(0, ub[nm]) for nm in names]
        if shock_month and rule == "node":      # k = 1: J's inflow <= 10
            r = np.zeros(n)
            r[col(t, "gj")] = r[col(t, "xj")] = 1
            A_ub.append(r); b_ub.append(10.0)
    res = linprog(c, A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                  A_ub=np.array(A_ub), b_ub=np.array(b_ub), bounds=bounds,
                  method="highs")
    assert res.status == 0, res.message
    return float(res.fun)


def section_toy(out):
    got = {"pooled": toy(), "pooled_capped": toy(cap_j=True),
           "node_rule": toy("node"), "node_rule_capped": toy("node", True),
           "lane_rule": toy("lane"), "lane_rule_capped": toy("lane", True)}
    hand = {"pooled": 60.6, "pooled_capped": 60.6, "node_rule": 60.6,
            "node_rule_capped": 60.6, "lane_rule": 258.6,
            "lane_rule_capped": 654.0}
    worst = max(abs(got[k] - hand[k]) for k in hand)
    out["toy"] = {"by_hand": hand, "solved": got, "worst_gap": worst,
                  "reading": ("pooled and node rule: a tie (cap costs 0.0). "
                              "lane rule: cap costs 395.4, the address is "
                              "chosen.")}
    for k in hand:
        print(f"  toy {k:18s} by hand {hand[k]:7.1f}  solved {got[k]:9.4f}")
    if worst > 1e-6:
        raise SystemExit(f"the toy disagrees with its hand calculation by "
                         f"{worst:.3g}; the instrument is wrong, stop here")


# --------------------------------------------------------------------------
# the instruments, on the solver's own LP
# --------------------------------------------------------------------------

def baseline_tables(world):
    """The undisturbed world's LNG lane flows and node inflows BY MONTH -
    what 'normal' means for both rules."""
    sol = solver.solve(world)
    lanes, inflow = {}, {}
    for f in sol.period_flows:
        if f["commodity"] != "lng":
            continue
        key = (f["edge"], DIRS[f["direction"]], f["month"])
        lanes[key] = lanes.get(key, 0.0) + f["volume"]
        inflow[(f["to"], f["month"])] = inflow.get((f["to"], f["month"]), 0.0) + f["volume"]
    if not lanes:
        raise SystemExit("the baseline carries no LNG lane flows by month - "
                         "nothing to define a rule against")
    return sol, lanes, inflow


def _receiver(lp, eid, d):
    e = lp.edge_by_id[eid]
    return e.to if d == FORWARD else e.frm


def apply_lane_rule(lp, bounds, off, month_of, window, lanes, inflow, s):
    """Tighten the upper bound of every LNG lane column in the window."""
    n = 0
    for (eid, comm, d, t), col in lp.flow_cols.items():
        m = month_of(t)
        if comm != "lng" or m not in window:
            continue
        allow = lanes.get((eid, d, m), 0.0) + s * inflow.get((_receiver(lp, eid, d), m), 0.0)
        lo, hi = bounds[off + col]
        bounds[off + col] = (lo, allow if hi is None else min(hi, allow))
        n += 1
    return n


def node_rule_rows(lp, off, month_of, window, inflow, k):
    """One row per (importing node, shocked month): inflow <= k x baseline."""
    by = {}
    for (eid, comm, d, t), col in lp.flow_cols.items():
        m = month_of(t)
        if comm == "lng" and m in window:
            by.setdefault((_receiver(lp, eid, d), m), {})[off + col] = 1.0
    rows, rhs = [], []
    for (nid, m), r in sorted(by.items()):
        rows.append(r)
        rhs.append(k * inflow.get((nid, m), 0.0))
    return rows, rhs


def japan_cols(lp):
    cols = [col for (nid, comm, j, t), col in lp.stock_cols.items()
            if (nid, comm) == JAPAN and t == SEAM_T]
    if not cols:
        raise SystemExit("japan has no LNG store column at the seam month")
    return cols


def pin(bounds, cols, off, floor=None, cap=None):
    """A floor splits across japan's stores in proportion to capacity; a
    cap applies to each."""
    for col in cols:
        lo, hi = bounds[off + col]
        if cap is not None:
            hi = cap if hi is None else min(hi, cap)
        if floor is not None:
            lo = max(lo or 0.0, floor / len(cols))
        if hi is not None and lo is not None and lo > hi + 1e-12:
            raise SystemExit(f"a pin of {floor} on japan's tank exceeds its "
                             f"capacity {hi}; the floor cannot be asked")
        bounds[off + col] = (lo, hi)


def seam_of(sol):
    by = {}
    for r in sol.stock_levels:
        if r["commodity"] == "lng" and r["month"] == BRANCH_MONTH - 1:
            by[r["node"]] = by.get(r["node"], 0.0) + r["closing"]
    return sum(by.values()), by


def solve_foresight(world, lp, rule=None, floor=None, cap=None, tables=None,
                    window=()):
    bounds = list(lp.bounds)
    month_of = lambda t: t + 1
    rows, rhs = [], []
    if rule and rule[0] == "lane":
        apply_lane_rule(lp, bounds, 0, month_of, window, tables[0], tables[1], rule[1])
    elif rule and rule[0] == "node":
        rows, rhs = node_rule_rows(lp, 0, month_of, window, tables[1], rule[1])
    pin(bounds, japan_cols(lp), 0, floor, cap)
    A_ub, b_ub = lp.A_ub, lp.b_ub
    if rows:
        extra = m78.sparse_rows(rows, lp.n_cols)
        A_ub = vstack([A_ub, extra]).tocsr() if A_ub is not None else extra
        b_ub = np.concatenate([b_ub if b_ub is not None else np.zeros(0), rhs])
    res = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=A_ub, b_ub=b_ub,
                  bounds=bounds, method="highs")
    if not res.success:
        raise solver.SolverError(f"foresight cell did not solve: {res.message}")
    x, tie = solver._break_ties(lp.cost, lp.A_eq, lp.b_eq, A_ub, b_ub, bounds, res)
    own = lp.A_ub.shape[0] if lp.A_ub is not None else 0
    ineq = (np.asarray(res.ineqlin.marginals, dtype=float)
            if A_ub is not None else None)
    sol = solver._extract(world, lp, x,
                          eq_marginals=np.asarray(res.eqlin.marginals, dtype=float),
                          upper_marginals=np.asarray(res.upper.marginals, dtype=float),
                          ineq_marginals=(ineq[:own] if ineq is not None and own else None),
                          fun=float(lp.cost @ x), message=str(res.message),
                          tie_broken=tie)
    binding = (int(np.sum(np.abs(ineq[own:]) > 1e-9)) if rows else None)
    return sol, binding


def hedge_cell(asm, probs, rule=None, floor=None, cap=None, tables=None,
               window=()):
    """The two-branch hedge with the rule on the EVENT tail only (the quiet
    branch has no shocked months) and the pin on the shared head."""
    a = dict(asm)
    bounds = list(asm["bounds"])
    ev = asm["tails"][1]
    off = asm["col_off"][2]
    month_of = lambda t: t + BRANCH_MONTH
    if rule and rule[0] == "lane":
        apply_lane_rule(ev, bounds, off, month_of, window, tables[0], tables[1], rule[1])
    elif rule and rule[0] == "node":
        rows, rhs = node_rule_rows(ev, off, month_of, window, tables[1], rule[1])
        extra = m78.sparse_rows(rows, asm["n_cols"])
        # the event tail's costs are p-scaled in the objective, not in the rows
        a["A_ub"] = vstack([asm["A_ub"], extra]).tocsr() if asm["A_ub"] is not None else extra
        a["b_ub"] = np.concatenate([asm["b_ub"] if asm["b_ub"] is not None else np.zeros(0), rhs])
    pin(bounds, japan_cols(asm["head"]), asm["col_off"][0], floor, cap)
    a["bounds"] = bounds
    return m72.solve_real(a, probs, 0.0, None)


# --------------------------------------------------------------------------
# the real world
# --------------------------------------------------------------------------

def section_real(out):
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(str(SCN))
    p_star = json.loads(FEAR_CARD.read_text(encoding="utf-8"))["implied_p_midpoint"]
    src = json.loads(SOURCES.read_text(encoding="utf-8"))
    s_spot = src["spot_share"]["spot_basis"]["value"]
    s_short = src["spot_share"]["spot_and_short_term"]["value"]
    sbl = src["japan_lng_floor"]["carried_floor_mt"]
    equal = json.loads(OWN_CARD.read_text(encoding="utf-8"))["rows"][
        "premium_foresight"]["allocation"]["strict_shares_mt"]["japan"]
    S0, E = shock.physical_window(world, scn)
    window = set(range(S0, E + 1))
    base, lanes, inflow = baseline_tables(world)
    tables = (lanes, inflow)
    japan_in = {m: inflow.get(("japan", m), 0.0) for m in sorted(window)}
    gulf = {"qatar", "uae", "oman", "kuwait", "iraq", "iran", "saudi_arabia"}
    japan_gulf = sum(f["volume"] for f in base.flows
                     if f["commodity"] == "lng" and f["to"] == "japan" and f["from"] in gulf)
    out["setup"] = {
        "event": SCN.name, "window_months": sorted(window),
        "implied_p": p_star, "branch_month": BRANCH_MONTH,
        "floors_mt": {"sbl_one_cargo": sbl, "equal_cover": equal, "observed": OBSERVED},
        "spot_shares": {"spot_basis": s_spot, "spot_and_short_term": s_short},
        "japan_baseline_lng_inflow_in_window_mt": japan_in,
        "japan_baseline_lng_from_the_gulf_mt_per_year": japan_gulf,
        "japan_real_lng_from_the_middle_east_mt_2025": src["spot_share"]["japan_row"]["middle_east_mt"],
        "baseline_untouched": ("by construction: both rules exist only in the "
                               "shocked months of a shocked world, so the "
                               "undisturbed baseline has no rule to feel"),
    }
    print(f"  window months {sorted(window)}, p* {p_star}, japan's baseline "
          f"LNG from the Gulf {japan_gulf:.3f} Mt/yr")

    RULES = [("none", None), ("node k=1.0", ("node", 1.0)),
             ("node k=1.35", ("node", 1.0 + s_spot)), ("node k=1.5", ("node", 1.5)),
             ("lane s=0", ("lane", 0.0)),
             (f"lane s={s_spot}", ("lane", s_spot)),
             (f"lane s={s_short}", ("lane", s_short))]
    FLOORS = [("sbl_one_cargo", sbl), ("equal_cover", equal), ("observed", OBSERVED)]

    # ---- foresight
    shocked = shock.apply(world, scn)
    lp = solver._build(shocked)
    t0 = time.perf_counter()
    free, _ = solve_foresight(shocked, lp)
    unmet = lambda s: sum(r["volume"] for r in s.shortages)
    fore = []
    for name, rule in RULES:
        sol, binding = solve_foresight(shocked, lp, rule, tables=tables, window=window)
        capd, _ = solve_foresight(shocked, lp, rule, cap=0.0, tables=tables, window=window)
        total, by = seam_of(sol)
        row = {"rule": name, "bill": sol.total_cost,
               "cost_against_pooled_twin": sol.total_cost - free.total_cost,
               "unmet_mt": unmet(sol), "extra_unmet_mt": unmet(sol) - unmet(free),
               "japan_seam_mt": by.get("japan", 0.0), "world_lng_seam_mt": total,
               "seam_by_node": {k: round(v, 3) for k, v in sorted(by.items()) if v > 1e-3},
               "japan_cap_penalty": capd.total_cost - sol.total_cost,
               "world_lng_seam_capped_mt": seam_of(capd)[0],
               "node_rows_binding": binding}
        try:
            d = m62.decompose(shocked, sol, free)
            row["four_way"] = {k: d[k] for k in d if k.endswith("_component") or k == "closure_gap"}
        except Exception as exc:                       # the closure is asserted
            row["four_way"] = {"unavailable": repr(exc)[:160]}
        row["address"] = ("tie" if abs(row["japan_cap_penalty"]) < 1e-6 else
                          "CHOSEN" if row["japan_cap_penalty"] > 0 else "ANOMALY")
        fore.append(row)
        print(f"  foresight {name:16s} bill {sol.total_cost:11.2f} (+{row['cost_against_pooled_twin']:9.2f}) "
              f"unmet {row['unmet_mt']:7.3f} japan {row['japan_seam_mt']:6.3f} "
              f"world {total:7.3f} cap {row['japan_cap_penalty']:10.3e} {row['address']}")
    floors_f = []
    for name, level in FLOORS:
        sol, _ = solve_foresight(shocked, lp, floor=level)
        total, by = seam_of(sol)
        floors_f.append({"floor": name, "level_mt": level,
                         "cost_against_pooled_twin": sol.total_cost - free.total_cost,
                         "japan_seam_mt": by.get("japan", 0.0),
                         "world_lng_seam_mt": total,
                         "extra_unmet_mt": unmet(sol) - unmet(free)})
        print(f"  foresight floor {name:14s} {level:6.3f} Mt costs "
              f"{floors_f[-1]['cost_against_pooled_twin']:10.3e}, world seam {total:.4f}")
    out["foresight"] = {"rules": fore, "floors": floors_f,
                        "seconds": time.perf_counter() - t0}

    # ---- the hedge at the implied fear
    t0 = time.perf_counter()
    probs = [1 - p_star, p_star]
    asm = m72.assemble(world, [None, scn], probs, BRANCH_MONTH)
    hfree = hedge_cell(asm, probs)
    hed = []
    for name, rule in [r for r in RULES if r[0] in
                       ("none", "node k=1.0", "lane s=0", f"lane s={s_spot}",
                        f"lane s={s_short}")]:
        cell = hedge_cell(asm, probs, rule, tables=tables, window=window)
        capd = hedge_cell(asm, probs, rule, cap=0.0, tables=tables, window=window)
        pen = capd["objective"] - cell["objective"]
        hed.append({"rule": name, "expected_bill": cell["objective"],
                    "cost_against_pooled_twin": cell["objective"] - hfree["objective"],
                    "event_branch_unmet_mt": cell["unmet"][1],
                    "extra_event_unmet_mt": cell["unmet"][1] - hfree["unmet"][1],
                    "japan_seam_mt": cell["japan_seam"],
                    "world_lng_seam_mt": cell["seam_lng"],
                    "seam_by_node": {k: round(v, 3) for k, v in sorted(cell["seam_by_node"].items()) if v > 1e-3},
                    "japan_cap_penalty": pen,
                    "world_lng_seam_capped_mt": capd["seam_lng"],
                    "address": ("tie" if abs(pen) < 1e-6 else
                                "CHOSEN" if pen > 0 else "ANOMALY")})
        print(f"  hedge     {name:16s} bill {cell['objective']:11.2f} (+{hed[-1]['cost_against_pooled_twin']:8.2f}) "
              f"event unmet {cell['unmet'][1]:7.3f} japan {cell['japan_seam']:6.3f} "
              f"world {cell['seam_lng']:7.3f} cap {pen:10.3e} {hed[-1]['address']}")
    floors_h = []
    for name, level in FLOORS:
        cell = hedge_cell(asm, probs, floor=level)
        floors_h.append({"floor": name, "level_mt": level,
                         "cost_against_pooled_twin": cell["objective"] - hfree["objective"],
                         "japan_seam_mt": cell["japan_seam"],
                         "world_lng_seam_mt": cell["seam_lng"],
                         "seam_by_node": {k: round(v, 4) for k, v in sorted(cell["seam_by_node"].items()) if v > 1e-3},
                         "extra_world_seam_mt": cell["seam_lng"] - hfree["seam_lng"],
                         "extra_event_unmet_mt": cell["unmet"][1] - hfree["unmet"][1],
                         "extra_quiet_unmet_mt": cell["unmet"][0] - hfree["unmet"][0]})
        print(f"  hedge floor {name:14s} {level:6.3f} Mt costs "
              f"{floors_h[-1]['cost_against_pooled_twin']:9.3f}, world seam "
              f"{cell['seam_lng']:.4f} (+{floors_h[-1]['extra_world_seam_mt']:.4f})")
    out["hedge"] = {"rules": hed, "floors": floors_h,
                    "seconds": time.perf_counter() - t0}


# --------------------------------------------------------------------------
# scoring: the eight committed predictions
# --------------------------------------------------------------------------

def score(out):
    f = {r["rule"]: r for r in out["foresight"]["rules"]}
    h = {r["rule"]: r for r in out["hedge"]["rules"]}
    ff = {r["floor"]: r for r in out["foresight"]["floors"]}
    hf = {r["floor"]: r for r in out["hedge"]["floors"]}
    lanes = sorted(k for k in f if k.startswith("lane s=") and k != "lane s=0")
    l0 = f["lane s=0"]
    gulf_fed = max(l0["seam_by_node"].get(n, 0.0) for n in ("china", "india", "europe_med"))
    shocked_bill = f["none"]["bill"]
    v = {
        "1_brief_japan_address_determinate_under_the_import_rule":
            any(r["address"] == "CHOSEN" for k, r in f.items() if k != "none"),
        "2_mine_lane_rule_protects_japan":
            l0["address"] == "tie" and l0["japan_seam_mt"] < 0.5 and gulf_fed > 1.0,
        "3_node_rule_inert_for_japan":
            all(f[k]["address"] == "tie" for k in f if k.startswith("node"))
            and f["node k=1.0"]["cost_against_pooled_twin"] < 0.01 * shocked_bill
            and all(abs(f[k]["cost_against_pooled_twin"]) < 1e-6
                    for k in f if k.startswith("node") and k != "node k=1.0"),
        "4_lane_rule_s0_costs_supply": l0["extra_unmet_mt"] > 5.0,
        "5_sourced_s_much_weaker":
            all(f[k]["extra_unmet_mt"] < l0["extra_unmet_mt"] / 3 for k in lanes),
        "6_floors_free_under_foresight":
            all(abs(r["cost_against_pooled_twin"]) < 1e-6
                and abs(r["world_lng_seam_mt"] - f["none"]["world_lng_seam_mt"]) < 1e-3
                for r in ff.values()),
        "7_hedge_floors":
            hf["sbl_one_cargo"]["cost_against_pooled_twin"] < 1.0
            and hf["equal_cover"]["cost_against_pooled_twin"] < 1.0
            and 20 <= hf["observed"]["cost_against_pooled_twin"] <= 300,
        "8_hedge_lane_rule_japan_still_empty": h["lane s=0"]["japan_seam_mt"] < 0.5,
    }
    out["verdicts"] = v
    out["held"] = sum(bool(x) for x in v.values())
    out["scored"] = len(v)
    out["note_on_1_and_2"] = ("1 is the brief's prediction and 2 is the "
                              "builder's, written after reading the baseline "
                              "lanes; they are opposites, so at most one holds.")
    obs = hf["observed"]
    korea = obs["seam_by_node"].get("south_korea", 0.0)
    others = {k: x for k, x in obs["seam_by_node"].items()
              if k not in ("japan", "south_korea")}
    out["readings"] = {
        "the_address": ("japan's tank is a TIE in every cell: both rules, "
                        "every strength, foresight and hedge. Worst cap "
                        "penalty %.1e." % max(abs(r["japan_cap_penalty"])
                                              for r in list(f.values()) + list(h.values()))),
        "why": ("In this model japan buys no LNG from the Gulf (%.3f Mt a "
                "year; GIIGNL's real figure is %.1f). A Hormuz event does "
                "not threaten its supply, so a rule that holds everyone to "
                "their normal lanes PROTECTS japan." % (
                    out["setup"]["japan_baseline_lng_from_the_gulf_mt_per_year"],
                    out["setup"]["japan_real_lng_from_the_middle_east_mt_2025"])),
        "4_wrong": ("contracts-only costs %.2f under foresight and strands "
                    "NOTHING: %.2f of it is relay charges. The world reroutes "
                    "through third ports; it does not go short." % (
                        l0["cost_against_pooled_twin"],
                        l0["four_way"].get("relay_component", float("nan")))),
        "5_void": ("scored on extra unmet, which is zero everywhere, so the "
                   "test as committed cannot pass. In COST the direction "
                   "held: %s against %.2f at s = 0." % (
                       ", ".join("%.2f" % f[k]["cost_against_pooled_twin"] for k in lanes),
                       l0["cost_against_pooled_twin"])),
        "7_wrong": ("the observed floor costs %.2f in expectation, far "
                    "under the 20 to 300 guessed, and strands nothing. The "
                    "world then holds %.3f Mt = the floor %.3f + %.3f in "
                    "south_korea (gap %.1e; other tanks: %s): the direction "
                    "of the reasoning held, the size did not." % (
                        obs["cost_against_pooled_twin"], obs["world_lng_seam_mt"],
                        OBSERVED, korea,
                        abs(obs["world_lng_seam_mt"] - OBSERVED - korea),
                        others or "none")),
        "caveat": ("the hedge is read AT the implied fear, which is by "
                   "definition the knife edge where one more stored tonne "
                   "pays for itself exactly. World seam totals there (4.2 "
                   "to 4.8 Mt across rules, event unmet identical) differ "
                   "by tie, not by rule. Quote costs and cap penalties, "
                   "never those totals."),
    }
    for k, x in v.items():
        print(f"  {'OK' if x else 'XX'} {k}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--toy", action="store_true")
    a = ap.parse_args()
    t0 = time.perf_counter()
    out = {"what": __doc__.splitlines()[0],
           "expectations": "data/m85_staging/expectations.md (commit a9660d8, "
                           "before this tool existed)",
           "sources": "data/m85_staging/sources.json",
           "honesty_clause": ("Model- and event-conditional. A rule that fills "
                              "a tank because it was told the level explains "
                              "nothing; the 'observed' floor is labelled BY "
                              "CONSTRUCTION wherever it appears.")}
    print("M85 probe")
    section_toy(out)
    if a.toy:
        return 0
    section_real(out)
    score(out)
    out["seconds"] = time.perf_counter() - t0
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{out['held']} of {out['scored']} held; wrote "
          f"{OUT.relative_to(ROOT)} in {out['seconds']:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
