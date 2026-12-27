"""M93: the health check on the closed grain ledger BEFORE it is saved.

    .venv\\Scripts\\python.exe tools/m93_check.py

Puts data/m93_staging/psd_net.json on World objects in memory and asks what
M92's stop rule asks: is anyone short, does a strait fill, does a grain price
go negative. Then it cuts the spare crop in steps, to see what the negative
prices depend on. Writes snapshots/grain_ledger_check.json. Changes no data.
"""
import copy
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import solver                                         # noqa: E402
from engine.world import load, Store                              # noqa: E402
from m32_seasons import OBSERVED_US_GRAIN                         # noqa: E402

NET = ROOT / "data" / "m93_staging" / "psd_net.json"
OUT = ROOT / "snapshots" / "grain_ledger_check.json"
CASES = {"map as it stands": None, "closed ledger, no seasons": (False, None),
         "closed ledger, seven growers": (True, None),
         "spare cut to 40": (True, 40.0), "spare cut to 20": (True, 20.0),
         "spare cut to 5": (True, 5.0), "spare cut to 1": (True, 1.0)}


def build(case):
    w = load(ROOT / "snapshots" / "pre_m93" / "world.json")
    if case is None:
        return w
    seasons, spare = case
    net = json.loads(NET.read_text("utf-8"))
    for n, r in net["nodes"].items():
        w.node(n).production["grain"] = r["production_mt"]
        w.node(n).consumption["grain"] = r["demand_mt"]
    if spare is not None:       # every builder's spare shrinks alike
        k = 1 - spare / net["ledger"]["spare_mt"]
        for n, r in net["nodes"].items():
            # some importers built a little stock and grow nothing
            w.node(n).production["grain"] = max(
                0.0, r["production_mt"] - k * max(0.0, r["stock_build"]))
    if seasons:
        carry = w.node("united_states").stores_of("grain")[0].carry_cost
        for g, s in net["seasons"].items():
            w.node(g).production_profile["grain"] = s["weights"]
            w.node(g).stores["grain"] = [Store(
                "counted_silo", s["capacity_mt"], s["opening_mt"], carry, 0.0,
                "M93 check, not data", "cycle")]
    return w


def measure(name):
    w = build(CASES[name])
    s = solver.solve(w)
    neg = [r for r in s.period_prices if r["commodity"] == "grain"
           and r["determinate"] and r["price"] < -1e-6]
    path = s.stock_curve("united_states", "grain", "all_positions")
    return {"case": name, "bill": s.total_cost,
            "unmet_mt": sum(r["volume"] for r in s.period_shortages),
            "worst_strait": max(u["utilization"]
                                for u in s.period_utilizations),
            "spare_mt": sum(n.production.get("grain", 0.0)
                            - n.consumption.get("grain", 0.0)
                            for n in w.nodes),
            "lowest_monthly_price": min((r["price"] for r in neg), default=0.0),
            "negative_months": sorted({r["month"] for r in neg}),
            "negative_nodes": sorted({r["node"] for r in neg}),
            "negative_annual_prices": {
                r["node"]: r["price"] for r in s.prices
                if r["commodity"] == "grain" and r["determinate"]
                and r["price"] < -1e-6},
            "us_silo_error_pct": {
                label: round((path[m - 1] / seen - 1) * 100, 1)
                for m, (label, seen) in sorted(OBSERVED_US_GRAIN.items())}}


def main():
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(measure, CASES))
    OUT.write_text(json.dumps(
        {"what": "The closed grain ledger checked before it is saved",
         "built_with": "tools/m93_check.py", "rows": rows}, indent=1) + "\n",
        "utf-8")
    for r in rows:
        print(f"{r['case']:30}{r['bill']:9.0f} spare {r['spare_mt']:6.1f} "
              f"unmet {r['unmet_mt']:.2f} strait {r['worst_strait']:.2f} low "
              f"{r['lowest_monthly_price']:6.2f} {r['negative_months']} "
              f"{r['negative_nodes']} {list(r['us_silo_error_pct'].values())}")


if __name__ == "__main__":
    main()
