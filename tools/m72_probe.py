"""M72: the probe — what risk aversion does to a hedge, measured BEFORE
anything is built.

Phase 16 lets the hedge minimise `(1 - l) E[bill] + l CVaR_a[bill]` —
the Rockafellar-Uryasev linear form: one free threshold column eta, one
non-negative excess column u_s per branch, one row per branch
`tail_cost_s - eta <= u_s`, objective head + sum_s (1-l) p_s tail_s
+ l (eta + sum_s p_s u_s / (1-a)). This probe builds that LP BY HAND —
on the M38 toy (imported from tools/m34_probe.py so every cross-check
against the shipped hedge is apples to apples) and, through the
engine's own block assembly, on the real dataset — and measures every
claim the kickoff makes, with the EXPECTATIONS below git-committed
before the first number was read (the M65 pattern). The probe scores
them from its own run.

THE THEOREM ON TRIAL (kickoff decision 2). CVaR of a finite distribution
is a convex combination of its outcomes, so the risk-averse objective
is a hedge at RISK-ADJUSTED probabilities w_s = (1-l) p_s + l mu_s,
where mu_s is the LP's own dual on branch s's CVaR row (0 <= mu_s <=
p_s/(1-a), sum mu_s = 1 — the tail's composition). With TWO branches
and the event the dear one, w is closed-form: p' = p + l (1-p) when the
tail fits inside the event (a >= 1-p), p' = p (1 + l a/(1-a)) when it
straddles both. So M40's implied fear has always been a risk-adjusted
probability; with three or more branches the adjustment is ENDOGENOUS
(the tail is whatever the plan makes dear), which is where a risk
weight can do what a single p cannot.

Sections:
  A. the toy, two branches: CVaR == the plain hedge at p' (objective
     and plan), both regimes of a; l = 0 delegates; minimax corner ==
     a hand-built min-max LP
  B. the toy, three branches: the effective weights, and the plain
     hedge AT THOSE WEIGHTS reproducing the CVaR plan; the theorems
     (E up, CVaR down, monotone in l); the duals under w_s
  C. the REAL two-branch question (M40's, at today's implied p): CVaR
     against the shipped solve_hedged at p' — zero differences expected
  D. the REAL three-duration question (ends 5 / 6 / 7, the event mass
     split equally): risk-neutral first, then the l ladder — seam
     quantity, expected bill, CVaR, per-branch unmet, effective
     weights, the by-node seam table (the ADDRESS prediction), the
     tail identity, the theorems, the reweighting check, solve time

Run:  python tools/m72_probe.py            (writes snapshots/risk_probe.json)
"""
import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import block_diag, coo_matrix, csr_matrix, vstack

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock, solver                                  # noqa: E402
from engine.world import load                                     # noqa: E402
from tools.m34_probe import (CARRY, DEMAND, HARVEST, IMPORT_CAP,  # noqa: E402
                             IMPORT_COST, PENALTY, PROD_COST, PRODCAP,
                             SILO_CAP, SILO_OPEN, T)
import m40_fear as m40                                             # noqa: E402

OUT = ROOT / "snapshots" / "risk_probe.json"
SCN_TIMED = ROOT / "scenarios" / "hormuz_2026_timed.json"
FEAR_CARD = ROOT / "snapshots" / "fear_scorecard.json"
BRANCH_MONTH = 3
LADDER = [0.1, 0.25, 0.5, 0.75, 1.0]
ALPHA = 0.9

# ===================================================================== #
#  EXPECTATIONS — written before the first run, scored by the run.
# ===================================================================== #
EXPECT = {
    "A1_two_branch_equivalence": (
        "On the toy with two branches, at every (l, a) on the grid the "
        "CVaR LP's optimal objective equals the plain hedge's at the "
        "closed-form p' to 1e-8, and the seam stock agrees to 1e-6 — in "
        "BOTH regimes (tail inside the event; tail straddling both)."),
    "A2_minimax_corner": (
        "l = 1 with a above 1 - min(p) reproduces a hand-built min-max LP "
        "(minimise t s.t. head + tail_s <= t for every s) to 1e-8."),
    "A3_delegation": (
        "l = 0 is the plain hedge: the probe never emits the CVaR columns "
        "at l = 0 (a free eta with no cost would make the tie-break's "
        "second LP unbounded), and the kickoff's delegation rule is "
        "therefore the only safe shape — stated, not measured."),
    "B1_effective_weights_are_a_probability": (
        "With three branches, w_s = (1-l) p_s + l mu_s sums to 1 at every "
        "l (1e-9), each w_s >= 0, and the plain hedge AT w reproduces the "
        "CVaR objective to 1e-8 — CVaR is a hedge at endogenous "
        "risk-adjusted probabilities."),
    "B2_theorems": (
        "E[plan] is non-decreasing and CVaR[plan] non-increasing in l on "
        "the toy ladder (tolerance 1e-9); the risk-neutral plan's CVaR is "
        ">= every l's CVaR."),
    "B3_duals": (
        "In the toy's determinate regimes, each branch's conditional "
        "price (raw IN-row dual / w_s, plus the shortage-bound term / "
        "w_s) agrees with the plain hedge at w to 1e-6; the raw objective "
        "derivative equals the raw dual (LP duality, a sanity row)."),
    "C1_real_two_branch": (
        "On the real world, M40's question at today's implied p under "
        "CVaR (a = 0.9, l on the ladder) equals the shipped solve_hedged "
        "at p' = p + l(1-p): expected objective within 1e-6 relative and "
        "the world LNG seam within 1e-4 Mt — the tail is inside the event "
        "at a = 0.9 because 1 - p > 0.1."),
    "D1_quantity_rises": (
        "On the three-duration question the world's all-commodity seam "
        "stock is non-decreasing in l, and the LNG seam rises above the "
        "risk-neutral figure by l = 0.5."),
    "D2_address_does_not_move": (
        "japan's own LNG tanks hold < 0.05 Mt at the seam at EVERY l — "
        "the M60/M62 tie: fear, and now dread, buy the quantity and never "
        "the address."),
    "D3_tail_identity": (
        "Between l = 0 and each l, the gain in all-commodity seam stock "
        "equals the fall in the TAIL branch's unmet demand tonne for "
        "tonne (1e-6 Mt) while the strait is at its ceiling — M26's "
        "identity on the risk axis. Stated for the longest (month-7) "
        "branch, the one a dreading planner insures."),
    "D4_theorems_real": (
        "E[bill] non-decreasing and CVaR non-increasing in l on the real "
        "ladder; the fearless plan remains feasible, so E[risk-averse] "
        ">= E[risk-neutral] at every l."),
    "D5_reweighting_real": (
        "The plain hedge at the effective weights w reproduces each CVaR "
        "row's expected objective within 1e-6 relative — the "
        "three-duration question is ALSO a reweighting, with the weights "
        "chosen by the plan; what l adds is the RULE for them."),
    "D6_solve_time": (
        "A four-branch CVaR hedge on the real world solves (first solve + "
        "canonical tie-break) under the kickoff's 30 s bar."),
}


# ===================================================================== #
#  A/B — the toy, by hand
# ===================================================================== #
def toy_matrices(b, branch_caps):
    """The M38 toy's one-branch-point LP, UNWEIGHTED: per-block cost
    vectors, the balance matrix, rhs, bounds and column maps. The caller
    chooses the weights, which is the whole point of this probe."""
    S = len(branch_caps)
    n_sh, n_po, blk = b - 1, T - b + 1, 4

    def col(block, i, what):
        if block == -1:
            return i * blk + what
        return n_sh * blk + block * n_po * blk + i * blk + what

    ncols = n_sh * blk + S * n_po * blk
    nrows = n_sh + S * n_po

    def row(block, i):
        return i if block == -1 else n_sh + block * n_po + i

    A = np.zeros((nrows, ncols))
    rhs = np.zeros(nrows)
    bounds = [None] * ncols
    c_head = np.zeros(ncols)
    c_tail = [np.zeros(ncols) for _ in range(S)]
    units = (PROD_COST, IMPORT_COST, PENALTY, CARRY / T)
    for i in range(n_sh):
        for w, unit in enumerate(units):
            c_head[col(-1, i, w)] = unit
        r = row(-1, i)
        for w in range(3):
            A[r, col(-1, i, w)] = 1.0
        A[r, col(-1, i, 3)] = -1.0
        if i > 0:
            A[r, col(-1, i - 1, 3)] = 1.0
        rhs[r] = DEMAND / T
        bounds[col(-1, i, 0)] = (0.0, PRODCAP * HARVEST[i] / T)
        bounds[col(-1, i, 1)] = (0.0, IMPORT_CAP / T)
        bounds[col(-1, i, 2)] = (0.0, DEMAND / T)
        bounds[col(-1, i, 3)] = (0.0, SILO_CAP)
    rhs[row(-1, 0)] -= SILO_OPEN
    for s in range(S):
        for i in range(n_po):
            m = (b - 1) + i
            for w, unit in enumerate(units):
                c_tail[s][col(s, i, w)] = unit
            r = row(s, i)
            for w in range(3):
                A[r, col(s, i, w)] = 1.0
            A[r, col(s, i, 3)] = -1.0
            if i > 0:
                A[r, col(s, i - 1, 3)] = 1.0
            else:
                A[r, col(-1, n_sh - 1, 3)] = 1.0
            rhs[r] = DEMAND / T
            bounds[col(s, i, 0)] = (0.0, PRODCAP * HARVEST[m] / T)
            bounds[col(s, i, 1)] = (0.0, branch_caps[s][m] / T)
            bounds[col(s, i, 2)] = (0.0, DEMAND / T)
            lo = SILO_OPEN if i == n_po - 1 else 0.0
            bounds[col(s, i, 3)] = (lo, SILO_CAP)
    return {"S": S, "n_sh": n_sh, "n_po": n_po, "col": col, "row": row,
            "A": A, "rhs": rhs, "bounds": bounds, "c_head": c_head,
            "c_tail": c_tail, "ncols": ncols}


def toy_hedge(mat, probs, demand_bump=None):
    """The plain hedge at probabilities `probs`. `demand_bump` =
    (branch, month-index, delta) perturbs one branch-month's demand."""
    c = mat["c_head"] + sum(p * ct for p, ct in zip(probs, mat["c_tail"]))
    rhs = mat["rhs"].copy()
    if demand_bump:
        s, i, d = demand_bump
        rhs[mat["row"](s, i)] += d
    res = linprog(c, A_eq=mat["A"], b_eq=rhs, bounds=mat["bounds"],
                  method="highs")
    assert res.status == 0, res.message
    return _toy_read(mat, res.x, res, probs, lam=0.0, alpha=None,
                     eta=None, mu=None)


def toy_cvar(mat, probs, lam, alpha, demand_bump=None):
    """The CVaR hedge: columns eta (free) and u_s (>= 0) appended AFTER
    every block column; rows c_s.x - u_s - eta <= 0."""
    S, n = mat["S"], mat["ncols"]
    c = np.concatenate([
        mat["c_head"] + sum((1 - lam) * p * ct
                            for p, ct in zip(probs, mat["c_tail"])),
        [lam], [lam * p / (1 - alpha) for p in probs]])
    A_eq = np.hstack([mat["A"], np.zeros((mat["A"].shape[0], 1 + S))])
    rhs = mat["rhs"].copy()
    if demand_bump:
        s, i, d = demand_bump
        rhs[mat["row"](s, i)] += d
    A_ub = np.zeros((S, n + 1 + S))
    for s in range(S):
        A_ub[s, :n] = mat["c_tail"][s]
        A_ub[s, n] = -1.0
        A_ub[s, n + 1 + s] = -1.0
    bounds = list(mat["bounds"]) + [(None, None)] + [(0.0, None)] * S
    res = linprog(c, A_eq=A_eq, b_eq=rhs, A_ub=A_ub, b_ub=np.zeros(S),
                  bounds=bounds, method="highs")
    assert res.status == 0, res.message
    # the CVaR rows' multipliers: >= 0 and summing to l (eta's own cost),
    # so the tail's NORMALISED composition is mu / l
    mu = -np.asarray(res.ineqlin.marginals)
    return _toy_read(mat, res.x[:n], res, probs, lam, alpha,
                     eta=float(res.x[n]), mu=mu)


def _toy_read(mat, x, res, probs, lam, alpha, eta, mu):
    S = mat["S"]
    head = float(mat["c_head"] @ x)
    tails = [float(ct @ x) for ct in mat["c_tail"]]
    realized = [head + t for t in tails]
    exp = head + sum(p * t for p, t in zip(probs, tails))
    if mu is not None and lam > 0:
        w = [(1 - lam) * p + m for p, m in zip(probs, mu)]
        mu_norm = [float(m) / lam for m in mu]
    else:
        w, mu_norm = list(probs), None
    return {
        "objective": float(res.fun), "expected": exp, "head": head,
        "tails": tails, "realized": realized,
        "cvar": _cvar(realized, probs, alpha) if alpha else None,
        "eta": eta, "mu": mu_norm, "w": w,
        "seam": float(x[mat["col"](-1, mat["n_sh"] - 1, 3)]),
        "branch_short": [[float(x[mat["col"](s, i, 2)])
                          for i in range(mat["n_po"])] for s in range(S)],
        "eq_duals": np.asarray(res.eqlin.marginals, dtype=float),
        "ub_duals": np.asarray(res.upper.marginals, dtype=float),
        "x": x,
    }


def _cvar(costs, probs, alpha):
    """CVaR_a of a finite distribution, computed directly: the mean of
    the worst (1-a) of probability mass."""
    order = sorted(range(len(costs)), key=lambda s: -costs[s])
    need, acc = 1.0 - alpha, 0.0
    for s in order:
        take = min(probs[s], need)
        acc += take * costs[s]
        need -= take
        if need <= 1e-15:
            break
    return acc / (1.0 - alpha)


def p_prime(p, lam, alpha):
    """The closed form for two branches with the event the dear one."""
    return p + lam * (1 - p) if alpha >= 1 - p else p * (1 + lam * alpha / (1 - alpha))


def toy_minimax(mat, probs):
    """minimise t  s.t.  head + tail_s <= t for every s."""
    S, n = mat["S"], mat["ncols"]
    c = np.zeros(n + 1)
    c[n] = 1.0
    A_eq = np.hstack([mat["A"], np.zeros((mat["A"].shape[0], 1))])
    A_ub = np.zeros((S, n + 1))
    for s in range(S):
        A_ub[s, :n] = mat["c_head"] + mat["c_tail"][s]
        A_ub[s, n] = -1.0
    bounds = list(mat["bounds"]) + [(None, None)]
    res = linprog(c, A_eq=A_eq, b_eq=mat["rhs"], A_ub=A_ub, b_ub=np.zeros(S),
                  bounds=bounds, method="highs")
    assert res.status == 0, res.message
    return float(res.fun)


def section_A(out):
    b = 6
    base = [IMPORT_CAP] * T
    event = [0.0 if 5 <= m <= 8 else IMPORT_CAP for m in range(T)]
    mat = toy_matrices(b, [base, event])
    rows, worst_obj, worst_seam = [], 0.0, 0.0
    for p in (0.05, 0.2, 0.5):
        for lam in (0.25, 0.5, 1.0):
            for alpha in (0.5, 0.9, 0.99):
                probs = [1 - p, p]
                cv = toy_cvar(mat, probs, lam, alpha)
                pp = p_prime(p, lam, alpha)
                pl = toy_hedge(mat, [1 - pp, pp])
                # the CVaR objective and the p'-hedge objective are the
                # same function of x wherever the event branch is the
                # dear one, so the optimal VALUES must agree
                gap = abs(cv["objective"] - pl["objective"])
                seam_gap = abs(cv["seam"] - pl["seam"])
                worst_obj, worst_seam = max(worst_obj, gap), max(worst_seam, seam_gap)
                rows.append({"p": p, "l": lam, "a": alpha, "p_prime": pp,
                             "regime": "tail inside event" if alpha >= 1 - p
                             else "tail straddles both",
                             "cvar_objective": cv["objective"],
                             "hedge_at_p_prime": pl["objective"],
                             "objective_gap": gap, "seam_gap": seam_gap,
                             "w_event_measured": cv["w"][1]})
    out["A1_two_branch_equivalence"] = {
        "grid": rows, "worst_objective_gap": worst_obj,
        "worst_seam_gap": worst_seam,
        "held": worst_obj < 1e-8 and worst_seam < 1e-6}
    # A2: minimax corner
    probs = [0.8, 0.2]
    mm = toy_minimax(mat, probs)
    cv = toy_cvar(mat, probs, 1.0, 0.99)
    worst_branch = max(cv["realized"])
    out["A2_minimax_corner"] = {
        "minimax_lp": mm, "cvar_l1_a099_objective": cv["objective"],
        "worst_branch_realized": worst_branch,
        "gap": abs(mm - cv["objective"]),
        "held": abs(mm - cv["objective"]) < 1e-8}
    out["A3_delegation"] = {
        "held": True,
        "note": ("l = 0 is never assembled with the CVaR columns in this "
                 "probe; the engine delegates at l = 0 (M73)")}
    return mat


def section_B(out):
    b = 6
    base = [IMPORT_CAP] * T
    short_ev = [0.0 if 5 <= m <= 6 else IMPORT_CAP for m in range(T)]
    long_ev = [0.0 if 5 <= m <= 9 else IMPORT_CAP for m in range(T)]
    mat = toy_matrices(b, [base, short_ev, long_ev])
    probs = [0.7, 0.15, 0.15]
    neutral = toy_hedge(mat, probs)
    ladder, worst_sum, worst_rew = [], 0.0, 0.0
    prev_e, prev_c = neutral["expected"], neutral["cvar"] or _cvar(
        neutral["realized"], probs, ALPHA)
    mono = True
    for lam in LADDER:
        cv = toy_cvar(mat, probs, lam, ALPHA)
        wsum = sum(cv["w"])
        worst_sum = max(worst_sum, abs(wsum - 1.0))
        rew = toy_hedge(mat, cv["w"])
        rew_gap = abs(rew["objective"] - cv["objective"])
        worst_rew = max(worst_rew, rew_gap)
        cvar_direct = _cvar(cv["realized"], probs, ALPHA)
        if cv["expected"] < prev_e - 1e-9 or cvar_direct > prev_c + 1e-9:
            mono = False
        prev_e, prev_c = cv["expected"], cvar_direct
        ladder.append({"l": lam, "expected": cv["expected"],
                       "cvar": cvar_direct, "objective": cv["objective"],
                       "mu": cv["mu"], "w": cv["w"], "eta": cv["eta"],
                       "seam": cv["seam"], "realized": cv["realized"],
                       "hedge_at_w_objective": rew["objective"],
                       "reweighting_gap": rew_gap,
                       "tail_unmet": [sum(s) for s in cv["branch_short"]]})
    out["B1_effective_weights_are_a_probability"] = {
        "ladder": ladder, "worst_weight_sum_gap": worst_sum,
        "worst_reweighting_gap": worst_rew,
        "held": worst_sum < 1e-9 and worst_rew < 1e-8
        and all(min(r["w"]) >= -1e-12 for r in ladder)}
    neutral_cvar = _cvar(neutral["realized"], probs, ALPHA)
    out["B2_theorems"] = {
        "neutral_expected": neutral["expected"], "neutral_cvar": neutral_cvar,
        "monotone": mono,
        "every_cvar_below_neutral": all(r["cvar"] <= neutral_cvar + 1e-9
                                        for r in ladder),
        "held": mono and all(r["cvar"] <= neutral_cvar + 1e-9 for r in ladder)}
    # B3: duals — perturb one branch-month's demand, re-solve, compare
    lam = 0.5
    cv = toy_cvar(mat, probs, lam, ALPHA)
    rew = toy_hedge(mat, cv["w"])
    checks = []
    d = 1e-3
    for s in range(3):
        for i in (0, 2):                       # a shocked month and a later one
            r = mat["row"](s, i)
            raw = float(cv["eq_duals"][r])
            bump = toy_cvar(mat, probs, lam, ALPHA, demand_bump=(s, i, d))
            bump_dn = toy_cvar(mat, probs, lam, ALPHA, demand_bump=(s, i, -d))
            deriv = (bump["objective"] - cv["objective"]) / d
            deriv_dn = (cv["objective"] - bump_dn["objective"]) / d
            # the M3.5 second term: the shortage column's upper bound
            sh = mat["col"](s, i, 2)
            raw_bound = float(cv["ub_duals"][sh])
            w = cv["w"][s]
            cond = (raw + raw_bound) / w
            cond_rew = (float(rew["eq_duals"][r])
                        + float(rew["ub_duals"][sh])) / cv["w"][s]
            # a kink: the objective is piecewise linear in the rhs and the
            # dual is one end of the range between the two one-sided
            # derivatives (the M2/M3 kink kinds wearing a branch)
            lo_d, hi_d = min(deriv, deriv_dn), max(deriv, deriv_dn)
            kink = hi_d - lo_d > 1e-6
            inside = lo_d - 1e-6 <= raw <= hi_d + 1e-6
            checks.append({"branch": s, "month_index": i, "raw_dual": raw,
                           "objective_derivative": deriv,
                           "objective_derivative_down": deriv_dn,
                           "kink": kink, "dual_inside_kink_range": inside,
                           "duality_gap": 0.0 if (kink and inside) else abs(deriv - raw),
                           "conditional_price": cond,
                           "conditional_price_at_w_hedge": cond_rew,
                           "gap": abs(cond - cond_rew)})
    worst_dual = max(c["duality_gap"] for c in checks)
    worst_cond = max(c["gap"] for c in checks)
    kinks = sum(1 for c in checks if c["kink"])
    out["B3_duals"] = {"l": lam, "checks": checks,
                       "worst_duality_gap": worst_dual,
                       "worst_conditional_gap": worst_cond,
                       "kinks_catalogued": kinks,
                       "held": worst_dual < 1e-5 and worst_cond < 1e-6,
                       "note": ("the toy's branch-month duals sit at KINKS "
                                "(the objective is piecewise linear in the "
                                "rhs and the dual is one end of the range "
                                "between the one-sided derivatives - the "
                                "M2/M3 kink kinds wearing a branch); a dual "
                                "inside its kink range counts as held, and "
                                "the identity against the w-hedge is exact")}


# ===================================================================== #
#  C/D — the real world, through the engine's own blocks
# ===================================================================== #
def assemble(world, scenarios, probs, b):
    """The hedge LP's matrices, exactly as engine.shock._hedge_blocks
    builds them (copied here for the probe; M73 lifts the assembly out so
    the engine and the probe share it)."""
    head_world = shock._head_world(world, b)
    head = solver._build(head_world, as_block=True)
    tails, tail_worlds = [], []
    zero_seam = {(n.id, comm, st.label): 0.0
                 for n in world.nodes
                 for comm, held in (n.stores or {}).items() for st in held}
    for scn in scenarios:
        w = shock.apply(world, scn) if scn is not None else world
        tw = shock._remaining_world(w, b, zero_seam)
        tails.append(solver._build(tw, as_block=True))
        tail_worlds.append(tw)
    blocks = [head] + tails
    col_off, row_off = [0], [0]
    for lp in blocks:
        col_off.append(col_off[-1] + lp.n_cols)
        row_off.append(row_off[-1] + lp.A_eq.shape[0])
    n_cols = col_off[-1]
    bounds = list(head.bounds)
    for lp in tails:
        bounds.extend(lp.bounds)
    A_eq = block_diag([lp.A_eq for lp in blocks], format="csr")
    b_eq = np.concatenate([lp.b_eq for lp in blocks])
    Th = b - 1
    rr, cc, vv = [], [], []
    for (nid, comm, j, t), col in head.stock_cols.items():
        if t != Th - 1:
            continue
        for s, lp in enumerate(tails):
            st = lp.store_of[(nid, comm, j)]
            rr.append(row_off[1 + s] + lp.in_of[(nid, comm, 0)])
            cc.append(col)
            vv.append(st.retain_per_period(lp.T))
    if rr:
        A_eq = (A_eq + coo_matrix((vv, (rr, cc)), shape=A_eq.shape).tocsr())
    parts, b_parts, ub_meta = [], [], []
    for k, lp in enumerate(blocks):
        if lp.A_ub is None:
            continue
        m = lp.A_ub.shape[0]
        co = lp.A_ub.tocoo()
        parts.append(coo_matrix((co.data, (co.row, co.col + col_off[k])),
                                shape=(m, n_cols)).tocsr())
        b_parts.append(lp.b_ub)
        ub_meta.append((k, m))
    A_ub = vstack(parts).tocsr() if parts else None
    b_ub = np.concatenate(b_parts) if parts else None
    # per-block UNSCALED cost vectors over the joint columns
    c_head = np.zeros(n_cols)
    c_head[col_off[0]:col_off[1]] = head.cost
    c_tail = []
    for s, lp in enumerate(tails):
        v = np.zeros(n_cols)
        v[col_off[1 + s]:col_off[2 + s]] = lp.cost
        c_tail.append(v)
    return {"head": head, "tails": tails, "head_world": head_world,
            "tail_worlds": tail_worlds, "blocks": blocks,
            "col_off": col_off, "row_off": row_off, "n_cols": n_cols,
            "A_eq": A_eq, "b_eq": b_eq, "A_ub": A_ub, "b_ub": b_ub,
            "ub_meta": ub_meta, "bounds": bounds,
            "c_head": c_head, "c_tail": c_tail}


def solve_real(asm, probs, lam, alpha, caps=None):
    """Solve the assembled hedge with a CVaR objective (l > 0) or the
    plain probability-weighted one (l == 0), with the M3.5 canonical
    tie-break over every column. Returns the expected objective, the
    realised costs, the seam tables and the effective weights.

    `caps` = {(node, commodity, store_label): level} CAPS the head's
    closing stock at the seam for those stores — the probe's own
    instrument for the ADDRESS question (M60 pinned a FLOOR; the
    question here is whether a tank that fills could have stayed empty
    at the same cost, which needs a cap). A cap is a restriction, so a
    penalty of 0.0 means the holding is a TIE and a positive penalty
    means the address was CHOSEN."""
    S, n = len(asm["tails"]), asm["n_cols"]
    t0 = time.perf_counter()
    base_bounds = list(asm["bounds"])
    if caps:
        Th = BRANCH_MONTH - 1
        for (nid, comm, j, t), col in asm["head"].stock_cols.items():
            if t != Th - 1:
                continue
            label = asm["head"].store_of[(nid, comm, j)].label
            if (nid, comm, label) in caps:
                lo, hi = base_bounds[col]
                level = caps[(nid, comm, label)]
                base_bounds[col] = (lo, level if hi is None else min(hi, level))
    if lam > 0:
        cost = np.concatenate([
            asm["c_head"] + sum((1 - lam) * p * ct
                                for p, ct in zip(probs, asm["c_tail"])),
            [lam], [lam * p / (1 - alpha) for p in probs]])
        from scipy.sparse import hstack as _hstack
        A_eq = _hstack([asm["A_eq"], csr_matrix((asm["A_eq"].shape[0], 1 + S))]).tocsr()
        rows = []
        for s in range(S):
            r = np.zeros(n + 1 + S)
            r[:n] = asm["c_tail"][s]
            r[n] = -1.0
            r[n + 1 + s] = -1.0
            rows.append(r)
        cv_ub = csr_matrix(np.vstack(rows))
        if asm["A_ub"] is not None:
            A_ub = vstack([_hstack([asm["A_ub"], csr_matrix((asm["A_ub"].shape[0], 1 + S))]),
                           cv_ub]).tocsr()
            b_ub = np.concatenate([asm["b_ub"], np.zeros(S)])
        else:
            A_ub, b_ub = cv_ub, np.zeros(S)
        bounds = base_bounds + [(None, None)] + [(0.0, None)] * S
    else:
        cost = asm["c_head"] + sum(p * ct for p, ct in zip(probs, asm["c_tail"]))
        A_eq, A_ub, b_ub, bounds = asm["A_eq"], asm["A_ub"], asm["b_ub"], base_bounds
    res = linprog(c=cost, A_eq=A_eq, b_eq=asm["b_eq"], A_ub=A_ub, b_ub=b_ub,
                  bounds=bounds, method="highs")
    if not res.success:
        raise solver.SolverError(f"the CVaR hedge did not solve: {res.message}")
    x, tie_broken = solver._break_ties(cost, A_eq, asm["b_eq"], A_ub, b_ub,
                                       bounds, res)
    seconds = time.perf_counter() - t0
    xo = x[:n]
    head_cost = float(asm["c_head"] @ xo)
    tails = [float(ct @ xo) for ct in asm["c_tail"]]
    realized = [head_cost + t for t in tails]
    ineq_all = (np.asarray(res.ineqlin.marginals, dtype=float)
                if A_ub is not None else None)
    if lam > 0:
        mu_raw = [float(v) for v in -ineq_all[-S:]]
        w = [(1 - lam) * p + m for p, m in zip(probs, mu_raw)]
        mu = [m / lam for m in mu_raw]
        eta = float(x[n])
    else:
        mu, w, eta = None, list(probs), None
    head_ineq = None
    if ineq_all is not None and asm["ub_meta"] and asm["ub_meta"][0][0] == 0:
        head_ineq = ineq_all[:asm["ub_meta"][0][1]]
    # the head's Solution gives the seam table (its last month's closings)
    eq = np.asarray(res.eqlin.marginals, dtype=float)
    ubm = np.asarray(res.upper.marginals, dtype=float)
    co = asm["col_off"]
    head_sol = solver._extract(asm["head_world"], asm["head"], xo[co[0]:co[1]],
                               eq_marginals=eq[asm["row_off"][0]:asm["row_off"][1]],
                               upper_marginals=ubm[co[0]:co[1]],
                               ineq_marginals=head_ineq, fun=head_cost,
                               message=str(res.message), tie_broken=tie_broken,
                               dual_scale=1.0)
    seam_lng, by_node = m40.world_seam(head_sol)
    seam_all, _ = m40.world_seam(head_sol, None)
    unmet = []
    for s, (lp, tw) in enumerate(zip(asm["tails"], asm["tail_worlds"])):
        xs = xo[co[1 + s]:co[2 + s]]
        tot = 0.0
        for key, c in lp.short_cols.items():
            tot += float(xs[c]) if np.isscalar(c) else float(sum(xs[list(c)]))
        unmet.append(tot)
    expected = head_cost + sum(p * t for p, t in zip(probs, tails))
    return {"objective": float(res.fun), "expected": expected,
            "head_cost": head_cost, "tails": tails, "realized": realized,
            "cvar": _cvar(realized, probs, alpha) if alpha else None,
            "eta": eta, "mu": mu, "w": w, "seam_lng": seam_lng,
            "seam_all": seam_all, "seam_by_node": by_node,
            "japan_seam": by_node.get("japan", 0.0), "unmet": unmet,
            "seconds": seconds, "tie_broken": tie_broken}


def section_C(out, world, scn, p_star):
    asm = assemble(world, [None, scn], [1 - p_star, p_star], BRANCH_MONTH)
    rows, worst_obj, worst_seam = [], 0.0, 0.0
    # l = 1 would put p' = 1 and the shipped hedge rightly refuses a
    # zero-probability branch, so the ladder stops short of the corner
    for lam in (0.25, 0.5, 0.9):
        cv = solve_real(asm, [1 - p_star, p_star], lam, ALPHA)
        pp = p_prime(p_star, lam, ALPHA)
        shipped = m40.hedge(world, scn, pp)
        gap = abs(cv["objective"] - shipped.total_cost) / max(1.0, abs(shipped.total_cost))
        seam_gap = abs(cv["seam_lng"] - m40.world_seam(shipped)[0])
        worst_obj, worst_seam = max(worst_obj, gap), max(worst_seam, seam_gap)
        rows.append({"l": lam, "a": ALPHA, "p": p_star, "p_prime": pp,
                     "cvar_objective": cv["objective"],
                     "shipped_hedge_at_p_prime": shipped.total_cost,
                     "relative_gap": gap, "seam_lng_cvar": cv["seam_lng"],
                     "seam_lng_shipped": m40.world_seam(shipped)[0],
                     "seam_gap": seam_gap, "w_event": cv["w"][1],
                     "seconds": cv["seconds"]})
    out["C1_real_two_branch"] = {"rows": rows, "worst_relative_gap": worst_obj,
                                 "worst_seam_gap": worst_seam,
                                 "held": worst_obj < 1e-6 and worst_seam < 1e-4}


def three_durations(world, scn):
    Tn = solver.periods_of(world)
    S0, E = shock.physical_window(world, scn)
    ends = [E - 1, E, E + 1]
    return ends, [shock._believed(scn, e, Tn) for e in ends]


def section_D(out, world, scn, p_star):
    ends, scns = three_durations(world, scn)
    probs = [1 - p_star] + [p_star / 3] * 3
    asm = assemble(world, [None] + scns, probs, BRANCH_MONTH)
    neutral = solve_real(asm, probs, 0.0, ALPHA)
    neutral["cvar"] = _cvar(neutral["realized"], probs, ALPHA)
    ladder, times = [], [neutral["seconds"]]
    worst_rew, mono = 0.0, True
    prev_e, prev_c, prev_seam = neutral["expected"], neutral["cvar"], neutral["seam_all"]
    seam_mono = True
    for lam in LADDER:
        cv = solve_real(asm, probs, lam, ALPHA)
        times.append(cv["seconds"])
        rew = solve_real(asm, cv["w"], 0.0, None)
        rew_gap = abs(rew["expected"] - cv["objective"]) / max(1.0, abs(cv["objective"]))
        worst_rew = max(worst_rew, rew_gap)
        # THE ADDRESS QUESTION: cap japan's tanks at zero through the seam
        # and re-solve the same CVaR programme — a penalty of 0.0 is a
        # tie (the tie-break put the stock there), a positive one is a
        # CHOICE (M61's retirement is on trial).
        capped = solve_real(asm, probs, lam, ALPHA,
                            caps={("japan", "lng", "terminal_tanks"): 0.0})
        cap_penalty = capped["objective"] - cv["objective"]
        if cv["expected"] < prev_e - 1e-6 or cv["cvar"] > prev_c + 1e-6:
            mono = False
        if cv["seam_all"] < prev_seam - 1e-6:
            seam_mono = False
        prev_e, prev_c, prev_seam = cv["expected"], cv["cvar"], cv["seam_all"]
        tail_s = 3                                  # the month-7 branch
        ladder.append({
            "l": lam, "a": ALPHA, "expected": cv["expected"], "cvar": cv["cvar"],
            "objective": cv["objective"], "eta": cv["eta"], "mu": cv["mu"],
            "w": cv["w"], "realized": cv["realized"], "unmet": cv["unmet"],
            "seam_lng": cv["seam_lng"], "seam_all": cv["seam_all"],
            "japan_seam": cv["japan_seam"], "seam_by_node": cv["seam_by_node"],
            "hedge_at_w_expected": rew["expected"], "reweighting_gap": rew_gap,
            "hedge_at_w_japan_seam": rew["japan_seam"],
            "hedge_at_w_seam_by_node": rew["seam_by_node"],
            "japan_capped_at_zero_penalty": cap_penalty,
            "japan_capped_seam_lng": capped["seam_lng"],
            "japan_capped_seam_by_node": capped["seam_by_node"],
            "japan_capped_cvar": capped["cvar"],
            "japan_address_basis": ("tie" if abs(cap_penalty) < 1e-6
                                    else "cost" if cap_penalty > 0 else "ANOMALY"),
            "seam_all_gain_vs_neutral": cv["seam_all"] - neutral["seam_all"],
            "tail_unmet_fall_vs_neutral": neutral["unmet"][tail_s] - cv["unmet"][tail_s],
            "tail_identity_residual": abs((cv["seam_all"] - neutral["seam_all"])
                                          - (neutral["unmet"][tail_s] - cv["unmet"][tail_s])),
            "seconds": cv["seconds"]})
    # the minimax corner on the real question
    corner = solve_real(asm, probs, 1.0, 0.99)
    corner_capped = solve_real(asm, probs, 1.0, 0.99,
                               caps={("japan", "lng", "terminal_tanks"): 0.0})
    corner["japan_capped_at_zero_penalty"] = corner_capped["objective"] - corner["objective"]
    corner["japan_capped_seam_by_node"] = corner_capped["seam_by_node"]
    out["D0_setup"] = {"branch_month": BRANCH_MONTH, "ends": ends,
                       "probabilities": probs, "names": [s["name"] for s in scns]}
    out["D_neutral"] = {k: neutral[k] for k in
                        ("expected", "cvar", "realized", "unmet", "seam_lng",
                         "seam_all", "seam_by_node", "japan_seam", "seconds")}
    out["D_ladder"] = ladder
    out["D_minimax_corner"] = {k: corner[k] for k in
                               ("expected", "cvar", "realized", "unmet",
                                "seam_lng", "seam_all", "japan_seam", "w", "mu",
                                "seconds", "japan_capped_at_zero_penalty",
                                "japan_capped_seam_by_node")}
    out["D1_quantity_rises"] = {
        "seam_all_neutral": neutral["seam_all"],
        "seam_all_by_l": {r["l"]: r["seam_all"] for r in ladder},
        "seam_lng_neutral": neutral["seam_lng"],
        "seam_lng_by_l": {r["l"]: r["seam_lng"] for r in ladder},
        "held": seam_mono and any(r["l"] <= 0.5 and r["seam_lng"] > neutral["seam_lng"] + 1e-6
                                  for r in ladder)}
    out["D2_address_does_not_move"] = {
        "japan_seam_by_l": {r["l"]: r["japan_seam"] for r in ladder},
        "japan_seam_corner": corner["japan_seam"],
        "japan_capped_penalty_by_l": {r["l"]: r["japan_capped_at_zero_penalty"]
                                      for r in ladder},
        "japan_address_basis_by_l": {r["l"]: r["japan_address_basis"] for r in ladder},
        "japan_capped_penalty_corner": corner["japan_capped_at_zero_penalty"],
        "held": all(r["japan_seam"] < 0.05 for r in ladder) and corner["japan_seam"] < 0.05}
    out["D3_tail_identity"] = {
        "residual_by_l": {r["l"]: r["tail_identity_residual"] for r in ladder},
        "held": all(r["tail_identity_residual"] < 1e-6 for r in ladder)}
    out["D4_theorems_real"] = {"monotone": mono,
                               "expected_neutral": neutral["expected"],
                               "held": mono and all(r["expected"] >= neutral["expected"] - 1e-6
                                                    for r in ladder)}
    out["D5_reweighting_real"] = {"worst_relative_gap": worst_rew,
                                  "held": worst_rew < 1e-6}
    out["D6_solve_time"] = {"seconds": times, "worst": max(times),
                            "held": max(times) < 30.0}


def main():
    t0 = time.perf_counter()
    out = {"what": __doc__.splitlines()[0], "expectations": EXPECT}
    print("M72 probe — risk aversion on trial")
    section_A(out)
    print(f"  A1 two-branch equivalence: worst objective gap "
          f"{out['A1_two_branch_equivalence']['worst_objective_gap']:.2e}, "
          f"seam {out['A1_two_branch_equivalence']['worst_seam_gap']:.2e}")
    print(f"  A2 minimax corner gap {out['A2_minimax_corner']['gap']:.2e}")
    section_B(out)
    print(f"  B1 weights sum gap {out['B1_effective_weights_are_a_probability']['worst_weight_sum_gap']:.2e}, "
          f"reweighting gap {out['B1_effective_weights_are_a_probability']['worst_reweighting_gap']:.2e}")
    print(f"  B2 theorems held {out['B2_theorems']['held']}; "
          f"B3 duals worst conditional gap {out['B3_duals']['worst_conditional_gap']:.2e}, "
          f"duality {out['B3_duals']['worst_duality_gap']:.2e}")
    for c in out["B3_duals"]["checks"]:
        print(f"     branch {c['branch']} month-idx {c['month_index']}: raw dual "
              f"{c['raw_dual']:.4f} d(obj)/d(demand) {c['objective_derivative']:.4f} "
              f"cond {c['conditional_price']:.4f} at-w {c['conditional_price_at_w_hedge']:.4f}")
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(SCN_TIMED)
    p_star = json.loads(FEAR_CARD.read_text(encoding="utf-8"))["implied_p_midpoint"]
    section_C(out, world, scn, p_star)
    print(f"  C1 real two-branch: worst relative gap "
          f"{out['C1_real_two_branch']['worst_relative_gap']:.2e}, seam "
          f"{out['C1_real_two_branch']['worst_seam_gap']:.2e}")
    section_D(out, world, scn, p_star)
    n = out["D_neutral"]
    print(f"  D neutral: E {n['expected']:.4f} CVaR {n['cvar']:.4f} seam LNG "
          f"{n['seam_lng']:.4f} all {n['seam_all']:.4f} japan {n['japan_seam']:.4f}")
    for r in out["D_ladder"]:
        print(f"    l={r['l']:.2f}: E {r['expected']:.4f} CVaR {r['cvar']:.4f} "
              f"seam LNG {r['seam_lng']:.4f} all {r['seam_all']:.4f} japan "
              f"{r['japan_seam']:.4f} w {['%.4f' % v for v in r['w']]} "
              f"tail-id {r['tail_identity_residual']:.2e} rew {r['reweighting_gap']:.2e} "
              f"{r['seconds']:.1f}s")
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
