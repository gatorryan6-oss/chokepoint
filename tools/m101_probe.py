"""M101 probe: the canal tolls in memory. Nothing here touches the dataset.

The world is M100's `all_sumed` (every M100 choice in). A toll is a charge
per tonne on every lane that passes a canal, each cargo at its own rate,
read from data/m101_staging/tolls.json. Expectations were committed first
(data/m101_staging/expectations.md, a908432).

HOW THE TOLL GETS IN, and why it is a probe-only device. An Edge carries
one cost for every cargo; a toll differs by cargo. So this wraps the
solver's own `_build` and adds the toll to the cost vector AFTER the LP is
built, in the same vector (and the same per-column record, `war_extra`) the
war-risk premium uses, so both HiGHS calls and the bill see it. The real
build needs this as data on the chokepoint; that is M101's engine step, not
this file's.

    python tools/m101_probe.py
"""
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import m100_probe as P                      # noqa: E402
from engine import shock, solver            # noqa: E402

OIL = "crude_oil"
OUT = ROOT / "snapshots" / "tolls_probe.json"
TOLLS = json.loads((ROOT / "data" / "m101_staging" / "tolls.json")
                   .read_text(encoding="utf-8"))
SUMED = f"{P.RED_SEA}__europe_med__pipe"
YANBU_PIPE = "saudi_arabia__oman__pipe"
REAL_YANBU_MT = json.loads((ROOT / "data" / "m101_staging" / "hunt.json")
                           .read_text(encoding="utf-8")
                           )["yanbu_normal_year"]["crude_exports_2025_mt"]
SETTINGS = ("none", "laden", "sumed_free", "round_trip", "suez_only")
RUNS = ("undisturbed", "hormuz_closed", "hormuz_2026_timed", "suez_closed",
        "black_sea_grain_closed", "spr_2022")
SIX = ("hormuz", "malacca", "suez", "bab_el_mandeb", "panama", "bosphorus")


def table(setting):
    """{canal: {cargo: $/t}} and the SUMED charge, for one setting."""
    if setting == "none":
        return {}, 0.0
    key = ("round_trip_per_tonne" if setting == "round_trip"
           else "laden_per_tonne")
    t = {canal: {c: r[key] for c, r in TOLLS[canal].items()}
         for canal in ("suez", "panama")}
    if setting == "suez_only":
        t["panama"] = {c: 0.0 for c in t["panama"]}
    sumed = (0.0 if setting == "sumed_free"
             else TOLLS["suez"][OIL]["laden_per_tonne"])
    return t, sumed


_real_build = solver._build


def tolled_build(setting):
    canal_toll, sumed = table(setting)

    def build(world, as_block=False):
        lp = _real_build(world, as_block=as_block)
        straits = {e.id: e.chokepoints for e in world.edges}
        for (eid, c, _d, t), col in lp.flow_cols.items():
            extra = sum(canal_toll.get(cp, {}).get(c, 0.0)
                        for cp in straits[eid])
            if eid == SUMED:
                extra += sumed
            if extra:
                lp.cost[col] += extra
                lp.war_extra[(eid, c, t)] = (
                    lp.war_extra.get((eid, c, t), 0.0) + extra)
        return lp
    return build


def run(job):
    setting, which = job
    solver._build = tolled_build(setting)
    world, _ = P.build("all_sumed")
    if which == "undisturbed":
        sol = solver.solve(world)
    else:
        scn = P.scenario(which)
        if which == "suez_closed":       # the human's choice: SUMED shuts too
            scn = dict(scn, modifications=scn["modifications"] + [
                {"op": "close_edge", "edge": SUMED}])
        sol = solver.solve(shock.apply(world, scn))
    unmet = defaultdict(float)
    for r in sol.shortages:
        unmet[r["commodity"]] += r["volume"]
    lane = defaultdict(float)
    through = defaultdict(lambda: defaultdict(float))
    straits = {e.id: e.chokepoints for e in world.edges}
    for f in sol.flows:
        lane[(f["edge"], f["commodity"])] += f["volume"]
        for cp in straits[f["edge"]]:
            through[cp][f["commodity"]] += f["volume"]
    rec = {"bill": sol.total_cost,
           "unmet": {c: unmet.get(c, 0.0) for c in (OIL, "lng", "grain")},
           "yanbu": lane[(YANBU_PIPE, OIL)], "sumed": lane[(SUMED, OIL)],
           "straits": {u["chokepoint"]: u["utilization"]
                       for u in sol.utilizations},
           "through": {cp: dict(through[cp]) for cp in ("suez", "panama")}}
    if which == "undisturbed":
        rec["fullest_strait_month"] = max(
            u["utilization"] for u in sol.period_utilizations
            if u["chokepoint"] in SIX)
        rec["lowest_oil_or_gas_price"] = min(
            p["price"] for p in sol.period_prices
            if p["determinate"] and p["commodity"] != "grain")
        rec["prices"] = {f"{p['node']}|{p['commodity']}": p["price"]
                         for p in sol.prices if p["determinate"]}
        rec["canal_lanes"] = {
            f"{e}|{c}": round(v, 3) for (e, c), v in sorted(lane.items())
            if v > 1e-6 and ({"suez", "panama"} & set(straits[e])
                             or e == SUMED)}
    return setting, which, rec


def score(w):
    und = {s: w[s]["undisturbed"] for s in SETTINGS}
    none, laden = und["none"], und["laden"]
    tie = 1e-6 * none["bill"]
    rows = []

    def row(n, text, held, measured):
        rows.append({"row": n, "prediction": text, "held": bool(held),
                     "measured": measured})

    row(1, "laden: Yanbu between 20 and 60 Mt", 20 <= laden["yanbu"] <= 60,
        {"yanbu": laden["yanbu"], "real_2025": REAL_YANBU_MT})
    row(2, "laden: nobody short, no strait full, no negative oil or gas price",
        sum(laden["unmet"].values()) < tie
        and laden["fullest_strait_month"] < 1 - 1e-9
        and laden["lowest_oil_or_gas_price"] >= -1e-9,
        {"unmet": laden["unmet"], "fullest": laden["fullest_strait_month"],
         "lowest_price": laden["lowest_oil_or_gas_price"]})

    def same(run_name):
        a, b = w["none"][run_name]["unmet"], w["laden"][run_name]["unmet"]
        return max(abs(a[c] - b[c]) for c in a), {"none": a, "laden": b}
    gap, m = same("hormuz_closed")
    row(3, "laden: hormuz_closed strands the same tonnes", gap <= 0.5, m)
    gaps = {r: same(r) for r in RUNS[2:]}
    row(4, "laden: the other four shocks strand the same tonnes",
        all(g <= 0.5 for g, _ in gaps.values()),
        {r: m for r, (_, m) in gaps.items()})
    rise = laden["bill"] / none["bill"] - 1
    row(5, "laden: the ordinary bill rises by less than 2%", 0 <= rise < 0.02,
        {"none": none["bill"], "laden": laden["bill"], "rise": rise})
    pan = [sum(und[s]["through"]["panama"].values()) for s in ("none", "laden")]
    row(6, "laden: Panama carries fewer tonnes, but more than half",
        pan[0] / 2 < pan[1] < pan[0], {"none": pan[0], "laden": pan[1]})
    lng = [und[s]["through"]["suez"].get("lng", 0.0) for s in ("none", "laden")]
    row(7, "laden: LNG through Suez does not rise", lng[1] <= lng[0] + 1e-6,
        {"none": lng[0], "laden": lng[1]})
    row(8, "sumed_free: Yanbu above 100 Mt", und["sumed_free"]["yanbu"] > 100,
        {"yanbu": und["sumed_free"]["yanbu"],
         "sumed": und["sumed_free"]["sumed"]})
    rt = und["round_trip"]
    row(9, "round_trip: Yanbu below laden, nobody short",
        rt["yanbu"] < laden["yanbu"] and sum(rt["unmet"].values()) < tie,
        {"yanbu": rt["yanbu"], "unmet": rt["unmet"]})
    moves = {k: laden["prices"][k] - v for k, v in none["prices"].items()
             if k in laden["prices"]}
    worst = max(moves, key=lambda k: abs(moves[k]))
    row(10, "laden: no annual price moves by more than 12",
        abs(moves[worst]) <= 12, {"largest": worst, "move": moves[worst]})
    row(11, "suez_only: Yanbu the same as laden within 1 Mt",
        abs(und["suez_only"]["yanbu"] - laden["yanbu"]) <= 1,
        {"suez_only": und["suez_only"]["yanbu"], "laden": laden["yanbu"]})
    return rows, moves


def main():
    jobs = [(s, r) for s in SETTINGS for r in RUNS]
    worlds = {s: {} for s in SETTINGS}
    with ProcessPoolExecutor(4) as pool:
        for setting, which, rec in pool.map(run, jobs):
            worlds[setting][which] = rec
    scored, moves = score(worlds)
    OUT.write_text(json.dumps({
        "what": "M101 probe: the canal tolls in memory, on M100's all_sumed "
                "world",
        "expectations": "data/m101_staging/expectations.md (a908432)",
        "tolls_read_from": "data/m101_staging/tolls.json",
        "tolls_per_tonne": {s: table(s)[0] for s in SETTINGS},
        "sumed_charge": {s: table(s)[1] for s in SETTINGS},
        "real_yanbu_2025_mt": REAL_YANBU_MT,
        "price_moves_laden_minus_none": {
            k: round(v, 4) for k, v in sorted(moves.items())
            if abs(v) > 1e-6},
        "worlds": worlds, "scored": scored}, indent=1), encoding="utf-8")
    print("ordinary year" + " " * 9 + "".join(f"{s:>12}" for s in SETTINGS))
    for label, f in (
            ("Yanbu, Mt", lambda u: u["yanbu"]),
            ("SUMED, Mt", lambda u: u["sumed"]),
            ("bill", lambda u: u["bill"]),
            ("Suez use", lambda u: u["straits"]["suez"]),
            ("Panama use", lambda u: u["straits"]["panama"]),
            ("Bosphorus use", lambda u: u["straits"]["bosphorus"]),
            ("Suez LNG, Mt", lambda u: u["through"]["suez"].get("lng", 0.0)),
            ("Suez grain, Mt", lambda u: u["through"]["suez"].get("grain", 0.0)),
            ("Suez crude, Mt", lambda u: u["through"]["suez"].get(OIL, 0.0)),
            ("Panama LNG, Mt", lambda u: u["through"]["panama"].get("lng", 0.0)),
            ("Panama grain", lambda u: u["through"]["panama"].get("grain", 0.0)),
            ("Panama crude", lambda u: u["through"]["panama"].get(OIL, 0.0))):
        print(f"{label:22}" + "".join(
            f"{f(worlds[s]['undisturbed']):12.2f}" for s in SETTINGS))
    for r in RUNS[1:]:
        print(r)
        for c in (OIL, "lng", "grain"):
            print(f"  unmet {c:14}" + "".join(
                f"{worlds[s][r]['unmet'][c]:12.2f}" for s in SETTINGS))
        print(f"  {'bill':20}" + "".join(
            f"{worlds[s][r]['bill']:12.0f}" for s in SETTINGS))
        print(f"  {'Yanbu':20}" + "".join(
            f"{worlds[s][r]['yanbu']:12.1f}" for s in SETTINGS))
    for s in scored:
        print("HELD " if s["held"] else "WRONG", s["row"], s["prediction"],
              json.dumps(s["measured"])[:230])


if __name__ == "__main__":
    main()
