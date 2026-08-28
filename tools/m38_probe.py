"""M38: the probe — the branch on trial, BEFORE the engine.

The Phase 8 mechanism is a ONE-BRANCH-POINT stochastic LP: months
before the branch month are decided once, shared across every future;
at the branch month reality picks one of S futures (each an ordinary
scenario with a probability), and each future gets its own recourse,
the stores linking the shared block to every branch. This probe builds
that LP BY HAND on the SAME toy Phase 7's probe used (imported from
tools/m34_probe.py, so every cross-check against the surprise stitch is
apples to apples) and measures every identity the kickoff promises.

The toy, unchanged from M34: C consumes 120/yr flat; a harvest producer
(Sep–Nov, cost 5) and an import channel (cost 8) supply it; a CYCLE
silo (open 40, cap 130, carry 24/t-yr) covers half the lean season, so
the fearless plan drains it early and a mid-year import closure finds
it empty. The FEARED event: imports closed calendar months 6–9. The
branch month is 6 — reality reveals at the event's own start.

What is measured:

  A. the S=1 collapses — a single certain future, null or shocked,
     must reproduce the plain LP bit for bit
  B. PRECAUTIONARY STORAGE EMERGES, and the threshold is arithmetic:
     a marginal pre-built tonne pays certain carry and earns
     p x (avoided loss), so holdings switch on where p crosses
     carry/avoided-loss — the indifference point, measured against
     the prediction
  C. duals are PROBABILITY-SCALED and the conditional price identity
     holds per branch (perturb THAT branch's demand), shared months
     unconditional — in determinate regimes, per the M29/M34 vertex
     discipline
  D. both premium inequalities across a probability sweep:
     sum_s p_s x foresight_s  <=  E[hedged]  <=  E[fearless plan]
     (knowing beats hedging beats not hedging)
  E. the 2x2 INSURANCE TABLE, its fearless-surprised cell cross-checked
     against the M34 stitch machinery to the digit
  F. the year-end cycle bound bites in EVERY branch
  G. sizing arithmetic for the real dataset (columns at S=2 and S=3)

Run:  python tools/m38_probe.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.m34_probe import (CARRY, DEMAND, HARVEST, IMPORT_CAP,       # noqa
                             IMPORT_COST, PENALTY, PROD_COST, PRODCAP,
                             SILO_CAP, SILO_OPEN, T, full, stitch,
                             solve_months)


def solve_branched(b, branch_caps, probs):
    """The one-branch-point LP, by hand. `b` is the 1-based branch
    month; `branch_caps[s]` is future s's import-cap-by-calendar-month
    list; `probs[s]` its probability. Shared months 1..b-1; branch
    months b..T. Columns per month per block: P, I, SH, S."""
    assert abs(sum(probs) - 1.0) < 1e-12
    S = len(branch_caps)
    n_sh = b - 1                     # shared months
    n_po = T - b + 1                 # post months per branch
    blk = 4                          # P, I, SH, S

    def col(block, i, what):
        """block -1 = shared, 0..S-1 = branch; i = month index within
        the block; what in {P:0, I:1, SH:2, St:3}."""
        if block == -1:
            return i * blk + what
        return n_sh * blk + block * n_po * blk + i * blk + what

    ncols = n_sh * blk + S * n_po * blk
    nrows = n_sh + S * n_po

    def row(block, i):
        return i if block == -1 else n_sh + block * n_po + i

    c = np.zeros(ncols)
    A = np.zeros((nrows, ncols))
    rhs = np.zeros(nrows)
    bounds = [None] * ncols

    # shared block: ordinary months, ordinary costs
    for i in range(n_sh):
        m = i                                   # calendar 0-based
        c[col(-1, i, 0)] = PROD_COST
        c[col(-1, i, 1)] = IMPORT_COST
        c[col(-1, i, 2)] = PENALTY
        c[col(-1, i, 3)] = CARRY / T
        r = row(-1, i)
        for w in range(3):
            A[r, col(-1, i, w)] = 1.0
        A[r, col(-1, i, 3)] = -1.0
        if i > 0:
            A[r, col(-1, i - 1, 3)] = 1.0       # retain = 1
        rhs[r] = DEMAND / T
        bounds[col(-1, i, 0)] = (0.0, PRODCAP * HARVEST[m] / T)
        bounds[col(-1, i, 1)] = (0.0, IMPORT_CAP / T)
        bounds[col(-1, i, 2)] = (0.0, DEMAND / T)
        bounds[col(-1, i, 3)] = (0.0, SILO_CAP)
    rhs[row(-1, 0)] -= SILO_OPEN

    # branch blocks: objective scaled by p_s; month b's balance reads
    # the SHARED closing stock — a VARIABLE, the whole difference from
    # the Phase 7 stitch, where the seam was a solved constant
    for s in range(S):
        p = probs[s]
        for i in range(n_po):
            m = (b - 1) + i
            c[col(s, i, 0)] = p * PROD_COST
            c[col(s, i, 1)] = p * IMPORT_COST
            c[col(s, i, 2)] = p * PENALTY
            c[col(s, i, 3)] = p * CARRY / T
            r = row(s, i)
            for w in range(3):
                A[r, col(s, i, w)] = 1.0
            A[r, col(s, i, 3)] = -1.0
            if i > 0:
                A[r, col(s, i - 1, 3)] = 1.0
            else:
                A[r, col(-1, n_sh - 1, 3)] = 1.0     # the seam variable
            rhs[r] = DEMAND / T
            bounds[col(s, i, 0)] = (0.0, PRODCAP * HARVEST[m] / T)
            bounds[col(s, i, 1)] = (0.0, branch_caps[s][m] / T)
            bounds[col(s, i, 2)] = (0.0, DEMAND / T)
            lo = SILO_OPEN if i == n_po - 1 else 0.0   # the YEAR's bound
            bounds[col(s, i, 3)] = (lo, SILO_CAP)

    res = linprog(c, A_eq=A, b_eq=rhs, bounds=bounds, method="highs")
    assert res.status == 0, res.message
    x = res.x
    ub = res.upper.marginals

    def block_cost(block, scale=1.0):
        n = n_sh if block == -1 else n_po
        tot = 0.0
        for i in range(n):
            for w, unit in ((0, PROD_COST), (1, IMPORT_COST),
                            (2, PENALTY), (3, CARRY / T)):
                tot += unit * x[col(block, i, w)]
        return tot * scale

    return {
        "expected_cost": float(res.fun),
        "shared_cost": block_cost(-1),
        "branch_cost": [block_cost(s) for s in range(S)],  # UNscaled
        "shared_stock": [float(x[col(-1, i, 3)]) for i in range(n_sh)],
        "branch_stock": [[float(x[col(s, i, 3)]) for i in range(n_po)]
                         for s in range(S)],
        "branch_short": [[float(x[col(s, i, 2)]) for i in range(n_po)]
                         for s in range(S)],
        "duals_shared": [float(res.eqlin.marginals[row(-1, i)])
                         for i in range(n_sh)],
        "duals_branch": [[float(res.eqlin.marginals[row(s, i)])
                          for i in range(n_po)] for s in range(S)],
        "sh_ub_branch": [[float(ub[col(s, i, 2)]) for i in range(n_po)]
                         for s in range(S)],
        "x": x, "col": col, "n_sh": n_sh, "n_po": n_po,
    }


def main():
    print("M38 probe — the branch on trial (hand LPs, HiGHS)")
    print("=" * 72)
    b = 6
    base_caps = [IMPORT_CAP] * T
    event_caps = [0.0 if 5 <= m <= 8 else IMPORT_CAP for m in range(T)]

    # -- A: the S=1 collapses ------------------------------------------
    plain = full(base_caps)
    shocked = full(event_caps)
    h_null = solve_branched(b, [base_caps], [1.0])
    h_event = solve_branched(b, [event_caps], [1.0])
    ga = max(abs(h_null["expected_cost"] - plain["cost"]),
             abs(h_event["expected_cost"] - shocked["cost"]))
    sa = max(max(abs(u - v) for u, v in zip(
                 h_null["shared_stock"] + h_null["branch_stock"][0],
                 plain["stock"])),
             max(abs(u - v) for u, v in zip(
                 h_event["shared_stock"] + h_event["branch_stock"][0],
                 shocked["stock"])))
    print(f"\nA. S=1 collapses (null and shocked): worst cost gap "
          f"{ga:.2e}, worst stock-path gap {sa:.2e}")

    # -- B: precautionary storage and the indifference point -----------
    # A marginal pre-built tonne: bought early at 8, held to month 5
    # (certain carry), then in the NULL branch it displaces an import
    # that would have been bought anyway (recouping 8, having paid the
    # holding), while in the EVENT branch it averts a shortage tonne
    # (penalty 1000 vs its own cost). The arithmetic indifference point
    # for the LAST tonne (bought month 5, one month of carry certain,
    # resold-at-8 in the null branch):
    #   p* ~ carry_per_month / (PENALTY - IMPORT_COST - carry_per_month)
    cpm = CARRY / T
    p_star = cpm / (PENALTY - IMPORT_COST - cpm)
    print(f"\nB. the indifference point: predicted p* ~ {p_star:.5f} "
          "(last tonne: one month's certain carry vs p x avoided loss)")
    print("   p        held at month 5   E[cost]      event-branch unmet")
    prev_cost = None
    mono_ok = True
    for p in (0.0005, 0.001, 0.002, 0.005, 0.01, 0.05, 0.2):
        h = solve_branched(b, [base_caps, event_caps], [1 - p, p])
        held = h["shared_stock"][-1]
        ev_unmet = sum(h["branch_short"][1])
        print(f"   {p:7.4f}  {held:12.2f}   {h['expected_cost']:12.4f}"
              f"   {ev_unmet:10.3f}")
        if prev_cost is not None and h["expected_cost"] < prev_cost - 1e-9:
            mono_ok = False
        prev_cost = h["expected_cost"]

    # -- C: duals — probability-scaled, conditionally exact ------------
    # The M3.5 lesson applies PER BRANCH: demand appears twice, so a
    # branch month's conditional price is (balance dual + shortage
    # upper-bound dual) / p. Two regimes, per the vertex discipline:
    # (i) p BELOW the last hedging threshold, where the event branch has
    # fully-CUT months — the two duals must sum to p x PENALTY exactly
    # (the M3.5 identity wearing a probability); (ii) a PARTIAL event
    # (imports throttled to 40%) at comfortable p, where the shortage is
    # strictly interior and the balance dual alone carries p x PENALTY.
    print("\nC. conditional prices — the M3.5 identity per branch:")
    p = 0.002
    h = solve_branched(b, [base_caps, event_caps], [1 - p, p])
    worst_cut, n_cut = 0.0, 0
    for i, sh in enumerate(h["branch_short"][1]):
        if sh >= DEMAND / T - 1e-6:                    # fully cut
            price = (h["duals_branch"][1][i]
                     + h["sh_ub_branch"][1][i]) / p
            worst_cut = max(worst_cut, abs(price - PENALTY))
            n_cut += 1
    print(f"   (i) p={p} (below the hedge threshold), {n_cut} fully-cut "
          f"event months: worst |(dual+ub)/p - PENALTY| = {worst_cut:.2e}")
    assert n_cut >= 2 and worst_cut < 1e-6

    partial_caps = [IMPORT_CAP * 0.4 if 5 <= m <= 8 else IMPORT_CAP
                    for m in range(T)]
    # below the hedge threshold, so the 6 Mt/month gap the 40% throttle
    # leaves is NOT pre-built away and the shortage is strictly interior
    p = 0.002
    hp = solve_branched(b, [base_caps, partial_caps], [1 - p, p])
    worst_int, n_int = None, 0
    for i, sh in enumerate(hp["branch_short"][1]):
        if 1e-6 < sh < DEMAND / T - 1e-6:              # interior
            g = abs(hp["duals_branch"][1][i] / p - PENALTY)
            worst_int = g if worst_int is None else max(worst_int, g)
            n_int += 1
    print(f"   (ii) partial event (40% imports) at p={p}, {n_int} "
          f"interior-shortage months: worst |dual/p - PENALTY| = "
          + (f"{worst_int:.2e}" if n_int else "(none — regime not hit)"))
    h5 = solve_branched(b, [base_caps, event_caps], [0.95, 0.05])
    nl = h5["duals_branch"][0]
    print(f"   null-branch conditional prices (dual/(1-p)), months "
          f"{b}-{b+2}: " + " ".join(f"{d/0.95:.2f}" for d in nl[:3])
          + "  <- the NEGATIVE first month is the hedge's echo: "
          "insurance gluts the quiet state (M29's surplus relief, "
          "priced into the null future)")
    print(f"   shared-month duals (unconditional), months 1-3: "
          + " ".join(f"{d:.2f}" for d in h5["duals_shared"][:3])
          + "  <- ascending by the carry: the pre-build ladder")

    # -- D: the premium inequalities across p --------------------------
    print("\nD. knowing beats hedging beats not hedging:")
    ok_lo, ok_hi = True, True
    for p in (0.01, 0.05, 0.2, 0.5):
        h = solve_branched(b, [base_caps, event_caps], [1 - p, p])
        know = (1 - p) * plain["cost"] + p * shocked["cost"]
        fearless_event = stitch(b, event_caps)["cost"]
        fearless = (1 - p) * plain["cost"] + p * fearless_event
        lo_ok = h["expected_cost"] >= know - 1e-7
        hi_ok = h["expected_cost"] <= fearless + 1e-7
        ok_lo &= lo_ok
        ok_hi &= hi_ok
        print(f"   p={p:4.2f}: E[know] {know:10.2f} <= E[hedge] "
              f"{h['expected_cost']:10.2f} <= E[fearless] "
              f"{fearless:10.2f}   {'OK' if lo_ok and hi_ok else 'FAIL'}")
    assert ok_lo and ok_hi

    # -- E: the 2x2 insurance table at p=0.05 --------------------------
    p = 0.05
    h = solve_branched(b, [base_caps, event_caps], [1 - p, p])
    hedged_null = h["shared_cost"] + h["branch_cost"][0]
    hedged_event = h["shared_cost"] + h["branch_cost"][1]
    fearless_null = plain["cost"]
    fearless_event = stitch(b, event_caps)["cost"]
    print(f"\nE. the insurance table (p={p}), realized costs:")
    print(f"                    no event      the event")
    print(f"   hedged        {hedged_null:10.2f}   {hedged_event:12.2f}")
    print(f"   fearless      {fearless_null:10.2f}   {fearless_event:12.2f}")
    print(f"   premium paid in quiet years: "
          f"{hedged_null - fearless_null:8.2f}")
    print(f"   loss avoided in the loud one: "
          f"{fearless_event - hedged_event:8.2f}")
    assert hedged_event <= fearless_event + 1e-7
    assert hedged_null >= fearless_null - 1e-7
    # the fearless-surprised cell IS the M34 stitch — same machinery,
    # same number, by construction here (both call stitch()); the
    # engine-level cross-check (solve_hedged vs solve_surprise) is
    # M39/M40's version of this line.

    # -- F: the year-end bound in every branch -------------------------
    cl = [h["branch_stock"][s][-1] for s in range(2)]
    print(f"\nF. year-end closings by branch: {[round(v,4) for v in cl]} "
          f"(the YEAR's opening {SILO_OPEN} binds in BOTH futures)")
    assert all(v >= SILO_OPEN - 1e-9 for v in cl)

    # -- G: sizing arithmetic for the real dataset ---------------------
    # today's real LP: ~O(cols) with T=12 everywhere; the branched LP
    # replaces T months with (b-1) + S x (T-b+1):
    for S, bb in ((2, 11), (2, 6), (2, 3), (3, 11)):
        ratio = ((bb - 1) + S * (T - bb + 1)) / T
        print(f"G. S={S}, branch month {bb}: columns x{ratio:.2f} of "
              f"today's LP" if (S, bb) == (2, 11) else
              f"   S={S}, branch month {bb}: columns x{ratio:.2f}")
    print("   (real milliseconds are M39's to measure; today's T=12 "
          "solve pair runs ~0.4-1.2 s)")


if __name__ == "__main__":
    main()
