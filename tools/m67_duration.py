"""M67: the backtest — what a wrong duration costs.

Scores BOTH events on one scorecard (M36's precedent, where the
2026/2022 contrast WAS the finding), through the ENGINE's entry point
`shock.solve_duration_surprise` (M66) rather than M65's probe:

  * hormuz_2026_timed — the window ends INSIDE the horizon (3-6), so the
    belief can be wrong in both directions.
  * spr_2022 — the window runs to the year's end (3-12), so it can only
    ever be believed too SHORT; and it produces NO SCARCITY (M25, M36),
    so it may well score zero. If it does, that is the third instrument
    to say so, and it is written up as a result.

THE HONEST DENOMINATOR (M65; confirmed by the human at M65's stop): a
wrong-belief figure is compared ONLY against its SAME-TRUE-WINDOW,
SAME-ANNOUNCEMENT twin — the same call without `believed_end`. The
scorecard ALSO records the WRONG twin (the foresight solve of the
BELIEVED window) at one too-long belief, purely so a test can keep the
two from quietly merging: the wrong twin makes being wrong look CHEAPER
than knowing, which the theorem forbids of the right one.

M26's 100% / 36.7% window figures are a NEIGHBOURING measurement — a
shock whose window really WAS that long, known from month 1 — and are
quoted nowhere here as a prior.

THE EXCHANGE RATE between the two kinds of ignorance, in M36's own
currency: M36 priced not knowing a shock will BEGIN (lost months of
onset warning); this prices not knowing when it will END (lost months of
continuation warning, E - B). M36's figures are READ FROM ITS SCORECARD
(`snapshots/foresight_scorecard.json`) and cross-checked against this
run's own solves — never typed in (the M62.5 rule; the Phase 14
kickoff's own quoted 28.76 / 52.58 / 67.98 were already stale against
today's world when this was written). THE GUARD: if the two curves have
different SHAPES a single ratio flatters the steeper one, so the curves
are recorded, the ratio is read at STATED points, and `admits_one_number`
says whether one number is honest. M65 row (d) adds a second guard: the
cost of duration ignorance depends on the announcement month, so every
cell states the `announced` it was read at.

EXPECTATIONS, written and git-committed BEFORE the first run (M58). What
was already known when they were written: M65's whole 2026 table at
announced 1-3 and beliefs 4-8, and two 2022 previews from M66's drive
(belief 4: regret 3.85; belief 11: 0.91; both unmet 0).

Run:  python tools/m67_duration.py
"""
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver                          # noqa: E402
from engine.world import load                             # noqa: E402

OUT = ROOT / "snapshots" / "duration_scorecard.json"
M36 = ROOT / "snapshots" / "foresight_scorecard.json"

EXPECT = {
    "e1_2022_scores_zero": (
        "2022 SCORES ZERO AGAIN — the third instrument to say so. Every "
        "believed end 3..11 leaves unmet at 0.0000 and the largest regret "
        "is under 10 cost units (under 0.2% of 2026's one-month-short "
        "regret), at the sourced announcement (month 3) and at full "
        "warning alike. An embargo that reroutes rather than removes "
        "gives a wrong belief nothing to strand."),
    "e2_exchange_rate_shape": (
        "THE TWO CURVES HAVE DIFFERENT SHAPES, SO NO SINGLE RATIO IS "
        "HONEST. Losing ONSET warning is convex (M36: the first lost "
        "month costs ~2k, the second ~10k more, because the pre-build "
        "saturates on two months' logistics); losing CONTINUATION "
        "warning is near-linear (~7k a month, M65). So one month of "
        "continuation warning is worth MORE than one month of onset "
        "warning (ratio ~3.5 at one month) and roughly the SAME at two "
        "(~1.1). I expect `admits_one_number` to come out False."),
    "e3_beyond_m65": (
        "THE ONE 2026 ROW M65 DID NOT READ: at no warning (announced 3), "
        "believing month 3 — the shortest possible — costs little more "
        "than believing 4 did (3,581), because with no pre-build the "
        "stock is the fixed authorisation and only the MIX can be got "
        "wrong. My guess: under 8,000, far below the 21,608 it costs at "
        "full warning."),
    "e4_sensitivity_carry": (
        "CARRY +/-20% BARELY MOVES THE TOO-SHORT REGRET (< 1%: it is a "
        "shortage, and a shortage does not care what a tank costs — M62's "
        "finding) AND MOVES THE TOO-LONG REGRET NEARLY ONE-FOR-ONE "
        "(10-20%: it is rent). The asymmetry stays above 10 either way."),
    "e5_sensitivity_window": (
        "WINDOW +/-1 MONTH KEEPS THE DIRECTION AND THE ORDER OF "
        "MAGNITUDE: one month too short stays in the thousands, one "
        "month too long in the hundreds, asymmetry above 10 — EXCEPT "
        "that at a true end of 7, one month too long is belief 8 = B*, "
        "where M65 saw the SPR fill, so the too-long side may carry a "
        "little LNG shortage as well as rent. No sign flips."),
}


# ---------------------------------------------------------------------
def unmet(sol):
    out = {}
    for s in sol.shortages:
        out[s["commodity"]] = out.get(s["commodity"], 0.0) + s["volume"]
    return out


def cell(world, scn, believed, announced, twin):
    sol = shock.solve_duration_surprise(world, scn, believed, announced)
    u, tu = unmet(sol), unmet(twin)
    return {
        "believed_end": believed, "announced": announced,
        "learned_at": sol.learned_at, "cost": sol.total_cost,
        "regret": sol.total_cost - twin.total_cost,
        "unmet_mt": sum(u.values()),
        "extra_unmet_mt": sum(u.values()) - sum(tu.values()),
        "extra_unmet_by_commodity": {
            c: u.get(c, 0.0) - tu.get(c, 0.0)
            for c in sorted(set(u) | set(tu))},
        "bracket_holds": sol.total_cost - twin.total_cost >= -1e-6,
    }


def curve(world, scn, beliefs, announced):
    """Every belief against ITS OWN same-window, same-announcement twin."""
    twin = shock.solve_surprise(world, scn, announced)
    S, E = shock.physical_window(world, scn)
    rows = [cell(world, scn, B, announced, twin) for B in beliefs if B != E]
    return {"announced": announced, "true_window": [S, E],
            "twin_cost": twin.total_cost,
            "twin_unmet_mt": sum(unmet(twin).values()), "rows": rows}


def with_spr_carry(world, factor):
    w = copy.deepcopy(world)
    for st in w.node("united_states").stores_of("crude_oil"):
        if st.label == "spr":
            st.carry_cost *= factor
    return w


def headline_of(world, scn):
    """One month too short, one month too long, and their ratio — at
    full warning, each against the same-true-window twin."""
    S, E = shock.physical_window(world, scn)
    twin = shock.solve_surprise(world, scn, 1)
    short = cell(world, scn, E - 1, 1, twin)
    long_ = cell(world, scn, E + 1, 1, twin)
    return {"true_end": E, "one_month_short": short["regret"],
            "one_month_long": long_["regret"],
            "asymmetry": short["regret"] / long_["regret"],
            "short_extra_unmet_mt": short["extra_unmet_mt"],
            "long_extra_unmet_mt": long_["extra_unmet_mt"]}


def interpolate_months(curve_pts, value):
    """How many months along a (months_lost -> regret) curve, with the
    origin (0, 0), `value` sits — linear between the read points; None
    beyond the last one."""
    pts = [(0, 0.0)] + sorted(curve_pts)
    for (m0, v0), (m1, v1) in zip(pts, pts[1:]):
        if v0 <= value <= v1 and v1 > v0:
            return m0 + (value - v0) / (v1 - v0) * (m1 - m0)
    return None


# ---------------------------------------------------------------------
def main():
    t0 = time.perf_counter()
    world = load(ROOT / "data" / "world.json")
    s26 = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_timed.json")
    s22 = shock.load_scenario(ROOT / "scenarios" / "spr_2022.json")
    S, E = shock.physical_window(world, s26)
    assert (S, E) == (3, 6), "the frozen 2026 window moved — re-read M26"

    # ---- 2026: both directions, at every announcement -----------------
    c26 = {f"announced_{a}": curve(world, s26,
                                   range(3, 13) if a == 1 else range(3, 10),
                                   a)
           for a in (1, 2, 3)}
    full = {r["believed_end"]: r for r in c26["announced_1"]["rows"]}

    # ---- 2022: only ever too short; the sourced calendar is month 3 ---
    c22 = {f"announced_{a}": curve(world, s22, range(3, 12), a)
           for a in (1, 3)}
    worst22 = max(abs(r["regret"]) for c in c22.values() for r in c["rows"])
    unmet22 = max(r["unmet_mt"] for c in c22.values() for r in c["rows"])

    # ---- the like-with-like pair, recorded so a test can keep it apart -
    wrong_twin = solver.solve(shock.apply(world, shock._believed(s26, 7, 12)))
    lwl = {
        "believed_end": 7,
        "regret_against_the_same_true_window_twin": full[7]["regret"],
        "difference_against_the_BELIEVED_window_foresight": (
            full[7]["cost"] - wrong_twin.total_cost),
        "note": ("The second figure is NOT a worse estimate of the first; "
                 "it compares two different events. It is NEGATIVE — it "
                 "says being wrong is cheaper than knowing — which the "
                 "theorem forbids of the honest twin. A test keeps the "
                 "two apart."),
    }

    # ---- the exchange rate, in M36's currency --------------------------
    m36 = json.loads(M36.read_text(encoding="utf-8"))["hormuz_2026"]["sweep"]
    onset = {}
    for a in (2, 3):
        rec = m36[f"announced_{a}"]
        live = c26[f"announced_{a}"]["twin_cost"]
        assert abs(rec["cost"] - live) < 1e-3, (
            f"snapshots/foresight_scorecard.json records announced_{a} at "
            f"{rec['cost']} where this world solves to {live:.4f}. M36's "
            "scorecard is stale — regenerate it (python "
            "tools/m36_foresight.py) before reading an exchange rate "
            "off it.")
        onset[a - 1] = {"months_of_onset_warning_lost": a - 1,
                        "regret": rec["cost"] - m36["announced_1"]["cost"],
                        "unmet_mt": rec["unmet_mt"]
                        - m36["announced_1"]["unmet_mt"]}
    cont = {E - B: {"months_of_continuation_warning_lost": E - B,
                    "regret": full[B]["regret"],
                    "unmet_mt": full[B]["extra_unmet_mt"]}
            for B in range(S, E)}
    cont_pts = [(k, v["regret"]) for k, v in cont.items()]
    onset_pts = [(k, v["regret"]) for k, v in onset.items()]
    ratios = {k: cont[k]["regret"] / onset[k]["regret"] for k in onset}
    spread = max(ratios.values()) / min(ratios.values())
    exchange = {
        "currency": "regret in cost units and unmet Mt, each against its "
                    "own same-window twin",
        "read_at": "continuation curve at announced 1 (full onset "
                   "warning); onset curve at believed end == truth",
        "onset_curve": onset, "continuation_curve": cont,
        "cost_ratio_continuation_over_onset_by_months_lost": ratios,
        "months_of_continuation_warning_equal_to_onset_months": {
            k: interpolate_months(cont_pts, v["regret"])
            for k, v in onset.items()},
        "ratio_spread_across_read_points": spread,
        "admits_one_number": spread < 1.25,
        "m36_source": "snapshots/foresight_scorecard.json, cross-checked "
                      "against this run's solves to 1e-3",
    }

    # ---- sensitivity: carry +/-20%, window +/-1 month ------------------
    base_h = headline_of(world, s26)
    cases = {
        "spr_carry_+20%": headline_of(with_spr_carry(world, 1.2), s26),
        "spr_carry_-20%": headline_of(with_spr_carry(world, 0.8), s26),
        # the TRUTH moved one month (M36's instrument): a different
        # EVENT, scored only against its own twin
        "window_-1_month": headline_of(world, shock._believed(s26, 5, 12)),
        "window_+1_month": headline_of(world, shock._believed(s26, 7, 12)),
    }
    flips = [k for k, v in cases.items()
             if not (v["one_month_short"] > v["one_month_long"] > 0)]

    rows_all = [r for c in list(c26.values()) + list(c22.values())
                for r in c["rows"]]
    verdicts = {
        "e1_2022_scores_zero": {
            "held": unmet22 < 1e-6 and worst22 < 10.0,
            "largest_regret": worst22, "largest_unmet_mt": unmet22,
            "share_of_2026_one_month_short": worst22 / full[5]["regret"]},
        "e2_exchange_rate_shape": {
            "held": not exchange["admits_one_number"],
            "ratios": ratios, "spread": spread},
        "e3_beyond_m65": {
            "held": next(r["regret"] for r in c26["announced_3"]["rows"]
                         if r["believed_end"] == 3) < 8000.0,
            "regret_at_announced_3_belief_3": next(
                r["regret"] for r in c26["announced_3"]["rows"]
                if r["believed_end"] == 3),
            "regret_at_announced_1_belief_3": full[3]["regret"]},
        "e4_sensitivity_carry": {
            "held": all(
                abs(cases[k]["one_month_short"] / base_h["one_month_short"]
                    - 1) < 0.01
                and 0.10 <= abs(cases[k]["one_month_long"]
                                / base_h["one_month_long"] - 1) <= 0.20
                and cases[k]["asymmetry"] > 10
                for k in ("spr_carry_+20%", "spr_carry_-20%")),
            "short_moves": {k: cases[k]["one_month_short"]
                            / base_h["one_month_short"] - 1
                            for k in ("spr_carry_+20%", "spr_carry_-20%")},
            "long_moves": {k: cases[k]["one_month_long"]
                           / base_h["one_month_long"] - 1
                           for k in ("spr_carry_+20%", "spr_carry_-20%")}},
        "e5_sensitivity_window": {
            "held": not flips and all(
                cases[k]["asymmetry"] > 10 and cases[k]["one_month_short"]
                > 1000 for k in ("window_-1_month", "window_+1_month")),
            "sign_flips": flips},
    }

    out = {
        "what": "M67 — the duration backtest: the same shocks under a "
                "wrong belief about when they end",
        "built_with": "tools/m67_duration.py",
        "generated": time.strftime("%Y-%m-%d"),
        "honesty_clause": "Every figure is model- and event-conditional "
                          "and is never written into the dataset as fact.",
        "like_with_like": "a wrong-belief figure may only be compared "
                          "against its SAME-TRUE-WINDOW, "
                          "SAME-ANNOUNCEMENT twin",
        "m26_is_a_neighbour_not_a_prior": (
            "M26's 100% at half the window and 36.7% at +2 months measure "
            "a shock whose window really WAS that long, known from month "
            "1. A different experiment; nothing here is scored against "
            "it."),
        "expectations": EXPECT, "verdicts": verdicts,
        "hormuz_2026": {"curves": c26, "headline": base_h},
        "spr_2022": {
            "caveat": "NO SCARCITY: this embargo reroutes rather than "
                      "removes (M25, M36), and its window runs to the "
                      "year's end, so only UNDER-belief is expressible.",
            "sourced_announcement": 3, "curves": c22,
            "largest_regret": worst22, "largest_unmet_mt": unmet22},
        "like_with_like_pair": lwl,
        "exchange_rate": exchange,
        "sensitivity": {"base": base_h, "cases": cases,
                        "sign_flips": flips},
        "bracket_holds_everywhere": all(r["bracket_holds"]
                                        for r in rows_all),
        "seconds": round(time.perf_counter() - t0, 1),
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")

    print(f"wrote {OUT.relative_to(ROOT)} in {out['seconds']} s")
    print("\n2026 — regret by believed end (truth 6), each against its own "
          "same-announcement twin")
    print(f"{'B':>3} " + " ".join(f"{'a=' + str(a):>12}" for a in (1, 2, 3)))
    for B in range(3, 13):
        cells = []
        for a in (1, 2, 3):
            r = next((x for x in c26[f"announced_{a}"]["rows"]
                      if x["believed_end"] == B), None)
            cells.append(f"{r['regret']:>12.2f}" if r else f"{'':>12}")
        print(f"{B:>3} " + " ".join(cells))
    print(f"\n2022 — largest regret {worst22:.4f}, largest unmet "
          f"{unmet22:.4f} Mt, over {sum(len(c['rows']) for c in c22.values())}"
          " cells")
    for k, c in c22.items():
        print(f"  {k}: " + " ".join(f"{r['believed_end']}:{r['regret']:.2f}"
                                    for r in c["rows"]))
    print("\nlike-with-like at belief 7: honest twin "
          f"{lwl['regret_against_the_same_true_window_twin']:.2f}, WRONG "
          "twin "
          f"{lwl['difference_against_the_BELIEVED_window_foresight']:.2f}")
    print("\nexchange rate (continuation / onset, by months of warning "
          "lost):")
    for k in sorted(ratios):
        eq = exchange["months_of_continuation_warning_equal_to_onset_months"
                      ][k]
        print(f"  {k} month(s): onset {onset[k]['regret']:>10.2f}  "
              f"continuation {cont[k]['regret']:>10.2f}  ratio "
              f"{ratios[k]:.2f}   ({k} onset month(s) = "
              f"{eq:.2f} continuation month(s))" if eq is not None else
              f"  {k}: beyond the curve")
    print(f"  admits one number: {exchange['admits_one_number']} "
          f"(spread {spread:.2f}x)")
    print("\nsensitivity — one month short / one month long / asymmetry")
    for k, v in [("base", base_h)] + list(cases.items()):
        print(f"  {k:<18} {v['one_month_short']:>10.2f} "
              f"{v['one_month_long']:>9.2f} {v['asymmetry']:>8.2f}")
    print(f"  sign flips: {flips}")
    print("\nexpectations, scored from the run:")
    for k, v in verdicts.items():
        print(f"    {k:<26} {'HELD' if v['held'] else 'WRONG'}")
    print(f"bracket holds everywhere: {out['bracket_holds_everywhere']}")


if __name__ == "__main__":
    main()
