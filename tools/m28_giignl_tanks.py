"""M28 staging: LNG tank capacity per country, parsed from the GIIGNL
Annual Report 2026 regasification-terminal tables.

This is the RE-HUNT of the number M22 could not retrieve (the GIIGNL 2024
mirror 404'd), and it landed: per-terminal "Number of tanks / Total
capacity (liq m3)" for every import terminal in the 2026 edition, whose
tables describe the end-2025 state of the fleet.

Build-time tool, like build_world.py: engine/ never imports this. Run:

    python tools/m28_giignl_tanks.py <giignl_text_dump.txt>

where the argument is a UTF-8 text dump of the report PDF (pypdf
extract_text per page). The PDF itself is NOT in the repo (5 MB); it was
retrieved 2026-08-26 from
https://www.americaslngsummit.com/media/anfhb5t1/2026-giignl-annual-report.pdf
(a public mirror of https://www.giignl.org/annual-report) and the dump is
reproducible from it with pypdf.

Output: data/m28_staging/lng_tank_capacity.json — every parsed terminal
row (auditable), per-country sums, and a parse-coverage report. Rows that
LOOK like terminal rows but failed to parse are counted and listed, never
silently dropped: a coverage number is part of the product.

Honesty notes carried into the output:
- Capacities are LIQUID cubic metres of tank space as listed; converting
  to tonnes needs an LNG density. The sourced band is 420-450 kg/m3
  (liquefiednaturalgas.org/basics/physics, retrieved 2026-08-26); the
  staging carries BOTH ends of the band, and the curation at M31 picks
  with the band stated. Tank capacity is also GROSS volume - working
  volume (heel, boil-off margins) is smaller, and no source for a
  working-volume fraction was retrieved.
- FSRU/offshore units are included, tagged by type: their tanks are
  moored at the import point and are storage in the model's sense, but a
  curation may reasonably exclude them.
- The suggested_node mapping is a JUDGEMENT recorded here (France's
  terminals split between Atlantic and Mediterranean coasts; the whole
  country is placed in europe_nw where its send-out mostly lands, and
  the caveat is flagged on the row). M31 argues the mapping per node in
  DATA_NOTES.md; nothing here is wired into world.json.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# GIIGNL market -> model node. A None means "no LNG-importing node in the
# model owns this market" (e.g. the USA node is a net exporter in the
# dataset; Chile/Colombia are not modelled).
NODE_MAP = {
    "Japan": "japan",
    "Korea": "south_korea",
    "China": "china",
    "India": "india",
    "UK": "united_kingdom",
    "Türkiye": "turkey",
    "Mexico": "mexico",
    "Brazil": "brazil",
    "Argentina": "argentina",
    # europe_nw: North Sea / Baltic / Atlantic basins
    "Netherlands": "europe_nw",
    "Belgium": "europe_nw",
    "Germany": "europe_nw",
    "France": "europe_nw",  # FLAGGED: Fos-sur-Mer is Mediterranean
    "Finland": "europe_nw",
    "Lithuania": "europe_nw",
    "Poland": "europe_nw",
    "Sweden": "europe_nw",
    "Norway": "europe_nw",
    "Ireland": "europe_nw",
    "Estonia": "europe_nw",
    "Latvia": "europe_nw",
    # europe_med
    "Spain": "europe_med",
    "Portugal": "europe_med",
    "Italy": "europe_med",
    "Greece": "europe_med",
    "Croatia": "europe_med",
    "Malta": "europe_med",
    "Cyprus": "europe_med",
    "Gibraltar": "europe_med",
    # southeast_asia
    "Indonesia": "southeast_asia",
    "Malaysia": "southeast_asia",
    "Thailand": "southeast_asia",
    "Vietnam": "southeast_asia",
    "Philippines": "southeast_asia",
    "Singapore": "southeast_asia",
    "Myanmar": "southeast_asia",
    "Cambodia": "southeast_asia",
    # north_africa
    "Egypt": "north_africa",
    "Morocco": "north_africa",
    "Algeria": "north_africa",
}

DENSITY_BAND_T_PER_M3 = (0.420, 0.450)  # sourced band, see module docstring

ROW = re.compile(
    r"^(?P<site>.*?)\s*"
    r"(?P<type>Onshore/Offshore|Onshore|Offshore|Gravity Based Structure|GBS)\s+"
    r"(?:-|N/A|(?P<ntanks>\d+))\s+"
    r"(?P<cap>[\d,]{4,})\s+"
    r"(?:-|N/A|(?P<nvap>\d+))\s*"
    r"(?P<mtpa>[\d.]+)?"
)
REGION = re.compile(r"^(?P<name>[A-Z &]+): (?P<mtpa>[\d.]+) MTPA$")
MTPA_ONLY = re.compile(r"^(?P<mtpa>[\d.]+) MTPA$")
CANDIDATE = re.compile(r"\b(Onshore|Offshore)\b.*[\d,]{4,}")


def parse(text: str):
    start = text.find("AMERICAS: ")
    if start < 0:
        raise SystemExit(
            "The regasification tables were not found: no 'AMERICAS:' region "
            "header in the dump. Wrong file, or the report layout changed."
        )
    lines = [ln.strip() for ln in text[start:].splitlines()]
    region = country = None
    rows, unparsed = [], []
    for i, line in enumerate(lines):
        m = REGION.match(line)
        if m:
            region = m.group("name").strip()
            continue
        if MTPA_ONLY.match(line) and i > 0:
            prev = lines[i - 1]
            # a country header is a short, digit-free name line right
            # above its "NNN.N MTPA" line
            if prev and len(prev) < 40 and not any(c.isdigit() for c in prev) \
                    and not ROW.match(prev):
                country = prev.strip()
            continue
        m = ROW.match(line)
        # M70: a SINGLE-terminal country has no "NNN.N MTPA" line of its
        # own — its name shares a line with the site ("Argentina Escobar")
        # right above the vessel row — so the rule above never set
        # `country` and the row was dropped WITHOUT being counted as
        # unparsed. That is how GIIGNL's Escobar FSRU (125,000 m3) went
        # missing from M31's twelve stores until M69 read the table by
        # hand. Recover it: a header-less row whose previous line begins
        # with a known country takes that country, and the rest of the
        # line is the site.
        if m and not country:
            prev = lines[i - 1] if i > 0 else ""
            first = prev.split(" ")[0] if prev else ""
            if first in NODE_MAP and not any(c.isdigit() for c in prev):
                country = first
                if not m.group("site").strip():
                    line_site = prev[len(first):].strip()
                    rows.append({
                        "region": region, "country": country,
                        "site": line_site or "(headerless)",
                        "type": m.group("type"),
                        "n_tanks": int(m.group("ntanks")) if m.group("ntanks") else None,
                        "cap_m3": int(m.group("cap").replace(",", "")),
                        "mtpa": float(m.group("mtpa")) if m.group("mtpa") else None,
                    })
                    continue
            else:
                unparsed.append("(no country) " + line[:100])
                continue
        if m and country:
            site = m.group("site").strip()
            if not site:
                # a wrapped row: the site name is the previous line
                site = "(wrapped) " + lines[i - 1][:60]
            rows.append({
                "region": region,
                "country": country,
                "site": site,
                "type": m.group("type"),
                "n_tanks": int(m.group("ntanks")) if m.group("ntanks") else None,
                "cap_m3": int(m.group("cap").replace(",", "")),
                "mtpa": float(m.group("mtpa")) if m.group("mtpa") else None,
            })
        elif CANDIDATE.search(line) and not m:
            unparsed.append(line[:120])
    return rows, unparsed


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    rows, unparsed = parse(text)

    by_country = defaultdict(lambda: {"terminals": 0, "cap_m3": 0})
    for r in rows:
        c = by_country[r["country"]]
        c["terminals"] += 1
        c["cap_m3"] += r["cap_m3"]

    lo, hi = DENSITY_BAND_T_PER_M3
    countries = {}
    for name, agg in sorted(by_country.items(), key=lambda kv: -kv[1]["cap_m3"]):
        countries[name] = {
            **agg,
            "cap_mt_at_0.420": round(agg["cap_m3"] * lo / 1e6, 4),
            "cap_mt_at_0.450": round(agg["cap_m3"] * hi / 1e6, 4),
            "suggested_node": NODE_MAP.get(name),
        }

    out = {
        "what": "LNG tank capacity at import (regasification) terminals, "
                "per country, summed from per-terminal rows",
        "src": "giignl_2026",
        "retrieved": "2026-08-26",
        "state_described": "end of 2025, per the 2026 edition's tables",
        "density_band_t_per_m3": {
            "value": list(DENSITY_BAND_T_PER_M3),
            "src": "clng_physics",
            "note": "LNG density 420-450 kg/m3; both ends carried, "
                    "curation picks with the band stated. Gross tank "
                    "volume, not working volume - no working-volume "
                    "fraction was retrieved.",
        },
        "parse_coverage": {
            "rows_parsed": len(rows),
            "candidate_lines_unparsed": len(unparsed),
            "unparsed_samples": unparsed[:20],
            "note": "Unparsed candidates are wrapped table rows the "
                    "regex missed. They are counted so the coverage is "
                    "a number, not an impression.",
        },
        "note_france": "France is mapped to europe_nw whole; Fos-sur-Mer "
                       "(Mediterranean) makes that a flagged judgement, "
                       "argued at M31.",
        "countries": countries,
        "terminals": rows,
    }
    dest = REPO / "data" / "m28_staging" / "lng_tank_capacity.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                    encoding="utf-8")
    world = sum(a["cap_m3"] for a in by_country.values())
    print(f"{len(rows)} terminal rows across {len(by_country)} markets; "
          f"world tank capacity {world/1e6:.1f} Mm3 "
          f"({world*lo/1e6:.1f}-{world*hi/1e6:.1f} Mt); "
          f"{len(unparsed)} candidate lines unparsed")
    print(f"wrote {dest}")


if __name__ == "__main__":
    main()
