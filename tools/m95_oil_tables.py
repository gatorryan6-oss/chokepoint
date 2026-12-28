"""M95: the oil hunt. Three published oil tables for 2025, read side by side.

  EIA    international bulk file: crude INCLUDING lease condensate, by
         country; Short-Term Energy Outlook bulk file: spare capacity.
  JODI   what each government reported for all twelve months of 2025, in
         tonnes: refinery intake, imports, exports, crude burned directly.
  OPEC   Annual Statistical Bulletin 2026, tables 3.5, 4.3, 5.2, 5.6. Used
         where a country does not report to JODI (Russia, Iraq, Iran, UAE).

The definitions differ and that matters: OPEC's production leaves out
condensate and Canada's oil sands; OPEC's refinery throughput includes some
gas liquids that are not crude. Nothing here is written into the dataset.

Reads   data/m95_staging/raw (not committed; addresses and hashes staged)
Writes  data/m95_staging/oil_tables.json

Run:  .venv\\Scripts\\python.exe -I tools/m95_oil_tables.py
"""
import collections
import csv
import json
import re
import zipfile
from pathlib import Path

import pypdf

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/m95_staging/raw"
OUT = ROOT / "data/m95_staging/oil_tables.json"
MT = 365 / 7.33 / 1000                    # kb/d -> Mt/yr, jodi_conversion

SOURCES = {
    "eia_intl": ["https://www.eia.gov/opendata/bulk/INTL.zip",
                 "cad34382f994e332b1d9ee49c0a64c014ddf794ed43b9ff78260e7267095595a"],
    "eia_steo": ["https://www.eia.gov/opendata/bulk/STEO.zip",
                 "9b21f3be294e08ad78980880b26230f40315261208f8aee21efa819a64cf65ed"],
    "jodi": ["https://www.jodidata.org/_resources/files/downloads/oil-data/annual-csv/primary/2025.csv",
             "a7d835484e4a45245a0c6071a0e4fc7643440e584bdd8314f8e750cfaef56b57"],
    "opec_asb": ["https://publications.opec.org/ASSETS/assetdb/asb-2026.pdf",
                 "e5f3fa6b959cc56371c8655573f4f0da3a24aa6b3cf396b2f471d94c08292b87"],
}

# node -> (JODI code, EIA code, OPEC name). European countries go to the
# coast their crude lands on; that sorting is this project's, not a source's.
NODES = {
    "united_states": [("US", "USA", "United States")],
    "canada": [("CA", "CAN", "Canada")], "mexico": [("MX", "MEX", "Mexico")],
    "brazil": [("BR", "BRA", "Brazil")],
    "argentina": [("AR", "ARG", "Argentina")],
    "venezuela": [("VE", "VEN", "Venezuela")],
    "europe_nw": [("DE", "DEU", "Germany"), ("NL", "NLD", "Netherlands"),
                  ("BE", "BEL", "Belgium"), ("FR", "FRA", "France"),
                  ("PL", "POL", "Poland"), ("SE", "SWE", "Sweden"),
                  ("FI", "FIN", None), ("LT", "LTU", None),
                  ("DK", "DNK", "Denmark"), ("IE", "IRL", None),
                  ("CZ", "CZE", None), ("SK", "SVK", None),
                  ("HU", "HUN", None)],
    "europe_med": [("IT", "ITA", "Italy"), ("ES", "ESP", "Spain"),
                   ("GR", "GRC", "Greece"), ("PT", "PRT", None),
                   ("HR", "HRV", "Croatia"), ("AT", "AUT", None),
                   ("RO", "ROU", "Romania"), ("BG", "BGR", "Bulgaria"),
                   ("CH", "CHE", None), ("RS", "SRB", None),
                   ("AL", "ALB", None)],
    "norway": [("NO", "NOR", "Norway")],
    "united_kingdom": [("GB", "GBR", "United Kingdom")],
    "ukraine": [("UA", "UKR", "Ukraine")],
    "russia": [("RU", "RUS", "Russia")],
    "caspian": [("KZ", "KAZ", "Kazakhstan"), ("AZ", "AZE", "Azerbaijan")],
    "turkey": [("TR", "TUR", "Turkey")],
    "saudi_arabia": [("SA", "SAU", "Saudi Arabia")],
    "iraq": [("IQ", "IRQ", "Iraq")], "iran": [("IR", "IRN", "IR Iran")],
    "kuwait": [("KW", "KWT", "Kuwait")],
    "uae": [("AE", "ARE", "United Arab Emirates")],
    "qatar": [("QA", "QAT", "Qatar")], "oman": [("OM", "OMN", "Oman")],
    "north_africa": [("DZ", "DZA", "Algeria"), ("LY", "LBY", "Libya"),
                     ("EG", "EGY", "Egypt"), ("TN", "TUN", None)],
    "west_africa": [("NG", "NGA", "Nigeria"), ("AO", "AGO", "Angola"),
                    ("GA", "GAB", "Gabon"), ("CG", "COG", "Congo"),
                    ("GQ", "GNQ", "Equatorial Guinea"),
                    ("GH", "GHA", "Ghana"), ("TD", "TCD", "Chad"),
                    ("CM", "CMR", None), ("CI", "CIV", None),
                    ("NE", "NER", None), ("SN", "SEN", None)],
    "east_africa": [("SD", "SDN", "Sudan"), ("SS", "SSD", "South Sudan")],
    "south_africa": [("ZA", "ZAF", "South Africa")],
    "india": [("IN", "IND", "India")], "china": [("CN", "CHN", "China")],
    "japan": [("JP", "JPN", "Japan")],
    "south_korea": [("KR", "KOR", "South Korea")],
    "southeast_asia": [("ID", "IDN", "Indonesia"), ("MY", "MYS", "Malaysia"),
                       ("TH", "THA", "Thailand"), ("SG", "SGP", "Singapore"),
                       ("VN", "VNM", "Vietnam"), ("PH", "PHL", "Philippines"),
                       ("BN", "BRN", "Brunei")],
    "australia": [("AU", "AUS", "Australia")],
}
# UAE: not in the STEO capacity series (it left OPEC on 1 May 2026). EIA gives
# it in words; read from the search service's copy of the page, 2026-12-27.
UAE_SPARE = {"capacity_mbd": 4.2, "production_mbd": 3.4, "spare_mbd": 0.8,
             "url": "https://www.eia.gov/todayinenergy/detail.php?id=67804"}
# IEA Oil Market Report, January 2026, "OPEC+ crude oil production": the
# December 2025 column. The IEA site refuses automated downloads, so this was
# read from the search service's copy of the page, 2026-12-27. Cross-check only.
IEA_SPARE = {"date": "December 2025", "saudi_arabia": 2.41, "uae": 0.64,
             "iraq": 0.53, "kuwait": 0.34, "algeria": 0.08,
             "kazakhstan": 0.30, "total_opec_plus": 4.56,
             "url": "https://www.iea.org/reports/oil-market-report-january-2026"}
# Intake that JODI and OPEC do not give, or give wrongly.
#  china: JODI's 790.1 is production + imports - exports (it closes to 0.7),
#    so it counts oil put into tanks. The statistics bureau measured 737.59 at
#    refineries above its size threshold; OPEC's 14,802 kb/d is the same number.
#  oman: neither source has a row. OQ's two refineries only. Duqm's 2025 runs
#    were not found (its capacity is 255 kb/d, 12.7 Mt), so oman is LOW.
INTAKE_READ = {
    "CHN": (737.59, "https://www.stats.gov.cn/english/PressRelease/202601/"
                    "t20260120_1962355.html"),
    "OMN": (93.0 / 7.33, "https://oq.com/en/news-and-media/newsroom/20260120-"
            "oq-refineries-and-petroleum-industries-delivers-record-"
            "performance-in-2025"),
}
NOT_FOUND = [
    "Energy Institute Statistical Review 2026: the site refuses automated "
    "downloads; not fetched another way.",
    "IEA Oil Market Report PDFs: same; one table read from a search copy.",
    "EIA STEO spreadsheet: refused; the same outlook's bulk file was used.",
    "Duqm refinery's 2025 crude runs.",
    "Refinery intake for sudan and south sudan; for ukraine OPEC prints 0.",
    "Who bought from whom, for crude: no free table covers every exporter. "
    "OPEC table 5.1 gives its members' sales by region only.",
]
STEO_CODES = {"SA": "saudi_arabia", "IZ": "iraq", "KU": "kuwait",
              "AG": "north_africa", "IR": "iran", "LY": "north_africa",
              "VE": "venezuela", "NI": "west_africa"}


def eia_production():
    archive, out = zipfile.ZipFile(RAW / "eia/INTL.zip"), {}
    for line in archive.open("INTL.txt"):
        if line.startswith(b'{"series_id":"INTL.57-1-') and \
                b'-TBPD.A"' in line[:60]:
            d = json.loads(line)
            v = dict((y, x) for y, x in d["data"]).get("2025")
            if isinstance(v, (int, float)):
                out[d["series_id"].split("-")[2]] = v
    if not 80000 < out["WORL"] < 90000 or len(out) < 200:
        raise SystemExit("EIA production did not read as expected")
    return out


def steo():
    out = {}
    for line in zipfile.ZipFile(RAW / "eia/STEO.zip").open("STEO.txt"):
        m = re.match(rb'\{"series_id":"STEO\.(COP[SC]_\w+|T3_STCHANGE_WORLD)\.A"',
                     line)
        if m:
            v = dict((y, x) for y, x in json.loads(line)["data"]).get("2025")
            if v is not None:
                out[m[1].decode()] = v
    parts = sum(v for k, v in out.items() if k.startswith("COPS_")
                and "OPEC" not in k)
    if abs(parts - out["COPS_OPEC"]) > 1e-6:
        raise SystemExit("EIA spare capacity by country misses its own total")
    return out


def jodi():
    """Mt for the year, only where all twelve months are numbers."""
    got = collections.defaultdict(list)
    with open(RAW / "jodi/primary2025.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["UNIT_MEASURE"] == "KTONS" and \
                    r["ENERGY_PRODUCT"] in ("CRUDEOIL", "OTHERCRUDE"):
                try:
                    v = float(r["OBS_VALUE"])
                except ValueError:
                    continue
                got[r["REF_AREA"], r["ENERGY_PRODUCT"],
                    r["FLOW_BREAKDOWN"]].append(v / 1000)
    return {k: sum(v) for k, v in got.items() if len(v) == 12}


def opec_table(reader, page, table):
    parts = []
    text = lambda s, cm, tm, fd, fs: s.strip() and parts.append(
        (round(tm[5] * cm[3] + cm[5], 1), s.strip()))
    reader.pages[page].extract_text(visitor_text=text)
    if f"Table {table}" not in [p[1] for p in parts]:
        raise SystemExit(f"OPEC table {table} is not on page {page}")
    rows, last = collections.OrderedDict(), None
    for y, s in parts:
        # a footnoted label sits 2.6 points off its own figures, and one row
        # is printed in two pieces, the second with no position; rows are
        # about 10 points apart, so neither can reach a neighbour
        if last is not None and (y == 0.0 or abs(y - last) < 4):
            y = last
        rows[y] = (rows.get(y, "") + " " + s).strip()
        last = y
    out, region = {}, None
    regions = ("OECD Americas", "OECD Europe", "OECD Asia Pacific", "China",
               "India", "Other Asia", "Latin America", "Middle East",
               "Africa", "Russia", "Other Eurasia", "Other Europe")
    sums = collections.defaultdict(float)
    for s in rows.values():
        m = re.match(r"^([A-Za-z][A-Za-z&. ]*?)\d?((?: +[\d,]+){5}) +\S+$", s)
        if not m:
            continue
        name, v = m[1].strip(), float(m[2].split()[-1].replace(",", ""))
        if name == "Total world":
            total = v
            break
        if name in regions:
            region = name
            out[name] = v
        else:
            sums[region] += v
            out[f"{region} / Others" if name == "Others" else name] = v
    miss = {r: out[r] - s for r, s in sums.items() if abs(out[r] - s) > 4}
    if miss or abs(total - sum(out[r] for r in regions)) > 4:
        raise SystemExit(f"OPEC table {table} does not add up: {miss}")
    out["Total world"] = total
    return out


def main():
    reader = pypdf.PdfReader(RAW / "opec/asb2026.pdf")
    opec = {n: opec_table(reader, p, t) for n, p, t in (
        ("production", 27, "3.5"), ("throughput", 36, "4.3"),
        ("exports", 49, "5.2"), ("imports", 55, "5.6"))}
    eia, cap, jd = eia_production(), steo(), jodi()
    dataset = {n["id"]: n for n in json.load(
        open(ROOT / "snapshots/pre_m97/world.json", encoding="utf-8"))["nodes"]}
    spare = collections.defaultdict(float, uae=UAE_SPARE["spare_mbd"])
    for code, node in STEO_CODES.items():
        spare[node] += cap[f"COPS_{code}"]
    nodes = {}
    for node, members in NODES.items():
        rec = {"countries": {}}
        for j, e, o in members:
            c = {"production": eia.get(e, 0.0) * MT}
            for field, flow, table in (("intake", "REFINOBS", "throughput"),
                                       ("imports", "TOTIMPSB", "imports"),
                                       ("exports", "TOTEXPSB", "exports")):
                v = jd.get((j, "CRUDEOIL", flow))
                if v is not None:
                    c[field], c[field + "_src"] = v, "jodi"
                elif o in opec[table]:
                    c[field], c[field + "_src"] = opec[table][o] * MT, "opec"
                else:
                    c[field], c[field + "_src"] = None, "missing"
            if e in INTAKE_READ:
                c["intake"], c["intake_src"] = INTAKE_READ[e][0], "read"
            c["burned_directly"] = jd.get((j, "CRUDEOIL", "DIRECUSE"), 0.0)
            c["opec_throughput"] = opec["throughput"].get(o, 0.0) * MT or None
            rec["countries"][e] = c
        for f in ("production", "intake", "imports", "exports",
                  "burned_directly"):
            rec[f] = sum(c[f] or 0.0 for c in rec["countries"].values())
        rec["spare"] = spare[node] * 1000 * MT
        rec["supply_minus_intake"] = rec["production"] + rec["imports"] - \
            rec["exports"] - rec["intake"] - rec["burned_directly"]
        d = dataset[node]
        rec["dataset"] = {
            "capacity": d["production"].get("crude_oil", {}).get("value", 0.0),
            "demand": d["consumption"].get("crude_oil", {}).get("value", 0.0)}
        nodes[node] = rec
    if set(nodes) != set(dataset):
        raise SystemExit("a model node has no country list")
    world = {"production_eia": eia["WORL"] * MT,
             "production_opec": opec["production"]["Total world"] * MT,
             "throughput_opec": opec["throughput"]["Total world"] * MT,
             "exports_opec": opec["exports"]["Total world"] * MT,
             "imports_opec": opec["imports"]["Total world"] * MT,
             "stock_build_eia_all_liquids": -cap["T3_STCHANGE_WORLD"] * 1000 * MT,
             "spare_eia_opec_members": cap["COPS_OPEC"] * 1000 * MT}
    json.dump({"year": 2025, "read": "2026-12-27", "sources": SOURCES,
               "barrels_per_tonne": 7.33, "uae_spare": UAE_SPARE,
               "intake_read": INTAKE_READ, "not_found": NOT_FOUND,
               "iea_spare_cross_check": IEA_SPARE, "eia_steo_mbd": cap,
               "opec_kbd": opec, "world_mt": world, "nodes": nodes},
              open(OUT, "w", encoding="utf-8"), indent=1)

    print(f"{'node':15}{'crude out':>10}{'intake':>8}{'burned':>7}{'in':>7}"
          f"{'out':>7}{'gap':>7}{'spare':>7} |{'dataset cap':>12}{'demand':>8}")
    tot = collections.Counter()
    for n, r in nodes.items():
        row = [r[k] for k in ("production", "intake", "burned_directly",
                              "imports", "exports", "supply_minus_intake",
                              "spare")] + list(r["dataset"].values())
        tot.update(dict(enumerate(row)))
        miss = [f"{e}:{f}" for e, c in r["countries"].items()
                for f in ("intake", "imports", "exports")
                if c[f + "_src"] == "missing"]
        print(f"{n:15}{row[0]:10.1f}{row[1]:8.1f}{row[2]:7.1f}{row[3]:7.1f}"
              f"{row[4]:7.1f}{row[5]:7.1f}{row[6]:7.1f} |{row[7]:12.1f}"
              f"{row[8]:8.1f}  {' '.join(miss)[:70]}")
    print(f"{'MODELLED':15}" + "".join(f"{tot[i]:9.1f}" for i in range(9)))
    print({k: round(v, 1) for k, v in world.items()})


if __name__ == "__main__":
    main()
