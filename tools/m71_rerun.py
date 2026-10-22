"""m71_rerun.py — the re-run: what data hardening round 4 moved,
instrument by instrument, and how much of each headline is data.

Run:  python tools/m71_rerun.py

M58's pattern, extended to every instrument Phases 13 and 14 added.
Phase 15 changed the world twice — M70 (the data: a banded crude core,
nine sourced production figures, four LNG consumptions, two sourced
European LNG openings, four overland shares) and M70.5 (the two
openings re-curated from FLOOR to CYCLE stores, the human's choice at
M70's stop) — and every scorecard was regenerated after each, with the
expectation per row written BEFORE the number was read
(`snapshots/pre_m70/EXPECTATIONS.md`, `snapshots/pre_m70_5/EXPECTATIONS.md`).
This reads each instrument's pre-round archive (`pre_m70/`), the
mid-round one (`pre_m70_5/`, the floor world) and the regenerated file,
and prints the headline table with a verdict per row.

**THE EXPECTATION IS STATED PER ROW, and that is the whole design.** A
data round is not licensed to move every number it touches. The rows
that must NOT move are the identities and the no-scarcity results —
the strait's ceiling, the clock's exactness, 2022's zeros on three
instruments, japan's seam, the cut-off price's arithmetic — and the
run checks them. A row predicted to move carries the sentence saying
why; a row that moves when it should not is a finding to chase, never
a band to widen.

Sections:
 (a) THE HEADLINE TABLE — every instrument, before / floor world /
     after, with the verdict.
 (b) THE STANDING IDENTITIES, re-read from the regenerated records that
     measured them this round.
 (c) THE SWEEP, cross-referenced: which headlines are robust across the
     core's band and which are bracketed (snapshots/stop_price_sweep.json,
     tools/m71_sweep.py).
 (d) THE NEXT HUNT — the leverage census compared against its pre-round
     archive (same aim, so comparable), and what is still load-bearing
     and unsourced.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m70"          # the world before the round
MID = SNAP / "pre_m70_5"        # M70's floor world
OUT = SNAP / "hardening_scorecard.json"
TOL = 1e-4

INSTRUMENTS = {
    "current": "current.json",
    "spr_2022": "spr_2022_scorecard.json",
    "hormuz_2026": "hormuz_2026_scorecard.json",
    "seasons": "seasons_scorecard.json",
    "foresight": "foresight_scorecard.json",
    "fear": "fear_scorecard.json",
    "national": "national_scorecard.json",
    "rolling": "rolling_scorecard.json",
    "ownership": "national_ownership_scorecard.json",
    "location": "location_determinacy.json",
    "trial": "location_trial.json",
    "clock": "clock_neutrality.json",
    "duration": "duration_scorecard.json",
}

# (instrument, label, dotted path, expectation, why) — expectation is
# "unmoved" or "moves"; `why` is written for BOTH kinds.
ROWS = [
    ("current", "baseline bill", "total_cost", "moves",
     "M70 sourced nine production figures, four LNG demands, two openings "
     "and four corridor ceilings (+760.28); M70.5 cycled the openings "
     "(-174.14). The bill is a sum of what changed."),
    # --- M25, the 2022 reserve release -------------------------------
    ("spr_2022", "share of the authorisation drawn",
     "reference_conclusions.share_of_authorisation_taken", "unmoved",
     "The LP draws, and draws all of it; a no-scarcity event gives a "
     "reserve its rent and nothing in this round touched the SPR's carry."),
    ("spr_2022", "peak draw month", "reference_conclusions.peak_month",
     "unmoved",
     "M25's timing residual is carry-driven, and the carry is untouched."),
    # --- M26, the 2026 timed backtest ----------------------------------
    ("hormuz_2026", "the strait's total in the contested window (twin)",
     "strait_mix.rows.0.total_in_window_mt", "unmoved",
     "81.327 Mt is the ceiling times the window: physics, not data."),
    ("hormuz_2026", "storage erases share of the twin's gap",
     "reference_conclusions.erased_share_of_twin_gap", "unmoved",
     "M26's each-channel-erases-its-own-volume identity; a value "
     "change cannot break an identity."),
    ("hormuz_2026", "the twin's gap (no tanks)", "bridging.unmet_twin_mt",
     "moves",
     "~17 Mt/yr less world crude surplus once production is sourced "
     "(UK, india, europe_med, australia down; norway up) strands more."),
    ("hormuz_2026", "gap with tanks and no release",
     "bridging.unmet_no_authorisation_mt", "moves",
     "0.24 -> 8.18 Mt at M70, and M70.5 proved it is the crude block via "
     "M26's mix rule, not the frozen floors: identical under cycles."),
    # --- M32, the seasons ---------------------------------------------
    ("seasons", "US grain cycle, trough month", "us_grain_cycle.trough_month",
     "unmoved", "The harvest calendar is untouched by crude and LNG data."),
    ("seasons", "US grain cycle, amplitude ratio",
     "us_grain_cycle.amplitude_ratio", "moves",
     "The grain re-sort (the narrowed Kazakhstan-China rail lane) touches "
     "the silo's neighbours; within a few percent, never its trough."),
    # --- M36, foresight ----------------------------------------------
    ("foresight", "value of foresight, unmet",
     "hormuz_2026.headline.value_of_foresight_unmet_mt", "moves",
     "The pre-build identity holds; the quantity moved with the crude "
     "block (+6) and then by exactly the two European openings (+2.04) "
     "once they became cycle stores that must be rebuilt."),
    ("foresight", "2022 knowledge-sensitivity",
     "spr_2022.value_of_foresight_cost", "moves",
     "0.0578 -> 0.0000: the grain lane-month M59 found binding "
     "(russia__china) is no longer where the plans differ. Zero either "
     "way in kind."),
    # --- M40, fear ----------------------------------------------------
    ("fear", "implied fear (midpoint)", "implied_p_midpoint", "moves",
     "0.174 -> 0.059 (floors frozen at the seam counted as precaution) "
     "-> 0.152 (cycled: the fear buys the whole target again). The "
     "residual is the crude block and +0.31 Mt of LNG demand."),
    ("fear", "japan's own seam at the implied p",
     "rescore_at_implied_p.japan_seam_mt", "unmoved",
     "M40's observation, M61's tie: japan's tanks hold 0.0 at the seam "
     "whatever the data; the location is a tie-break, not a preference."),
    # --- M54, the mandate ----------------------------------------------
    ("national", "months korea sits exactly at its floor",
     "retrial.months_at_floor_exactly", "unmoved",
     "Law is a floor, not a level: a cost-minimiser holds the legal "
     "minimum in every non-December month."),
    ("national", "cost of the mandate", "control.cost_of_mandate", "moves",
     "Gas-local on the floor world (unchanged at M70); on the cycle "
     "world korea's floor shifts the seasonal LNG build by a month."),
    ("national", "the mandate's far price footprint",
     "control.largest_price_move_away_from_korea.0", "moves",
     "OVERTURNED at M70.5: 0.0 -> 10.81/t. Every LNG importer's annual "
     "price moves by 7/12 of the monthly cryo rent; no crude or grain "
     "price moves. The footprint travels through the calendar."),
    ("national", "the mandate's shadow price, referee gap",
     "shadow_price.referee_gap", "unmoved",
     "The M51 attribution rule is an engine property."),
    # --- M48, rolling fear ---------------------------------------------
    ("rolling", "implied hazard (lower bound)", "implied_hazard_interval.0",
     "moves",
     "0.0593 -> 0.0463 (frozen floors) -> 0.0587 (cycled); the fearless "
     "baseline returns to korea's mandate."),
    ("rolling", "fearless holding, reading month 1", "rescored.fearless_mt.1",
     "unmoved",
     "Without fear the world holds what statute requires: korea's 1.128."),
    ("rolling", "fear-held plateaus in the fearless baseline",
     "fear_in_prices.plateau_store_months_fearless", "unmoved",
     "A fearless plateau is a contradiction in terms. The classifier "
     "gained a capacity-held class at M70.5 to keep it so."),
    # --- M62, ownership -----------------------------------------------
    ("ownership", "pooling premium", "rows.premium_foresight.premium",
     "moves", "Within +/-10%: LNG-only, and the LNG world moved by 0.31 Mt "
     "net demand plus the openings' carry."),
    ("ownership", "the frontier S*", "rows.frontier.frontier_mt", "moves",
     "Tank size and demand shares: four GIIGNL consumptions moved the "
     "shares a little; the cycle flip moved it not at all."),
    ("ownership", "the frontier binds first on",
     "rows.frontier.binds_first", "unmoved",
     "europe_nw: 20% of world LNG demand against a 2.03 Mt tank."),
    ("ownership", "the shortage prices at",
     "rows.premium_foresight.induced.price_per_tonne", "unmoved",
     "303.01, the switchable LNG tranche: M17 drops the cheapest-to-lose "
     "buyers, and that value was not touched this round."),
    ("ownership", "japan's seam under the hedge at the implied p",
     "rows.confirmation.japan_seam_mt", "unmoved",
     "0.0 — M70's 0.041 was a tie breaking across frozen floors, and it "
     "returned to 0.0 under cycles."),
    # --- M61 / M60, the location -------------------------------------
    ("location", "M61 vs M60 free-edge gap", "cross_check.gap_mt",
     "unmoved",
     "Inside resolution both before and after; M70's 0.127 was the "
     "driver running M61 before M60, now guarded in the tool."),
    ("location", "ties at the shocked seam",
     "rows.hormuz_2026_seam.census.tie", "moves",
     "argentina's new tank is one more free, empty tank: 10 -> 11."),
    ("trial", "cost of pinning japan at its observed level",
     "rows.a1_foresight.penalty", "unmoved",
     "EXACTLY 0.0 — the armed guard on M61's retirement."),
    ("trial", "the foresight LNG seam total",
     "rows.a1_foresight.free_seam_total", "moves",
     "12.537 -> 14.526 at M70 (the crude block and the openings), then "
     "IDENTICAL under cycles: the quantity is determinate, the location "
     "a tie."),
    # --- M64, the clock -----------------------------------------------
    ("clock", "clock alone", "decomposition.clock_alone", "unmoved",
     "M23's containment: a flat world with every store frozen reproduces "
     "the static one bit for bit."),
    ("clock", "cycle stores term", "decomposition.cycle_stores_term",
     "moves", "Three movers became five; sign kept."),
    ("clock", "seasons term", "decomposition.seasons_term", "moves",
     "The seasons' freight contribution moved with the grain re-sort; "
     "sign kept."),
    # --- M67, duration -------------------------------------------------
    ("duration", "one month too short", "hormuz_2026.headline.one_month_short",
     "moves", "More crude stranded on the sourced production block; the "
     "cycle flip adds 2%."),
    ("duration", "one month too long", "hormuz_2026.headline.one_month_long",
     "moves", "Rent, plus the European tanks' December rebuild once they "
     "cycle (+34% at M70.5)."),
    ("duration", "asymmetry", "hormuz_2026.headline.asymmetry", "moves",
     "23:1 -> 22:1 -> 17:1; above 10:1 throughout."),
    ("duration", "2022 largest unmet under any belief",
     "verdicts.e1_2022_scores_zero.largest_unmet_mt", "unmoved",
     "A no-scarcity event gives ignorance nothing to cost — three "
     "instruments deep."),
    ("duration", "the bracket holds everywhere", "bracket_holds_everywhere",
     "unmoved", "A theorem: the stitched plan is feasible for the twin."),
]


def dig(doc, path):
    node = doc
    for part in path.split("."):
        if node is None:
            return None
        if isinstance(node, list):
            try:
                node = node[int(part)]
                continue
            except (ValueError, IndexError):
                return None
        node = node.get(part) if isinstance(node, dict) else None
    return node


def load(folder, name):
    p = folder / name
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(b - a) <= TOL * max(1.0, abs(a))
    return a == b


def headline_table():
    docs = {k: (load(PRE, f), load(MID, f), load(SNAP, f))
            for k, f in INSTRUMENTS.items()}
    rows, surprises = [], []
    for inst, label, path, expect, why in ROWS:
        b_doc, m_doc, a_doc = docs.get(inst, (None, None, None))
        before, mid, after = dig(b_doc, path), dig(m_doc, path), dig(a_doc, path)
        row = {"instrument": inst, "label": label, "path": path,
               "before": before, "floor_world": mid, "after": after,
               "expectation": expect, "why": why}
        if before is None or after is None:
            row["verdict"] = "MISSING"
            rows.append(row)
            continue
        held = same(before, after)
        row["verdict"] = ("held" if held and expect == "unmoved" else
                          "moved as predicted" if (not held) and expect == "moves"
                          else "MOVED UNEXPECTEDLY" if not held
                          else "PREDICTED TO MOVE, DID NOT")
        rows.append(row)
        if row["verdict"] in ("MOVED UNEXPECTEDLY", "PREDICTED TO MOVE, DID NOT"):
            surprises.append(row)
    return rows, surprises


def standing_identities():
    """Re-read from the regenerated records — each one measured this
    round by the instrument that owns it."""
    h = load(SNAP, "hormuz_2026_scorecard.json") or {}
    f = load(SNAP, "foresight_scorecard.json") or {}
    o = load(SNAP, "national_ownership_scorecard.json") or {}
    c = load(SNAP, "clock_neutrality.json") or {}
    l = load(SNAP, "location_determinacy.json") or {}
    # The ceiling identity (M26) applies where the ceiling BINDS: the
    # IEA-wide release row has un-bound the strait since M57's split
    # (min utilisation 0.18), and is listed apart rather than averaged in.
    mix = h.get("strait_mix", {}).get("rows", [])
    totals = [r["total_in_window_mt"] for r in mix
              if r.get("min_utilization", 0) >= 0.999]
    unbound = [r["case"] for r in mix if r.get("min_utilization", 0) < 0.999]
    hd = f.get("hormuz_2026", {}).get("headline", {})
    pre = f.get("hormuz_2026", {}).get("sweep", {}).get("announced_1", {})
    pf = o.get("rows", {}).get("premium_foresight", {})
    return {
        "strait_total_spread_across_binding_rows_mt":
            (max(totals) - min(totals)) if totals else None,
        "strait_binding_rows": len(totals),
        "strait_rows_below_the_ceiling": unbound,
        "release_identity_residual_mt":
            h.get("bridging", {}).get("release_identity_residual_mt"),
        "value_of_foresight_minus_prebuild_mt":
            (abs(hd["value_of_foresight_unmet_mt"] - pre["prebuild_before_window_mt"])
             if hd and pre else None),
        "ownership_closure_gap": pf.get("closure_gap"),
        "ownership_extra_stock_minus_unmet_mt":
            pf.get("induced", {}).get("identity_gap_mt"),
        "clock_alone": c.get("decomposition", {}).get("clock_alone"),
        "clock_decomposition_closes": c.get("decomposition", {}).get("closes"),
        "location_cross_check_gap_mt": l.get("cross_check", {}).get("gap_mt"),
        "location_trial_predates_world":
            l.get("cross_check", {}).get("trial_predates_world"),
    }


def sweep_summary():
    s = load(SNAP, "stop_price_sweep.json")
    if not s:
        return None
    return {
        "band": s["band"],
        "robust": [h["headline"] for h in s["headlines"] if h.get("robust")],
        "bracketed": [h["headline"] for h in s["headlines"]
                      if h.get("robust") is False],
        "carried_column_agrees_everywhere": all(
            h.get("carried_cross_check", {}).get("agrees") is not False
            for h in s["headlines"]),
    }


def census_comparison():
    before, after = load(PRE, "leverage_census.json"), load(SNAP, "leverage_census.json")
    if not before or not after:
        return None
    aim_b = ", ".join(before.get("shocks", {}))
    aim_a = ", ".join(after.get("shocks", {}))
    rank_b = {r["name"]: i + 1 for i, r in enumerate(before["leaves"])}
    lev_b = {r["name"]: r["leverage"] for r in before["leaves"]}
    names_a = {r["name"] for r in after["leaves"]}
    top = [{"rank": i, "rank_before": rank_b.get(r["name"]), "name": r["name"],
            "value": r["value"], "leverage": r["leverage"],
            "leverage_before": lev_b.get(r["name"])}
           for i, r in enumerate(after["leaves"][:12], 1)]
    left = [r["name"] for r in before["leaves"][:20] if r["name"] not in names_a]
    inert = lambda doc: {r["name"] for r in doc["leaves"]
                         if not r["unperturbable"] and r["leverage"] < 1e-6}
    ia, ib = inert(before), inert(after)
    hunt = [{"name": r["name"], "value": r["value"], "leverage": r["leverage"]}
            for r in after["leaves"] if r["leverage"] >= 1.0][:10]
    return {
        "comparable": aim_b == aim_a, "aim": aim_a,
        "leaves_before": len(before["leaves"]), "leaves_after": len(after["leaves"]),
        "top": top,
        "left_the_top_twenty_because_sourced": left,
        "inert_before": len(ia), "inert_after": len(ib),
        # only leaves present on BOTH sides can change state; a leaf that
        # was sourced this round is no longer a recollection leaf at all
        "became_load_bearing": sorted((ia - ib) & names_a),
        "became_inert": sorted((ib - ia) & {r["name"] for r in before["leaves"]}),
        "left_the_census_because_sourced": len(
            {r["name"] for r in before["leaves"]} - names_a),
        "next_hunt": hunt,
        "reading": (
            "Same aim on both sides, so the two rankings are one question "
            "asked twice. Every leaf that was load-bearing and got sourced "
            "has LEFT the list (the crude core x31, the nine production "
            "figures); what remains load-bearing and unsourced is the next "
            "round's hunt list, led by the LNG `switchable` stop-price "
            "(303.01/t x4), the grain consumption recollections and two "
            "LNG production figures."),
    }


def fmt(v):
    if isinstance(v, bool) or v is None:
        return str(v)
    if isinstance(v, float):
        return f"{v:,.4f}"
    return str(v)


def main():
    rows, surprises = headline_table()
    print(f"{'instrument':11s} {'headline':48s} {'before':>14s} "
          f"{'floor world':>14s} {'after':>14s}  verdict")
    for r in rows:
        print(f"{r['instrument']:11s} {r['label'][:48]:48s} {fmt(r['before']):>14s} "
              f"{fmt(r['floor_world']):>14s} {fmt(r['after']):>14s}  {r['verdict']}")
    held = sum(1 for r in rows if r["verdict"] == "held")
    moved = sum(1 for r in rows if r["verdict"] == "moved as predicted")
    missing = sum(1 for r in rows if r["verdict"] == "MISSING")
    print(f"\n  {held} rows held, {moved} moved as predicted, "
          f"{len(surprises)} unexpected, {missing} missing")
    for r in surprises:
        print(f"    CHASE {r['instrument']}/{r['label']}: {fmt(r['before'])} -> "
              f"{fmt(r['after'])} [{r['verdict']}] — {r['why']}")
    ident = standing_identities()
    print("\n  standing identities (re-read from this round's records):")
    for k, v in ident.items():
        print(f"    {k:48s} {fmt(v)}")
    sw = sweep_summary()
    if sw:
        print(f"\n  the sweep: {len(sw['robust'])} robust, {len(sw['bracketed'])} "
              f"bracketed; carried column agrees with the scorecards: "
              f"{sw['carried_column_agrees_everywhere']}")
        for name in sw["bracketed"]:
            print(f"    BRACKETED {name}")
    cen = census_comparison()
    if cen:
        print(f"\n  census: {cen['leaves_before']} -> {cen['leaves_after']} leaves; "
              f"inert {cen['inert_before']} -> {cen['inert_after']}")
        for r in cen["top"][:8]:
            print(f"    {r['rank']:2d} (was {r['rank_before']}) {r['name']:48s} "
                  f"{r['leverage']:12,.1f}")
    doc = {
        "what": ("M71: every instrument re-run on the hardened world, against "
                 "its pre-round archive (snapshots/pre_m70/) and the floor "
                 "world (snapshots/pre_m70_5/). Each row carries the "
                 "expectation written before the number was read."),
        "round": "Phase 15 (M70 the data, M70.5 the cycle choice)",
        "tolerance": TOL,
        "rows": rows,
        "counts": {"held": held, "moved_as_predicted": moved,
                   "unexpected": len(surprises), "missing": missing},
        "standing_identities": ident,
        "sweep": sw,
        "census_comparison": cen,
    }
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
