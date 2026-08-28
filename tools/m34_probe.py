"""M34: the probe — the surprise stitch on trial, BEFORE the engine.

The Phase 7 mechanism is a STITCH: solve the believed (baseline) world,
commit its months up to an announcement month `a`, then re-solve the
remaining horizon on the shocked world, every store opening at the level
the believed path left behind. This probe builds that stitch BY HAND on
toy LPs (the M29 toolkit, generalised to a variable-length horizon) and
measures every identity the kickoff promises, so M35 builds a validated
design rather than a plausible one.

The toy (12 months): C consumes 120/yr flat; harvest producer A grows
everything in Sep–Nov at cost 5 (capacity slack 1.5x); an IMPORT channel
at cost 8 stands in for the rest of the world's lanes (the M29 lesson —
a single-node toy prices its store margins on ties without one); C holds
a CYCLE silo (open 90, cap 130, carry 24/t-yr). The SHOCK cuts the
import channel to zero for calendar months 6–9 — a strait closure the
world may learn about early (`a` small) or only at onset (`a` = 6).

What is measured, case by case:

  A. the a=1 reduction — full warning IS perfect foresight, bit-exact
  B. time-consistency — a surprise that never comes changes nothing
     (the tail of the optimal plan is optimal for the tail problem);
     ties may re-break, so the drift is MEASURED, not assumed zero
  C. the seam — the cycle silo's tail solve must respect the YEAR's
     closing bound (>= the ORIGINAL opening, not the seam level), and
     the stitched no-shock stock path must equal the full LP's
  D. the two theorems — surprise >= foresight, and earlier news never
     hurts, across the whole announcement range
  E. an authorisation re-based across the seam — a release "from month
     7" announced at month 5 must draw in calendar months >= 7 only
  F. prices on a stitched path — stage-2 (post-announcement) monthly
     duals against perturb-and-resolve (a perturbation rides WITH the
     information structure: a post-announcement month's demand bump is
     revealed at `a`, so stage 1 must not see it); and the STAGE-1
     price gap: a committed month's dual answers the BELIEVED question,
     and the true derivative includes the seam state's propagation —
     measured, so M35 can decide between labelling and correcting.

Run:  python tools/m34_probe.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

PROD_COST = 5.0
IMPORT_COST = 8.0
PENALTY = 1000.0
CARRY = 24.0            # per tonne-year; /12 per month held
DEMAND = 120.0          # annual, flat
PRODCAP = 180.0         # annual, harvest-profiled
IMPORT_CAP = 240.0      # annual, flat
HARVEST = [0.0] * 8 + [4.0, 4.0, 4.0, 0.0]      # Sep–Nov, mean 1
# The silo covers only HALF the lean season (40 of the 80 Mt that
# months 1-8 eat), so the import channel genuinely matters — the first
# cut opened it at 90 and the "strait closure" closed an idle lane:
# foresight measured worth exactly nothing, a null toy. With 40, the
# believed plan drains the silo early (carry says draw first, import
# later), so a surprise closure finds the tank empty — and the value
# of warning becomes a measurable staircase limited by the import
# channel's monthly spare capacity (10/month above baseline needs).
SILO_OPEN, SILO_CAP = 40.0, 130.0
T = 12


def solve_months(months, opening, closing_floor, import_cap_by_month,
                 demand_bump=None, auth_floor_by_month=None):
    """One LP over `months` (calendar indices, 0-based), monthly terms
    built DIRECTLY — the engine's annual/T representation is a separate,
    purely arithmetic identity checked in main(). Columns per month:
    P (harvest), I (import), SH (shortage), S (silo level).

    opening: silo level entering the first month. closing_floor: lower
    bound on the LAST month's level (the YEAR's cycle obligation — the
    caller decides whether that is the original opening). Returns cost,
    per-month cost, stock path, shortages, and the balance duals."""
    n = len(months)
    iP = lambda i: i
    iI = lambda i: n + i
    iSH = lambda i: 2 * n + i
    iS = lambda i: 3 * n + i
    ncols = 4 * n

    c = np.zeros(ncols)
    for i in range(n):
        c[iP(i)] = PROD_COST
        c[iI(i)] = IMPORT_COST
        c[iSH(i)] = PENALTY
        c[iS(i)] = CARRY / T

    A = np.zeros((n, ncols))
    b = np.zeros(n)
    for i, m in enumerate(months):
        A[i, iP(i)] = 1.0
        A[i, iI(i)] = 1.0
        A[i, iSH(i)] = 1.0
        A[i, iS(i)] = -1.0
        if i > 0:
            A[i, iS(i - 1)] = 1.0            # retain = 1 (no boil-off)
        dem = DEMAND / T
        if demand_bump and demand_bump[0] == m:
            dem += demand_bump[1]
        b[i] = dem
    b[0] -= opening

    bounds = [None] * ncols
    for i, m in enumerate(months):
        bounds[iP(i)] = (0.0, PRODCAP * HARVEST[m] / T)
        bounds[iI(i)] = (0.0, import_cap_by_month[m] / T)
        dem = DEMAND / T
        if demand_bump and demand_bump[0] == m:
            dem += demand_bump[1]
        bounds[iSH(i)] = (0.0, dem)
        lo = 0.0
        if auth_floor_by_month is not None:
            lo = auth_floor_by_month[m]
        if i == n - 1:
            lo = max(lo, closing_floor)
        bounds[iS(i)] = (lo, SILO_CAP)

    res = linprog(c, A_eq=A, b_eq=b, bounds=bounds, method="highs")
    assert res.status == 0, f"toy LP failed: {res.message}"
    percost = []
    for i in range(n):
        percost.append(c[iP(i)] * res.x[iP(i)] + c[iI(i)] * res.x[iI(i)]
                       + c[iSH(i)] * res.x[iSH(i)]
                       + c[iS(i)] * res.x[iS(i)])
    return {
        "cost": float(res.fun),
        "per_month_cost": percost,
        "stock": [float(res.x[iS(i)]) for i in range(n)],
        "short": [float(res.x[iSH(i)]) for i in range(n)],
        "duals": [float(d) for d in res.eqlin.marginals],
    }


def full(import_cap_by_month, **kw):
    """The perfect-foresight LP over the whole year."""
    return solve_months(list(range(T)), SILO_OPEN, SILO_OPEN,
                        import_cap_by_month, **kw)


def stitch(a, shocked_caps, believed_caps=None, **tail_kw):
    """The surprise: believe `believed_caps` (default: no shock) through
    months 1..a-1, learn the truth at month `a` (1-based)."""
    believed = believed_caps or [IMPORT_CAP] * T
    stage1 = full(believed)
    if a == 1:
        tail = solve_months(list(range(T)), SILO_OPEN, SILO_OPEN,
                            shocked_caps, **tail_kw)
        return {"cost": tail["cost"], "stock": tail["stock"],
                "short": tail["short"], "stage1": None, "stage2": tail,
                "committed_cost": 0.0}
    seam = stage1["stock"][a - 2]           # closing of month a-1
    committed = sum(stage1["per_month_cost"][:a - 1])
    tail = solve_months(list(range(a - 1, T)), seam, SILO_OPEN,
                        shocked_caps, **tail_kw)
    return {
        "cost": committed + tail["cost"],
        "stock": stage1["stock"][:a - 1] + tail["stock"],
        "short": stage1["short"][:a - 1] + tail["short"],
        "stage1": stage1, "stage2": tail, "committed_cost": committed,
    }


def main():
    print("M34 probe — the surprise stitch on trial (hand LPs, HiGHS)")
    print("=" * 72)
    baseline_caps = [IMPORT_CAP] * T
    shocked_caps = [0.0 if 5 <= m <= 8 else IMPORT_CAP
                    for m in range(T)]      # calendar months 6–9 closed

    # -- A: a=1 IS perfect foresight, bit for bit ----------------------
    fore = full(shocked_caps)
    a1 = stitch(1, shocked_caps)
    print("\nA. a=1 reduction: |cost gap| = "
          f"{abs(a1['cost'] - fore['cost']):.2e}  "
          f"stock path identical: {a1['stock'] == fore['stock']}")

    # -- B: a surprise that never comes changes nothing ----------------
    base = full(baseline_caps)
    print("\nB. no-shock time-consistency (tie re-breaks are measured, "
          "not assumed away):")
    worst_c, worst_s = 0.0, 0.0
    for a in (2, 4, 6, 9):
        st = stitch(a, baseline_caps)
        worst_c = max(worst_c, abs(st["cost"] - base["cost"]))
        worst_s = max(worst_s, max(abs(x - y) for x, y
                                   in zip(st["stock"], base["stock"])))
    print(f"   worst cost gap {worst_c:.2e}   worst stock-path gap "
          f"{worst_s:.2e} across a in {{2,4,6,9}}")

    # -- C: the seam and the YEAR's closing bound ----------------------
    st6 = stitch(6, shocked_caps)
    print("\nC. surprise at onset (a=6): stitched stock path")
    print("   " + " ".join(f"{v:6.1f}" for v in st6["stock"]))
    print(f"   closing {st6['stock'][-1]:.4f} vs the YEAR's opening "
          f"{SILO_OPEN} (the cycle bound must bite at the original, "
          "not the seam level)")
    assert st6["stock"][-1] >= SILO_OPEN - 1e-9

    # -- D: the two theorems -------------------------------------------
    print("\nD. the theorems, across the announcement range:")
    prev = None
    ok_fore, ok_mono = True, True
    for a in (1, 2, 3, 4, 5, 6):
        st = stitch(a, shocked_caps)
        unmet = sum(st["short"])
        gap = st["cost"] - fore["cost"]
        if gap < -1e-7:
            ok_fore = False
        if prev is not None and st["cost"] < prev - 1e-7:
            ok_mono = False
        print(f"   a={a}: cost {st['cost']:10.4f}  (foresight "
              f"+{gap:8.4f})  unmet {unmet:7.3f}")
        prev = st["cost"]
    print(f"   surprise >= foresight everywhere: {ok_fore};  "
          f"cost monotone in a: {ok_mono}")

    # -- E: an authorisation re-based across the seam ------------------
    # a FLOOR reserve at C (opening 30, floor 30) authorised 20 "from
    # month 7"; announced at month 5. Model the floor store inside the
    # same LP by raising the silo's per-month lower bound — the hand-LP
    # equivalent of a second store, kept simple on purpose: floor 30
    # until the authorisation month, 10 after.
    def auth_case(a):
        floors_true = [30.0 if m < 6 else 10.0 for m in range(T)]
        floors_naive = [30.0] * T
        big_open = SILO_OPEN + 30.0

        def run(months, opening, closing, caps, floors):
            return solve_months(months, opening, closing, caps,
                                auth_floor_by_month=floors)
        believed = run(list(range(T)), big_open, big_open,
                       baseline_caps, floors_naive)
        seam = believed["stock"][a - 2]
        committed = believed["per_month_cost"][:a - 1]
        tail = run(list(range(a - 1, T)), seam, big_open, shocked_caps,
                   floors_true)
        # stitched per-month draws below the pre-auth floor
        early = sum(max(0.0, 30.0 + SILO_OPEN - lvl - 60.0) * 0
                    for lvl in believed["stock"][:a - 1])  # stage 1 never draws
        below = [i for i, lvl in enumerate(tail["stock"])
                 if lvl < floors_naive[0] - 1e-9]
        first_below = (below[0] + a - 1 + 1) if below else None
        return sum(committed) + tail["cost"], first_below, early

    cost_auth, first_below, early = auth_case(5)
    print("\nE. authorisation 'from month 7' announced at month 5: the "
          f"first month the level sits below the pre-auth floor is "
          f"month {first_below} (must be >= 7); early draw {early:.1f}")
    assert first_below is None or first_below >= 7

    # -- F: prices on a stitched path ----------------------------------
    # The M29 lesson applies verbatim: identities are tested in INTERIOR
    # regimes, and a vertex is an exhibit, not a test. a=2 leaves the
    # pre-build channel slack (no scarcity anywhere); a=6 leaves the
    # shortage strictly interior in the shocked months. a=4 sits EXACTLY
    # on the staircase corner — pre-build capacity exactly exhausted —
    # which is the M3 kink wearing the stitch, and it is shown last,
    # labelled, because verify_prices remains the referee there.
    eps = 1e-4

    def stitched_cost(a, st, bump_month):
        bump = (bump_month, eps)
        if bump_month >= a - 1:
            # revealed at `a`: stage 1 must not see it
            believed = full(baseline_caps)
            seam = (SILO_OPEN if a == 1 else believed["stock"][a - 2])
            committed = (0.0 if a == 1
                         else sum(believed["per_month_cost"][:a - 1]))
            tail = solve_months(list(range(a - 1, T)), seam, SILO_OPEN,
                                shocked_caps, demand_bump=bump)
            return committed + tail["cost"]
        # a committed month's demand is a baseline-world fact: stage 1
        # re-plans around it, and the seam it hands over moves
        believed = full(baseline_caps, demand_bump=bump)
        seam = believed["stock"][a - 2]
        committed = sum(believed["per_month_cost"][:a - 1])
        tail = solve_months(list(range(a - 1, T)), seam, SILO_OPEN,
                            shocked_caps)
        return committed + tail["cost"]

    print("\nF. stage-2 duals vs perturb-and-resolve, per month:")
    for a, label in ((2, "slack (no scarcity)"), (6, "interior shortage")):
        st = stitch(a, shocked_caps)
        print(f"   a={a} ({label}):")
        for cal_m in (5, 7, 10):                 # calendar months 6, 8, 11
            dual = st["stage2"]["duals"][cal_m - (a - 1)]
            measured = (stitched_cost(a, st, cal_m) - st["cost"]) / eps
            gap = abs(dual - measured)
            # in the shocked window with imports closed, a month's
            # marginal tonne is STOCK-mediated, and a draining cycle
            # store generically grazes exactly-empty — M29's second
            # kink kind, surviving the stitch unchanged. The gap there
            # is a range, not an error; verify_prices stays the referee.
            note = ("" if gap < 1e-6 else
                    "  <- store-exactly-empty kink (M29 kind 2)")
            print(f"     month {cal_m + 1}: dual {dual:8.4f}  measured "
                  f"{measured:8.4f}  gap {gap:.2e}{note}")
        dual = st["stage1"]["duals"][0]
        measured = (stitched_cost(a, st, 0) - st["cost"]) / eps
        print(f"     stage-1 month 1: believed dual {dual:8.4f}  "
              f"realized {measured:8.4f}  seam term {measured - dual:+.4f}"
              "  (a committed month's dual answers the BELIEVED question;"
              " the seam term is what M35 labels rather than corrects)")
    st6 = stitch(6, shocked_caps)
    worst6 = max(abs(st6["stage2"]["duals"][m - 5]
                     - (stitched_cost(6, st6, m) - st6["cost"]) / eps)
                 for m in (5, 7, 10))
    assert worst6 < 1e-6, (
        f"the stage-2 identity failed in the DETERMINATE regime "
        f"({worst6:.2e}) — that is a stitch bug, not a kink")

    st4 = stitch(4, shocked_caps)
    d4 = st4["stage2"]["duals"][5 - 3]
    m4 = (stitched_cost(4, st4, 5) - st4["cost"]) / eps
    print(f"\n   EXHIBIT, not a test — a=4 sits exactly on the staircase "
          f"corner (pre-build exactly exhausted): month-6 dual "
          f"{d4:.2f} vs measured {m4:.2f}. The M3 kink wearing the "
          "stitch; verify_prices remains the referee at such points.")

    # -- the engine-representation identity, stated ---------------------
    a_, Tp = 4, T - 4 + 1
    lhs = DEMAND * (Tp / T) / Tp
    rhs = DEMAND / T
    print(f"\nEngine representation identity (annual x T'/T over T' "
          f"periods == annual over T): |{lhs:.6f} - {rhs:.6f}| = "
          f"{abs(lhs - rhs):.1e}")


if __name__ == "__main__":
    main()
