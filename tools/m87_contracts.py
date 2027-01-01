"""M87 (data half) - GIIGNL's matrix turned into contract tonnes per lane.

    .venv\\Scripts\\python.exe tools/m87_contracts.py

For every exporter node and importer node the model has:

    received  = GIIGNL 2026 p.11, tonnes the importer took from the exporter
    spot      = GIIGNL 2026 p.12, the part delivered spot or under a contract
                of four years or less
    contract  = received - spot   (the long-term part, never below zero)

A contract is PLACED when the model has a direct LNG lane between the two
nodes, and UNPLACED when it has none (the tonnes are reported, not used).
A cell inside one node (Malaysia to Thailand, both southeast_asia) is
internal and is listed apart. No solve happens here; this is a table.

Writes data/m87_staging/contracts.json.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import solver                                          # noqa: E402
from engine.world import load                                      # noqa: E402

STAGE84 = ROOT / "data" / "m84_staging" / "giignl_exports.json"
MATRIX = ROOT / "data" / "m86_staging" / "giignl_matrix.json"
OUT = ROOT / "data" / "m87_staging" / "contracts.json"
SUBTOTALS = {"Atlantic Basin", "Middle East", "Pacific Basin", "Net Reloads",
             "Grand Total"}


def lng_lanes(world):
    """{(exporter, importer): [(edge id, 'forward'|'backward', cost, chokepoints)]}"""
    out = {}
    for e in world.edges:
        if "lng" not in e.commodities:
            continue
        cps = list(e.chokepoints)
        cost = solver.lane_cost(world, e, "lng")      # M105: gas's own freight
        out.setdefault((e.frm, e.to), []).append((e.id, "forward", cost, cps))
        out.setdefault((e.to, e.frm), []).append((e.id, "backward", cost, cps[::-1]))
    return out


def main():
    world = load(str(ROOT / "data" / "world.json"))
    ex = json.loads(STAGE84.read_text(encoding="utf-8"))
    mx = json.loads(MATRIX.read_text(encoding="utf-8"))
    exp_node = {c: n for n, d in ex["node_map"].items() for c in d}
    imp_node = {c: n for n, d in mx["imports_by_node"].items()
                for c in d["countries"]}
    spot_rows = mx["spot_and_short_term_2025_mt"]["rows"]
    cells, no_spot_row = {}, []
    for country, row in mx["received_2025_mt"]["rows"].items():
        m = imp_node.get(country)
        if row["region"] is None or m is None:
            continue
        if country not in spot_rows:
            # the spot table's own totals close without this country (M86
            # checked them), so no row means no spot cargo, not a lost row
            no_spot_row.append(country)
        for col, got in row["cells"].items():
            if col in SUBTOTALS or col not in exp_node:
                continue
            spot = spot_rows.get(country, {"cells": {}})["cells"].get(col, 0.0)
            if spot > got + 0.051:           # cells are rounded to 0.1
                raise SystemExit(f"{col} to {country}: spot {spot} exceeds "
                                 f"received {got}; the tables disagree")
            c = cells.setdefault((exp_node[col], m),
                                 {"received_mt": 0.0, "spot_mt": 0.0, "cells": {}})
            c["received_mt"] += got
            c["spot_mt"] += min(spot, got)
            c["cells"][f"{col} -> {country}"] = [got, spot]
    lanes = lng_lanes(world)
    placed, unplaced, internal = {}, {}, {}
    for (x, m), c in sorted(cells.items()):
        rec = {"received_mt": round(c["received_mt"], 1),
               "spot_mt": round(c["spot_mt"], 1),
               "contract_mt": round(c["received_mt"] - c["spot_mt"], 1),
               "cells": c["cells"]}
        key = f"{x}->{m}"
        if x == m:
            internal[key] = rec
        elif (x, m) in lanes:
            # two parallel lanes: the contract rides the cheaper (first on a tie)
            eid, d, cost, cps = min(lanes[(x, m)], key=lambda l: l[2])
            rec.update({"edge": eid, "direction": d, "chokepoints": cps,
                        "parallel_lanes": len(lanes[(x, m)])})
            placed[key] = rec
        else:
            unplaced[key] = rec
    tot = lambda d, k: round(sum(r[k] for r in d.values()), 1)
    jp = {k: r for k, r in placed.items() if k.endswith("->japan")}
    jp_un = {k: r for k, r in unplaced.items() if k.endswith("->japan")}
    hz = lambda d, k: round(sum(r[k] for r in d.values()
                                if "hormuz" in r.get("chokepoints", [])), 1)
    out = {
        "what": __doc__.splitlines()[0],
        "sources": ["data/m86_staging/giignl_matrix.json (GIIGNL Annual Report "
                    "2026, PDF pages 11 and 12)",
                    "data/m84_staging/giignl_exports.json (the exporter map)"],
        "definition": "contract = received - spot and short-term (contracts of "
                      "four years or less), per country cell, summed to nodes",
        "importers_with_no_row_in_the_spot_table": no_spot_row,
        "how_those_are_read": "as zero spot: the spot table's own row and "
                              "column totals close without them",
        "placed": placed, "unplaced_no_direct_lane": unplaced,
        "internal_to_one_node": internal,
        "totals_mt": {
            "placed_received": tot(placed, "received_mt"),
            "placed_contract": tot(placed, "contract_mt"),
            "unplaced_received": tot(unplaced, "received_mt"),
            "unplaced_contract": tot(unplaced, "contract_mt"),
            "internal_received": tot(internal, "received_mt")},
        "japan": {
            "placed_contract_mt": tot(jp, "contract_mt"),
            "unplaced_contract_mt": tot(jp_un, "contract_mt"),
            "received_through_hormuz_mt": hz(jp, "received_mt"),
            "contract_through_hormuz_mt": hz(jp, "contract_mt"),
            "note": "GIIGNL's 'Middle East' subtotal for japan includes Oman, "
                    "which the model (and the map) puts OUTSIDE the strait"},
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"placed {len(placed)} lanes, {out['totals_mt']['placed_contract']} Mt "
          f"contract of {out['totals_mt']['placed_received']} received")
    print(f"unplaced {len(unplaced)} pairs, {out['totals_mt']['unplaced_contract']} "
          f"Mt contract of {out['totals_mt']['unplaced_received']} received")
    for k, r in sorted(unplaced.items(), key=lambda kv: -kv[1]["contract_mt"])[:12]:
        print(f"   no lane {k:32s} received {r['received_mt']:5.1f} contract {r['contract_mt']:5.1f}")
    print("japan:", json.dumps({k: v for k, v in out["japan"].items() if k != "note"}))
    for k, r in sorted(jp.items()):
        print(f"   {k:28s} received {r['received_mt']:5.1f} contract {r['contract_mt']:5.1f} via {r['chokepoints']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
