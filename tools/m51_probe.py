"""M51: the probe — the obligation on trial, BEFORE the engine.

The Phase 11 mechanism is a BOUND: a sourced days-of-cover obligation
raises a store's floor in every month (composing with existing floors
by max). This probe builds that bound BY HAND on the SAME toy Phases
7, 8 and 10 probed (M34's twelve-month silo world, imported constants,
one extended solver that is cross-checked against M34's own to 0), and
measures every identity the kickoff promises, so M52 builds a validated
design rather than a plausible one.

The toy, unchanged: C consumes 120/yr flat; a harvest producer
(Sep–Nov, cost 5) and an import channel (cost 8) supply it; a CYCLE
silo (open 40, cap 130, carry 24/t-yr, floor ZERO all year, year-end
closing bound 40) that the fearless plan drains first-chance — exactly
the shape of japan's and korea's LNG tanks in the real dataset, which
is why the whole phase rests on section B.

What is measured, in order:

  A. the extended solver IS M34's (cross-check to 0.00e+00), and an
     obligation floor binds exactly where placed
  B. THE MECHANISM THE PHASE RESTS ON: a cycle store with an
     obligation floor STOPS draining first-chance
  C. the reductions: absent ≡ base bit-exact; obligation weaker than
     an existing floor changes nothing; obligation equal to a floor
     store's opening changes nothing; a vacuous (zero-level)
     obligation changes nothing
  D. `authorize_drawdown` lowers an obligation floor exactly as it
     lowers a curated one, `from` month biting
  E. THE SHADOW PRICE OF THE MANDATE: the lower-bound dual on the
     store column, established against perturb-and-resolve (relax the
     floor one month by eps; the bill falls by dual x eps) — M54(e)
     and the M55 panel will quote this number, so it must be proven to
     BE the thing it claims
  F. the M17 price identity survives (demand-perturbation duals
     unchanged in kind — the obligation adds bounds, not rows)
  G. two bounds on one column: a cycle store's LAST month, where the
     year-end closing bound and the obligation floor compose by max —
     measured both ways round

Run:  python tools/m51_probe.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.m34_probe import (CARRY, DEMAND, HARVEST, IMPORT_CAP,       # noqa
                             IMPORT_COST, PENALTY, PROD_COST, PRODCAP,
                             SILO_CAP, SILO_OPEN, T, solve_months)

BASE_CAPS = [IMPORT_CAP] * T


def solve_ob(months, opening, closing_floor, import_cap_by_month,
             floor_by_month=None, demand_bump=None):
    """M34's `solve_months`, extended with the ONE thing the phase
    needs back: the LOWER-bound duals on the store columns (the shadow
    price of whatever floor binds there). Columns per month: P, I, SH,
    S — identical layout, identical costs; section A proves the twin
    reproduces the original to the last bit before anything leans on
    it."""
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
        if floor_by_month is not None:
            lo = floor_by_month[m]
        if i == n - 1:
            lo = max(lo, closing_floor)      # the composition, by max
        bounds[iS(i)] = (lo, SILO_CAP)

    res = linprog(c, A_eq=A, b_eq=b, bounds=bounds, method="highs")
    assert res.status == 0, f"toy LP failed: {res.message}"
    return {
        "cost": float(res.fun),
        "stock": [float(res.x[iS(i)]) for i in range(n)],
        "short": [float(res.x[iSH(i)]) for i in range(n)],
        "duals": [float(d) for d in res.eqlin.marginals],
        "floor_duals": [float(res.lower.marginals[iS(i)])
                        for i in range(n)],
    }


def full_ob(caps=BASE_CAPS, floors=None, **kw):
    return solve_ob(list(range(T)), SILO_OPEN, SILO_OPEN, caps,
                    floor_by_month=floors, **kw)


def main():
    print("M51 probe — the obligation on trial (hand LPs, HiGHS)")
    print("=" * 72)

    # -- A: the twin IS M34's, and a floor binds where placed ----------
    base34 = solve_months(list(range(T)), SILO_OPEN, SILO_OPEN, BASE_CAPS)
    base = full_ob()
    ga = abs(base["cost"] - base34["cost"])
    gs = max(abs(a - b) for a, b in zip(base["stock"], base34["stock"]))
    print(f"\nA. the extended solver vs M34's: |cost gap| {ga:.2e}, "
          f"worst stock gap {gs:.2e}")
    assert ga == 0.0 and gs == 0.0, "the twin is not the original"
    OB = 15.0
    ob = full_ob(floors=[OB] * T)
    print(f"   obligation floor {OB:.0f}: min stock over the year "
          f"{min(ob['stock']):.3f} (must be >= {OB:.0f})")
    assert min(ob["stock"]) >= OB - 1e-9

    # -- B: THE MECHANISM ----------------------------------------------
    print("\nB. THE MECHANISM THE PHASE RESTS ON — a cycle store with an "
          "obligation\n   floor stops draining first-chance:")
    print("   unobligated: " + " ".join(f"{v:5.1f}" for v in base["stock"]))
    print(f"   floor {OB:4.0f}  : "
          + " ".join(f"{v:5.1f}" for v in ob["stock"]))
    print(f"   the cost of the mandate: {ob['cost'] - base['cost']:8.3f} "
          f"(the bill's rise; unobligated {base['cost']:.1f})")
    assert min(base["stock"]) < 1e-6, "the toy stopped draining unaided"
    assert ob["cost"] >= base["cost"] - 1e-9

    # -- C: the reductions ---------------------------------------------
    print("\nC. the reductions:")
    r_abs = full_ob(floors=None)
    print(f"   absent == base: {abs(r_abs['cost'] - base['cost']):.2e}, "
          f"stock path identical: {r_abs['stock'] == base['stock']}")
    assert r_abs["stock"] == base["stock"]
    # weaker than an existing floor: floor-store toy (floor = opening
    # every month), obligation below it
    floor_store = full_ob(floors=[SILO_OPEN] * T)
    weaker = full_ob(floors=[max(SILO_OPEN, 10.0)] * T)  # 10 < 40 -> 40
    print(f"   obligation 10 on a floor-40 store: cost gap "
          f"{abs(weaker['cost'] - floor_store['cost']):.2e} (max "
          "composition, weaker term idle)")
    assert weaker["stock"] == floor_store["stock"]
    # equal to a floor store's opening
    equal = full_ob(floors=[SILO_OPEN] * T)
    print(f"   obligation == the floor store's opening: cost gap "
          f"{abs(equal['cost'] - floor_store['cost']):.2e}")
    assert equal["stock"] == floor_store["stock"]
    # vacuous (level 0 — the net-exporter case wears this shape)
    vac = full_ob(floors=[0.0] * T)
    print(f"   vacuous (level 0): cost gap "
          f"{abs(vac['cost'] - base['cost']):.2e}")
    assert vac["stock"] == base["stock"]

    # -- D: authorize_drawdown lowers an obligation floor --------------
    print("\nD. an authorisation lowers an obligation floor, `from` "
          "month biting:")
    AUTH, FROM = 10.0, 7                     # 10 Mt authorised from month 7
    floors = [OB if m < FROM - 1 else OB - AUTH for m in range(T)]
    # squeeze the imports mid-year so drawing genuinely pays
    caps = [IMPORT_CAP * 0.4 if 5 <= m <= 8 else IMPORT_CAP
            for m in range(T)]
    tight = full_ob(caps=caps, floors=[OB] * T)
    auth = full_ob(caps=caps, floors=floors)
    print("   obligated:  " + " ".join(f"{v:5.1f}" for v in tight["stock"]))
    print("   authorised: " + " ".join(f"{v:5.1f}" for v in auth["stock"]))
    below = [i + 1 for i, v in enumerate(auth["stock"]) if v < OB - 1e-9]
    print(f"   months below the obligation floor: {below} (must all be "
          f">= {FROM})")
    assert all(m >= FROM for m in below)
    assert auth["cost"] <= tight["cost"] + 1e-9, \
        "an authorisation is a relaxation and cannot cost"

    # -- E: THE SHADOW PRICE OF THE MANDATE ----------------------------
    # THE ATTRIBUTION RULE, and this probe's first cut got it wrong and
    # was refused by its own assertion: the LP's lower-bound dual prices
    # WHICHEVER BOUND GOVERNS THE COLUMN — a store column's floor is
    # max(obligation, curated floor, year-end closing bound), and the
    # dual belongs to the max's winning term. The mandate's shadow
    # price is that dual ONLY where the obligation is the strictly
    # governing term; where another bound governs (December here, whose
    # closing bound 40 beats the obligation 15), the same dual is THAT
    # bound's price and the mandate's is ZERO — relaxing the mandate
    # there changes nothing, and the measurement below proves it.
    print("\nE. THE SHADOW PRICE — attribution first, then the dual vs "
          "perturb-and-resolve:")
    print("   (relax the OBLIGATION by eps in ONE month; the bill falls "
          "by the mandate's")
    print("   shadow price x eps — which is the column dual only where "
          "the mandate governs)")
    eps = 1e-3
    ob_t = full_ob(caps=caps, floors=[OB] * T)
    worst, n_gov, n_other = 0.0, 0, 0
    for m in range(T):
        col_dual = ob_t["floor_duals"][m]
        governing = OB > (SILO_OPEN if m == T - 1 else 0.0) + 1e-12
        mandate_dual = col_dual if governing else 0.0
        floors_relaxed = [OB] * T
        floors_relaxed[m] = OB - eps
        relaxed = full_ob(caps=caps, floors=floors_relaxed)
        measured = (ob_t["cost"] - relaxed["cost"]) / eps
        gap = abs(mandate_dual - measured)
        binding = abs(ob_t["stock"][m] - OB) < 1e-9
        n_gov += governing and binding
        if not governing and abs(col_dual) > 1e-9:
            n_other += 1
            print(f"     month {m + 1:2d}: column dual {col_dual:7.3f} "
                  f"belongs to the CLOSING BOUND, mandate's price 0 — "
                  f"measured {measured:.4f}")
        elif m in (0, 3, 6, 8) or gap > 1e-6:
            flag = "BINDS" if binding else "slack"
            print(f"     month {m + 1:2d} [{flag}]: mandate dual "
                  f"{mandate_dual:8.4f}   measured {measured:8.4f}   "
                  f"gap {gap:.2e}")
        worst = max(worst, gap)
    print(f"   worst |mandate dual - measured| over all 12 months: "
          f"{worst:.2e}  ({n_gov} months mandate-governed-and-binding, "
          f"{n_other} governed by another bound)")
    assert worst < 1e-6, (
        "the attributed dual is NOT the shadow price of the mandate — "
        "M54(e) and the M55 panel must not quote it")
    assert n_gov >= 3, "the regime never bound — the probe proves nothing"
    assert n_other >= 1, (
        "the attribution case never arose — the December composition "
        "must be exercised")

    # -- F: the M17 price identity survives ----------------------------
    print("\nF. the price identity survives (the obligation adds bounds, "
          "not rows):")
    eps2 = 1e-4
    worst_f = 0.0
    for m in (1, 6, 10):
        bumped = full_ob(caps=caps, floors=[OB] * T,
                         demand_bump=(m, eps2))
        measured = (bumped["cost"] - ob_t["cost"]) / eps2
        dual = ob_t["duals"][m]
        gap = abs(dual - measured)
        worst_f = max(worst_f, gap)
        print(f"     month {m + 1:2d}: balance dual {dual:8.4f}   "
              f"demand-perturbed {measured:8.4f}   gap {gap:.2e}")
    print(f"   worst gap {worst_f:.2e} (interior regimes; kinks remain "
          "kinks and verify_prices remains the referee)")
    assert worst_f < 1e-6

    # -- G: two bounds on one column -----------------------------------
    print("\nG. two bounds, one column — the cycle store's LAST month:")
    weak_ob = full_ob(floors=[15.0] * T)      # closing bound 40 governs
    strong_ob = full_ob(floors=[50.0] * T)    # obligation 50 governs
    print(f"   obligation 15 vs closing bound 40: December closes at "
          f"{weak_ob['stock'][-1]:.1f} (the closing bound governs)")
    print(f"   obligation 50 vs closing bound 40: December closes at "
          f"{strong_ob['stock'][-1]:.1f} (the obligation governs)")
    assert weak_ob["stock"][-1] >= 40.0 - 1e-9
    assert strong_ob["stock"][-1] >= 50.0 - 1e-9

    print("\n" + "=" * 72)
    print("every identity measured; findings to BUILDLOG.md and "
          "DATA_NOTES.md")


if __name__ == "__main__":
    main()
