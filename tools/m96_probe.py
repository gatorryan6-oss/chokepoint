"""M96 probe - when the oil ledger is closed, which oil results survive?

    .venv\\Scripts\\python.exe tools/m96_probe.py

The worlds and ten predictions are in data/m96_staging/expectations.md,
committed at 2b5974c before this file existed. Crude output and demand are
put on World objects in memory; every tank and every legal obligation keeps
today's level. Nothing here is data: M97 writes the dataset, after the human
has read this.

Writes snapshots/oil_probe.json and scores its own predictions.
"""
import copy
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
from engine.world import load                                     # noqa: E402
from hormuz_2026 import _without_authorisation                    # noqa: E402

OIL = "crude_oil"
OUT = ROOT / "snapshots" / "oil_probe.json"
NET = ROOT / "data" / "m96_staging" / "oil_net.json"
WORLDS = ("base", "net", "net_capacity_only", "net_old_places")
RUNS = ("undisturbed", "hormuz_closed", "hormuz_2026", "hormuz_2026_timed",
        "hormuz_2026_no_release", "hormuz_2026_surprise_3",
        "russia_oil_embargo", "spr_2022", "suez_closed")


def scenario(name):
    return json.loads((ROOT / "scenarios" / f"{name}.json")
                      .read_text(encoding="utf-8"))


def idle_by_node(world, sol):
    used = defaultdict(float)
    for r in sol.period_production:
        if r["commodity"] == OIL:
            used[r["node"]] += r["volume"]
    return {n.id: n.production.get(OIL, 0.0) - used[n.id]
            for n in world.nodes if n.production.get(OIL, 0.0) - used[n.id] > .05}


GULF = ("saudi_arabia", "iraq", "iran", "kuwait", "uae", "qatar")


def gulf_dependence(world):
    """Added after the first run, no prediction. What everyone outside the
    Gulf needs from it: their demand less their own capacity. This, and not
    where the solver happens to leave wells idle, is what a closed Hormuz
    exposes. Idle wells are a freight choice: the far ones."""
    out = [n for n in world.nodes if n.id not in GULF]
    cap = sum(n.production.get(OIL, 0.0) for n in out)
    use = sum(n.consumption.get(OIL, 0.0) for n in out)
    return {"outside_capacity": cap, "outside_demand": use,
            "needed_from_the_gulf": use - cap}


def build(name):
    # the world the probe was run on: M97 has since written `net` into the data
    world = load(ROOT / "snapshots" / "pre_m97" / "world.json")
    if name == "base":
        return world
    book = json.loads(NET.read_text(encoding="utf-8"))
    ledger = book["spare_capacity_only" if name == "net_capacity_only"
                  else "chosen"]
    old_idle = idle_by_node(world, solve(world)) \
        if name == "net_old_places" else None
    out = copy.deepcopy(world)
    for node in out.nodes:
        row = ledger["nodes"][node.id]
        node.consumption[OIL] = row["demand"]
        node.production[OIL] = row["capacity"]
    if old_idle:
        # take the slack off producers' capacity evenly, then put the same
        # tonnes back where today's dataset leaves oil idle
        rows, slack = ledger["nodes"], ledger["slack_mt"]
        real = {n: r["capacity"] - r["spare_capacity"] for n, r in rows.items()}
        cut = 1 - ledger["stored_mt"] / sum(real.values())
        for node in out.nodes:
            node.production[OIL] = real[node.id] * cut + \
                slack * old_idle.get(node.id, 0.0) / sum(old_idle.values())
        assert abs(sum(n.production[OIL] - n.consumption[OIL]
                       for n in out.nodes) - slack) < 1e-6
    return out


def run(job):
    name, which = job
    world = build(name)
    if which == "undisturbed":
        sol = solve(world)
    elif which == "hormuz_2026_surprise_3":
        sol = shock.solve_surprise(world, scenario("hormuz_2026_timed"), 3)
    elif which == "hormuz_2026_no_release":
        sol = solve(shock.apply(world, _without_authorisation(
            scenario("hormuz_2026_timed"))))
    else:
        sol = solve(shock.apply(world, scenario(which)))
    unmet, months, by_node = defaultdict(float), defaultdict(float), {}
    for s in sol.period_shortages:
        unmet[s["commodity"]] += s["volume"]
        if s["commodity"] == OIL:
            months[s["month"]] += s["volume"]
            by_node[s["node"]] = by_node.get(s["node"], 0.0) + s["volume"]
    rec = {"bill": sol.total_cost,
           "unmet": {c: unmet.get(c, 0.0) for c in (OIL, "lng", "grain")},
           "oil_unmet_by_month": dict(months), "oil_unmet_by_node": by_node,
           "straits": {u["chokepoint"]: u["utilization"]
                       for u in sol.utilizations}}
    if which == "undisturbed":
        rec["gulf_dependence"] = gulf_dependence(world)
        rec["oil_idle_by_node"] = idle_by_node(world, sol)
        low = [p for p in sol.period_prices
               if p["determinate"] and p["commodity"] != "grain"]
        rec["lowest_oil_or_gas_price"] = min(p["price"] for p in low)
        rec["fullest_strait_month"] = max(
            u["utilization"] for u in sol.period_utilizations)
        rec["oil_prices"] = {p["node"]: p["price"] for p in sol.prices
                             if p["commodity"] == OIL and p["determinate"]}
    return name, which, rec


def score(w):
    def oil(world, which):
        return w[world][which]["unmet"][OIL]
    u, b = w["net"]["undisturbed"], w["base"]["undisturbed"]
    old = w["net_old_places"]["hormuz_closed"]["unmet"][OIL]
    rows = [
        (1, "healthy: fed, no strait full, no negative oil or gas price",
         [sum(u["unmet"].values()), u["fullest_strait_month"],
          u["lowest_oil_or_gas_price"]],
         sum(u["unmet"].values()) < 1e-6 and u["fullest_strait_month"] < 1
         and u["lowest_oil_or_gas_price"] > -1e-6),
        (2, "bill up 5 to 25 per cent", u["bill"] / b["bill"] - 1,
         .05 <= u["bill"] / b["bill"] - 1 <= .25),
        (3, "hormuz between 56.7 and 80 per cent", u["straits"]["hormuz"],
         b["straits"]["hormuz"] < u["straits"]["hormuz"] < .8),
        (4, "closed all year: 400 to 520", oil("net", "hormuz_closed"),
         400 <= oil("net", "hormuz_closed") <= 520),
        (5, "2026 all year: 190 to 300", oil("net", "hormuz_2026"),
         190 <= oil("net", "hormuz_2026") <= 300),
        (6, "2026 four months foreseen: 5 to 40",
         oil("net", "hormuz_2026_timed"),
         5 <= oil("net", "hormuz_2026_timed") <= 40),
        (7, "2026 learned in month 3: 45 to 90",
         oil("net", "hormuz_2026_surprise_3"),
         45 <= oil("net", "hormuz_2026_surprise_3") <= 90),
        (8, "2022: nobody short",
         [oil("net", "russia_oil_embargo"), oil("net", "spr_2022")],
         oil("net", "russia_oil_embargo") + oil("net", "spr_2022") < 1e-6),
        (9, "control short by at least 100 less than net", old,
         oil("net", "hormuz_closed") - old >= 100),
        (10, "option not chosen within 80 of net",
         oil("net_capacity_only", "hormuz_closed"),
         abs(oil("net_capacity_only", "hormuz_closed")
             - oil("net", "hormuz_closed")) <= 80),
    ]
    return [{"row": r, "prediction": p, "measured": m, "held": bool(h)}
            for r, p, m, h in rows]


def main():
    jobs = [(w, r) for w in WORLDS for r in RUNS]
    worlds = {w: {} for w in WORLDS}
    with ProcessPoolExecutor(4) as pool:
        for name, which, rec in pool.map(run, jobs):
            worlds[name][which] = rec
    scored = score(worlds)
    OUT.write_text(json.dumps({
        "what": "M96: the netted oil ledger in memory, against today's world",
        "expectations": "data/m96_staging/expectations.md (2b5974c)",
        "worlds": worlds, "scored": scored}, indent=1), encoding="utf-8")
    print(f"{'run':25}" + "".join(f"{w:>28}" for w in WORLDS))
    for r in RUNS:
        print(f"{r:25}" + "".join(
            f"{worlds[w][r]['bill']:12.0f}"
            + "".join(f"{v:6.1f}" if v < 100 else f"{v:6.0f}"
                      for v in worlds[w][r]["unmet"].values())[:16]
            for w in WORLDS))
    for w in WORLDS:
        u = worlds[w]["undisturbed"]
        print(w, {k: round(v, 3) for k, v in u["straits"].items()}, "low",
              round(u["lowest_oil_or_gas_price"], 3), "idle",
              {k: round(v, 1) for k, v in u["oil_idle_by_node"].items()})
    for w in WORLDS:
        g = worlds[w]["undisturbed"]["gulf_dependence"]
        short = worlds[w]["hormuz_closed"]["unmet"][OIL]
        print(f"{w:20}", {k: round(v, 1) for k, v in g.items()}, "short",
              round(short, 1), "got out by pipeline",
              round(g["needed_from_the_gulf"] - short, 1))
        print("   2026 short by month", {
            m: round(v, 1) for m, v in worlds[w]["hormuz_2026_timed"]
            ["oil_unmet_by_month"].items()}, worlds[w]["hormuz_2026_timed"]
            ["oil_unmet_by_node"])
    for s in scored:
        print("HELD " if s["held"] else "WRONG", s["row"], s["prediction"],
              s["measured"])


if __name__ == "__main__":
    main()
