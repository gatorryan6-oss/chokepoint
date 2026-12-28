"""m74_risk.py — the backtest: the identification curve, and what the
tail buys.

Run:  python tools/m74_risk.py          (writes snapshots/risk_scorecard.json)

THE QUESTION. Phase 8 extracted an implied fear — the probability p
that makes a risk-NEUTRAL hedge hold the world's observed LNG stock at
the seam (JODI's japan reading, 4.803 Mt, the location conceded for the
reason M60/M61 measured). M72 proved that with two futures a risk
weight l is a relabelling of p (p' = p + l(1 - p)), so one stock level
can never identify p and l separately; and it measured where l has
content — a sourced event dreaded at THREE DURATIONS, where the dread
tilts weight from the quiet and short branches onto the long one. This
tool maps the curve of (p, l) pairs that hold the observed stock on
that question, quotes two rows on it, and reports what the tail buys
and what it costs.

THE M58 RULE: every expectation in EXPECT was written before the run and
is scored by the run. THE M62.5 RULE: the implied p is READ from
snapshots/fear_scorecard.json, never restated.

Rows:
  (a) the relabelling — M40's two-branch question under CVaR at p* and a
      l ladder, each against the plain hedge at p': zero to the digit
  (b) the same-set risk-neutral row — the three-duration hedge at p*,
      the denominator for every l row (like-with-like, decision 8)
  (c) the ladder — l at 0.1 .. 1.0, a = 0.9
  (d) the identification curve — l bisected at a ladder of p, p bisected
      at a ladder of l, against the JODI target
  (e) the insurance table at the quoted (p, l)
  (f) the address — japan's own tanks at every row, with M72's cap
      verdict beside them
  (g) sensitivity — LNG carry +/-20%, the duration split, a at 0.8 / 0.95
"""
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                      # noqa: E402
from engine.solver import solve                               # noqa: E402
from engine.world import load                                 # noqa: E402
import m40_fear as m40                                        # noqa: E402

OUT = ROOT / "snapshots" / "risk_scorecard.json"
PROBE = ROOT / "snapshots" / "risk_probe.json"
FEAR_CARD = ROOT / "snapshots" / "fear_scorecard.json"
SCN_TIMED = ROOT / "scenarios" / "hormuz_2026_timed.json"
BRANCH_MONTH = 3
ALPHA = 0.9
LADDER = [0.1, 0.25, 0.5, 0.75, 1.0]
P_LADDER = [0.02, 0.05, 0.08, 0.10, 0.12, 0.15]
L_LADDER = [0.1, 0.25, 0.5, 0.75]
TARGET = m40.TARGET                       # 4.803 Mt, JODI japan end-February
STEPS = 10                                # bisection resolution ~1e-3

EXPECT = {
    "a_relabelling": (
        "At p* and every l on the ladder the CVaR two-branch objective "
        "equals the plain hedge at p' to 1e-9 relative and the world LNG "
        "seam to 1e-4 Mt."),
    "b_neutral_row": (
        "The three-duration risk-neutral hedge at p* holds the SAME world "
        "LNG seam as M40's two-branch hedge at p* (5.162 Mt, within 1e-3): "
        "the event mass is what the fearless-to-fearful seam responds to, "
        "not how the mass is split across durations."),
    "c_ladder": (
        "E non-decreasing and CVaR non-increasing in l; the LNG seam "
        "reaches the foresight pre-build (read from "
        "snapshots/location_trial.json, within 1e-3) by "
        "l = 0.25 and stays there; the tail identity residual < 1e-6 at "
        "every l (M72 D1/D3/D4 reproduced through the engine)."),
    "d_curve": (
        "The curve is DOWNWARD-SLOPING: at every p below p* the implied l "
        "is positive and falls as p rises, reaching 0 at p* (where the "
        "fear alone already holds the target); the p bisected at each l "
        "falls as l rises. The quoted row at p* reads l = 0 — stated as "
        "the construction it is."),
    "e_insurance": (
        "At the quoted (p, l) the premium paid in quiet years is positive, "
        "the loss avoided in every loud branch is positive, and break-even "
        "sits below the row's p (the fearless plan is feasible for the "
        "risk-averse programme)."),
    "f_address": (
        "japan's own tanks hold stock at some l on the ladder (M72 "
        "measured 3.1-5.5 Mt), and the plain hedge at the same effective "
        "weights holds 0.0 there at l <= 0.5 — the tie M72 proved with its "
        "cap (penalty 0.0). The address is reported as a tie, never as a "
        "finding. [AMENDED AT M84: scored by the cap penalty re-measured on "
        "the current world, under both objectives. The 'holds 0.0' clause "
        "read a level off a tie and is retired; it failed at M84 on 0.175 "
        "Mt that cost 3e-11 to remove.]"),
    "g_sensitivity": (
        "Carry +/-20% moves the l = 0.25 row's expected bill by under 2% "
        "and its seam not at all (the seam is at the foresight pre-build, "
        "a logistics quantity); the duration split tilted to the long "
        "end raises CVaR at l = 0 and lowers the l = 0.25 gain; a = 0.8 "
        "and 0.95 bracket a = 0.9 on E at every l."),
}


def three_durations(world, scn):
    T = world.periods
    S0, E = shock.physical_window(world, scn)
    ends = [E - 1, E, E + 1]
    return ends, [shock._believed(scn, e, T) for e in ends]


def branches_of(p, scns, split=(1 / 3, 1 / 3, 1 / 3)):
    return ([{"probability": 1 - p, "scenario": None}]
            + [{"probability": p * w, "scenario": s} for w, s in zip(split, scns)])


def risk(lam, alpha=ALPHA):
    return {"measure": "cvar", "alpha": alpha, "weight": lam}


def row_of(sol, neutral=None):
    seam_lng, by_node = m40.world_seam(sol)
    seam_all, _ = m40.world_seam(sol, None)
    # the plain hedge carries no CVaR (it has no alpha); report it at the
    # backtest's alpha so every row is comparable
    cvar = (sol.cvar if sol.cvar is not None else
            shock._cvar_of([b["realized_cost"] for b in sol.branches],
                           [b["probability"] for b in sol.branches], ALPHA))
    r = {"objective": sol.total_cost, "expected": sol.expected_cost,
         "cvar": cvar, "eta": sol.eta,
         "realized": [b["realized_cost"] for b in sol.branches],
         "unmet": [b["unmet_mt"] for b in sol.branches],
         "effective_weights": [b["effective_weight"] for b in sol.branches],
         "tail_weights": [b["tail_weight"] for b in sol.branches],
         "seam_lng": seam_lng, "seam_all": seam_all, "seam_by_node": by_node,
         "japan_seam": by_node.get("japan", 0.0)}
    if neutral is not None:
        tail = len(sol.branches) - 1
        r["seam_all_gain_vs_neutral"] = seam_all - neutral["seam_all"]
        r["tail_unmet_fall_vs_neutral"] = neutral["unmet"][tail] - r["unmet"][tail]
        r["tail_identity_residual"] = abs(r["seam_all_gain_vs_neutral"]
                                          - r["tail_unmet_fall_vs_neutral"])
        r["expected_delta_vs_neutral"] = r["expected"] - neutral["expected"]
        r["cvar_delta_vs_neutral"] = r["cvar"] - neutral["cvar"]
    return r


def hedge3(world, scns, p, lam, alpha=ALPHA, split=(1 / 3, 1 / 3, 1 / 3)):
    return shock.solve_hedged(world, branches_of(p, scns, split), BRANCH_MONTH,
                              risk=None if lam == 0 else risk(lam, alpha))


def seam3(world, scns, p, lam):
    return m40.world_seam(hedge3(world, scns, p, lam))[0]


def bisect(fn, lo, hi, target, steps=STEPS):
    """fn is non-decreasing; find the crossing of `target` in (lo, hi].
    Returns (lo, hi) bracketing it, or (None, None) if never reached."""
    if fn(hi) < target:
        return None, None
    if fn(lo) >= target:
        return lo, lo
    for _ in range(steps):
        mid = (lo + hi) / 2
        if fn(mid) >= target:
            hi = mid
        else:
            lo = mid
    return lo, hi


def main():
    t0 = time.perf_counter()
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(SCN_TIMED)
    fear = json.loads(FEAR_CARD.read_text(encoding="utf-8"))
    p_star = fear["implied_p_midpoint"]
    probe = json.loads(PROBE.read_text(encoding="utf-8")) if PROBE.exists() else {}
    ends, scns = three_durations(world, scn)
    out = {"what": __doc__.split("\n\n")[0],
           "built_with": {"tool": "tools/m74_risk.py", "implied_p_source":
                          "snapshots/fear_scorecard.json (read, never restated)",
                          "probe": "snapshots/risk_probe.json"},
           "honesty_clause": (
               "A risk weight is a parameter of the question, not a measured "
               "preference of any planner; the planner is still the world. "
               "The three-duration split is a choice (equal thirds, varied "
               "in (g)) stated on every output. With two futures a risk "
               "weight is a relabelling of the fear (M72's theorem, row a), "
               "so M40's implied p was always a risk-adjusted probability; "
               "the curve in (d) says how it decomposes and that one stock "
               "level never identified both. Where the stock sits is a tie "
               "(M60, M61, M72's cap), reported as such."),
           "event": {"scenario": str(SCN_TIMED.relative_to(ROOT)).replace("\\", "/"),
                     "durations_end_at": ends, "branch_month": BRANCH_MONTH,
                     "alpha": ALPHA, "p_star": p_star, "target_mt": TARGET,
                     "split": "equal thirds of the event mass"},
           "expectations": EXPECT, "verdicts": {}}
    scored = {}

    # (a) the relabelling
    print("(a) the relabelling — two branches under CVaR vs the plain hedge at p'")
    rows, worst, worst_seam = [], 0.0, 0.0
    for lam in (0.1, 0.25, 0.5, 0.75, 0.9):
        ra = shock.solve_hedged(world, [
            {"probability": 1 - p_star, "scenario": None},
            {"probability": p_star, "scenario": scn}], BRANCH_MONTH, risk=risk(lam))
        # M72's two cases. The implied fear crossed 1 - ALPHA at M97, so the
        # worst (1 - ALPHA) of outcomes now holds some quiet years as well.
        pp = (p_star + lam * (1 - p_star) if p_star >= 1 - ALPHA
              else p_star * (1 + lam * ALPHA / (1 - ALPHA)))
        pl = m40.hedge(world, scn, pp)
        gap = abs(ra.total_cost - pl.total_cost) / abs(pl.total_cost)
        sg = abs(m40.world_seam(ra)[0] - m40.world_seam(pl)[0])
        worst, worst_seam = max(worst, gap), max(worst_seam, sg)
        rows.append({"l": lam, "p_prime": pp, "cvar_objective": ra.total_cost,
                     "plain_at_p_prime": pl.total_cost, "relative_gap": gap,
                     "seam_gap": sg, "w_event": ra.branches[1]["effective_weight"]})
        print(f"   l={lam:.2f} p'={pp:.5f} gap {gap:.2e} seam gap {sg:.2e}")
    out["a_relabelling"] = {"rows": rows, "worst_relative_gap": worst,
                            "worst_seam_gap": worst_seam}
    scored["a_relabelling"] = worst < 1e-9 and worst_seam < 1e-4

    # (b) the same-set risk-neutral row
    neutral = row_of(hedge3(world, scns, p_star, 0.0))
    two = fear.get("rescore_at_implied_p", {}).get("world_seam_mt")
    out["b_neutral_row"] = {**neutral, "two_branch_seam_at_p_star": two}
    scored["b_neutral_row"] = (two is not None
                               and abs(neutral["seam_lng"] - two) < 1e-3)
    print(f"(b) neutral: E {neutral['expected']:.4f} CVaR {neutral['cvar']:.4f} "
          f"seam LNG {neutral['seam_lng']:.4f} (two-branch {two})")

    # (c) the ladder
    ladder, mono, prev_e, prev_c = [], True, neutral["expected"], neutral["cvar"]
    fore = probe.get("D1_quantity_rises", {}).get("seam_lng_by_l", {}).get("0.25")
    for lam in LADDER:
        r = row_of(hedge3(world, scns, p_star, lam), neutral)
        r["l"] = lam
        if r["expected"] < prev_e - 1e-6 or r["cvar"] > prev_c + 1e-6:
            mono = False
        prev_e, prev_c = r["expected"], r["cvar"]
        ladder.append(r)
        print(f"(c) l={lam:.2f}: E {r['expected']:.4f} CVaR {r['cvar']:.4f} "
              f"seam LNG {r['seam_lng']:.4f} japan {r['japan_seam']:.4f} "
              f"tail-id {r['tail_identity_residual']:.2e}")
    out["c_ladder"] = ladder
    at25 = next(r for r in ladder if r["l"] == 0.25)
    # M84: the foresight pre-build is M60's measurement, so it is READ from
    # M60's record and never typed here. It stood as the literal 14.5258
    # until a data round moved it to 14.4588 and this verdict failed against
    # a world that was gone (the M62.5 rule, sixth sighting). Regenerate
    # tools/m60_probe.py BEFORE this tool.
    fore_prebuild = json.loads((ROOT / "snapshots" / "location_trial.json")
                               .read_text(encoding="utf-8")
                               )["rows"]["a1_foresight"]["free_seam_total"]
    out["foresight_prebuild_mt"] = fore_prebuild
    scored["c_ladder"] = (mono and abs(at25["seam_lng"] - fore_prebuild) < 1e-3
                          and all(r["tail_identity_residual"] < 1e-6 for r in ladder)
                          and all(abs(r["seam_lng"] - at25["seam_lng"]) < 1e-3
                                  for r in ladder if r["l"] >= 0.25))

    # (d) the identification curve
    print("(d) the identification curve")
    curve_p = []
    for p in P_LADDER:
        lo, hi = bisect(lambda l: seam3(world, scns, p, l), 0.0, 1.0, TARGET)
        curve_p.append({"p": p, "implied_l_interval": [lo, hi],
                        "implied_l": None if lo is None else (lo + hi) / 2})
        print(f"   p={p:.3f}: l in {curve_p[-1]['implied_l_interval']}")
    row_star = {"p": p_star, "implied_l_interval": [0.0, 0.0], "implied_l": 0.0,
                "note": ("at p* the risk-neutral hedge already holds "
                         f"{neutral['seam_lng']:.3f} >= {TARGET}: l = 0 by "
                         "construction")}
    curve_l = []
    for lam in L_LADDER:
        lo, hi = bisect(lambda p: seam3(world, scns, p, lam), 0.001, p_star, TARGET)
        curve_l.append({"l": lam, "implied_p_interval": [lo, hi],
                        "implied_p": None if lo is None else (lo + hi) / 2})
        print(f"   l={lam:.2f}: p in {curve_l[-1]['implied_p_interval']}")
    ls = [c["implied_l"] for c in curve_p if c["implied_l"] is not None]
    ps = [c["implied_p"] for c in curve_l if c["implied_p"] is not None]
    down_l = all(a >= b - 1e-9 for a, b in zip(ls, ls[1:]))
    down_p = all(a >= b - 1e-9 for a, b in zip(ps, ps[1:]))
    quoted_l = next((c for c in curve_p if c["p"] == 0.10), None)
    quoted_p = next((c for c in curve_l if c["l"] == 0.5), None)
    out["d_curve"] = {"l_at_p": curve_p + [row_star], "p_at_l": curve_l,
                      "quoted": {"l_at_p_0.10": quoted_l, "p_at_l_0.5": quoted_p,
                                 "l_at_p_star": row_star},
                      "reading": (
                          "ONE STOCK LEVEL DOES NOT IDENTIFY p AND l: every "
                          "pair on this curve holds the observed seam. The "
                          "fear scorecard's p* is the l = 0 end of it.")}
    scored["d_curve"] = (down_l and down_p and len(ls) >= 3 and len(ps) >= 2
                         and all(l > 0 for l in ls[:1]))

    # (e) the insurance table at the quoted (p, l) = (0.10, l*)
    print("(e) the insurance table")
    base = solve(world)
    q_p = 0.10
    q_l = quoted_l["implied_l"] if quoted_l and quoted_l["implied_l"] is not None else 0.25
    hedged = hedge3(world, scns, q_p, q_l)
    fearless_quiet = base.total_cost
    quiet = hedged.branches[0]["realized_cost"]
    loud = [b["realized_cost"] for b in hedged.branches[1:]]
    fearless_loud = [shock.solve_surprise(world, s, BRANCH_MONTH).total_cost
                     for s in scns]
    premium = quiet - fearless_quiet
    avoided = [f - h for f, h in zip(fearless_loud, loud)]
    # break-even: the event mass at which the hedged programme's EXPECTED
    # bill equals the fearless plan's expected bill under the same split
    exp_fearless = (1 - q_p) * fearless_quiet + q_p * sum(fearless_loud) / 3
    be = premium / (premium + sum(avoided) / 3) if (premium + sum(avoided) / 3) > 0 else None
    out["e_insurance"] = {"p": q_p, "l": q_l, "premium_in_quiet_years": premium,
                          "loss_avoided_by_branch": avoided,
                          "cvar_bought": hedged.cvar,
                          "expected_hedged": hedged.expected_cost,
                          "expected_fearless_same_split": exp_fearless,
                          "break_even_p": be,
                          "unmet_hedged_by_branch": [b["unmet_mt"] for b in hedged.branches],
                          "unmet_fearless_by_branch": [0.0] + [
                              sum(x["volume"] for x in shock.solve_surprise(
                                  world, s, BRANCH_MONTH).shortages) for s in scns]}
    scored["e_insurance"] = (premium > 0 and all(a > 0 for a in avoided)
                             and be is not None and be < q_p)
    print(f"   premium {premium:.2f} avoided {[round(a, 1) for a in avoided]} "
          f"break-even {be}")

    # (f) the address
    print("(f) the address")
    addr = []
    for r in ladder:
        w = r["effective_weights"]
        rew = shock.solve_hedged(world, [
            {"probability": w[0], "scenario": None}] + [
            {"probability": w[1 + i], "scenario": s} for i, s in enumerate(scns)
            if w[1 + i] > 0], BRANCH_MONTH) if min(w) > 0 else None
        addr.append({"l": r["l"], "japan_seam": r["japan_seam"],
                     "japan_seam_at_effective_weights": (
                         None if rew is None else m40.world_seam(rew)[1].get("japan", 0.0)),
                     "seam_lng": r["seam_lng"]})
    cap = probe.get("D2_address_does_not_move", {})
    # M84: THE ADDRESS IS SCORED BY THE CAP, MEASURED ON THIS WORLD. Until
    # M84 this verdict required the plain hedge at the effective weights to
    # hold under 0.05 Mt in japan - which reads a level off a TIE, the thing
    # M61 forbids - and took its cap penalty from M72's dated probe file. A
    # data round then left 0.175 Mt in japan at a cap penalty of 3e-11: the
    # tie had re-broken, the address had not been chosen, and the verdict
    # failed for the wrong reason. The cap (M72's own instrument, imported,
    # never re-implemented) is now re-measured here at every rung where the
    # effective weights are all positive, under both objectives.
    import m72_probe as m72                                   # noqa: E402
    asm = m72.assemble(world, [None] + scns,
                       [1 - p_star] + [p_star / 3] * 3, BRANCH_MONTH)
    JAPAN = {("japan", "lng", "terminal_tanks"): 0.0}
    cap_now = {}
    for r in ladder:
        w = r["effective_weights"]
        if min(w) <= 0:
            continue
        probs = [1 - p_star] + [p_star / 3] * 3
        free_c = m72.solve_real(asm, probs, r["l"], ALPHA)
        capd_c = m72.solve_real(asm, probs, r["l"], ALPHA, caps=JAPAN)
        free_w = m72.solve_real(asm, free_c["w"], 0.0, None)
        capd_w = m72.solve_real(asm, free_c["w"], 0.0, None, caps=JAPAN)
        cap_now[str(r["l"])] = {
            "cvar_objective": capd_c["objective"] - free_c["objective"],
            "plain_hedge_at_effective_weights":
                capd_w["objective"] - free_w["objective"],
            "seam_lng_free": free_w["seam_lng"],
            "seam_lng_capped": capd_w["seam_lng"]}
        print(f"   l={r['l']}: cap penalty CVaR "
              f"{cap_now[str(r['l'])]['cvar_objective']:.2e}, plain "
              f"{cap_now[str(r['l'])]['plain_hedge_at_effective_weights']:.2e}")
    worst_cap = max((abs(v) for c in cap_now.values()
                     for k, v in c.items() if not k.startswith("seam")),
                    default=None)
    out["f_address"] = {"rows": addr,
                        "cap_penalty_on_this_world_by_l": cap_now,
                        "worst_cap_penalty_on_this_world": worst_cap,
                        "m72_cap_penalty_by_l": cap.get("japan_capped_penalty_by_l"),
                        "m72_basis_by_l": cap.get("japan_address_basis_by_l"),
                        "verdict": (
                            "A TIE. japan's tanks hold stock under the CVaR columns, "
                            "and capping them at zero costs nothing under either "
                            "objective on this world (see "
                            "cap_penalty_on_this_world_by_l). What the plain hedge "
                            "leaves there is a tie-break outcome and is not scored. "
                            "Fear, and now dread, buy the quantity "
                            "and never the address (M60/M61/M62).")}
    scored["f_address"] = (any(a["japan_seam"] > 0.5 for a in addr)
                           and worst_cap is not None
                           and worst_cap < 1e-6)

    # (g) sensitivity
    print("(g) sensitivity")
    import m48_rolling as m48
    sens = {}
    for tag, factor in (("lng_carry_+20%", 1.2), ("lng_carry_-20%", 0.8)):
        w2 = m48.scale_lng_carry(world, factor)
        n2 = row_of(hedge3(w2, scns, p_star, 0.0))
        r2 = row_of(hedge3(w2, scns, p_star, 0.25), n2)
        sens[tag] = {"neutral": {k: n2[k] for k in ("expected", "cvar", "seam_lng")},
                     "l_0.25": {k: r2[k] for k in ("expected", "cvar", "seam_lng",
                                                   "japan_seam")}}
    for tag, split in (("split_long_heavy", (0.25, 0.25, 0.5)),
                       ("split_short_heavy", (0.5, 0.25, 0.25))):
        n2 = row_of(hedge3(world, scns, p_star, 0.0, split=split))
        r2 = row_of(hedge3(world, scns, p_star, 0.25, split=split), n2)
        sens[tag] = {"split": split,
                     "neutral": {k: n2[k] for k in ("expected", "cvar", "seam_lng")},
                     "l_0.25": {k: r2[k] for k in ("expected", "cvar", "seam_lng",
                                                   "japan_seam", "expected_delta_vs_neutral",
                                                   "cvar_delta_vs_neutral")}}
    for tag, a in (("alpha_0.8", 0.8), ("alpha_0.95", 0.95)):
        sens[tag] = {"alpha": a, "by_l": {}}
        for lam in (0.25, 0.75):
            r2 = row_of(hedge3(world, scns, p_star, lam, alpha=a), neutral)
            sens[tag]["by_l"][lam] = {k: r2[k] for k in ("expected", "cvar", "seam_lng")}
    out["g_sensitivity"] = sens
    e25 = at25["expected"]
    carry_ok = all(abs(sens[t]["l_0.25"]["expected"] - e25) / e25 < 0.02
                   and abs(sens[t]["l_0.25"]["seam_lng"] - at25["seam_lng"]) < 1e-3
                   for t in ("lng_carry_+20%", "lng_carry_-20%"))
    long_ok = (sens["split_long_heavy"]["neutral"]["cvar"] > neutral["cvar"]
               and sens["split_long_heavy"]["l_0.25"]["cvar_delta_vs_neutral"]
               > at25["cvar_delta_vs_neutral"])
    alpha_ok = all(min(sens["alpha_0.8"]["by_l"][l]["expected"],
                       sens["alpha_0.95"]["by_l"][l]["expected"])
                   <= next(r for r in ladder if r["l"] == l)["expected"] + 1e-6
                   <= max(sens["alpha_0.8"]["by_l"][l]["expected"],
                          sens["alpha_0.95"]["by_l"][l]["expected"]) + 1e-6
                   for l in (0.25, 0.75))
    scored["g_sensitivity"] = carry_ok and long_ok and alpha_ok
    out["g_sensitivity"]["checks"] = {"carry_ok": carry_ok, "long_split_ok": long_ok,
                                      "alpha_brackets_ok": alpha_ok}

    out["verdicts"] = {k: {"held": v, "expectation": EXPECT[k]} for k, v in scored.items()}
    out["seconds"] = round(time.perf_counter() - t0, 1)
    OUT.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    held = sum(scored.values())
    print(f"\nSCORED: {held} held, {len(scored) - held} wrong of {len(scored)}")
    for k, v in scored.items():
        print(f"   {'HELD ' if v else 'WRONG'} {k}")
    print(f"wrote {OUT.relative_to(ROOT)} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
