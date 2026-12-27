"""M86.5: the LNG ledger as a CLOSED system, with spare capacity that is sourced.

M86 moved LNG imports onto GIIGNL's 2025 trade matrix and found that the
modelled exporters then had 26 Mt of supply with no buyer. That slack was an
accident of who is left out of the model (omitted buyers took 55.8 Mt, omitted
sellers sold 29.7), and slack is what soaks up a shock.

This tool nets both sides, cell by cell, from the matrix M86 already read:

    a modelled importer's demand   = its imports - what it bought from
                                     exporters the model leaves out
    a modelled exporter's ceiling  = what it sold to modelled importers
                                     + its spare (CEILING - 2025 exports)

so the modelled world trades only with itself, and the slack between supply
and demand is exactly the exporters' spare capacity and nothing else.

THE CEILING RULE, one rule for every exporter:

    ceiling = the larger of
       (a) its best recent year: 2025 exports, or 2024's (2025 less the
           table's own change column)                      -> observed_peak
       (b) 2025 exports + the nominal capacity of trains that STARTED in
           2025 (they have not had a year to show a peak), capped at the
           nominal capacity in service by the end of 2025  -> nominal

Nominal capacity alone is NOT used: the plant list gives Algeria 25.3 MTPA
against 9.4 Mt exported and Egypt 12.2 against 0.5, and the report itself
blames feedgas. A plant that cannot get gas is not spare supply.

Reads   data/m84_staging/giignl_exports.json   (exports, the change column)
        data/m86_staging/giignl_matrix.json    (the matrix)
        data/m86_staging/giignl_capacity.json  (plant list figures)
Writes  data/m86_staging/giignl_net.json

Run:  .venv\\Scripts\\python.exe tools/m86_net.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE84 = ROOT / "data" / "m84_staging" / "giignl_exports.json"
STAGE86 = ROOT / "data" / "m86_staging"
SUBTOTALS = {"Atlantic Basin", "Middle East", "Pacific Basin", "Net Reloads",
             "Grand Total"}
# the plant list files Sakhalin under a second "Russia" heading
CAPACITY_NAME = {"Russia Europe": "Russia", "Russia Asia": "Russia (Pacific)"}


def r1(x):
    return round(x + 0.0, 1)


def exports_2024(rows_verbatim, country, exports_2025):
    """2024 exports = 2025 exports less the table's own change column. A
    country can appear twice in the page (once as importer, once as exporter),
    so the row is matched on its 2025 figure as well as its name."""
    found = []
    for row in rows_verbatim:
        m = re.match(r"(.+?) (\d+\.\d) \d+% (-?\d+\.\d)", row)
        if m and m.group(1) == country and float(m.group(2)) == exports_2025:
            found.append(float(m.group(3)))
    if len(found) != 1:
        raise SystemExit(f"{country}: expected one export row at "
                         f"{exports_2025}, found {len(found)}")
    return r1(exports_2025 - found[0])


def main():
    ex = json.loads(STAGE84.read_text(encoding="utf-8"))
    mx = json.loads((STAGE86 / "giignl_matrix.json").read_text(encoding="utf-8"))
    cap = json.loads((STAGE86 / "giignl_capacity.json").read_text(encoding="utf-8"))

    exp_node = {c: n for n, d in ex["node_map"].items() for c in d}
    imp_node = {c: n for n, d in mx["imports_by_node"].items()
                for c in d["countries"]}

    to_modelled, to_omitted = {}, {}
    importers = {}
    for country, row in mx["received_2025_mt"]["rows"].items():
        if row["region"] is None:          # a regional subtotal row
            continue
        node = imp_node.get(country)
        rec = None
        if node:
            rec = importers.setdefault(node, {"countries": {}})
            rec["countries"][country] = {
                "imports_mt": row["cells"]["Grand Total"],
                "net_reloads_mt": row["cells"].get("Net Reloads", 0.0),
                "from_omitted_exporters": {}}
        for col, v in row["cells"].items():
            if col in SUBTOTALS:
                continue
            bucket = to_modelled if node else to_omitted
            bucket[col] = bucket.get(col, 0.0) + v
            if node and col not in exp_node:
                rec["countries"][country]["from_omitted_exporters"][col] = v

    for node, rec in importers.items():
        rec["imports_mt"] = r1(sum(c["imports_mt"]
                                   for c in rec["countries"].values()))
        rec["from_omitted_mt"] = r1(sum(
            v for c in rec["countries"].values()
            for v in c["from_omitted_exporters"].values()))
        rec["demand_mt"] = r1(rec["imports_mt"] - rec["from_omitted_mt"])

    exporters = {}
    for node, countries in ex["node_map"].items():
        rec = exporters[node] = {"countries": {}}
        for country, e25 in countries.items():
            e24 = exports_2024(ex["rows_verbatim"], country, e25)
            new = cap["trains_started_2025"].get(country, {})
            later = cap["trains_listed_but_starting_later"].get(country, {})
            nominal = cap["country_nominal_mtpa"][
                CAPACITY_NAME.get(country, country)]
            in_service = r1(nominal - sum(t["mtpa"] for t in later.values()))
            peak = max(e25, e24)
            with_new = r1(min(e25 + sum(new.values()), in_service)) if new else 0.0
            ceiling = max(peak, with_new)
            rec["countries"][country] = {
                "exports_2025_mt": e25, "exports_2024_mt": e24,
                "nominal_mtpa": nominal, "in_service_end_2025_mtpa": in_service,
                "trains_started_2025_mtpa": r1(sum(new.values())),
                "ceiling_mt": ceiling,
                "basis": "nominal" if with_new > peak else "observed_peak",
                "to_modelled_mt": r1(to_modelled.get(country, 0.0)),
                "to_omitted_mt": r1(to_omitted.get(country, 0.0))}
        cs = rec["countries"].values()
        rec["exports_2025_mt"] = r1(sum(c["exports_2025_mt"] for c in cs))
        rec["ceiling_mt"] = r1(sum(c["ceiling_mt"] for c in cs))
        rec["to_omitted_mt"] = r1(sum(c["to_omitted_mt"] for c in cs))
        rec["to_modelled_mt"] = r1(sum(c["to_modelled_mt"] for c in cs))
        rec["spare_mt"] = r1(rec["ceiling_mt"] - rec["exports_2025_mt"])
        # what it sold to modelled buyers, plus its spare. (Not ceiling less
        # to-omitted: the matrix cells are rounded to 0.1 and a column can
        # sum 0.2 away from the export table, which would put a ceiling a
        # hair BELOW what the exporter demonstrably sold.)
        rec["production_mt"] = r1(rec["to_modelled_mt"] + rec["spare_mt"])
        rec["cell_rounding_mt"] = r1(rec["to_modelled_mt"] + rec["to_omitted_mt"]
                                     - rec["exports_2025_mt"])

    supply = r1(sum(e["production_mt"] for e in exporters.values()))
    demand = r1(sum(i["demand_mt"] for i in importers.values()))
    spare = r1(sum(e["spare_mt"] for e in exporters.values()))
    sold = r1(sum(e["to_modelled_mt"] for e in exporters.values()))
    out = {
        "what": "GIIGNL 2025 LNG trade netted to the modelled world: each "
                "importer's demand is what it bought from modelled exporters, "
                "each exporter's production ceiling is what it sold to "
                "modelled importers plus its spare capacity",
        "sources": ["data/m84_staging/giignl_exports.json",
                    "data/m86_staging/giignl_matrix.json",
                    "data/m86_staging/giignl_capacity.json"],
        "ceiling_rule": "max(best of 2024 and 2025 exports; 2025 exports + "
                        "nominal capacity of trains started in 2025, capped at "
                        "nominal capacity in service at the end of 2025)",
        "exporters": exporters,
        "importers": importers,
        "ledger": {
            "modelled_supply_mt": supply,
            "modelled_demand_mt": demand,
            "slack_mt": r1(supply - demand),
            "spare_capacity_mt": spare,
            "sold_to_modelled_mt": sold,
            "bought_from_modelled_mt": demand,
            "closure_gap_mt": r1(sold - demand),
            "closure_note": "sold-to-modelled and bought-from-modelled differ "
                            "by net reloads and the table's 0.1 Mt rounding",
        },
    }
    if abs(sold - demand) / demand > 0.005:
        raise SystemExit(f"the netted ledger does not close: exporters sold "
                         f"{sold} Mt to modelled importers, who bought {demand}")
    for node, e in exporters.items():
        if abs(e["cell_rounding_mt"]) > 0.35:
            raise SystemExit(f"{node}: its matrix column is "
                             f"{e['cell_rounding_mt']} Mt away from its export "
                             f"figure, more than rounding explains")
    (STAGE86 / "giignl_net.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print("exporter          2025  ceiling  basis          spare  to omitted  PRODUCTION")
    for node, e in exporters.items():
        basis = "/".join(sorted({c["basis"] for c in e["countries"].values()}))
        print(f"{node:16s} {e['exports_2025_mt']:6.1f} {e['ceiling_mt']:8.1f}  "
              f"{basis:13s} {e['spare_mt']:6.1f} {e['to_omitted_mt']:11.1f} "
              f"{e['production_mt']:11.1f}")
    print("importer         imports  from omitted  DEMAND")
    for node, i in importers.items():
        print(f"{node:16s} {i['imports_mt']:7.1f} {i['from_omitted_mt']:13.1f} "
              f"{i['demand_mt']:7.1f}")
    print(json.dumps(out["ledger"], indent=1))


if __name__ == "__main__":
    main()
