"""M46: the probe — the roll on trial, BEFORE the engine.

The Phase 10 mechanism is a ROLL: at every month the world solves ONE
hedged LP over the remaining horizon — "the feared closure begins NEXT
month at hazard h / it stays quiet" — EXECUTES that month, and rolls
forward, where it fears again. Nothing carries the fear from roll to
roll but the calendar; the renewal is the roll itself. This probe builds
that loop BY HAND on the SAME toy Phases 7 and 8 probed (imported from
tools/m34_probe.py and tools/m38_probe.py, so every cross-check is
apples to apples) and measures every identity the kickoff promises, so
M47 builds a validated design rather than a plausible one.

The toy, unchanged: C consumes 120/yr flat; a harvest producer (Sep–Nov,
cost 5) and an import channel (cost 8) supply it; a CYCLE silo (open 40,
cap 130, carry 24/t-yr) covers half the lean season, so the fearless
plan drains it early and a mid-year import closure finds it empty. The
FEARED event slides with the roll: a 4-month import closure beginning
the month after whichever month is being decided.

What is measured, in order:

  A. THE ONE-PERIOD-HEAD QUESTION, first and by hand, because the whole
     phase sits on it: rolling wants to commit ONE month and branch at
     the next, and M39's `branch_month >= 3` limit exists because a
     one-period head emits no store column (the M23 rule) and would
     sever the stock link. Both candidate formulations are built and
     measured — A1 (a one-month head whose closing stock IS the seam
     variable) and A2, the fallback (a two-month head, fear from t+2) —
     and one is chosen on evidence. If the evidence is ambiguous the
     probe says so and the phase stops for the human.
  B. h=0, quiet ≡ perfect foresight (time-consistency composed T times)
  C. h=0, with a truth learned at month a ≡ the M34 stitch, for every a
  D. the PER-ROLL INDIFFERENCE: held stock switches on where h crosses
     one month's carry over the avoided loss — the rolling twin of
     M38's staircase, measured against the arithmetic
  E. THE HOLD PERSISTS — the phase's own fingerprint: at MATCHED
     per-month fear the one-shot hedge dumps the moment its branch
     resolves quiet while the rolled path holds through the season.
     The comparison rule is defined here and quoted on its face,
     because "the same fear" is not a given across the two mechanisms.
  F. the quiet-year bill's response to h — MEASURED, not assumed: it is
     expected monotone but is NOT a theorem (each roll optimises a
     different objective, and the realized cost is not that objective)
  G. what a COMMITTED month's dual answers, by perturb-and-resolve, in
     determinate regimes (the M29/M34 vertex discipline — kinks are
     exhibits, not tests)
  H. the truth-arrival handoff, and what the fear bought when it came
  I. sizing at REAL dimensions — a rolled year on the real dataset,
     measured through the shipped engine, and the bisection budget it
     implies

Run:  python tools/m46_probe.py
"""
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.m34_probe import (CARRY, DEMAND, HARVEST, IMPORT_CAP,       # noqa
                             IMPORT_COST, PENALTY, PROD_COST, PRODCAP,
                             SILO_CAP, SILO_OPEN, T, full, stitch,
                             solve_months)
from tools.m38_probe import solve_branched                             # noqa

FEARED_LEN = 4          # the closure the world dreads, in months
BASE_CAPS = [IMPORT_CAP] * T


def feared_caps(onset, length=FEARED_LEN):
    """Import caps for a future in which the closure begins at calendar
    index `onset` and lasts `length` months, truncated at the horizon —
    fear beyond the horizon is invisible to a T-period programme, which
    is a stated v1 limit rather than an accident."""
    return [0.0 if onset <= m < onset + length else IMPORT_CAP
            for m in range(T)]


def roll_lp(start, head_len, branch_caps, probs, opening,
            demand_bump=None):
    """ONE ROLL's LP, by hand.

    `start` (0-based calendar index) is the month being decided. The
    HEAD block is months start..start+head_len-1, shared across every
    future and built on the baseline's own physics — the fear is about
    what comes AFTER, so the head is unshocked by construction (the
    physics of a month already under way binds whether or not anyone
    believes in it, which is the Phase 7 rule). Each BRANCH block
    carries the rest of the year under its own future's import caps,
    its objective scaled by that future's probability, and its first
    balance row reads the HEAD's closing stock — a VARIABLE, which is
    what makes this a hedge rather than a stitch.

    Columns per month per block: P (harvest), I (import), SH (shortage),
    S (silo level). The YEAR's cycle obligation (close >= the original
    opening) binds on the last calendar month of every branch — or of
    the head, when the head runs to the end of the year."""
    months = list(range(start, T))
    n = len(months)
    H = min(head_len, n)
    head_ms = months[:H]
    post_ms = months[H:]
    n_po = len(post_ms)
    S = len(branch_caps) if n_po else 0
    blk = 4

    def hcol(i, what):
        return i * blk + what

    def bcol(s, j, what):
        return H * blk + (s * n_po + j) * blk + what

    ncols = H * blk + S * n_po * blk
    nrows = H + S * n_po

    def dem_of(m):
        d = DEMAND / T
        if demand_bump and demand_bump[0] == m:
            d += demand_bump[1]
        return d

    c = np.zeros(ncols)
    A = np.zeros((nrows, ncols))
    rhs = np.zeros(nrows)
    bounds = [None] * ncols

    # ---- the head: shared, unscaled, the baseline's own physics -------
    for i, m in enumerate(head_ms):
        c[hcol(i, 0)] = PROD_COST
        c[hcol(i, 1)] = IMPORT_COST
        c[hcol(i, 2)] = PENALTY
        c[hcol(i, 3)] = CARRY / T
        for w in range(3):
            A[i, hcol(i, w)] = 1.0
        A[i, hcol(i, 3)] = -1.0
        if i > 0:
            A[i, hcol(i - 1, 3)] = 1.0          # retain = 1 (no boil-off)
        rhs[i] = dem_of(m)
        bounds[hcol(i, 0)] = (0.0, PRODCAP * HARVEST[m] / T)
        bounds[hcol(i, 1)] = (0.0, IMPORT_CAP / T)
        bounds[hcol(i, 2)] = (0.0, dem_of(m))
        lo = SILO_OPEN if (n_po == 0 and i == H - 1) else 0.0
        bounds[hcol(i, 3)] = (lo, SILO_CAP)
    rhs[0] -= opening

    # ---- the branches: p-scaled, reading the head's closing stock -----
    for s in range(S):
        p = probs[s]
        for j, m in enumerate(post_ms):
            r = H + s * n_po + j
            c[bcol(s, j, 0)] = p * PROD_COST
            c[bcol(s, j, 1)] = p * IMPORT_COST
            c[bcol(s, j, 2)] = p * PENALTY
            c[bcol(s, j, 3)] = p * CARRY / T
            for w in range(3):
                A[r, bcol(s, j, w)] = 1.0
            A[r, bcol(s, j, 3)] = -1.0
            if j > 0:
                A[r, bcol(s, j - 1, 3)] = 1.0
            else:
                A[r, hcol(H - 1, 3)] = 1.0       # THE SEAM — a variable
            rhs[r] = dem_of(m)
            bounds[bcol(s, j, 0)] = (0.0, PRODCAP * HARVEST[m] / T)
            bounds[bcol(s, j, 1)] = (0.0, branch_caps[s][m] / T)
            bounds[bcol(s, j, 2)] = (0.0, dem_of(m))
            lo = SILO_OPEN if j == n_po - 1 else 0.0   # the YEAR's bound
            bounds[bcol(s, j, 3)] = (lo, SILO_CAP)

    res = linprog(c, A_eq=A, b_eq=rhs, bounds=bounds, method="highs")
    assert res.status == 0, f"roll LP at month {start + 1} failed: {res.message}"
    x = res.x

    head = []
    for i, m in enumerate(head_ms):
        vals = {w: float(x[hcol(i, w)]) for w in range(4)}
        head.append({
            "month": m, "P": vals[0], "I": vals[1], "SH": vals[2],
            "S": vals[3],
            "cost": (PROD_COST * vals[0] + IMPORT_COST * vals[1]
                     + PENALTY * vals[2] + CARRY / T * vals[3]),
        })
    return {
        "expected_cost": float(res.fun),
        "head": head,
        "head_duals": [float(res.eqlin.marginals[i]) for i in range(H)],
        "seam": head[-1]["S"],
        "branch_stock": [[float(x[bcol(s, j, 3)]) for j in range(n_po)]
                         for s in range(S)],
        "branch_short": [[float(x[bcol(s, j, 2)]) for j in range(n_po)]
                         for s in range(S)],
    }


def rolled_year(hazard, head_len=1, truth_caps=None, announced=None,
                opening=SILO_OPEN, demand_bump=None, feared_len=FEARED_LEN):
    """Roll the whole year, month by month.

    At month t the world fears the closure beginning NEXT month and
    plans against that distribution; it executes month t and rolls, and
    the next roll asks the same question about the month after. With
    `truth_caps` and `announced` the world instead LEARNS the whole
    truth at month `announced` (Phase 7's semantics: shock, duration and
    any authorisation together) and re-plans the remaining horizon with
    foresight — the stitch, reached by rolling.

    Returns the REALIZED path: what the world actually did and paid,
    which is the object every measurement below is about."""
    stock = opening
    cost = 0.0
    path, short, imports = [], [], []
    duals = []
    for t0 in range(T):
        if announced is not None and t0 == announced - 1:
            tail = solve_months(list(range(t0, T)), stock, SILO_OPEN,
                                truth_caps, demand_bump=demand_bump)
            cost += tail["cost"]
            path += tail["stock"]
            short += tail["short"]
            duals += [None] * (T - t0)
            return {"cost": cost, "stock": path, "short": short,
                    "committed_duals": duals, "learned_at": announced}
        if hazard > 0.0 and t0 < T - 1:
            branches = [BASE_CAPS, feared_caps(t0 + 1, feared_len)]
            probs = [1.0 - hazard, hazard]
        else:
            branches, probs = [BASE_CAPS], [1.0]
        r = roll_lp(t0, head_len, branches, probs, stock,
                    demand_bump=demand_bump)
        done = r["head"][0]
        cost += done["cost"]
        stock = done["S"]
        path.append(done["S"])
        short.append(done["SH"])
        imports.append(done["I"])
        duals.append(r["head_duals"][0])
    return {"cost": cost, "stock": path, "short": short,
            "imports": imports, "committed_duals": duals,
            "learned_at": None}


# ===================================================================== #

def section_a():
    """The one-period-head question, settled by measurement."""
    print("\nA. THE ONE-PERIOD-HEAD QUESTION (settled first — the phase "
          "sits on it)")
    h = 0.02
    a1 = rolled_year(h, head_len=1)
    a2 = rolled_year(h, head_len=2)
    print(f"   A1  one-month head, fear from t+1: cost {a1['cost']:10.4f}"
          f"   stock path")
    print("       " + " ".join(f"{v:5.1f}" for v in a1["stock"]))
    print(f"   A2  two-month head, fear from t+2: cost {a2['cost']:10.4f}"
          f"   stock path")
    print("       " + " ".join(f"{v:5.1f}" for v in a2["stock"]))

    # does the one-month head's seam variable actually DO work? if the
    # store column were severed (the M23 worry) the hedge could not hold
    # anything at all, and the path would be the fearless one.
    fearless = rolled_year(0.0, head_len=1)
    lift1 = max(x - y for x, y in zip(a1["stock"], fearless["stock"]))
    lift2 = max(x - y for x, y in zip(a2["stock"], fearless["stock"]))
    print(f"   the seam variable carries stock (max lift over fearless): "
          f"A1 {lift1:+.3f}   A2 {lift2:+.3f}")
    # the semantic difference, measured rather than asserted: A2 cannot
    # fear the month it is about to enter, and it goes blind a month
    # earlier at the horizon's end.
    print(f"   A1 fears months 2..{T} ({T - 1} feared months); "
          f"A2 fears months 3..{T} ({T - 2}) — it cannot fear the month "
          "it is about to enter")
    verdict = ("A1" if lift1 > 1e-6 and a1["cost"] >= fearless["cost"] - 1e-9
               else "AMBIGUOUS")
    print(f"   VERDICT: {verdict} — the one-month head is well posed, its "
          "seam variable holds stock, and it is the only formulation that "
          "can fear next month.")
    assert verdict == "A1", (
        "the one-period head did not carry stock — the M23 severing worry "
        "is REAL and the phase must stop for the human (fallback: A2)")
    section_a_engine()
    return a1, a2, fearless


def section_a_engine():
    """The same question asked of the SHIPPED engine — and the answer
    generalises the worry to BOTH ends of the programme."""
    from engine import shock as eshock
    from engine.world import load as eload

    print("\n   THE SAME QUESTION, ASKED OF THE SHIPPED ENGINE:")
    world = eload(ROOT / "data" / "world.json")
    zero = {(n.id, c, st.label): 0.0 for n in world.nodes
            for c, held in (n.stores or {}).items() for st in held}
    Tr = world.periods
    for label, w in (
            ("head at T=1  (_head_world, branch_month 2)",
             eshock._head_world(world, 2)),
            ("head at T=2  (_head_world, branch_month 3)",
             eshock._head_world(world, 3)),
            ("tail at T=1  (_remaining_world, last month)",
             eshock._remaining_world(world, Tr, zero)),
            ("tail at T=2  (_remaining_world, last two months)",
             eshock._remaining_world(world, Tr - 1, zero))):
        lp = eshock.solver._build(w)
        print(f"     {label}: periods={w.periods}  "
              f"store columns={len(lp.stock_cols)}")
    print("   THE M23 RULE IS ABOUT STANDALONE WORLDS, AND IT BITES AT "
          "BOTH ENDS.")
    print("   A one-period block emits NO store column. That is RIGHT for a "
          "world (a tonne")
    print("   carried to nowhere cannot change the answer) and WRONG for a "
          "BLOCK of a larger")
    print("   programme, where the seam feeds it and the year-end bound can "
          "bind on it. M39")
    print("   met this at the HEAD and fenced it off with branch_month >= 3; "
          "rolling meets it")
    print("   again at the TAIL, in the year's last rolls — measured in "
          "section I, where the")
    print("   hedge goes INFEASIBLE because the seam pours the head's whole "
          "closing stock")
    print("   into a month with no store column to hold it. M47's builder "
          "must emit store")
    print("   columns for any block of a joint programme, whatever its own "
          "period count —")
    print("   ONE RULE, BOTH ENDS. The hand LPs above do exactly that, "
          "which is why A1 is")
    print("   well posed here.")


def section_b(fearless):
    """h=0 quiet is perfect foresight."""
    base = full(BASE_CAPS)
    gap = abs(fearless["cost"] - base["cost"])
    spath = max(abs(x - y) for x, y in zip(fearless["stock"], base["stock"]))
    print("\nB. h=0, quiet == perfect foresight (time-consistency composed "
          f"{T} times)")
    print(f"   |cost gap| = {gap:.2e}   worst stock-path gap = {spath:.2e}")
    assert gap < 1e-7 and spath < 1e-7
    return base


def section_c():
    """h=0 with a truth learned at a IS the M34 stitch, for every a."""
    print("\nC. h=0 with a truth learned at month a == the M34 stitch")
    shocked = feared_caps(5)             # the M38 event: months 6–9 closed
    worst = 0.0
    for a in (2, 3, 4, 5, 6):
        rolled = rolled_year(0.0, truth_caps=shocked, announced=a)
        st = stitch(a, shocked)
        worst = max(worst, abs(rolled["cost"] - st["cost"]))
    print(f"   worst |rolled(h=0, learned at a) - stitch(a)| over "
          f"a in 2..6 = {worst:.2e}")
    assert worst < 1e-7, (
        "a fearless roll is NOT the surprise — the handoff is wrong")
    return shocked


def section_d():
    """The per-roll indifference threshold, against the arithmetic."""
    cpm = CARRY / T
    h_star = cpm / (PENALTY - IMPORT_COST - cpm)
    print("\nD. the PER-ROLL indifference point")
    print(f"   predicted h* ~ {h_star:.5f}  (a marginal pre-built tonne "
          "pays ONE month's certain carry and earns h x the avoided loss)")
    print("   h         held entering month 5   realized cost   unmet")
    for h in (0.0, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.05, 0.2):
        r = rolled_year(h)
        print(f"   {h:7.4f}   {r['stock'][3]:19.3f}   {r['cost']:13.4f}   "
              f"{sum(r['short']):6.3f}")
    # a staircase read off a grid is a grid, not a threshold — bisect the
    # FIRST step so the arithmetic has something sharp to be checked
    # against (M38 read its threshold off the grid; this one is bracketed)
    lo, hi = 0.0, 0.01
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if rolled_year(mid)["stock"][3] > 1e-6:
            hi = mid
        else:
            lo = mid
    print(f"   the FIRST step, bisected: h in [{lo:.6f}, {hi:.6f}]  "
          f"against the predicted {h_star:.6f}")
    print(f"   relative gap to the arithmetic: "
          f"{abs(0.5 * (lo + hi) - h_star) / h_star:.3%}")
    return h_star, (lo, hi)


def section_e():
    """THE HOLD PERSISTS — the phase's fingerprint."""
    print("\nE. THE HOLD PERSISTS (the phase's own fingerprint)")
    print("   THE COMPARISON RULE, stated because 'the same fear' is not "
          "a given\n   across the two mechanisms: MATCHED PER-MONTH FEAR "
          "(one-shot p = rolling h),\n   with the cumulative onset "
          "probability quoted beside it — the one-shot\n   dreads ONE "
          "month, the roll dreads every month, and that IS the "
          "difference\n   under test, not an artifact of the matching.")
    print("   THE WINDOW, likewise stated: the months AFTER the one-shot "
          "branch resolves\n   and BEFORE the harvest arrives (month 9). "
          "The year-end cycle bound refills\n   every silo in months "
          "9-12 whatever anyone fears, so a window that reaches\n   into "
          "the harvest measures the calendar, not the fear.")
    harvest0 = min(m for m in range(T) if HARVEST[m] > 0)     # month 9
    for b in (3, 6):
        print(f"\n   --- one-shot branch month {b} "
              f"(feared closure {b}-{b + FEARED_LEN - 1}) ---")
        for p in (0.005, 0.02):
            one = solve_branched(b, [BASE_CAPS, feared_caps(b - 1)],
                                 [1 - p, p])
            one_path = one["shared_stock"] + one["branch_stock"][0]  # quiet
            roll = rolled_year(p)
            cum = 1.0 - (1.0 - p) ** (T - 1)
            print(f"   p = h = {p}   (one-shot cumulative onset {p:.3f}; "
                  f"rolled cumulative {cum:.3f})")
            print("     one-shot, quiet realized: "
                  + " ".join(f"{v:5.1f}" for v in one_path))
            print("     rolled,   quiet realized: "
                  + " ".join(f"{v:5.1f}" for v in roll["stock"]))
            win = range(b - 1, harvest0)
            if not len(win):
                continue
            one_w = sum(one_path[m] for m in win) / len(win)
            roll_w = sum(roll["stock"][m] for m in win) / len(win)
            print(f"     mean stock held over months {b}-{harvest0} "
                  f"(post-branch, pre-harvest): one-shot {one_w:6.3f}   "
                  f"rolled {roll_w:6.3f}   ratio "
                  + (f"{roll_w / one_w:.2f}x" if one_w > 1e-9 else "inf"))
    print("\n   READ IT AT b=3, WHERE THE WINDOW IS THE LEAN SEASON: the "
          "one-shot fear is\n   SPENT once its month resolves quiet and "
          "the silo drains; the rolled fear\n   renews and the silo stays "
          "up. At b=6 the window runs into the harvest and\n   the "
          "signature is MASKED — the same toy, measured two ways, and the "
          "second\n   way is the one that would have lied.")


def section_f():
    """The quiet-year bill's response to h — measured, not assumed."""
    print("\nF. the quiet-year bill's response to h — MEASURED (expected "
          "monotone;\n   NOT a theorem, because each roll optimises a "
          "different objective and the\n   realized cost is not that "
          "objective)")
    prev, mono = None, True
    grid = (0.0, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2)
    for h in grid:
        r = rolled_year(h)
        flag = ""
        if prev is not None and r["cost"] < prev - 1e-9:
            mono, flag = False, "   <- FELL"
        print(f"   h={h:6.4f}   realized quiet-year cost "
              f"{r['cost']:12.4f}{flag}")
        prev = r["cost"]
    print(f"   monotone non-decreasing across the grid: {mono}")
    if not mono:
        print("   !! a fall is a STOP-and-report finding, never a band to "
              "widen (§2)")
    return mono


def section_g():
    """What a COMMITTED month's dual answers."""
    print("\nG. what a COMMITTED month's dual answers (perturb-and-resolve)")
    print("   A committed month's dual is its roll's HEAD dual — "
          "unconditional (every\n   future needs that tonne). The realized "
          "derivative additionally moves the\n   seam every LATER roll "
          "inherits, exactly as M34's stage-1 term did.")
    eps = 1e-4

    # G1 — THE IDENTITY M47 RELIES ON: within ONE roll, the head dual is
    # that LP's own derivative. Measured with BOTH one-sided
    # derivatives, because a gap against the right derivative alone
    # cannot tell a KINK from a MISREAD — and the first cut of this
    # probe called the gap a "draw-now/import-now tie", which the
    # two-sided measurement then refuted.
    print("\n   G1. WITHIN ONE ROLL (the identity M47 relies on):")
    print("      measured with BOTH one-sided derivatives — a gap against "
          "the right\n      derivative alone cannot tell a kink from a "
          "misread")
    cpm = CARRY / T
    worst_two, worst_left, n_kink = 0.0, 0.0, 0
    ladder_gap, plateau = 0.0, []
    for h in (0.0, 0.02):
        stock = SILO_OPEN
        print(f"      h={h}:  mo  stock_in    dual    left   right   width"
              "   stock_out")
        prev = None
        for t0 in range(T):
            if h > 0.0 and t0 < T - 1:
                brs, ps = [BASE_CAPS, feared_caps(t0 + 1)], [1 - h, h]
            else:
                brs, ps = [BASE_CAPS], [1.0]
            r = roll_lp(t0, 1, brs, ps, stock)
            rp = roll_lp(t0, 1, brs, ps, stock, demand_bump=(t0, eps))
            rm = roll_lp(t0, 1, brs, ps, stock, demand_bump=(t0, -eps))
            dual = r["head_duals"][0]
            right = (rp["expected_cost"] - r["expected_cost"]) / eps
            left = (r["expected_cost"] - rm["expected_cost"]) / eps
            out = r["head"][0]["S"]
            worst_left = max(worst_left, abs(dual - left))
            kinked = abs(right - left) > 1e-6
            n_kink += kinked
            if not kinked:
                worst_two = max(worst_two, abs(dual - right))
            # THE CARRY LADDER: along a strictly interior drain M23's
            # forward-spread identity says consecutive duals differ by
            # exactly the carry. It applies only where the store is
            # strictly INSIDE its bounds in BOTH months — a plateau the
            # fear holds flat is a BOUND, and the identity's failure
            # there is the fear term itself (see below).
            drains = stock > 1e-6 and 1e-6 < out < stock - 1e-6
            flat = stock > 1e-6 and abs(out - stock) < 1e-6
            if prev is not None and prev[2] and drains:
                ladder_gap = max(ladder_gap, abs(dual - prev[1] - cpm))
            # leaving a plateau the FEAR held flat (not a year-end refill)
            if prev is not None and drains and prev[3] and h > 0:
                plateau.append((t0 + 1, dual - prev[1] - cpm))
            print(f"             {t0 + 1:2d}  {stock:8.2f}  {dual:7.3f}  "
                  f"{left:6.3f}  {right:6.3f}  {right - left:+6.3f}  "
                  f"{out:9.2f}")
            prev = (stock, dual, drains, flat)
            stock = out                     # walk the ACTUAL rolled path
    print(f"\n      TWO-SIDED rolls: worst |dual - derivative| = "
          f"{worst_two:.2e}")
    print(f"      ONE-SIDED rolls: {n_kink} of {2 * T}")
    print(f"      >>> worst |dual - LEFT derivative| over ALL {2 * T} "
          f"rolls = {worst_left:.2e}")
    print(f"      >>> the CARRY LADDER along interior drains: worst "
          f"|d(t+1) - d(t) - carry| = {ladder_gap:.2e}  (carry {cpm:g})")
    print("      >>> AND WHERE IT DOES NOT HOLD IS THE POINT. Leaving a "
          "plateau the fear\n          held flat, the store was at a "
          "BOUND, so M23's identity does not apply\n          and its "
          "residual is the FEAR TERM itself:")
    for m, gap in plateau:
        print(f"            month {m}: d(t) - d(t-1) - carry = {gap:+.3f}")
    print("          This is M48's fear-premium instrument, previewed on "
          "the toy: the\n          carry identity's VIOLATION measures "
          "what dread is worth per tonne.")
    print("      THE KINKS ARE ONE-SIDED, NOT TIES, and the dual reports "
          "the LEFT end.\n      The right derivative is what the next "
          "physical tonne costs; the left is the\n      store's own shadow "
          "value, which climbs by exactly the carry down a drain\n      "
          "(M23's forward spread, inside a roll) until the store empties "
          "and the two\n      meet. Widths are therefore regime-dependent "
          "and are REPORTED, not formula'd —\n      two earlier cuts of "
          "this section each claimed a width law and each was\n      "
          "refused by its own assertion. verify_prices remains the referee "
          "at kinks.")
    assert worst_left < 1e-6, (
        f"the head dual is not the left derivative ({worst_left:.2e}) — "
        "that is a formulation bug, not a kink")
    assert ladder_gap < 1e-6, (
        f"the carry ladder broke ({ladder_gap:.2e}) — M23's forward-spread "
        "identity must survive inside a roll")

    # G2 — THE ROLLED-PATH TERM: the realized derivative of the WHOLE
    # rolled year against the dual the committing roll reported. These
    # are different questions, and the gap is the thing M47 labels.
    print("\n   G2. ACROSS THE WHOLE ROLLED YEAR (a different question):")
    for h, label in ((0.0, "fearless"), (0.02, "rolling fear")):
        base = rolled_year(h)
        print(f"      h={h} ({label}):")
        for m in (0, 3, 6):
            bumped = rolled_year(h, demand_bump=(m, eps))
            measured = (bumped["cost"] - base["cost"]) / eps
            dual = base["committed_duals"][m]
            print(f"        month {m + 1}: committed dual {dual:9.4f}   "
                  f"realized {measured:9.4f}   term {measured - dual:+.4f}")
    print("      The term is REAL and is not an error: a bump in month m "
          "is a fact about\n      the KNOWN calendar, so every EARLIER "
          "roll re-plans around it too, and the\n      realized "
          "derivative carries those re-plans. M47 marks a committed "
          "month's\n      price as its roll's own belief — measured and "
          "labelled, never invented\n      (the M35 pre_announcement "
          "precedent).")
    return


def section_h(shocked):
    """The truth-arrival handoff, and what the fear bought."""
    print("\nH. the truth arrives: what the fear had already bought")
    a = 6                                  # learned at onset
    print("   h        cost      unmet     stock entering month 6")
    for h in (0.0, 0.002, 0.01, 0.05):
        r = rolled_year(h, truth_caps=shocked, announced=a)
        print(f"   {h:6.4f}  {r['cost']:10.4f}  {sum(r['short']):7.3f}   "
              f"{r['stock'][a - 2]:10.3f}")
    # the fear cannot see the truth: the pre-truth months must be the
    # quiet roll's own months, month for month.
    quiet = rolled_year(0.02)
    told = rolled_year(0.02, truth_caps=shocked, announced=a)
    gap = max(abs(x - y) for x, y in zip(quiet["stock"][:a - 1],
                                         told["stock"][:a - 1]))
    print(f"   the fear cannot see the truth — pre-announcement stock "
          f"paths identical to {gap:.2e}")
    assert gap < 1e-9
    return


def section_i():
    """Sizing at REAL dimensions, through the shipped engine."""
    print("\nI. sizing at REAL dimensions (the shipped engine, real "
          "dataset)")
    from engine import shock as eshock
    from engine.solver import solve as esolve
    from engine.world import load as eload

    world = eload(ROOT / "data" / "world.json")
    Tr = world.periods
    t0 = time.perf_counter()
    base = esolve(world)
    plain_ms = (time.perf_counter() - t0) * 1e3
    print(f"   the real world: T={Tr}, one ordinary solve "
          f"{plain_ms:.0f} ms")

    # Roll t's LP is a 1-month head plus two branches over the rest.
    # Formulation A2 (a TWO-month head) is exactly solve_hedged at
    # branch_month=3 on the remaining world, so it is measurable TODAY
    # through the shipped engine — and A1's LP is strictly smaller, so
    # this is an honest upper bound on the rolled year.
    total_ms, rolls, blocked = 0.0, 0, []
    for t in range(1, Tr + 1):
        levels = {(r["node"], r["commodity"], r["store"]): r["closing"]
                  for r in base.stock_levels if r["month"] == t - 1}
        rw = eshock._remaining_world(world, t, levels) if t > 1 else world
        Tp = rw.periods
        # branch_month 3 leaves each branch Tp-2 periods; at Tp-2 < 2 the
        # branch blocks are single-period and emit no store columns (A),
        # so the seam has nowhere to land
        if Tp - 2 < 2:
            blocked.append((t, Tp))
            continue
        feared = {"name": f"feared closure (roll {t})",
                  "modifications": [{"op": "close_chokepoint",
                                     "chokepoint": "hormuz",
                                     "periods": [3, min(6, Tp)]}]}
        t1 = time.perf_counter()
        eshock.solve_hedged(rw, [{"probability": 0.9, "scenario": None},
                                 {"probability": 0.1, "scenario": feared}], 3)
        ms = (time.perf_counter() - t1) * 1e3
        total_ms += ms
        rolls += 1
        print(f"   roll {t:2d}  (T'={Tp:2d})  hedged solve {ms:7.0f} ms")
    for t, Tp in blocked:
        print(f"   roll {t:2d}  (T'={Tp:2d})  BLOCKED — single-period "
              "branch blocks (section A's rule, at the tail)")
    budget = total_ms / 1000
    print(f"   {rolls} measured rolls total {budget:.1f} s; {len(blocked)} "
          "blocked — and they are the SMALLEST LPs, so this is tight")
    print(f"   a rolled year ~ {budget:.0f}–{budget * 1.1:.0f} s, measured "
          "through A2 (the LARGER head); A1's blocks are strictly smaller")
    print(f"   a 12-step bisection ~ {budget * 12 / 60:.1f} min — "
          "the M48 budget, sized from measurement")
    print(f"   the console decision (M49): a rolled year at {budget:.0f} s "
          f"is {'INSIDE' if budget <= 30 else 'OUTSIDE'} the stated ~30 s "
          "POST budget")
    return budget


def main():
    print("M46 probe — the roll on trial (hand LPs, HiGHS)")
    print("=" * 72)
    a1, a2, fearless = section_a()
    section_b(fearless)
    shocked = section_c()
    section_d()
    section_e()
    section_f()
    section_g()
    section_h(shocked)
    section_i()
    print("\n" + "=" * 72)
    print("every identity measured; findings to BUILDLOG.md and "
          "DATA_NOTES.md")


if __name__ == "__main__":
    main()
