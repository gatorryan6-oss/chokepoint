"""M29: the probe — the boundary rule on trial, BEFORE the mechanism.

The M23 method, same question, new world. Everything here is a hand-built
LP against the scipy actually installed (1.18.1); the engine is not
imported for any probe case, because the probe is what earns the right to
touch the engine. Run:

    python tools/m29_probe.py

The toy: one node, one commodity ("grain"), T=12 months. Annual demand
120 (10 a month, or profiled), annual production capacity 120 that can be
CONCENTRATED into harvest months by a profile, production cost 5/t,
shortage penalty 1000/t (or tranches), carry cost 24/t-yr = 2/t-month,
stores with an opening level and one of the boundary rules on trial:

  floor  — level >= opening in EVERY month (M23's rule, today's engine),
           relaxed by an authorization from month `f` on
  cycle  — level >= opening in month 12 ONLY (closing >= opening, the
           original Phase 5 spec rule, the periodic boundary surrogate)

The formulation mirrors the engine's shape where it matters (demand on
the balance row RHS AND as tranche shortage bounds — the M3.5/M17 double
appearance; stores linking month t-1 to t with retain; annual figures
divided by T and multiplied by the month's weight), and drops what the
boundary question does not need (multi-node transport, chokepoints).

Cases A–J print a measured table. The decision this table feeds is the
human's, at the mid-phase STOP the Phase 6 kickoff mandates.
"""
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

T = 12
PROD_COST = 5.0
PENALTY = 1000.0
CARRY = 24.0          # per tonne-YEAR; /T per month held
DEMAND = 120.0        # annual
PRODCAP = 120.0       # annual
FLAT = [1.0] * T
# harvest: everything arrives Sep–Nov (months 9,10,11), weights mean 1
HARVEST = [0.0] * 8 + [4.0, 4.0, 4.0, 0.0]


def solve_toy(wp=None, wd=None, stores=(), tranches=None, demand=DEMAND,
              prodcap=PRODCAP, retain_year=1.0, import_cap=0.0,
              import_cost=8.0, prod_cost_by_month=None):
    """Build and solve the toy LP.

    stores: list of dicts {open, cap, rule: 'floor'|'cycle',
                           auth: (volume, from_month) or None}
    tranches: list of (share, value), descending values; None means one
              tranche at the penalty.
    import_cap/import_cost: a second, UNPROFILED supply channel — the
    toy's stand-in for the rest of the world's lanes. Without it a
    single-node cycle store prices its margins on ties (an opening
    surplus is trapped: the closing bound forbids shedding it and
    demand is its only sink), which is toy-shaped degeneracy the real
    multi-node world does not have.
    Returns dict with cost, duals, tranche upper duals, stock paths,
    shortages, production.
    """
    wp = wp or FLAT
    wd = wd or FLAT
    tranches = tranches or [(1.0, PENALTY)]
    retain = retain_year ** (1.0 / T)
    K, J = len(tranches), len(stores)
    # columns: P_t (T) | I_t (T) | SH_{t,k} (T*K) | S_{t,j} (T*J)
    nP, nI, nSH, nS = T, T, T * K, T * J
    n = nP + nI + nSH + nS
    iP = lambda t: t
    iI = lambda t: nP + t
    iSH = lambda t, k: nP + nI + t * K + k
    iS = lambda t, j: nP + nI + nSH + t * J + j

    pc = prod_cost_by_month or [PROD_COST] * T
    c = np.zeros(n)
    for t in range(T):
        c[iP(t)] = pc[t]
        c[iI(t)] = import_cost
        for k, (_, val) in enumerate(tranches):
            c[iSH(t, k)] = val
        for j in range(J):
            c[iS(t, j)] = CARRY / T

    A = np.zeros((T, n))
    b = np.zeros(T)
    for t in range(T):
        A[t, iP(t)] = 1.0
        A[t, iI(t)] = 1.0
        for k in range(K):
            A[t, iSH(t, k)] = 1.0
        for j in range(J):
            A[t, iS(t, j)] = -1.0
            if t > 0:
                A[t, iS(t - 1, j)] = retain
        b[t] = demand * wd[t] / T
        for j, st in enumerate(stores):
            if t == 0:
                b[t] -= retain * st["open"]  # opening level is a constant

    bounds = [None] * n
    for t in range(T):
        bounds[iP(t)] = (0.0, prodcap * wp[t] / T)
        bounds[iI(t)] = (0.0, import_cap / T)
        for k, (share, _) in enumerate(tranches):
            bounds[iSH(t, k)] = (0.0, share * demand * wd[t] / T)
        for j, st in enumerate(stores):
            auth = st.get("auth")
            relax = auth[0] if (auth and t + 1 >= auth[1]) else 0.0
            if st["rule"] == "floor":
                lo = max(st["open"] - relax, 0.0)
            elif st["rule"] == "cycle":
                lo = st["open"] if t == T - 1 else 0.0
            else:
                raise ValueError(st["rule"])
            bounds[iS(t, j)] = (lo, st["cap"])

    res = linprog(c, A_eq=A, b_eq=b, bounds=bounds, method="highs")
    out = {"status": res.status, "cost": res.fun if res.status == 0 else None}
    if res.status != 0:
        return out
    out["duals"] = res.eqlin.marginals.copy()
    out["ub_duals"] = res.upper.marginals.copy()
    out["lb_duals"] = res.lower.marginals.copy()
    out["stock"] = [[res.x[iS(t, j)] for t in range(T)] for j in range(J)]
    out["short"] = [sum(res.x[iSH(t, k)] for k in range(K)) for t in range(T)]
    out["prod"] = [res.x[iP(t)] for t in range(T)]
    # per-month price (M17 identity): dual + sum_k share_k * ub_dual(SH_{t,k})
    out["price"] = [
        res.eqlin.marginals[t]
        + sum(sh * res.upper.marginals[iSH(t, k)]
              for k, (sh, _) in enumerate(tranches))
        for t in range(T)
    ]
    out["_meta"] = dict(wd=wd, tranches=tranches, demand=demand)
    return out


def annual_price(sol):
    """The claimed identity: profile-WEIGHTED mean of monthly prices."""
    wd = sol["_meta"]["wd"]
    return sum(wd[t] / T * sol["price"][t] for t in range(T))


def measured_annual_price(eps=1e-5, **kw):
    """Perturb-and-resolve referee: scale ANNUAL demand, tranche bounds
    riding pro-rata (exactly what the engine's scale_demand does)."""
    base = solve_toy(**kw)
    d = kw.get("demand", DEMAND)
    up = solve_toy(**{**kw, "demand": d * (1 + eps)})
    return (up["cost"] - base["cost"]) / (d * eps)


def fmt(v, w=8, p=2):
    return " ".join(f"{x:{w}.{p}f}" for x in v)


def main():
    print("M29 probe — the boundary rule on trial (scipy linprog, HiGHS)")
    print("=" * 72)

    # -- A/B: the FLAT world, both rules — M23's table re-measured -----
    # Production needs SLACK (cap 240 vs demand 120): with cap == demand
    # a drained tonne can never be re-produced, so the end-dump is
    # infeasible BY ACCIDENT and the toy proves nothing. (Measured: at
    # cap 120 the cycle store sits flat — feasibility, not honesty.)
    static_bill = DEMAND * PROD_COST  # 600, the no-store flat-world bill
    A_ = solve_toy(prodcap=240,
                   stores=[{"open": 30, "cap": 40, "rule": "cycle"}])
    B_ = solve_toy(prodcap=240,
                   stores=[{"open": 30, "cap": 40, "rule": "floor"}])
    print("\nA. FLAT world (production slack 2x), cycle store "
          "(open 30, cap 40):")
    print(f"   stock path {fmt(A_['stock'][0], 6, 1)}")
    print(f"   bill {A_['cost']:.2f} vs floor-rule bill {B_['cost']:.2f} "
          f"(= static {static_bill:.2f} + full-year carry on 30 = "
          f"{static_bill + 30 * CARRY:.2f})")
    print("B. FLAT world, floor store: stock path "
          f"{fmt(B_['stock'][0], 6, 1)}")

    # -- C: harvest world, floor rule — can the floor do the job? ------
    C_ = solve_toy(wp=HARVEST,
                   stores=[{"open": 80, "cap": 90, "rule": "floor"}])
    print("\nC. HARVEST world (all production Sep–Nov), FLOOR store "
          "(open 80, cap 90):")
    print(f"   monthly shortage {fmt(C_['short'], 6, 1)}")
    print(f"   total unmet {sum(C_['short']):.1f} of {DEMAND:.0f}  "
          f"bill {C_['cost']:.2f}")

    # -- D: harvest world, cycle rule, aligned origin ------------------
    D_ = solve_toy(wp=HARVEST,
                   stores=[{"open": 80, "cap": 90, "rule": "cycle"}])
    print("\nD. HARVEST world, CYCLE store, origin aligned (open 80 = "
          "what Jan–Aug needs):")
    print(f"   stock path {fmt(D_['stock'][0], 6, 1)}")
    print(f"   monthly shortage {fmt(D_['short'], 6, 1)}")
    print(f"   closing - opening = {D_['stock'][0][-1] - 80:.6f}  "
          f"bill {D_['cost']:.2f}")
    spread_gaps = []
    for t in range(T - 1):
        lvl, nxt = D_["stock"][0][t], D_["stock"][0][t + 1]
        if 1e-6 < lvl < 90 - 1e-6 and 1e-6 < nxt < 90 - 1e-6:
            spread_gaps.append(
                abs(D_["duals"][t + 1] - D_["duals"][t] - CARRY / T))
    print(f"   forward-spread identity |dual(t+1)-dual(t)-carry/T| in "
          f"interior months: worst {max(spread_gaps):.2e} "
          f"({len(spread_gaps)} months checked)")

    # -- E: the alignment trap, measured -------------------------------
    E_ = solve_toy(wp=HARVEST,
                   stores=[{"open": 10, "cap": 90, "rule": "cycle"}])
    print("\nE. Same world, opening MISALIGNED (open 10 — an "
          "August-trough reading used at a January origin):")
    print(f"   total unmet {sum(E_['short']):.1f}  monthly shortage "
          f"{fmt(E_['short'], 6, 1)}")

    # -- F: the per-store split + authorization ------------------------
    F0 = solve_toy(wp=HARVEST, stores=[
        {"open": 20, "cap": 20, "rule": "floor"},
        {"open": 60, "cap": 90, "rule": "cycle"}])
    F1 = solve_toy(wp=HARVEST, stores=[
        {"open": 20, "cap": 20, "rule": "floor", "auth": (20, 3)},
        {"open": 60, "cap": 90, "rule": "cycle"}])
    print("\nF. SPLIT: strategic floor store (open=cap 20) + working "
          "cycle store (open 60, cap 90), working stock 20 SHORT of "
          "what Jan–Aug needs:")
    print(f"   no authorization: unmet {sum(F0['short']):.1f}, strategic "
          f"path {fmt(F0['stock'][0], 5, 1)}")
    print(f"   authorize_drawdown 20 from month 3: unmet "
          f"{sum(F1['short']):.1f}, strategic path "
          f"{fmt(F1['stock'][0], 5, 1)}")
    print(f"   working path under authorization "
          f"{fmt(F1['stock'][1], 5, 1)}")

    # -- H: the annual price identity, five regimes --------------------
    print("\nH. Annual price = profile-WEIGHTED mean of monthly prices, "
          "vs perturb-and-resolve (and vs the PLAIN mean):")
    # Determinate regimes need slack in BOTH dimensions. Production
    # slack: a month whose supply is exactly exhausted at zero shortage
    # is the M3 kink (the dual is a range), and the real dataset has
    # surplus production everywhere (M9.5). STOCK slack: an opening
    # level exactly equal to the lean-season need parks the store at
    # exactly-empty-with-zero-shortage in August — the same kink
    # wearing a tank (first measured HERE: opening 80 = the 8x10 lean
    # demand gave claimed -0.5 vs measured 664). One deliberate kink
    # regime stays, labelled, to show what a kink does and why
    # verify_prices remains the referee.
    regimes = {
        "flat world, floor store (M23 reduction)": dict(
            prodcap=180,
            stores=[{"open": 30, "cap": 40, "rule": "floor"}]),
        "harvest world, cycle store, imports at 8": dict(
            wp=HARVEST, prodcap=180, import_cap=240,
            stores=[{"open": 90, "cap": 120, "rule": "cycle"}]),
        "harvest world, floor store, months SHORT": dict(
            wp=HARVEST, prodcap=180,
            stores=[{"open": 90, "cap": 130, "rule": "floor"}]),
        "profiled DEMAND (winter 2x), month-varying costs": dict(
            wd=[1.5] * 3 + [0.5] * 6 + [1.5] * 3, prodcap=240,
            prod_cost_by_month=[5 + 0.05 * t * t for t in range(T)]),
        "tranched (0.3@800, 0.7@300), interior shortage": dict(
            wp=HARVEST, prodcap=80.0,
            tranches=[(0.3, 800.0), (0.7, 300.0)],
            stores=[{"open": 90, "cap": 120, "rule": "cycle"}]),
    }
    worst = 0.0
    for name, kw in regimes.items():
        sol = solve_toy(**kw)
        claimed = annual_price(sol)
        plain = sum(sol["price"]) / T
        measured = measured_annual_price(**kw)
        gap = abs(claimed - measured)
        worst = max(worst, gap)
        flag = "" if abs(plain - claimed) < 1e-9 else \
            f"  (plain mean {plain:9.4f} — WRONG here)"
        print(f"   {name:<46} claimed {claimed:9.4f} "
              f"measured {measured:9.4f} gap {gap:.2e}{flag}")
    print(f"   worst identity gap across DETERMINATE regimes: {worst:.2e}")

    # the deliberate kink, labelled: production cap == demand, so a
    # month sits exactly at exhausted supply with zero shortage
    kink = dict(wp=HARVEST,
                stores=[{"open": 80, "cap": 90, "rule": "floor"}])
    sol = solve_toy(**kink)
    print(f"   KINK regime (cap == demand, December margin capped): "
          f"claimed {annual_price(sol):9.4f} measured "
          f"{measured_annual_price(**kink):9.4f} — the gap is the M3 "
          f"kink wearing a month; base duals are a RANGE there and "
          f"verify_prices stays the referee.")

    # -- I: boil-off in a cycling year ---------------------------------
    I_ = solve_toy(wp=HARVEST, retain_year=0.98,
                   stores=[{"open": 80, "cap": 95, "rule": "cycle"}])
    retain = 0.98 ** (1 / T)
    gaps = []
    for t in range(T - 1):
        lvl, nxt = I_["stock"][0][t], I_["stock"][0][t + 1]
        if 1e-6 < lvl < 95 - 1e-6 and 1e-6 < nxt < 95 - 1e-6:
            gaps.append(abs(I_["duals"][t + 1]
                            - (I_["duals"][t] + CARRY / T) / retain))
    print(f"\nI. 2%/yr boil-off, cycle store: spread identity "
          f"dual(t+1)=(dual(t)+carry/T)/retain, worst gap "
          f"{max(gaps):.2e} ({len(gaps)} interior months)")

    # -- J: solve cost at real dimensions ------------------------------
    from engine.world import load
    from engine.solver import solve as engine_solve
    w = load("data/world.json")
    t0 = time.perf_counter()
    engine_solve(w)
    dt = time.perf_counter() - t0
    print(f"\nJ. Real dataset, T=12, TODAY'S engine: {dt*1000:.0f} ms "
          f"(bar 3.0 s). Profiles change bounds and RHS only — zero new "
          f"columns or rows — so M30 is expected to re-measure this "
          f"unchanged.")


if __name__ == "__main__":
    main()
