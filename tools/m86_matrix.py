"""M86 - GIIGNL 2026's trade matrix, read by position and checked by its own sums.

    .venv\\Scripts\\python.exe tools/m86_matrix.py

The PDF's plain text gives each row's numbers in order but drops blank
cells, so the column of a number cannot be known from the text. The PDF's
drawing instructions do carry it: every number is drawn on its own, at its
own horizontal position. This tool puts each number in the column whose
position it shares with the GRAND TOTAL row (which has every column), then
CHECKS the result three ways and fails loudly if any check is off:

  1. in every row, the cells of a basin add up to that basin's subtotal,
     and the subtotals plus net reloads add up to the row total;
  2. in every column, the countries of a region add up to the region row;
  3. in every column, the four region rows add up to the grand total.

The table is printed to one decimal, so sums may be off by rounding: the
allowance is 0.05 per number added, plus 0.05.

Reads  data/m86_staging/giignl_tokens.json  (one entry per text-drawing
       operator on PDF pages 11 and 12, taken with pypdf; the file's url
       and hash are in data/m84_staging/giignl_exports.json)
Writes data/m86_staging/giignl_matrix.json
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOK = ROOT / "data" / "m86_staging" / "giignl_tokens.json"
OUT = ROOT / "data" / "m86_staging" / "giignl_matrix.json"

ATL = ["Algeria", "Angola", "Cameroon", "Congo", "Egypt", "Equatorial Guinea",
       "Mauritania", "Mexico", "Nigeria", "Norway", "Russia Europe",
       "Trinidad & Tobago", "USA"]
ME = ["Oman", "Qatar", "UAE"]
PAC = ["Australia", "Brunei", "Canada", "Indonesia", "Malaysia", "Mozambique",
       "Papua New Guinea", "Peru", "Russia Asia"]
SUBS = {"Atlantic Basin": ATL, "Middle East": ME, "Pacific Basin": PAC}
COLS = ATL + ["Atlantic Basin"] + ME + ["Middle East"] + PAC + \
    ["Pacific Basin", "Net Reloads", "Grand Total"]
REGIONS = ["ASIA", "EUROPE", "AMERICAS", "MIDDLE EAST & AFRICA"]
NUM = re.compile(r"^-?\d+\.\d+$")
MAX_OFFSET = 12.0          # columns are 28 or more apart

# One sum in the SOURCE does not add up, in a column this project does not
# use: on the spot table, Asia's net-reloads figure (0.1) is not the sum of
# its countries' (0.8). The row totals around it all close. Named here so the
# tool fails on any OTHER miss and never on this one silently.
KNOWN_SOURCE_MISSES = {("12", "ASIA / column Net Reloads")}

# Which importing countries each model node stands for. A node is named for
# its country or region, and only countries inside that name are counted.
IMPORT_NODES = {
    "japan": ["Japan"], "south_korea": ["South Korea"], "china": ["China"],
    "india": ["India"],
    "southeast_asia": ["Thailand", "Singapore", "Indonesia", "Malaysia",
                       "Philippines", "Vietnam"],
    "europe_nw": ["France", "Netherlands", "Belgium", "Germany", "Poland",
                  "Lithuania", "Finland"],
    "europe_med": ["Spain", "Italy", "Portugal", "Greece", "Croatia", "Malta"],
    "united_kingdom": ["UK"], "turkey": ["T\u00fcrkiye"],
    "north_africa": ["Egypt"], "mexico": ["Mexico"], "brazil": ["Brazil"],
    "argentina": ["Argentina"],
}


def rows_of(tokens):
    body = sorted([t for t in tokens if 60 < t[1] < 700], key=lambda t: -t[1])
    groups, cur = [], []
    for t in body:
        if cur and cur[-1][1] - t[1] > 4.5:
            groups.append(cur); cur = []
        cur.append(t)
    groups.append(cur)
    rows = []
    for g in groups:
        label, nums = [], []
        for x, y, s, _ in sorted(g, key=lambda t: (-round(t[1]), t[0])):
            s = s.strip()
            if NUM.match(s):
                nums.append((x, float(s)))
            elif s and s not in label:
                label.append(s)
        rows.append([" ".join(label), sorted(nums)])
    merged = []
    for lab, nums in rows:
        if merged and merged[-1][0] == "MIDDLE EAST" and lab.startswith("& AFRICA"):
            merged[-1] = ["MIDDLE EAST & AFRICA", sorted(merged[-1][1] + nums)]
        else:
            merged.append([lab, nums])
    return [(lab, nums) for lab, nums in merged if nums]


def read_page(tokens):
    rows = rows_of(tokens)
    grand = next(nums for lab, nums in rows if lab == "GRAND TOTAL")
    cols = [c for c in COLS if c != "Net Reloads"]
    if len(grand) != len(cols):
        raise SystemExit(f"the GRAND TOTAL row has {len(grand)} numbers, "
                         f"expected {len(cols)}: the table changed shape")
    anchor = {c: x for c, (x, _) in zip(cols, grand)}
    # net reloads has no grand total: its position is the one cluster of
    # numbers lying between the Pacific subtotal and the row total
    between = [x for _, nums in rows for x, _ in nums
               if anchor["Pacific Basin"] + 20 < x < anchor["Grand Total"] - 20]
    if not between:
        raise SystemExit("no net-reloads column found")
    anchor["Net Reloads"] = sum(between) / len(between)
    table, worst_offset, region = {}, 0.0, None
    for lab, nums in rows:
        row = {}
        for x, v in nums:
            c = min(anchor, key=lambda k: abs(anchor[k] - x))
            off = abs(anchor[c] - x)
            if off > MAX_OFFSET:
                raise SystemExit(f"{lab}: {v} at x={x} is {off:.1f} from the "
                                 f"nearest column ({c}); refusing to guess")
            if c in row:
                raise SystemExit(f"{lab}: two numbers landed in column {c}")
            row[c] = v
            worst_offset = max(worst_offset, off)
        if lab in REGIONS:
            region = lab
        table[lab] = {"region": None if lab in REGIONS or lab == "GRAND TOTAL" else region,
                      "cells": row}
    return table, worst_offset


def check(table):
    """The three checks. Returns (worst gap beyond allowance, list of misses)."""
    misses, worst = [], 0.0

    def test(what, got, want, n):
        nonlocal worst
        allow = 0.05 * n + 0.05 + 1e-9
        gap = abs(got - want)
        worst = max(worst, gap)
        if gap > allow:
            misses.append(f"{what}: {got:.2f} against {want:.2f} "
                          f"(allowance {allow:.2f})")

    for lab, rec in table.items():
        r = rec["cells"]
        for sub, cells in SUBS.items():
            parts = [r[c] for c in cells if c in r]
            if parts or sub in r:
                test(f"{lab} / {sub}", sum(parts), r.get(sub, 0.0), len(parts))
        parts = [r[c] for c in list(SUBS) + ["Net Reloads"] if c in r]
        test(f"{lab} / row total", sum(parts), r.get("Grand Total", 0.0), len(parts))
    for c in COLS:
        for reg in REGIONS:
            kids = [rec["cells"][c] for rec in table.values()
                    if rec["region"] == reg and c in rec["cells"]]
            want = table[reg]["cells"].get(c, 0.0)
            if kids or want:
                test(f"{reg} / column {c}", sum(kids), want, len(kids))
        if c != "Net Reloads":
            regs = [table[reg]["cells"][c] for reg in REGIONS if c in table[reg]["cells"]]
            test(f"GRAND TOTAL / column {c}", sum(regs),
                 table["GRAND TOTAL"]["cells"].get(c, 0.0), len(regs))
    return worst, misses


def main():
    toks = json.loads(TOK.read_text(encoding="utf-8"))["pages"]
    out = {"source": "GIIGNL Annual Report 2026, PDF pages 11 and 12 (url and "
                     "sha256 in data/m84_staging/giignl_exports.json)",
           "columns": COLS, "how": "tools/m86_matrix.py: by position, then "
           "checked by the table's own row, region and grand totals"}
    bad = []
    for page, name in (("11", "received_2025_mt"),
                       ("12", "spot_and_short_term_2025_mt")):
        table, off = read_page(toks[page])
        worst, misses = check(table)
        n = sum(1 for r in table.values() if r["region"])
        cells = sum(len(r["cells"]) for r in table.values())
        out[name] = {"rows": table, "countries": n, "numbers_placed": cells,
                     "worst_position_offset": round(off, 2),
                     "worst_sum_gap": round(worst, 3), "sums_that_miss": misses}
        print(f"page {page}: {n} countries, {cells} numbers placed, worst "
              f"position offset {off:.1f}, worst sum gap {worst:.2f}, "
              f"sums that miss: {len(misses)}")
        for m in misses:
            known = (page, m.split(":")[0]) in KNOWN_SOURCE_MISSES
            print("   ", m, "(known, in the source itself)" if known else "")
            if not known:
                bad.append(m)
    rows = out["received_2025_mt"]["rows"]
    countries = {k for k, r in rows.items() if r["region"]}
    used = [c for cs in IMPORT_NODES.values() for c in cs]
    missing = [c for c in used if c not in countries]
    if missing:
        raise SystemExit(f"import map names countries the table lacks: {missing}")
    total = lambda c: rows[c]["cells"]["Grand Total"]
    out["imports_by_node"] = {
        n: {"countries": {c: total(c) for c in cs},
            "total_mt": round(sum(total(c) for c in cs), 1)}
        for n, cs in IMPORT_NODES.items()}
    out["omitted_importers"] = {c: total(c) for c in sorted(countries - set(used),
                                                           key=lambda c: -total(c))}
    modelled = sum(v["total_mt"] for v in out["imports_by_node"].values())
    omitted = sum(out["omitted_importers"].values())
    world = rows["GRAND TOTAL"]["cells"]["Grand Total"]
    out["import_ledger"] = {"modelled_mt": round(modelled, 1),
                            "omitted_mt": round(omitted, 1),
                            "table_total_mt": world,
                            "gap_share": (modelled + omitted - world) / world}
    print(f"imports: modelled {modelled:.1f} + omitted {omitted:.1f} = "
          f"{modelled + omitted:.1f} against the table's {world}")
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
