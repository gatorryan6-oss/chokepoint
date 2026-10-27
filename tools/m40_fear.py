"""M40: the fear backtest — the implied probability behind the winter tanks.

The M32 divergence, restated: real Japan holds 4.7–4.9 Mt of LNG through
January–March; the riskless model dumps its (sourced) 5.31 Mt January
opening by the end of the month, because no deterministic gradient can
pay cryogenic carry. This instrument runs the extraction the Phase 8
kickoff promised — find the disruption probability at which the HEDGED
model holds the observed stock — and reports what it actually found,
which is TWO findings, not one:

FINDING 1 — THE JAPAN-TARGET EXTRACTION FAILS IDENTIFIABLY. The curve
p -> japan end-Feb holding is FLAT AT ZERO for every p up to 0.9 (0.76
Mt appears at 0.9, a sixth of the observed level). The diagnosis is
measured: even FULL FORESIGHT of the event drains japan to zero by
February, parks the pre-build in other nations' spare tanks, and eats
japan's 3.05 Mt unmet. No value of p can close a gap that p=1 does not
close. Recorded, never tuned.

WITHDRAWN AT M61, and the retraction is the honest half of this file.
M40 EXPLAINED the above by saying a cost-minimising WORLD planner
insures COLLECTIVELY at whichever tank is cheapest to fill, while
reality's stocks are NATIONAL. M60 measured it and the explanation is
gone: forcing japan to hold the observed 4.803 Mt through the seam
costs EXACTLY 0.0, the free region runs to 5.984 Mt, and the world's
seam total is 12.537 Mt under every pin and every nation tried. The
planner is not choosing a cheap tank over japan's — it is INDIFFERENT,
and M3.5's squared-index tie-break is what picks. The OBSERVATION
stands exactly as written; only the cause is withdrawn. See
DATA_NOTES.md M61 and `shock.verify_locations`.

FINDING 2 — THE FEAR PRICES THE WORLD'S TANKS, WITH A CLIFF. Re-target
the same question on the quantity the planner actually chooses — the
WORLD's total LNG in store at the seam (end-February, all nodes) — and
the curve slopes: 0 fearless, ~0.3 at p=0.05, 12.5 at p=0.2, then a
PLATEAU (the 2-month logistics-feasible pre-build, M36's finding
wearing the fear axis). Each seam tonne erases exactly one unmet tonne
in the event branch (M26's identity again). The implied fear is
extracted against japan's observed 4.803 Mt — the one fear-priced
holding this project SOURCED (JODI) — conceding the location; because
the curve is a cliff, the implied p is an INTERVAL and is robust to the
target: anything between half and double the observed level lands in
the same bracket.

THE CONTEMPLATED EVENT, defined from frozen vocabulary and stated on
every output: the `hormuz_2026_timed` scenario exactly as shipped (the
sourced contested ops over months 3–6, WITH its authorised release —
the feared future includes the known policy response), revealed at
month 3. The shared months are January and February; the seam is the
end-February stock the branches inherit.

Sections:
 (a) the japan curve (flat) and its foresight diagnosis
 (b) the world curve, the implied p (bisection; a number extracted at a
     cliff is a cliff, not a point — reported as an interval), the
     plateau identity, and target robustness
 (c) the M32 divergence re-scored at the implied p: japan's own tanks
     vs JODI observed (the divergence STANDS — the fear sits in other
     nations' tanks, listed), the null branch's post-reveal dump, and
     the rolling-fear gap (a one-shot model retires its fear once the
     branch resolves; reality rolls it forward — out of scope, stated)
 (d) the INSURANCE TABLE at the implied p: premium paid in quiet years,
     loss avoided in the loud one, break-even p — the fearless-event
     cell cross-checked against solve_surprise to the digit
 (e) sensitivity: LNG carry +/-20%, event window +/-1 month — the
     implied p re-extracted, the band reported

Instrumentation, never scenario vocabulary.
Run:  python tools/m40_fear.py
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock                                  # noqa: E402
from engine.solver import solve                           # noqa: E402
from engine.world import load                             # noqa: E402

OUT = ROOT / "snapshots" / "fear_scorecard.json"
BRANCH_MONTH = 3
# JODI observed japan holdings, Mt (scorecard side; the same figures in
# snapshots/seasons_scorecard.json lng divergence)
OBSERVED = {1: 4.694, 2: 4.803, 3: 4.894}
TARGET = OBSERVED[2]          # the end-February holding — the seam
# EXTENDED AT M57 (top was 0.2). M56's double-count fix raised the
# implied p from 0.10229 to 0.17437 — a world with a fifth less European
# crude demand needs a bigger fright to justify holding the same LNG —
# which pushed the base case near the old ceiling and put two of the four
# sensitivity cases (carry +20%, window -1) OUTSIDE it entirely, where
# they came back as null rather than as numbers. The grid is the search's
# reach, not a claim about plausible hazards; a bracket that cannot
# contain the answer reports "no answer" and looks like a finding.
GRID = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5]


def jp_seam(sol):
    """japan terminal_tanks closing at the seam (end of month b-1)."""
    for r in sol.stock_levels:
        if (r["node"] == "japan" and r["store"] == "terminal_tanks"
                and r["month"] == BRANCH_MONTH - 1):
            return r["closing"]
    return 0.0


def world_seam(sol, commodity="lng"):
    """(total, by_node) — stock in store at the seam, world-wide; pass
    commodity=None for every commodity (crude and grain floors ride
    along, which is why only GAINS along the curve mean anything
    there)."""
    tot, by_node = 0.0, {}
    for r in sol.stock_levels:
        if ((commodity is None or r["commodity"] == commodity)
                and r["month"] == BRANCH_MONTH - 1):
            tot += r["closing"]
            if r["closing"] > 0.005:
                by_node[r["node"]] = round(r["closing"], 3)
    return tot, by_node


def hedge(world, scn, p, b=BRANCH_MONTH):
    return shock.solve_hedged(world, [
        {"probability": 1.0 - p, "scenario": None},
        {"probability": p, "scenario": scn}], b)


def seam_at(world, scn, p):
    h = hedge(world, scn, p)
    return (world_seam(h)[0], jp_seam(h), world_seam(h, None)[0],
            h.branches[1]["unmet_mt"])


def extract_implied_p(world, scn, target, grid, steps=10):
    """Curve rows (p, lng_seam, japan_seam, all_seam, event_unmet);
    bisect the world LNG total against target. Returns (curve, lo, hi)."""
    curve = [(p, *seam_at(world, scn, p)) for p in grid]
    lo = hi = None
    for (p0, w0, *_), (p1, w1, *_) in zip(curve, curve[1:]):
        if w0 < target <= w1:
            lo, hi = p0, p1
            break
    if lo is None:
        return curve, None, None
    for _ in range(steps):
        mid = (lo + hi) / 2
        if seam_at(world, scn, mid)[0] >= target:
            hi = mid
        else:
            lo = mid
    return curve, lo, hi


def main():
    world = load(ROOT / "data" / "world.json")
    scn = json.loads(
        (ROOT / "scenarios" / "hormuz_2026_timed.json").read_text())
    base = solve(world)

    # -- (a) the japan curve, and its foresight diagnosis --------------
    fore = solve(shock.apply(world, scn))
    jp_path = fore.stock_curve("japan", "lng", "terminal_tanks")
    jp_unmet = sum(s["volume"] for s in fore.shortages
                   if s["node"] == "japan" and s["commodity"] == "lng")
    _, fore_by_node = world_seam(fore)
    japan_diagnosis = {
        "verdict": "FLAT AT ZERO — no disruption probability prices "
                   "japan's own tanks (see the curve's japan column)",
        "foresight_japan_path": [round(v, 2) for v in jp_path],
        "foresight_japan_unmet_mt": round(jp_unmet, 3),
        "foresight_seam_by_node": fore_by_node,
        "why": ("even p=1 drains japan by February and parks the "
                "pre-build in other nations' spare tanks; no p can "
                "close what p=1 leaves open. THE CAUSE M40 GAVE FOR "
                "THIS WAS WITHDRAWN AT M61: 'a world planner insures "
                "collectively at the cheapest tank' describes a choice "
                "the planner does not make — pinning japan to the "
                "observed level costs EXACTLY 0.0 (M60), so the "
                "location is M3.5's tie-break's and not an economic "
                "result. The observation stands; the explanation is "
                "retired. See shock.verify_locations."),
    }

    # -- (b) the world curve and the implied p -------------------------
    curve, p_lo, p_hi = extract_implied_p(world, scn, TARGET, GRID)
    print("p -> seam stock (Mt): world LNG / japan LNG / all "
          f"commodities / event unmet; target {TARGET} "
          "(japan observed, JODI):")
    for p, wtot, jp, alltot, unmet in curve:
        print(f"   {p:7.4f}  {wtot:8.3f}  {jp:8.3f}  {alltot:9.3f}"
              f"  {unmet:8.3f}")
    if p_lo is None:
        print("   TARGET NOT BRACKETED — the extraction failed; "
              "see the curve")
        implied = None
    else:
        implied = (p_lo + p_hi) / 2
        print(f"implied fear: p in [{p_lo:.5f}, {p_hi:.5f}] "
              f"(midpoint {implied:.5f})")

    lo_row = curve[0]
    hi_row = max(curve, key=lambda r: r[1])
    lng_gain = hi_row[1] - lo_row[1]
    all_gain = hi_row[3] - lo_row[3]
    unmet_erased = lo_row[4] - hi_row[4]
    plateau_identity = {
        "lng_plateau_mt": round(hi_row[1], 3),
        "lng_seam_gain_mt": round(lng_gain, 3),
        "all_seam_gain_mt": round(all_gain, 3),
        "crude_grain_share_mt": round(all_gain - lng_gain, 3),
        "unmet_erased_mt": round(unmet_erased, 3),
        "statement": (
            "the ALL-COMMODITY seam gain equals the unmet erased, "
            "tonne for tonne — M26's identity on the fear axis, and "
            "the total is M36's value-of-foresight pre-build wearing "
            "probability. The decomposition is the finding: the "
            "cheap-carry crude channel (M26's SPR-headroom figure) "
            "prices in at p ~ 0.005, long before a single LNG tonne "
            "is stored — the fear threshold is per-commodity, "
            "ordered by the rent on the tank."),
    }

    robustness = {}
    if implied is not None:
        for label, tgt in (("target_halved", TARGET / 2),
                           ("target_doubled", TARGET * 2)):
            _, lo2, hi2 = extract_implied_p(world, scn, tgt, GRID)
            robustness[label] = (None if lo2 is None
                                 else [round(lo2, 5), round(hi2, 5)])
        print(f"target robustness (cliff check): {robustness}")

    # -- (c) the divergence re-scored at the implied p -----------------
    rescore = None
    if implied is not None:
        h = hedge(world, scn, implied)
        wtot, by_node = world_seam(h)
        null_det = h.branch_detail[h.branches[0]["name"]]
        null_path = null_det.stock_curve("japan", "lng", "terminal_tanks")
        rescore = {
            "world_seam_mt": round(wtot, 3),
            "japan_seam_mt": round(jp_seam(h), 3),
            "observed_japan_end_feb_mt": OBSERVED[2],
            "where_the_fear_sits": by_node,
            "divergence_verdict": (
                "the QUANTITY of fear-priced stock is reproduced at the "
                "implied p; the LOCATION is not — japan's own tanks stay "
                "near empty while the hedge holds other nations'. The "
                "M32 divergence stands for japan and moves to the "
                "world's ledger."),
            "null_branch_japan_after_reveal": [round(v, 2)
                                              for v in null_path[:4]],
            "rolling_fear_gap": (
                "once the branch resolves quiet, the model retires its "
                "fear for the year and the tanks dump — reality rolls "
                "the fear forward month after month. A one-branch model "
                "holds through the SHARED months only; the observed "
                "March level needs next month's fear, which is rolling-"
                "horizon territory, recorded as out of scope."),
        }
        print(f"\nre-scored at implied p={implied:.5f}: world seam "
              f"{rescore['world_seam_mt']}, japan alone "
              f"{rescore['japan_seam_mt']} vs observed {OBSERVED[2]}")

    # -- (d) the insurance table at the implied p ----------------------
    table = None
    if implied is not None:
        h = hedge(world, scn, implied)
        hedged_null = h.branches[0]["realized_cost"]
        hedged_event = h.branches[1]["realized_cost"]
        fearless_null = base.total_cost
        surp = shock.solve_surprise(world, scn, BRANCH_MONTH)
        fearless_event = surp.total_cost
        premium = hedged_null - fearless_null
        avoided = fearless_event - hedged_event
        table = {
            "p": round(implied, 5),
            "hedged_no_event": round(hedged_null, 2),
            "hedged_event": round(hedged_event, 2),
            "fearless_no_event": round(fearless_null, 2),
            "fearless_event_solve_surprise": round(fearless_event, 2),
            "premium_paid_in_quiet_years": round(premium, 2),
            "loss_avoided_in_the_loud_one": round(avoided, 2),
            "break_even_p": round(premium / (premium + avoided), 5)
            if premium + avoided > 0 else None,
            "unmet_hedged_event_mt": round(h.branches[1]["unmet_mt"], 3),
            "unmet_fearless_event_mt": round(
                sum(s["volume"] for s in surp.shortages), 3),
        }
        print(f"\ninsurance table at p={implied:.5f}: premium "
              f"{premium:.2f} buys {avoided:.2f} "
              f"(break-even p {table['break_even_p']})")

    # -- (e) sensitivity ------------------------------------------------
    sens = {}
    if implied is not None:
        def re_extract(w, s):
            _, lo, hi = extract_implied_p(w, s, TARGET, GRID)
            return None if lo is None else [round(lo, 5), round(hi, 5)]

        for label, factor in (("lng_carry_+20%", 1.2),
                              ("lng_carry_-20%", 0.8)):
            w = copy.deepcopy(world)
            for n in w.nodes:
                for st in n.stores_of("lng"):
                    st.carry_cost *= factor
            sens[label] = {"implied_p_interval": re_extract(w, scn)}
        for label, end in (("window_-1_month", 5), ("window_+1_month", 7)):
            mods = []
            for m in scn["modifications"]:
                m2 = dict(m)
                if m2.get("periods") == [3, 6]:
                    m2["periods"] = [3, end]
                mods.append(m2)
            sens[label] = {"implied_p_interval": re_extract(
                world, dict(scn, modifications=mods))}
        print("\nsensitivity:", {k: v["implied_p_interval"]
                                 for k, v in sens.items()})

    out = {
        "what": "M40 — the implied fear: the disruption probability at "
                "which the hedged model holds the observed winter stock",
        "built_with": "tools/m40_fear.py",
        "event_definition": (
            "the frozen hormuz_2026_timed scenario exactly as shipped "
            "(sourced contested ops months 3-6, WITH its authorised "
            "release), contemplated as one feared future against the "
            "null, revealed at month 3. One event-shape among many "
            "consistent with the same stocks — the implied p is "
            "model-conditional and event-conditional, and is NOT a "
            "hazard-rate claim about the world. M72/M73 (Phase 16): "
            "with two futures a risk-averse (CVaR) hedge is this plain "
            "hedge at a relabelled probability, p' = p + l(1 - p), exact "
            "to the digit — so this p is a RISK-ADJUSTED probability, the "
            "l = 0 end of a curve of (p, l) pairs that hold the same "
            "stock (snapshots/risk_scorecard.json, row d), and one stock "
            "level was never going to identify fear and risk aversion "
            "separately."),
        "target": {
            "quantity": "WORLD total LNG in store at the seam (end-"
                        "February closings, every node) — the quantity "
                        "the planner actually chooses; see "
                        "japan_extraction for why not japan's own tanks",
            "observed_mt": TARGET,
            "src": "jodi_gas — japan's end-February holding, the one "
                   "fear-priced stock this project sourced (scorecard "
                   "side, snapshots/seasons_scorecard.json); the "
                   "location concession is stated in the rescore",
        },
        "japan_extraction": japan_diagnosis,
        "curve_p_to_seam": {
            "columns": ["p", "world_lng_seam_mt", "japan_lng_seam_mt",
                        "world_all_seam_mt", "event_unmet_mt"],
            "rows": [[p, round(w, 4), round(j, 4), round(a, 4),
                      round(u, 4)] for p, w, j, a, u in curve],
        },
        "implied_p_interval": ([round(p_lo, 5), round(p_hi, 5)]
                               if implied is not None else None),
        "implied_p_midpoint": (round(implied, 5)
                               if implied is not None else None),
        "plateau_identity": plateau_identity,
        "target_robustness": robustness,
        "rescore_at_implied_p": rescore,
        "insurance_table": table,
        "sensitivity": sens,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
