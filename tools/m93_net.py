"""M93: the grain ledger as a CLOSED system, from one USDA table.

M92 found 124.5 Mt a year of spare crop in the model against about none in
the world: the countries the model leaves out buy that grain. This tool does
for grain what tools/m86_net.py did for LNG.

  1. Every node's crop and use is wheat + corn summed over its countries,
     marketing year 2025/26, from USDA PSD (December 2026 release). That year
     is the harvest behind the silo readings and matches baseline_year 2025;
     the figures it replaces were the 2026/27 forecast.
  2. A country with no node of its own joins a node only if that node is
     already a REGION it belongs to (NODES below). No node is invented.
  3. What is left buys more than it sells. That net purchase, plus the
     exports USDA cannot match to any importer, is taken off the modelled
     net exporters' crops in proportion to their net exports. PSD has no
     country-to-country table, so the proportional split is an ASSUMPTION.

  4. A node that met part of its use out of its own stock (china, 20 Mt) needs
     that much less from this year's crops: demand = use - stock drawn.
     Otherwise the model makes it import grain it never bought.

Because a country's crop + imports - exports - use = what it added to stock,
the spare left in the model is exactly the grain that went INTO stock at the
modelled countries that built stock that year, and nothing else.

It also writes each seasonal grower's silo and harvest weights, by M92's
rules (data/m92_staging/expectations.md) on the new crops.

Reads   the PSD zip (not committed; address and hash in m91_staging)
Writes  data/m93_staging/psd_net.json

Run:  .venv\\Scripts\\python.exe -I tools/m93_net.py
"""
import collections
import csv
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/m91_staging/raw/psd/psd_grains_pulses_csv.zip"
STAGE = ROOT / "data/m91_staging"
OUT = ROOT / "data/m93_staging/psd_net.json"
YEAR = "2025"
FIELDS = {"Production": "crop", "Domestic Consumption": "use",
          "Imports": "imports", "Exports": "exports",
          "Beginning Stocks": "opening", "Ending Stocks": "closing"}

NODES = {
    "united_states": ["United States"], "canada": ["Canada"],
    "mexico": ["Mexico"], "brazil": ["Brazil"], "argentina": ["Argentina"],
    "venezuela": ["Venezuela"], "europe_med": ["European Union"],
    "norway": ["Norway"], "united_kingdom": ["United Kingdom"],
    "ukraine": ["Ukraine"], "russia": ["Russia"], "turkey": ["Turkey"],
    # landlocked neighbours whose grain comes by rail from Kazakhstan
    "caspian": ["Kazakhstan", "Azerbaijan", "Turkmenistan", "Uzbekistan",
                "Kyrgyzstan", "Tajikistan"],
    "saudi_arabia": ["Saudi Arabia"], "iraq": ["Iraq"], "iran": ["Iran"],
    "kuwait": ["Kuwait"], "uae": ["United Arab Emirates"],
    "qatar": ["Qatar"], "oman": ["Oman"],
    "north_africa": ["Egypt", "Algeria", "Libya", "Morocco", "Tunisia"],
    "west_africa": ["Nigeria", "Angola", "Gabon", "Congo (Brazzaville)",
                    "Congo (Kinshasa)", "Ghana", "Cameroon", "Cote d'Ivoire",
                    "Benin", "Togo", "Senegal", "Mali", "Burkina Faso",
                    "Guinea", "Guinea-Bissau", "Liberia", "Sierra Leone",
                    "Gambia, The", "Niger", "Mauritania", "Cabo Verde",
                    "Chad", "Central African Republic"],
    "east_africa": ["Ethiopia", "Kenya", "Sudan", "South Sudan", "Tanzania",
                    "Uganda", "Rwanda", "Burundi", "Somalia", "Eritrea"],
    "south_africa": ["South Africa"], "india": ["India"], "china": ["China"],
    "japan": ["Japan"], "south_korea": ["Korea, South"],
    "southeast_asia": ["Indonesia", "Vietnam", "Philippines", "Thailand",
                       "Malaysia", "Singapore", "Burma", "Cambodia", "Laos"],
    "australia": ["Australia"],
}

# Harvest months, as tools/m91_table.py WINDOWS (sources in calendars.json).
WINDOWS = {
    "canada": {"wheat": {8: 1, 9: 1, 10: 1}, "corn": {10: 1, 11: 1}},
    "south_africa": {"corn": "deliveries"},
    "caspian": {"wheat": {8: 1, 9: 1, 10: 1}},
    "russia": {"wheat": {7: 1, 8: 1, 9: 1}, "corn": {9: 1, 10: 1, 11: 1}},
    "ukraine": {"wheat": {7: 2, 8: 1}, "corn": {9: 1, 10: 1, 11: 1}},
    "argentina": {"wheat": {11: 1, 12: 1, 1: 1},
                  "corn": {4: 1, 5: 1, 6: 1, 7: 1, 8: 1}},
    "india": {"wheat": {3: 1, 4: 1, 5: 1}},
}
FULL = ("canada", "south_africa", "caspian")
SEASON_COUNTRY = {"caspian": "Kazakhstan", "canada": "Canada",
                  "south_africa": "South Africa", "russia": "Russia",
                  "ukraine": "Ukraine", "argentina": "Argentina",
                  "india": "India"}
# 31 December 2025, wheat + corn. russia: stocks.json derived_total (barley
# out). ukraine: INFERRED between the readings either side (M92).
OPENING = {"russia": 37.09, "ukraine": 18.7}
PEAK = {"russia": 45.55}


def read():
    archive = zipfile.ZipFile(RAW)
    rows = csv.DictReader(io.TextIOWrapper(
        archive.open(archive.namelist()[0]), "utf-8-sig"))
    out = collections.defaultdict(lambda: collections.defaultdict(
        lambda: collections.defaultdict(float)))
    for r in rows:
        crop = r["Commodity_Description"].lower()
        field = FIELDS.get(r["Attribute_Description"])
        if crop in ("wheat", "corn") and r["Market_Year"] == YEAR and field:
            out[r["Country_Name"]][crop][field] += float(r["Value"]) / 1000
    return out


def total(rec, field):
    return sum(rec[c][field] for c in ("wheat", "corn") if c in rec)


def swing(arrive):
    """Fullest less emptiest level if the arrivals leave at an even rate."""
    level, path = 0.0, []
    for a in arrive:
        level += a - sum(arrive) / 12
        path.append(level)
    return max(path) - min(path)


def arrivals(crops, windows, share):
    out = [0.0] * 12
    for crop, months in windows.items():
        for m, k in months.items():
            out[m - 1] += share * crops[crop] * k / sum(months.values())
    return out


def main():
    psd = read()
    owner = {c: n for n, cs in NODES.items() for c in cs}
    missing = [c for c in owner if c not in psd]
    if missing:
        raise SystemExit(f"not in the USDA table: {missing}")
    nodes = {}
    for n, cs in NODES.items():
        rec = {f: round(sum(total(psd[c], f) for c in cs), 4)
               for f in FIELDS.values()}
        rec["wheat_crop"] = round(sum(psd[c]["wheat"]["crop"] for c in cs), 4)
        rec["corn_crop"] = round(sum(psd[c]["corn"]["crop"] for c in cs), 4)
        rec["stock_build"] = round(rec["closing"] - rec["opening"], 4)
        rec["countries"] = {c: {"crop": round(total(psd[c], "crop"), 3),
                                "use": round(total(psd[c], "use"), 3)}
                            for c in cs}
        nodes[n] = rec
    left_out = {c: round(total(r, "imports") - total(r, "exports"), 3)
                for c, r in psd.items() if c not in owner
                and (total(r, "imports") or total(r, "exports")
                     or total(r, "use"))}
    bought = sum(left_out.values())
    unmatched = (sum(total(r, "exports") for r in psd.values())
                 - sum(total(r, "imports") for r in psd.values()))
    leaving = bought + unmatched
    for r in nodes.values():
        r["net_exports"] = round(max(0.0, r["exports"] - r["imports"]), 4)
    exports = sum(r["net_exports"] for r in nodes.values())
    for r in nodes.values():
        r["leaves_the_model"] = round(leaving * r["net_exports"] / exports, 4)
        r["production_mt"] = round(r["crop"] - r["leaves_the_model"], 4)
        r["from_own_stock"] = round(max(0.0, -r["stock_build"]), 4)
        r["demand_mt"] = round(r["use"] - r["from_own_stock"], 4)

    calendar = json.loads((STAGE / "calendars.json").read_text("utf-8"))
    growers = json.loads((STAGE / "growers.json").read_text("utf-8"))["rows"]
    stocks = json.loads((STAGE / "stocks.json").read_text("utf-8"))["growers"]
    seasons = {}
    for g, country in SEASON_COUNTRY.items():
        windows = dict(WINDOWS[g])
        if windows.get("corn") == "deliveries":
            windows["corn"] = {int(m): v for m, v in calendar["growers"][g][
                "corn"]["deliveries_mt"].items()}
        crops = {c: psd[country][c]["crop"] for c in windows}
        needed = swing(arrivals(crops, windows, 1.0))
        seen = growers[g]["pile_seen_mt"]
        share = 1.0 if g in FULL else round(min(1.0, seen / needed), 3)
        # the crop that leaves the model thins every month alike
        arrive = arrivals(crops, windows, share)
        flat = (nodes[g]["crop"] - sum(arrive)) / 12
        weights = [(a + flat) * 12 / nodes[g]["crop"] for a in arrive]
        k = 12 / sum(weights)
        opening = OPENING.get(g, growers[g]["january_opening_mt"])
        peak = PEAK.get(g, growers[g]["peak_mt"])
        last = max(m for w in windows.values() for m in w)
        after = opening + (12 - last) * share * sum(crops.values()) / 12
        seasons[g] = {
            "country": country, "seasonal_crops_mt":
                {c: round(v, 3) for c, v in crops.items()},
            "pile_needed_mt": round(needed, 1), "pile_seen_mt": seen,
            "seasonal_share": share, "all_holders_counted": g in FULL,
            "opening_mt": round(opening, 4), "observed_peak_mt": peak,
            "capacity_mt": round(max(peak, after), 4),
            "capacity_basis": "observed_peak" if peak >= after else "inferred",
            "scope": stocks[g]["scope"], "publisher": stocks[g]["publisher"],
            "weights": [w * k for w in weights]}

    supply = sum(r["production_mt"] for r in nodes.values())
    demand = sum(r["demand_mt"] for r in nodes.values())
    built = sum(max(0.0, r["stock_build"]) for r in nodes.values())
    ledger = {"supply_mt": round(supply, 3), "demand_mt": round(demand, 3),
              "spare_mt": round(supply - demand, 3),
              "stock_the_modelled_countries_built_mt": round(built, 3),
              "bought_by_countries_left_out_mt": round(bought, 3),
              "exports_with_no_recorded_importer_mt": round(unmatched, 3)}
    if abs(supply - demand - built) > 0.05:
        raise SystemExit(f"the ledger does not close: {ledger}")
    out = {"what": "Wheat + corn, marketing year 2025/26, netted to the "
                   "modelled world; see tools/m93_net.py",
           "source": "USDA PSD, December 2026 release, "
                     "https://apps.fas.usda.gov/psdonline/downloads/"
                     "psd_grains_pulses_csv.zip, fetched 2026-12-27",
           "nodes": nodes, "left_out_net_imports_mt": left_out,
           "seasons": seasons, "ledger": ledger}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n",
                   "utf-8")
    print(json.dumps(ledger, indent=1))
    for n, r in nodes.items():
        print(f"{n:15}crop {r['crop']:7.1f} leaves {r['leaves_the_model']:5.1f}"
              f" -> {r['production_mt']:7.1f}   use {r['use']:7.1f} demand "
              f"{r['demand_mt']:7.1f} build {r['stock_build']:6.1f}")
    for g, s in seasons.items():
        print(g, s["seasonal_share"], s["opening_mt"], s["capacity_mt"],
              s["capacity_basis"], [round(w, 2) for w in s["weights"]])
    print("left out, largest:", sorted(left_out.items(),
                                       key=lambda t: -abs(t[1]))[:12])


if __name__ == "__main__":
    main()
