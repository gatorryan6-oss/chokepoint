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


if __name__ == "__main__":
    main()
