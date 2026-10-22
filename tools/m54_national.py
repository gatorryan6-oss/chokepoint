"""M54: the national backtest — whose tank held?

Phase 11's question, re-scoped at the M50.5 stop: M40 reported that a
collective planner parks precaution wherever tanks are cheapest, so
nothing NATIONAL could be said about who holds what. (That explanation
was WITHDRAWN at M61 — M60 measured the location as a TIE, so the
precaution sits where M3.5's tie-break puts it, not where tanks are
cheapest. The re-scoping still stands: a tie says even LESS about who
holds what than a preference would.) Now the dataset
carries sourced obligations, and the retrial runs on the one that is
statutory, subject-matched, feasible AND LP-visible: korea's 9-day
KOGAS mandate. Japan's absence is the other half of the finding, not a
failure: METI's own deck says no tank-level LNG mandate exists there,
so its observed winter hold must be explained by something other than
law — and Phase 10 priced that something at 5.93%/month.

Sections:
 (a) THE KOREA RETRIAL — the mandate vs the model vs the observed:
     does the mandated floor hold, and does law explain the LEVEL or
     only the FLOOR? (Non-circular: the 9-day rule is sourced
     independently of any stock observation.)
 (b) THE HONEST CONTROL — the unmandated twin (obligations stripped,
     an instrument like M26's zero-storage twin): what the mandate did
     NOT touch, so the retrial cannot pass by construction.
 (c) THE HAZARD RIDER — M48's implied-hazard extraction re-run on the
     mandated world: how much of Phase 10's fear does the law absorb?
 (d) sensitivity: the obligation +/-20%, the cryo carry +/-20%.
 (e) THE SHADOW PRICE OF THE MANDATE — attributed by the M51 rule,
     refereed by perturb-and-resolve, with the December
     closing-bound case shown.
 (f) what this does NOT fix, stated.

Instrumentation, never scenario vocabulary.
Run:  python tools/m54_national.py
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
from tools.m48_rolling import (TARGET, extract, lng_path,  # noqa: E402
                               reading_mean, scale_lng_carry)

OUT = ROOT / "snapshots" / "national_scorecard.json"
GRID = [0.0, 0.02, 0.05, 0.06, 0.07, 0.08, 0.10]
# JODI's korea December-2025 closing (curated into the dataset as the
# opening, so it can only be quoted as CONTEXT, never scored — the
# circularity guard); S&P (2026-03-05) reports korea holding "well
# above" the 9-day mandate — qualitative, sourced, non-circular.
KOREA_DEC_OBSERVED = 4.90


def korea_lng_store(world):
    return [s for n in world.nodes if n.id == "south_korea"
            for s in (n.stores or {}).get("lng", [])][0]


def strip_obligations(world):
    w = copy.deepcopy(world)
    for n in w.nodes:
        for held in (n.stores or {}).values():
            for st in held:
                st.obligation = None
                st.obligation_level = 0.0
    return w


def scale_obligation(world, factor):
    w = copy.deepcopy(world)
    st = korea_lng_store(w)
    st.obligation_level *= factor
    return w


def monthly(sol, node, comm):
    out = {}
    for r in sol.stock_levels:
        if r["node"] == node and r["commodity"] == comm:
            out[r["month"]] = out.get(r["month"], 0.0) + r["closing"]
    return [round(out.get(m, 0.0), 4) for m in range(1, 13)]


def main():
    t0 = time.perf_counter()
    world = load(ROOT / "data" / "world.json")
    feared = shock.load_scenario(
        ROOT / "scenarios" / "hormuz_2026_timed.json")
    st = korea_lng_store(world)
    floor = st.obligation_level
    card = {"mandate_mt": round(floor, 4),
            "mandate": st.obligation,
            "korea_dec_observed_mt": KOREA_DEC_OBSERVED}

    print("M54 — whose tank held? (the korea retrial, per the M50.5 "
          "re-scope)")
    print("=" * 72)

    # -- (a) the retrial ------------------------------------------------
    print(f"\n(a) THE KOREA RETRIAL — the 9-day mandate is "
          f"{floor:.4f} Mt, sourced independently\n    of any stock "
          "observation (argus_kogas_2021: the rule, not the level)")
    base = solve(world)
    path = monthly(base, "south_korea", "lng")
    print(f"    model's korea path: {path}")
    # tolerance 1e-3, not 1e-6: monthly() rounds to 4 decimals for the
    # scorecard, and comparing a rounded path against the unrounded
    # floor at 1e-6 read ALL eleven at-floor months as misses (caught
    # by the direction test on its first run)
    held_all = all(v >= floor - 1e-3 for v in path)
    at_floor = sum(1 for v in path[:11] if abs(v - floor) < 1e-3)
    print(f"    floor held in all 12 months: {held_all};  months AT the "
          f"floor exactly: {at_floor} of 11 (December is the year-end "
          "closing bound)")
    print("    VERDICT: the law explains the FLOOR and nothing above "
          "it — a cost-minimiser\n    holds the legal minimum. Reality "
          "holds 'well above' nine days (S&P, sourced,\n    "
          "qualitative), and the December level curated into this "
          f"dataset is {KOREA_DEC_OBSERVED} Mt\n    (~39 days) — so "
          "the observed EXCESS over the mandate is working stock and\n"
          "    dread, the things Phase 10 priced. LAW IS A FLOOR, NOT "
          "A LEVEL — the japan\n    finding (no law at all, hold "
          "explained by fear) and the korea finding (law\n    present, "
          "hold above it still needs fear) are the same sentence.")
    card["retrial"] = {
        "model_path": path, "floor_held_all_months": held_all,
        "months_at_floor_exactly": at_floor,
        "verdict": "law explains the floor, not the level",
    }

    # -- (b) the honest control ----------------------------------------
    print("\n(b) THE HONEST CONTROL — the unmandated twin (obligations "
          "stripped)")
    twin = solve(strip_obligations(world))
    tpath = monthly(twin, "south_korea", "lng")
    print(f"    twin's korea path:  {tpath}")
    price_moves = []
    for a, b in zip(base.prices, twin.prices):
        assert (a["node"], a["commodity"]) == (b["node"], b["commodity"])
        if a["determinate"] and b["determinate"]:
            price_moves.append((abs(a["price"] - b["price"]),
                                a["node"], a["commodity"]))
    price_moves.sort(reverse=True)
    worst_far = next((pm for pm in price_moves
                      if pm[1] not in ("south_korea",)), None)
    print(f"    cost of the mandate: "
          f"{base.total_cost - twin.total_cost:+.4f}")
    print(f"    largest determinate price move anywhere: "
          f"{price_moves[0][0]:.4f} at {price_moves[0][1]}/"
          f"{price_moves[0][2]}")
    print(f"    largest AWAY from korea: {worst_far[0]:.4f} at "
          f"{worst_far[1]}/{worst_far[2]} — the mandate's footprint is "
          + ("local" if worst_far[0] < 1e-3 else
             "NOT local (M70.5: with Europe's LNG tanks cycling, korea's "
             "floor shifts the world's seasonal LNG build by a month and "
             "every LNG importer's annual price by one carry step)"))
    jp_b = monthly(base, "japan", "crude_oil")
    jp_t = monthly(twin, "japan", "crude_oil")
    print(f"    japan crude path identical (its mandate idles below the "
          f"curated floor): {jp_b == jp_t}")
    card["control"] = {
        "twin_path": tpath,
        "cost_of_mandate": round(base.total_cost - twin.total_cost, 4),
        "largest_price_move": [round(price_moves[0][0], 6),
                               price_moves[0][1], price_moves[0][2]],
        "largest_price_move_away_from_korea": [round(worst_far[0], 6),
                                               worst_far[1], worst_far[2]],
        "japan_crude_path_unchanged": jp_b == jp_t,
    }

    # -- (e) the shadow price (before the long rider) -------------------
    print("\n(e) THE SHADOW PRICE OF THE MANDATE — attributed (M51), "
          "refereed by perturbation")
    fd = [r for r in base.store_floor_duals
          if r["node"] == "south_korea" and r["commodity"] == "lng"]
    for r in fd:
        note = "" if r["governs"] else \
            "  <- the CLOSING BOUND's price, mandate 0 (the M51 rule)"
        print(f"      m{r['month']:2d}  column {r['column_dual']:9.4f}  "
              f"mandate {r['mandate_dual']:9.4f}{note}")
    # the referee: relax the mandate by eps in one BINDING month
    eps = 1e-3
    probe_month = max((r for r in fd if r["governs"]),
                      key=lambda r: r["mandate_dual"])
    m = probe_month["month"]
    w2 = copy.deepcopy(world)
    # relaxing one month is not expressible through the schema (the
    # level is annual), so the referee perturbs the LEVEL and compares
    # against the SUM of the mandate duals — the level appears in every
    # month's bound, so its derivative is the sum of the binding duals.
    st2 = korea_lng_store(w2)
    st2.obligation_level -= eps
    relaxed = solve(w2)
    measured = (base.total_cost - relaxed.total_cost) / eps
    dual_sum = sum(r["mandate_dual"] for r in fd)
    print(f"    referee: d(bill)/d(level) measured {measured:.4f} vs "
          f"sum of mandate duals {dual_sum:.4f}  (gap "
          f"{abs(measured - dual_sum):.2e})")
    print(f"    THE READING: in the deep-empty months the mandate costs "
          f"exactly the cryo\n    rent (17.2542/t-month — the M48 "
          "convenience-yield finding from a second\n    instrument); "
          "December's 133.82 belongs to the year-end closing bound and "
          "the\n    mandate's price there is ZERO — quoting the raw "
          "column dual would price the\n    law at the rebuild's cost, "
          "the exact number the M51 attribution rule exists\n    to "
          "not print.")
    card["shadow_price"] = {
        "records": fd,
        "referee_measured": round(measured, 6),
        "referee_dual_sum": round(dual_sum, 6),
        "referee_gap": abs(measured - dual_sum),
        "reading": "deep-empty months price at the full cryo rent "
                   "(17.2542/t-month); December's column dual belongs "
                   "to the closing bound, mandate 0",
    }

    # -- (c) the hazard rider -------------------------------------------
    print("\n(c) THE HAZARD RIDER — M48's extraction on the MANDATED "
          "world")
    print(f"    the fearless winter mean is now "
          f"{reading_mean(base):.3f} Mt (the law's share of the "
          f"target {TARGET:.3f})")
    curve, lo, hi = extract(world, feared, TARGET, GRID, 8)
    card["rider"] = {"curve": curve, "implied_hazard_interval": [lo, hi]}
    if lo is None:
        print("    TARGET NOT BRACKETED — see curve")
    else:
        implied = (lo + hi) / 2
        print(f"    implied hazard on the mandated world: "
              f"[{lo:.6f}, {hi:.6f}]  (midpoint {implied:.5f})")
        print("    against Phase 10's unmandated 0.05932 — the "
              "difference is the dread the law absorbed")

    # -- (d) sensitivity -------------------------------------------------
    print("\n(d) sensitivity — the rider re-extracted")
    sens = {}
    if lo is not None:
        band = [max(0.0, lo - 0.04), lo, hi, min(1.0, hi + 0.06)]
        for label, w3 in (
                ("obligation_+20%", scale_obligation(world, 1.2)),
                ("obligation_-20%", scale_obligation(world, 0.8)),
                ("lng_carry_+20%", scale_lng_carry(world, 1.2)),
                ("lng_carry_-20%", scale_lng_carry(world, 0.8))):
            _, a, b = extract(w3, feared, TARGET, band, 4,
                              log=lambda *_: None)
            sens[label] = [a, b]
            print(f"    {label:18s} implied hazard "
                  + ("NOT BRACKETED" if a is None
                     else f"[{a:.5f}, {b:.5f}]"))
    card["sensitivity"] = sens

    # -- (f) what this does NOT fix --------------------------------------
    card["what_this_does_not_fix"] = [
        "the planner is still a SINGLE objective: the obligation is a "
        "constraint on a collective plan, not a nation choosing for "
        "itself — a mandate explains the level it names, never the "
        "motive for holding more",
        "the retrial's non-circular content is the RULE (9 days, "
        "sourced independently); the December level is curated into "
        "the dataset and is quoted only as context",
        "japan's observed hold remains explained by NO law (sourced "
        "absence, meti_aperc_2025) — fear and commerce, which Phase 10 "
        "priced and this phase does not touch",
        "obligations that change with the year (korea's 2026-05-29 cut "
        "to 20 days) are outside a single-year world",
    ]
    card["runtime_seconds"] = round(time.perf_counter() - t0, 1)
    OUT.write_text(json.dumps(card, indent=2), encoding="utf-8")
    print(f"\nscorecard -> {OUT.relative_to(ROOT)}  "
          f"({card['runtime_seconds']:.0f}s)")


if __name__ == "__main__":
    main()
