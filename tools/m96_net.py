"""M96: the oil ledger as a CLOSED system, from the tables M95 staged.

M93 did this for grain and M86 for gas; the steps are the same.

  1. Demand is what refineries took in, plus crude burned directly, in 2025.
  2. Output is what each country pumped (EIA, condensate included).
  3. The countries the model leaves out buy more crude than they sell. That
     net purchase is taken off the modelled net exporters in proportion to
     their net exports. No free table says who bought from whom, so the
     proportional split is an ASSUMPTION.
  4. What may exceed demand is only oil a source names: the EIA's spare
     capacity, producer by producer, plus the oil the world put into storage
     in 2025 (the human's choice, 2026-12-27: count the stored oil too).

HOW STEP 3 IS SIZED. The modelled countries pumped 126.0 Mt more than they
used. The EIA says world stocks grew 83.7. The difference, 42.3, is taken as
the left-out countries' net purchase. It is a remainder, not a reading: OPEC's
own trade rows for those countries give about 20 to 33. The EIA's stock figure
covers refined products as well as crude, so 83.7 is if anything high.

Writes  data/m96_staging/oil_net.json

Run:  .venv\\Scripts\\python.exe -I tools/m96_net.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/m95_staging/oil_tables.json"
OUT = ROOT / "data/m96_staging/oil_net.json"


def net(tables, stored):
    """The netted ledger with `stored` Mt of 2025's output left as spare."""
    nodes = tables["nodes"]
    use = {n: r["intake"] + r["burned_directly"] for n, r in nodes.items()}
    out = {n: r["production"] for n, r in nodes.items()}
    over = sum(out.values()) - sum(use.values())
    omitted = over - stored
    if omitted < 0:
        raise SystemExit("more oil stored than was left over")
    sells = {n: max(0.0, out[n] - use[n]) for n in nodes}
    total = sum(sells.values())
    rows = {}
    for n in nodes:
        to_omitted = omitted * sells[n] / total
        rows[n] = {"demand": use[n], "pumped": out[n],
                   "sold_to_omitted": to_omitted,
                   "spare_capacity": nodes[n]["spare"],
                   "capacity": out[n] - to_omitted + nodes[n]["spare"]}
    spare = sum(r["spare_capacity"] for r in rows.values())
    slack = sum(r["capacity"] - r["demand"] for r in rows.values())
    if abs(slack - spare - stored) > 1e-6:
        raise SystemExit("the ledger does not close")
    return {"stored_mt": stored, "sold_to_omitted_mt": omitted,
            "spare_capacity_mt": spare, "slack_mt": slack, "nodes": rows}


def main():
    tables = json.loads(SRC.read_text(encoding="utf-8"))
    stored = tables["world_mt"]["stock_build_eia_all_liquids"]
    book = {"what": "crude oil supply and demand, 2025, netted to the "
                    "modelled countries",
            "chosen": net(tables, stored),
            "spare_capacity_only": net(tables, 0.0)}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(book, indent=1), encoding="utf-8")
    b = book["chosen"]
    print({k: round(v, 1) for k, v in b.items() if k != "nodes"})
    for n, r in b["nodes"].items():
        print(f"{n:15}" + "".join(f"{v:10.1f}" for v in r.values()))


if __name__ == "__main__":
    main()
