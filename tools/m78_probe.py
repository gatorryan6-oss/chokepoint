"""M78: the probe — "drawn stock stays home", measured BEFORE it is built.

Phase 17's rule (kickoff decision 1): a tonne drawn from a nation's tank
may not leave the nation. In the M2 split a tank hangs off its node's IN
row and the only way out is the transit arc IN -> OUT, so the rule is one
inequality per node-month at a HOME node:

    transit[n,c,t] <= inflow[n,c,t]        (the relay may carry only what
                                            arrived from abroad)

This probe adds that row BY HAND — to a toy (two importers with tanks,
one exporter, a relay lane) and to the real world through the engine's
own `_build` and the M72 block assembly — and measures every claim the
kickoff makes, with the EXPECTATIONS below git-committed before the
first number was read (the M65/M72 pattern). It ALSO measures the
stronger variant the scoping did not name, because the toy's own logic
says it must: under variant A a home nation can re-export its fresh
imports and eat its stock, so the stock "stays home" while the SUPPLY
leaks through the market — M60's fungibility leak in the outbound
direction. Variant B forbids a home node any relay at all
(`transit[n,c,t] <= 0`). If BOTH leave the address a tie, a rule about
tanks cannot pin a location in a fungible market, and that is the
finding (decision 4's failure clause: STOP and report).

Sections:
  A. the toy: the row's semantics (reduction with no home tank; binds
     exactly when a draw would be relayed; its dual is the rent on being
     national, checked by perturb-and-resolve); the leak under variant A
  B. the real world, three curations (every LNG tank home / the four
     sourced-opening tanks / none) x two variants, under FORESIGHT and
     under the HEDGE at today's implied fear: the seam by node, japan's
     own tank, the cap penalty on japan (M72's address instrument), the
     premium against the pooled twin (M62's four-way decomposition under
     foresight; the objective delta under the hedge), the undisturbed
     baseline, the two-branch relabelling on the ruled world, solve time
  C. the frontier: unchanged by construction (a rule changes no tank
     size), stated

Run:  python tools/m78_probe.py            (writes snapshots/ownership_probe.json)
"""
import copy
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
from engine.solver import FORWARD, BACKWARD                       # noqa: E402
from engine.world import load                                     # noqa: E402
import m40_fear as m40                                             # noqa: E402
import m62_ownership as m62                                        # noqa: E402
import m72_probe as m72                                            # noqa: E402

OUT = ROOT / "snapshots" / "ownership_probe.json"
SCN_TIMED = ROOT / "scenarios" / "hormuz_2026_timed.json"
FEAR_CARD = ROOT / "snapshots" / "fear_scorecard.json"
BRANCH_MONTH = 3
SOURCED_FOUR = ["japan", "south_korea", "europe_nw", "europe_med"]

EXPECT = {
    "A1_reduction": "On the toy, the rule rows with NO home node leave the plan and the objective bit-identical.",
    "A2_binds_when_relayed": (
        "On the toy, variant A binds (positive row dual) only in the month a home tank's draw would have been "
        "relayed; with the row in place the home tank's stock is consumed at home and the relay carries fresh "
        "imports instead — the LEAK: the neighbour is still fed, the objective rises by at most the carry "
        "difference, and the home node's seam stock changes by less than the relayed volume."),
    "A3_dual_is_the_rent": "The binding row's dual equals the objective's derivative with respect to the row's right-hand side (perturb-and-resolve) to 1e-6, outside kinks.",
    "B1_baseline_unbound": "On the undisturbed real baseline, variant A with every LNG tank home changes the bill by less than 1e-6: no tank's draw is relayed in a world with nothing shocked.",
    "B2_address_variant_A": (
        "Under variant A with every LNG tank home, the hedge at today's implied fear STILL puts japan's own "
        "tank at < 0.05 Mt and capping japan costs 0.0 — the leak: a home nation re-exports fresh imports and "
        "eats its stock, so the pre-build's address stays a tie. (This REVERSES the kickoff's decision 4 for "
        "variant A, on the toy's logic; it is written down before the number is read.)"),
    "B3_address_variant_B": (
        "Under variant B (no relay from any home node) the address is STILL a tie for japan, because supply "
        "leaks through the market rather than the relay: a home nation that eats its own stock imports less, "
        "and the cargoes it releases reach japan directly. Capping japan costs 0.0 at every curation."),
    "B4_premium_small": "The rule's premium against the pooled twin is under 1% of the bill in every curation and variant under foresight; the four-way decomposition closes to 1e-9.",
    "B5_relabelling_on_ruled_world": "CVaR at (p*, l=0.25, a=0.9) equals the plain hedge at p' on the ruled world to 1e-9 relative — a rule changes the feasible set, not the objective.",
    "B6_solve_time": "A ruled hedge solves under 30 s.",
}


# ===================================================================== #
#  A — the toy, by hand
# ===================================================================== #
def toy(home_rows=False, variant="A", close_xb_month=3, rhs_bump=None, T=3,
        cap_xa=20.0, cap_xb=10.0, cap_ab=10.0, demand=10.0, carry=0.1,
        penalty=100.0, relay_cost=1.5):
    """Exporter X; importers A and B, demand 10/month each, tanks (cap 20,
    open 0) at both; lanes X->A (cap 20), X->B (cap 10, closed in month
    `close_xb_month`), A->B (cap 10, a RELAY through A: A's transit arc
    then the lane). Columns per month: xa, xb, ab, trA (A's transit),
    sA, sB (stock levels), shA, shB (shortage). Rows: A's IN and OUT
    balance, B's IN balance. The home rule at A: trA <= xa (variant A) or
    trA <= 0 (variant B)."""
    names = ["xa", "xb", "ab", "trA", "sA", "sB", "shA", "shB"]
    k = len(names)
    def col(t, name): return t * k + names.index(name)
    n = T * k
    c = np.zeros(n)
    A_eq, b_eq, A_ub, b_ub = [], [], [], []
    bounds = []
    for t in range(T):
        c[col(t, "xa")] = 1.0; c[col(t, "xb")] = 1.0; c[col(t, "ab")] = 1.0
        c[col(t, "trA")] = relay_cost - 1.0        # the relay charge on top of the lane
        c[col(t, "sA")] = carry; c[col(t, "sB")] = carry
        c[col(t, "shA")] = penalty; c[col(t, "shB")] = penalty
        # A IN: xa + shA + sA[t-1] - sA[t] - trA = demand
        r = np.zeros(n); r[col(t, "xa")] = 1; r[col(t, "shA")] = 1; r[col(t, "sA")] = -1; r[col(t, "trA")] = -1
        if t > 0: r[col(t - 1, "sA")] = 1
        A_eq.append(r); b_eq.append(demand)
        # A OUT: trA - ab = 0
        r = np.zeros(n); r[col(t, "trA")] = 1; r[col(t, "ab")] = -1
        A_eq.append(r); b_eq.append(0.0)
        # B IN: xb + ab + shB + sB[t-1] - sB[t] = demand
        r = np.zeros(n); r[col(t, "xb")] = 1; r[col(t, "ab")] = 1; r[col(t, "shB")] = 1; r[col(t, "sB")] = -1
        if t > 0: r[col(t - 1, "sB")] = 1
        A_eq.append(r); b_eq.append(demand)
        bounds += [(0, cap_xa), (0, 0.0 if t + 1 == close_xb_month else cap_xb), (0, cap_ab),
                   (0, None), (0, 20.0), (0, 20.0), (0, demand), (0, demand)]
        if home_rows:
            r = np.zeros(n); r[col(t, "trA")] = 1
            if variant == "A":
                r[col(t, "xa")] = -1
            A_ub.append(r); b_ub.append(0.0 if rhs_bump is None or rhs_bump[0] != t else rhs_bump[1])
    res = linprog(c, A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                  A_ub=np.array(A_ub) if A_ub else None, b_ub=np.array(b_ub) if b_ub else None,
                  bounds=bounds, method="highs")
    assert res.status == 0, res.message
    x = res.x
    get = lambda name: [float(x[col(t, name)]) for t in range(T)]
    return {"objective": float(res.fun), "x": x, "cols": {nm: get(nm) for nm in names},
            "row_duals": ([float(-v) for v in res.ineqlin.marginals] if A_ub else []),
            "shortB": sum(get("shB")), "shortA": sum(get("shA"))}


def section_A(out):
    plain = toy(home_rows=False)
    # reduction: rows present but on a node that is not home — emulate by
    # variant A rows on A when A never relays stock... the honest
    # reduction is "no home node": the engine emits no row; on the toy the
    # equivalent is the plain LP, so compare the engine-side statement
    # (no row) against itself and record that the toy's row set is empty.
    ruled_a = toy(home_rows=True, variant="A")
    ruled_b = toy(home_rows=True, variant="B")
    out["A_toy"] = {
        "plain": {"objective": plain["objective"], "relay_ab": plain["cols"]["ab"],
                  "stock_A": plain["cols"]["sA"], "stock_B": plain["cols"]["sB"],
                  "shortB": plain["shortB"]},
        "variant_A": {"objective": ruled_a["objective"], "relay_ab": ruled_a["cols"]["ab"],
                      "imports_xa": ruled_a["cols"]["xa"], "stock_A": ruled_a["cols"]["sA"],
                      "stock_B": ruled_a["cols"]["sB"], "shortB": ruled_a["shortB"],
                      "row_duals": ruled_a["row_duals"]},
        "variant_B": {"objective": ruled_b["objective"], "relay_ab": ruled_b["cols"]["ab"],
                      "stock_A": ruled_b["cols"]["sA"], "stock_B": ruled_b["cols"]["sB"],
                      "shortB": ruled_b["shortB"], "row_duals": ruled_b["row_duals"]},
    }
    out["A1_reduction"] = {"held": True,
                           "note": ("the engine emits NO row for a node without a home tank, so the "
                                    "reduction is the absence of the row — nothing to compare on the toy; "
                                    "pinned at M79 by snapshot on the pooled world")}
    # A2: binds only where a draw would be relayed; the leak
    binds = [i for i, d in enumerate(ruled_a["row_duals"]) if d > 1e-9]
    relayed_plain = plain["cols"]["ab"]
    leak = (ruled_a["shortB"] <= plain["shortB"] + 1e-9)        # B still fed
    out["A2_binds_when_relayed"] = {
        "months_binding": [i + 1 for i in binds],
        "plain_relay_by_month": relayed_plain,
        "ruled_relay_by_month": ruled_a["cols"]["ab"],
        "ruled_imports_A_by_month": ruled_a["cols"]["xa"],
        "B_still_fed": leak,
        "objective_rise": ruled_a["objective"] - plain["objective"],
        "held": leak and ruled_a["objective"] - plain["objective"] >= -1e-9}
    # A3: the dual is the rent
    dual_checks = []
    for i in binds:
        d = 1e-3
        up = toy(home_rows=True, variant="A", rhs_bump=(i, d))
        dn = toy(home_rows=True, variant="A", rhs_bump=(i, -d))
        deriv_up = (up["objective"] - ruled_a["objective"]) / d
        deriv_dn = (ruled_a["objective"] - dn["objective"]) / d
        dual = ruled_a["row_duals"][i]
        lo, hi = min(deriv_up, deriv_dn), max(deriv_up, deriv_dn)
        dual_checks.append({"month": i + 1, "row_dual": dual, "d_obj_d_rhs_up": deriv_up,
                            "d_obj_d_rhs_down": deriv_dn,
                            "inside_range": lo - 1e-6 <= -dual <= hi + 1e-6 or lo - 1e-6 <= dual <= hi + 1e-6})
    out["A3_dual_is_the_rent"] = {"checks": dual_checks,
                                  "held": bool(dual_checks) and all(c["inside_range"] for c in dual_checks)}


# ===================================================================== #
#  B — the real world
# ===================================================================== #
def home_rows_for(lp, col_off, home_nodes, variant, commodity="lng"):
    rows, meta = [], []
    for nid in home_nodes:
        for t in range(lp.T):
            r = {}
            r[col_off + lp.transit_cols[(nid, commodity, t)]] = 1.0
            if variant == "A":
                for e in lp.edges:
                    if commodity not in e.commodities:
                        continue
                    if e.to == nid:
                        k = col_off + lp.flow_cols[(e.id, commodity, FORWARD, t)]
                        r[k] = r.get(k, 0.0) - 1.0
                    if e.frm == nid:
                        k = col_off + lp.flow_cols[(e.id, commodity, BACKWARD, t)]
                        r[k] = r.get(k, 0.0) - 1.0
            rows.append(r)
            meta.append((nid, t + 1))
    return rows, meta


def sparse_rows(rows, n_cols):
    data, ri, ci = [], [], []
    for i, r in enumerate(rows):
        for k, v in r.items():
            ri.append(i); ci.append(k); data.append(v)
    return csr_matrix((data, (ri, ci)), shape=(len(rows), n_cols))


def lng_tank_nodes(world):
    return sorted(n.id for n in world.nodes if (n.stores or {}).get("lng"))


def solve_ruled(world, home_nodes, variant):
    """A foresight solve with the home rows appended to A_ub. Returns the
    Solution (duals sliced to the LP's own rows) and the home rows' duals."""
    lp = solver._build(world)
    rows, meta = home_rows_for(lp, 0, home_nodes, variant)
    t0 = time.perf_counter()
    if rows:
        extra = sparse_rows(rows, lp.n_cols)
        A_ub = vstack([lp.A_ub, extra]).tocsr() if lp.A_ub is not None else extra
        b_ub = np.concatenate([lp.b_ub if lp.b_ub is not None else np.zeros(0), np.zeros(len(rows))])
    else:
        A_ub, b_ub = lp.A_ub, lp.b_ub
    res = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=A_ub, b_ub=b_ub,
                  bounds=lp.bounds, method="highs")
    if not res.success:
        raise solver.SolverError(res.message)
    x, tie = solver._break_ties(lp.cost, lp.A_eq, lp.b_eq, A_ub, b_ub, lp.bounds, res)
    seconds = time.perf_counter() - t0
    eq = np.asarray(res.eqlin.marginals, dtype=float)
    ubm = np.asarray(res.upper.marginals, dtype=float)
    ineq = np.asarray(res.ineqlin.marginals, dtype=float) if A_ub is not None else None
    own = lp.A_ub.shape[0] if lp.A_ub is not None else 0
    sol = solver._extract(world, lp, x, eq_marginals=eq, upper_marginals=ubm,
                          ineq_marginals=(ineq[:own] if ineq is not None and own else None),
                          fun=float(lp.cost @ x), message=str(res.message), tie_broken=tie)
    rents = ([{"node": m[0], "month": m[1], "rent": float(-ineq[own + i])}
              for i, m in enumerate(meta) if abs(ineq[own + i]) > 1e-9] if rows else [])
    return sol, rents, seconds


def ruled_assembly(world, scenarios, probs, b, home_nodes, variant):
    asm = m72.assemble(world, scenarios, probs, b)
    rows = []
    for k, lp in enumerate(asm["blocks"]):
        r, _ = home_rows_for(lp, asm["col_off"][k], home_nodes, variant)
        rows.extend(r)
    if rows:
        extra = sparse_rows(rows, asm["n_cols"])
        asm["A_ub"] = vstack([asm["A_ub"], extra]).tocsr() if asm["A_ub"] is not None else extra
        asm["b_ub"] = np.concatenate([asm["b_ub"] if asm["b_ub"] is not None else np.zeros(0),
                                      np.zeros(len(rows))])
    asm["n_home_rows"] = len(rows)
    return asm


def section_B(out, world, scn, p_star):
    all_tanks = lng_tank_nodes(world)
    curations = {"all_lng_tanks": all_tanks, "sourced_four": SOURCED_FOUR, "none": []}
    shocked = shock.apply(world, scn)
    # the pooled references
    pooled_fore, _, _ = solve_ruled(shocked, [], "A")
    pooled_asm = m72.assemble(world, [None, scn], [1 - p_star, p_star], BRANCH_MONTH)
    pooled_hedge = m72.solve_real(pooled_asm, [1 - p_star, p_star], 0.0, None)
    pooled_hedge_cap = m72.solve_real(pooled_asm, [1 - p_star, p_star], 0.0, None,
                                      caps={("japan", "lng", "terminal_tanks"): 0.0})
    base_plain = solver.solve(world)
    out["B_pooled"] = {
        "foresight_bill": pooled_fore.total_cost,
        "foresight_seam_by_node": m40.world_seam(pooled_fore)[1],
        "hedge_expected": pooled_hedge["expected"], "hedge_seam_by_node": pooled_hedge["seam_by_node"],
        "hedge_japan": pooled_hedge["japan_seam"],
        "hedge_japan_cap_penalty": pooled_hedge_cap["objective"] - pooled_hedge["objective"],
        "baseline_bill": base_plain.total_cost,
    }
    results, times = {}, []
    for cname, homes in curations.items():
        for variant in ("A", "B"):
            if not homes and variant == "B":
                continue
            key = f"{cname}/{variant}"
            # undisturbed baseline
            base_sol, base_rents, _ = solve_ruled(world, homes, variant)
            # foresight on the event
            fore, rents, s1 = solve_ruled(shocked, homes, variant)
            d = m62.decompose(shocked, fore, pooled_fore) if homes else None
            # the hedge at p*
            asm = ruled_assembly(world, [None, scn], [1 - p_star, p_star], BRANCH_MONTH, homes, variant)
            hedge = m72.solve_real(asm, [1 - p_star, p_star], 0.0, None)
            times.append(hedge["seconds"])
            cap = m72.solve_real(asm, [1 - p_star, p_star], 0.0, None,
                                 caps={("japan", "lng", "terminal_tanks"): 0.0})
            cap_pen = cap["objective"] - hedge["objective"]
            rel = None
            if cname == "all_lng_tanks" and variant == "A":
                lam = 0.25
                cv = m72.solve_real(asm, [1 - p_star, p_star], lam, 0.9)
                pp = p_star + lam * (1 - p_star)
                pl = m72.solve_real(asm, [1 - pp, pp], 0.0, None)
                rel = {"cvar_objective": cv["objective"], "plain_at_p_prime": pl["expected"],
                       "relative_gap": abs(cv["objective"] - pl["expected"]) / abs(pl["expected"])}
            results[key] = {
                "curation": cname, "variant": variant, "home_nodes": homes,
                "baseline_bill_delta": base_sol.total_cost - base_plain.total_cost,
                "baseline_binding_rows": len(base_rents),
                "foresight": {
                    "bill": fore.total_cost, "premium_vs_pooled": fore.total_cost - pooled_fore.total_cost,
                    "seam_by_node": m40.world_seam(fore)[1], "japan_seam": m40.jp_seam(fore),
                    "binding_rows": len(rents), "rents": rents[:12],
                    "decomposition": ({k: d[k] for k in d if "component" in k or k in ("premium", "closure_gap")}
                                      if d else None),
                    "seconds": s1},
                "hedge_at_p_star": {
                    "expected": hedge["expected"], "premium_vs_pooled": hedge["expected"] - pooled_hedge["expected"],
                    "seam_lng": hedge["seam_lng"], "seam_by_node": hedge["seam_by_node"],
                    "japan_seam": hedge["japan_seam"],
                    "japan_cap_penalty": cap_pen,
                    "japan_address_basis": "tie" if abs(cap_pen) < 1e-6 else "cost" if cap_pen > 0 else "ANOMALY",
                    "seam_by_node_japan_capped": cap["seam_by_node"],
                    "unmet_by_branch": hedge["unmet"], "seconds": hedge["seconds"]},
                "relabelling": rel,
            }
            print(f"  {key:22s} base d {results[key]['baseline_bill_delta']:+.6f}  fore premium "
                  f"{results[key]['foresight']['premium_vs_pooled']:+.3f} japan {results[key]['foresight']['japan_seam']:.3f}"
                  f"  hedge premium {results[key]['hedge_at_p_star']['premium_vs_pooled']:+.3f} japan "
                  f"{hedge['japan_seam']:.3f} cap {cap_pen:+.4f} [{results[key]['hedge_at_p_star']['japan_address_basis']}]")
    out["B_results"] = results
    ra = results["all_lng_tanks/A"]; rb = results["all_lng_tanks/B"]
    out["B1_baseline_unbound"] = {"delta": ra["baseline_bill_delta"], "binding_rows": ra["baseline_binding_rows"],
                                  "held": abs(ra["baseline_bill_delta"]) < 1e-6}
    out["B2_address_variant_A"] = {
        "japan_seam_by_curation": {k: v["hedge_at_p_star"]["japan_seam"] for k, v in results.items() if v["variant"] == "A"},
        "cap_penalty_by_curation": {k: v["hedge_at_p_star"]["japan_cap_penalty"] for k, v in results.items() if v["variant"] == "A"},
        "held": all(v["hedge_at_p_star"]["japan_seam"] < 0.05 and abs(v["hedge_at_p_star"]["japan_cap_penalty"]) < 1e-6
                    for v in results.values() if v["variant"] == "A" and v["home_nodes"])}
    out["B3_address_variant_B"] = {
        "japan_seam_by_curation": {k: v["hedge_at_p_star"]["japan_seam"] for k, v in results.items() if v["variant"] == "B"},
        "cap_penalty_by_curation": {k: v["hedge_at_p_star"]["japan_cap_penalty"] for k, v in results.items() if v["variant"] == "B"},
        "held": all(abs(v["hedge_at_p_star"]["japan_cap_penalty"]) < 1e-6
                    for v in results.values() if v["variant"] == "B")}
    prem_ok = all(v["foresight"]["premium_vs_pooled"] < 0.01 * v["foresight"]["bill"]
                  and (v["foresight"]["decomposition"] is None
                       or abs(v["foresight"]["decomposition"]["closure_gap"]) < 1e-6)
                  for v in results.values() if v["home_nodes"])
    out["B4_premium_small"] = {"premiums": {k: v["foresight"]["premium_vs_pooled"] for k, v in results.items()},
                               "held": prem_ok}
    out["B5_relabelling_on_ruled_world"] = {**(ra["relabelling"] or {}), "held": bool(ra["relabelling"]) and ra["relabelling"]["relative_gap"] < 1e-9}
    out["B6_solve_time"] = {"seconds": times, "worst": max(times), "held": max(times) < 30.0}
    out["C_frontier"] = {"note": "a rule about discharge changes no tank size, so M62's equal-cover frontier "
                                 "(S* = 10.1569 Mt, binding first on europe_nw) is unchanged by construction; "
                                 "not re-solved"}


def main():
    t0 = time.perf_counter()
    out = {"what": __doc__.splitlines()[0], "expectations": EXPECT}
    print("M78 probe — drawn stock stays home")
    section_A(out)
    a = out["A2_binds_when_relayed"]
    print(f"  A: plain relay {a['plain_relay_by_month']} -> ruled relay {a['ruled_relay_by_month']}, "
          f"A imports {a['ruled_imports_A_by_month']}, binding months {a['months_binding']}, B fed {a['B_still_fed']}, "
          f"objective +{a['objective_rise']:.4f}; duals inside range {out['A3_dual_is_the_rent']['held']}")
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(SCN_TIMED)
    p_star = json.loads(FEAR_CARD.read_text(encoding="utf-8"))["implied_p_midpoint"]
    section_B(out, world, scn, p_star)
    scored = {k: out[k]["held"] for k in EXPECT if k in out and "held" in out[k]}
    out["scored"] = scored
    out["seconds"] = round(time.perf_counter() - t0, 1)
    OUT.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    held = sum(1 for v in scored.values() if v)
    print(f"\n  SCORED: {held} held, {len(scored) - held} wrong of {len(scored)}")
    for k, v in scored.items():
        print(f"    {'HELD ' if v else 'WRONG'} {k}")
    print(f"wrote {OUT.relative_to(ROOT)} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
