"""M104 probe: each cargo at its own sea freight rate, in memory.

Nothing here touches the dataset. Rates are read from
data/m103_staging/freight.json (`chosen`, the human's choices at M103's
stop). Expectations were committed first (data/m104_staging/expectations.md,
a8c7fc9).

HOW THE RATE GETS IN, and why it is a probe-only device. An Edge carries one
cost for every cargo. This wraps the solver's own `_build` and adds, per
cargo, (rate - 1.0) x the SEA part of the lane's cost to the cost vector, in
the same per-column record the canal tolls use, so both HiGHS calls and the
bill see it. The real build needs this as data on the lane: M105's engine
step, not this file's.

The sea part of a lane: all of a sea lane's cost; the sea leg of the CPC
lane; the canal lane SUMED is priced beside. Pipelines (0.6) and rail (1.0)
do not change, by the human's choice 4a.

    python tools/m104_probe.py
"""
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver            # noqa: E402
from engine.world import load               # noqa: E402

OUT = ROOT / "snapshots" / "freight_probe.json"
STAGED = json.loads((ROOT / "data" / "m103_staging" / "freight.json")
                    .read_text(encoding="utf-8"))
RATE = STAGED["chosen"]["per_1000km"]
TARIFF = STAGED["chosen"]["pipeline_tariff_case"]
TOLLS = json.loads((ROOT / "data" / "m101_staging" / "tolls.json")
                   .read_text(encoding="utf-8"))
OIL, GAS, GRAIN = "crude_oil", "lng", "grain"
CPC, SAMARA = "caspian__europe_med__pipe", "caspian__russia__pipe"
SUMED, YANBU_PIPE = ("saudi_red_sea__europe_med__pipe",
                     "saudi_arabia__saudi_red_sea__pipe")
PIPE_FACTOR = 0.6
CASES = {
    "today": {}, "oil": {"cargo": [OIL]}, "grain": {"cargo": [GRAIN]},
    "gas": {"cargo": [GAS]}, "all": {"cargo": [OIL, GRAIN, GAS]},
    "all_tariff": {"cargo": [OIL, GRAIN, GAS], "tariff": True},
    "gastoll_only": {"gastoll": "laden_per_tonne"},
    "all_gastoll": {"cargo": [OIL, GRAIN, GAS], "gastoll": "laden_per_tonne"},
    "all_gastoll_rt": {"cargo": [OIL, GRAIN, GAS],
                       "gastoll": "round_trip_per_tonne"},
    # ADDED AFTER THE FIRST RUN, so NOT predicted: the first run put Yanbu at
    # 115 Mt against a real 38, and a freight rate for a round voyage sits
    # beside a toll for the loaded passage only. These two charge oil and
    # grain the canal both ways (the brief's decision 7 asks it).
    "all_rt": {"cargo": [OIL, GRAIN, GAS], "rt": True},
    "all_rt_gastoll": {"cargo": [OIL, GRAIN, GAS], "rt": True,
                       "gastoll": "round_trip_per_tonne"},
}
RUNS = ("undisturbed", "hormuz_closed", "hormuz_2026_timed", "suez_closed",
        "black_sea_grain_closed", "spr_2022")
# 2025 actuals, as tabled in DATA_NOTES M101 from data/m99_staging/pipes.json
# and data/m101_staging/hunt.json. Yanbu's is checked against the file below.
REAL = {"yanbu": 37.8, CPC: 64.8, "caspian__turkey__pipe": 28.2,
        "iraq__turkey__pipe": 2.7, SAMARA: 11.1, "caspian__europe_med": 0.0,
        "westridge": 22.9}


def sea_part(world, e):
    if e.mode == "sea":
        return e.cost
    if e.id == SUMED:
        return e.cost - TOLLS["suez"][OIL]["laden_per_tonne"]
    if e.mode == "pipeline":
        rest = e.cost - e.distance_km * PIPE_FACTOR / 1000
        return rest if rest > 1e-3 else 0.0
    return 0.0


_real_build = solver._build


def priced_build(case):
    spec = CASES[case]
    cargoes = spec.get("cargo", [])
    toll_key = spec.get("gastoll")

    def build(world, as_block=False):
        lp = _real_build(world, as_block=as_block)
        edges = {e.id: e for e in world.edges}
        sea = {e.id: sea_part(world, e) for e in world.edges}
        for (eid, c, _d, t), col in lp.flow_cols.items():
            extra = (RATE[c] - 1.0) * sea[eid] if c in cargoes else 0.0
            if toll_key and c == GAS:
                extra += sum(TOLLS[cp][GAS][toll_key]
                             for cp in edges[eid].chokepoints
                             if cp in ("suez", "panama"))
            if spec.get("rt") and c in (OIL, GRAIN):
                extra += sum(TOLLS[cp][c]["round_trip_per_tonne"]
                             - TOLLS[cp][c]["laden_per_tonne"]
                             for cp in edges[eid].chokepoints
                             if cp in ("suez", "panama"))
                if eid == SUMED:
                    extra += (TOLLS["suez"][OIL]["round_trip_per_tonne"]
                              - TOLLS["suez"][OIL]["laden_per_tonne"])
            if spec.get("tariff") and c == OIL:
                e = edges[eid]
                if eid == CPC:
                    extra += (TARIFF[CPC]
                              - e.distance_km * PIPE_FACTOR / 1000)
                elif eid == SAMARA:
                    extra += e.distance_km / 1000 * (
                        TARIFF[SAMARA + "_per_1000km"] - PIPE_FACTOR)
            if extra:
                lp.cost[col] += extra
                lp.war_extra[(eid, c, t)] = (
                    lp.war_extra.get((eid, c, t), 0.0) + extra)
        return lp
    return build


def run(job):
    case, which = job
    solver._build = priced_build(case)
    world = load(ROOT / "data" / "world.json")
    if which == "undisturbed":
        sol = solver.solve(world)
    else:
        scn = shock.load_scenario(ROOT / "scenarios" / f"{which}.json")
        sol = solver.solve(shock.apply(world, scn))
    unmet = defaultdict(float)
    for r in sol.shortages:
        unmet[r["commodity"]] += r["volume"]
    lane = defaultdict(float)
    through = defaultdict(lambda: defaultdict(float))
    edges = {e.id: e for e in world.edges}
    for f in sol.flows:
        lane[f["edge"]] += f["volume"]
        for cp in edges[f["edge"]].chokepoints:
            through[cp][f["commodity"]] += f["volume"]
    kinds = {c.id: c.kind for c in world.chokepoints}
    rec = {"bill": sol.total_cost,
           "carrying_charge": sol.carrying_charge,
           "unmet": {c: unmet.get(c, 0.0) for c in (OIL, GAS, GRAIN)},
           "yanbu": lane[YANBU_PIPE], "sumed": lane[SUMED],
           "straits": {u["chokepoint"]: u["utilization"]
                       for u in sol.utilizations},
           "through": {cp: dict(through[cp]) for cp in ("suez", "panama")},
           "land_lanes": {e.id: round(lane[e.id], 3) for e in world.edges
                          if e.mode != "sea"}}
    if which == "undisturbed":
        rec["fullest_strait_month"] = max(
            u["utilization"] for u in sol.period_utilizations
            if kinds[u["chokepoint"]] == "strait")
        rec["lowest_oil_or_gas_price"] = min(
            p["price"] for p in sol.period_prices
            if p["determinate"] and p["commodity"] != GRAIN)
        rec["prices"] = {f"{p['node']}|{p['commodity']}": p["price"]
                         for p in sol.prices if p["determinate"]}
        rec["full_lanes"] = sorted(
            e.id for e in world.edges if e.capacity
            and lane[e.id] >= e.capacity * (1 - 1e-6))
    return case, which, rec


def score(w):
    und = {s: w[s]["undisturbed"] for s in CASES}
    today, al = und["today"], und["all"]
    tie = 1e-6 * today["bill"]
    rows = []

    def row(n, text, held, measured):
        rows.append({"row": n, "prediction": text, "held": bool(held),
                     "measured": measured})

    row(1, "all: nobody short, no strait full, no negative oil or gas price",
        sum(al["unmet"].values()) < tie
        and al["fullest_strait_month"] < 1 - 1e-9
        and al["lowest_oil_or_gas_price"] >= -1e-9,
        {"unmet": al["unmet"], "fullest": al["fullest_strait_month"],
         "lowest_price": al["lowest_oil_or_gas_price"]})
    rise = al["bill"] - today["bill"]
    row(2, "all: the ordinary bill rises by 8,000 to 16,000",
        8000 <= rise <= 16000,
        {"today": today["bill"], "all": al["bill"], "rise": rise})

    def same(run_name):
        a, b = w["today"][run_name]["unmet"], w["all"][run_name]["unmet"]
        return max(abs(a[c] - b[c]) for c in a), {"today": a, "all": b}
    gap, m = same("hormuz_closed")
    row(3, "all: hormuz_closed strands the same tonnes", gap <= 0.5, m)
    gaps = {r: same(r) for r in RUNS[2:]}
    row(4, "all: the other four shocks strand the same tonnes",
        all(g <= 0.5 for g, _ in gaps.values()),
        {r: m for r, (_, m) in gaps.items()})
    sz = [und[s]["through"]["suez"].get(OIL, 0.0) for s in ("today", "all")]
    row(5, "all: Yanbu ships more than today, and more crude passes Suez",
        al["yanbu"] > today["yanbu"] + 1e-6 and sz[1] > sz[0] + 1e-6,
        {"yanbu": [today["yanbu"], al["yanbu"]], "suez_crude": sz})
    pg = al["through"]["panama"].get(GAS, 0.0)
    row(6, "all: Panama carries under 1 Mt of gas", pg < 1.0,
        {"panama": al["through"]["panama"]})
    g = {s: und[s]["through"]["suez"].get(GAS, 0.0)
         for s in ("today", "gastoll_only", "all", "all_gastoll",
                   "all_gastoll_rt")}
    row(7, "gastoll_only: under 1 Mt of gas through Suez; all_gastoll: "
           "within 1 Mt of all",
        g["gastoll_only"] < 1.0 and abs(g["all_gastoll"] - g["all"]) <= 1.0,
        g)
    land = [sum(und[s]["land_lanes"].values()) for s in ("today", "all")]
    cpc = [und[s]["land_lanes"][CPC] for s in ("today", "all")]
    row(8, "all: pipes and rail carry more in total, and CPC more",
        land[1] > land[0] + 1e-6 and cpc[1] > cpc[0] + 1e-6,
        {"land_total": land, "cpc": cpc})

    def worst(case, keep):
        mv = {k: und[case]["prices"][k] - v
              for k, v in today["prices"].items()
              if k in und[case]["prices"] and keep(k.split("|")[1])}
        k = max(mv, key=lambda k: abs(mv[k]))
        return k, mv[k], mv
    k1, v1, _ = worst("gas", lambda c: c != GAS)
    k2, v2, _ = worst("oil", lambda c: c == GAS)
    row(9, "gas alone moves no oil or grain price by more than 0.5; oil "
           "alone moves no gas price by more than 0.5",
        abs(v1) <= 0.5 and abs(v2) <= 0.5,
        {"gas_case_largest_other": [k1, v1],
         "oil_case_largest_gas": [k2, v2]})
    tf = und["all_tariff"]["land_lanes"]
    row(10, "all_tariff: CPC carries less than in all; Atyrau-Samara under "
            "17.5",
        tf[CPC] < al["land_lanes"][CPC] - 1e-6 and tf[SAMARA] < 17.5 - 1e-6,
        {"cpc": [al["land_lanes"][CPC], tf[CPC]],
         "samara": [al["land_lanes"][SAMARA], tf[SAMARA]]})
    d = [w[s]["suez_closed"]["bill"] - und[s]["bill"]
         for s in ("today", "all")]
    row(11, "all: closing Suez adds more to the bill than today",
        d[1] > d[0], {"today": d[0], "all": d[1]})
    k3, _, mv = worst("all", lambda c: c == GAS)
    top = max(mv.values())
    row(12, "all: the largest gas price rise is between 10 and 50",
        10 <= top <= 50,
        {"largest": max(mv, key=mv.get), "rise": top,
         "smallest": min(mv.values())})
    return rows


def main():
    world = load(ROOT / "data" / "world.json")
    hunt = json.loads((ROOT / "data" / "m101_staging" / "hunt.json")
                      .read_text(encoding="utf-8"))
    assert abs(REAL["yanbu"]
               - hunt["yanbu_normal_year"]["crude_exports_2025_mt"]) < 0.05
    for e in world.edges:                       # the sea-part rule, checked
        if e.mode == "pipeline" and e.id not in (CPC, SUMED):
            assert sea_part(world, e) == 0.0, e.id
    jobs = [(s, r) for s in CASES for r in RUNS]
    worlds = {s: {} for s in CASES}
    with ProcessPoolExecutor(4) as pool:
        for case, which, rec in pool.map(run, jobs):
            worlds[case][which] = rec
    scored = score(worlds)
    und = {s: worlds[s]["undisturbed"] for s in CASES}
    card = {}
    for s in CASES:
        u = und[s]
        model = {"yanbu": u["yanbu"], "westridge": u["straits"]["westridge"]
                 * next(c.capacity for c in world.chokepoints
                        if c.id == "westridge")}
        model.update({k: u["land_lanes"][k] for k in REAL
                      if k in u["land_lanes"]})
        card[s] = {"model": {k: round(v, 2) for k, v in model.items()},
                   "gap_sum": round(sum(abs(model[k] - REAL[k])
                                        for k in REAL), 2),
                   "panama": {k: round(v, 2)
                              for k, v in u["through"]["panama"].items()},
                   "suez": {k: round(v, 2)
                            for k, v in u["through"]["suez"].items()},
                   "full_lanes": u["full_lanes"]}
    OUT.write_text(json.dumps({
        "what": "M104 probe: each cargo at its own sourced sea freight "
                "rate, in memory, on the M101 dataset",
        "expectations": "data/m104_staging/expectations.md (a8c7fc9)",
        "rates_read_from": "data/m103_staging/freight.json (chosen)",
        "rates_per_1000km": RATE, "pipeline_tariff_case": TARIFF,
        "cases": {k: v for k, v in CASES.items()},
        "real_2025": REAL, "against_2025": card,
        "worlds": worlds, "scored": scored}, indent=1), encoding="utf-8")

    print(f"rates: {RATE}\n")
    print(f"{'case':16}{'bill':>10}{'Yanbu':>7}{'CPC':>6}{'BTC':>6}{'IrTk':>6}"
          f"{'Sam':>6}{'Geo':>6}{'Wst':>6}{'gap':>7}{'SuezOil':>8}"
          f"{'SuezGas':>8}{'Panama':>7}")
    for s in CASES:
        m, u = card[s]["model"], und[s]
        print(f"{s:16}{u['bill']:10.0f}{m['yanbu']:7.1f}{m[CPC]:6.1f}"
              f"{m['caspian__turkey__pipe']:6.1f}{m['iraq__turkey__pipe']:6.1f}"
              f"{m[SAMARA]:6.1f}{m['caspian__europe_med']:6.1f}"
              f"{m['westridge']:6.1f}{card[s]['gap_sum']:7.1f}"
              f"{u['through']['suez'].get(OIL, 0):8.1f}"
              f"{u['through']['suez'].get(GAS, 0):8.1f}"
              f"{sum(u['through']['panama'].values()):7.1f}")
    print(f"{'real 2025':16}{'':10}{REAL['yanbu']:7.1f}{REAL[CPC]:6.1f}"
          f"{REAL['caspian__turkey__pipe']:6.1f}"
          f"{REAL['iraq__turkey__pipe']:6.1f}{REAL[SAMARA]:6.1f}"
          f"{0.0:6.1f}{REAL['westridge']:6.1f}")
    print()
    for which in RUNS[1:]:
        for s in ("today", "all", "all_rt_gastoll"):
            r = worlds[s][which]
            print(f"{which:24}{s:14}bill {r['bill']:11.1f}  unmet "
                  + "  ".join(f"{c} {v:7.2f}" for c, v in r["unmet"].items()))
    print()
    for r in scored:
        print(f"{'HELD ' if r['held'] else 'WRONG'} {r['row']:2d}. "
              f"{r['prediction']}")
    print(f"\n{sum(r['held'] for r in scored)} of {len(scored)} held; "
          f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
