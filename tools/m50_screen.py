"""M50: the feasibility screen — every candidate obligation against the
tankage that would have to hold it.

Reads the staged obligations (data/m50_staging/obligations.json) and the
real dataset, computes each obligation's LEVEL the way the spec defines
it (days_of_cover x the annual basis figure / 365), and reports the
verdict per store: FEASIBLE, INFEASIBLE (with the multiple of tankage it
would need and WHICH CAUSE — physical or curatorial), VACUOUS (net
exporter), or the sourced absences and subject mismatches, which are
findings rather than rows to fix. Never tunes anything.

Run:  python tools/m50_screen.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.world import load                             # noqa: E402


def main():
    world = load(ROOT / "data" / "world.json")
    staged = json.loads(
        (ROOT / "data" / "m50_staging" / "obligations.json")
        .read_text(encoding="utf-8"))

    print("M50 feasibility screen — sourced obligations vs modelled tankage")
    print("=" * 72)
    rows = []
    for ob in staged["obligations"]:
        nid, comm, label = ob["node"], ob["commodity"], ob["store"]
        if ob["kind"] in ("sourced_absence", "subject_mismatch"):
            rows.append((nid, comm, label, ob["kind"].upper(), None, None,
                         ob["src"]))
            continue
        n = world.node(nid)
        cons = n.consumption.get(comm, 0.0)
        prod = n.production.get(comm, 0.0)
        shape = ob["shape"]
        basis = shape["basis"]
        annual = (max(0.0, cons - prod) if basis == "net_imports" else cons)
        level = annual * shape["days"] / 365.0
        stores = (n.stores or {}).get(comm, [])
        cap = sum(s.capacity for s in stores if s.label == label) or \
            sum(s.capacity for s in stores)
        # sourced capacity overrides from the staging, where landed
        for c in staged.get("capacities", []):
            if (c["node"], c["commodity"], c.get("store")) == \
                    (nid, comm, label) and c["capacity_mt"]:
                cap = c["capacity_mt"]
        if annual <= 0:
            verdict = "VACUOUS (net exporter)"
        elif level <= cap + 1e-9:
            verdict = "FEASIBLE"
        else:
            verdict = f"INFEASIBLE (needs {level / cap:.1f}x tankage)"
        rows.append((nid, comm, label, verdict, level, cap, ob["src"]))

    print(f"{'node':14s} {'comm':9s} {'store':14s} {'level':>7s} "
          f"{'cap':>7s}  verdict  [src]")
    for nid, comm, label, verdict, level, cap, src in rows:
        lv = f"{level:7.2f}" if level is not None else "      -"
        cp = f"{cap:7.2f}" if cap is not None else "      -"
        print(f"{nid:14s} {comm:9s} {label:14s} {lv} {cp}  {verdict}"
              f"  [{src}]")

    print("\nCAUSES, kept apart (the spec's rule):")
    print("  europe_nw/med, united_kingdom crude: CURATORIAL — the real EU")
    print("  holds 108.6 Mt of emergency stocks (eurostat_oilstk_2025)")
    print("  while M24 curated only the strategic layer; the tankage")
    print("  exists in reality and not in the dataset.")
    print("  japan/china/europe LNG 90-day-style cover: PHYSICAL — all")
    print("  the LNG tankage on earth is ~1.2 months of trade (M28); no")
    print("  such obligation exists in law either (2022/1032 targets")
    print("  underground storage, and Japan's SBL is procurement).")


# ===================================================================== #
#  M56: the same screen, re-run against what the M56 hunt landed
# ===================================================================== #

def m56():
    """The M56(e) re-screen. M50's screen above is left EXACTLY as it was
    — it is the record of what M50 saw — and this re-runs the same
    arithmetic against two things M56 landed: the CORRECTED European
    demand (the double count, confirmed) and the sourced Eurostat
    openings under the recommended Annex III mapping.

    The dataset itself is unchanged; that is M57's job. This says what
    the verdict BECOMES, which is what the stop needs.
    """
    world = load(ROOT / "data" / "world.json")
    stage = ROOT / "data" / "m56_staging"
    recon = json.loads((stage / "reconciliation.json").read_text("utf-8"))
    mapping = recon["recommended"]
    openings = recon["split"]["by_mapping"][mapping]

    print()
    print("M56(e) RE-SCREEN — the same rows, after the M56 hunt")
    print("=" * 72)
    print(f"  demand corrected for the double count; openings from "
          f"Eurostat under mapping ({mapping})")
    print()
    print(f"{'node':14s} {'comm':9s} {'level was':>10s} {'level now':>10s} "
          f"{'tank was':>9s} {'tank now':>9s}  verdict")

    three = sum(world.node(n).consumption.get("crude_oil", 0.0)
                for n in ("united_kingdom", "turkey", "norway"))
    eu = ("europe_nw", "europe_med")
    cons_now = sum(world.node(n).consumption.get("crude_oil", 0.0)
                   for n in eu)
    for nid in eu:
        n = world.node(nid)
        cons = n.consumption["crude_oil"]
        prod = n.production.get("crude_oil", 0.0)
        share = cons / cons_now
        fixed = cons - three * share
        was = max(max(0.0, cons - prod) * 90 / 365, cons * 61 / 365)
        now = max(max(0.0, fixed - prod) * 90 / 365, fixed * 61 / 365)
        tank_was = sum(s.capacity for s in n.stores.get("crude_oil", []))
        tank_now = openings[nid]
        verdict = ("FEASIBLE" if now <= tank_now + 1e-9
                   else f"INFEASIBLE (needs {now / tank_now:.1f}x)")
        print(f"{nid:14s} {'crude_oil':9s} {was:10.2f} {now:10.2f} "
              f"{tank_was:9.2f} {tank_now:9.2f}  {verdict}")

    print()
    print("  united_kingdom / turkey: obligations NOT carried — their rules")
    print("  are IEA-based (the UK left the Directive at Brexit) and only")
    print("  search-summary tier this session; iea.org refused every fetch.")
    print("  norway: net exporter, vacuous by construction.")
    print("  The M50 CURATORIAL cause above is now CLOSED for the two EU")
    print("  nodes and stands open for the UK and Türkiye.")


if __name__ == "__main__":
    main()
    if "--m56" in sys.argv:
        m56()
