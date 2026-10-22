"""M48: the rolling backtest — the implied HAZARD behind the winter tanks.

M40 asked what one-shot fear prices the world's LNG tanks and answered
p ~ 0.103 — but it also recorded the gap that answer leaves open: a
one-shot fear is SPENT the moment its branch resolves quiet, and the
null branch dumps its stock ([0,0,0,0]) where reality rolls its fear
forward month after month and holds 4.7-4.9 Mt through January-March.
"The observed MARCH level needs next month's fear", M40 wrote. This
instrument runs that extraction: find the constant per-month HAZARD at
which a world that re-decides every month holds the observed winter
stock, and score it on LEVEL and on SHAPE.

THE TARGET, with M40's concession carried on its face. The observed
series is JAPAN's (JODI); no sourced world-total series exists. japan's
own tanks stay empty at any fear, so the target is the world's total
LNG in store scored against the japan-observed quantity, the LOCATION
conceded and the QUANTITY kept. National stockpiles remain deferred.

WHY THE CONCESSION IS CHEAPER THAN IT LOOKED (M61). This file used to
say the location was conceded because a world planner insures
COLLECTIVELY at whichever tank is cheapest. M60 withdrew that: forcing
japan to hold the observed level costs EXACTLY 0.0, and the world's
seam total is identical whichever tanks hold it. So conceding the
location concedes NOTHING measurable — the quantity was always the only
thing the planner chose. The hazard extracted below is unaffected for
that reason, not by luck.

THE FEARED EVENT, from frozen vocabulary: `hormuz_2026_timed` exactly
as shipped, re-based by the roll so that at every month the world
dreads it beginning NEXT month. The truth, where a truth is asked for,
is the same scenario arriving at its own month 3.

Sections:
 (a) the h -> holdings-path curve, the implied hazard (bisected; a
     number extracted at a cliff is an interval, not a point), its
     steepness, and the quiet-year bill's response to h — MEASURED,
     never pinned, because no feasibility argument delivers it
 (b) the M32/M40 divergence RE-SCORED at the implied hazard: level AND
     shape through all three reading months, against M40's one-shot
     dump; and the holding THRESHOLD against its arithmetic prediction
     (one month's cryo rent over the switchable tranche value ~ 0.057,
     where M40's two-month version gave 0.114)
 (c) the ROLLED INSURANCE ACCOUNTING: what renewing the fear all year
     costs month by month in a quiet year, and what it buys when the
     truth actually arrives (cross-checked against the foresight and
     surprise cells — not the headline)
 (d) THE FEAR IN THE PRICES: M23's carry identity holds along a store's
     interior drain and FAILS where fear holds a store flat, so the
     residual IS the fear premium per tonne — the convenience-yield
     analogue, read off duals the solves already computed
 (e) sensitivity (LNG carry +/-20%, event throttle +/-20%, window +/-1)
     and what rolling does NOT fix

Instrumentation, never scenario vocabulary.
Run:  python tools/m48_rolling.py
"""
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock                                  # noqa: E402
from engine.solver import solve                           # noqa: E402
from engine.world import load                             # noqa: E402

OUT = ROOT / "snapshots" / "rolling_scorecard.json"
READING = (1, 2, 3)                 # Jan/Feb/Mar, 2026-01 origin
OBSERVED = {1: 4.694, 2: 4.803, 3: 4.894}          # JODI japan, Mt
TARGET = sum(OBSERVED.values()) / len(OBSERVED)
GRID = [0.0, 0.02, 0.05, 0.06, 0.07, 0.08, 0.10, 0.20]
# one month's cryo rent over the switchable tranche value: the rolling
# twin of M40's two-month 34.51/303.01 = 0.114
LNG_CARRY_PER_YEAR = 207.06
SWITCHABLE_VALUE = 303.01
PREDICTED = (LNG_CARRY_PER_YEAR / 12.0) / SWITCHABLE_VALUE


def lng_in_store(sol, month):
    return sum(r["closing"] for r in sol.stock_levels
               if r["month"] == month and r["commodity"] == "lng")


def lng_path(sol, T=12):
    return [round(lng_in_store(sol, m), 3) for m in range(1, T + 1)]


def reading_mean(sol):
    return sum(lng_in_store(sol, m) for m in READING) / len(READING)


def scale_lng_carry(world, factor):
    w = copy.deepcopy(world)
    for n in w.nodes:
        for st in (n.stores or {}).get("lng", []):
            st.carry_cost *= factor
    return w


def scale_throttle(scn, factor):
    s = copy.deepcopy(scn)
    for m in s["modifications"]:
        if m.get("op") == "scale_capacity":
            m["factor"] = m["factor"] * factor
    return s


def shift_window(scn, months):
    s = copy.deepcopy(scn)
    for m in s["modifications"]:
        if "periods" in m:
            m["periods"] = [m["periods"][0], m["periods"][1] + months]
    return s


def extract(world, feared, target, grid, steps, log=print):
    """(curve, lo, hi): the h -> winter-holdings curve, then a bisection
    of the bracket that contains `target`. Reported as an INTERVAL,
    because a number extracted off a cliff is a cliff."""
    curve = []
    for h in grid:
        t0 = time.perf_counter()
        sol = shock.solve_rolling(world, feared, h)
        curve.append({"hazard": h, "winter_mean_mt": round(reading_mean(sol), 4),
                      "lng_path": lng_path(sol),
                      "cost": round(sol.total_cost, 4),
                      "unmet_mt": round(sum(x["volume"]
                                            for x in sol.shortages), 4)})
        log(f"   h={h:6.4f}  winter mean {curve[-1]['winter_mean_mt']:8.3f} "
            f" cost {curve[-1]['cost']:11.1f}  ({time.perf_counter()-t0:.0f}s)")
    lo = hi = None
    for a, b in zip(curve, curve[1:]):
        if a["winter_mean_mt"] < target <= b["winter_mean_mt"]:
            lo, hi = a["hazard"], b["hazard"]
            break
    if lo is None:
        return curve, None, None
    for _ in range(steps):
        mid = (lo + hi) / 2
        got = reading_mean(shock.solve_rolling(world, feared, mid))
        log(f"     bisect h={mid:.6f} -> {got:8.3f}")
        if got >= target:
            hi = mid
        else:
            lo = mid
    return curve, lo, hi


def carry_residuals(sol, world, commodity="lng"):
    """M23's forward spread, walked along every store's monthly path.

    Along a STRICTLY INTERIOR drain the identity says consecutive duals
    differ by exactly the carry. Where a store is held FLAT the store is
    at a BOUND, the identity does not apply, and its residual is what
    the dread is worth per tonne (M46 measured both on the toy).

    AMENDED AT M58: a store sitting flat AT ITS MANDATED FLOOR is held
    by STATUTE, not by dread, and counting it as a fear-held plateau
    attributes to fear what M54 showed belongs to law. This classifier
    was written at M48, before obligations existed, and the Phase 12
    re-run is the first time it has seen one — korea's 9-day gas floor
    put ten store-months of plateau into the FEARLESS baseline, which
    is a contradiction in terms and was caught by the test that says
    so. Mandate-held months are now classified apart. It is the M51
    attribution rule (whose bound owns which dual) applied to the
    plateau classifier.
    """
    carry, floor, cap = {}, {}, {}
    for n in world.nodes:
        for st in (n.stores or {}).get(commodity, []):
            carry[(n.id, st.label)] = st.carry_cost / 12.0
            floor[(n.id, st.label)] = (st.obligation_level or 0.0)
            cap[(n.id, st.label)] = st.capacity
    price = {}
    for r in sol.period_prices:
        if r["commodity"] == commodity:
            price[(r["node"], r["month"])] = r["dual"]
    lvl = {}
    for r in sol.stock_levels:
        if r["commodity"] == commodity:
            lvl[(r["node"], r["store"], r["month"])] = (r["opening"],
                                                        r["closing"])
    # AMENDED AT M70.5, the same correction one bound further: a store
    # sitting flat AT ITS CAPACITY is held by PHYSICS (M61's basis
    # vocabulary — there is no room to hold more), not by dread. The
    # cycle world put six such store-months into the FEARLESS baseline
    # (argentina's 0.0525 Mt tank full through autumn, brazil's and
    # europe_med's full for a month at the top of their seasonal
    # build), and the test that says a fearless plateau is a
    # contradiction in terms fired — correctly: the classifier was
    # wrong, not the world. Capacity-held months are now classified
    # apart, as mandate-held ones have been since M58.
    drains, plateaus, mandated, full = [], [], [], []
    for (nid, label), cpm in sorted(carry.items()):
        for m in range(1, 12):
            a, b = lvl.get((nid, label, m)), lvl.get((nid, label, m + 1))
            p0, p1 = price.get((nid, m)), price.get((nid, m + 1))
            if a is None or b is None or p0 is None or p1 is None:
                continue
            opening, closing = a
            resid = p1 - p0 - cpm
            interior = 1e-6 < closing < opening - 1e-6
            flat = opening > 1e-6 and abs(closing - opening) < 1e-6
            if interior:
                drains.append({"node": nid, "store": label, "month": m,
                               "residual": round(resid, 6)})
            elif flat:
                at_mandate = (floor.get((nid, label), 0.0) > 1e-9
                              and abs(closing - floor[(nid, label)]) < 1e-6)
                at_capacity = abs(closing - cap[(nid, label)]) < 1e-6
                held_by = ("mandate" if at_mandate else
                           "physics" if at_capacity else "fear")
                bucket = (mandated if at_mandate else
                          full if at_capacity else plateaus)
                bucket.append(
                    {"node": nid, "store": label, "month": m,
                     "residual": round(resid, 6),
                     "held_mt": round(closing, 4), "held_by": held_by})
    return drains, plateaus, mandated, full


def main():
    t_start = time.perf_counter()
    world = load(ROOT / "data" / "world.json")
    feared = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_timed.json")
    base = solve(world)
    card = {"target_mt": round(TARGET, 4), "observed_jodi_japan": OBSERVED,
            "reading_months": list(READING),
            "feared_event": feared.get("name"),
            "concession": (
                "the observed series is JAPAN's (JODI); no sourced "
                "world-total series exists, so the LOCATION is conceded "
                "and the QUANTITY kept. National stockpiles stay on the "
                "deferred list. M61: conceding the location concedes "
                "nothing measurable — M60 showed the world's seam total "
                "is identical whichever tanks hold it, and that the "
                "'cheapest tank' explanation M40 gave was a tie-break "
                "rather than an economic result.")}

    print("M48 — the implied HAZARD behind the winter tanks")
    print("=" * 70)
    print(f"target {TARGET:.3f} Mt (JODI japan, Jan-Mar mean); the "
          f"fearless baseline holds {reading_mean(base):.3f}")

    # -- (a) the curve and the implied hazard ---------------------------
    print("\n(a) the h -> winter-holdings curve")
    curve, lo, hi = extract(world, feared, TARGET, GRID, 8)
    card["curve"] = curve
    card["implied_hazard_interval"] = [lo, hi]
    if lo is None:
        print("   TARGET NOT BRACKETED — the extraction failed; see curve")
        card["verdict"] = "FAILED — target not bracketed"
        OUT.write_text(json.dumps(card, indent=2), encoding="utf-8")
        return
    implied = (lo + hi) / 2
    print(f"   IMPLIED HAZARD in [{lo:.6f}, {hi:.6f}]  (midpoint "
          f"{implied:.5f} per month)")
    print(f"   against the ARITHMETIC {PREDICTED:.5f} (one month's cryo "
          f"rent / switchable value): ratio {implied / PREDICTED:.3f} — "
          "M40's\n   two-month twin predicted 0.114 for its one-shot p "
          "and measured 0.103")
    card["arithmetic_prediction"] = round(PREDICTED, 6)
    card["implied_over_predicted"] = round(implied / PREDICTED, 4)
    costs = [row["cost"] for row in curve]
    mono = all(b >= a - 1e-6 for a, b in zip(costs, costs[1:]))
    card["quiet_year_bill_monotone_in_h"] = mono
    print(f"   quiet-year bill monotone in h across the grid: {mono} "
          "(MEASURED, never pinned — §2)")
    steep = [(curve[i]["hazard"], curve[i + 1]["hazard"],
              curve[i + 1]["winter_mean_mt"] - curve[i]["winter_mean_mt"])
             for i in range(len(curve) - 1)]
    card["steepness"] = [{"from": a, "to": b, "d_winter_mt": round(d, 4)}
                         for a, b, d in steep]

    # -- (b) the divergence re-scored -----------------------------------
    print("\n(b) the M32/M40 divergence, re-scored at the implied hazard")
    sol = shock.solve_rolling(world, feared, implied)
    held = {m: round(lng_in_store(sol, m), 3) for m in READING}
    fearless = {m: round(lng_in_store(base, m), 3) for m in READING}
    print("   month   observed   rolled   fearless")
    for m in READING:
        print(f"     {m}      {OBSERVED[m]:7.3f}  {held[m]:7.3f}   "
              f"{fearless[m]:7.3f}")
    shape_ok = all(held[m] > 1e-3 for m in READING)
    print(f"   SHAPE: held through all {len(READING)} reading months: "
          f"{shape_ok}  (M40's one-shot fear dumped to zero once its "
          "branch resolved)")
    card["rescored"] = {"held_mt": held, "fearless_mt": fearless,
                        "observed_mt": OBSERVED,
                        "held_through_all_reading_months": shape_ok,
                        "lng_path": lng_path(sol)}
    # the THRESHOLD — where the first tonne is held — against arithmetic
    t_lo, t_hi = 0.0, GRID[2]
    for _ in range(10):
        mid = (t_lo + t_hi) / 2
        if reading_mean(shock.solve_rolling(world, feared, mid)) > 1e-3:
            t_hi = mid
        else:
            t_lo = mid
    print(f"   the HOLDING THRESHOLD, bisected: h in [{t_lo:.5f}, "
          f"{t_hi:.5f}] — where the FIRST tonne is held, about half the "
          f"hazard\n   that matches the observed LEVEL. Two different "
          "questions, two different numbers.")
    card["threshold_interval"] = [t_lo, t_hi]
    card["threshold_predicted"] = round(PREDICTED, 6)
    card["threshold_note"] = (
        "TWO DIFFERENT NUMBERS, and the arithmetic belongs to the "
        "second. The THRESHOLD is where the first tonne is held; the "
        "IMPLIED HAZARD is where the holding equals the observed level, "
        "and it is the implied hazard that the one-month rent-over-"
        "value arithmetic predicts — exactly as M40's two-month twin "
        "predicted its one-shot p (0.114 against a measured 0.103).")

    # -- (c) the rolled insurance accounting ----------------------------
    print("\n(c) the rolled insurance accounting")
    premium_path = [round(a - b, 4) for a, b in
                    zip(sol.period_costs, base.period_costs)]
    print(f"   quiet-year premium {sol.total_cost - base.total_cost:,.1f} "
          f"({(sol.total_cost / base.total_cost - 1):+.2%}), month by "
          "month:")
    print("     " + " ".join(f"{v:,.0f}" for v in premium_path))
    told_fear = shock.solve_rolling(world, feared, implied, truth=feared,
                                    announced=3)
    told_none = shock.solve_rolling(world, feared, 0.0, truth=feared,
                                    announced=3)
    unmet = lambda s: sum(x["volume"] for x in s.shortages)
    print(f"   when the truth ARRIVES (learned at month 3):")
    print(f"     fearless (== solve_surprise): cost "
          f"{told_none.total_cost:12,.1f}  unmet {unmet(told_none):8.3f} Mt")
    print(f"     rolled at the implied hazard: cost "
          f"{told_fear.total_cost:12,.1f}  unmet {unmet(told_fear):8.3f} Mt")
    print(f"     the dread bought: {unmet(told_none) - unmet(told_fear):.3f}"
          " Mt of demand served that would not have been")
    card["insurance"] = {
        "quiet_year_premium": round(sol.total_cost - base.total_cost, 4),
        "premium_path": premium_path,
        "truth_fearless_cost": round(told_none.total_cost, 4),
        "truth_fearless_unmet_mt": round(unmet(told_none), 4),
        "truth_rolled_cost": round(told_fear.total_cost, 4),
        "truth_rolled_unmet_mt": round(unmet(told_fear), 4),
        "unmet_erased_mt": round(unmet(told_none) - unmet(told_fear), 4),
    }

    # -- (d) the fear in the prices -------------------------------------
    print("\n(d) THE FEAR IN THE PRICES — M23's carry identity, and where "
          "it fails")
    d_roll, p_roll, m_roll, f_roll = carry_residuals(sol, world)
    d_base, p_base, m_base, f_base = carry_residuals(base, world)
    worst_drain = max((abs(r["residual"]) for r in d_roll), default=0.0)
    worst_base = max((abs(r["residual"]) for r in d_base), default=0.0)
    print(f"   along interior drains, worst |resid|: rolled "
          f"{worst_drain:.3e}   fearless {worst_base:.3e}   "
          "(M23's identity, alive)")
    print(f"   fear-held plateaus: rolled {len(p_roll)} store-months, "
          f"fearless {len(p_base)}")
    print(f"   mandate-held plateaus (statute, not dread): rolled "
          f"{len(m_roll)}, fearless {len(m_base)} — M54's 'law is a "
          "floor, not a level', in the price identity")
    print(f"   capacity-held plateaus (physics, not dread): rolled "
          f"{len(f_roll)}, fearless {len(f_base)} — a full tank is held "
          "by its wall (M70.5)")
    if p_roll:
        vals = sorted(r["residual"] for r in p_roll)
        print(f"     residual range {vals[0]:+.3f} .. {vals[-1]:+.3f} /t "
              "— THE FEAR PREMIUM, read off the identity's violation")
        # the interpretable form: residual + carry IS the month-on-month
        # price step, so a residual of -carry means a FLAT forward curve
        cpm_lng = LNG_CARRY_PER_YEAR / 12.0
        steps = sorted(r["residual"] + cpm_lng for r in p_roll)
        flat = sum(1 for v in steps if abs(v) < 1.0)
        print(f"     read as the forward curve: p(t+1)-p(t) runs "
              f"{steps[0]:+.3f} .. {steps[-1]:+.3f} /t, median "
              f"{steps[len(steps) // 2]:+.3f}, and {flat} of {len(steps)} "
              f"sit within 1.0/t of FLAT.")
        print(f"     A STORE HELD BY FEAR EARNS NOTHING IN THE CURVE: it "
              f"pays the full\n     {cpm_lng:.3f}/t-month cryo rent and "
              "the price does not rise to repay it, so the\n     whole "
              "carry IS the insurance — the convenience yield, measured "
              "off duals.")
        card["forward_curve_on_plateaus"] = {
            "monthly_carry": round(cpm_lng, 4),
            "price_step_median": round(steps[len(steps) // 2], 4),
            "price_step_min": round(steps[0], 4),
            "price_step_max": round(steps[-1], 4),
            "within_1_per_t_of_flat": flat, "of": len(steps),
        }
        for r in p_roll[:6]:
            print(f"       {r['node']:16s} {r['store'][:14]:14s} month "
                  f"{r['month']:2d}  held {r['held_mt']:7.3f} Mt  "
                  f"residual {r['residual']:+8.3f}")
    card["fear_in_prices"] = {
        "worst_interior_drain_residual_rolled": worst_drain,
        "worst_interior_drain_residual_fearless": worst_base,
        "plateau_store_months_rolled": len(p_roll),
        "plateau_store_months_fearless": len(p_base),
        "mandate_held_store_months_rolled": len(m_roll),
        "mandate_held_store_months_fearless": len(m_base),
        "capacity_held_store_months_rolled": len(f_roll),
        "capacity_held_store_months_fearless": len(f_base),
        "capacity_held_note": (
            "a store flat AT its capacity is held by physics (M61's "
            "basis), not by dread; counted apart since M70.5, when the "
            "cycle world put six full-tank months into the fearless "
            "baseline and the contradiction-in-terms test caught it"),
        "mandate_held_note": (
            "a store flat AT its obligation level is held by statute, not "
            "by dread; counted apart since M58 so the fearless baseline "
            "cannot show fear-held plateaus"),
        "plateaus": p_roll[:40],
        "mandate_plateaus": m_roll[:20],
        "capacity_plateaus": f_roll[:20],
    }

    # -- (e) sensitivity -------------------------------------------------
    print("\n(e) sensitivity — the implied hazard re-extracted")
    sens = {}
    band = [max(0.0, lo - 0.04), lo, hi, min(1.0, hi + 0.06)]
    for label, w2, f2 in (
            ("lng_carry_+20%", scale_lng_carry(world, 1.2), feared),
            ("lng_carry_-20%", scale_lng_carry(world, 0.8), feared),
            ("throttle_+20%", world, scale_throttle(feared, 1.2)),
            ("throttle_-20%", world, scale_throttle(feared, 0.8)),
            ("window_+1_month", world, shift_window(feared, 1)),
            ("window_-1_month", world, shift_window(feared, -1))):
        _, a, b = extract(w2, f2, TARGET, band, 4,
                          log=lambda *_: None)
        sens[label] = [a, b]
        mid = None if a is None else (a + b) / 2
        print(f"   {label:18s} implied hazard "
              + ("NOT BRACKETED" if a is None
                 else f"[{a:.5f}, {b:.5f}]  midpoint {mid:.5f}"))
    card["sensitivity"] = sens

    card["what_rolling_does_not_fix"] = [
        "the implied hazard is model- and event-conditional — an "
        "implied volatility, not a hazard rate about the Strait of "
        "Hormuz — and is never written into the dataset as fact",
        "inside any single roll the quiet branch believes quiet "
        "FOREVER; the renewal comes from the roll, not from the LP",
        "one feared event per question: rolling PAST the event, and "
        "fearing two things at once, are out of scope",
        "fear beyond the horizon is invisible — the feared window is "
        "truncated at month 12",
        "the planner is still a WORLD planner: the fear is held "
        "collectively. M61 narrowed what that costs — M60 measured the "
        "LOCATION as a tie (pinning japan to its observed level is "
        "free), so the limit is that stock sits wherever the tie-break "
        "puts it, not that it sits wherever tanks are cheapest",
    ]
    card["runtime_seconds"] = round(time.perf_counter() - t_start, 1)
    OUT.write_text(json.dumps(card, indent=2), encoding="utf-8")
    print(f"\nscorecard -> {OUT.relative_to(ROOT)}  "
          f"({card['runtime_seconds']:.0f}s)")


if __name__ == "__main__":
    main()
