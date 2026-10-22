"""M61: the location determinacy table — the M2 discipline, one level up.

M2 gave every price a `determinate` flag, because a dual at a node with no
demand is pinned only to a range and HiGHS returns an arbitrary point in
it. CLAUDE.md states the rule it came from: "printing an indeterminate
dual as a price is exactly the plausible-but-wrong number this project
keeps almost producing."

M60 found the identical error ONE LEVEL UP — not in a number on screen but
in a published FINDING. M40 and M48 reported that the world's precaution
sits in whichever tank is cheapest to fill; measured, forcing japan to
hold JODI's observed 4.803 Mt through the seam costs EXACTLY 0.0, and the
free region runs to 5.984 Mt. The planner is indifferent. The sentence was
describing M3.5's squared-index tie-break.

So this runs `shock.verify_locations` over every store in the world, in
the two states the claim was ever made about, and commits the answer as a
table: what each tank holds, whether it could hold more, and what KIND of
answer that is. A `tie` row may never be quoted as a preference.

Run:  python tools/m61_locations.py
      python tools/m61_locations.py --quick     (skip the bisections)
"""
import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock                                   # noqa: E402
from engine.solver import solve                            # noqa: E402
from engine.world import load                              # noqa: E402

OUT = ROOT / "snapshots" / "location_determinacy.json"
TRIAL = ROOT / "snapshots" / "location_trial.json"
SCENARIO = ROOT / "scenarios" / "hormuz_2026_timed.json"

# JODI's observed japan end-February LNG holding — the target M40 tried to
# reach and M60 showed was free all along.
TARGET = 4.803

BASES = {
    "physics": ("FORCED — there is no room to hold more: capacity IS the "
                "store's floor, or the path already sits at the ceiling. "
                "Not a choice, so not a finding either."),
    "cost": ("AN ECONOMIC RESULT — there is room and using it costs "
             "money. This level may be quoted as a result."),
    "tie": ("THE TIE-BREAK'S — there is room and using it is FREE. "
            "Nothing about the planner's preferences may be read off "
            "this level."),
}


def sweep(world, solution, through, bisect, label):
    t0 = time.time()
    recs = shock.verify_locations(world, solution, through=through,
                                  bisect=bisect)
    secs = time.time() - t0
    census = Counter(r["basis"] for r in recs)
    ties = [r for r in recs if r["basis"] == "tie"]
    free = sum(r.get("free_slack", 0.0) for r in ties)
    print(f"\n{label}")
    print(f"  {len(recs)} stores, pinned through month {through}, "
          f"{secs:.0f}s")
    print(f"  physics {census['physics']}   cost {census['cost']}   "
          f"TIE {census['tie']}")
    for r in recs:
        if r["basis"] == "physics":
            continue
        pen = "infeasible" if r["penalty"] is None else f"{r['penalty']:.6f}"
        extra = ""
        if "free_to" in r:
            extra = (f"  free to {r['free_to']:7.3f} "
                     f"(+{r['free_slack']:.3f})")
        print(f"    {r['node']:<15}{r['commodity']:<10}{r['store']:<14}"
              f"held {r['held_floor']:9.3f}  +{r['step']:.3f} costs "
              f"{pen:>12}  {r['basis']:<8}{extra}")
    if ties:
        print(f"  {free:.3f} Mt of holding across {len(ties)} tanks is "
              "free to sit anywhere in its range — no claim about WHERE "
              "may rest on it")
    return {
        "what": label, "through": through, "bisect": bisect,
        "seconds": round(secs, 1),
        "reference_cost": solution.total_cost,
        "census": dict(census),
        "indeterminate_tanks": len(ties),
        "free_slack_total_mt": round(free, 4),
        "stores": recs,
    }


def _twin_seam(rows):
    """M60 row (b)'s two seam totals, quoted from the trial file rather
    than remembered (M62.5's rule: a measured figure belongs to the
    artifact that measured it — this prose carried 12.537 as a literal
    for three data rounds after the number moved)."""
    tw = rows.get("b_twin", {})
    free, twin = tw.get("seam_total_free"), tw.get("seam_total_twin")
    if free is None or twin is None:
        return "an identical total"
    return f"{free:.3f} against {twin:.3f} Mt"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quick", action="store_true",
                    help="the flag only — skip the bisections that measure "
                         "how WIDE each flat region is")
    args = ap.parse_args(argv)
    depth = 0 if args.quick else 12

    world = load(ROOT / "data" / "world.json")
    scn = json.loads(SCENARIO.read_text(encoding="utf-8"))
    base = solve(world)
    shocked = shock.apply(world, scn)
    shot = solve(shocked)

    out = {
        "what": ("M61: is a stock LOCATION a result or a tie? The M2 "
                 "determinacy discipline applied to stock locations, "
                 "measured by pinning each tank and re-solving. A row "
                 "whose basis is `tie` may never be quoted as a "
                 "preference of the planner's."),
        "how": ("shock.verify_locations pins one store at a time — M52's "
                "obligation_level as a floor through the window, an "
                "authorize_drawdown entry releasing it afterwards, so the "
                "pin is a pure restriction and the rest of the year is "
                "untouched. A negative penalty RAISES: a restriction "
                "cannot make the world cheaper, so it would be the "
                "instrument."),
        "bases": BASES,
        "rows": {},
    }

    out["rows"]["baseline"] = sweep(
        world, base, 1, depth,
        "THE UNDISTURBED BASELINE, month 1 — the reference every diff is "
        "measured against")
    out["rows"]["hormuz_2026_seam"] = sweep(
        shocked, shot, 2, depth,
        "THE 2026 TIMED SHOCK at the SEAM (months 1-2) — the world M40's "
        "and M48's retired claim was made about")

    # The reduction proof: this general instrument must reproduce M60's
    # hand-built, single-store bisection to its own resolution.
    jp = [r for r in out["rows"]["hormuz_2026_seam"]["stores"]
          if r["node"] == "japan" and r["commodity"] == "lng"][0]
    check = {
        "what": ("the instrument against M60's hand-built measurement — "
                 "japan's LNG tank, pinned through the seam"),
        "m60_free_edge_mt": None, "m61_free_to_mt": jp.get("free_to"),
        "observed_target_mt": TARGET,
        "target_is_free": None, "basis": jp["basis"],
        "penalty_at_step": jp["penalty"],
    }
    trial_rows = None
    if TRIAL.exists():
        trial = json.loads(TRIAL.read_text(encoding="utf-8"))
        trial_rows = trial["rows"]
        edge = trial["rows"]["a1b_free_edge"]["free_up_to_mt"]
        check["m60_free_edge_mt"] = edge
        # M70.5: THE TWO INSTRUMENTS MUST HAVE MEASURED THE SAME WORLD.
        # M70's regeneration ran this tool BEFORE tools/m60_probe.py, so
        # the cross-check compared this instrument on the new world
        # against M60's trial of the OLD one and reported a 0.127 Mt
        # "disagreement" that was a driver-ordering artifact (re-run
        # after M60: 2e-04, inside resolution). A trial file older than
        # the world it is checked against is said so here, and the
        # agreement verdict is withheld rather than reported as false.
        world_file = ROOT / "data" / "world.json"
        stale = TRIAL.stat().st_mtime < world_file.stat().st_mtime
        check["trial_predates_world"] = stale
        if jp.get("free_to") is not None:
            check["gap_mt"] = abs(jp["free_to"] - edge)
            check["agrees_within_resolution"] = (
                None if stale else check["gap_mt"] <= jp["resolution"])
            if stale:
                check["note"] = ("snapshots/location_trial.json predates "
                                 "data/world.json — run tools/m60_probe.py "
                                 "first, then this tool, before reading "
                                 "the agreement verdict")
    if jp.get("free_to") is not None:
        check["target_is_free"] = TARGET <= jp["free_to"]
    out["cross_check"] = check

    seam = out["rows"]["hormuz_2026_seam"]
    out["verdict"] = {
        "headline": (
            f"{seam['census'].get('physics', 0)} of {len(seam['stores'])} "
            "stores CANNOT hold more than they do in any month — M24 set "
            "capacity equal to the opening level wherever no tank size was "
            "published, so most of this world's stock levels were never a "
            f"choice. Of the rest, {seam['census'].get('tie', 0)} are TIES "
            f"and {seam['census'].get('cost', 0)} are economic results."),
        "the_retired_claim": (
            "M40's and M48's 'a world planner insures collectively at "
            "whichever tank is cheapest' is WITHDRAWN. japan's LNG tank "
            f"reads basis={jp['basis']} at the seam: holding more is free, "
            "and M60 bisected the free region to 5.984 Mt with the "
            f"observed {TARGET} comfortably inside it. The planner is not "
            "choosing a cheap tank over japan's; it is indifferent, and "
            "M3.5's squared-index tie-break is what picks."),
        "what_survives": (
            "M40's OBSERVATION survives untouched — no p makes the hedged "
            "model hold japan's observed stock, and the location of the "
            "world's precaution really does sit away from japan. What is "
            "withdrawn is the EXPLANATION. The quantity findings are "
            "unaffected: M40's implied fear, M26's each-channel-erases-"
            "its-own-volume identity and M36's value of foresight are all "
            "about HOW MUCH is stored, which row (b) of M60 measured as "
            + (f"identical ({_twin_seam(trial_rows)}) whichever tanks hold "
               "it." if trial_rows else "identical whichever tanks hold it "
               "(see snapshots/location_trial.json row b).")),
        "the_rule_this_leaves": (
            "A stock location may be quoted as a finding only when its "
            "basis is `cost`. `tie` means the tie-break chose it and "
            "`physics` means the curation did — neither is evidence about "
            "what a cost-minimising planner prefers."),
    }

    print()
    print("CROSS-CHECK against M60's hand-built bisection:")
    print(f"  M60 free edge {check['m60_free_edge_mt']}  vs  M61 free_to "
          f"{check['m61_free_to_mt']}")
    if "gap_mt" in check:
        print(f"  gap {check['gap_mt']:.2e} Mt — "
              f"{'AGREES' if check['agrees_within_resolution'] else 'DIFFERS'}"
              f" within the instrument's own resolution "
              f"({jp['resolution']:.4f} Mt)")
    print(f"  the observed {TARGET} Mt target is "
          f"{'FREE' if check['target_is_free'] else 'NOT free'}")
    print()
    for k, v in out["verdict"].items():
        print(f"{k.upper().replace('_', ' ')}: {v}")

    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
