"""M107.5: the world built to test A5 (flat gas seasons).

M107 found that the implied fear fell because the tonnes that reach the
4.803 Mt target are made in January and save freight while they wait, and
that the saving grew with the gas freight rate. It could not say WHY a
January tonne saves freight. Candidate A5: gas demand is seasonal, so a
winter month's last tonne comes from further away than March's.

This tool removes the gas demand seasons IN MEMORY and reads the same two
rungs (`old` freight, `whole` freight) again. If A5 is right the saving goes
away and so does the fall. Predictions F1 to F4 were committed first
(data/m107_staging/expectations.md, 29ace94).

NOTHING HERE TOUCHES THE DATASET OR THE ENGINE.

    python tools/m107_5_flat.py        about 20 minutes

The record is snapshots/fear_flat.json.
"""
import dataclasses
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.solver import solve                            # noqa: E402
from engine.world import load                              # noqa: E402
from tools.m40_fear import (GRID, TARGET,                  # noqa: E402
                            extract_implied_p, world_seam)
from tools.m107_fear_why import (PATH, SUMED, jump,        # noqa: E402
                                 old_dataset, rung_world, tolls_of)

OUT = ROOT / "snapshots" / "fear_flat.json"
WHY = ROOT / "snapshots" / "fear_why.json"
GAS = "lng"
ASIA = ("japan", "south_korea", "china")
EUROPE = ("europe_nw", "europe_med")
HONESTY = ("The implied fear is model- and event-conditional: an implied "
           "volatility, not a hazard rate. A world with flat gas seasons is "
           "an instrument for one question, not a description of anything.")


def flatten(world, only=None):
    """The world with gas demand seasons removed (at `only`, or everywhere).
    A profile's mean is 1 (loader rule), so the annual figure is untouched."""
    nodes, hit = [], []
    for n in world.nodes:
        prof = n.consumption_profile or {}
        if GAS in prof and (only is None or n.id in only):
            left = {c: w for c, w in prof.items() if c != GAS}
            n = dataclasses.replace(n, consumption_profile=left)
            hit.append(n.id)
        nodes.append(n)
    if only is not None and set(hit) != set(only):
        raise SystemExit(f"M107.5: expected a gas season at every one of "
                         f"{only}; found one only at {hit}.")
    if not hit:
        raise SystemExit("M107.5: no gas demand season found to remove.")
    return dataclasses.replace(world, nodes=nodes), hit


def rent_per_month(world):
    rents = {round(s.carry_cost / world.periods, 6)
             for n in world.nodes for s in n.stores_of(GAS)}
    if len(rents) != 1:
        raise SystemExit(f"M107.5: gas tanks carry different rents {rents}; "
                         "the saving needs one.")
    return rents.pop()


def read(name, world, scn, rent):
    t0 = time.time()
    fearless = solve(world)
    unmet = sum(s["volume"] for s in fearless.shortages)
    if unmet > 1e-6:
        raise SystemExit(f"M107.5: {name}: the flat world does not feed "
                         f"itself ({unmet:.4f} Mt unmet with no fear). F1 "
                         "fails; stopping.")
    zero = world_seam(fearless)[0]
    curve, lo, hi = extract_implied_p(world, scn, TARGET, GRID)
    if lo is None:
        raise SystemExit(f"M107.5: {name}: the grid does not bracket the "
                         f"target {TARGET}. Curve: "
                         f"{[(p, round(w, 3)) for p, w, *_ in curve]}")
    j = jump(world, scn, lo, hi)
    by_month = {}
    for key, v in j["extra_production_by_exporter_month"].items():
        month = int(key.split("month ")[1])
        by_month[month] = by_month.get(month, 0.0) + v["extra_mt"]
    made = sum(by_month.values())
    # a tonne made in January waits two months for March, February one
    held = (sum((3 - m) * v for m, v in by_month.items()) / made
            if abs(made) > 1e-9 else None)
    cost = j["net_cost_if_nothing_happens_per_t"]
    rec = {"bill": fearless.total_cost, "zero_fear_gas_mt": zero,
           "implied_fear": [lo, hi], "implied_fear_mid": (lo + hi) / 2,
           "curve": [[p, w] for p, w, *_ in curve],
           "jump": j, "extra_production_by_month_mt": by_month,
           "months_held": held,
           "saving_per_t": None if held is None else held * rent - cost,
           "seconds": round(time.time() - t0, 1)}
    print(f"{name:22s} fear {rec['implied_fear_mid']:.5f}  zero-fear "
          f"{zero:.3f}  jump {j['stock_below_mt']:.3f}->"
          f"{j['stock_above_mt']:.3f}  made {by_month}  cost if quiet "
          f"{cost:.2f}  event over quiet "
          f"{j['gain_of_the_event_over_quiet_per_t']:.2f}  saving "
          f"{rec['saving_per_t']}  {rec['seconds']}s", flush=True)
    return rec


def main():
    old_ds = old_dataset()
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    rent = rent_per_month(world)
    why = json.loads(WHY.read_text(encoding="utf-8"))

    worlds = {}
    for label, only in (("flat", None), ("flat_asia_only", ASIA),
                        ("flat_europe_only", EUROPE)):
        flat, hit = flatten(world, only)
        worlds[label] = {"seasons_removed_at": hit}
        for rung, ch in (("old", ()), ("whole", PATH)):
            worlds[label][rung] = read(
                f"{label}/{rung}",
                rung_world(flat, old_tolls, ch, sumed_old), scn, rent)

    def fall(block):
        return block["whole"]["implied_fear_mid"] - block["old"]["implied_fear_mid"]

    seasonal = {}
    for rung in ("old", "whole"):
        jr = why["jump"][rung]
        seasonal[rung] = {
            "implied_fear_mid": why["rungs"][rung]["implied_fear_mid"],
            "cost_if_quiet_per_t": jr["net_cost_if_nothing_happens_per_t"],
            "saving_per_t": 2 * rent - jr["net_cost_if_nothing_happens_per_t"]}
    seasonal_fall = (seasonal["whole"]["implied_fear_mid"]
                     - seasonal["old"]["implied_fear_mid"])

    f = worlds["flat"]
    d_fear = fall(f)
    s_old, s_new = f["old"]["saving_per_t"], f["whole"]["saving_per_t"]
    preds = {
        "F1_flat_worlds_feed_themselves": True,   # read() stops otherwise
        "F2_the_fall_disappears": {
            "flat_change_in_fear": d_fear, "seasonal_change": seasonal_fall,
            "held": d_fear >= -0.002,
            "a5_wrong": d_fear < -0.010,
            "reading": ("held" if d_fear >= -0.002 else
                        "A5 WRONG" if d_fear < -0.010 else "partly")},
        "F3_saving_does_not_grow": {
            "flat_old": s_old, "flat_whole": s_new,
            "rise": None if None in (s_old, s_new) else s_new - s_old,
            "seasonal_rise": (seasonal["whole"]["saving_per_t"]
                              - seasonal["old"]["saving_per_t"]),
            "held": None not in (s_old, s_new) and s_new - s_old < 2.0},
        "F4_saving_under_3": {
            "flat_old": s_old, "flat_whole": s_new,
            "held": None not in (s_old, s_new)
            and s_old < 3.0 and s_new < 3.0}}
    rec = {"what": "M107.5: gas demand seasons removed in memory; the two "
                   "freight rungs read again at the 4.803 Mt target.",
           "expectations": "data/m107_staging/expectations.md (29ace94)",
           "honesty": HONESTY, "target_mt": TARGET,
           "rent_per_tonne_month": rent,
           "seasonal_world_from_fear_why": seasonal,
           "seasonal_change_in_fear": seasonal_fall,
           "worlds": worlds,
           "change_in_fear": {k: fall(v) for k, v in worlds.items()},
           "predictions": preds,
           "unpredicted": "flat_asia_only, flat_europe_only, every "
                          "zero_fear_gas_mt and every months_held"}
    OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print("\nchange in the implied fear, old -> whole freight")
    print(f"   seasonal world      {seasonal_fall:+.5f}")
    for k, v in rec["change_in_fear"].items():
        print(f"   {k:19s} {v:+.5f}")
    for k, v in preds.items():
        print(k, v if isinstance(v, bool) else
              {a: b for a, b in v.items()})


if __name__ == "__main__":
    main()
