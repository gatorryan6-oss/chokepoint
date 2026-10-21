"""M69: stage the sourcing pass — every figure the hunt landed, every
failed hunt, and the stop's own table — into data/m69_staging/.

Wired into NOTHING. `tools/build_world.py` reads none of this; M70 is
where the human's two choices (the crude core's carried value, the
overland shares) turn staged figures into dataset leaves with registry
entries. Every number here was read from a document fetched in the
M69 session (2026-10-21) or is labelled recollection; the document and
what it says travel with the figure, so M70 can cite the exact cell.

Re-run: python tools/m69_stage.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "m69_staging")
RET = "2026-10-21"
BBL_PER_T = 7.33                      # jodi_conversion, the dataset's standard
LNG_T_PER_M3 = 0.42                   # M31's band bottom (clng_physics)
GAS_MM3_PER_MT_LNG = 1379.0           # build_world.GAS_MM3_PER_MT_LNG


def mt_per_year(kbd):
    return round(kbd * 365.0 / BBL_PER_T / 1000.0, 4)


def write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(path, ROOT))


# ------------------------------------------------------------------ (a)
CENSUS = {
    "what": "M69(a): the leverage census regenerated on today's world and "
            "compared leaf by leaf with the committed M64 file",
    "regenerated": RET, "seconds": 549.0, "leaves": 77,
    "worst_leverage_gap": 0.0,
    "groups_old_new": {
        "crude inelastic core x31": [18491.229600000835, 18491.229600000835],
        "lng switchable x4": [4059.655257600127, 4059.655257600127]},
    "verdict": "IDENTICAL to the digit. The committed file was restored "
               "(only `generated` and `seconds` differed) and stays the "
               "artifact of record.",
    "survey": "python tools/m56_leverage.py --survey reproduced M64's aim "
              "table: hormuz_closed 411.5392 Mt unmet / 29 biting bounds; "
              "hormuz_2026 167.5574 / 14; hormuz_2026_timed 0.0000 / 0.",
}

# ------------------------------------------------------------------ (b,d)
EIA_IES = {
    "src_id": "eia_ies_2026",
    "title": "EIA International Energy Statistics — crude oil including "
             "lease condensate, production (product 57, activity 1), "
             "annual, thousand barrels per day",
    "url": "https://www.eia.gov/international/api/series_data/data "
           "(the page's own unauthenticated JSON API, read in a real "
           "browser and replayed; series INTL.57-1-<ISO>-TBPD.A)",
    "retrieved": RET,
    "measure": "crude oil INCLUDING lease condensate, EXCLUDING NGLs — "
               "the dataset's M1 measure",
    "tier": "government (EIA), fetched directly",
    "how": "M56 recorded that the series ids had changed and said to "
           "re-open the route by capturing a live request. Done: the "
           "page's series_data call carries products32 and location32 "
           "bitmaps; products32 is base-32, one character per five "
           "product-activity indices with the HIGH bit of a character "
           "the LOWEST index (verified against the server's own echoed "
           "PA_BMI filter). The same route gives world liquids "
           "consumption (product 5, activity 2) back to 1980.",
}
EIA_KBD_2025 = {"norway": 1858, "united_kingdom": 616, "india": 581,
                "argentina": 794, "australia": 246, "turkey": 125,
                "ukraine": 31, "qatar": 1297}
EIA_EUROPE_MED_MEMBERS = {"Italy": 84, "Spain": "(s), under 0.5",
                          "Greece": 1.5, "Portugal": 0, "Croatia": 9,
                          "Malta": 0, "Cyprus": 0}
EUROPE_MED_KBD = 84 + 1.5 + 9                    # (s) and zeros add nothing
CARRIED_TODAY_MT = {"norway": 89.6317, "united_kingdom": 34.8568,
                    "india": 34.8568, "argentina": 39.8363,
                    "australia": 14.9386, "turkey": 4.9795,
                    "ukraine": 2.4898, "qatar": 64.734,
                    "europe_med": 9.9591}

PRODUCTION = {
    "what": "M69(b)+(d): the crude production block, on the crude-only "
            "measure, from one route with national cross-checks",
    "conversion": f"Mt/yr = kb/d x 365 / {BBL_PER_T} bbl/t / 1000; the "
                  "UK carries its NATIVE tonnes (oil_annual_mt())",
    "eia": EIA_IES,
    "nodes": {n: {"eia_kbd_2025": k, "eia_mt": mt_per_year(k),
                  "carried_today_mt": CARRIED_TODAY_MT[n],
                  "carried_src": "recollection"}
              for n, k in EIA_KBD_2025.items()},
}
PRODUCTION["nodes"]["europe_med"] = {
    "eia_kbd_2025_by_member": EIA_EUROPE_MED_MEMBERS,
    "members": "the M28 tank map's europe_med list "
               "(tools/m28_giignl_tanks.py); France is mapped whole to "
               "europe_nw (DATA_NOTES M57), so its 10 kb/d is not here",
    "eia_kbd_2025": EUROPE_MED_KBD, "eia_mt": mt_per_year(EUROPE_MED_KBD),
    "carried_today_mt": CARRIED_TODAY_MT["europe_med"],
    "carried_src": "recollection",
}
PRODUCTION["nodes"]["norway"]["cross_check"] = {
    "src_id": "sodir_shelf_2025",
    "title": "Norwegian Offshore Directorate — Production figures "
             "December 2025 (20/01/2026); The Shelf in 2025 (updated "
             "1/8/2026)",
    "urls": ["https://www.sodir.no/en/whats-new/news/production-figures/"
             "2026/production-figures-december-2025/",
             "https://www.sodir.no/en/whats-new/publications/reports/"
             "the-shelf/the-shelf-in-2025/production-operating-fields-and-"
             "investments/"],
    "retrieved": RET,
    "says": "total petroleum production in 2025 about 240.5 MSm3 o.e.: "
            "about 106.8 MSm3 o.e. of OIL, about 11.9 of NGL and "
            "condensate, about 121.8 of gas for sale; December 2025 "
            "liquids 1,962,000 b/d oil + 209,000 NGL + 19,000 condensate",
    "arithmetic": "106.8e6 Sm3 x 6.2898 bbl/m3 / 365 = 1,840.6 kb/d of "
                  "oil; plus ~19 kb/d of condensate = ~1,860, against "
                  "EIA's 1,858 crude-including-lease-condensate: 0.1%",
    "tier": "government regulator, read directly in the browser (the "
            "fetch tool is refused with 403)",
}
PRODUCTION["nodes"]["united_kingdom"]["carry_native"] = {
    "src_id": "desnz_et310_sep26",
    "title": "DESNZ Energy Trends table 3.10 — Indigenous production, "
             "refinery receipts, imports and exports (monthly), September "
             "2026 edition, published 29 September 2026",
    "url": "https://assets.publishing.service.gov.uk/media/"
           "6aba691a8cb3c0580e50127b/ET_3.10_SEP_26.xlsx",
    "retrieved": RET,
    "says": "2025 indigenous production (thousand tonnes): total "
            "31,406.04 = crude oil 28,826.73 + NGLs 2,353.17 + feedstocks "
            "226.14; 2024 crude 28,019.32",
    "measure": "'crude oil' excludes NGLs (note 2: condensates and "
               "petroleum gases derived at ONSHORE treatment plants are "
               "NGLs) — the UK's crude stream, condensate produced "
               "offshore included",
    "value_mt": 28.8267, "unit": "Mt, native tonnes",
    "cross_check": "EIA 616 kb/d = 30.67 Mt at 7.33 bbl/t; the 6% gap is "
                   "the barrels-per-tonne of a light North Sea crude "
                   "(~7.6), not a measure difference",
    "tier": "government, accredited official statistics, fetched directly",
}
PRODUCTION["nodes"]["argentina"]["cross_check"] = {
    "src_id": "iapg_anual_2025",
    "title": "IAPG, Estadísticas Anuales 2025 — Industria del Petróleo y "
             "Gas en Argentina (Fuente: SIPG / Secretaría de Energía)",
    "url": "https://iapg.org.ar/estadisticas/anuales/"
           "ESTADISTICAS_ANUALES_2025.pdf",
    "retrieved": RET,
    "says": "producción de petróleo 2025: 46,983,347 m3 (serie 1970-2025, "
            "p.4) / 46,972,143 m3 (primaria + secundaria, p.6); 2024 "
            "41,691,990; no convencional 2025 29,387,352; "
            "'(*) Incluye gasolina'",
    "arithmetic": "46.98e6 m3 x 6.2898 / 365 = 809.6 kb/d against EIA's "
                  "794: 2% apart, the 'incluye gasolina' (natural "
                  "gasoline) the likeliest residue",
    "tier": "named industry publication of the government's own series, "
            "fetched directly",
}
PRODUCTION["nodes"]["turkey"]["cross_check"] = {
    "src_id": "alomaliye_2026_01_07",
    "title": "Alomaliye.com, 'Yerli Petrol Üretimi 2025'te Yüzde 26 "
             "Arttı' (7 January 2026), reporting the Ministry of Energy's "
             "figures",
    "url": "https://www.alomaliye.com/2026/01/07/yerli-petrol-uretimi-"
           "2025te-yuzde-26-artti-dogal-gaz-yuzde-39-yukseldi/",
    "retrieved": RET,
    "says": "yurt içi petrol üretimi 2025'te 47,9 milyon varil (2024: "
            "38,0); günlük rekor 135,671 varil (25 Nisan 2025)",
    "arithmetic": "47.9e6 / 365 = 131.2 kb/d against EIA's 125: 5% apart",
    "tier": "press report of a ministry statement, fetched directly; the "
            "ministry's page and MAPEG's statistics page render empty",
}
PRODUCTION["nodes"]["india"]["cross_check"] = {
    "src_id": "ppac_monthly_2025_11",
    "title": "PPAC (Ministry of Petroleum & Natural Gas) — Monthly report "
             "on indigenous crude oil production, November 2025",
    "url": "https://ppac.gov.in/download.php?file=rep_studies/1766474923_"
           "Indigenous_Crude_Oil_and_Petroleum_Products-Monthly_Report-"
           "November_2025.pdf",
    "retrieved": RET,
    "says": "indigenous crude oil and condensate production during "
            "November 2025 was 2.3 MMT (-2.6% y/y); the production tables "
            "are images and could not be read",
    "arithmetic": "2.3 MMT/month ~ 27.6 Mt/yr against EIA's 28.93: "
                  "consistent",
    "tier": "government, fetched directly; partial",
}
PRODUCTION["nodes"]["australia"]["failed"] = {
    "title": "Australian Petroleum Statistics — Data Extract December 2025",
    "url": "https://www.energy.gov.au/sites/default/files/2026-02/"
           "australian_petroleum_statistics_-_data_extract_december_"
           "2025.xlsx",
    "note": "two direct pulls timed out (0 bytes in 150 s each); "
            "data.gov.au under maintenance until 2026-10-22. EIA's "
            "crude-only figure is carried; the workbook is a retry item.",
}
PRODUCTION["duplicate"] = {
    "finding": "united_kingdom and india both carried 34.8568 Mt (= 0.70 "
               "Mb/d). The UK's sourced crude is 28.83 Mt (own statistics) "
               "/ 30.67 (EIA); india's 28.93 (EIA). The figure fits "
               "NEITHER: not one copied from the other but a stale value "
               "standing in both places.",
    "resolution": "both leaves replaced from sources at M70",
}

# ------------------------------------------------------------------ (c)
WB_GDP = {"1980": 11479787747421.4, "2008": 64378551514749.3,
          "2011": 74388644404622.5, "2012": 76055253368044.6,
          "2013": 78171001460419, "2024": 111669432109121,
          "2025": 118350166039396}
CONS_KBD = {"1980": 63137, "2008": 86894, "2011": 89606, "2012": 90923,
            "2013": 92497, "2024": 103110, "2025": 104400}
PRICE = {"1980": 33.89, "2008": 96.94, "2011": 111.26, "2012": 111.63,
         "2013": 108.56, "2024": 80.52, "2025": 69.14}


def burden(y):
    return CONS_KBD[y] * 1e3 * 365 * PRICE[y] / WB_GDP[y]


def price_at_share(share):
    return share * WB_GDP["2025"] / (CONS_KBD["2025"] * 1e3 * 365)


BURDEN = {y: round(100 * burden(y), 2) for y in CONS_KBD}
REGIME = (burden("2011") + burden("2012") + burden("2013")) / 3
CORE_BAND = {
    "what": "M69(c): the crude inelastic core's stop-price — a sourced "
            "FLOOR, a derived CEILING, the burden table they come from, "
            "and what each candidate does to the shipped shocks",
    "carried_today": {"value": 1000.0, "src": "recollection",
                      "note": "M19.5: equals the old uniform penalty so the "
                              "relabelling is visible; where the core stops "
                              "has never been observed"},
    "floor": {
        "value_per_t": round(111.26 * BBL_PER_T, 1),
        "basis": "2011 Brent $111.26/bbl x 7.33 — the first $100+ year, "
                 "during which world demand ROSE 1.2% (1.1 million b/d), "
                 "non-OECD ~4%; sustained at $111.63 (2012) and $108.56 "
                 "(2013)",
        "kind": "OBSERVED: a price the whole world paid for three years "
                "while buying more. The core did not stop here.",
        "srcs": {
            "eia_tie_4550": {"url": "https://www.eia.gov/todayinenergy/"
                                    "detail.php?id=4550", "re_read": RET,
                             "quote": "the spot price of Brent averaged "
                                      "$111.26 per barrel ... overall "
                                      "global demand rose by 1.2% (1.1 "
                                      "million bbl/d)"},
            "eia_tie_9530": {"url": "https://www.eia.gov/todayinenergy/"
                                    "detail.php?id=9530", "re_read": RET,
                             "quote": "averaged $111.67 per barrel, "
                                      "slightly above the 2011 average of "
                                      "$111.26"},
            "eia_brent_annual": {"url": "https://www.eia.gov/dnav/pet/hist/"
                                        "LeafHandler.ashx?n=PET&s=RBRTE&f=A",
                                 "re_read": RET, "values": PRICE}}},
    "burden_table": {
        "definition": "world petroleum & other liquids consumption x "
                      "crude price / world GDP (current US$)",
        "inputs": {
            "consumption_kbd": {
                "values": CONS_KBD,
                "src_1980_2024": "EIA IES product 5 activity 2 "
                                 "(INTL.5-2-WORL-TBPD.A), fetched " + RET,
                "src_2025": "EIA STEO Table 3a, August 2026 edition, world "
                            "consumption 2025 annual 104.40 Mb/d, fetched "
                            + RET},
            "price_usd_bbl": {
                "values": PRICE,
                "src_1980": "EIA U.S. crude oil imported acquisition cost "
                            "by refiners, annual (R1300____3), fetched "
                            + RET + " — no Brent series exists for 1980; "
                            "a US import price",
                "src_2008_2025": "eia_brent_annual"},
            "gdp_current_usd": {
                "values": WB_GDP,
                "src": "World Bank API NY.GDP.MKTP.CD, country WLD, "
                       "lastupdated 2026-10-08, fetched " + RET}},
        "burden_pct_of_gdp": BURDEN,
        "placeholder_1000_at_2025": f"{1000/BBL_PER_T:.1f} $/bbl = "
                                    f"{100*1000/BBL_PER_T*CONS_KBD['2025']*1e3*365/WB_GDP['2025']:.2f}% "
                                    "of 2025 GDP"},
    "ceiling": {
        "value_per_t": round(price_at_share(burden("1980")) * BBL_PER_T, 1),
        "basis": f"the 1980 burden ({BURDEN['1980']}% of world GDP, the "
                 "highest share the world has ever spent on oil) applied "
                 "to 2025 consumption and GDP: "
                 f"{price_at_share(burden('1980')):.1f} $/bbl x 7.33",
        "kind": "DERIVED, by historical precedent: beyond this the world "
                "would pay a larger share of its income for oil than it "
                "ever has. 1980 was followed by the only demand fall "
                "before 2008 (eia_perf_profiles: 2008-09 were 'the only "
                "decreases in world demand since 1983').",
        "caveat": "a share-of-income precedent, NOT an observation of the "
                  "core stopping"},
    "equal_burden_anchor": {
        "value_per_t": round(price_at_share(REGIME) * BBL_PER_T, 1),
        "basis": f"the 2011-13 sustained regime's mean burden "
                 f"({100*REGIME:.2f}%) applied to 2025: "
                 f"{price_at_share(REGIME):.1f} $/bbl x 7.33 — the price "
                 "at which today's world would spend what it demonstrably "
                 "sustained with demand growing",
        "kind": "DERIVED; the floor re-expressed as a share of income",
        "note": "the 1,000/t placeholder sits just under it"},
    "per_nation": {"finding": "no source differentiates the core by nation; "
                              "eia_wp_elasticities carries country "
                              "elasticities, not stop-prices. The core stays "
                              "ONE global block."},
    "stop_table": {
        "what": "the shipped shocks re-solved with all 31 core values set "
                "to each candidate (tie-broken, full-year, today's world)",
        "columns": ["core $/t", "baseline bill", "baseline unmet",
                    "hormuz_closed bill", "hormuz_closed unmet",
                    "hormuz_2026 bill", "hormuz_2026 unmet",
                    "hormuz_2026_timed bill"],
        "rows": [
            [815.5, 36356.26, 0.0, 328424.0, 411.539, 132581.2, 167.557, 38711.6],
            [1000.0, 36356.26, 0.0, 345482.2, 411.539, 132581.2, 167.557, 38711.6],
            [1096.6, 36356.26, 0.0, 354413.4, 411.539, 132581.2, 167.557, 38711.6],
            [1548.8, 36356.26, 0.0, 396222.1, 411.539, 132581.2, 167.557, 38711.6]],
        "reading": "the value moves NOTHING in the baseline (prediction (i) "
                   "confirmed before M70), nothing in hormuz_2026 or the "
                   "timed 2026 event (the core never binds there — M64's "
                   "depth rule), and ONLY the bill of hormuz_closed, where "
                   "the unmet tonnage is identical at every value: the "
                   "number prices a fixed shortfall, it does not change "
                   "it. M67's asymmetry, M62's pooling premium and M40's "
                   "implied fear therefore cannot move with it."},
}

# ------------------------------------------------------------------ (e)
ALSI_2025_12_31 = {   # gas day 2025-12-31, LNG in tank, thousand m3 LNG; C = confirmed, E = estimated
    "BE": (421.59, "C"), "DE": (240.1, "C"), "FR": (484.11, "C"),
    "FI": (37.0, "C"), "LT": (42.66, "C"), "NL": (371.34, "C"),
    "PL": (131.0, "C"), "ES": (1872.07, "C"), "IT": (621.36, "E"),
    "GR": (193.86, "C"), "HR": (89.2, "C"), "PT": (354.82, "C"),
}
ALSI_NODE = {"europe_nw": ["BE", "DE", "FR", "FI", "LT", "NL", "PL"],
             "europe_med": ["ES", "IT", "GR", "HR", "PT"]}
ALSI_UK = {
    "status": "NO DATA at the basis",
    "says": "ALSI's 'GB' series is 'United Kingdom (Pre-Brexit)' and its "
            "'GB*' series 'United Kingdom (Post-Brexit)' — both answer "
            "status N (no data) for 2025-12-30..2026-01-01; the Non-EU "
            "aggregate likewise. Grain and South Hook are listed as "
            "post-Brexit providers but report nothing for these days.",
    "carried": "nothing — the UK store keeps its empty-floor opening",
}


def alsi_node_mt(node):
    k_m3 = sum(ALSI_2025_12_31[c][0] for c in ALSI_NODE[node])
    return round(k_m3, 2), round(k_m3 * 1e3 * LNG_T_PER_M3 / 1e6, 4)


LNG = {
    "what": "M69(e): the LNG set — four consumption figures, Argentina's "
            "tank, and the opening levels the record allows",
    "consumption_2025_imports_mt": {
        "src_id": "giignl_2026",
        "title": "GIIGNL Annual Report 2026 Edition, 'LNG imports in 2025' "
                 "(p.9; Source: GIIGNL, Kpler)",
        "url": "https://www.americaslngsummit.com/media/anfhb5t1/"
               "2026-giignl-annual-report.pdf",
        "retrieved": RET,
        "values": {"turkey": 12.0, "brazil": 1.9, "mexico": 0.4,
                   "argentina": 1.0},
        "carried_today": {"turkey": 11.2423, "brazil": 1.499,
                          "mexico": 1.499, "argentina": 0.7495},
        "world_total_2025": 427.9,
        "note": "the dataset's `consumption lng` at an importer IS its LNG "
                "imports; the four were recollection. Net change +0.31 Mt "
                "on a 427.9 world; M70 re-runs the 0.5% reconciliation "
                "against eia_lng_2025 before carrying.",
    },
    "argentina_tank": {
        "src_id": "giignl_2026",
        "says": "terminal table (p.28, AMERICAS): 'Argentina Escobar — "
                "Excelerate Expedient (FSRU), Offshore, tanks -, total "
                "capacity 125,000 liq m3, 6 vaporizers, 6.1 MTPA, "
                "start-up 2011; Owner Excelerate Energy, charterer UTE "
                "Escobar (50% Enarsa, 50% YPF)'; p.27: 'YPF and Enarsa "
                "continue to jointly operate the Escobar FSRU-based LNG "
                "import terminal ... now extended until January 2029'",
        "cap_m3": 125000, "cap_mt": round(125000 * LNG_T_PER_M3 / 1e6, 4),
        "measure": "STORAGE capacity (liq m3), never the 6.1 MTPA send-out",
        "why_m28_missed_it": "the row's country/site label sits on its own "
                             "line in the PDF text, above the vessel row; "
                             "the M28 regex expected them together. The "
                             "parse coverage field counted three wrapped "
                             "rows and not this one — a gap in the "
                             "instrument, logged.",
        "note": "Bahía Blanca appears on the GIIGNL map list (p.37) but "
                "has no terminal-table row: not staged. The fleet table "
                "(p.22) gives the vessel 150,900 m3; the TERMINAL table's "
                "125,000 is carried, as the other twelve were.",
    },
    "openings": {
        "basis": "gas day 2025-12-31, the dataset's December 2025 closing "
                 "basis (M31: JODI December 2025 opened japan and korea)",
        "europe": {
            "src_id": "gie_alsi",
            "title": "GIE ALSI (Aggregated LNG Storage Inventory) — LNG in "
                     "tank by country, daily; the site's own JSON endpoint "
                     "(https://alsi.gie.eu/api?country=XX&from=&to=), read "
                     "from the page in the browser",
            "retrieved": RET,
            "unit": "thousand m3 LNG; converted at 0.42 t/m3 (M31's band "
                    "bottom, the same factor as the capacities)",
            "per_country_k_m3": {c: v for c, (v, _) in ALSI_2025_12_31.items()},
            "status": {c: s for c, (_, s) in ALSI_2025_12_31.items()},
            "eu_total_k_m3": 4859.1,
            "check": "the twelve countries sum to 4,859.11 against the EU "
                     "row's 4,859.1",
            "node_map": "tools/m28_giignl_tanks.py (France -> europe_nw)",
            "nodes": {n: {"countries": cs, "k_m3": alsi_node_mt(n)[0],
                          "opening_mt": alsi_node_mt(n)[1]}
                      for n, cs in ALSI_NODE.items()},
            "capacity_today_mt": {"europe_nw": 2.0286, "europe_med": 2.1813},
            "united_kingdom": ALSI_UK,
        },
        "india_candidate": {
            "src_id": "jodi_gas", "retrieved": RET,
            "vintage": "GAS_world_NewFormat.zip, 2026-08-19",
            "says": "IN CLOSTLV (closing stock level, natural gas, M3 "
                    "unit = million m3) last reported 2024-09: 278.54",
            "opening_mt_if_carried": round(278.54 / GAS_MM3_PER_MT_LNG, 4),
            "gap": "15 months before the basis; India has no underground "
                   "gas storage, so the reading IS tank LNG, but it is "
                   "stale. Staged as a CANDIDATE with the gap on its face "
                   "(the M24 India precedent), not recommended.",
        },
        "southeast_asia_candidate": {
            "src_id": "jodi_gas", "retrieved": RET,
            "says": "2025-12 CLOSTLV: Thailand 308, Philippines 62 (million "
                    "m3; both assessment code 3); Indonesia 0; Singapore, "
                    "Malaysia, Vietnam none",
            "opening_mt_if_carried": round((308 + 62) / GAS_MM3_PER_MT_LNG, 4),
            "gap": "partial coverage of a node that also holds Singapore "
                   "and Malaysia; neither reporter has underground storage. "
                   "Staged as a CANDIDATE, partial on its face.",
        },
        "not_available": {
            "china": "no CLOSTLV series in JODI-Gas",
            "brazil": "no CLOSTLV series",
            "mexico": "no CLOSTLV series",
            "north_africa": "Egypt and Algeria report no CLOSTLV; Morocco "
                            "reports 0 (no terminal)",
            "turkey": "TR reports 5,276 million m3 at 2025-12, but that is "
                      "underground storage (Silivri, Tuz Gölü) plus tanks — "
                      "the underground-vs-terminal measure trap; refused",
        },
        "m60_reading": "M60 measured that where the precaution sits is a "
                       "TIE: opening levels change WHICH tank, never HOW "
                       "MUCH (12.537 Mt either way). These buy realism, not "
                       "a different answer.",
    },
    "switching_price": {
        "status": "FAILED, with a reference point",
        "src_id": "woodmac_switching_2023",
        "title": "Wood Mackenzie, 'Will lower gas prices spark switching in "
                 "Europe and Asia?', Lucas Schmitt, 20 March 2023",
        "url": "https://www.woodmac.com/news/opinion/gas-switching-europe-asia/",
        "retrieved": RET,
        "says": "'coal will struggle below a price of US$80 per tonne' ... "
                "'that translates into gas switching prices of around "
                "US$10/mmbtu'; no Asian figure",
        "reading": "Europe, 2023, coal-to-gas; the four switchable tranches "
                   "are ASIAN buyers' gas-to-coal stop-prices in 2025. Not "
                   "carried; M16's fallback (iii) at ~$6/MMBtu stands, now "
                   "with a documented 2023 European figure above it.",
    },
}

# ------------------------------------------------------------------ (f)
OVERLAND = {
    "what": "M69(f): commodity splits per overland corridor, from operator "
            "and national statistics, against the model's flows",
    "corridors": {
        "caspian__china": {
            "ceiling_mt": 28.0,
            "model": "16.0 crude + 12.0 grain, at the ceiling (M59)",
            "sources": {
                "ktz_dostyk_2025": {
                    "title": "KTZ press release 05-12-2025: transportation "
                             "through Dostyk-Alashankou increased 6%",
                    "url": "https://railways.kz/en/news2025/transportation-"
                           "through-dostyk-alashankou-junction-increased-6/",
                    "retrieved": RET,
                    "says": "Jan-Nov 2025: 17.8 Mt through the junction; "
                            "exports to China 9.2 Mt (+10%); imports 4.8; "
                            "ore 6.2 Mt; OIL CARGO 322,800 t (+35.6%); "
                            "compound feed 522,400 t; no grain or coal "
                            "figure"},
                "ktz_grain_2025": {
                    "title": "KTZ press release 24-06-2025: grain cargo to "
                             "China",
                    "url": "https://railways.kz/en/news2025/perevozka-"
                           "zheleznodorozhnym-transportom-zernovyh-gruzov-v-"
                           "knr-vy/",
                    "retrieved": RET,
                    "says": "Jan-May 2025: 1.6 Mt of grain cargo (grain, "
                            "flour, compound feed) toward China (+46%); "
                            "GRAIN alone 328 kt — Altynkol 155 kt, Dostyk "
                            "173 kt"}},
            "reading": "oil by rail to China ~0.35 Mt/yr (Dostyk, "
                       "annualised) and grain ~0.8 Mt/yr (both crossings, "
                       "annualised from five months) on a corridor moving "
                       "~30 Mt/yr: crude and grain are 3-4% of what "
                       "crosses, and the model routes 28 Mt of them.",
            "implied_share_from_throughput": round((0.35 + 0.8) / 30.0, 3)},
        "caspian__europe_med": {
            "ceiling_mt": 37.3,
            "model": "20.6 Mt of Caspian crude west through Georgia (M59)",
            "sources": {"geostat_rail_2025": {
                "title": "National Statistics Office of Georgia — Main "
                         "Indicators of Railway (2025), 04.03.2026",
                "url": "https://geostat.ge/media/77226/Main-Indicators-of-"
                       "Railway---2025.pdf",
                "retrieved": RET,
                "says": "2025 rail freight 13.3 Mt (-3.0%): 7.9% domestic, "
                        "34.7% international, 57.5% transit; coke and "
                        "refined petroleum products 36.4% of the total and "
                        "38.2% of transit; incoming international: refined "
                        "petroleum 47.3%, agriculture/hunting/forestry "
                        "6.8%; transit destinations Netherlands 13.4%, "
                        "Turkey 10.8%, China 6.6%; CRUDE PETROLEUM is not "
                        "a reported category"}},
            "reading": "the whole Georgian railway carried 13.3 Mt in 2025 "
                       "and its oil is REFINED PRODUCTS; the model's 20.6 "
                       "Mt of crude on this lane exceeds the railway's "
                       "entire traffic",
            "refined_products_transit_mt": round(13.3 * 0.575 * 0.382, 2)},
        "caspian__turkey": {
            "ceiling_mt": 5.0,
            "sources": {"geostat_rail_2025": "transit to Turkey 10.8% of "
                                             "7.65 Mt = ~0.83 Mt of ALL "
                                             "goods"},
            "reading": "no commodity split for the BTK leg; all Georgian "
                       "transit to Türkiye is under 1 Mt"},
        "russia__china": {
            "ceiling_mt": 43.9,
            "sources": {"seanews_rzd_10m_2025": {
                "title": "SeaNews 28-11-2025, 'Russia-China cross-border "
                         "rail traffic, 10 months 2025', citing RZD",
                "url": "https://seanews.ru/en/2025/11/28/en-russia-china-"
                       "cross-border-rail-traffic-10-months-2025",
                "retrieved": RET,
                "says": "33.6 Mt total (-1.3%); exports 31.6 Mt; coal 13.7 "
                        "Mt (43% of exports); Zabaikalsk 17 Mt (coal 4.7, "
                        "iron ore 3.8, timber 2.1, paper 1.6, fertiliser "
                        "1.4); Grodekovo 7.2; Nizhneleninskoye 5.3; "
                        "Kamyshovaya 2.0 incl. OIL AND PRODUCTS 192 kt; "
                        "grain NOT reported"}},
            "reading": "oil by rail to China is reported at one crossing "
                       "(0.19 Mt in ten months); grain is not reported — a "
                       "FAILED hunt for the grain split"},
        "canada__united_states": {
            "note": "commodity-matched at M59 (CER crude rail + StatCan "
                    "grain loadings); nothing hunted"},
    },
    "decision_for_the_human": "the four corridors' modelled_share (1.0 "
                              "today). What exists is throughput BY "
                              "commodity, not a published capacity share; "
                              "narrowing is curation (M8's pattern) and "
                              "moves as a SET (M58.9) or not at all.",
}

# ------------------------------------------------------------------ failed
FAILED = {
    "what": "M69 failed hunts, recorded so they are not repeated",
    "items": [
        {"item": "Australia crude 2025 from the Australian Petroleum "
                 "Statistics workbook",
         "why": "energy.gov.au pulls timed out twice (0 bytes / 150 s); "
                "data.gov.au under maintenance until 2026-10-22",
         "carried_instead": "EIA IES 246 kb/d", "retry": "yes, at M70"},
        {"item": "Ukraine crude 2025 from a national source",
         "why": "the State Statistics Service has not published oil output "
                "since 2017 (confidentiality — index.minfin.com.ua); "
                "Ukrnafta reports only growth (+3.77% oil in 2025)",
         "carried_instead": "EIA IES 31 kb/d", "retry": "no"},
        {"item": "Türkiye crude 2025 from the ministry's page or MAPEG",
         "why": "MAPEG's statistics page renders empty; the ministry "
                "statement reached only through press",
         "carried_instead": "EIA IES 125 kb/d, press figure as cross-check",
         "retry": "no"},
        {"item": "India's FY crude total from PPAC",
         "why": "the December 2025 Snapshot and the monthly production "
                "tables are IMAGES with no text layer",
         "carried_instead": "EIA IES 581 kb/d", "retry": "needs OCR"},
        {"item": "a 2025 Asian gas-to-coal switching price",
         "why": "only Wood Mackenzie's 2023 European figure was readable; "
                "LSEG/Argus figures appeared only in search summaries",
         "carried_instead": "M16's fallback (iii), 303.01/t, unchanged",
         "retry": "no"},
        {"item": "LNG openings for china, brazil, mexico, north_africa",
         "why": "JODI-Gas carries no closing-stock series for CN, BR, MX, "
                "EG, DZ", "retry": "no"},
        {"item": "an LNG opening for turkey",
         "why": "JODI's TR stock is underground storage plus tanks — the "
                "measure trap", "retry": "no"},
        {"item": "an LNG opening for the United Kingdom from ALSI",
         "why": "the 'GB' series is the pre-Brexit shell and reports no "
                "data; the post-Brexit series was looked for",
         "retry": "see lng.json united_kingdom"},
        {"item": "the Energy Institute workbook (world oil consumption)",
         "why": "energyinst.org returns 403",
         "carried_instead": "EIA IES consumption + STEO 3a (the better "
                            "measure anyway)", "retry": "no"},
        {"item": "a Russia-China grain-by-rail split",
         "why": "RZD's ten-month release breaks out coal, ore, timber, "
                "paper, fertiliser and oil — not grain", "retry": "no"},
        {"item": "Sodir and the Energy Institute through the fetch tool",
         "why": "HTTP 403; Sodir was read in the browser", "retry": "browser"},
    ],
}


def main():
    write("census_confirmation.json", CENSUS)
    write("production.json", PRODUCTION)
    write("crude_core_band.json", CORE_BAND)
    write("lng.json", LNG)
    write("overland_splits.json", OVERLAND)
    write("failed_hunts.json", FAILED)
    print(f"\nband: floor {CORE_BAND['floor']['value_per_t']} / anchor "
          f"{CORE_BAND['equal_burden_anchor']['value_per_t']} / ceiling "
          f"{CORE_BAND['ceiling']['value_per_t']} $/t; burdens {BURDEN}")
    for n in ALSI_NODE:
        print(f"ALSI {n}: {alsi_node_mt(n)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
