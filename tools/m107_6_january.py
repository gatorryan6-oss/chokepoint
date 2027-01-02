"""M107.6: why a tonne of gas made in January saves freight while it waits.

M107 found the saving (6.24 a tonne at old freight, 15.44 today); M107.5
showed the gas seasons are not its cause. Two candidates are tried here,
each by building the world that would remove it. Predictions G1 to G5 were
committed first (data/m107_staging/expectations.md, 3fb0384).

    control           today's dataset
    tanks_open_low    the four cycle gas tanks open at the lowest level
                      they may hold, so nothing drains in January (B1)
    no_oil_prebuild   the crude tanks with room get none (B2)

The reading is the whole staircase (M107's rule 2): gas stock against the
fear on a grid, and for each step the months its tonnes are held and

    saving = months held x one month's rent - cost if nothing happens

from differences of whole bills (M107's rule 1).

WHAT IT FOUND. The cycle tanks are the cause. Four gas tanks open the year
holding stock they may drain, and they drain it in January, so January buys
less gas than March and its last tonne comes from a nearer exporter
(Australia has room in January). A tonne made then and released in March
replaces a tonne from further away. With the tanks opened low the saving is
gone (0.0 at old freight), the January tonnes come from the United States,
and dear freight RAISES the fear at the target (0.122 to 0.136) instead of
lowering it. The crude pre-build changes nothing on that step.

NOTHING HERE TOUCHES THE DATASET OR THE ENGINE.

    python tools/m107_6_january.py       about 15 minutes

The record is snapshots/fear_january.json.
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
from tools.m40_fear import TARGET, world_seam              # noqa: E402
from tools.m107_fear_why import (PATH, SUMED, _side,       # noqa: E402
                                 jump_between, old_dataset, rung_world,
                                 tolls_of)
from tools.m107_5_flat import rent_per_month               # noqa: E402

OUT = ROOT / "snapshots" / "fear_january.json"
GAS, OIL = "lng", "crude_oil"
GRID = [round(0.040 + 0.002 * i, 3) for i in range(61)]
STEP = 2e-3                     # Mt: a smaller change is not a step
HONESTY = ("The implied fear is model- and event-conditional: an implied "
           "volatility, not a hazard rate. Each test world is an "
           "instrument for one question, not a description of anything.")


def _restore(world, change):
    """The world with `change(node, commodity, store) -> store` applied."""
    nodes, hit = [], []
    for n in world.nodes:
        stores = {}
        for c, lst in n.stores.items():
            new = []
            for s in lst:
                t = change(n, c, s)
                if t is not s:
                    hit.append(f"{n.id}/{c}/{s.label}: {s.initial} of "
                               f"{s.capacity} -> {t.initial} of {t.capacity}")
                new.append(t)
            stores[c] = new
        nodes.append(dataclasses.replace(n, stores=stores))
    if not hit:
        raise SystemExit("M107.6: a test world changed no tank.")
    return dataclasses.replace(world, nodes=nodes), hit


def tanks_open_low(world):
    def change(n, c, s):
        if c == GAS and s.boundary == "cycle" and s.initial > s.obligation_level:
            return dataclasses.replace(s, initial=s.obligation_level)
        return s
    return _restore(world, change)


def no_oil_prebuild(world):
    def change(n, c, s):
        if c == OIL and s.capacity > s.initial + 1e-9:
            return dataclasses.replace(s, capacity=s.initial)
        return s
    return _restore(world, change)


def staircase(name, world, scn, rent):
    t0 = time.time()
    fearless = solve(world)
    unmet = sum(s["volume"] for s in fearless.shortages)
    if unmet > 1e-6:
        raise SystemExit(f"M107.6: {name}: this world does not feed itself "
                         f"with no fear ({unmet:.4f} Mt unmet). G5 fails; "
                         "stopping before anything is read.")
    sides = [_side(world, scn, p) for p in GRID]
    stock = [sum(s["seam"].values()) for s in sides]
    steps = []
    for i in range(len(GRID) - 1):
        if abs(stock[i + 1] - stock[i]) <= STEP:
            continue
        j = jump_between(sides[i], sides[i + 1], GRID[i], GRID[i + 1])
        by_month, by_exporter = {}, {}
        for key, v in j["extra_production_by_exporter_month"].items():
            who, month = key.split("|month ")
            by_month[int(month)] = by_month.get(int(month), 0) + v["extra_mt"]
            by_exporter[key] = round(v["extra_mt"], 4)
        made = sum(by_month.values())
        ok = abs(made - j["jump_mt"]) < 0.1 and made > 0
        held = (sum((3 - m) * v for m, v in by_month.items()) / made
                if ok else None)
        cost = j["net_cost_if_nothing_happens_per_t"]
        steps.append({
            "fear_between": [GRID[i], GRID[i + 1]],
            "stock_mt": [stock[i], stock[i + 1]],
            "made_in_month_mt": by_month, "made_by": by_exporter,
            "made_equals_jump": ok, "months_held": held,
            "cost_if_nothing_happens_per_t": cost,
            "event_over_quiet_per_t": j["gain_of_the_event_over_quiet_per_t"],
            "fear_from_the_bills": j["fear_from_the_bills"],
            "saving_per_t": None if held is None else held * rent - cost,
            "unmet_in_shared_months": j["unmet_in_shared_months"]})
    reach = next((GRID[i] for i, s in enumerate(stock) if s >= TARGET), None)
    rec = {"bill": fearless.total_cost,
           "zero_fear_gas_mt": world_seam(fearless)[0],
           "points": [[p, round(s, 4)] for p, s in zip(GRID, stock)],
           "steps": steps, "fear_reaching_target_on_grid": reach,
           "ceilings_full_in_shared_months": sorted(
               {c for s in sides for c in s["full_in_shared_months"]}),
           "seconds": round(time.time() - t0, 1)}
    print(f"\n{name}: zero-fear {rec['zero_fear_gas_mt']:.3f}, reaches "
          f"{TARGET} at fear {reach}, ceilings full Jan-Feb "
          f"{rec['ceilings_full_in_shared_months']}, {rec['seconds']}s")
    for s in steps:
        sv = s["saving_per_t"]
        print(f"   {s['fear_between'][0]:.3f}-{s['fear_between'][1]:.3f}  "
              f"{s['stock_mt'][0]:6.3f} -> {s['stock_mt'][1]:6.3f}  held "
              f"{s['months_held'] if s['months_held'] is None else round(s['months_held'], 2)}"
              f"  cost if quiet {s['cost_if_nothing_happens_per_t']:7.2f}  "
              f"saving {'n/a' if sv is None else round(sv, 2)}  "
              f"{s['made_by']}", flush=True)
    return rec


def january_steps(block):
    """Every step whose tonnes are all made in January, in order."""
    return [s for s in block["steps"]
            if s["months_held"] is not None and s["months_held"] > 1.95]


def score(worlds):
    """THE FIRST SCORING WAS WRONG AND IS CORRECTED HERE, with no re-solve.
    It took "the January step" to be the LARGEST one, which on today's
    freight is a later step (United States tonnes, saving 9.91), and so
    marked G1 and G3 failed. The committed wording is "a step made in
    January whose saving is 6.24 / 15.44" (G1) and "the January step" that
    G1 names (G3): the FIRST January step, the one the target sits on."""
    def first(label, rung):
        js = january_steps(worlds[label][rung])
        return js[0]["saving_per_t"] if js else None

    def worst(label, rung):
        sv = [s["saving_per_t"] for s in worlds[label][rung]["steps"]
              if s["saving_per_t"] is not None]
        return max(sv) if sv else None

    c_old, c_new = first("control", "old"), first("control", "whole")
    g1 = (None not in (c_old, c_new)
          and abs(c_old - 6.24) < 0.3 and abs(c_new - 15.44) < 0.3)
    w_old, w_new = worst("tanks_open_low", "old"), worst("tanks_open_low", "whole")
    top = max(x for x in (w_old, w_new, -1e9) if x is not None)
    n_old, n_new = first("no_oil_prebuild", "old"), first("no_oil_prebuild", "whole")
    g3 = (None not in (n_old, n_new, c_old, c_new)
          and abs(n_old - c_old) < 0.5 and abs(n_new - c_new) < 0.5)
    r_old = worlds["tanks_open_low"]["old"]["fear_reaching_target_on_grid"]
    r_new = worlds["tanks_open_low"]["whole"]["fear_reaching_target_on_grid"]
    return {
        "scoring_note": score.__doc__,
        "G1_control_reproduces_m107": {"old": c_old, "whole": c_new,
                                       "held": g1},
        "G2_no_saving_without_the_january_drain": {
            "largest_saving_old": w_old, "largest_saving_whole": w_new,
            "held": top <= 2.0,
            "reading": ("B1 held" if top <= 2.0 else
                        "B1 WRONG" if top > 5.0 else "partly")},
        "G3_oil_prebuild_is_not_it": {"old": n_old, "whole": n_new,
                                      "held": g3},
        "G4_dear_freight_no_longer_lowers_the_fear": {
            "old": r_old, "whole": r_new,
            "held": None not in (r_old, r_new) and r_new >= r_old - 0.002},
        "G5_every_world_feeds_itself": True}   # staircase() stops otherwise


def main():
    if "--rescore" in sys.argv:          # score the saved record again
        rec = json.loads(OUT.read_text(encoding="utf-8"))
        rec["predictions"] = score(rec["worlds"])
        OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")
        for k, v in rec["predictions"].items():
            if k != "scoring_note":
                print(k, v)
        return
    old_ds = old_dataset()
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    rent = rent_per_month(world)
    low, low_hit = tanks_open_low(world)
    noil, noil_hit = no_oil_prebuild(world)
    worlds = {"control": {"changed": []},
              "tanks_open_low": {"changed": low_hit},
              "no_oil_prebuild": {"changed": noil_hit}}
    for label, w in (("control", world), ("tanks_open_low", low),
                     ("no_oil_prebuild", noil)):
        for rung, ch in (("old", ()), ("whole", PATH)):
            worlds[label][rung] = staircase(
                f"{label}/{rung}", rung_world(w, old_tolls, ch, sumed_old),
                scn, rent)

    preds = score(worlds)
    rec = {"what": "M107.6: the January freight saving, tried against two "
                   "candidate causes by building the world that removes "
                   "each.",
           "expectations": "data/m107_staging/expectations.md (3fb0384)",
           "honesty": HONESTY, "target_mt": TARGET,
           "rent_per_tonne_month": rent, "grid_step": 0.002,
           "worlds": worlds, "predictions": preds,
           "unpredicted": "made_by, zero_fear_gas_mt, "
                          "ceilings_full_in_shared_months, and every step "
                          "other than the ones the predictions name"}
    OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print()
    for k, v in preds.items():
        if k != "scoring_note":
            print(k, v)


if __name__ == "__main__":
    main()
