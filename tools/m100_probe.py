"""M100 probe - the pipes and the rails corrected in memory.

    .venv\\Scripts\\python.exe tools/m100_probe.py

The human's four choices and twelve predictions are in
data/m100_staging/expectations.md, committed at 127397b before this file
existed. Every ceiling here is READ from data/m99_staging/pipes.json; none
is retyped. Lanes are put on World objects in memory. Nothing here is data:
M101 writes the dataset, after the human has read this.

Writes snapshots/pipes_probe.json and scores its own predictions.
"""
import copy
import functools
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                          # noqa: E402
from engine.solver import solve                                   # noqa: E402
from engine.world import Chokepoint, Edge, Node, load             # noqa: E402
from hormuz_2026 import _without_authorisation                    # noqa: E402

OIL = "crude_oil"
OUT = ROOT / "snapshots" / "pipes_probe.json"
STAGED = ROOT / "data" / "m99_staging" / "pipes.json"
WORLDS = ("base", "ceilings", "canada", "endings", "pipes", "all",
          "all_sumed")
PARTS = {"ceilings": {"ceilings"}, "canada": {"canada"},
         "endings": {"endings"}, "pipes": {"pipes"},
         "all": {"ceilings", "canada", "endings", "pipes"},
         "all_sumed": {"ceilings", "canada", "endings", "pipes", "sumed"}}
RUNS = ("undisturbed", "hormuz_closed", "hormuz_2026", "hormuz_2026_timed",
        "hormuz_2026_no_release", "hormuz_2026_surprise_3",
        "russia_oil_embargo", "spr_2022", "suez_closed")
STRAITS = ("hormuz", "malacca", "suez", "bab_el_mandeb", "panama",
           "bosphorus")
PIPE_RATE = 0.6          # the dataset's own discount per tonne-km for a pipe

RED_SEA = "saudi_red_sea"
# Yanbu is not in searoute's port list. A map coordinate, flagged: M101
# must source it before any distance from it enters the dataset.
YANBU = (38.06, 24.09)
# node -> (lon, lat) of the ports the dataset already uses (build_world.PORTS)
RED_SEA_LANES = {            # destination: straits passed, in order
    "india": ["bab_el_mandeb"],
    "china": ["bab_el_mandeb", "malacca"],
    "japan": ["bab_el_mandeb", "malacca"],
    "south_korea": ["bab_el_mandeb", "malacca"],
    "southeast_asia": ["bab_el_mandeb", "malacca"],
    "europe_med": ["suez"],
    "europe_nw": ["suez"],
    "united_states": ["suez"],
}
# pipe lengths in km: MAP ESTIMATES, as the eight existing pipes' are
NEW_PIPES = {     # staged name -> (edge id, from, to, straits, pipe km, sea leg)
    "Caspian Pipeline Consortium (CPC)":
        ("caspian__europe_med__pipe", "caspian", "europe_med", ["bosphorus"],
         1500, ("russia", "europe_med")),
    "Atyrau-Samara":
        ("caspian__russia__pipe", "caspian", "russia", [], 700, None),
    "Iraq-Turkey (Kirkuk-Ceyhan / Silopi-Ceyhan)":
        ("iraq__turkey__pipe", "iraq", "turkey", [], 970, None),
    "Goreh-Jask":
        ("iran__oman__pipe", "iran", "oman", [], 1000, None),
}


@functools.lru_cache(None)
def staged():
    book = json.loads(STAGED.read_text(encoding="utf-8"))
    k = book["measured_today"]["mbd_to_mtyr"]

    def mt(rule):
        _, value, unit = rule
        return value * k if unit == "mbd" else value
    out = {"existing": {e["edge"]: mt(e["rule_value"])
                        for e in book["existing"] if e["rule_value"]},
           "missing": {m["name"]: mt(m["rule_value"])
                       for m in book["missing"]},
           "k": k}
    canada = next(m for m in book["missing"] if m["from"] == "canada")
    by = {f[0]: f[1] * (k if f[2] == "mbd" else 1) for f in canada["figures"]}
    out["canada_figures"] = by
    return out


@functools.lru_cache(None)
def sea_km(a, b, canal):
    """Sea distance between two (lon, lat) points; `canal` says whether the
    lane is meant to use Suez (see build_world.sea_distance_km)."""
    import searoute
    restrict = ["northwest", "panama"] + ([] if canal else ["suez"])
    r = searoute.searoute(list(a), list(b), units="km", restrictions=restrict)
    return r["properties"]["length"]


def port(node):
    from build_world import PORTS
    return (PORTS[node][2], PORTS[node][3])


def canada_outlets():
    """(Pacific, Atlantic) in Mt/yr, from the staged figures."""
    figs = staged()["canada_figures"]
    pac = next(v for k, v in figs.items() if "Westridge" in k and "+" not in k)
    atl = next(v for k, v in figs.items() if "Newfoundland" in k
               and "+" not in k)
    return pac, atl


def build(name):
    world = load(ROOT / "data" / "world.json")
    if name == "base":
        return world, {}
    parts, s = PARTS[name], staged()
    w = copy.deepcopy(world)
    edge = {e.id: e for e in w.edges}
    built = {}
    if "ceilings" in parts:
        for eid in ("saudi_arabia__oman__pipe", "caspian__turkey__pipe"):
            built[eid] = [edge[eid].capacity, s["existing"][eid]]
            edge[eid].capacity = s["existing"][eid]
    if "canada" in parts:
        pac, atl = canada_outlets()
        w.chokepoints.append(Chokepoint(
            id="westridge", name="Westridge terminal (Canada, Pacific)",
            xy=(14, 26), capacity=pac, capacity_real=pac,
            capacity_basis="authority"))
        for eid, cap, gate in (("canada__japan", None, ["westridge"]),
                               ("canada__china", None, ["westridge"]),
                               ("canada__europe_nw", atl, [])):
            old = edge[eid]
            old.commodities = [c for c in old.commodities if c != OIL]
            w.edges.append(Edge(
                id=eid + "__crude", frm=old.frm, to=old.to, cost=old.cost,
                capacity=cap, chokepoints=gate, commodities=[OIL],
                mode="sea", distance_km=old.distance_km))
        built["canada"] = {"pacific": pac, "atlantic": atl}
    if "endings" in parts:
        pipe = edge["saudi_arabia__oman__pipe"]
        w.nodes.append(Node(
            id=RED_SEA, name="Yanbu (Saudi Red Sea coast)", xy=(57, 44),
            production={c: 0.0 for c in w.commodities},
            consumption={c: 0.0 for c in w.commodities}))
        pipe.to = RED_SEA
        lanes = {}
        for dest, straits in RED_SEA_LANES.items():
            km = sea_km(YANBU, port(dest), "suez" in straits)
            lanes[dest] = km
            w.edges.append(Edge(
                id=f"{RED_SEA}__{dest}", frm=RED_SEA, to=dest,
                cost=km / 1000, capacity=None, chokepoints=straits,
                commodities=[OIL], mode="sea", distance_km=km))
        built["red_sea_lanes_km"] = lanes
    if "pipes" in parts:
        for staged_name, (eid, frm, to, straits, km, leg) in NEW_PIPES.items():
            cost = km / 1000 * PIPE_RATE
            if leg:
                cost += sea_km(port(leg[0]), port(leg[1]), True) / 1000
            cap = s["missing"][staged_name]
            w.edges.append(Edge(
                id=eid, frm=frm, to=to, cost=cost, capacity=cap,
                chokepoints=straits, commodities=[OIL], mode="pipeline",
                distance_km=km))
            built[eid] = {"capacity": cap, "cost": cost}
    if "sumed" in parts:
        canal = next(e for e in w.edges if e.id == f"{RED_SEA}__europe_med")
        cap = s["missing"]["SUMED"]
        w.edges.append(Edge(
            id=f"{RED_SEA}__europe_med__pipe", frm=RED_SEA, to="europe_med",
            cost=canal.cost, capacity=cap, chokepoints=[], commodities=[OIL],
            mode="pipeline", distance_km=canal.distance_km))
        built["sumed"] = {"capacity": cap, "cost": canal.cost,
                          "note": "priced as the canal lane beside it"}
    return w, built


def scenario(name):
    return json.loads((ROOT / "scenarios" / f"{name}.json")
                      .read_text(encoding="utf-8"))


def run(job):
    name, which = job
    world, built = build(name)
    if which == "undisturbed":
        shocked, sol = world, solve(world)
    elif which == "hormuz_2026_surprise_3":
        shocked = world
        sol = shock.solve_surprise(world, scenario("hormuz_2026_timed"), 3)
    elif which == "hormuz_2026_no_release":
        shocked = shock.apply(world, _without_authorisation(
            scenario("hormuz_2026_timed")))
        sol = solve(shocked)
    else:
        shocked = shock.apply(world, scenario(which))
        sol = solve(shocked)
    unmet, by_node = defaultdict(float), {}
    for r in sol.shortages:
        unmet[r["commodity"]] += r["volume"]
        if r["commodity"] == OIL:
            by_node[r["node"]] = r["volume"]
    flow = defaultdict(float)
    for f in sol.flows:
        if f["commodity"] == OIL:
            flow[f["edge"]] += f["volume"]
    capped = {e.id: e.capacity for e in world.edges if e.capacity}
    used = defaultdict(float)
    for r in sol.period_production:
        if r["commodity"] == OIL:
            used[r["node"]] += r["volume"]
    rec = {"bill": sol.total_cost,
           "unmet": {c: unmet.get(c, 0.0) for c in (OIL, "lng", "grain")},
           "oil_unmet_by_node": by_node,
           "straits": {u["chokepoint"]: u["utilization"]
                       for u in sol.utilizations},
           "capped_lane_oil": {e: flow.get(e, 0.0) for e in capped},
           "capped_lane_ceiling": capped,
           "red_sea_lane_oil": {e: v for e, v in flow.items()
                                if e.startswith(RED_SEA)},
           "canada_sea_oil": sum(v for e, v in flow.items()
                                 if e.startswith("canada__")
                                 and "united_states" not in e),
           "caspian_idle": next(n.production.get(OIL, 0.0) for n in world.nodes
                                if n.id == "caspian") - used["caspian"]}
    if which == "undisturbed":
        rec["built"] = built
        low = [p for p in sol.period_prices
               if p["determinate"] and p["commodity"] != "grain"]
        rec["lowest_oil_or_gas_price"] = min(p["price"] for p in low)
        rec["fullest_strait_month"] = max(
            u["utilization"] for u in sol.period_utilizations
            if u["chokepoint"] in STRAITS)
        # all cargo on the lane against its ceiling, not crude alone
        total = defaultdict(float)
        for f in sol.flows:
            total[f["edge"]] += f["volume"]
        rec["lanes_full"] = sorted(e for e, c in capped.items()
                                   if total.get(e, 0.0) >= c - 1e-6)
    return name, which, rec


def score(w):
    def oil(world, which):
        return w[world][which]["unmet"][OIL]

    def moved(world):
        return max(abs(w[world][r]["unmet"][c] - w["base"][r]["unmet"][c])
                   for r in RUNS for c in (OIL, "lng", "grain"))
    und = {n: w[n]["undisturbed"] for n in WORLDS}
    healthy = {n: [sum(u["unmet"].values()), u["fullest_strait_month"],
                   u["lowest_oil_or_gas_price"]] for n, u in und.items()}
    bill = {n: und[n]["bill"] / und["base"]["bill"] - 1 for n in WORLDS}
    saudi = und["endings"]["capped_lane_oil"]["saudi_arabia__oman__pipe"]
    p = und["pipes"]
    quiet = max(oil(n, r) for n in WORLDS
                for r in ("russia_oil_embargo", "spr_2022", "suez_closed"))
    sumed_unmet = max(abs(w["all_sumed"][r]["unmet"][c] - w["all"][r]["unmet"][c])
                      for r in RUNS for c in (OIL, "lng", "grain"))
    sumed_bill = max(abs(w["all_sumed"][r]["bill"] / w["all"][r]["bill"] - 1)
                     for r in RUNS)
    surprise = oil("base", "hormuz_2026_surprise_3") \
        - oil("all", "hormuz_2026_surprise_3")
    rows = [
        (1, "every world healthy undisturbed", healthy,
         all(h[0] < 1e-6 and h[1] < 1 and h[2] > -1e-6
             for h in healthy.values())),
        (2, "ceilings, Hormuz closed: 444 to 456",
         oil("ceilings", "hormuz_closed"),
         444 <= oil("ceilings", "hormuz_closed") <= 456),
        (3, "canada: no shortage moves 1 Mt; undisturbed bill up 0.3 to 2.5%",
         [moved("canada"), bill["canada"]],
         moved("canada") <= 1 and .003 <= bill["canada"] <= .025),
        (4, "endings: no shortage moves 1 Mt; bill not up; Saudi line "
            "carries over 20 Mt undisturbed",
         [moved("endings"), bill["endings"], saudi],
         moved("endings") <= 1 and bill["endings"] <= 1e-9 and saudi > 20),
        (5, "pipes, Hormuz closed: 370 to 380", oil("pipes", "hormuz_closed"),
         370 <= oil("pipes", "hormuz_closed") <= 380),
        (6, "pipes undisturbed: Baku-Ceyhan and the Georgian corridor "
            "both still full",
         {e: [p["capped_lane_oil"][e], p["capped_lane_ceiling"][e]]
          for e in ("caspian__turkey__pipe", "caspian__europe_med")},
         all(e in p["lanes_full"]
             for e in ("caspian__turkey__pipe", "caspian__europe_med"))),
        (7, "all, Hormuz closed: 395 to 404", oil("all", "hormuz_closed"),
         395 <= oil("all", "hormuz_closed") <= 404),
        (8, "all, 2026 all year: 180 to 190", oil("all", "hormuz_2026"),
         180 <= oil("all", "hormuz_2026") <= 190),
        (9, "2026 four months foreseen: all under 0.5; ceilings 5 to 15",
         [oil("all", "hormuz_2026_timed"), oil("ceilings", "hormuz_2026_timed")],
         oil("all", "hormuz_2026_timed") < .5
         and 5 <= oil("ceilings", "hormuz_2026_timed") <= 15),
        (10, "all, learned in month 3: 3 to 12 Mt less than base", surprise,
         3 <= surprise <= 12),
        (11, "2022 and Suez closed: nobody short of crude in any world",
         quiet, quiet < 1e-6),
        (12, "SUMED: no shortage moves 0.1 Mt, no bill 0.2%",
         [sumed_unmet, sumed_bill], sumed_unmet <= .1 and sumed_bill <= .002),
    ]
    return [{"row": r, "prediction": t, "measured": m, "held": bool(h)}
            for r, t, m, h in rows]


def bypass(w, name):
    """Crude that leaves the Gulf with Hormuz shut, lane by lane."""
    f = w[name]["hormuz_closed"]["capped_lane_oil"]
    return {e: f[e] for e in ("saudi_arabia__oman__pipe", "uae__oman__pipe",
                              "iraq__turkey__pipe", "iran__oman__pipe")
            if e in f}


def main():
    jobs = [(w, r) for w in WORLDS for r in RUNS]
    worlds = {w: {} for w in WORLDS}
    with ProcessPoolExecutor(4) as pool:
        for name, which, rec in pool.map(run, jobs):
            worlds[name][which] = rec
    scored = score(worlds)
    OUT.write_text(json.dumps({
        "what": "M100: the corrected pipes and rails in memory, by cause",
        "expectations": "data/m100_staging/expectations.md (127397b)",
        "ceilings_read_from": "data/m99_staging/pipes.json",
        "bypass_with_hormuz_closed": {n: bypass(worlds, n) for n in WORLDS},
        "worlds": worlds, "scored": scored}, indent=1), encoding="utf-8")
    print("crude nobody gets, Mt" + " " * 6
          + "".join(f"{w:>11}" for w in WORLDS))
    for r in RUNS[1:]:
        print(f"{r:27}" + "".join(
            f"{worlds[w][r]['unmet'][OIL]:11.1f}" for w in WORLDS))
    print("bill" + " " * 23 + "".join(f"{w:>11}" for w in WORLDS))
    for r in RUNS:
        print(f"{r:27}" + "".join(
            f"{worlds[w][r]['bill']:11.0f}" for w in WORLDS))
    for w in WORLDS:
        u = worlds[w]["undisturbed"]
        print(f"{w:10} straits", {k: round(v, 2) for k, v in u["straits"].items()},
              "\n" + " " * 11 + "full lanes", u["lanes_full"], "canada by sea",
              round(u["canada_sea_oil"], 1), "red sea",
              {k: round(v, 1) for k, v in u["red_sea_lane_oil"].items()})
        b = bypass(worlds, w)
        print(" " * 11 + "bypass with Hormuz shut",
              {k: round(v, 1) for k, v in b.items()}, "total",
              round(sum(b.values()), 1))
    for s in scored:
        print("HELD " if s["held"] else "WRONG", s["row"], s["prediction"],
              s["measured"] if s["row"] != 1 else "")


if __name__ == "__main__":
    main()
