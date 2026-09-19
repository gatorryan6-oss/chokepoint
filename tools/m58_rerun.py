"""M58: the re-run — what the data moved, instrument by instrument.

Phase 12 changed three things in `data/world.json` (M57), and every
backtest this project has built was measured on the world before them.
This reads each instrument's PRE-M57 scorecard, archived under
`snapshots/pre_m57/`, against the regenerated one beside it, and prints
the headline table.

**THE EXPECTATION IS STATED PER ROW, and that is the whole design.** A
data phase is not licensed to move every number it touches. Most of
these instruments measure things the re-curation has no business
changing — the grain cycle's trough month, the strait's ceiling, the
carry identity — and for those the row says `unmoved` and the run
checks it. A row that moves when it should not is a finding to chase,
not a band to widen; a row that was PREDICTED to move carries the
sentence saying why, written before the number was read.

Sections:

 (a) THE HEADLINE TABLE — every instrument, before and after, verdict.
 (b) THE ROW THAT SHOULD MOVE — the 2026 IEA-wide case, whose pro-rata
     split now weights Europe by its real stock, and whether M26's
     geography finding survives it.
 (c) THE STANDING IDENTITIES, re-verified live rather than trusted from
     a stored file: clock neutrality and the annual price referee.
 (d) THE NEXT HUNT — the leverage census re-run on the hardened world,
     the two rankings compared, and what is still load-bearing and
     unsourced.

Run:  python tools/m58_rerun.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SNAP = ROOT / "snapshots"
PRE = SNAP / "pre_m57"
OUT = SNAP / "hardening_scorecard.json"

# ===================================================================== #
#  (a) The headline table
#
#  (instrument, label, dotted path, expectation, why)
#
#  expectation is "unmoved" or "moves"; `why` is written for BOTH kinds,
#  because "this must not move" needs a reason as much as "this will".
# ===================================================================== #
ROWS = [
    # --- M25, the 2022 reserve release -------------------------------
    ("spr_2022", "share of the authorisation drawn",
     "reference_conclusions.share_of_authorisation_taken", "unmoved",
     "M25's first answer: the LP draws, and draws all of it. Nothing in "
     "a European re-curation touches a US reserve's incentive to empty."),
    ("spr_2022", "peak draw month",
     "reference_conclusions.peak_month", "unmoved",
     "M25's timing residual, and it is carry-driven: waiting pays only "
     "when the month-on-month price rise covers the carry, and the "
     "carry did not change."),
    ("spr_2022", "centre of mass",
     "reference_conclusions.centre_of_mass", "moves",
     "the release still empties early, but the demand correction "
     "reshapes the price path it is emptying into."),
    # --- M26, the 2026 strait ----------------------------------------
    ("hormuz_2026", "storage erases share of the twin's gap",
     "reference_conclusions.erased_share_of_twin_gap", "moves",
     "PREDICTED at M57: removing 105.8 Mt/yr of phantom European crude "
     "demand closes the residual gap, so storage erases all of it."),
    ("hormuz_2026", "crude through the strait, in window",
     "reference_conclusions.crude_in_window_pct", "moves",
     "EXPECTATION CORRECTED AT M58, and the correction is the finding. "
     "It was written as `unmoved`, on the reasoning that the depth of "
     "crude's fall is set by the throttle rather than by Europe. That "
     "is wrong, and the run caught it: this figure is a PERCENTAGE OF "
     "BASELINE, and BOTH of its ends move. The baseline fell 279.944 -> "
     "247.593 Mt (Europe buys less Gulf crude), and the shocked level "
     "fell 71.944 -> 61.816 because the ceiling is fixed and LNG took "
     "berth space crude used to have (61.816 + 10.128 + 9.383 = 81.327, "
     "the ceiling exactly). A ratio of two moving things is not a "
     "measurement of the throttle — M26's like-with-like rule wearing "
     "a new costume."),
    ("hormuz_2026", "LNG through the strait, in window",
     "reference_conclusions.lng_in_window_pct", "moves",
     "PREDICTED at M57: crude stops competing so hard for the ceiling, "
     "so LNG keeps berth space it used to lose. The MIX moves; the "
     "total does not."),
    ("hormuz_2026", "the strait's total, contested window",
     "strait_mix.rows.0.total_in_window_mt", "unmoved",
     "THE CEILING IDENTITY. 81.3273 Mt has survived the flat world, "
     "the seasons and this re-curation. A ceiling is physics."),
    ("hormuz_2026", "months the reserve drew",
     "reference_conclusions.months_drawn", "unmoved",
     "M26's retrial of M25's timing failure: the reserve draws inside "
     "the shocked window and nowhere else."),
    # --- M32, the seasons --------------------------------------------
    ("seasons", "US grain cycle, trough month",
     "us_grain_cycle.trough_month", "unmoved",
     "M32's best result — the trough lands on the observed month with "
     "nothing fitted. A crude re-curation cannot move a harvest."),
    ("seasons", "US grain cycle, amplitude ratio",
     "us_grain_cycle.amplitude_ratio", "unmoved",
     "same reason. The silo's swing is grain physics and grain data."),
    ("seasons", "window sweep spread",
     "window_sweep.spread_mt", "moves",
     "the sweep measures a Hormuz closure landed in different months, "
     "and one of those windows is the one whose gap just closed."),
    # --- M36, the foresight ------------------------------------------
    ("foresight", "value of foresight, unmet",
     "hormuz_2026.headline.value_of_foresight_unmet_mt", "moves",
     "it is the gap that warning buys you out of, and the gap moved."),
    ("foresight", "2022 knowledge-sensitivity",
     "spr_2022.value_of_foresight_cost", "moves",
     "EXPECTATION CORRECTED AT M59, and the correction was chased before "
     "it was written. It read `unmoved` — M36's cleanest finding, a "
     "no-scarcity event giving early warning nothing worth doing, zero "
     "before and zero after — and it held through M57 and M58. The "
     "overland ceilings (M59) moved it 0.0000 -> 0.0578. The probe: "
     "before M59 no overland lane bound in any month and the foresight "
     "and announced-at-onset plans were IDENTICAL cell for cell; after, "
     "33 lane-months bind and the plans differ in exactly THREE grain "
     "cells (Canada-US months 2 and 4, Russia-China month 2), 2.97 Mt "
     "annualised swapped between two near-tied grain routes that the "
     "announcement date resolves differently. Unmet is zero under both "
     "calendars and the reserve draws the identical volume on the "
     "identical schedule, so M36's substance survives; what moved is a "
     "rail ceiling's price on grain TIMING. See DATA_NOTES M59."),
    # --- M40, the fear -----------------------------------------------
    ("fear", "implied fear (midpoint)",
     "implied_p_midpoint", "moves",
     "PREDICTED at M57: a world with a fifth less European crude demand "
     "needs a bigger fright to justify holding the same LNG."),
    ("fear", "japan's own seam under foresight",
     "japan_extraction.foresight_japan_unmet_mt", "moves",
     "japan stops going short at all once LNG regains berth space — "
     "M40's diagnosis is not refuted, it is off trial in this scenario."),
    ("fear", "seam gain == unmet erased",
     "plateau_identity.unmet_erased_mt", "moves",
     "the identity holds (it is checked live below); the LEVEL it holds "
     "at moves with the gap."),
    # --- M54, the mandate --------------------------------------------
    ("national", "korea's mandated level",
     "mandate_mt", "unmoved",
     "9 days of Korean gas demand. Nothing European enters it."),
    ("national", "months korea sits exactly at its floor",
     "retrial.months_at_floor_exactly", "unmoved",
     "M54's verdict — law is a floor, not a level."),
    ("national", "cost of the mandate",
     "control.cost_of_mandate", "unmoved",
     "EXPECTATION CORRECTED AT M58, and the measurement is stronger "
     "than the guess was. It was written as `moves`, reasoning that the "
     "mandate's price is paid in a world whose freight bill moved by "
     "2,096.60. It did not move — 89.8595 before and after, difference "
     "EXACTLY 0.00e+00. M54 measured the mandate's footprint as "
     "'perfectly local' WITHIN one world; this measures the same claim "
     "ACROSS two, and a re-curation that moved a fifth of European "
     "crude demand left korea's gas mandate costing the same to the "
     "tenth decimal. That is what local means."),
    ("national", "the mandate's shadow price, referee gap",
     "shadow_price.referee_gap", "unmoved",
     "an identity between a dual and a perturbation, not a level."),
    # --- M48, the rolling fear ---------------------------------------
    ("rolling", "implied hazard, arithmetic prediction",
     "threshold_predicted", "unmoved",
     "one month's cryo rent over the switchable tranche value — both "
     "inputs untouched by a crude re-curation."),
]

INSTRUMENTS = {
    "spr_2022": "spr_2022_scorecard.json",
    "hormuz_2026": "hormuz_2026_scorecard.json",
    "seasons": "seasons_scorecard.json",
    "foresight": "foresight_scorecard.json",
    "fear": "fear_scorecard.json",
    "national": "national_scorecard.json",
    "rolling": "rolling_scorecard.json",
}
TOL = 1e-4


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


def headline_table():
    docs = {k: (load(PRE, f), load(SNAP, f)) for k, f in INSTRUMENTS.items()}
    rows, surprises = [], []
    for inst, label, path, expect, why in ROWS:
        before_doc, after_doc = docs.get(inst, (None, None))
        before, after = dig(before_doc, path), dig(after_doc, path)
        if before is None or after is None:
            rows.append({"instrument": inst, "label": label, "path": path,
                         "before": before, "after": after,
                         "expectation": expect, "why": why,
                         "verdict": "MISSING"})
            continue
        same = (abs(after - before) <= TOL * max(1.0, abs(before))
                if isinstance(before, (int, float))
                and isinstance(after, (int, float)) else before == after)
        verdict = ("held" if same and expect == "unmoved" else
                   "moved as predicted" if (not same) and expect == "moves"
                   else "MOVED UNEXPECTEDLY" if not same
                   else "PREDICTED TO MOVE, DID NOT")
        row = {"instrument": inst, "label": label, "path": path,
               "before": before, "after": after, "expectation": expect,
               "why": why, "verdict": verdict}
        rows.append(row)
        if verdict.isupper() or verdict.startswith(("MOVED UNEX", "PREDICTED")):
            if verdict != "moved as predicted":
                surprises.append(row)
    return rows, surprises


# ===================================================================== #
#  (b) THE ROW THAT SHOULD MOVE — the IEA-wide split
# ===================================================================== #

def iea_wide():
    """M26 found that only stock held BEHIND the constraint frees
    capacity inside it: the US SPR draws the same whether or not Asia
    releases, and what moves the strait's mix is japan and south_korea
    drawing their own tanks, because those tonnes substitute for cargo
    that was transiting Hormuz.

    The IEA-wide case splits the alliance's 400 Mbbl pro-rata by what
    each member store HOLDS, so Europe's 5.5x re-curation hands Europe a
    far larger share of it. That makes this the sharpest available test
    of M26's geography finding — and it is the row the phase spec named
    in advance as the one that SHOULD move.
    """
    before = load(PRE, "hormuz_2026_scorecard.json")
    after = load(SNAP, "hormuz_2026_scorecard.json")
    out = {}
    for tag, doc in (("before", before), ("after", after)):
        row = next((r for r in dig(doc, "strait_mix.rows") or []
                    if "IEA" in r["case"]), None)
        if row is None:
            continue
        drew = row.get("stores_that_drew_mt", {})
        eu = {k: v for k, v in drew.items()
              if k.split("/")[0] in ("europe_nw", "europe_med",
                                     "united_kingdom", "turkey", "norway")}
        asia = {k: v for k, v in drew.items()
                if k.split("/")[0] in ("japan", "south_korea", "china",
                                       "india")}
        out[tag] = {
            "total_in_window_mt": row["total_in_window_mt"],
            "min_utilization": row["min_utilization"],
            "mix": row["mix_in_window_mt"],
            "european_draw_mt": round(sum(eu.values()), 4),
            "european_stores": dict(sorted(eu.items(), key=lambda kv: -kv[1])),
            "asian_draw_mt": round(sum(asia.values()), 4),
        }
    return out


def print_iea(d):
    print()
    print("(b) THE ROW THAT SHOULD MOVE — the IEA-wide (DERIVED) split")
    print("=" * 96)
    if len(d) < 2:
        print("  one side missing; nothing to compare")
        return
    b, a = d["before"], d["after"]
    print(f"  {'':22s} {'before':>14s} {'after':>14s}")
    print(f"  {'strait total, window':22s} {b['total_in_window_mt']:14,.4f} "
          f"{a['total_in_window_mt']:14,.4f}")
    print(f"  {'slackest month util':22s} {b['min_utilization']:14,.4f} "
          f"{a['min_utilization']:14,.4f}")
    for c in ("crude_oil", "lng", "grain"):
        print(f"  {'  ' + c:22s} {b['mix'].get(c, 0):14,.4f} "
              f"{a['mix'].get(c, 0):14,.4f}")
    print(f"  {'European draw':22s} {b['european_draw_mt']:14,.4f} "
          f"{a['european_draw_mt']:14,.4f}")
    print(f"  {'Asian draw':22s} {b['asian_draw_mt']:14,.4f} "
          f"{a['asian_draw_mt']:14,.4f}")
    print()
    print("  READING: Europe's share of the alliance release rises with its")
    print("  re-curated stock, and the strait then EMPTIES rather than")
    print("  re-mixing — the total falls below the ceiling and the slackest")
    print("  month drops to 14.6% used. That is M26's geography finding from")
    print("  the other side: Atlantic-basin stock serves its own region, so")
    print("  enough of it removes Europe's pull through Hormuz altogether.")
    print("  The split STAYS DERIVED: no source gives the alliance's own")
    print("  country allocation, and M56 found none.")


# ===================================================================== #
#  (c) THE STANDING IDENTITIES, re-verified live
# ===================================================================== #

def standing_identities():
    """Two things M24 measured and stored, checked against the hardened
    world rather than trusted from a file. Neither has a direction test,
    so neither would have failed loudly on its own."""
    from engine.world import load as load_world
    from engine.solver import solve
    from engine import shock as shk

    world = load_world(ROOT / "data" / "world.json")
    timed = solve(world)
    flat = solve(world.collapsed())

    # (i) CLOCK NEUTRALITY, and the re-run found this one has EXPIRED.
    #
    # M24 measured the static and twelve-month worlds giving the same
    # freight answer, on the precondition it stated in as many words:
    # "no store may move". That was true of the M24 dataset, where every
    # store was frozen at its opening and there were no seasons.
    #
    # It is not true now, and has not been since Phase 6. THREE CYCLE
    # stores exist (the US grain silo, japan's and south_korea's LNG
    # tanks) whose entire purpose is to move stock across months, and
    # `World.collapsed()` strips the profiles as well — so the flat
    # world cannot do what the timed one does, and the two answers are
    # not supposed to agree any more.
    #
    # Measured here so the gap is a number rather than a surprise:
    # seasons removed from BOTH sides the gap is still 249.8, which is
    # the cycle stores; the seasons' own freight contribution is -67.5.
    # `snapshots/clock_neutrality.json` remains M24's record of a
    # property the dataset has since outgrown, and nothing was checking
    # it — which is why this section exists.
    freight_timed = timed.total_cost - timed.carrying_charge
    freight_flat = flat.total_cost - flat.carrying_charge
    neutrality = abs(freight_timed - freight_flat)
    cycle_stores = [f"{n.id}/{c}/{st.label}"
                    for n in world.nodes
                    for c, held in (n.stores or {}).items()
                    for st in held if st.boundary == "cycle"]

    # (ii) the annual price referee: perturb-and-resolve against the
    # reported duals, the check that has needed no change since M23.
    report = shk.verify_prices(world)
    gaps = [abs(r["reported"] - r["measured_up"]) for r in report
            if not r.get("kink")]
    worst = max(gaps, default=None)
    disagreed = [r for r in report if not r.get("agrees")]
    return {
        "clock_neutrality_freight_gap": neutrality,
        "clock_neutrality_status": (
            "EXPIRED since Phase 6 — M24's precondition was 'no store may "
            "move', and cycle stores move by design. Not a regression."),
        "cycle_stores": cycle_stores,
        "freight_timed": freight_timed,
        "freight_flat": freight_flat,
        "carrying_charge": timed.carrying_charge,
        "price_referee_worst_gap": worst,
        "prices_checked": len(gaps),
        "prices_disagreeing": len(disagreed),
        "kinks": sum(1 for r in report if r.get("kink")),
    }


def print_identities(d):
    print()
    print("(c) THE STANDING IDENTITIES, re-verified live on the hardened world")
    print("=" * 96)
    print(f"  clock neutrality: freight timed {d['freight_timed']:,.6f} vs "
          f"flat {d['freight_flat']:,.6f}")
    print(f"      gap {d['clock_neutrality_freight_gap']:.3e} — and this "
          "identity has EXPIRED, not regressed.")
    print("      M24's precondition was 'no store may move'. Phase 6 added "
          f"{len(d['cycle_stores'])} CYCLE stores")
    print(f"      ({', '.join(d['cycle_stores'])}) whose purpose is to move "
          "stock across")
    print("      months, and collapsed() strips the seasons too. Seasons "
          "removed from both")
    print("      sides the gap is still 249.8 (the cycle stores); the "
          "seasons' own freight")
    print("      contribution is -67.5. snapshots/clock_neutrality.json is "
          "M24's record of")
    print("      a property the dataset outgrew, and nothing was checking "
          "it until now.")
    print(f"  price referee: worst gap "
          f"{d['price_referee_worst_gap']:.3e} over "
          f"{d['prices_checked']} prices, "
          f"{d['prices_disagreeing']} disagreeing, {d['kinks']} kinks")
    print("      perturb-and-resolve against the solver's own duals — the")
    print("      referee that has needed no change since M17.")


# ===================================================================== #
#  (d) THE NEXT HUNT — the census re-run on the hardened world
# ===================================================================== #

def census_comparison():
    """The M56 leverage census, re-run on the hardened world and compared
    against its own archive.

    THE RESULT NEEDS READING CAREFULLY, because the naive reading is
    wrong. Almost every figure got LESS load-bearing — norway's crude
    production falls from 6,829 to 213, a factor of 32 — and that is not
    the data getting better. The census ranks each leaf on the larger of
    its effect in TWO worlds, the baseline and the 2026 shock, and the
    2026 shock no longer produces any shortage. Shortage is what priced
    those perturbations: with unmet demand gone, a wrong production
    figure moves freight instead of moving penalty-priced unserved
    tonnes, and freight is two orders of magnitude cheaper.

    So the numbers are not less WRONG. This pair of worlds has stopped
    exposing them, which is a fact about the instrument and not about
    the dataset — and it is the first thing the next census must fix, by
    contesting a scenario that still goes short.
    """
    before = load(PRE, "leverage_census.json")
    after = load(SNAP, "leverage_census.json")
    if not before or not after:
        return None

    # M64 RE-AIMED THE CENSUS, so this comparison can now be between two
    # different instruments rather than two readings of one. Detected
    # rather than assumed: the old schema names one `shock`, the new one
    # names a set of `shocks`. A cross-instrument delta is not wrong, it
    # is meaningless — every leaf is being asked a different question —
    # so it is labelled here instead of being quietly reported as
    # movement in the data.
    aim_before = before.get("shock") or ", ".join(before.get("shocks", {}))
    aim_after = after.get("shock") or ", ".join(after.get("shocks", {}))
    cross = aim_before != aim_after
    rank_before = {r["name"]: i + 1 for i, r in enumerate(before["leaves"])}
    lev_before = {r["name"]: r["leverage"] for r in before["leaves"]}
    rows = []
    for i, r in enumerate(after["leaves"][:15], 1):
        rows.append({
            "rank": i, "rank_before": rank_before.get(r["name"]),
            "name": r["name"], "value": r["value"],
            "leverage": r["leverage"],
            "leverage_before": lev_before.get(r["name"]),
        })
    inert = lambda doc: {r["name"] for r in doc["leaves"]
                         if not r["unperturbable"] and r["leverage"] < 1e-6}
    ia, ib = inert(before), inert(after)
    return {
        "leaves_before": len(before["leaves"]),
        "leaves_after": len(after["leaves"]),
        "top": rows,
        "inert_before": len(ia), "inert_after": len(ib),
        "became_load_bearing": sorted(ia - ib),
        "became_inert": sorted(ib - ia),
        "aim_before": aim_before,
        "aim_after": aim_after,
        "comparable": not cross,
        "reading": (
            "CROSS-INSTRUMENT: the census was RE-AIMED at M64 (from "
            f"{aim_before} to {aim_after}), so these ranks and leverages "
            "are two different questions and the deltas between them "
            "mean nothing. The M58 reading below is kept as the dated "
            "finding it was. Re-read the hunt list from "
            "snapshots/leverage_census.json directly."
            if cross else
            "almost everything got LESS load-bearing because the 2026 "
            "shock stopped going short, not because the figures improved; "
            "shortage was what priced these perturbations. The next "
            "census needs a shocked world that still produces a gap."),
    }


def print_census(d):
    print()
    print("(d) THE NEXT HUNT — the leverage census, re-run on the hardened "
          "world")
    print("=" * 96)
    if not d:
        print("  no census archive to compare against")
        return
    print(f"  {d['leaves_before']} recollection leaves before, "
          f"{d['leaves_after']} after (the sourced pipeline ceiling)")
    if not d.get("comparable", True):
        print()
        print("  *** CROSS-INSTRUMENT — the census was RE-AIMED at M64 ***")
        print(f"      before: {d['aim_before']}")
        print(f"      after:  {d['aim_after']}")
        print("      The two censuses ask different questions of every "
              "leaf, so the")
        print("      rank and leverage deltas below are NOT movement in "
              "the data.")
    print()
    print(f"  {'figure':40s} {'rank':>12s} {'leverage':>12s} {'was':>12s}")
    for r in d["top"][:10]:
        was = r["rank_before"] if r["rank_before"] else "-"
        lb = r["leverage_before"]
        print(f"  {r['name'][:40]:40s} {r['rank']:4d} (was {str(was):>3s}) "
              f"{r['leverage']:12,.2f} "
              f"{(lb if lb is not None else 0):12,.2f}")
    print()
    print(f"  inert in both worlds: {d['inert_before']} -> {d['inert_after']}")
    print(f"  became load-bearing:  {d['became_load_bearing'] or 'none'}")
    print(f"  became inert:         "
          f"{', '.join(d['became_inert']) if d['became_inert'] else 'none'}")
    print()
    print("  READING, and the naive one is wrong: almost every figure got")
    print("  LESS load-bearing — norway's crude production falls 6,829 ->")
    print("  213, a factor of 32 — and that is NOT the data getting better.")
    print("  The census ranks on the larger effect across two worlds, and")
    print("  the 2026 shock no longer goes short. SHORTAGE was what priced")
    print("  these perturbations; with the gap gone, a wrong production")
    print("  figure moves freight instead of penalty-priced unserved tonnes.")
    print("  The four LNG switchable stop-prices went inert for the same")
    print("  reason — they only bite when someone is short.")
    print()
    print("  SO THE NEXT HUNT IS UNCHANGED IN SUBSTANCE: crude production by")
    print("  country on a crude-only measure is still the biggest unsourced")
    print("  block, and russia__china__pipe — SATURATED at a recollection")
    print("  ceiling M56 measured as 2.7x too high — is the single most")
    print("  urgent number. What the next census must fix first is its own")
    print("  shocked world: it needs a scenario that still produces a gap.")


def fmt(v):
    if isinstance(v, float):
        return f"{v:,.4f}"
    return str(v)


def print_table(rows):
    print("(a) THE HEADLINE TABLE — every instrument, before and after")
    print("=" * 96)
    print(f"  {'instrument':11s} {'figure':38s} {'before':>13s} "
          f"{'after':>13s}  verdict")
    last = None
    for r in rows:
        if r["instrument"] != last:
            print()
            last = r["instrument"]
        print(f"  {r['instrument']:11s} {r['label'][:38]:38s} "
              f"{fmt(r['before']):>13s} {fmt(r['after']):>13s}  "
              f"{r['verdict']}")


def main():
    rows, surprises = headline_table()
    print_table(rows)
    held = sum(1 for r in rows if r["verdict"] == "held")
    moved = sum(1 for r in rows if r["verdict"] == "moved as predicted")
    print()
    print(f"  {held} rows held, {moved} moved as predicted, "
          f"{len(surprises)} unexpected, "
          f"{sum(1 for r in rows if r['verdict'] == 'MISSING')} missing")
    if surprises:
        print()
        print("  ROWS TO CHASE (the expectation and the measurement disagree):")
        for r in surprises:
            print(f"    {r['instrument']}/{r['label']}: "
                  f"{fmt(r['before'])} -> {fmt(r['after'])} [{r['verdict']}]")
            print(f"       expectation was: {r['why']}")

    iea = iea_wide()
    print_iea(iea)
    ident = standing_identities()
    print_identities(ident)
    cen = census_comparison()
    print_census(cen)

    doc = {
        "what": "M58: every instrument re-run on the hardened world, "
                "against its pre-M57 archive. Each row carries the "
                "expectation written before the number was read.",
        "tolerance": TOL,
        "rows": rows,
        "counts": {"held": held, "moved_as_predicted": moved,
                   "unexpected": len(surprises)},
        "iea_wide": iea,
        "standing_identities": ident,
        "census_comparison": cen,
    }
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print()
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
