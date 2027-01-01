"""build_world.py — emit data/world.json from sourced figures.

Run: python tools/build_world.py

WHY THIS IS A SCRIPT AND NOT HAND-TYPED JSON
Every number below sits next to the source it came from. That makes the
dataset regenerable, reviewable, and — most importantly — honest: the
provenance is not a claim in a separate document that can drift away from
the data, it is attached to the figure itself and copied into world.json.

PROVENANCE TIERS (the working agreement's hard rule, made mechanical)
Every quantity carries a `src` tag. Tags starting with a source id name
something actually retrieved on 2026-08-24 and listed in DATA_NOTES.md.
Two tags mean the number is NOT sourced:
    derived      — arithmetic on sourced figures (residuals, splits, unit
                   conversions). Traceable, but no source says this number.
    recollection — from model training, NOT verified this session. These are
                   flagged loudly in DATA_NOTES.md and must be checked before
                   anyone leans on them.
A figure is never allowed to look sourced when it is not.

BASELINE YEAR = 2025, AND WHY IT ISN'T 2026
The sources retrieved show a severe Persian Gulf disruption during 2026:
EIA STEO (Aug 2026) has Saudi crude falling 9.17 -> 6.73 million b/d between
1Q26 and 2Q26, Iraq 3.40 -> 1.52, Kuwait 2.07 -> 0.79, and OPEC unplanned
outages of 10.57 million b/d in 2Q26; Hormuz oil transit falls 21.6 (4Q25)
-> 4.9 (2Q26). Building the BASELINE from 2026 data would bake a shock into
the "normal" world and leave nothing to compare against. So the baseline is
calendar year 2025 — the last complete undisrupted year in the sources — and
the 2026 collapse becomes a validation SCENARIO at M3, where the model's
predicted rerouting can be checked against what the sources say actually
happened. That is a real backtest, not a toy.

UNITS: everything is million tonnes per year (Mt/yr).
A chokepoint is one physical ceiling shared by oil, LNG and grain, so the
three cannot stay in their native units (million b/d, Bcf/d, Mt/yr) — they
must meet in one. Tonnes is the honest common denominator for a ship.
Conversion factors are tagged `recollection`: they are standard industry
constants but were NOT retrieved this session.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "world.json")

# --------------------------------------------------------------------------
# SOURCES — every id here is a URL actually fetched on 2026-08-24.
# --------------------------------------------------------------------------
SOURCES = {
    # ---- M101 (Phase 22): the pipes, the Red Sea ending, the canal tolls --
    "iea_hormuz": {
        "title": "IEA - Strait of Hormuz (oil security and emergency "
                 "response)",
        "url": "https://www.iea.org/about/oil-security-and-emergency-response/Strait-of-hormuz",
        "published": "2026", "retrieved": "2026-12-28",
        "used_for": "context for the two Gulf bypass pipelines (M99 staging)",
    },
    "argus_yanbu_2026": {
        "title": "Argus Media - Yanbu gives Aramco limited option for "
                 "rerouting crude",
        "url": "https://www.argusmedia.com/en/news-and-insights/latest-market-news/2798868-yanbu-gives-aramco-limited-option-for-rerouting-crude",
        "published": "2026", "retrieved": "2026-12-28",
        "used_for": "the Saudi East-West line's usable ceiling: Yanbu's "
                    "nominal loading capacity of about 4.5 million b/d; and "
                    "Yanbu's 2025 crude exports of 0.76 million b/d, which "
                    "anchors nothing and is the scorecard for the toll",
    },
    "botas_crude": {
        "title": "BOTAS - crude oil pipelines (Iraq-Turkiye, "
                 "Baku-Tbilisi-Ceyhan), capacities and yearly volumes",
        "url": "https://botas.gov.tr/pages/crude-oil/359",
        "published": "data through 2025", "retrieved": "2026-12-28",
        "used_for": "Baku-Tbilisi-Ceyhan's 50 Mt/yr; the Iraq-Turkey line's "
                    "best year carried (2019, 194.08 million bbl)",
    },
    "eia_chokepoints": {
        "title": "EIA - World Oil Transit Chokepoints",
        "url": "https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints",
        "published": "2025", "retrieved": "2026-12-30",
        "used_for": "SUMED's capacity, 2.5 million b/d",
    },
    "egyptoilgas_sumed_2026": {
        "title": "Egypt Oil & Gas - From transit to storage and trade: "
                 "Egypt's evolving role in regional oil logistics",
        "url": "https://egyptoil-gas.com/reports/from-transit-to-storage-and-trade-egypt%CA%BCs-evolving-role-in-regional-oil-logistics",
        "published": "December 2026", "retrieved": "2026-12-30",
        "used_for": "pipe lengths: SUMED 320 km, Saudi East-West 1,200 km",
    },
    "tass_cpc_2025": {
        "title": "TASS - Caspian Pipeline Consortium 2025 volumes",
        "url": "https://tass.com/economy/2092233",
        "published": "2026", "retrieved": "2026-12-30",
        "used_for": "the CPC line's length, 1,511 km",
    },
    "kaztransoil_ar_2025": {
        "title": "KazTransOil - annual report 2025",
        "url": "https://kaztransoil.kz/en/to_shareholders_and_investors/annual_reports?doc=2786&sc=ART",
        "published": "2026", "retrieved": "2026-12-30",
        "used_for": "CPC's Kazakh-section capacity, 72.5 Mt/yr; "
                    "Atyrau-Samara's capacity, 17.5 Mt/yr",
    },
    "enerji_tr_maps": {
        "title": "Republic of Turkiye, Ministry of Energy and Natural "
                 "Resources - pipeline maps and facts",
        "url": "https://www.enerji.gov.tr/bilgi-merkezi-maps-en",
        "published": "2026", "retrieved": "2026-12-30",
        "used_for": "the Iraq-Turkey line's length, 986 km",
    },
    "ogme_bypass_2026": {
        "title": "Oil & Gas Middle East - Hormuz bypass pipelines",
        "url": "https://www.oilandgasmiddleeast.com/news/hormuz-bypass-pipelines",
        "published": "2026", "retrieved": "2026-12-30",
        "used_for": "the Goreh-Jask line's length, 'more than 1,000 km'",
    },
    "transmountain_2025": {
        "title": "Trans Mountain - 2025 sustainability report",
        "url": "https://docs.transmountain.com/Sustainability-Report/Trans-Mountain-2025-Sustainability-Report.pdf",
        "published": "2026", "retrieved": "2026-12-30",
        "used_for": "Westridge Marine Terminal: can export up to 630,000 "
                    "b/d; loaded 459,000 b/d in 2025",
    },
    "cer_nl_offshore_2026": {
        "title": "Canada Energy Regulator - market snapshot: "
                 "Newfoundland and Labrador offshore oil production",
        "url": "https://cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2026/market-snapshot-canada-newfoundland-labrador-offshore-oil-production-mature-fields-and-new-frontiers.html",
        "published": "2026", "retrieved": "2026-12-30",
        "used_for": "Canada's Atlantic crude outlet: about 240 thousand "
                    "b/d produced offshore in 2025, all of it leaving by "
                    "tanker",
    },
    "wiki_yanbu": {
        "title": "Wikipedia - Yanbu (coordinates)",
        "url": "https://en.wikipedia.org/wiki/Yanbu",
        "published": "read 2026-12-31", "retrieved": "2026-12-31",
        "used_for": "the position every Red Sea lane is measured from; "
                    "Yanbu is not in searoute's port list",
    },
    "sca_circular_7_2023": {
        "title": "Suez Canal Authority - transit dues rates schedules "
                 "applicable from 15 January 2024 (Circular 7/2023)",
        "url": "https://www.suezcanal.gov.eg/Arabic/Navigation/NavigationCirculars/Documents/english72023.pdf",
        "published": "2023-10-16", "retrieved": "2026-12-31",
        "used_for": "the Suez toll, SDR per Suez Canal net ton by band; the "
                    "arithmetic and the other inputs are in "
                    "data/m101_staging/tolls.json",
    },
    "acp_tariff_1010": {
        "title": "Panama Canal Authority - maritime tariff list, item 1010 "
                 "(tolls), effective 1 January 2025",
        "url": "https://pancanal.com/en/maritime-services/maritime-tariff",
        "published": "2025", "retrieved": "2026-12-31",
        "used_for": "the Panama toll: a fixed tariff per transit plus a "
                    "capacity tariff; arithmetic in "
                    "data/m101_staging/tolls.json",
    },
    # ---- M22 (Phase 5 sourcing pass), entering the dataset at M24 ----
    "eia_spr_monthly": {
        "title": "EIA petroleum data — U.S. Ending Stocks of Crude Oil in "
                 "the Strategic Petroleum Reserve, monthly (series "
                 "MCSSTUS1)",
        "url": "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx"
               "?n=PET&s=MCSSTUS1&f=M",
        "published": "data through December 2025",
        "retrieved": "2026-08-25",
        "used_for": "the US SPR opening stock (Dec 2025), and the 2022 "
                    "monthly drawdown curve that is M25's SCORECARD and "
                    "anchors nothing",
    },
    "eia_crude_stocks_monthly": {
        "title": "EIA petroleum data — U.S. Ending Stocks excluding SPR of "
                 "Crude Oil, monthly (series MCESTUS1)",
        "url": "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx"
               "?n=PET&s=MCESTUS1&f=M",
        "published": "data through December 2025",
        "retrieved": "2026-08-25",
        "used_for": "the US commercial crude store's opening level",
    },
    "doe_spr_ceser": {
        "title": "US Department of Energy, CESER — Strategic Petroleum "
                 "Reserve program page",
        "url": "https://www.energy.gov/ceser/strategic-petroleum-reserve",
        "published": "current",
        "retrieved": "2026-08-25",
        "used_for": "authorized SPR storage capacity, 714 million barrels — "
                    "the only store in this dataset whose tank size is "
                    "published",
    },
    "eia_tie_67504": {
        "title": "EIA Today in Energy — China, the United States, and Japan "
                 "hold most strategic oil inventories in 2025",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=67504",
        "published": "2026-04-20",
        "retrieved": "2026-08-25",
        "used_for": "world strategic and commercial crude inventories as of "
                    "December 2025 — China (EIA's own third-party estimate, "
                    "labelled), Japan, OECD Europe, South Korea, the Gulf, "
                    "India",
    },
    "meti_aperc_2025": {
        "title": "METI (Japan) — Japan's policy and initiatives (LNG "
                 "Market / Oil and Gas Stockpiling), Apr 2025 deck, 19 pp",
        "url": "https://aperc.or.jp/file/2025/7/3/"
               "1355-1405_JPN_OGSN_updates.pdf",
        "published": "2025-04",
        "retrieved": "2026-08-30",
        "used_for": "japan's statutory oil stockpiling obligation "
                    "(FY2024-FY2028 target: government stocks ~90-day "
                    "equivalent to import volume; private 70-day of "
                    "domestic demand; Oil Stockpiling Act 1975) — and "
                    "the sourced ABSENCE of any tank-level LNG mandate "
                    "(the SBL is procurement, ~70 kt/cargo)",
    },
    "argus_kogas_2021": {
        "title": "Argus Media — South Korea to raise natural gas "
                 "inventory requirements",
        "url": "https://www.argusmedia.com/en/news-and-insights/"
               "latest-market-news/2221146-south-korea-to-raise-natural-"
               "gas-inventory-requirements",
        "published": "2021",
        "retrieved": "2026-08-30",
        "used_for": "KOGAS's mandatory gas inventory: 9 days of demand "
                    "from October 2021 (up from 7), heel excluded — the "
                    "one sourced, subject-matched gas mandate this model "
                    "can carry",
    },
    "korea_papsa_40d": {
        "title": "Korea's refiners' stockpiling mandate — 40 days of "
                 "average domestic sales (PAPSA 2017 frame; KNOC Act 1979) "
                 "— via S&P Global / Korea Times / Seoul Economic Daily "
                 "coverage of the 2026-05-29 cut to 20 days",
        "url": "https://www.spglobal.com/energy/en/news-research/"
               "latest-news/crude-oil/052826-south-korea-eases-refiners-"
               "crude-stockpiling-mandate-under-iea-plan",
        "published": "2026-05-28",
        "retrieved": "2026-08-30 (search-result summaries; the IEA policy "
                     "pages 403'd — one tier below a direct retrieval, "
                     "and DATA_NOTES M50 says so)",
        "used_for": "korea's refiner stockholding obligation, 40 days of "
                    "sales in the 2025 baseline year (cut to 20 days "
                    "effective 2026-05-29 as part of the IEA action for "
                    "the 2026 event)",
    },
    "timesca_kz_rail_2026": {
        "title": "The Times of Central Asia — 'Transforming Kazakhstan's "
                 "Railways': Dostyk-Alashankou 'current capacity of 20 million "
                 "tons annually'; 'Together with Dostyk, the two stations "
                 "handle 28 million tons annually' (with Khorgos-Altynkol)",
        "url": "https://timesca.com/transforming-kazakhstans-railways-"
               "strategic-infrastructure-for-regional-and-global-"
               "connectivity/",
        "published": "Times of Central Asia feature",
        "retrieved": "2026-09-07",
        "used_for": "the caspian__china overland ceiling. TIER: a named "
                    "publication fetched and read directly; not an operator "
                    "or regulator (Kazakhstan Temir Zholy and railfreight.com "
                    "returned 403). Likely stale on the low side — later "
                    "reporting puts 2025 volume at ~32 Mt.",
    },
    "aztransit_rail_2026": {
        "title": "Azerbaijan Transport and Communications Council "
                 "(transit.gov.az) — Railways: Baku-Tbilisi-Kars 'the annual "
                 "freight capacity increased from 1 million to 5 million "
                 "tons' after the 2024 Georgian-section rebuild",
        "url": "https://transit.gov.az/en/transportation-systems/railways",
        "published": "government transport council page",
        "retrieved": "2026-09-08",
        "used_for": "the caspian__turkey overland ceiling. TIER: GOVERNMENT "
                    "PRIMARY SOURCE, fetched directly; corroborated by the "
                    "Kazakh ministry's press service via The Astana Times "
                    "(2026-06-03). Azerbaijan Railways' own BTK page "
                    "returned 403.",
    },
    "investingeorgia_2026": {
        "title": "Invest in Georgia (government investment agency) — "
                 "Infrastructure: 'Georgian railway currently has around 30 "
                 "mln t/year capacity'; Poti 'total throughput of the Port "
                 "is 18 million tons per year'",
        "url": "https://www.investingeorgia.org/georgia-at-a-glance/"
               "infrastructure/",
        "published": "government agency page",
        "retrieved": "2026-09-08",
        "used_for": "the rail half of the caspian__europe_med overland "
                    "ceiling. TIER: a government agency, fetched directly; "
                    "'around 30' is approximate. Georgian Railway's own site "
                    "carries no capacity figure; the UNESCAP deck and the "
                    "Logistics Cluster assessment (which puts the binding "
                    "Zestafoni-Khashuri section at 27 Mt) were unreachable.",
    },
    "azmoe_supsa_2026": {
        "title": "Ministry of Energy of the Republic of Azerbaijan — oil "
                 "transportation: Baku-Supsa (Western Route Export) pipeline "
                 "'150,000 barrels per day (20,000 tons/day)', 833 km, to "
                 "'the Supsa port on the Black Sea coast of Georgia', in "
                 "operation since April 1999; Baku-Novorossiysk '100,000 "
                 "barrels per day (13,500 tons/day)'",
        "url": "https://minenergy.gov.az/en/neft/baki-novorossiysk-neft-kemeri",
        "published": "ministry information page",
        "retrieved": "2026-09-08",
        "used_for": "the pipeline half of the caspian__europe_med overland "
                    "ceiling: 20,000 t/day x 365 = 7.3 Mt/yr. TIER: "
                    "GOVERNMENT PRIMARY SOURCE, fetched directly. Trade "
                    "press reports the line idle from spring 2022 until "
                    "SOCAR took it over in June 2026; physical capacity is "
                    "carried and the LP decides its use.",
    },
    "intermodalnews_rzd_2024": {
        "title": "IntermodalNews EU (2024-02-20) — 'Growing rail freight "
                 "traffic between China and Russia causes congestion at "
                 "border terminals': '43.9 million tonnes of freight were "
                 "transported by rail through border crossings on the "
                 "Sino-Russian border and through Mongolia' (2023); "
                 "Grodekovo-Suifenhe 7.5 Mt; Nizhneleninskoye-Tongjiang "
                 "3 Mt in its first year",
        "url": "https://intermodalnews.eu/2024/02/20/growing-rail-freight-"
               "traffic-between-china-and-russia-causes-congestion-at-"
               "border-terminals/",
        "published": "2024-02-20",
        "retrieved": "2026-09-08",
        "used_for": "the russia__china overland ceiling, basis "
                    "observed_peak. TIER: trade press fetched and read "
                    "directly, reporting RZD's own figures. Deliberately "
                    "NOT the 174 Mt 'on connections with China' RZD figure "
                    "(Interfax, also fetched), which includes rail to the "
                    "Pacific ports and is the Kozmino trap in a rail "
                    "costume. China Railway's Manzhouli page reset the "
                    "connection twice; the IRJ crossing-capacity article "
                    "returned 403.",
    },
    "tass_amur_2022": {
        "title": "TASS (2022-11-16) — 'Russia, China launch traffic on the "
                 "first-ever railway bridge across Amur River': 'The "
                 "maximum throughput of the bridge will be up to 20 million "
                 "tons of cargo per year'",
        "url": "https://tass.com/economy/1537747",
        "published": "2022-11-16",
        "retrieved": "2026-09-08",
        "used_for": "the CONSERVATISM note on the russia__china ceiling: "
                    "the Amur bridge alone is designed for 20 Mt/yr and "
                    "moved 3 Mt in 2023, so the corridor's capacity sits "
                    "well above its 2023 observed total. Corroborated by "
                    "railway-technology.com ('21Mt') and Interfax ('20 "
                    "million to 24 million tonnes in both directions'), "
                    "both fetched directly.",
    },
    "cer_crude_rail_2018": {
        "title": "Canada Energy Regulator, Market Snapshot (2018) — 'Major "
                 "crude oil rail loading terminals in the Western Canadian "
                 "Sedimentary Basin': 'The WCSB has approximately 1.2 "
                 "million barrels per day (MMb/d) of crude rail loading "
                 "capacity'",
        "url": "https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/"
               "market-snapshots/2018/market-snapshot-major-crude-oil-rail-"
               "loading-terminals-in-western-canadian-sedimentary-basin.html",
        "published": "2018",
        "retrieved": "2026-09-07",
        "used_for": "the crude half of the canada__united_states overland "
                    "ceiling: 1.2 MMb/d = 59.7544 Mt/yr, basis authority. "
                    "TIER: GOVERNMENT REGULATOR, fetched directly. Loading "
                    "capacity, not border-crossing capacity — the most "
                    "crude that could be put on rail at all. Actual "
                    "crude-by-rail exports were 77.2 Mb/d in 2025 (CER).",
    },
    "statcan_rail_2025": {
        "title": "Statistics Canada, The Daily (2026-02-24) — 'Railway "
                 "carloadings, December 2025': 'Canadian railways moved a "
                 "total of 376.6 million tonnes of freight during 2025'; "
                 "wheat 'reach 31.1 million tonnes in 2025'; 'other cereal "
                 "grains grew 23.4%, from 6.3 million tonnes in 2024 to 7.8 "
                 "million tonnes in 2025'; traffic received from US "
                 "connections 39.3 Mt",
        "url": "https://www150.statcan.gc.ca/n1/daily-quotidien/260224/"
               "dq260224c-eng.htm",
        "published": "2026-02-24",
        "retrieved": "2026-09-08",
        "used_for": "the grain half of the canada__united_states overland "
                    "ceiling: 31.1 + 7.8 = 38.9 Mt, basis observed_peak. "
                    "TIER: NATIONAL STATISTICAL AGENCY, fetched directly. "
                    "These are loadings to ALL destinations — most Canadian "
                    "grain rails to Canadian ports for export by sea — so "
                    "the figure bounds the US-bound share generously. No "
                    "outbound-to-US rail tonnage is published in the Daily; "
                    "the BTS transborder pages returned 403.",
    },
    "cer_pipelines_2026": {
        "title": "Canada Energy Regulator, Pipeline Profiles — Enbridge "
                 "Canadian Mainline ('The nameplate capacity from Gretna "
                 "(ex-Gretna) is 3.22 million barrels per day'), Keystone "
                 "('nameplate capacity pipeline is 591 thousand barrels "
                 "per day'), Express ('approximately 310 thousand barrels "
                 "per day', Hardisty to Casper, Wyoming), and the Trans "
                 "Mountain System ('nameplate capacity of approximately "
                 "890 thousand barrels per day', to Kamloops, Sumas and "
                 "Burnaby BC and the Westridge Marine Terminal)",
        "url": "https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/"
               "enbridge-canadian-mainline",
        "published": "CER pipeline profiles",
        "retrieved": "2026-09-07",
        "used_for": "the canada__united_states__pipe ceiling, replacing "
                    "the last recollection ceiling in the dataset. TIER: "
                    "a GOVERNMENT REGULATOR's own pipeline profiles, "
                    "fetched and read directly, one page per pipeline. "
                    "Trans Mountain is excluded because it runs to the BC "
                    "coast rather than into the US; its Puget Sound spur "
                    "does cross the border but the CER does not publish "
                    "that spur's capacity, so the ~240 Mb/d it is worth "
                    "is left out and the ceiling is conservative by ~6%.",
    },
    "azmoe_btc_2026": {
        "title": "Ministry of Energy of the Republic of Azerbaijan — "
                 "Baku-Tbilisi-Ceyhan oil pipeline: capacity 1.2 million "
                 "barrels per day, 1,768 km through three countries, in "
                 "operation since 13 July 2006, Caspian to the "
                 "Mediterranean",
        "url": "https://minenergy.gov.az/en/maariflendirici-melumat/"
               "baki-tbilisi-ceyhan-neft-kemeri",
        "published": "ministry information page",
        "retrieved": "2026-09-07",
        "used_for": "the caspian__turkey__pipe ceiling. TIER: a "
                    "GOVERNMENT PRIMARY SOURCE, fetched and read "
                    "directly — the best tier in the M58.5-M58.7 "
                    "pipeline sequence (bp's own BTC page returned 403). "
                    "It CONFIRMS the recollection rather than replacing "
                    "it: the value is unchanged at 1.2 million b/d and "
                    "only the provenance moves.",
    },
    "gem_druzhba_2026": {
        "title": "Global Energy Monitor — Druzhba Oil Pipeline: overall "
                 "1.2-1.4 million b/d; NORTHERN branch (Belarus, Poland, "
                 "Germany) 49.8 mtpa and SOUTHERN branch (Belarus, "
                 "Ukraine, Hungary, Slovakia, Czechia) 16.7 mtpa; status "
                 "Operating; operated in sections by Transneft, "
                 "Gomeltransneft Druzhba, UkrTransNafta, PERN, "
                 "Transpetrol, Mero and MOL",
        "url": "https://www.gem.wiki/Druzhba_Oil_Pipeline",
        "published": "GEM pipeline database entry",
        "retrieved": "2026-09-07",
        "used_for": "the russia__europe_nw__pipe and russia__ukraine__pipe "
                    "ceilings, both replacing recollections. TIER: a "
                    "documented secondary database, fetched and read "
                    "directly this session; the branch split is cited "
                    "there to an Izvestia article of October 2022. "
                    "Transneft's own pages were not retrieved. Same tier "
                    "and same caveat as gem_espo_2026.",
    },
    "gem_espo_2026": {
        "title": "Global Energy Monitor — Skovorodino-Mohe Oil pipeline: "
                 "capacity 30 mtpa, length 63 km, start year 2010, owner "
                 "Transneft, operator Transneft-Vostok, status Operating. "
                 "The companion ESPO page gives the trunk's phase I at 80 "
                 "mtpa and phase II at 50 mtpa, and the Chinese-side pair "
                 "as 15 mtpa (2011) + 15 mtpa (2018).",
        "url": "https://www.gem.wiki/Skovorodino-Mohe_Oil_pipeline",
        "published": "GEM pipeline database entry",
        "retrieved": "2026-09-07",
        "used_for": "the russia__china__pipe ceiling, replacing a "
                    "recollection that was the ESPO TRUNK's capacity "
                    "rather than the China spur's. TIER: a documented "
                    "secondary database, fetched and read directly this "
                    "session, citing energybase.ru and S&P Global "
                    "Commodity Insights for the capacity figure — not the "
                    "operator itself. Transneft's own pages were not "
                    "retrieved. Better than the search-summary tier that "
                    "kept this figure out of the dataset at M56, and "
                    "labelled for what it is.",
    },
    "eurostat_nrg_stk": {
        "title": "Eurostat — emergency and total oil stock levels by "
                 "member state (nrg_stk_oilm, nrg_stk_oem), December 2025, "
                 "thousand tonnes; and each member state's own calculated "
                 "minimum stock level for compliance",
        "url": "https://ec.europa.eu/eurostat/api/dissemination/"
               "statistics/1.0/data/nrg_stk_oilm",
        "published": "December 2025 reference month",
        "retrieved": "2026-09-06",
        "used_for": "the europe_nw and europe_med crude stores, both "
                    "layers. Pulled DIRECTLY from the dissemination API, "
                    "per member state — M50 had seen these figures only "
                    "through a search-result summary and recorded the "
                    "direct fetch as required before any re-curation. The "
                    "EU-27 total is sourced; the 60/40 split across the "
                    "two nodes is derived, the same allocation M24 used. "
                    "Sweden does not report at December 2025 and is "
                    "carried from November, stated rather than "
                    "interpolated.",
    },
    "eia_ieo_appm": {
        "title": "EIA International Energy Outlook, Appendix M — Regional "
                 "definitions: 'Region 4-OECD Europe: Austria, Belgium, "
                 "Czech Republic, Denmark, Estonia, Finland, France, "
                 "Germany, Greece, Hungary, Iceland, Ireland, Italy, "
                 "Luxembourg, Netherlands, Norway, Poland, Portugal, "
                 "Slovakia, Slovenia, Spain, Sweden, Switzerland, Turkey, "
                 "United Kingdom.'",
        "url": "https://www.eia.gov/outlooks/ieo/pdf/appm.pdf",
        "published": "International Energy Outlook, Appendix M",
        "retrieved": "2026-09-06",
        "used_for": "the M56 double-count finding: OECD Europe INCLUDES "
                    "the United Kingdom, Türkiye and Norway, which this "
                    "model carries as their own nodes. Retrieved as PDF "
                    "and read via pypdf. Corroborated by STEO Table 3a's "
                    "own footnote (d), on the very table the 13.43 Mb/d "
                    "figure comes from.",
    },
    "kaztransoil_2026": {
        "title": "KazTransOil JSC — 'Atasu-Alashankou trunk oil pipeline "
                 "marks 20 years': initial capacity 7 Mt/yr, actual "
                 "throughput capacity now 17.5 million tonnes of crude oil "
                 "per year, over 200 Mt cumulative since 2006",
        "url": "https://kaztransoil.kz/en/press_centre/news/"
               "6066-atasu-alashankou-trunk-oil-pipeline-marks-20-years",
        "published": "2026",
        "retrieved": "2026-09-06",
        "used_for": "the caspian__china__pipe ceiling, replacing a "
                    "recollection. The operator's own figure for what the "
                    "line actually does, as against the 20 Mt/yr design "
                    "aspiration quoted elsewhere.",
    },
    "isprl_2026": {
        "title": "India ISPRL strategic reserve capacity — 5.33 MMT "
                 "(Visakhapatnam 1.33 / Mangalore 1.5 / Padur 2.5), "
                 "holding ~3.37 MMT per a March 2026 parliament statement "
                 "— via Deccan Herald / Vision IAS coverage",
        "url": "https://visionias.in/current-affairs/news-today/"
               "2026-03-25/economy/indias-strategic-petroleum-reserves-"
               "sprs-about-two-thirds-full-union-minister",
        "published": "2026-03",
        "retrieved": "2026-08-30 (search-result summaries — one tier "
                     "below a direct retrieval, and DATA_NOTES M50 says "
                     "so)",
        "used_for": "the india crude store's sourced CAPACITY — "
                    "replacing M24's capacity=opening curation",
    },
    "okenergy_cushing": {
        "title": "Oklahoma Energy Today — Interest surges in Cushing's "
                 "long-term oil storage (trade press reprinting Reuters)",
        "url": "http://okenergytoday.com/2020/03/"
               "interest-grows-in-cushings-long-term-oil-storage/",
        "published": "2020-03-17",
        "retrieved": "2026-08-25",
        "used_for": "crude tank storage rates — the March 2020 Cushing "
                    "squeeze at ~50c/bbl-month, read backwards to ~25c in "
                    "normal times. The weakest sourced tier, and it says so.",
    },
    "farmdoc_2024": {
        "title": "farmdoc daily (University of Illinois) — Post-Harvest "
                 "Grain Marketing in a Low-Price Environment",
        "url": "https://farmdocdaily.illinois.edu/2024/09/"
               "post-harvest-grain-marketing-in-a-low-price-environment.html",
        "published": "2024-09-09",
        "retrieved": "2026-08-25",
        "used_for": "grain storage cost, 4 cents per bushel per month at "
                    "Corn Belt commercial elevators",
    },
    "eia_tie_56400": {
        "title": "EIA Today in Energy — Europe ended winter 2022-23 with "
                 "the most natural gas in storage on record",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=56400",
        "published": "2023-05-08",
        "retrieved": "2026-08-25",
        "used_for": "the LNG storage counterexample recorded in "
                    "LNG_STORAGE_NOTE — European UNDERGROUND gas storage, "
                    "~74 Mt LNG-equivalent, which this model deliberately "
                    "does not carry because its LNG is cargo",
    },
    "eia_steo_3d": {
        "title": "EIA Short-Term Energy Outlook, Table 3d: World Crude Oil "
                 "Production (million barrels per day)",
        "url": "https://www.eia.gov/outlooks/steo/tables/pdf/3dtab.pdf",
        "published": "August 2026 STEO; EIA completed modeling 2026-08-06",
        "retrieved": "2026-08-24",
        "used_for": "crude oil production, 2025 annual column",
    },
    "eia_steo_3a": {
        "title": "EIA Short-Term Energy Outlook, Table 3a: World Petroleum "
                 "and Other Liquid Fuels Production, Consumption, and "
                 "Inventories",
        "url": "https://www.eia.gov/outlooks/steo/tables/pdf/3atab.pdf",
        "published": "August 2026 STEO; EIA completed modeling 2026-08-06",
        "retrieved": "2026-08-24",
        "used_for": "petroleum consumption by region, 2025 annual column",
    },
    "eia_steo_chokepoints": {
        "title": "EIA Short-Term Energy Outlook — Energy Security / maritime "
                 "chokepoint transit volumes",
        "url": "https://www.eia.gov/outlooks/steo/report/energysecurity/article.php",
        "published": "2026-08-12",
        "retrieved": "2026-08-24",
        "used_for": "chokepoint oil transit volumes by quarter, 1Q25-2Q26",
    },
    "eia_hormuz": {
        "title": "EIA Today in Energy — Amid regional conflict, the Strait of "
                 "Hormuz remains critical oil chokepoint",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=65504",
        "published": "2025-06-16",
        "retrieved": "2026-08-24",
        "used_for": "Hormuz volumes and share, destination split, bypass "
                    "pipeline capacities",
    },
    "eia_lng_2025": {
        "title": "EIA Today in Energy — Global liquefied natural gas trade "
                 "volumes reached record high in 2025",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=67864",
        "published": "2026-07-14",
        "retrieved": "2026-08-24",
        "used_for": "global LNG trade total and exporter volumes, 2025",
    },
    "eia_lng_2024": {
        "title": "EIA Today in Energy — The United States remained the "
                 "world's largest liquefied natural gas exporter in 2024",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=64844",
        "published": "2025-03-27",
        "retrieved": "2026-08-24",
        "used_for": "LNG exporter and importer volumes, 2024 (used where "
                    "2025 country detail was not published)",
    },
    "usda_grain": {
        "title": "USDA Foreign Agricultural Service — Grain: World Markets "
                 "and Trade",
        "url": "https://apps.fas.usda.gov/psdonline/circulars/grain.pdf",
        "published": "August 2026",
        "retrieved": "2026-08-24",
        "used_for": "wheat and corn production, consumption, exports and "
                    "imports by country, MY 2026/27 (August forecast)",
    },
    "eia_bulk_dec2026": {
        "title": "US EIA bulk data files: International Energy Statistics "
                 "(crude oil including lease condensate, by country) and the "
                 "Short-Term Energy Outlook (spare capacity)",
        "url": "https://www.eia.gov/opendata/bulk/INTL.zip and "
               "https://www.eia.gov/opendata/bulk/STEO.zip",
        "published": "December 2026",
        "retrieved": "2026-12-27",
        "used_for": "2025 crude production and OPEC members' spare capacity. "
                    "The UAE's spare is from the EIA article at "
                    "https://www.eia.gov/todayinenergy/detail.php?id=67804 "
                    "(M97)",
    },
    "jodi_oil_2025": {
        "title": "JODI Oil World Database, primary products, 2025",
        "url": "https://www.jodidata.org/_resources/files/downloads/oil-data/"
               "annual-csv/primary/2025.csv",
        "published": "2026",
        "retrieved": "2026-12-27",
        "used_for": "crude taken in by refineries, by country, 2025 (M97)",
    },
    "opec_asb_2026": {
        "title": "OPEC Annual Statistical Bulletin 2026",
        "url": "https://publications.opec.org/ASSETS/assetdb/asb-2026.pdf",
        "published": "2026",
        "retrieved": "2026-12-27",
        "used_for": "refinery throughput where JODI has none, 2025 (M97)",
    },
    "nbs_china_2025": {
        "title": "National Bureau of Statistics of China, energy production "
                 "in December 2025",
        "url": "https://www.stats.gov.cn/english/PressRelease/202601/"
               "t20260120_1962355.html",
        "published": "2026-01-20",
        "retrieved": "2026-12-27",
        "used_for": "crude processed in China in 2025, 737.59 Mt (M97)",
    },
    "oq_2025": {
        "title": "OQ Refineries and Petroleum Industries, 2025 performance",
        "url": "https://oq.com/en/news-and-media/newsroom/20260120-oq-"
               "refineries-and-petroleum-industries-delivers-record-"
               "performance-in-2025",
        "published": "2026-01-20",
        "retrieved": "2026-12-27",
        "used_for": "crude refined in Oman in 2025, 93 million barrels; the "
                    "Duqm refinery is not in it and was not found (M97)",
    },
    "usda_psd_dec2026": {
        "title": "USDA Foreign Agricultural Service — PSD Online, grains and "
                 "pulses, all countries",
        "url": "https://apps.fas.usda.gov/psdonline/downloads/"
               "psd_grains_pulses_csv.zip",
        "published": "December 2026",
        "retrieved": "2026-12-27",
        "used_for": "wheat and corn production, use, trade and stocks for "
                    "every country, marketing year 2025/26 (M93)",
    },
    "m91_grain_stocks": {
        "title": "Within-year grain stocks from national statistics offices: "
                 "Statistics Canada, SAGIS, Kazakhstan, Rosstat, Ukraine, "
                 "MAGyP (Argentina), India's central pool",
        "url": "data/m91_staging/stocks.json (each publisher's address)",
        "published": "2025 to 2026",
        "retrieved": "2026-12-27",
        "used_for": "opening level and size of the seven silos added at M93",
    },
    "eia_ies": {
        "title": "EIA International Energy Statistics — crude oil including "
                 "lease condensate (production) and dry natural gas "
                 "(imports), by country",
        "url": "https://www.eia.gov/international/data/world",
        "published": "series read 2026-08-25; crude to 2025, gas to 2024",
        "retrieved": "2026-08-25",
        "used_for": "crude-only production for the UAE, Canada and Brazil, "
                    "retiring the total-liquids mismatch; and gas imports for "
                    "Japan, South Korea and India, which have no import "
                    "pipelines so their gas imports ARE their LNG imports. "
                    "The page is JavaScript-driven (which is what blocked M6) "
                    "and was read through its own unauthenticated JSON API, "
                    "/international/api/series_data/data, in a real browser. "
                    "This is the source eia_steo_3d's own footnote names for "
                    "its historical data.",
    },
    "jodi_conversion": {
        "title": "Conversion Factors (volume to mass and vice versa) — OPEC "
                 "Secretariat presentation to the Joint APEC/JODI Training "
                 "Workshop on Oil and Gas Statistics",
        "url": "https://www.jodidata.org/_resources/files/events/joint-apec-"
               "jodi-training-workshop-on-oil-and-gas-statistics/04.-"
               "conversion-factors-volume-to-mass-and-vice-versa.pdf",
        "published": "2019 (OPEC Secretariat)",
        "retrieved": "2026-08-25",
        "used_for": "the standard crude conversion of 7.33 barrels per metric "
                    "tonne, plus the grade spread (Brent 7.52, Dubai 7.20)",
    },
    "doe_rglng_uprate": {
        "title": "US DOE — RGLNG Entities Uprate Application (conversion "
                 "factor for LNG mass to gas volume)",
        "url": "https://www.energy.gov/sites/default/files/2025-12/RGLNG%20"
               "Entities%20DOE%20Uprate%20Application.pdf",
        "published": "December 2025",
        "retrieved": "2026-08-25",
        "used_for": "48.7 Bcf per million metric tons of natural gas, the "
                    "factor applied to LNG. NOT 51.75, which the same "
                    "document gives for DRY NATURAL GAS — see DATA_NOTES.",
    },
    "sca_2023": {
        "title": "Suez Canal Authority — Suez Canal Statistics for 2023 "
                 "Compared to 2022 (Annual Navigation Report)",
        "url": "https://www.suezcanal.gov.eg/English/Downloads/DownloadsDoc"
               "Library/Navigation%20Reports/Annual%20Reports%E2%80%8B%E2%80"
               "%8B%E2%80%8B/2023.pdf",
        "published": "for CY2023",
        "retrieved": "2026-08-24",
        "used_for": "Suez transits, NET tonnage and CARGO tonnage by year, "
                    "and the ship-type traffic split behind Suez's "
                    "modelled_share. NOTE: net tonnage is a VOLUME measure "
                    "and is never used as a mass.",
    },
    "acp_ops_2512": {
        "title": "Panama Canal Authority — Advisory to Shipping A-01-2026, "
                 "Monthly Canal Operations Summary, December 2025",
        "url": "https://pancanal.com/wp-content/uploads/2026/01/ADV-01-2026-"
               "Monthly-Canal-Operations-Summary-December-2025.pdf",
        "published": "2026-01-08",
        "retrieved": "2026-08-25",
        "used_for": "Panama's stated maximum sustainable transit capacity "
                    "(36-38 vessels/day) and December 2025 actual transits",
    },
    "pemp_passages": {
        "title": "Port Economics, Management and Policy (Notteboom, Pallis, "
                 "Rodrigue) — Capacity of Key Strategic Passages",
        "url": "https://porteconomicsmanagement.org/pemp/contents/part1/"
               "interoceanic-passages/capacity-key-strategic-passages/",
        "published": "2nd ed., 2026",
        "retrieved": "2026-08-25",
        "used_for": "transit-capacity statements for Panama/Suez/Malacca and "
                    "each passage's share of global maritime trade",
    },
    "eia_faq_709": {
        "title": "EIA FAQ — What countries are the top producers and "
                 "consumers of oil?",
        "url": "https://www.eia.gov/tools/faqs/faq.php?id=709&t=6",
        "published": "last updated 2024-04-11",
        "retrieved": "2026-08-24",
        "used_for": "country detail for producers/consumers the STEO tables "
                    "aggregate away. NOTE THE MEASURE MISMATCH — see below.",
    },
    # ---- M11/M12: the war-risk premium components (Phase 3) --------------
    "howden_hormuz": {
        "title": "Howden Re Business Intelligence — Strait of Hormuz: "
                 "(Re)insurance impact from recent events in the Middle "
                 "East (19-page PDF, text extracted with pypdf)",
        "url": "https://www.howdenre.com/sites/howdenre.howdenprod.com/"
               "files/2026-03/HowdenRe_Strait_of_Hormuz_report_"
               "March272026.pdf",
        "published": "2026-03-26",
        "retrieved": "2026-08-25",
        "used_for": "war-risk premium rates (% of vessel value, PER TRANSIT: "
                    "pre-conflict ~0.10-0.125%, March 2026 2-3%, Lloyd's CEO "
                    "~5% peak) and the tanker/LNG hull value range "
                    "USD 200-300m, average USD 250m",
    },
    "yahoo_pandi": {
        "title": "Yahoo Finance — Shipping Costs Surge as Insurers Drop War "
                 "Risk Protection in Gulf",
        "url": "https://finance.yahoo.com/news/shipping-costs-surge-"
               "insurers-drop-143000136.html",
        "published": "March 2026",
        "retrieved": "2026-08-25",
        "used_for": "the representative USD 100M VLCC hull value (stated "
                    "explicitly; the same figure is used as the worked "
                    "example by howden_hormuz and by Gulf News and Fairway "
                    "ETA pieces read at M11), and the P&I war-risk "
                    "cancellations of early March 2026",
    },
    "martool_kmx": {
        "title": "Martool — Kamsarmax Bulk Carrier: Size, Cargo, Rates and "
                 "BPI (commercial reference page)",
        "url": "https://martool.com/markets/vessels/bulk-carriers/kamsarmax",
        "published": "2024 figures",
        "retrieved": "2026-08-25",
        "used_for": "Panamax/Kamsarmax bulker values: newbuild USD 35-45M, "
                    "5-year-old USD 25-38M, DWT 80-90k",
    },
    "eia_tankers": {
        "title": "EIA Today in Energy — Oil tanker sizes range from general "
                 "purpose to ultra-large crude carriers on AFRA scale",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=17991",
        "published": "2014-09-16",
        "retrieved": "2026-08-25",
        "used_for": "VLCC cargo capacity of 1.9-2.2 million barrels of "
                    "crude per voyage",
    },
    "riviera_lng": {
        "title": "Riviera Maritime Media — LNG shipping by numbers",
        "url": "https://www.rivieramm.com/opinion/opinion/"
               "lng-shipping-by-numbers-36027",
        "published": "2015-08-21",
        "retrieved": "2026-08-25",
        "used_for": "a fully loaded ~170,000 m3 LNG carrier transports "
                    "about 72,000 tonnes of LNG (cargo physics; the 2015 "
                    "date is harmless for a tonnage figure)",
    },
    "usgc_vessels": {
        "title": "US Grains Council — Common Grain Vessel Sizes (1-page "
                 "PDF, text extracted with pypdf)",
        "url": "https://grains.org/mexico/wp-content/uploads/sites/7/"
               "2018/02/USGC-Grain-Vessels-12-13-17.pdf",
        "published": "2017-12-13",
        "retrieved": "2026-08-25",
        "used_for": "Panamax grain cargo of 60,000-69,000 metric tons of "
                    "corn/sorghum per shipment (2.4-2.7 million bushels)",
    },
    # ---- added by the M16/M18 Phase 4 sourcing pass (all retrieved and
    # read 2026-08-25; the full findings memo is DATA_NOTES.md M16) -------
    "eia_brent_annual": {
        "title": "EIA — Europe Brent Spot Price FOB, annual series "
                 "(dollars per barrel)",
        "url": "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx"
               "?n=PET&s=RBRTE&f=A",
        "published": "series through 2025",
        "retrieved": "2026-08-25",
        "used_for": "Brent 2025 annual average $69.14/bbl — the oil-parity "
                    "anchor for LNG tranche values",
    },
    "eia_faq_45": {
        "title": "EIA FAQ — converting natural gas prices between $/cf "
                 "and $/Btu (heat content of delivered natural gas)",
        "url": "https://www.eia.gov/tools/faqs/faq.php?id=45&t=8",
        "published": "2025 figure",
        "retrieved": "2026-08-25",
        "used_for": "1,037 Btu per cubic foot, US 2025 delivered average — "
                    "the Bcf-to-MMBtu step of the LNG unit chain",
    },
    "eia_calculators": {
        "title": "EIA Energy Explained — energy conversion calculators",
        "url": "https://www.eia.gov/energyexplained/units-and-calculators/"
               "energy-conversion-calculators.php",
        "published": "2026 estimates",
        "retrieved": "2026-08-25",
        "used_for": "1 barrel of crude oil = 5,689,000 Btu (2026 est.) — "
                    "the oil side of the parity arithmetic",
    },
    "eia_tie_61945": {
        "title": "EIA Today in Energy — Japan's energy policies aim to "
                 "reduce use of fossil fuels in electricity generation",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=61945",
        "published": "2024-05-02",
        "retrieved": "2026-08-25",
        "used_for": "Japan: 98% of gas arrives as LNG; power + industrial "
                    "sectors took 82% of gas in 2022; gas 34% of generation",
    },
    "eia_tie_10391": {
        "title": "EIA Today in Energy — Japan's fossil-fueled generation "
                 "remains high because of continuing nuclear plant outages",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=10391",
        "published": "2013-03-15",
        "retrieved": "2026-08-25",
        "used_for": "Japan's demonstrated switch is OIL-fired generation: "
                    "+105,000 b/d of crude and fuel oil burned for power "
                    "in 2012",
    },
    "eia_ngwu_0313": {
        "title": "EIA Natural Gas Weekly Update — In the News: Japan "
                 "(post-Fukushima LNG import prices)",
        "url": "https://www.eia.gov/naturalgas/weekly/archivenew_ngwu/"
               "2013/03_07/index.cfm",
        "published": "2013-03-07",
        "retrieved": "2026-08-25",
        "used_for": "Japan average LNG import price $10.92 (2010) -> "
                    "$14.78 (2011) -> $16.62/MMBtu (2012), volumes rising "
                    "throughout — the captive core's revealed floor",
    },
    "eia_tie_27652": {
        "title": "EIA Today in Energy — As Japan and South Korea import "
                 "less LNG, other Asian countries begin to import more",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=27652",
        "published": "2016-08-24",
        "retrieved": "2026-08-25",
        "used_for": "Korea's power sector swings to coal and nuclear on "
                    "price: gas burn -20% in early 2015 while coal +8%, "
                    "nuclear +3%",
    },
    "eia_tie_23132": {
        "title": "EIA Today in Energy — Natural gas prices in Asia mainly "
                 "linked to crude oil, but use of spot indexes increases",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=23132",
        "published": "2015-09-29",
        "retrieved": "2026-08-25",
        "used_for": "Asian LNG contract structure: long-term oil-indexed "
                    "base plus a spot-exposed margin (~30% of global LNG "
                    "traded spot/short-term by 2014)",
    },
    "eia_tie_57000": {
        "title": "EIA Today in Energy — Global liquefied natural gas trade "
                 "volumes set a new record in 2022",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=57000",
        "published": "2023-07-05",
        "retrieved": "2026-08-25",
        "used_for": "M20 SCORECARD ONLY (the circularity rule): EU-27+UK "
                    "LNG +73% (+6.3 Bcf/d) in 2022; India/Pakistan/"
                    "Bangladesh -18%; Japan resumed top-importer rank. "
                    "Also the qualitative characterisation of South Asian "
                    "buyers as spot-reliant.",
    },
    # ---- added by M19.5 (crude demand-side anchors, all retrieved and
    # read 2026-08-25) ---------------------------------------------------
    "eia_perf_profiles": {
        "title": "EIA — Performance Profiles of Major Energy Producers "
                 "2009, overview",
        "url": "https://www.eia.gov/finance/performanceprofiles/overview.php",
        "published": "2011-02-25",
        "retrieved": "2026-08-25",
        "used_for": "world oil demand fell 0.6% in 2008 and 1.7% in 2009 "
                    "(to 84.3 mmbd) — 'the only decreases in world demand "
                    "since 1983', after 24 consecutive years of increases",
    },
    "eia_tie_4550": {
        "title": "EIA Today in Energy — 2011 Brief: Brent crude oil "
                 "averages over $100 per barrel in 2011",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=4550",
        "published": "2012-01-12",
        "retrieved": "2026-08-25",
        "used_for": "2011: Brent averaged $111.26/bbl — the first $100+ "
                    "year — while GLOBAL DEMAND ROSE 1.2% (+1.1 million "
                    "b/d) and non-OECD demand grew ~4%: the revealed floor "
                    "under the crude core's willingness to pay",
    },
    "eia_tie_9530": {
        "title": "EIA Today in Energy — 2012 Brief: average 2012 crude "
                 "oil prices remain near 2011 levels",
        "url": "https://www.eia.gov/todayinenergy/detail.php?id=9530",
        "published": "2013-01-10",
        "retrieved": "2026-08-25",
        "used_for": "2012: Brent averaged $111.67/bbl — the sustained "
                    "$100+ regime continued (the annual series shows "
                    "$108.56 in 2013 too)",
    },
}

# THE MEASURE TRAP, recorded so nobody re-introduces it:
# eia_faq_709 reports TOTAL PETROLEUM AND OTHER LIQUIDS (US 21.91 in 2023),
# while eia_steo_3d reports CRUDE OIL ONLY (US 13.59 in 2025). They are not
# the same quantity and must never be added together or compared. Where a
# figure comes from the FAQ it is tagged `eia_faq_709:total_liquids` so the
# mismatch is visible in world.json itself, and the loader checks that no
# node mixes measures for one commodity.

# --------------------------------------------------------------------------
# UNIT CONVERSIONS — both verified against retrieved documents at M9.
# --------------------------------------------------------------------------
# CRUDE: 7.33 barrels per metric tonne. `jodi_conversion` prints the standard
# factor table verbatim (barrel 0.136 t; tonne 7.33 bbl; m3 6.289 bbl) and
# gives the grade spread around it: Brent 7.52, Dubai 7.20 barrels per tonne.
# M1 recalled 7.33 and the document says 7.33, so the VALUE does not move —
# only its label, from `recollection` to a source. The +-2% grade spread is a
# real uncertainty and Gulf crude sits nearer Dubai's 7.20; recorded in
# DATA_NOTES rather than hidden.
#   1 million b/d = 1e6 * 365 / 7.33 tonnes/yr = 49.8 Mt/yr
BBL_PER_TONNE_CRUDE = 7.33
MBD_TO_MTYR = 365.0 / BBL_PER_TONNE_CRUDE

# LNG: 48.7 Bcf of natural gas per million tonnes of LNG, and CHOOSING THIS
# NUMBER IS A MEASURE DECISION, not a lookup. `doe_rglng_uprate` states two
# factors and they are not interchangeable:
#   48.7  Bcf per million metric tons "of natural gas"  <- applied to LNG
#   51.75 Bcf per million metric tons "of DRY NATURAL GAS" <- DOE's standard
# A tonne of LNG carries heavier hydrocarbons than a tonne of dry gas, so it
# regasifies to LESS volume: 48.7 < 51.75. Every LNG figure in this dataset
# comes from EIA reporting LNG TRADE in Bcf/d, so the LNG factor is the one
# that matches. M1 used 48.0 from recollection; the sourced figure is 48.7,
# which moves every LNG quantity down by 1.44%.
# Worth knowing before anyone "corrects" this: the DOE document is an
# application asking DOE to apply 51.75 to LNG on heating-value grounds. It
# is a request, not settled practice, and adopting it would move every LNG
# figure by +6.3%. See DATA_NOTES.
BCF_PER_MT_LNG = 48.7
BCFD_TO_MTYR = 365.0 / BCF_PER_MT_LNG
# Grain is already million tonnes per marketing year; USDA thousand tonnes.
KT_TO_MT = 1.0 / 1000.0

CONVERSIONS_NOTE = {
    "mbd_to_mtyr": {
        "value": round(MBD_TO_MTYR, 4),
        "basis": f"365 days / {BBL_PER_TONNE_CRUDE} barrels per tonne, the "
                 "standard crude factor. Grade spread: Brent 7.52, Dubai "
                 "7.20 — Gulf crude sits nearer Dubai, so figures for Gulf "
                 "producers carry roughly +2% of unstated uncertainty.",
        "src": "jodi_conversion",
    },
    "bcfd_to_mtyr": {
        "value": round(BCFD_TO_MTYR, 4),
        "basis": f"365 days / {BCF_PER_MT_LNG} Bcf of natural gas per million "
                 "tonnes of LNG. NOT DOE's 51.75, which converts DRY NATURAL "
                 "GAS; the source data measures LNG trade.",
        "src": "doe_rglng_uprate",
    },
}

# --------------------------------------------------------------------------
# DEMAND TRANCHES (M18) — what a tonne is worth to the buyer who doesn't
# get it. The M14 diagnosis: a uniform shortage penalty rations bang-bang,
# because nothing distinguishes one buyer's willingness to pay from
# another's. These values give the LNG demand side its structure. THE
# CIRCULARITY RULE (Phase 4 kickoff, r2): both backtests — contested Hormuz
# 2026 and Europe-outbids-Asia 2022 — SCORE these numbers, so no value may
# be derived from either event. The anchors are Fukushima-era prices
# (2011-2012), oil-parity arithmetic on the 2025 Brent average, and
# structural facts; the one number no hunt could source is labelled
# recollection ON ITS FACE. Full argument per tranche: DATA_NOTES.md M18.
# --------------------------------------------------------------------------
# The unit chain, every constant sourced separately (the M9 units trap):
#   1 t LNG = 48,700 cf (doe_rglng_uprate 48.7 Bcf/Mt)
#           x 1,037 Btu/cf (eia_faq_45)   = 50.50 MMBtu/t
#   1 bbl crude = 5.689 MMBtu (eia_calculators)
MMBTU_PER_TONNE_LNG = BCF_PER_MT_LNG * 1.037          # 50.5019
MMBTU_PER_BBL_CRUDE = 5.689
BRENT_2025_USD_BBL = 69.14                            # eia_brent_annual

# The CAPTIVE core's value: OIL PARITY — the cost of doing what Japan
# demonstrably did in 2012 (burn crude and fuel oil for power,
# eia_tie_10391). Sanity anchor a decade before either scored event: Japan
# paid $16.62/MMBtu average through 2012 while RAISING volumes 11%
# (eia_ngwu_0313) — about 84% of that year's oil parity, i.e. captive
# buyers pay up to parity and then switch to oil at the margin.
LNG_CORE_VALUE = round(BRENT_2025_USD_BBL / MMBTU_PER_BBL_CRUDE
                       * MMBTU_PER_TONNE_LNG, 2)      # ~613.8 $/t

# The SWITCHABLE slice's value: the price at which a buyer with a cheaper
# alternative (coal-capable power, interruptible industry, spot-exposed
# South Asia) stops buying. NO retrievable independent document stated a
# gas-to-coal parity in $/MMBtu (hunted at M16 and again at M18), so this
# is the memo's fallback (iii): ~$6/MMBtu, the middle of the pre-2021
# Asian spot range whose sourced ENDS are the 2020 glut floor (~$2, from
# eia_ngwu_1021's ">20-fold below the 2021 records") and the oil-parity
# ceiling above. RECOLLECTION, labelled — the label is the finding.
LNG_SWITCH_VALUE = round(6.0 * MMBTU_PER_TONNE_LNG, 2)   # ~303.0 $/t

# M76/M77: THE BAND the recollection sits inside — the gas-to-coal switching
# range at the 2025 Newcastle coal price between the plant efficiencies the
# IEA's own convention compares (a 50% gas plant against coal at 35-42%,
# Gas Market Report Q3-2026 pp. 48-50), every input fetched, the arithmetic
# in data/m76_staging/switchable_band.json. DERIVED at both ends; neither is
# an observation of a buyer stopping. The human KEPT 303.01 at the M76 stop
# (2026-11-01): the value stays `recollection`, now bracketed, and the band
# rides on the leaf so the M76 sweep and its guard read it from data.
LNG_SWITCH_FLOOR = 262.61      # $5.200/MMBtu: gas 50% vs coal 42%
LNG_SWITCH_CEILING = 315.13    # $6.240/MMBtu: gas 50% vs coal 35%
LNG_SWITCH_BAND = {
    "floor": LNG_SWITCH_FLOOR,
    "floor_src": "derived:iea_coal_2025+iea_gmr_q3_2026+units",
    "ceiling": LNG_SWITCH_CEILING,
    "ceiling_src": "derived:iea_coal_2025+iea_gmr_q3_2026+units",
    "note": ("FLOOR 262.61 = $5.200/MMBtu x 50.50: Newcastle FOB 6 000 kcal/kg "
             "2025 average USD 104/t (iea_coal_2025 p.76) = $4.368/MMBtu of coal "
             "(23.811 MMBtu/t by the definitions of the units; the IEA's own "
             "'USD 104/t = USD 15/MWh' on p.81 reproduces it) x (50% gas / 42% "
             "coal) - the most efficient coal plant the IEA's range admits and "
             "Japan's regulatory threshold (iea_gmr_q3_2026 p.50). CEILING 315.13 "
             "= $6.240/MMBtu: the same coal x (50% / 35%), the least efficient "
             "coal plant (p.48). Both DERIVED from fetched inputs; the IEA "
             "convention applied to the Asian marker at zero carbon price (Japan "
             "and India have none comparable; China's CEA ~CNY 62 and Korea's KAU "
             "~KRW 9-13k, order USD 10/t, would lift the ends to 293.7-357.6 - a "
             "stated sensitivity, lseg_china_ets_2026 / ecobusiness_kets_2026). "
             "The carried 303.01 sits inside the band at an implied coal "
             "efficiency of 36.4%. M76's sweep (snapshots/switchable_sweep.json) "
             "read every headline across it."),
}

_PARITY_NOTE = (
    f"oil parity: Brent 2025 ${BRENT_2025_USD_BBL}/bbl (eia_brent_annual) "
    f"/ {MMBTU_PER_BBL_CRUDE} MMBtu/bbl (eia_calculators) x "
    f"{MMBTU_PER_TONNE_LNG:.2f} MMBtu/t LNG (doe_rglng_uprate x "
    "eia_faq_45). The cost of burning oil instead — the switch Japan "
    "demonstrably made in 2012 (eia_tie_10391) while paying $16.62/MMBtu "
    "~= 84% of parity for LNG (eia_ngwu_0313)."
)
_SWITCH_NOTE = (
    f"~$6/MMBtu x {MMBTU_PER_TONNE_LNG:.2f} MMBtu/t. The stop-price of a "
    "buyer with a cheaper alternative fuel. No gas-to-coal parity document "
    "was retrievable at M16/M18 (fallback iii) — $6 is the recalled middle "
    "of the pre-2021 Asian spot range; its sourced neighbours are the "
    "2020 glut floor ~$2 (eia_ngwu_1021) and oil parity above. M76 (2026-"
    "10-28) sourced the switching RANGE it stands for and found 303.01 "
    "INSIDE it (262.61-315.13, see `band`); the human kept the value at "
    "the M76 stop (2026-11-01). Still a recollection — now bracketed."
)


def tranche(label, share, share_src, share_note, value, value_src,
            value_note, band=None):
    rec = {"label": label,
           "share": q(share, share_src, share_note),
           "value": q(value, value_src, value_note)}
    if band is not None:
        # M70: the sourced interval the value was argued inside - on the
        # leaf, so the loader carries it and the sweep reads it from data.
        rec["band"] = dict(band)
    return rec


def lng_core_switch(core_share, share_src, share_note):
    """The two-tranche LNG structure every tranched buyer uses: a captive/
    contracted core at oil parity above a switchable slice at the
    alternative-fuel stop-price. Only the SPLIT differs per node, and it is
    argued per node."""
    return [
        tranche("captive core", core_share, share_src, share_note,
                LNG_CORE_VALUE, "derived", _PARITY_NOTE),
        tranche("switchable", round(1.0 - core_share, 4), share_src,
                "the residual of the captive core's share",
                LNG_SWITCH_VALUE, "recollection", _SWITCH_NOTE,
                band=LNG_SWITCH_BAND),
    ]


# --------------------------------------------------------------------------
# CRUDE DEMAND TRANCHES (M19.5, by the human's decision at the M19 stop) —
# so the ceiling contest under a binding strait is values-vs-values, never
# a sourced LNG value against an arbitrary penalty. ONE GLOBAL structure,
# because the anchors are world-level: the demand a doubling removes
# (eia_wp_elasticities, short-run -0.07) and the revealed floor under
# everything else (the world bought MORE crude through three years of
# $108-112/bbl, eia_tie_4550 / eia_tie_9530 / eia_brent_annual; the only
# demand declines since 1983 took a global financial crisis on top of
# $97/bbl, eia_perf_profiles). Anchors predate 2026 by a decade — the
# circularity rule holds.
# --------------------------------------------------------------------------
CRUDE_VALUE_PER_T = BRENT_2025_USD_BBL * BBL_PER_TONNE_CRUDE   # ~506.8 $/t

# The ELASTIC MARGIN: the slice of world crude demand that a doubling of
# delivered cost removes — share 0.07 straight from the sourced short-run
# elasticity; its representative stop-price is the MEAN of the band it
# leaves across (P0 to 2xP0 under the linear reading), 1.5 x P0.
CRUDE_MARGIN_SHARE = 0.07
CRUDE_MARGIN_VALUE = round(1.5 * CRUDE_VALUE_PER_T, 2)         # ~760.2 $/t

# The CORE: where it actually stops has NEVER been observed — the world
# has not sustained prices past ~$112/bbl — so the value is RECOLLECTION,
# kept at the old uniform penalty's 1,000/t, with the sourced bound that
# makes it honest: demand GREW at $815/t delivered (2011: $111.26/bbl x
# 7.33), so the core is at least that; and it deliberately equals the old
# SHORTAGE_PENALTY so untranched-vs-core comparisons change no regime.
CRUDE_CORE_VALUE = 1096.6     # M70: the equal-burden anchor (derived)
# M69/M70 — THE BAND the core value was argued inside, carried ON the leaf
# so the M71 sweep reads it from the data and never from a constant.
CRUDE_CORE_FLOOR = round(111.26 * 7.33, 1)          # 815.5 $/t, observed
CRUDE_CORE_CEILING = 1548.8                         # derived, 1980 burden
CRUDE_CORE_BAND = {
    "floor": CRUDE_CORE_FLOOR, "floor_src": "eia_tie_4550",
    "ceiling": CRUDE_CORE_CEILING,
    "ceiling_src": "derived:worldbank_gdp_2026+eia_ies_2026+eia_rac_imported"
                   "+eia_steo_3a+eia_brent_annual",
    "note": "FLOOR 815.5 = 2011 Brent $111.26 x 7.33 (eia_tie_4550, "
            "re-read at M69): the first $100+ year, during which world "
            "demand ROSE 1.2% and stayed above $108 through 2013 - the "
            "core did not stop here (OBSERVED). CEILING 1,548.8 = the "
            "1980 world oil burden, 6.80% of GDP (EIA IES consumption "
            "63.14 Mb/d x $33.89 imported RAC / World Bank GDP $11.48T), "
            "the most the world has ever spent on oil as a share of "
            "income, applied to 2025 consumption (STEO 3a, 104.40 Mb/d) "
            "and GDP ($118.35T): 211.3 $/bbl x 7.33 (DERIVED by "
            "precedent; 1980 was followed by the only demand fall before "
            "2008). Neither end is an observation of the core stopping; "
            "the band is the honest width, and M71 sweeps every published "
            "headline across it.",
}
_CRUDE_CORE_NOTE = (
    "where the crude core's willingness to pay actually ends has never "
    "been observed, so the value is the EQUAL-BURDEN ANCHOR, derived at "
    "M69 and chosen by the human at its stop (2026-10-21) over keeping "
    "the 1,000 placeholder and over the 815.5 floor: the 2011-13 "
    "regime's mean oil burden - 4.82% of world GDP, from EIA IES world "
    "consumption x Brent (eia_brent_annual) / World Bank GDP "
    "(worldbank_gdp_2026) - applied to 2025 consumption (eia_steo_3a, "
    "104.40 Mb/d) and 2025 GDP ($118.35T): 149.6 $/bbl x 7.33 bbl/t = "
    "1,096.6 $/t, the price at which today's world would spend what it "
    "demonstrably sustained for three years with demand still growing. "
    "Was 1,000 (recollection, the old uniform penalty) from M19.5 to "
    "M70. The band it sits inside rides on this leaf."
)
_CRUDE_MARGIN_NOTE = (
    f"1.5 x the 2025 delivered value of a tonne of crude "
    f"(${BRENT_2025_USD_BBL}/bbl x {BBL_PER_TONNE_CRUDE} bbl/t = "
    f"~${CRUDE_VALUE_PER_T:,.0f}/t): the mean stop-price of the slice "
    "that leaves between 1x and 2x under the sourced short-run elasticity "
    "of -0.07 (eia_wp_elasticities)."
)
_CRUDE_SHARE_NOTE = (
    "the short-run price elasticity of crude demand averages -0.07 "
    "(eia_wp_elasticities, crude-price level, Table 5): a doubling of "
    "delivered cost removes ~7% of demand. World-level evidence, so one "
    "global structure — no per-node split is claimed."
)

def crude_tranches():
    """Built lazily because `q` (the annotated-quantity helper) is defined
    further down the file, beside the other node helpers."""
    return [
        tranche("inelastic core", 1.0 - CRUDE_MARGIN_SHARE, "derived",
                "the residual of the elastic margin. " + _CRUDE_SHARE_NOTE,
                CRUDE_CORE_VALUE, "derived", _CRUDE_CORE_NOTE,
                band=CRUDE_CORE_BAND),
        tranche("elastic margin", CRUDE_MARGIN_SHARE, "derived",
                _CRUDE_SHARE_NOTE,
                CRUDE_MARGIN_VALUE, "derived", _CRUDE_MARGIN_NOTE),
    ]


# --------------------------------------------------------------------------
# WAR RISK (M12) — what a CONTESTED strait charges per tonne, by commodity
# --------------------------------------------------------------------------
# A contested chokepoint does not narrow; it frightens. The market prices
# that fear as an Additional War Risk Premium: a percentage of the VESSEL's
# hull value, charged PER TRANSIT of the listed area (howden_hormuz states
# the basis in its rate table). Per tonne of CARGO that works out to:
#
#     premium_per_tonne = rate x hull_value / cargo_per_transit
#
# and because an LNG carrier is worth ~2.5x a crude tanker while carrying
# ~3.8x less cargo, the per-tonne premium is wildly asymmetric across the
# three commodities. That asymmetry is the whole mechanism: at a binding
# strait the LP's allocation between commodities is a near-tie decided by
# per-mille freight differences (measured at M10), so a premium this size
# decides who sails. Nothing here is tuned to reproduce 2026 — the
# components are sourced, the arithmetic is below, and whether the LNG-first
# collapse EMERGES is exactly what the M14 backtest tests.
#
# SEVERITY 1.0 = 3% of hull value per transit, hull cover only — the
# human's choice (2026-08-25) from the sourced 2026 trajectory: midpoint of
# the 2Q26 indicative band (1-5%, fairway_wri via DATA_NOTES M11), top of
# howden_hormuz's March table (2-3%), bottom of July's 3-10% (Marsh, via
# The National). Hull-only is the sourced floor: howden_hormuz notes that
# insured CARGO can roughly double the bill, recorded as a sensitivity in
# DATA_NOTES rather than baked in. Scenarios scale severity linearly, and
# stacked contests ADD (two escalations compound, like two halvings of a
# capacity compound).
#
# UNITS: one model cost unit is treated as one US dollar per tonne,
# documented in DATA_NOTES M12 — the dataset's freight is COST_PER_1000KM =
# 1.0 per tonne per 1,000 km, and real seaborne crude freight runs about
# $1.0-1.5 per tonne per 1,000 km, so the identification is honest to
# within ~50%.
#
# What this number does NOT represent, so nobody over-reads it: Iran's
# permission-and-vetting regime, crews refusing to sail, and the period
# when P&I cover was unavailable at any price. See DATA_NOTES M11 (d).
WAR_RISK_RATE = 0.03            # of hull value, per transit, severity 1.0
WAR_RISK_HULL_USD = {           # representative vessel per commodity
    "crude_oil": 100e6,         # VLCC        (yahoo_pandi, triangulated)
    "lng":       250e6,         # LNG carrier (howden_hormuz avg of 200-300m)
    "grain":     35e6,          # Kamsarmax   (martool_kmx newbuild low end)
}
WAR_RISK_CARGO_T = {            # tonnes of cargo per transit
    "crude_oil": round(2.0e6 / BBL_PER_TONNE_CRUDE, 1),   # 2.0 M bbl VLCC
    "lng":       72_000.0,      # ~170,000 m3 carrier, fully loaded
    "grain":     65_000.0,      # Panamax, centre of USGC's 60-69 kt band
}

WAR_RISK = {
    "note": "What a CONTESTED chokepoint charges per tonne moved through "
            "it, per unit of scenario severity. Severity 1.0 is the 2Q26 "
            "Hormuz rate of 3% of hull value per transit, hull cover only; "
            "premium_per_tonne = rate x hull_value_usd / cargo_per_transit_t "
            "with one model cost unit read as one US dollar per tonne. The "
            "baseline is never contested; only a scenario's "
            "contest_chokepoint op activates these numbers.",
    "rate_of_hull_value": {
        "value": WAR_RISK_RATE,
        "src": "derived",
        "note": "AWRP as a fraction of hull value per transit at severity "
                "1.0. Chosen by the human (2026-08-25) from the sourced "
                "2026 trajectory: 2Q26 indicative band 1-5% with worked "
                "example at 2% (Fairway ETA, commercial blog), March 2-3% "
                "and Lloyd's-CEO ~5% peak (howden_hormuz), July 3-10% "
                "(Marsh via The National). 3% is the midpoint of the 2Q26 "
                "band, the top of March and the bottom of July. Hull cover "
                "only; cargo cover can roughly double it (howden_hormuz), "
                "kept as a DATA_NOTES sensitivity.",
    },
    "hull_value_usd": {
        "crude_oil": {
            "value": WAR_RISK_HULL_USD["crude_oil"],
            "src": "yahoo_pandi",
            "note": "USD 100M VLCC, stated explicitly; the same figure is "
                    "the worked example in howden_hormuz, Gulf News and "
                    "Fairway ETA pieces read at M11.",
        },
        "lng": {
            "value": WAR_RISK_HULL_USD["lng"],
            "src": "howden_hormuz",
            "note": "'average value of most tankers/LNG values are between "
                    "USD 200-300m'; the document's own arithmetic assumes "
                    "USD 250m. Cross-check: a ~170k m3 newbuild was "
                    "USD 200-210m in 2015 (riviera_lng).",
        },
        "grain": {
            "value": WAR_RISK_HULL_USD["grain"],
            "src": "martool_kmx",
            "note": "Kamsarmax newbuild USD 35-45M (2024), 5-year-old "
                    "USD 25-38M; 35 is the newbuild low end, a fair fleet "
                    "representative between the two bands.",
        },
    },
    "cargo_per_transit_t": {
        "crude_oil": {
            "value": WAR_RISK_CARGO_T["crude_oil"],
            "src": "derived",
            "note": f"2.0 million barrels (centre of eia_tankers' 1.9-2.2 "
                    f"M bbl VLCC range) / {BBL_PER_TONNE_CRUDE} bbl per "
                    "tonne (jodi_conversion).",
        },
        "lng": {
            "value": WAR_RISK_CARGO_T["lng"],
            "src": "riviera_lng",
            "note": "a fully loaded ~170,000 m3 carrier transports about "
                    "72,000 tonnes of LNG.",
        },
        "grain": {
            "value": WAR_RISK_CARGO_T["grain"],
            "src": "usgc_vessels",
            "note": "Panamax carries 60,000-69,000 t of corn/sorghum; 65 kt "
                    "is the centre of the band.",
        },
    },
    "premium_per_tonne": {
        c: {
            "value": round(WAR_RISK_RATE * WAR_RISK_HULL_USD[c]
                           / WAR_RISK_CARGO_T[c], 4),
            "src": "derived",
            "note": f"{WAR_RISK_RATE} x {WAR_RISK_HULL_USD[c]:,.0f} / "
                    f"{WAR_RISK_CARGO_T[c]:,.1f} t, in model cost units "
                    "read as US$ per tonne. Applied per transit of a "
                    "contested chokepoint, times the scenario's severity.",
        }
        for c in ("crude_oil", "lng", "grain")
    },
}


# --------------------------------------------------------------------------
# THE CRUDE DEMAND BASIS — reconciling two different measures
# --------------------------------------------------------------------------
# Production figures come from STEO Table 3d, which reports CRUDE OIL ONLY:
# 78.89 million b/d worldwide in 2025. Consumption figures come from Table
# 3a, which reports PETROLEUM AND OTHER LIQUID FUELS: 103.98 million b/d.
# Those are genuinely different quantities — the gap is natural gas liquids,
# biofuels, and refinery processing gain, none of which is crude and none of
# which travels the crude routes this model is about.
#
# Subtracting one from the other would manufacture a permanent 24% world
# shortage that has nothing to do with geography and would drown out every
# real scenario. So crude demand is put on the same basis as crude supply by
# scaling it by the ratio of the two SOURCED world totals. The number is
# derived, the inputs are sourced, and the reasoning is here rather than
# hidden in a fudge factor.
#
# M97: crude demand is no longer built this way. It is refinery intake, read
# in crude (oil_intake). The ratio survives for one job: putting the fuel use
# that a legal stock requirement counts on the crude measure (home_fuel_use).
WORLD_CRUDE_PRODUCTION_MBD = 78.89      # eia_steo_3d, 2025 annual
WORLD_LIQUIDS_CONSUMPTION_MBD = 103.98  # eia_steo_3a, 2025 annual
CRUDE_DEMAND_BASIS = WORLD_CRUDE_PRODUCTION_MBD / WORLD_LIQUIDS_CONSUMPTION_MBD


def q(value, src, note=None):
    """A quantity with its provenance welded on."""
    rec = {"value": round(float(value), 4), "src": src}
    if note:
        rec["note"] = note
    return rec


_IES_NOTE = ("EIA International Energy Statistics 2025, crude oil INCLUDING "
             "lease condensate, series INTL.57-1-{iso}-TBPD.A, read at M69 "
             "through the page's own JSON API in a real browser")


def oil(mbd, src, note=None):
    """Crude in million b/d -> Mt/yr, keeping the original figure visible."""
    rec = q(mbd * MBD_TO_MTYR, src, note)
    rec["original"] = {"value": round(float(mbd), 4), "unit": "million_bbl_per_day"}
    return rec


def oil_annual_mt(mt, src, note=None):
    """Crude already in Mt/yr, for a source that publishes annual tonnage.

    Pipeline operators state throughput that way, and converting it to
    barrels a day just to convert back would bury the source's own unit —
    which is how this project has walked into the measure trap seven times.
    """
    rec = q(mt, src, note)
    rec["original"] = {"value": round(float(mt), 4),
                       "unit": "million_tonnes_per_year"}
    return rec


def lng(bcfd, src, note=None):
    """LNG in Bcf/d -> Mt/yr, keeping the original figure visible."""
    rec = q(bcfd * BCFD_TO_MTYR, src, note)
    rec["original"] = {"value": round(float(bcfd), 4), "unit": "bcf_per_day"}
    return rec


def lng_annual_mt(mt, src, note=None):
    """LNG already in Mt/yr (GIIGNL publishes trade in tonnes) - the
    source's own unit, kept, as oil_annual_mt() keeps a pipeline's."""
    rec = q(mt, src, note)
    rec["original"] = {"value": round(float(mt), 4),
                       "unit": "million_tonnes_per_year"}
    return rec


def grain(kt, src, note=None):
    """Grain in thousand tonnes -> Mt/yr, keeping the original visible."""
    rec = q(kt * KT_TO_MT, src, note)
    rec["original"] = {"value": round(float(kt), 1), "unit": "thousand_tonnes"}
    return rec


# --------------------------------------------------------------------------
# M9.5 — THE LNG BALANCE, RECONCILED AGAINST A SOURCED GLOBAL TOTAL
# --------------------------------------------------------------------------
# M9 sourced LNG demand, left supply on recollection, and broke a global
# identity: world LNG supply came out BELOW world LNG demand, so the
# undisturbed baseline carried a shortage and every LNG price sat at the
# penalty. M9.5 fixes it, and the diagnosis was not what anyone expected.
#
# THE FIVE RECALLED PRODUCERS WERE ROUGHLY RIGHT. Checked one by one against
# EIA IES dry natural gas exports: west_africa 2.20 vs 2.24 measured, oman
# 1.40 vs 1.55, uae 0.80 vs 0.78. Sourcing them moves the world balance by
# less than 0.2 Bcf/d. The supply side was not the problem.
#
# THE ACTUAL ERROR WAS EUROPEAN DEMAND. eia_lng_2025 reports European LNG
# imports rising 29% (3.8 Bcf/d) in 2025, which pins the total at 16.9 Bcf/d
# (3.8 / 0.29 = 13.1 in 2024, plus 3.8). The dataset carried 20.0 across
# europe_nw, europe_med and the UK — 18% too high. M1's own note on
# europe_nw mentions the +29% but never anchored the total to it.
#
# AND southeast_asia's LNG PRODUCTION COUNTED MALAYSIA ALONE, while the node
# represents Malaysia, Brunei, Indonesia, Vietnam, the Philippines, Thailand
# and Singapore everywhere else in this file. Indonesia (2.00 Bcf/d) and
# Brunei (0.62) were simply missing.
#
# THE CHECK THAT MAKES THIS TRUSTWORTHY, and which the dataset never had
# before: global LNG trade is an IDENTITY — every tonne imported was
# exported — so both sides must reconcile to the sourced world total of
# 56.3 Bcf/d (eia_lng_2025) once the countries this 31-node model omits are
# added back. They do, within 0.5%:
#
#   exports:  53.17 modelled + 3.32 omitted = 56.49   vs 56.3
#   imports:  50.73 modelled + 5.87 omitted = 56.60   vs 56.3
#
#   omitted exporters: Trinidad 1.00, PNG 1.06, Mozambique 0.84, Peru 0.42
#   omitted importers: Taiwan 2.80, Pakistan 1.00, Kuwait 0.91,
#                      Bangladesh 0.67, Dominican Rep 0.25, Puerto Rico 0.24
#   (all EIA IES 2024 dry gas, all countries with no import/export pipeline)
#
# That reconciliation is the real product of this milestone. A balance that
# holds only because omissions cancel is luck, which is exactly how M9 broke;
# a balance that ties out against a sourced world total on BOTH sides is not.
#
# EIA IES publishes DRY NATURAL GAS, not LNG, so it is used only where
# pipeline trade is small next to LNG, and the note on each figure says which
# side of that line it sits on. Norway (12.19 Bcf/d of exports, almost all
# piped to Europe) and Algeria (4.73, Medgaz and Transmed) fail that test and
# keep their recalled LNG figures.

# Sourced European LNG imports, 2025: eia_lng_2025 reports +29% (3.8 Bcf/d),
# so 3.8/0.29 = 13.1 in 2024 and 16.9 in 2025. Split across the three
# European nodes in the proportions M1 chose, which are themselves derived —
# the TOTAL is what is now sourced, not the split. Türkiye is excluded:
# eia_lng_2024 says "Europe (including Türkiye)" when it means to include it,
# so plain "European countries" reads as excluding it.
# --------------------------------------------------------------------------
# M57 — THE DOUBLE COUNT, CORRECTED (the M56 finding)
#
# STEO Table 3a's "OECD Europe" consumption row is 13.43 Mb/d for 2025, and
# M1 handed 100% of it to europe_nw (60%) and europe_med (40%). But OECD
# Europe INCLUDES the United Kingdom, Türkiye and Norway, which this model
# carries as their own nodes with their own consumption — so those three
# were counted TWICE, overstating European crude demand by 105.8 Mt/yr.
#
# Two independent EIA documents say so, quoted verbatim in DATA_NOTES M56:
# the IEO's Appendix M regional definitions, and STEO 3a's OWN footnote (d)
# — the footnote on the very table this 13.43 comes from. The law's
# arithmetic agrees: corrected, the model's 2009/119 obligation falls to
# 89.20 Mt against the EU's own published minimum of 93.50, where the
# uncorrected figure was 1.23x it.
#
# The three modelled countries are subtracted. Switzerland, Iceland and
# Israel are NOT, because this model has no node for them and their demand
# still has to be served somewhere; that residual (~0.55 Mb/d) stays inside
# the two EU nodes and is stated rather than removed, since dropping it
# would delete real demand from the world rather than relocate it.
#
# THE DOUBLE COUNT IS CRUDE-ONLY. The LNG total is a separate sourced
# figure that gives the UK its own explicit slice, and europe_med's grain
# is the EU-27, which excludes all three. Checked, not assumed.
OECD_EUROPE_MBD = 13.43
OECD_EUROPE_MODELLED_APART = {"united_kingdom": 1.5, "turkey": 1.1,
                              "norway": 0.2}
EU_NODES_MBD = OECD_EUROPE_MBD - sum(OECD_EUROPE_MODELLED_APART.values())
EU_NW_SHARE = 0.60

_EU_CRUDE_NOTE = (
    "{pct:.0f}% of STEO OECD Europe's {oecd} Mb/d MINUS the "
    "{apart} Mb/d consumed by united_kingdom, turkey and norway, which "
    "are inside that aggregate (eia_ieo_appm and eia_steo_3a footnote d, "
    "both verbatim in DATA_NOTES M56) and are separate nodes here. M1 "
    "assigned the whole aggregate to the two EU nodes and counted those "
    "three twice; M57 corrects it. Switzerland, Iceland and Israel remain "
    "inside this figure — OECD Europe covers them and this model has no "
    "node for them.")


def eu_crude_mbd(node_id):
    """That EU node's share of OECD Europe after the double count is out."""
    share = EU_NW_SHARE if node_id == "europe_nw" else 1.0 - EU_NW_SHARE
    return EU_NODES_MBD * share


def eu_crude_note(node_id):
    share = EU_NW_SHARE if node_id == "europe_nw" else 1.0 - EU_NW_SHARE
    return _EU_CRUDE_NOTE.format(
        pct=share * 100, oecd=OECD_EUROPE_MBD,
        apart=sum(OECD_EUROPE_MODELLED_APART.values()))


EUROPE_LNG_TOTAL_BCFD = 16.9
_EU_SPLIT = {"europe_nw": 12.0, "europe_med": 6.0, "united_kingdom": 2.0}
_EU_SPLIT_TOTAL = sum(_EU_SPLIT.values())


def europe_lng(node_id):
    """That node's share of the sourced European total."""
    return EUROPE_LNG_TOTAL_BCFD * _EU_SPLIT[node_id] / _EU_SPLIT_TOTAL


_EU_LNG_NOTE = ("Share of Europe's sourced 2025 LNG imports of 16.9 Bcf/d "
                "(eia_lng_2025: +29%, or +3.8 Bcf/d, so 13.1 in 2024). The "
                "TOTAL is sourced; this node's {:.0f}% share of it is M1's "
                "split and stays derived. Was {} Bcf/d before M9.5, when the "
                "three European nodes summed to 20.0 and overshot the "
                "sourced total by 18%.")

# M84 (2026-12-26): EVERY LNG EXPORTER NOW COMES FROM ONE TABLE.
# GIIGNL Annual Report 2026, "Source of LNG imports in 2025" (PDF p.9,
# Source GIIGNL/Kpler), read from the PDF text this session. The hunt was
# for two figures (north_africa, norway); putting those two in alone left
# the export side 1.1% under GIIGNL's world total, because the other nine
# exporters (EIA, mixed years) were off in both directions and the two
# recollections had been covering the difference. The human chose to take
# all eleven from the one table, so the export side closes by construction:
#
#   modelled 398.1 + omitted 29.7 = 427.8  vs the table's TOTAL 427.9
#   (the 0.1 is the table's own rounding)
#
#   omitted exporters: Papua New Guinea 8.7, Trinidad & Tobago 6.7,
#   Mozambique 3.6, Peru 3.5, Equatorial Guinea 2.8, Cameroon 1.4,
#   Mauritania 1.2, Mexico 1.1, Congo 0.7
#
# The IMPORT side moved to the same table at M86 (see giignl_import below),
# which closes the disagreement between the two world totals that M84 logged.
# M86 (2026-12-26): LNG IMPORTS FROM THE SAME TABLE AS LNG EXPORTS.
# Nine nodes move from EIA figures of mixed years to the row totals of GIIGNL
# 2026's 2025 trade matrix (PDF p.11), read by position and checked by the
# table's own sums (tools/m86_matrix.py, data/m86_staging/giignl_matrix.json).
# Four nodes (turkey, mexico, brazil, argentina) were already on that table.
# Europe falls 12.4 Mt: the EIA "Europe" total the three nodes were split
# from included Tuerkiye, which is its own node. The M57 double count again.
# A node counts only the countries inside its own name; the importers left
# out (Taiwan 23.5, Bangladesh 7.0, Kuwait 6.8, Pakistan 6.7 and fourteen
# smaller) are listed in the staging file and held to the table's total by
# test_lng_imports_reconcile_to_the_giignl_table.
#
# M86.5 (2026-12-26): THE LEDGER IS CLOSED, AND THE SPARE IS SOURCED.
# M86's import figures left the modelled exporters 26 Mt of supply with no
# buyer: an accident of who the model leaves out (omitted buyers took 55.8 Mt,
# omitted sellers sold 29.7), and slack is what soaks up a shock. The human
# chose to fix the supply side. So both sides are now NETTED, cell by cell,
# from the same matrix (tools/m86_net.py -> data/m86_staging/giignl_net.json):
#
#   demand     = a node's imports - what it bought from exporters left out
#   production = what a node sold to modelled importers + its spare capacity
#
# and spare = CEILING - 2025 exports, one rule for every exporter: the best
# of 2024 and 2025 (observed_peak), or, where trains started in 2025, 2025
# exports plus those trains capped at the nominal capacity in service at the
# end of 2025 (nominal). Nominal capacity alone is NOT a ceiling: the plant
# list has Algeria at 25.3 MTPA against 9.4 exported, and the report blames
# feedgas. The figures are READ from the staged file, never typed here.
with open(os.path.join(ROOT, "data", "m86_staging", "giignl_net.json"),
          encoding="utf-8") as _fh:
    _GIIGNL_NET = json.load(_fh)

# M93: the grain ledger, netted from one USDA table (tools/m93_net.py).
with open(os.path.join(ROOT, "data", "m93_staging", "psd_net.json"),
          encoding="utf-8") as _fh:
    _PSD_NET = json.load(_fh)
# M97: the crude ledger, netted from the tables M95 staged (tools/m96_net.py).
# Demand is what refineries took in plus crude burned directly; capacity is
# what was pumped, less a share of what the left-out countries bought, plus
# the EIA's spare capacity.
with open(os.path.join(ROOT, "data", "m96_staging", "oil_net.json"),
          encoding="utf-8") as _fh:
    _OIL_NET = json.load(_fh)["chosen"]["nodes"]
with open(os.path.join(ROOT, "data", "m95_staging", "oil_tables.json"),
          encoding="utf-8") as _fh:
    _OIL_TABLES = json.load(_fh)["nodes"]
_OIL_READ_SRC = {"CHN": "nbs_china_2025", "OMN": "oq_2025"}

# what each figure read before M93: MY 2026/27, mixed scopes, eight recalled
_GRAIN_WAS = {
    "united_states": (448.404, 361.521),
    "canada": (51.5, 15.4),
    "mexico": (24.6, 59.3),
    "brazil": (139.0, 112.3),
    "argentina": (76.0, 17.7),
    "venezuela": (0.0, 2.0),
    "europe_nw": (0.0, 0.0),
    "europe_med": (184.692, 183.7),
    "norway": (0.0, 0.0),
    "united_kingdom": (12.0, 17.8),
    "ukraine": (57.2, 9.2),
    "russia": (105.7, 53.9),
    "caspian": (16.0, 3.0),
    "turkey": (22.5, 23.7),
    "saudi_arabia": (0.0, 8.8),
    "iraq": (0.0, 5.0),
    "iran": (16.0, 26.55),
    "kuwait": (0.0, 1.0),
    "uae": (0.0, 2.0),
    "qatar": (0.0, 0.8),
    "oman": (0.0, 1.0),
    "north_africa": (10.0, 66.575),
    "west_africa": (11.5, 18.2),
    "east_africa": (10.5, 5.4),
    "south_africa": (16.5, 14.7),
    "india": (173.0, 163.4),
    "china": (448.0, 472.0),
    "japan": (0.0, 21.05),
    "south_korea": (0.0, 16.2),
    "southeast_asia": (13.5, 49.9),
    "australia": (28.0, 8.0),
}


def psd_crop(node_id):
    """This node's grain crop in the modelled world: 2025/26 wheat + corn,
    less its share of what the left-out countries bought."""
    rec = _PSD_NET["nodes"].get(node_id)
    if rec is None:
        return grain(0, "derived", "EU totals held at europe_med")
    note = (f"wheat {rec['wheat_crop'] * 1000:,.0f} + corn "
            f"{rec['corn_crop'] * 1000:,.0f} (2025/26, "
            f"{', '.join(rec['countries'])})")
    if rec["leaves_the_model"]:
        note += (f", less {rec['leaves_the_model'] * 1000:,.0f} sold to "
                 f"countries this model leaves out, split among net exporters "
                 f"by their net exports (an assumption: tools/m93_net.py)")
    return grain(rec["production_mt"] * 1000, "usda_psd_dec2026",
                 note + f". Was {_GRAIN_WAS[node_id][0]:g} Mt before M93.")


def psd_use(node_id):
    """This node's grain use, 2025/26, less what it took from its own stock."""
    rec = _PSD_NET["nodes"].get(node_id)
    if rec is None:
        return grain(0, "derived")
    note = (f"domestic consumption {rec['use'] * 1000:,.0f} of wheat + corn "
            f"(2025/26, {', '.join(rec['countries'])})")
    if rec["from_own_stock"]:
        note += (f", less {rec['from_own_stock'] * 1000:,.0f} it met by "
                 f"drawing down its own stock")
    return grain(rec["demand_mt"] * 1000, "usda_psd_dec2026",
                 note + f". Was {_GRAIN_WAS[node_id][1]:g} Mt before M93.")


def oil_capacity(node_id):
    """What this node could pump for the modelled world in a year."""
    rec, table = _OIL_NET[node_id], _OIL_TABLES[node_id]
    note = (f"{rec['pumped']:.1f} Mt pumped in 2025, condensate included ("
            f"{', '.join(table['countries'])}; EIA barrels at "
            f"{BBL_PER_TONNE_CRUDE} to the tonne)")
    if rec["sold_to_omitted"]:
        note += (f", less {rec['sold_to_omitted']:.1f} sold to countries this "
                 f"model leaves out, split among net exporters by their net "
                 f"exports (an assumption: tools/m96_net.py)")
    if rec["spare_capacity"]:
        note += (f", plus {rec['spare_capacity']:.1f} of spare capacity "
                 f"(EIA, 2025 average)")
    return oil_annual_mt(rec["capacity"], "eia_bulk_dec2026",
                         note + f". Was {table['dataset']['capacity']:.1f} Mt "
                                f"before M97.")


def oil_intake(node_id):
    """What this node's refineries took in during 2025, plus crude burned
    directly. NOT the fuel it used: some of what it refines is exported."""
    table = _OIL_TABLES[node_id]
    names = {"jodi": "jodi_oil_2025", "opec": "opec_asb_2026"}
    parts, used = [], []
    for code, c in table["countries"].items():
        src = names.get(c["intake_src"]) or _OIL_READ_SRC.get(code)
        parts.append(f"{code} {c['intake']:.1f}" if src
                     else f"{code} not found, counted as 0")
        if src and src not in used:
            used.append(src)
    burned = table["burned_directly"]
    if not used and _OIL_NET[node_id]["demand"]:
        raise SystemExit(f"{node_id}: refinery intake with no source")
    return oil_annual_mt(
        _OIL_NET[node_id]["demand"],
        "derived" if not used else        # nothing found: a stated zero
        used[0] if len(used) == 1 else "derived:" + "+".join(sorted(used)),
        f"refinery intake 2025, Mt: {', '.join(parts)}"
        + (f"; plus {burned:.1f} burned directly" if burned else "")
        + f". Was {table['dataset']['demand']:.1f} Mt, fuel use scaled to "
          f"crude, before M97.")


def home_fuel_use(mbd, src, note=""):
    """M97: the annual fuel use a legal stock requirement counts, put on the
    crude measure by CRUDE_DEMAND_BASIS. Until M97 this WAS the node's crude
    demand; it is now only the base of the law."""
    return q(mbd * MBD_TO_MTYR * CRUDE_DEMAND_BASIS, "derived",
             (note + " | " if note else "")
             + f"{mbd:.4g} Mb/d of fuel used at home ({src}), scaled by "
               f"{CRUDE_DEMAND_BASIS:.4f} to the crude measure")


_GIIGNL_IMPORT_WAS = {'europe_nw': '76.00 Mt (derived)',
 'europe_med': '38.00 Mt (derived)',
 'united_kingdom': '12.67 Mt (derived)',
 'north_africa': '8.99 Mt (eia_lng_2025)',
 'india': '26.47 Mt (eia_ies)',
 'china': '63.71 Mt (derived)',
 'japan': '63.80 Mt (eia_ies)',
 'south_korea': '45.75 Mt (eia_ies)',
 'southeast_asia': '29.83 Mt (eia_ies)',
 'turkey': '12.0 Mt (giignl_2026, imports not netted)',
 'mexico': '0.4 Mt (giignl_2026, imports not netted)',
 'brazil': '1.9 Mt (giignl_2026, imports not netted)',
 'argentina': '1.0 Mt (giignl_2026, imports not netted)'}


def giignl_import(node_id):
    """That node's LNG demand in the modelled world: its countries' 2025
    imports less what they bought from exporters the model leaves out."""
    rec = _GIIGNL_NET["importers"][node_id]
    listed = " + ".join(f"{c} {v['imports_mt']}"
                        for c, v in rec["countries"].items())
    left_out = {}
    for v in rec["countries"].values():
        for c, mt in v["from_omitted_exporters"].items():
            left_out[c] = round(left_out.get(c, 0.0) + mt, 1)
    named = ", ".join(f"{c} {mt}" for c, mt in
                      sorted(left_out.items(), key=lambda kv: -kv[1]))
    return lng_annual_mt(
        rec["demand_mt"], "giignl_2026",
        f"{listed} = {rec['imports_mt']} Mt received in 2025, net of reloads "
        f"(giignl_2026, 'LNG Quantities received in 2025', PDF p.11, Source "
        f"GIIGNL/Kpler; world 427.9), LESS {rec['from_omitted_mt']} Mt bought "
        f"from exporters this model leaves out ({named}), netted at M86.5 so "
        f"the modelled world trades only with itself. Before M86: "
        f"{_GIIGNL_IMPORT_WAS[node_id]}.")


def giignl_production(node_id):
    """That node's LNG production CEILING in the modelled world: what it sold
    to modelled importers in 2025 plus its spare capacity."""
    rec = _GIIGNL_NET["exporters"][node_id]
    parts = []
    for c, v in rec["countries"].items():
        why = ("best of 2024 and 2025" if v["basis"] == "observed_peak" else
               f"2025 plus {v['trains_started_2025_mtpa']} MTPA of trains "
               f"started in 2025, capped at {v['in_service_end_2025_mtpa']} "
               f"MTPA in service")
        parts.append(f"{c} exported {v['exports_2025_mt']} Mt in 2025 "
                     f"({v['exports_2024_mt']} in 2024), ceiling "
                     f"{v['ceiling_mt']} [{v['basis']}: {why}]")
    return lng_annual_mt(
        rec["production_mt"], "giignl_2026",
        "; ".join(parts) + f". Sold to modelled importers "
        f"{rec['to_modelled_mt']} Mt + spare {rec['spare_mt']} = "
        f"{rec['production_mt']} Mt; the {rec['to_omitted_mt']} Mt sold to "
        f"importers this model leaves out is netted away (giignl_2026: "
        f"'Source of LNG imports in 2025' p.9, the trade matrix p.11, "
        f"'Liquefaction plants' pp.17-19; tools/m86_net.py). M84 carried "
        f"{rec['exports_2025_mt']} Mt, its 2025 exports to everyone.")


_GIIGNL_EXPORT_NOTE = ("{}: GIIGNL Annual Report 2026, 'Source of LNG imports "
                       "in 2025' (PDF p.9, Source GIIGNL/Kpler), 2025 exports "
                       "in MT, re-read from the PDF at M84. {}")
_LNG_EXPORT_NOTE = ("EIA IES dry natural gas exports, {} Bcf/d in 2024. {}")

# M9 retired the crude-vs-total-liquids mismatch for the only three nodes
# that carried it. Each note records the figure it replaced, so the size of
# the correction stays visible in the data rather than only in DATA_NOTES.
# M9's LNG import figures. EIA International Energy Statistics publishes
# DRY NATURAL GAS imports, not LNG imports — so this is only usable where a
# country's gas imports ARE its LNG imports, i.e. where it has no import
# pipeline. Japan and South Korea are the clean cases (Japan is an island;
# South Korea's only land border is closed). India has no operating import
# pipeline either — TAPI and IPI were never completed.
#
# CHINA IS THE EXCLUDED CASE, and the data itself shows why: China's 2024 dry
# gas imports were 6,307 Bcf/yr = 17.3 Bcf/d, against LNG imports near 10 —
# the balance is Central Asian and Russian pipeline gas. Using the gas series
# for China would have doubled its LNG demand. China's figure is derived from
# eia_lng_2025 instead; see below.
_LNG_IMPORT_NOTE = ("EIA International Energy Statistics dry natural gas "
                    "imports, {} Bcf in 2024 / 365. This country has no "
                    "operating gas import pipeline, so its gas imports are "
                    "its LNG imports.")

_CRUDE_NOTE = ("2025 crude oil including lease condensate. Replaces the 2023 "
               "TOTAL LIQUIDS figure of {} million b/d that M1 had to use "
               "because STEO 3d does not break this country out — the measure "
               "mismatch the loader used to warn about.")


# --------------------------------------------------------------------------
# NODES
# --------------------------------------------------------------------------
# Thirty country/region nodes. Granularity follows what the SOURCES support:
# where EIA reports a region (OECD Europe, Other Asia) rather than a country,
# the node is a region, and the split into countries is either sourced from
# eia_faq_709 or tagged `derived`. `xy` is a schematic map position in a
# 0-100 x 0-100 box (not a projection) — the map is a metro diagram, not a
# satellite view. Positions are eyeballed from a world map: `recollection`.
#
# Grain figures are wheat + corn combined (kickoff §2 aggregates them).
# M93: every figure comes from the netted 2025/26 ledger (psd_crop, psd_use).

_YANBU_NOTE = ("a pipe's end, not a country: nothing is produced or used "
               "here. The Red Sea refineries the line also feeds are inside "
               "saudi_arabia's own figures.")

NODES = [
    # ---- North America -----------------------------------------------
    dict(id="united_states", name="United States", xy=(22, 38),
         production=dict(crude_oil=oil_capacity("united_states"),
                         lng=giignl_production("united_states"),
                         grain=psd_crop("united_states")),
         consumption=dict(crude_oil=oil_intake("united_states"),
                          lng=lng(0.0, "derived", "net exporter; domestic gas "
                                  "is pipeline, not LNG"),
                          grain=psd_use("united_states"))),
    dict(id="canada", name="Canada", xy=(20, 26),
         production=dict(crude_oil=oil_capacity("canada"),
                         lng=giignl_production("canada"),
                         grain=psd_crop("canada")),
         consumption=dict(crude_oil=oil_intake("canada"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("canada"))),
    dict(id="mexico", name="Mexico", xy=(19, 47),
         production=dict(crude_oil=oil_capacity("mexico"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("mexico")),
         consumption=dict(crude_oil=oil_intake("mexico"),
                          lng=giignl_import("mexico"),
                          grain=psd_use("mexico"))),
    # ---- South America -----------------------------------------------
    dict(id="brazil", name="Brazil", xy=(33, 66),
         production=dict(crude_oil=oil_capacity("brazil"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("brazil")),
         consumption=dict(crude_oil=oil_intake("brazil"),
                          lng=giignl_import("brazil"),
                          grain=psd_use("brazil"))),
    dict(id="argentina", name="Argentina", xy=(30, 78),
         production=dict(crude_oil=oil_capacity("argentina"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("argentina")),
         consumption=dict(crude_oil=oil_intake("argentina"),
                          lng=giignl_import("argentina"),
                          grain=psd_use("argentina"))),
    dict(id="venezuela", name="Venezuela", xy=(29, 56),
         production=dict(crude_oil=oil_capacity("venezuela"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("venezuela")),
         consumption=dict(crude_oil=oil_intake("venezuela"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("venezuela"))),
    # ---- Europe -------------------------------------------------------
    dict(id="europe_nw", name="Europe (northwest)", xy=(46, 26),
         production=dict(crude_oil=oil_capacity("europe_nw"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("europe_nw")),
         consumption=dict(crude_oil=oil_intake("europe_nw"),
                          lng=giignl_import("europe_nw"),
                          grain=psd_use("europe_nw"))),
    dict(id="europe_med", name="Europe (Mediterranean)", xy=(47, 35),
         production=dict(crude_oil=oil_capacity("europe_med"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("europe_med")),
         consumption=dict(crude_oil=oil_intake("europe_med"),
                          lng=giignl_import("europe_med"),
                          grain=psd_use("europe_med"))),
    dict(id="norway", name="Norway", xy=(47, 17),
         production=dict(crude_oil=oil_capacity("norway"),
                         lng=giignl_production("norway"),
                         grain=psd_crop("norway")),
         consumption=dict(crude_oil=oil_intake("norway"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("norway"))),
    dict(id="united_kingdom", name="United Kingdom", xy=(43, 24),
         production=dict(crude_oil=oil_capacity("united_kingdom"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("united_kingdom")),
         consumption=dict(crude_oil=oil_intake("united_kingdom"),
                          lng=giignl_import("united_kingdom"),
                          grain=psd_use("united_kingdom"))),
    dict(id="ukraine", name="Ukraine", xy=(53, 27),
         production=dict(crude_oil=oil_capacity("ukraine"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("ukraine")),
         consumption=dict(crude_oil=oil_intake("ukraine"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("ukraine"))),
    dict(id="russia", name="Russia", xy=(63, 18),
         production=dict(crude_oil=oil_capacity("russia"),
                         lng=giignl_production("russia"),
                         grain=psd_crop("russia")),
         consumption=dict(crude_oil=oil_intake("russia"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("russia"))),
    dict(id="caspian", name="Caspian (Kazakhstan, Azerbaijan)", xy=(64, 30),
         production=dict(crude_oil=oil_capacity("caspian"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("caspian")),
         consumption=dict(crude_oil=oil_intake("caspian"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("caspian"))),
    dict(id="turkey", name="Turkiye", xy=(54, 34),
         production=dict(crude_oil=oil_capacity("turkey"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("turkey")),
         consumption=dict(crude_oil=oil_intake("turkey"),
                          lng=giignl_import("turkey"),
                          grain=psd_use("turkey"))),
    # ---- Middle East ---------------------------------------------------
    dict(id="saudi_arabia", name="Saudi Arabia", xy=(60, 45),
         production=dict(crude_oil=oil_capacity("saudi_arabia"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("saudi_arabia")),
         consumption=dict(crude_oil=oil_intake("saudi_arabia"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("saudi_arabia"))),
    dict(id="iraq", name="Iraq", xy=(59, 39),
         production=dict(crude_oil=oil_capacity("iraq"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("iraq")),
         consumption=dict(crude_oil=oil_intake("iraq"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("iraq"))),
    dict(id="iran", name="Iran", xy=(63, 40),
         production=dict(crude_oil=oil_capacity("iran"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("iran")),
         consumption=dict(crude_oil=oil_intake("iran"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("iran"))),
    dict(id="kuwait", name="Kuwait", xy=(60, 41),
         production=dict(crude_oil=oil_capacity("kuwait"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("kuwait")),
         consumption=dict(crude_oil=oil_intake("kuwait"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("kuwait"))),
    dict(id="uae", name="United Arab Emirates", xy=(63, 44),
         production=dict(crude_oil=oil_capacity("uae"),
                         lng=giignl_production("uae"),
                         grain=psd_crop("uae")),
         consumption=dict(crude_oil=oil_intake("uae"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("uae"))),
    dict(id="qatar", name="Qatar", xy=(62, 44),
         production=dict(crude_oil=oil_capacity("qatar"),
                         lng=giignl_production("qatar"),
                         grain=psd_crop("qatar")),
         consumption=dict(crude_oil=oil_intake("qatar"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("qatar"))),
    dict(id="oman", name="Oman", xy=(65, 46),
         production=dict(crude_oil=oil_capacity("oman"),
                         lng=giignl_production("oman"),
                         grain=psd_crop("oman")),
         consumption=dict(crude_oil=oil_intake("oman"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("oman"))),
    # M101: WHERE THE SAUDI EAST-WEST LINE REALLY ENDS. Not a country: a
    # place on the Red Sea that produces and uses nothing. It exists so
    # that oil leaving the pipe must still pass Bab-el-Mandeb to reach Asia
    # and Suez (or SUMED) to reach Europe. Until M101 the pipe ended at
    # oman, outside every strait, which made the bypass better than it is.
    dict(id="saudi_red_sea", name="Yanbu (Saudi Red Sea coast)", xy=(57, 44),
         production=dict(crude_oil=oil_annual_mt(0.0, "derived", _YANBU_NOTE),
                         lng=lng(0.0, "derived"),
                         grain=grain(0.0, "derived")),
         consumption=dict(crude_oil=oil_annual_mt(0.0, "derived", _YANBU_NOTE),
                          lng=lng(0.0, "derived"),
                          grain=grain(0.0, "derived"))),
    # ---- Africa --------------------------------------------------------
    dict(id="north_africa", name="North Africa (Algeria, Libya, Egypt)",
         xy=(48, 43),
         production=dict(crude_oil=oil_capacity("north_africa"),
                         lng=giignl_production("north_africa"),
                         grain=psd_crop("north_africa")),
         consumption=dict(crude_oil=oil_intake("north_africa"),
                          lng=giignl_import("north_africa"),
                          grain=psd_use("north_africa"))),
    dict(id="west_africa", name="West Africa (Nigeria, Angola, Gabon)",
         xy=(45, 55),
         production=dict(crude_oil=oil_capacity("west_africa"),
                         lng=giignl_production("west_africa"),
                         grain=psd_crop("west_africa")),
         consumption=dict(crude_oil=oil_intake("west_africa"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("west_africa"))),
    dict(id="east_africa", name="East Africa (Sudan, Ethiopia, Kenya)",
         xy=(55, 55),
         production=dict(crude_oil=oil_capacity("east_africa"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("east_africa")),
         consumption=dict(crude_oil=oil_intake("east_africa"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("east_africa"))),
    dict(id="south_africa", name="South Africa", xy=(51, 76),
         production=dict(crude_oil=oil_capacity("south_africa"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("south_africa")),
         consumption=dict(crude_oil=oil_intake("south_africa"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("south_africa"))),
    # ---- Asia ----------------------------------------------------------
    dict(id="india", name="India", xy=(69, 46),
         production=dict(crude_oil=oil_capacity("india"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("india")),
         consumption=dict(crude_oil=oil_intake("india"),
                          lng=giignl_import("india"),
                          grain=psd_use("india")),
         # M18: the most spot-exposed of the four tranched buyers — the
         # smallest contracted core, the largest switchable slice.
         tranches=dict(lng=lng_core_switch(
             0.3, "recollection",
             "South Asian buyers 'rely more on global LNG spot markets' "
             "(eia_tie_57000, used qualitatively; its 2022 numbers are M20 "
             "scorecard, never anchor). The 0.3 contracted core is "
             "recalled, and says so."))),
    dict(id="china", name="China", xy=(78, 38),
         production=dict(crude_oil=oil_capacity("china"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("china")),
         consumption=dict(crude_oil=oil_intake("china"),
                          lng=giignl_import("china"),
                          grain=psd_use("china")),
         # M18: a contracted oil-indexed base with real alternatives at the
         # margin — pipeline gas from Central Asia and Russia, and a coal
         # fleet policy explicitly prioritises.
         tranches=dict(lng=lng_core_switch(
             0.6, "recollection",
             "most Chinese LNG arrives on long-term oil-indexed contracts "
             "(the structure eia_tie_23132 documents for Asia); the margin "
             "is spot-exposed and backed by pipeline imports and coal. The "
             "0.6 split is recalled, and says so."))),
    dict(id="japan", name="Japan", xy=(88, 36),
         production=dict(crude_oil=oil_capacity("japan"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("japan")),
         consumption=dict(crude_oil=oil_intake("japan"),
                          lng=giignl_import("japan"),
                          grain=psd_use("japan")),
         # M18: the archetypal captive buyer — 98% of its gas arrives as
         # LNG, no import pipelines, and the demonstrated switch is
         # oil-fired generation. The largest core share of the four.
         tranches=dict(lng=lng_core_switch(
             0.8, "derived",
             "the power and industrial sectors took 82% of Japan's gas in "
             "2022 (eia_tie_61945), rounded to 0.8; city gas (residential/"
             "commercial, the other ~18%) is if anything MORE captive, so "
             "0.8 understates the core rather than inflating it"))),
    dict(id="south_korea", name="South Korea", xy=(85, 37),
         production=dict(crude_oil=oil_capacity("south_korea"),
                         lng=lng(0.0, "derived"),
                         grain=psd_crop("south_korea")),
         consumption=dict(crude_oil=oil_intake("south_korea"),
                          lng=giignl_import("south_korea"),
                          grain=psd_use("south_korea")),
         # M18: captive city gas and industry, but a power sector that
         # demonstrably swings to coal and nuclear on price — so a smaller
         # core than Japan's.
         tranches=dict(lng=lng_core_switch(
             0.6, "recollection",
             "no sourced split of Korean gas use was found (M16); the core "
             "is set BELOW Japan's 0.8 because Korea's power sector "
             "demonstrably dispatches away from gas on price — gas burn "
             "-20% in early 2015 while coal rose 8% and nuclear 3% "
             "(eia_tie_27652). The 0.6 itself is recalled, and says so."))),
    dict(id="southeast_asia", name="Southeast Asia", xy=(80, 53),
         production=dict(crude_oil=oil_capacity("southeast_asia"),
                         lng=giignl_production("southeast_asia"),
                         grain=psd_crop("southeast_asia")),
         consumption=dict(crude_oil=oil_intake("southeast_asia"),
                          lng=giignl_import("southeast_asia"),
                          grain=psd_use("southeast_asia"))),
    dict(id="australia", name="Australia", xy=(86, 72),
         production=dict(crude_oil=oil_capacity("australia"),
                         lng=giignl_production("australia"),
                         grain=psd_crop("australia")),
         consumption=dict(crude_oil=oil_intake("australia"),
                          lng=lng(0.0, "derived"),
                          grain=psd_use("australia"))),
]

# --------------------------------------------------------------------------
# M24 — WHAT THE WORLD HOLDS IN ITS TANKS
# --------------------------------------------------------------------------
# Every figure here comes from the M22 sourcing pass (DATA_NOTES.md), and
# every one of them is a LEVEL or a RATE, never a behaviour: what a tank
# holds and what holding it costs are inputs reality published; how much
# comes out and when is the solver's answer and the backtests' scorecard.
#
# THE HORIZON. The dataset gains `periods` — twelve months — and NOTHING
# ELSE CHANGES UNITS. Every production, demand and capacity figure below
# and above stays Mt/yr exactly as it was; dividing by twelve is the
# solver's job. That is what makes `periods: 1` reproduce the pre-clock
# world bit for bit, and it is why this milestone can add a clock without
# touching a single flow figure.
PERIODS = 12

# Bushels per tonne for corn: 2,204.62 lb/t / 56 lb per bushel. The bushel
# weight is a standard constant RECALLED, not retrieved — the M22 memo
# flagged it to be labelled the moment it entered the dataset, and this is
# that moment.
BU_PER_TONNE_CORN = 2204.62 / 56.0            # 39.37

# CARRYING COSTS — sourced as bands, and the baseline takes the
# NORMAL-TIMES end of each rather than the squeeze.
#
# Crude: `okenergy_cushing` reports Cushing rates "doubled over the past
# month" to as high as ~50 c/bbl-month in the March 2020 squeeze, with a
# real 540,000-bbl sublease at that price. Reading the doubling backwards
# gives ~25 c/bbl-month in normal times, and 2025 — this dataset's baseline
# year — is a normal year. Taking the squeeze figure instead would price
# every tank in the world at a crisis rate in the undisturbed baseline.
# The source is trade press reprinting Reuters, the weakest sourced tier,
# and it says so.
CRUDE_CARRY_USD_PER_BBL_MONTH = 0.25
CRUDE_CARRY_PER_T_YEAR = CRUDE_CARRY_USD_PER_BBL_MONTH * BBL_PER_TONNE_CRUDE * 12

# Grain: "four cents per bushel per month, which roughly approximates the
# current price charged to farmers by commercial elevators for storage in
# the Corn Belt" (`farmdoc_2024`, University of Illinois).
GRAIN_CARRY_USD_PER_BU_MONTH = 0.04
GRAIN_CARRY_PER_T_YEAR = GRAIN_CARRY_USD_PER_BU_MONTH * BU_PER_TONNE_CORN * 12

# NO LOSS RATE IS SOURCED FOR A TANK OR A SILO, so every store below carries
# zero, and that is a stated omission rather than a measurement. Crude in a
# steel tank does not meaningfully evaporate, so zero is close to right
# there; grain shrink in a silo is real (respiration, handling, spoilage)
# and is NOT modelled, which flatters grain storage slightly. The one loss
# rate M22 did find — LNG boil-off — is a `recollection`, and see the LNG
# note at the foot of this section for why no LNG store is written at all.
NO_LOSS = 0.0

_CARRY_CRUDE_NOTE = (
    f"${CRUDE_CARRY_USD_PER_BBL_MONTH}/bbl-month x "
    f"{BBL_PER_TONNE_CRUDE} bbl/t x 12 months = "
    f"${CRUDE_CARRY_PER_T_YEAR:.2f}/t-year. The rate is the normal-times "
    "reading of okenergy_cushing's March 2020 squeeze report (rates had "
    "'doubled' to ~50c, so ~25c before it); trade press reprinting "
    "Reuters, the weakest sourced tier."
)
_CARRY_GRAIN_NOTE = (
    f"${GRAIN_CARRY_USD_PER_BU_MONTH}/bushel-month (farmdoc_2024, Corn "
    f"Belt commercial elevators) x {BU_PER_TONNE_CORN:.2f} bushels/t "
    f"(2,204.62 lb / 56 lb per bushel — the bushel weight is a RECALLED "
    f"standard constant) x 12 months = ${GRAIN_CARRY_PER_T_YEAR:.2f}/t-year."
)
_LOSS_NOTE = (
    "No loss rate was sourced for a tank or a silo. Crude in steel does "
    "not meaningfully evaporate; grain shrink is real but unsourced and "
    "unmodelled, which flatters grain storage slightly. Stated, not "
    "measured."
)
# A store's capacity is only sourced where a source published one. Where
# only the LEVEL is known, the store gets NO ROOM ABOVE ITS OPENING LEVEL,
# and that is the conservative direction on purpose: a store that cannot
# build stock ahead of a shock understates the world's flexibility rather
# than overstating it, and this phase's headline claim is that stocks
# bridge. Inventing a tank size would put a thumb on that scale.
_CAP_AT_LEVEL_NOTE = (
    "No tank size was retrieved for this store, so its capacity is set to "
    "its opening level: the model may draw it down but never build it up. "
    "That understates flexibility rather than overstating it, which is the "
    "conservative direction for a phase claiming stocks bridge."
)


def mbbl_to_mt(mbbl):
    """Million barrels of crude -> million tonnes."""
    return mbbl / BBL_PER_TONNE_CRUDE


def crude_store(label, mbbl, src, note, cap_mbbl=None, cap_src=None,
                cap_note=None):
    """A crude store stated in the million barrels its source published,
    converted here so the original figure stays visible."""
    level = mbbl_to_mt(mbbl)
    cap = mbbl_to_mt(cap_mbbl) if cap_mbbl is not None else level
    initial = q(level, src, note)
    initial["original"] = {"value": round(float(mbbl), 3),
                           "unit": "million_barrels"}
    if cap_mbbl is None:
        capacity = q(cap, "derived", _CAP_AT_LEVEL_NOTE)
    else:
        capacity = q(cap, cap_src, cap_note)
        capacity["original"] = {"value": round(float(cap_mbbl), 3),
                                "unit": "million_barrels"}
    return {
        "label": label,
        "src": src,
        "capacity": capacity,
        "initial": initial,
        "carry_cost": q(CRUDE_CARRY_PER_T_YEAR, "derived", _CARRY_CRUDE_NOTE),
        "loss_rate": q(NO_LOSS, "derived", _LOSS_NOTE),
    }


def grain_store(label, mt, src, note):
    """A grain store. USDA publishes ending stocks in thousand tonnes and
    the M22 memo read them in Mt; no capacity was published, so a silo gets
    no room above what it holds."""
    return {
        "label": label,
        "src": src,
        "capacity": q(mt, "derived", _CAP_AT_LEVEL_NOTE),
        "initial": q(mt, src, note),
        "carry_cost": q(GRAIN_CARRY_PER_T_YEAR, "derived", _CARRY_GRAIN_NOTE),
        "loss_rate": q(NO_LOSS, "derived", _LOSS_NOTE),
    }


# The world's strategic and commercial crude inventories as of December
# 2025 — the baseline year — from one sourced table (`eia_tie_67504`,
# covering ~70% of global totals), with the US series read directly.
_EIA_67504 = ("eia_tie_67504", "EIA's December 2025 table of world "
              "strategic and commercial oil inventories")
_CHINA_LABEL = (
    "China does not report its inventories; this is EIA's own third-party "
    "estimate and keeps that label. Omitting the largest store on earth "
    "would be the worse error."
)

# OECD Europe's 179 million barrels is published as ONE regional figure,
# and the model has five nodes inside that region. It is split by their
# share of the region's crude demand — a derived allocation, stated here
# rather than hidden, and the shares are computed from the dataset's own
# consumption figures so they cannot drift from it.
OECD_EUROPE_NODES = ("europe_nw", "europe_med", "united_kingdom", "turkey",
                     "norway")
OECD_EUROPE_STOCK_MBBL = 179.0

# --------------------------------------------------------------------------
# M57 — EUROPE'S REAL STOCKS (Eurostat, December 2025, fetched directly)
#
# Pulled per member state from Eurostat's dissemination API and staged in
# data/m56_staging/europe.json; the reconciliation that chose between four
# candidate mappings is data/m56_staging/reconciliation.json, and the human
# chose (iii), crude oil equivalent, on 2026-09-06.
#
# The mapping mattered: the real EU IS compliant with its own law (it holds
# 107.7 Mt against a published minimum of 93.5), so a mapping that makes
# Europe read as NON-compliant has broken the measure somewhere. Two of the
# four did exactly that and were ruled out as wrong mappings rather than
# recorded as findings about Europe.
EU27_EMERGENCY_ALL_OIL_MT = 107.7380
EU27_EMERGENCY_CRUDE_MT = 43.7222
EU27_EMERGENCY_PRODUCTS_MT = EU27_EMERGENCY_ALL_OIL_MT - EU27_EMERGENCY_CRUDE_MT
EU27_TOTAL_STOCK_MT = 154.2411
EU27_COMMERCIAL_MT = EU27_TOTAL_STOCK_MT - EU27_EMERGENCY_ALL_OIL_MT
# Directive 2009/119 Annex III(a), verbatim: product stocks enter crude oil
# equivalent "by multiplying the quantities by a factor of 1,065".
ANNEX_III_FACTOR = 1.065
EU27_EMERGENCY_CRUDE_EQUIV_MT = (EU27_EMERGENCY_CRUDE_MT
                                 + EU27_EMERGENCY_PRODUCTS_MT
                                 * ANNEX_III_FACTOR)

# The three OECD Europe members this model carries as their own nodes,
# frozen at the M24 allocation. See the comment at their construction.
FROZEN_OECD_EUROPE_MBBL = {"united_kingdom": 16.543, "turkey": 12.132,
                           "norway": 2.206}


def eu_store(label, mt, src, note):
    """A European crude store stated in the TONNES its source published.

    Eurostat publishes thousand tonnes, so unlike crude_store() this keeps
    the original in tonnes rather than barrels. M24's rule is unchanged:
    with no published tank size, capacity is the opening level — the store
    may be drawn but never built up, which understates flexibility rather
    than overstating it.
    """
    return {
        "label": label,
        "src": src,
        "capacity": q(mt, "derived", _CAP_AT_LEVEL_NOTE),
        "initial": q(mt, src, note),
        "carry_cost": q(CRUDE_CARRY_PER_T_YEAR, "derived", _CARRY_CRUDE_NOTE),
        "loss_rate": q(NO_LOSS, "derived", _LOSS_NOTE),
    }


def _oecd_europe_split():
    """{node id: million barrels}, by share of the region's crude demand."""
    demand = {}
    for n in NODES:
        if n["id"] in OECD_EUROPE_NODES:
            demand[n["id"]] = n["consumption"]["crude_oil"]["value"]
    total = sum(demand.values())
    return {nid: OECD_EUROPE_STOCK_MBBL * v / total
            for nid, v in demand.items()}, demand, total


def _crude_stores():
    out = {}
    out["united_states"] = [
        crude_store("spr", 413.464, "eia_spr_monthly",
                    "US Strategic Petroleum Reserve, December 2025 ending "
                    "stocks (series MCSSTUS1, crude only). Cross-checked "
                    "against eia_tie_67504's independent '413 million "
                    "barrels'.",
                    cap_mbbl=714.0, cap_src="doe_spr_ceser",
                    cap_note="authorized SPR storage capacity, the only "
                             "store in this dataset whose tank size is "
                             "published"),
        crude_store("commercial", 411.237, "eia_crude_stocks_monthly",
                    "US commercial crude stocks excluding the SPR, December "
                    "2025 (series MCESTUS1, crude only) — almost exactly "
                    "the size of the SPR beside it."),
    ]
    out["china"] = [
        crude_store("strategic", 360.0, _EIA_67504[0],
                    "Chinese government reserves, ~360 million barrels. "
                    + _CHINA_LABEL),
        crude_store("commercial", 1000.0, _EIA_67504[0],
                    "Chinese commercial inventories, ~1.0 billion barrels. "
                    + _CHINA_LABEL),
    ]
    out["japan"] = [crude_store(
        "strategic", 263.0, _EIA_67504[0],
        "Japanese government reserves, December 2025")]
    # M53: the statutory obligation, verbatim from METI's own deck. The
    # level the loader computes (90 x 116.0/365 = 28.60 Mt) sits BELOW
    # this store's curated floor (its 35.88 opening), so in the baseline
    # the mandate is IDLE inside the max — the store already respects
    # its law — and the obligation is documentation with teeth only
    # under releases. Honest, and exactly reduction (ii) of M51.
    out["japan"][0]["obligation"] = {
        "kind": "days_of_cover", "days": 90, "basis": "net_imports",
        "src": "meti_aperc_2025",
        "note": "FY2024-FY2028 target, quoted verbatim: government "
                "stocks 'about a 90-day equivalent to import volume, "
                "including one-half of joint storage' (Oil Stockpiling "
                "Act 1975; days by IEA methodology; japan produces ~no "
                "crude so imports == net imports). The PRIVATE 70-day "
                "obligation is also statutory but this model carries "
                "one japan crude store — the government layer — so "
                "only the government target lands here.",
        "home_use": home_fuel_use(3.07, "eia_steo_3a"),
    }
    out["south_korea"] = [crude_store(
        "strategic", 79.0, _EIA_67504[0],
        "South Korean reserves, December 2025")]
    # M53: the refiners' mandate, with its two caveats ON ITS FACE:
    # (1) SUBJECT — the 40 days binds REFINERS' stocks and this model's
    # single korea store is the KNOC/strategic layer, so one store
    # stands for both layers (the M24 Europe conflation, accepted at
    # the M50.5 stop); (2) TIER — the figure is from search summaries
    # over 403'd pages. Level 96.3 x 40/365 = 10.55 vs the 10.78
    # curated floor: idle in the baseline by 2%, like japan's.
    out["south_korea"][0]["obligation"] = {
        "kind": "days_of_cover", "days": 40, "basis": "consumption",
        "src": "korea_papsa_40d",
        "note": "refiners obliged to hold 40 days of average domestic "
                "sales (2025 baseline year; CUT to 20 days effective "
                "2026-05-29 as part of the IEA collective action for "
                "the 2026 event this model backtests).",
        "home_use": home_fuel_use(2.55, "eia_faq_709:total_liquids",
                                  "2022 figure"),
    }
    out["india"] = [crude_store(
        "strategic", 21.4, _EIA_67504[0],
        "Indian strategic reserves, March 2025 — the latest figure in the "
        "table, nine months off the December basis the rest of these share")]
    # M53: the ONE capacity the M50 hunt landed — ISPRL's built size,
    # replacing M24's capacity=opening curation for this store. Stated
    # in the source's own unit (MMT) directly; the opening level keeps
    # its eia_tie_67504 basis untouched.
    out["india"][0]["capacity"] = q(
        5.33, "isprl_2026",
        "ISPRL built capacity: Visakhapatnam 1.33 + Mangalore 1.5 + "
        "Padur 2.5 = 5.33 MMT. India carries NO days obligation (an IEA "
        "association country, not bound by the 90-day rule) — this is "
        "a tank size, not a mandate.")
    out["saudi_arabia"] = [crude_store(
        "on_land", 82.0, _EIA_67504[0],
        "Saudi on-land crude stocks, December 2025. A store at a PRODUCER "
        "is export inventory rather than consumer cover, and the model "
        "treats it the same way: barrels that can be released, under the "
        "same floor rule as everyone else's.")]
    out["uae"] = [crude_store(
        "on_land", 34.0, _EIA_67504[0],
        "UAE on-land crude stocks, December 2025")]
    out["iran"] = [crude_store(
        "on_land", 71.0, _EIA_67504[0],
        "Iranian crude stocks, December 2025")]

    # ---- M57: Europe's two layers, from Eurostat ---------------------
    # M24 gave every European node a slice of EIA's 179 Mbbl for OECD
    # Europe, which is the GOVERNMENT-AGENCY layer and all that table
    # publishes. Eurostat publishes the layer the Directive actually
    # governs — agency stock PLUS industry's obligated share — and it is
    # 4.4x larger. That gap IS the M24 "Europe holds only its strategic
    # layer" caveat, and this closes it for the two EU nodes.
    for nid in ("europe_nw", "europe_med"):
        share = EU_NW_SHARE if nid == "europe_nw" else 1.0 - EU_NW_SHARE
        emergency = eu_store(
            "emergency", EU27_EMERGENCY_CRUDE_EQUIV_MT * share,
            "eurostat_nrg_stk",
            f"{share:.0%} of the EU-27's emergency oil stocks at December "
            f"2025 — the dataset's own baseline month — pulled per member "
            f"state from Eurostat's dissemination API and converted to the "
            f"Directive's own unit: crude {EU27_EMERGENCY_CRUDE_MT:.1f} Mt "
            f"plus products {EU27_EMERGENCY_PRODUCTS_MT:.1f} Mt x "
            f"{ANNEX_III_FACTOR}, the factor Annex III(a) states verbatim. "
            f"The EU-27 total is sourced; the {EU_NW_SHARE:.0%}/"
            f"{1 - EU_NW_SHARE:.0%} split across the two nodes is derived, "
            "the same allocation M24 used. Sweden does not report at "
            "December and is carried from November 2025.")
        emergency["obligation"] = {
            "kind": "days_of_cover", "days": 90, "basis": "net_imports",
            "src": "eurlex_2009_119",
            "note": "Directive 2009/119/EC Art. 3(1), verbatim: 'at the "
                    "very least, 90 days of average daily net imports or "
                    "61 days of average daily inland consumption, "
                    "whichever of the two quantities is greater'. NET "
                    "IMPORTS is the greater leg for both EU nodes on this "
                    "dataset's figures (57.24 vs 40.27 at europe_nw, "
                    "37.40 vs 26.85 at europe_med) and a curation test "
                    "pins that it stays so. The subject is the EMERGENCY "
                    "layer, which is what this store holds; the "
                    "commercial layer beside it carries no obligation.",
            "home_use": home_fuel_use(eu_crude_mbd(nid), "eia_steo_3a",
                                      eu_crude_note(nid)),
        }
        out.setdefault(nid, []).append(emergency)
        out[nid].append(eu_store(
            "commercial", EU27_COMMERCIAL_MT * share, "eurostat_nrg_stk",
            f"{share:.0%} of the EU-27's COMMERCIAL stocks at December "
            f"2025 ({EU27_COMMERCIAL_MT:.1f} Mt = total reported stock "
            f"{EU27_TOTAL_STOCK_MT:.1f} less the emergency layer). A "
            "second layer, as the US and China have had since M24, and it "
            "carries no obligation: the Directive governs emergency stock."))

    # ---- the three OECD Europe nodes that are NOT in the EU -----------
    # FROZEN at their M24 values, deliberately. They came from the same
    # 179 Mbbl allocation the two EU nodes have just left, so recomputing
    # that split would hand them a bigger share of a pool whose EU portion
    # is now sourced separately — a silent move with no source behind it.
    # They stay on the government-agency subject while the EU nodes move
    # to the emergency-layer subject, and that inconsistency is stated
    # rather than hidden. Their own obligations are NOT carried: the UK
    # left the Directive at Brexit and Türkiye is IEA-bound, and both
    # rules reached M56 only at search-summary tier because iea.org
    # refused every fetch. Norway is a net exporter and owes nothing.
    for nid, mbbl in FROZEN_OECD_EUROPE_MBBL.items():
        out.setdefault(nid, []).append(crude_store(
            "strategic", mbbl, _EIA_67504[0],
            f"share of OECD Europe's {OECD_EUROPE_STOCK_MBBL:,.0f} million "
            "barrels (December 2025), allocated at M24 by this node's "
            "share of the region's crude demand and FROZEN at that value "
            "by M57. The two EU nodes have moved to Eurostat's "
            "emergency-layer figures, so this allocation is no longer "
            "recomputed; this node still carries only the "
            "government-agency layer, which understates it."))
    return out


# Grain carryover sits where the USDA circular puts it, which is the whole
# point of hunting for it: half the world's ending stocks are Chinese, and
# the deepest single store in this model is Chinese grain.
def _counted_silos():
    """M93: seven growers with a sourced harvest calendar and a sourced
    within-year stock reading. CYCLE stores: they must end the year where
    they began. Russia's and india's replace the frozen carryover stores."""
    out = {}
    for node, r in _PSD_NET["seasons"].items():
        opening_note = (f"31 December 2025, wheat + corn: {r['publisher']}. "
                        f"Counts: {r['scope']}.")
        if node == "ukraine":
            opening_note += (" INFERRED: no 1 January reading was found; it "
                             "lies between the two either side of it.")
        how = ("the highest reading in the series"
               if r["capacity_basis"] == "observed_peak" else
               "INFERRED: the highest reading is 31 December, after the "
               "harvest ended, so the crop used since then is added back")
        out[node] = [{
            "label": "counted_silo", "src": "m91_grain_stocks",
            "capacity": q(r["capacity_mt"], "m91_grain_stocks"
                          if r["capacity_basis"] == "observed_peak"
                          else "derived", how),
            "initial": q(r["opening_mt"], "derived" if node == "ukraine"
                         else "m91_grain_stocks", opening_note),
            "carry_cost": q(GRAIN_CARRY_PER_T_YEAR, "derived",
                            _CARRY_GRAIN_NOTE),
            "loss_rate": q(NO_LOSS, "derived", _LOSS_NOTE),
            "boundary": "cycle"}]
    return out


def _grain_stores():
    wc = "wheat {w:,.1f} + coarse grains {c:,.1f} Mt, 2025/26 ending stocks"
    return {
        "china": [grain_store("carryover", 122.2 + 178.1, "usda_grain",
                              wc.format(w=122.2, c=178.1)
                              + ". Coarse-grain country stocks stand in for "
                              "corn — the circular publishes no corn-only "
                              "country table — so this overstates by the "
                              "barley, sorghum and oats included.")],
        # M31: the US grain store is the dataset's one CYCLE store for
        # grain — the only one whose seasonal path has a sourced yardstick
        # (the NASS quarterly series). It opens at the observed DECEMBER
        # level, because the calendar origin is 2026-01 and M24's
        # marketing-year carryover was each crop's own-year TROUGH — using
        # it at a December origin is exactly the misalignment M29 measured
        # (phantom shortage one way, negative prices the other). The
        # December 1 reading is also the cycle's observed peak (harvest
        # ends in November), so capacity = opening: the store may draw
        # below its opening but never build above it — the observed-peak
        # honesty of M8, applied to a silo.
        "united_states": [{
            "label": "all_positions",
            "src": "nass_grst_2025_26",
            "capacity": q(US_GRAIN_DEC1_MT, "nass_grst_2025_26",
                          "the cycle's observed PEAK: US corn + wheat "
                          "stocks in all positions, December 1, 2025 — "
                          "corn 13.3 Gbu x 25.4 kg/bu + wheat 1.68 Gbu x "
                          "27.2155 kg/bu (usda_ah697) = 337.82 + 45.72 "
                          "Mt. An observed level standing in for an "
                          "unpublished national silo capacity — M8's "
                          "observed-peak honesty, applied to a silo."),
            "initial": q(US_GRAIN_JAN1_MT, "derived",
                         "the JANUARY 1 level under this calendar origin, "
                         "interpolated LINEARLY between the two sourced "
                         "readings that bracket it: Dec 1 (383.542) and "
                         "Mar 1 (264.488, grst0326), both "
                         "nass_grst_2025_26. The interpolation is the "
                         "only derived link; using the Dec-1 peak "
                         "directly was measured to starve the horizon's "
                         "December beside a full silo (closing bound at "
                         "the peak = frozen tank in the one month that "
                         "must draw). Soybeans excluded: this dataset's "
                         "grain commodity is corn + wheat (its US "
                         "production is exactly the circular's 2024/25 "
                         "corn 406.7 + wheat 41.7 = 448.4). Replaces "
                         "M24's 77.3 Mt carryover."),
            "carry_cost": q(GRAIN_CARRY_PER_T_YEAR, "derived",
                            _CARRY_GRAIN_NOTE),
            "loss_rate": q(NO_LOSS, "derived", _LOSS_NOTE),
            "boundary": "cycle",
        }],
        "europe_med": [grain_store(
            "carryover", 19.1 + 15.6, "usda_grain",
            wc.format(w=19.1, c=15.6)
            + ". The EU's entire grain balance sits on this node in the "
            "model (europe_nw carries none), so the EU total lands here "
            "whole rather than being split.")],
        "brazil": [grain_store("carryover", 14.2, "usda_grain",
                               "coarse grains 14.2 Mt, 2025/26 ending "
                               "stocks; no Brazilian wheat figure is "
                               "published in the circular's country table")],
    }


# LNG: NO STORE IS WRITTEN, AND THAT IS THE FINDING RATHER THAN A DEFAULT.
# The M22 hunt for global terminal tank capacity came back EMPTY (the
# GIIGNL mirror 404'd), and the Phase 5 kickoff is explicit that an empty
# (d) makes LNG storage "a zero-capacity honesty note rather than a store".
# Writing a recalled tank size instead would decide the phase's headline
# asymmetry — stocks bridge a crude shock, almost nothing bridges an LNG
# one — with an invented number, and that asymmetry is exactly what the
# backtests are supposed to MEASURE.
#
# So the asymmetry in this dataset is NOT emergent for LNG: it follows from
# an unretrieved capacity, not from sourced physics, and M26's LNG finding
# must carry that caveat on its face. What M22 did find is recorded and
# unused: a recalled 0.03-0.05%/day boil-off (~13-16%/yr compounded), which
# would price LNG hoarding out on its own if a capacity ever arrives, and a
# SOURCED European counterexample — ~74 Mt of LNG-equivalent UNDERGROUND
# gas storage, 95% full entering winter 2022 (eia_tie_56400). That store is
# pipeline-gas infrastructure rather than cargo, the same product boundary
# M13 drew for overland lanes, and adding it is kickoff-amendment territory.
LNG_STORAGE_NOTE = {
    "src": "giignl_2026",
    "note": "THE M24 CAVEAT IS CLOSED (M31): the number M22 could not "
            "retrieve was landed at M28 — the GIIGNL 2026 annual report's "
            "per-terminal tank tables, parsed whole (202 terminals, 34 "
            "markets, world 98.6 million m3 liquid). LNG stores now exist "
            "at every mapped importer node, at the sourced tank capacities "
            "x 0.42 t/m3 (the BOTTOM of the sourced 0.420-0.450 density "
            "band, chosen to stand in for the unretrieved working-volume "
            "fraction). Japan and South Korea open at their sourced "
            "December 2025 stock levels (JODI closing stocks) and are "
            "CYCLE stores - their monthly stock series is the sourced "
            "seasonal gradient the boundary rule requires; every other "
            "node's tanks open EMPTY as floor-rule spare capacity, because "
            "no inventory reading was retrieved and empty adds no "
            "unsourced stock. The asymmetry the phase reports is now "
            "sourced physics: all the LNG tankage on earth holds about "
            "1.2 months of world LNG trade, and the US SPR alone exceeds "
            "it. Boil-off stays ZERO and stated (the 0.03-0.05%/day "
            "figure remains unretrieved); the carrying cost is the Elengy "
            "regulated tariff chain (elengy_attm7 x eia_units x "
            "doe_rglng_uprate x ecb_fxref). Details: DATA_NOTES.md M31.",
}


# ===================================================================== #
#  M31 — THE SEASONS IN THE DATA (Phase 6). Everything below was staged
#  at M28 (data/m28_staging/), probed at M29, and lands here as curation:
#  a calendar origin, seasonal profiles where the sources support them,
#  LNG stores at the sourced tank capacities, and the US grain store
#  re-curated to the cycle rule with its sourced December opening.
# ===================================================================== #

# Period 1 is JANUARY 2026. Three anchors and one deliberate blur. The
# anchors: every shipped scenario's month ranges were authored with
# period 1 = January (spr_2022's months 3-12 REPLAY March-December, and
# M25/M26 are frozen instruments — an origin anywhere else would
# silently shift their calendars); the crude stores' December 2025
# ending stocks are level-at-the-START-of-January readings by
# construction; and JODI's December 2025 CLOSING stocks date the two LNG
# cycle stores' openings to exactly this origin. The blur: the US grain
# store opens at the December 1 NASS reading, one month stale for a
# January 1 level — stated on the store, the same one-vintage-off
# honesty as India's crude store since M24.
CALENDAR_ORIGIN = "2026-01"

# US corn + wheat stocks in all positions (bushels are the reports' own
# figures; kg/bu from usda_ah697 p.13). December 1 2025 is the cycle's
# observed PEAK and becomes the store's CAPACITY; the OPENING is the
# January 1 level, interpolated linearly between the two sourced
# readings that bracket it (Dec 1 and Mar 1) — the first build used the
# Dec-1 peak as the opening and the December of the horizon starved
# beside a full silo (measured: 27 Mt short across nine nodes), because
# the closing bound froze the tank at its peak in the one month that
# must draw it. The M29 wrap-around distortion, arriving on schedule.
US_GRAIN_DEC1_MT = round(13.3 * 25.4 + 1.68 * 27.2155, 4)    # 383.5420
US_GRAIN_MAR1_MT = round(9.02 * 25.4 + 1.30 * 27.2155, 4)    # 264.4882
US_GRAIN_JAN1_MT = round(
    US_GRAIN_DEC1_MT - (US_GRAIN_DEC1_MT - US_GRAIN_MAR1_MT) / 3.0, 4)

# ---- LNG storage: the sourced chain ---------------------------------
# Density: clng_physics states 420-450 kg/m3. The BOTTOM of the band is
# used, deliberately conservative in the direction that weakens the
# phase's bridging claim, and standing in for the unretrieved
# working-volume fraction (tank capacity is GROSS volume).
LNG_DENSITY_T_PER_M3 = 0.42
# Carrying cost: the Elengy regulated tariff (ATTM7), 1.00 EUR per MWh
# per month of additional storage space, converted through the dataset's
# own energy chain and the ECB reference rate — four components, each
# sourced, the product derived.
ELENGY_EUR_PER_MWH_MONTH = 1.00          # elengy_attm7
ECB_USD_PER_EUR = 1.1669                 # ecb_fxref, 2026-08-26
GAS_BTU_PER_CF = 1036.0                  # eia_units
MWH_PER_MMBTU = 0.29307107               # definitional
MMBTU_PER_MT_LNG = BCF_PER_MT_LNG * GAS_BTU_PER_CF / 1000.0   # 50.453
LNG_CARRY_PER_T_YEAR = round(
    ELENGY_EUR_PER_MWH_MONTH * MMBTU_PER_MT_LNG * MWH_PER_MMBTU
    * 12.0 * ECB_USD_PER_EUR, 2)         # 207.06 $/t-year — cryogenic
# storage really is ~9x crude tankage, which is why the LP will hold LNG
# only as a seasonal buffer and never as a warehouse.
_CARRY_LNG_NOTE = (
    f"{ELENGY_EUR_PER_MWH_MONTH:.2f} EUR/MWh-month (elengy_attm7, the "
    f"regulated 'Additional Monthly Storage Space' tariff at Fos Cavaou "
    f"and Montoir) x {MMBTU_PER_MT_LNG:.3f} MMBtu/t (= {BCF_PER_MT_LNG} "
    f"Bcf/Mt, doe_rglng_uprate, x {GAS_BTU_PER_CF:.0f} Btu/cf, eia_units) "
    f"x {MWH_PER_MMBTU} MWh/MMBtu x 12 months x {ECB_USD_PER_EUR} USD/EUR "
    f"(ecb_fxref) = {LNG_CARRY_PER_T_YEAR}/t-year"
)

# JODI closing stock levels (million m3 of gaseous equivalent), December
# 2025 — dated to the day for a January 1 opening under this calendar
# origin. Japan and Korea hold essentially all their gas as LNG in
# terminal tanks (neither has meaningful underground storage), so
# JODI's national gas stock IS the LNG tank inventory. No reading was
# retrieved for any other node.
GAS_MM3_PER_MT_LNG = BCF_PER_MT_LNG * 28.316846592   # 1379.0 Mm3/Mt
JODI_DEC2025_CLOSING_MM3 = {"japan": 7327.0, "south_korea": 6762.0}

# M70 - GIE ALSI, LNG in tank by country on gas day 2025-12-31 (thousand
# m3 LNG; read at M69 through the site's own JSON endpoint from the page,
# every country confirmed but Italy, estimated; the twelve sum to the EU
# row's 4,859.1). Summed by the M28 tank map (France -> europe_nw).
# Converted at the same 0.42 t/m3 as the capacities. These open FLOOR
# stores: the stock is frozen at its opening (M23's rule) and the
# baseline pays its carry - the spec's prediction, measured at M70.
ALSI_DEC2025_CLOSING_K_M3 = {
    "europe_nw": 1727.80,    # BE 421.59 + DE 240.10 + FR 484.11 + FI 37
                             # + LT 42.66 + NL 371.34 + PL 131
    "europe_med": 3131.31,   # ES 1,872.07 + IT 621.36 + GR 193.86
                             # + HR 89.2 + PT 354.82
}


def _lng_stores():
    """One store per mapped importer node, capacity from the GIIGNL 2026
    per-terminal tables (parsed at M28, tools/m28_giignl_tanks.py)."""
    staging = os.path.join(os.path.dirname(OUT), "m28_staging",
                           "lng_tank_capacity.json")
    with open(staging, encoding="utf-8") as f:
        staged = json.load(f)
    by_node = {}
    for country, rec in staged["countries"].items():
        node = rec.get("suggested_node")
        if node:
            by_node[node] = by_node.get(node, 0.0) + rec["cap_m3"]
    out = {}
    for node, cap_m3 in sorted(by_node.items()):
        cap_mt = round(cap_m3 * LNG_DENSITY_T_PER_M3 / 1e6, 4)
        store = {
            "label": "terminal_tanks",
            "src": "giignl_2026",
            "capacity": q(cap_mt, "giignl_2026",
                          f"{cap_m3:,.0f} m3 of import-terminal tank "
                          f"space (GIIGNL 2026 per-terminal tables, "
                          f"end-2025 state) x {LNG_DENSITY_T_PER_M3} t/m3 "
                          "— the BOTTOM of clng_physics' 0.420-0.450 "
                          "band, standing in for the unretrieved "
                          "working-volume fraction"),
            "carry_cost": q(LNG_CARRY_PER_T_YEAR, "derived",
                            _CARRY_LNG_NOTE),
            "loss_rate": q(NO_LOSS, "derived",
                           "boil-off is real and stays unretrieved "
                           "(0.03-0.05%/day is recollection, M22) — zero "
                           "is stated, not measured, and at the 1-3 month "
                           "holds the carry cost already enforces it "
                           "barely moves the answer"),
        }
        opening_mm3 = JODI_DEC2025_CLOSING_MM3.get(node)
        if opening_mm3 is not None:
            opening = round(opening_mm3 / GAS_MM3_PER_MT_LNG, 4)
            store["initial"] = q(opening, "jodi_gas",
                                 f"{opening_mm3:,.0f} million m3 gaseous "
                                 f"equivalent, JODI closing stock level "
                                 f"December 2025, / {GAS_MM3_PER_MT_LNG:.1f} "
                                 "Mm3 per Mt — the January 1 opening under "
                                 "this calendar origin. National gas stocks "
                                 "held essentially entirely as LNG in "
                                 "terminal tanks at this node.")
            # M53: THE PHASE'S ONE LP-VISIBLE MANDATE. KOGAS must hold
            # 9 days of demand in its own tanks — statutory,
            # subject-matched (the mandate is on tank inventories, and
            # these ARE the tanks), feasible (1.13 Mt against 6.27 of
            # GIIGNL capacity) — and it lands on a CYCLE store whose
            # floor was zero, which is exactly the mechanism M51 probed:
            # the first-chance drain stops at the mandated floor.
            if node == "south_korea":
                store["obligation"] = {
                    "kind": "days_of_cover", "days": 9,
                    "basis": "consumption", "src": "argus_kogas_2021",
                    "note": "KOGAS mandatory inventory: nine days of "
                            "demand from October 2021 (up from seven), "
                            "heel excluded. The one sourced, "
                            "subject-matched gas mandate this model can "
                            "carry — and the M54 retrial's subject, "
                            "per the M50.5 re-scope.",
                }
            # The sourced MONTHLY stock series is the seasonal gradient
            # the boundary rule requires (M29's decision): these tanks
            # cycle — draw through winter, rebuild by autumn, end where
            # they began.
            store["boundary"] = "cycle"
        elif node in ALSI_DEC2025_CLOSING_K_M3:
            k_m3 = ALSI_DEC2025_CLOSING_K_M3[node]
            opening = round(k_m3 * 1e3 * LNG_DENSITY_T_PER_M3 / 1e6, 4)
            store["initial"] = q(opening, "gie_alsi",
                                 f"{k_m3:,.2f} thousand m3 of LNG in tank "
                                 "on gas day 2025-12-31 (GIE ALSI, summed "
                                 "over this node's countries by the M28 "
                                 f"map) x {LNG_DENSITY_T_PER_M3} t/m3 - the "
                                 "January 1 opening under this calendar "
                                 "origin. A CYCLE store (M70.5, the "
                                 "human's choice at M70's stop): ALSI's "
                                 "daily series shows the seasonal swing "
                                 "JODI's monthly series showed for japan "
                                 "and korea - working stock with a "
                                 "seasonal job, drawn through winter and "
                                 "rebuilt by autumn, closing >= opening. "
                                 "M70 wrote it as a FLOOR and measured "
                                 "the consequence: 2.04 Mt frozen in the "
                                 "tanks the world pre-builds in, counted "
                                 "as precaution by the fear extraction "
                                 "(implied p 0.174 -> 0.059).")
            # The sourced daily stock series is the seasonal gradient the
            # boundary rule requires (M29's decision), exactly as for the
            # two JODI-opened stores above.
            store["boundary"] = "cycle"
        else:
            store["initial"] = q(0.0, "derived",
                                 "no inventory reading retrieved — empty "
                                 "is the claim that adds no unsourced "
                                 "stock. An empty floor store is freely "
                                 "usable spare capacity (M23's rule), and "
                                 "M29 measured why an opening curated "
                                 "ABOVE a store's seasonal need is not a "
                                 "kindness (negative baseline prices).")
        out[node] = [store]
    return out


# ---- seasonal profiles ----------------------------------------------
# The convention shared by all of them: profiles are stated on the
# CALENDAR (Jan..Dec) where the sources state them — and under the
# 2026-01 origin the calendar IS the period order, so no rotation is
# needed; the weights are rescaled to mean EXACTLY 1 —
# the staged candidates are rounded to 4 decimals, and the loader
# rightly rejects a mean off by more than 1e-9 rather than renormalising
# a provenanced number silently. The ~1e-4 rescale is stated here.

def _to_origin(cal_weights):
    """Calendar Jan..Dec weights under the 2026-01 origin: the order is
    already the period order; rescale to mean exactly 1 (the staged
    candidates are rounded to 4 decimals)."""
    scale = 12.0 / sum(cal_weights)
    return [w * scale for w in cal_weights]


def _lng_demand_profiles():
    """Winter-shaped LNG demand where a sourced monthly series exists.

    Japan / South Korea / China take their JODI import shapes — these
    markets burn on arrival, so the import shape IS the consumption
    shape. Europe takes the EU27 LNG IMPORT shape (nrg_ti_gasm), NOT the
    gas-consumption shape, deliberately: the two are nearly antiphase
    (consumption peaks January at ratio 2.5, imports peak April at 1.29)
    because reality's underground gas storage sits between them — and
    this model has no underground gas storage, so demanding the
    consumption shape of the LNG system would assign the missing
    storage's job to the strait system. The import shape embeds
    reality's storage cycle into demand at the border; that is the
    honest choice GIVEN the model's boundary, and it is argued with the
    measurement in DATA_NOTES.md M31. India is left FLAT — its measured
    ratio is 1.07, the honest flat candidate. UK and Türkiye are left
    flat with the gap stated (no series pulled for them at M28).
    """
    staging = os.path.join(os.path.dirname(OUT), "m28_staging",
                           "lng_monthly_shapes.json")
    with open(staging, encoding="utf-8") as f:
        entries = json.load(f)["entries"]

    def block(entry_key, src, extra=""):
        w = _to_origin(entries[entry_key]["candidate_weights"])
        return {"lng": {
            "weights": w,
            "src": src,
            "note": (f"monthly LNG import shape, averaged over 2023-2025 "
                     f"({entry_key} in data/m28_staging/"
                     f"lng_monthly_shapes.json); under the 2026-01 origin "
                     f"the calendar is the period order, rescaled to mean "
                     f"exactly 1 (a ~1e-4 correction of the staged "
                     f"4-decimal candidates)."
                     + extra),
        }}

    eu_extra = (" EU27 shape applied to this node whole; the import "
                "shape, not the consumption shape — see DATA_NOTES.md "
                "M31 for the antiphase measurement behind that choice.")
    return {
        "japan": block("lng_imports_JP", "jodi_gas"),
        "south_korea": block("lng_imports_KR", "jodi_gas"),
        "china": block("lng_imports_CN", "jodi_gas"),
        "europe_nw": block("lng_imports_EU27_2020",
                           "eurostat_nrg_ti_gasm", eu_extra),
        "europe_med": block("lng_imports_EU27_2020",
                            "eurostat_nrg_ti_gasm", eu_extra),
    }


def _us_grain_production_profile():
    """When the US harvest actually arrives, as monthly weights.

    Crop shares are the 2025/26 US crops in the netted ledger (M93; they
    were corn 406.7 and wheat 41.7 of 448.4 before it).
    Harvest timing is nass_fcdate10's most-active windows: corn Sep-Nov
    (IL Sep 23-Nov 5, IA Oct 5-Nov 9 -> 25/50/25 across Sep/Oct/Nov),
    winter wheat Jun-Jul (KS Jun 20-Jul 5 -> 50/50), spring wheat
    Aug-Sep (ND Aug 8-Sep 13 -> 60/40). The winter/spring wheat split
    (72/28) is RECOLLECTION, flagged — it moves the blended weights by
    about one percent of the year, wheat being 9.3% of the blend.
    """
    us = _PSD_NET["nodes"]["united_states"]
    corn = us["corn_crop"] / us["crop"]
    wheat = us["wheat_crop"] / us["crop"]
    winter = 0.72          # recollection, flagged in the note
    cal = {m: 0.0 for m in range(1, 13)}       # calendar months
    cal[9] += corn * 0.25;  cal[10] += corn * 0.50;  cal[11] += corn * 0.25
    cal[6] += wheat * winter * 0.5;  cal[7] += wheat * winter * 0.5
    cal[8] += wheat * (1 - winter) * 0.6
    cal[9] += wheat * (1 - winter) * 0.4
    weights = _to_origin([cal[m] * 12.0 for m in range(1, 13)])
    return {"grain": {
        "weights": weights,
        "src": "derived",
        "note": (f"US harvest arrival by month: crop shares corn "
                 f"{corn:.4f} + wheat {wheat:.4f} (usda_psd_dec2026, "
                 "2025/26); windows from nass_fcdate10 "
                 "(corn Sep 25%/Oct 50%/Nov 25%; winter wheat Jun-Jul "
                 "50/50; spring wheat Aug-Sep 60/40); the 72/28 "
                 "winter/spring wheat split is RECOLLECTION, flagged — "
                 "wheat is about a tenth of the blend, so it moves the weights by "
                 "about a percent of the year. Calendar order IS the "
                 "period order under the 2026-01 origin; mean exactly 1."),
    }}


LNG_STORES = _lng_stores()


def _counted_grower_profiles():
    """M93: harvest weights for the seven growers with a counted silo."""
    out = {}
    for node, r in _PSD_NET["seasons"].items():
        note = (f"{r['country']}'s {' and '.join(r['seasonal_crops_mt'])} "
                f"arrive in their harvest months (data/m91_staging/"
                f"calendars.json); everything else arrives evenly.")
        if r["seasonal_share"] < 1:
            note += (f" Only {r['seasonal_share']:.1%} of the crop is made "
                     f"seasonal: the counted stock swings by that share of "
                     f"the pile the harvest needs. That the rest leaves "
                     f"evenly from farms nobody counts is an ASSUMPTION.")
        out[node] = {"grain": {"weights": r["weights"], "src": "derived",
                               "note": note}}
    return out


PRODUCTION_PROFILES = {"united_states": _us_grain_production_profile(),
                       **_counted_grower_profiles()}
CONSUMPTION_PROFILES = _lng_demand_profiles()

# ---- M69/M70 (Phase 15, data hardening round 4) -------------------------
SOURCES.update({
    "eia_ies_2026": {
        "title": "EIA International Energy Statistics - crude oil including "
                 "lease condensate, production (product 57, activity 1), and "
                 "petroleum and other liquids consumption (product 5, "
                 "activity 2), annual, thousand barrels per day",
        "url": "https://www.eia.gov/international/api/series_data/data "
               "(the data browser's own unauthenticated JSON API; "
               "products32 / location32 bitmaps, decoded at M69)",
        "published": "series read 2026-10-21; crude to 2025, consumption "
                     "to 2024",
        "retrieved": "2026-10-21",
        "used_for": "crude-only production for norway, india, argentina, "
                    "australia, turkey, ukraine, qatar and europe_med's "
                    "members (M70), and world liquids consumption "
                    "1980-2024 for the crude core's burden band",
    },
    "desnz_et310_sep26": {
        "title": "DESNZ, Energy Trends table 3.10 - Indigenous production, "
                 "refinery receipts, imports and exports (monthly), "
                 "September 2026 edition",
        "url": "https://assets.publishing.service.gov.uk/media/"
               "6aba691a8cb3c0580e50127b/ET_3.10_SEP_26.xlsx",
        "published": "2026-09-29 (data through July 2026; 2025 provisional)",
        "retrieved": "2026-10-21",
        "used_for": "the UK's 2025 crude oil production, 28,826.73 kt, in "
                    "native tonnes (NGLs reported separately)",
    },
    "sodir_shelf_2025": {
        "title": "Norwegian Offshore Directorate - Production figures "
                 "December 2025, and The Shelf in 2025",
        "url": "https://www.sodir.no/en/whats-new/news/production-figures/"
               "2026/production-figures-december-2025/",
        "published": "2026-01-20 (The Shelf in 2025 updated 2026-01-08)",
        "retrieved": "2026-10-21 (read in the browser; the fetch tool is "
                     "refused with 403)",
        "used_for": "the cross-check on norway's crude: 2025 oil 106.8 MSm3 "
                    "o.e., NGL + condensate 11.9, gas 121.8 - agreeing with "
                    "eia_ies_2026 to 0.1%",
    },
    "iapg_anual_2025": {
        "title": "IAPG, Estadisticas Anuales 2025 - Industria del Petroleo y "
                 "Gas en Argentina (Fuente: SIPG / Secretaria de Energia)",
        "url": "https://iapg.org.ar/estadisticas/anuales/"
               "ESTADISTICAS_ANUALES_2025.pdf",
        "published": "2026",
        "retrieved": "2026-10-21",
        "used_for": "the cross-check on argentina's crude: 46,983,347 m3 in "
                    "2025 ('incluye gasolina'), 2% above eia_ies_2026",
    },
    "alomaliye_2026_01_07": {
        "title": "Alomaliye.com - 'Yerli Petrol Uretimi 2025'te Yuzde 26 "
                 "Artti, Dogal Gaz Yuzde 39 Yukseldi' (the Ministry of "
                 "Energy's figures, via press)",
        "url": "https://www.alomaliye.com/2026/01/07/yerli-petrol-uretimi-"
               "2025te-yuzde-26-artti-dogal-gaz-yuzde-39-yukseldi/",
        "published": "2026-01-07",
        "retrieved": "2026-10-21",
        "used_for": "the cross-check on turkey's crude: 47.9 million barrels "
                    "in 2025 (131 kb/d) against eia_ies_2026's 125; the "
                    "ministry's own page and MAPEG render empty",
    },
    "ppac_monthly_2025_11": {
        "title": "PPAC (Ministry of Petroleum & Natural Gas, India) - Monthly "
                 "report on indigenous crude oil production, November 2025",
        "url": "https://ppac.gov.in/download.php?file=rep_studies/"
               "1766474923_Indigenous_Crude_Oil_and_Petroleum_Products-"
               "Monthly_Report-November_2025.pdf",
        "published": "2025-12",
        "retrieved": "2026-10-21",
        "used_for": "the cross-check on india's crude: 2.3 MMT of crude and "
                    "condensate in November 2025 (the tables are images; "
                    "only the highlights were readable)",
    },
    "gie_alsi": {
        "title": "GIE ALSI - Aggregated LNG Storage Inventory: LNG in tank by "
                 "country, daily (gas day 2025-12-31)",
        "url": "https://alsi.gie.eu/api?country=XX&from=2025-12-31"
               "&to=2025-12-31 (the site's own JSON endpoint, read from the "
               "page in the browser)",
        "published": "daily; the 2025-12-31 rows confirmed except Italy "
                     "(estimated)",
        "retrieved": "2026-10-21",
        "used_for": "the europe_nw and europe_med LNG store openings "
                    "(1,727.80 and 3,131.31 thousand m3 LNG); the UK "
                    "reports no data",
    },
    "geostat_rail_2025": {
        "title": "National Statistics Office of Georgia - Main Indicators of "
                 "Railway (2025)",
        "url": "https://geostat.ge/media/77226/Main-Indicators-of-Railway"
               "---2025.pdf",
        "published": "2026-03-04",
        "retrieved": "2026-10-21",
        "used_for": "the caspian__europe_med and caspian__turkey shares: "
                    "13.3 Mt of rail freight in 2025, coke and refined "
                    "petroleum products 36.4% (38.2% of transit), "
                    "agriculture 6.8% of incoming international; no crude "
                    "category",
    },
    "ktz_dostyk_2025": {
        "title": "Kazakhstan Temir Zholy - 'Transportation through "
                 "Dostyk-Alashankou junction increased by 6%' (Jan-Nov 2025)",
        "url": "https://railways.kz/en/news2025/transportation-through-"
               "dostyk-alashankou-junction-increased-6/",
        "published": "2025-12-05",
        "retrieved": "2026-10-21",
        "used_for": "the caspian__china share: 17.8 Mt through the junction, "
                    "oil cargo 322,800 t, compound feed 522,400 t, ore 6.2 Mt",
    },
    "ktz_grain_2025": {
        "title": "Kazakhstan Temir Zholy - grain cargo by rail to China, "
                 "Jan-May 2025",
        "url": "https://railways.kz/en/news2025/perevozka-"
               "zheleznodorozhnym-transportom-zernovyh-gruzov-v-knr-vy/",
        "published": "2025-06-24",
        "retrieved": "2026-10-21",
        "used_for": "the caspian__china share: grain 328 kt to China in five "
                    "months (Altynkol 155, Dostyk 173)",
    },
    "seanews_rzd_10m_2025": {
        "title": "SeaNews - 'Russia-China cross-border rail traffic, 10 "
                 "months 2025' (citing Russian Railways)",
        "url": "https://seanews.ru/en/2025/11/28/en-russia-china-cross-"
               "border-rail-traffic-10-months-2025",
        "published": "2025-11-28",
        "retrieved": "2026-10-21",
        "used_for": "the russia__china share: 33.6 Mt in ten months, coal "
                    "13.7, ore 7.4, timber 3.6, paper 1.6, fertiliser 1.4, "
                    "oil and products 0.19; grain not reported",
    },
    "worldbank_gdp_2026": {
        "title": "World Bank - GDP (current US$), World (NY.GDP.MKTP.CD)",
        "url": "https://api.worldbank.org/v2/country/WLD/indicator/"
               "NY.GDP.MKTP.CD?format=json&date=1975:2025",
        "published": "last updated 2026-10-08",
        "retrieved": "2026-10-21",
        "used_for": "the crude core's burden band: world GDP 1980 $11.48T, "
                    "2008 $64.38T, 2011-13, 2025 $118.35T",
    },
    "eia_rac_imported": {
        "title": "EIA - U.S. Crude Oil Imported Acquisition Cost by Refiners, "
                 "annual (series R1300____3)",
        "url": "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx"
               "?n=PET&s=R1300____3&f=A",
        "published": "series through 2025",
        "retrieved": "2026-10-21",
        "used_for": "the 1980 crude price in the burden band ($33.89/bbl) - "
                    "no Brent series exists for 1980",
    },
})

SOURCES.update({
    "nass_grst_2025_26": {
        "title": "USDA NASS Grain Stocks — the four quarterly reports "
                 "spanning the 2025/26 cycle (Sep 30 2025, Jan 12 2026, "
                 "Mar 31 2026, Jun 30 2026)",
        "url": "https://esmis.nal.usda.gov/publication/grain-stocks",
        "published": "2025-09-30 through 2026-06-30",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging: the US quarterly grain stocks cycle — "
                    "Sep/Dec/Mar/Jun all-positions corn, soybean and wheat "
                    "stocks. Shape is the M32 backtest yardstick "
                    "(scorecard); the Dec-1 peak is input to M31's "
                    "store-capacity curation. Per-release file URLs in "
                    "data/m28_staging/us_quarterly_grain_stocks.json.",
    },
    "nass_fcdate10": {
        "title": "USDA NASS — Field Crops Usual Planting and Harvesting "
                 "Dates (October 2010)",
        "url": "https://www.nass.usda.gov/Publications/Todays_Reports/"
               "reports/fcdate10.pdf",
        "published": "2010-10-29",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging: US harvest windows (corn IL Sep 23-Nov 5 "
                    "/ IA Oct 5-Nov 9; soybeans late Sep-Oct; winter wheat "
                    "KS Jun 20-Jul 5; spring wheat ND Aug 8-Sep 13) "
                    "anchoring the US grain production profile",
    },
    "usda_ah697": {
        "title": "USDA ERS — Weights, Measures, and Conversion Factors for "
                 "Agricultural Commodities and Their Products "
                 "(Agricultural Handbook 697)",
        "url": "https://ers.usda.gov/sites/default/files/_laserfiche/"
               "publications/41880/33132_ah697_002.pdf",
        "published": "1992-06",
        "retrieved": "2026-08-26",
        "used_for": "bushel-to-tonne conversions: corn 25.4 kg/bu (56-lb "
                    "bushel), wheat and soybeans 27.2155 kg/bu (60-lb "
                    "bushel), p.13 verbatim",
    },
    "giignl_2026": {
        "title": "GIIGNL Annual Report 2026 Edition (International Group "
                 "of LNG Importers) — end-2025 state of the LNG fleet and "
                 "terminals",
        "url": "https://www.americaslngsummit.com/media/anfhb5t1/"
               "2026-giignl-annual-report.pdf",
        "published": "2026",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging + M31 stores: per-terminal LNG tank "
                    "capacities (202 rows, 34 markets, world 98.6 Mm3) — "
                    "the re-hunt of the number M22 could not retrieve; "
                    "also 2025 LNG trade 428 Mt and per-market imports as "
                    "cross-checks. Public mirror of "
                    "https://www.giignl.org/annual-report. M70: re-parsed "
                    "with the headerless-row fix, 203 rows - argentina's "
                    "Escobar FSRU (125,000 m3) enters; and the 'LNG imports "
                    "in 2025' table (p.9) gives turkey 12.0, brazil 1.9, "
                    "mexico 0.4, argentina 1.0 Mt. M84: the PDF re-fetched "
                    "2026-12-26 (sha256 cf3acf5b...451c5d) and the facing "
                    "'Source of LNG imports in 2025' table read for ALL "
                    "ELEVEN LNG production figures "
                    "(data/m84_staging/giignl_exports.json).",
    },
    "clng_physics": {
        "title": "Center for LNG (liquefiednaturalgas.org) — The Physics "
                 "of LNG",
        "url": "https://liquefiednaturalgas.org/basics/physics/",
        "published": "current",
        "retrieved": "2026-08-26",
        "used_for": "LNG density band 420-450 kg/m3, converting GIIGNL "
                    "tank volumes to tonnes; industry-association page, "
                    "labelled accordingly. M31 uses the band's BOTTOM.",
    },
    "eurostat_nrg_cb_gasm": {
        "title": "Eurostat — Supply, transformation and consumption of "
                 "gas, monthly (nrg_cb_gasm), inland consumption observed, "
                 "via the dissemination API",
        "url": "https://ec.europa.eu/eurostat/api/dissemination/"
               "statistics/1.0/data/nrg_cb_gasm",
        "published": "updated 2026-08-25",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging: monthly gas consumption shape for EU27, "
                    "DE, NL, FR, BE, IT, ES, EL, TR (2023-01 on) — the "
                    "consumption-shaped candidate for European LNG demand "
                    "profiles, measured and NOT chosen at M31 (see "
                    "DATA_NOTES.md M31)",
    },
    "eurostat_nrg_ti_gasm": {
        "title": "Eurostat — Imports of natural gas by partner country, "
                 "monthly (nrg_ti_gasm), LNG (siec G3200), all partners, "
                 "via the dissemination API",
        "url": "https://ec.europa.eu/eurostat/api/dissemination/"
               "statistics/1.0/data/nrg_ti_gasm",
        "published": "updated 2026-08-25",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging + M31 profiles: monthly LNG import shape "
                    "for EU27 and members — the import-shaped candidate, "
                    "measured nearly antiphase to consumption and CHOSEN "
                    "at M31 for the European nodes",
    },
    "jodi_gas": {
        "title": "JODI-Gas World Database (Joint Organisations Data "
                 "Initiative) — monthly LNG imports (IMPLNG) and closing "
                 "stock levels (CLOSTLV)",
        "url": "https://www.jodidata.org/jodi-publisher/gas/25/"
               "GAS_world_NewFormat.zip",
        "published": "updated monthly; retrieved vintage runs to 2026-06 "
                     "for Japan/Korea",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging + M31: monthly LNG import shapes for "
                    "Japan, South Korea, China, India (winter/summer "
                    "ratios 1.45 / 1.55 / 1.69 / 1.07), and the November "
                    "2025 closing stock levels that open the two LNG "
                    "cycle stores",
    },
    "eia_steo_m": {
        "title": "EIA Short-Term Energy Outlook — full monthly tables "
                 "workbook (STEO_m.xlsx), Table 3a world liquid fuels, "
                 "August 2026 edition",
        "url": "https://www.eia.gov/outlooks/steo/xls/STEO_m.xlsx",
        "published": "2026-08",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging: world liquid fuels consumption by month "
                    "2024-2025 — measured seasonal amplitude ±1.9%, the "
                    "argument that crude demand stays FLAT "
                    "(flat-by-measurement, not flat-by-omission)",
    },
    "fao_giews_briefs": {
        "title": "FAO GIEWS Country Briefs — BRA, CHN, RUS, UKR, IND, ARG "
                 "(harvest-calendar statements, quoted verbatim in the "
                 "staging table)",
        "url": "https://www.fao.org/giews/countrybrief/country.jsp",
        "published": "current (2026 briefs)",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging: harvest months per country in "
                    "data/m28_staging/harvest_calendars.json — each claim "
                    "carries its own quote and tier; Ukraine's brief "
                    "states planting only, and no brief exists for Canada",
    },
    "jrc_mars_jul2026": {
        "title": "JRC MARS Bulletin — Crop monitoring in Europe — July "
                 "2026 — Vol. 34 No 6 (European Commission Joint Research "
                 "Centre)",
        "url": "https://publications.jrc.ec.europa.eu/repository/handle/"
               "JRC146186",
        "published": "2026-07",
        "retrieved": "2026-08-26",
        "used_for": "M28 staging: the European winter-crop harvest anchor "
                    "— completed in the south, progressing elsewhere, as "
                    "of July 2026 (quoted verbatim)",
    },
    "elengy_attm7": {
        "title": "Elengy — Regulated LNG terminals tariffs (ATTM7, 2025), "
                 "Fos Cavaou and Montoir-de-Bretagne",
        "url": "https://www.elengy.com/sites/default/files/contents/"
               "publication/brochureelengyregulated-lng-terminals-tariffs-"
               "attm7-20252.pdf",
        "published": "2025 (ATTM7 tariff period)",
        "retrieved": "2026-08-26",
        "used_for": "the LNG carrying cost: 'Additional Monthly Storage "
                    "Space = 1,00 EUR/MWh per month' — a REGULATED "
                    "published tariff, the strongest basis any carrying "
                    "cost in this dataset rests on",
    },
    "ecb_fxref": {
        "title": "European Central Bank — Euro foreign exchange reference "
                 "rates (daily)",
        "url": "https://www.ecb.europa.eu/stats/eurofxref/eurofxref.zip",
        "published": "2026-08-26",
        "retrieved": "2026-08-26",
        "used_for": "USD 1.1669 per EUR, converting the Elengy tariff to "
                    "the dataset's dollar cost units",
    },
    "eia_units": {
        "title": "EIA — Units and calculators (energy conversion "
                 "explainer)",
        "url": "https://www.eia.gov/energyexplained/units-and-calculators/",
        "published": "current",
        "retrieved": "2026-08-26",
        "used_for": "natural gas heat content, 1 cubic foot = 1,036 Btu — "
                    "one link of the LNG carrying-cost chain",
    },
})

SOURCES.update({
    # ---- M76: the switchable stop-price's band (2026-10-28) ---------------
    "iea_coal_2025": {
        "title": "IEA — Coal 2025: Analysis and forecast to 2030 (December 2025)",
        "url": "https://www.iea.org/reports/coal-2025 (the page sits behind a "
               "bot check; the report PDF was fetched from the mirror "
               "https://www.bta.bg/upload/11928241/Coal2025.pdf — 128 pages, "
               "cover 'Coal 2025 Analysis and forecast to 2030', CC BY 4.0)",
        "published": "2025-12-17",
        "retrieved": "2026-10-28",
        "used_for": "Newcastle FOB 6 000 kcal/kg averaged USD 104/t in 2025 "
                    "(p.76; ARA CIF USD 101/t); 'USD 19/MWh (USD 134/t) in 2024 "
                    "to USD 15/MWh (USD 104/t) in 2025' (p.81) — the energy "
                    "conversion check for the switchable band",
    },
    "iea_gmr_q3_2026": {
        "title": "IEA — Gas Market Report, Q3-2026, 'Spotlight on gas-to-coal "
                 "switching' (pp. 46-53)",
        "url": "https://iea.blob.core.windows.net/assets/72079a0a-ec1e-48a1-"
               "b8e9-3042160b9378/GasMarketReport,Q3-2026.pdf",
        "published": "2026 (Q3)",
        "retrieved": "2026-10-28",
        "used_for": "the switching convention — 'a gas-fired power plant with "
                    "an efficiency of 50%' against 'the least efficient coal-"
                    "fired power plants (around 35% of efficiency rate)' and "
                    "the chart's 'Coal-fired power generation cost (35-42% "
                    "efficiency range)' (pp. 48-49); Japan's 42% threshold "
                    "(p.50); the EU March-June 2026 figures as the formula's "
                    "cross-check (TTF > USD 16/MBtu, coal ~USD 120/t, EUA USD "
                    "86/t, gas > USD 140/MWh)",
    },
    "eia_epa_8_1": {
        "title": "EIA Electric Power Annual, Table 8.1 — Average operating heat "
                 "rate for selected energy sources, 2015-2025",
        "url": "https://www.eia.gov/electricity/annual/html/epa_08_01.html",
        "published": "2026",
        "retrieved": "2026-10-28",
        "used_for": "US fleet 2025: coal 10,647 Btu/kWh (32.0%), natural gas "
                    "7,781 (43.9%) — a cross-check on the IEA efficiency range, "
                    "not an input to the band",
    },
    "eia_epa_8_2": {
        "title": "EIA Electric Power Annual, Table 8.2 — Average tested heat "
                 "rates by prime mover and energy source, 2015-2025",
        "url": "https://www.eia.gov/electricity/annual/html/epa_08_02.html",
        "published": "2026",
        "retrieved": "2026-10-28",
        "used_for": "2025: coal steam 10,040 Btu/kWh (34.0%); gas combined "
                    "cycle 7,535 (45.3%); gas turbine 10,975 — the US fleet's "
                    "tested ends, bracketing the IEA convention",
    },
    "eia_co2_coefficients": {
        "title": "EIA — Carbon Dioxide Emissions Coefficients (per million Btu)",
        "url": "https://www.eia.gov/environment/emissions/co2_vol_mass.php",
        "published": "coefficients based on 2022 data",
        "retrieved": "2026-10-28",
        "used_for": "natural gas 52.91 kg CO2/MMBtu; coal (all types) 95.99 — "
                    "the band's carbon SENSITIVITY only",
    },
    "lseg_china_ets_2026": {
        "title": "LSEG Carbon Research — H1 2026 China ETS Supply, Demand & "
                 "Price Update (summary)",
        "url": "https://www.lseg.com/content/dam/data-analytics/en_us/documents/"
               "reports/lseg-china-ets-supply-demand-and-price-forecast-2026-"
               "summary.pdf",
        "published": "2026",
        "retrieved": "2026-10-28",
        "used_for": "'In 2025, the Carbon Emission Allowance (CEA) price "
                    "averaged CNY62.36/tonne, down from the 2024 average "
                    "CNY96' — the carbon sensitivity only",
    },
    "ecobusiness_kets_2026": {
        "title": "Eco-Business — South Korea carbon prices jump nearly 50 per "
                 "cent as tighter emissions caps loom (17 Feb 2026), quoting "
                 "the Korea Exchange",
        "url": "https://www.eco-business.com/news/south-korea-carbon-prices-"
               "jump-nearly-50-per-cent-as-tighter-emissions-caps-loom",
        "published": "2026-02-17",
        "retrieved": "2026-10-28",
        "used_for": "KAU25 KRW 12,750 (US$9.6)/t on 12 Feb 2026, from KRW 8,580 "
                    "(US$5.94) in Aug 2025 — SECONDARY (quotes KRX); the carbon "
                    "sensitivity only",
    },
    "instrat_euets_2025": {
        "title": "Instrat — EU ETS 2025 summary (volume-weighted average of "
                 "primary auctions)",
        "url": "https://energy.instrat.pl/en/eu-ets-2025-summary/",
        "published": "2026",
        "retrieved": "2026-10-28",
        "used_for": "'The average CO2 allowance price in 2025 amounted to EUR "
                    "73.43 per tCO2' — SECONDARY, no primary named; the "
                    "European cross-check only, not an input to the Asian band",
    },
})

# Built once. The OECD Europe split reads NODES, so this has to come after
# it — and rebuilding the whole schedule inside the per-node loop would be
# thirty-one identical computations for no reason.
CRUDE_STORES = _crude_stores()
GRAIN_STORES = {**_grain_stores(), **_counted_silos()}


def stores_for(node_id):
    """The store schedule for a node, or None. M31 adds LNG — the M24
    caveat's deliberate close; see LNG_STORAGE_NOTE."""
    block = {}
    if node_id in CRUDE_STORES:
        block["crude_oil"] = CRUDE_STORES[node_id]
    if node_id in LNG_STORES:
        block["lng"] = LNG_STORES[node_id]
    if node_id in GRAIN_STORES:
        block["grain"] = GRAIN_STORES[node_id]
    return block or None

# --------------------------------------------------------------------------
# CHOKEPOINTS  (restructured at M8)
# --------------------------------------------------------------------------
# A ceiling is now TWO numbers, and the solver consumes their product:
#
#     capacity  =  capacity_real  x  modelled_share
#
# `capacity_real` is the best available ceiling on ALL cargo through the
# passage. `modelled_share` is the fraction of it that crude oil, LNG and
# grain can claim, because this model carries three commodities while a
# published capacity covers containers, cars, ore and everything else.
# Handing the solver a raw published figure would lift Suez's ceiling far
# above anything the model can route and Suez would never saturate again —
# a better-sourced number that makes the model answer a worse question is a
# regression, not progress.
#
# `capacity_basis` says what KIND of ceiling capacity_real is, so a
# saturation claim on screen always names the evidence underneath it:
#     authority      the operating authority states a capacity
#     study          a published study states a capacity
#     observed_peak  nobody published a capacity; the ceiling is inferred
#                    from the highest observed traffic. THE WEAK TIER.
#
# BASIS AND SRC ARE DIFFERENT CLAIMS, and conflating them would be the easy
# mistake here. `src` says how the number was MADE (retrieved, arithmetic on
# retrieved figures, tool-computed, recalled). `capacity_basis` says what the
# number IS. Panama's capacity_real is `derived` — arithmetic across three
# sources — while its basis is `authority`, because the ceiling that
# arithmetic converts is the canal authority's own statement of its maximum
# sustainable capacity.
#
# M6's sourcing pass came back three-of-six, so three passages stay on the
# weak tier. They keep the exact number M1 derived, RELABELLED RATHER THAN
# UPGRADED: for them `capacity_real` is already a three-commodity ceiling
# (peak oil transit x a non-oil cargo factor x headroom), so `modelled_share`
# is 1.0 by construction and the gross-up sits inside capacity_real. That is
# not a claim that nothing else transits Hormuz. It is the honest shape of a
# number nobody published, and `capacity_basis` is what says so on screen.
#
# Every modelled_share is `derived`, and every one is argued per chokepoint
# in DATA_NOTES.md rather than merely asserted here.
HEADROOM = 1.15

# Suez 2023 (sca_2023): 26,434 transits carrying 1,322,733 thousand tonnes of
# CARGO. The last pre-disruption year and the busiest in the SCA's own table —
# 2024 and 2025 are Red Sea crisis years (cargo fell to 464 Mt) and using one
# as a ceiling would bake that collapse into the baseline, the same mistake
# M1 avoided by choosing 2025 over 2026 for production.
# CARGO tonnage, never NET tonnage: net tonnage measures a ship's earning
# VOLUME, and using it as a mass would be this project's fourth measure trap.
# The SCA prints both for 2023 — 1,568,257 net vs 1,322,733 cargo.
SUEZ_CARGO_2023_MT = 1322.733
SUEZ_TRANSITS_2023 = 26434

# pemp_passages states each passage's share of global maritime trade —
# Malacca ~30%, Suez ~15%, Panama ~5%. Anchoring those ratios on the one
# absolute cargo tonnage anybody published (Suez, above) puts Malacca and
# Panama in the same units without inventing a separate tonnes-per-transit
# assumption for each. The source does not say whether its shares are by
# tonnage or by value; the tonnage reading is what survives its own sanity
# check, since it implies ~34.5 kt of cargo per Malacca transit and ~34.8 kt
# per Panama transit against Suez's directly-measured 50.0 kt — lower, which
# is what a Panamax-and-regional traffic mix should give. Recorded in
# DATA_NOTES.md as an assumption, not smuggled.
TRADE_SHARE = {"malacca": 0.30, "suez": 0.15, "panama": 0.05}

# Panama (acp_ops_2512), verbatim: "The maximum sustainable capacity of the
# Panama Canal (Panamax and Neopanamax locks) is approximately 36-38 vessels
# per day." December 2025 actually ran 34.68/day. So the authority's ceiling
# sits 6.7% above observed traffic, and that ratio is what turns Panama's
# observed cargo tonnage into a capacity.
PANAMA_MAX_TRANSITS_PER_DAY = 37.0      # midpoint of the authority's 36-38
PANAMA_ACTUAL_TRANSITS_PER_DAY = 34.68  # December 2025 actual

_PANAMA_OBSERVED_MT = SUEZ_CARGO_2023_MT * (TRADE_SHARE["panama"]
                                            / TRADE_SHARE["suez"])
PANAMA_CAPACITY_MT = _PANAMA_OBSERVED_MT * (PANAMA_MAX_TRANSITS_PER_DAY
                                            / PANAMA_ACTUAL_TRANSITS_PER_DAY)
MALACCA_CAPACITY_MT = SUEZ_CARGO_2023_MT * (TRADE_SHARE["malacca"]
                                            / TRADE_SHARE["suez"])

ALLOWED_CAPACITY_BASES = ("authority", "study", "observed_peak")

# --------------------------------------------------------------------------
# M101 - THE STAGED FILES THE PIPES, THE TERMINALS AND THE TOLLS ARE READ
# FROM. Never retype a figure from them: the builder reads the file, and a
# test holds the dataset to it.
# --------------------------------------------------------------------------
with open(os.path.join(ROOT, "data", "m99_staging", "pipes.json"),
          encoding="utf-8") as _f:
    _PIPES_STAGED = json.load(_f)
with open(os.path.join(ROOT, "data", "m101_staging", "tolls.json"),
          encoding="utf-8") as _f:
    _TOLLS_STAGED = json.load(_f)


def _staged_rule(name):
    """(value, unit, label) of the ceiling the human's rule picked for one
    staged pipe: usable where a source gives one below rated, else rated."""
    for row in _PIPES_STAGED["existing"]:
        if row["edge"] == name:
            label, value, unit = row["rule_value"]
            return value, unit, label
    for row in _PIPES_STAGED["missing"]:
        if row["name"] == name:
            label, value, unit = row["rule_value"]
            return value, unit, label
    raise KeyError(name)


def _staged_canada(which):
    """Mt/yr of one of Canada's two tanker outlets, from the staged figures."""
    row = next(m for m in _PIPES_STAGED["missing"] if m["from"] == "canada")
    for label, value, unit, _src in row["figures"]:
        if which in label and "+" not in label:
            return value * MBD_TO_MTYR if unit == "mbd" else value
    raise KeyError(which)


# What the two canals charge a tonne of each cargo. M101 charged the loaded
# passage only and held LNG's toll out. M105 (the human, 2027-01-01, after
# the M104 probe): BOTH PASSAGES, loaded and the empty ship's return, and
# LNG's toll is charged. The reason is consistency: a sourced freight rate
# is for a round voyage, so a one-way toll beside it under-charges the canal
# (the probe put Yanbu at 115 Mt against a real 38 that way).
TOLL_KEY = "round_trip_per_tonne"
CANAL_TOLL = {
    canal: {c: rec[TOLL_KEY] for c, rec in _TOLLS_STAGED[canal].items()}
    for canal in ("suez", "panama")}
_TOLL_SRC = {"suez": "sca_circular_7_2023", "panama": "acp_tariff_1010"}


SOURCES.update({
    # ---- M105: sea freight by cargo (fetched at M103, 2027-01-01) --------
    'opec_asb_2026_dirty_costs': {
        "title": "OPEC Annual Statistical Bulletin 2026, Oil transportation, 'Dirty tanker spot freight costs ($/t)', annual 2021-2025, nine routes",
        "url": 'https://publications.opec.org/asb/chapter/show/154/2846/2850',
        "retrieved": "2027-01-01",
        "used_for": 'crude tanker freight, dollars a tonne, 2025: the crude sea rate',
    },
    'usda_gtor_2025q4': {
        "title": "USDA AMS Grain Truck and Ocean Rate Advisory, 4th quarter 2025, table 6: ocean rates for bulk grain, $/metric ton, quarterly and 2025 average (source: O'Neil Commodity Consulting)",
        "url": 'https://www.ams.usda.gov/sites/default/files/media/GTOR4thQtr2025.pdf',
        "retrieved": "2027-01-01",
        "used_for": 'bulk grain ocean rates from the US Gulf, 2025 average: the grain sea rate',
    },
    'usda_brazil_2025': {
        "title": 'USDA AMS Brazil Soybean Transportation, 2025 overview, table 9: ocean rates from Brazilian ports to Shanghai and Hamburg, US$/metric ton (source: ESALQ/USP)',
        "url": 'https://ams-prod.azureedge.us/sites/default/files/media/Brazil_Quarter4_2025.pdf',
        "retrieved": "2027-01-01",
        "used_for": 'bulk grain ocean rates from Santos, 2025: the grain sea rate',
    },
    'gecf_feature_2026_07': {
        "title": 'GECF feature article, July 2026: spot LNG shipping cost on a TFDE carrier, US Gulf to SW Europe and to NE Asia, 2Q25 and July 2025',
        "url": 'https://www.gecf.org/Portals/0/xBlog/uploads/2026/7/19/Featurearticle_2026-07_LNGshippingasacriticalpillarofenergysecurityamidgeopoliticaluncertainty.pdf',
        "retrieved": "2027-01-01",
        "used_for": 'spot LNG shipping cost, US Gulf to SW Europe and to NE Asia, 2Q25: the gas sea rate',
    },
})


def canal_tolls_block():
    out = {"note": "What a canal charges one tonne of each cargo for the "
                   "loaded passage AND the empty ship's return (M105, the "
                   "human's choice: a freight rate covers a round voyage, "
                   "so the toll must too), in model cost units read as US "
                   "dollars a tonne, at 2025 rates. The solver adds it to "
                   "every lane that passes the canal. Worked out in "
                   "data/m101_staging/tolls.json by tools/m101_tolls.py "
                   "from the two authorities' tariffs. Not charged: "
                   "pilotage, tugs, the 2026 surcharge rises."}
    for canal, by_c in CANAL_TOLL.items():
        out[canal] = {}
        for c, v in by_c.items():
            rec = _TOLLS_STAGED[canal][c]
            out[canal][c] = q(v, _TOLL_SRC[canal],
                              f"{rec['ship']}: loaded passage "
                              f"{rec['laden_per_tonne']} a tonne "
                              f"(${rec['laden_usd']:,} a transit over "
                              f"{rec['cargo_t']:,.0f} t of cargo) plus the "
                              f"empty return = {rec[TOLL_KEY]} a tonne. The "
                              f"tariff is sourced; the ship and the "
                              f"arithmetic are in tolls.json.")
    return out

CHOKEPOINTS = [
    dict(id="hormuz", name="Strait of Hormuz", xy=(63, 43),
         peak_oil_mbd=21.6, peak_src="eia_steo_chokepoints",
         peak_note="4Q25, the highest quarter before the 2026 disruption",
         basis="observed_peak",
         non_oil_multiplier=1.25,
         non_oil_note="~one-fifth of global LNG also transits, per eia_hormuz",
         modelled_share=1.00,
         share_note="1.0 BY CONSTRUCTION, not by evidence: M6's hunt for a "
                    "navigational-capacity study came up empty for Hormuz, so "
                    "capacity_real is already the three-commodity ceiling and "
                    "there is nothing left to take a share of. "
                    "capacity_basis: observed_peak is what carries the "
                    "warning."),
    dict(id="malacca", name="Strait of Malacca", xy=(78, 52),
         peak_oil_mbd=24.9, peak_src="eia_steo_chokepoints",
         peak_note="4Q25",
         basis="study",
         real_mt=MALACCA_CAPACITY_MT, real_src="derived",
         real_note="pemp_passages puts Malacca at ~30% of global maritime "
                   "trade against Suez's ~15%, so twice Suez's sourced 2023 "
                   "cargo tonnage of 1,322.7 Mt. The same source's 'about 210 "
                   "commercial ships are transiting each day' implies 34.5 kt "
                   "per transit at this tonnage — a cross-check, not a second "
                   "number. This ceiling sits AT observed traffic with no "
                   "headroom above it, so it is conservative.",
         modelled_share=0.40,
         share_note="Sourced oil transit is 24.9 million b/d (4Q25) = 1,239.9 "
                    "Mt/yr, or 46.9% of capacity_real. That figure is crude "
                    "plus products; unlike Suez, Malacca is primarily the "
                    "Gulf-to-Northeast-Asia CRUDE artery, so crude is taken "
                    "as two-thirds of it (31.3%). Qatari LNG bound for "
                    "Northeast Asia and Asia-bound grain add roughly 9 points "
                    "more. 0.40."),
    dict(id="suez", name="Suez Canal and SUMED", xy=(53, 41),
         peak_oil_mbd=5.9, peak_src="eia_steo_chokepoints",
         peak_note="4Q25",
         basis="observed_peak",
         real_mt=SUEZ_CARGO_2023_MT, real_src="sca_2023",
         real_note="2023 cargo tonnage, the busiest year in the SCA's own "
                   "table (26,434 transits). The authority publishes what "
                   "passed, not what could pass, so this is observed traffic "
                   "and the basis says so. pemp_passages' '~100 transits per "
                   "day' would imply 36,500/yr against 2023's actual 26,434, "
                   "putting this ceiling at ~72% of the textbook throughput "
                   "maximum — conservative, and it avoids a "
                   "tonnes-per-transit assumption entirely.",
         modelled_share=0.255,
         share_note="From sca_2023's ship-type split (net tonnage): tankers "
                    "26.6% + LNG ships 5.9% + bulk carriers 18.8% = 51.2%, "
                    "which is an UPPER bound because tankers also carry "
                    "refined products and bulkers also carry ore and coal. "
                    "Argued down: crude is taken as half of tanker traffic "
                    "(Suez is a products artery) = 13.3%; grain as a third of "
                    "dry bulk (Suez bulk is grain-weighted but carries coal, "
                    "ore and fertiliser) = 6.3%; LNG maps 1:1 = 5.9%. Sum "
                    "25.5%. Conservative in one known direction: these are "
                    "shares of NET tonnage, and tankers and bulkers carry "
                    "more cargo per net ton than container ships do, so the "
                    "true cargo-tonnage share is higher than 0.255."),
    dict(id="bab_el_mandeb", name="Bab el-Mandeb", xy=(56, 50),
         peak_oil_mbd=5.4, peak_src="eia_steo_chokepoints",
         peak_note="4Q25",
         basis="observed_peak",
         non_oil_multiplier=1.5,
         non_oil_note="the Red Sea approach to Suez, so it carries "
                      "comparable mixed cargo",
         modelled_share=1.00,
         share_note="1.0 by construction — see Hormuz. No capacity study was "
                    "found for Bab el-Mandeb, so capacity_real is already the "
                    "three-commodity ceiling."),
    dict(id="panama", name="Panama Canal", xy=(25, 53),
         peak_oil_mbd=2.8, peak_src="eia_steo_chokepoints",
         peak_note="4Q25",
         basis="authority",
         real_mt=PANAMA_CAPACITY_MT, real_src="derived",
         real_note="The only genuine engineering ceiling of the six. "
                   "acp_ops_2512 states a maximum sustainable capacity of "
                   "36-38 vessels/day (midpoint 37) against December 2025's "
                   "actual 34.68/day. Panama's observed cargo tonnage comes "
                   "from pemp_passages' ~5% of global maritime trade against "
                   "Suez's ~15%, anchored on Suez's sourced 1,322.7 Mt = "
                   "440.9 Mt/yr, then scaled by 37/34.68 for the headroom the "
                   "authority says exists. Implies ~34.8 kt per transit, "
                   "which is sane for a Panamax and Neopanamax mix.",
         modelled_share=0.22,
         share_note="Sourced oil transit is 2.8 million b/d = 139.4 Mt/yr, or "
                    "29.6% of capacity_real, and that is crude plus products. "
                    "Panama's petroleum traffic is dominated by US Gulf "
                    "refined products and LPG rather than crude, so crude is "
                    "taken as a third of it (9.9%). Grain and LNG are "
                    "Panama's signature modelled cargoes — US Gulf to Asia on "
                    "both — and together they exceed the crude, adding "
                    "roughly 12 points. 0.22. THE LEAST ANCHORED SHARE OF THE "
                    "SIX: no ship-type or commodity split was found for "
                    "Panama, unlike Suez."),
    # M101: NOT A STRAIT. Canada's only Pacific crude outlet is one
    # terminal, and two sea lanes share it, so it is held as a shared
    # ceiling the way a strait is (the human's choice, 2026-12-30). It
    # gates crude only: the two crude lanes are the only ones tagged.
    dict(id="westridge", name="Westridge terminal (Canada, Pacific)",
         kind="terminal", xy=(23, 30),
         peak_oil_mbd=0.459, peak_src="transmountain_2025",
         peak_note="loaded at Westridge in 2025",
         basis="authority",
         real_mt=_staged_canada("Westridge"), real_src="transmountain_2025",
         real_note="the operator: Westridge Marine Terminal 'can export up "
                   "to 630,000 b/d'. A terminal's loading capacity, crude "
                   "only.",
         modelled_share=1.00,
         share_note="1.0 because the figure is already crude alone: nothing "
                    "else loads at this terminal and only crude lanes pass "
                    "it."),
    dict(id="bosphorus", name="Turkish Straits (Bosphorus)", xy=(53, 33),
         peak_oil_mbd=3.8, peak_src="eia_steo_chokepoints",
         peak_note="1Q25",
         basis="observed_peak",
         non_oil_multiplier=1.7,
         non_oil_note="the Black Sea grain corridor shares this water with "
                      "Russian and Caspian crude",
         modelled_share=1.00,
         share_note="1.0 by construction — see Hormuz. No capacity study was "
                    "found for the Turkish Straits, so capacity_real is "
                    "already the three-commodity ceiling."),
]


def capacity_real_of(cp):
    """The all-cargo ceiling, and how it was arrived at.

    Two routes in, by design. Where M6 found a real figure the chokepoint
    carries `real_mt` outright. Where it did not, the chokepoint keeps the
    number M1 derived — peak observed oil transit, grossed up for the non-oil
    cargo sharing the same water, plus headroom — RELABELLED rather than
    upgraded, and its modelled_share is 1.0 because that gross-up already did
    the share's job.
    """
    if "real_mt" in cp:
        return cp["real_mt"], cp["real_src"], cp["real_note"]
    oil_mtyr = cp["peak_oil_mbd"] * MBD_TO_MTYR
    value = oil_mtyr * cp["non_oil_multiplier"] * HEADROOM
    note = (f"NO REAL CEILING WAS FOUND FOR THIS PASSAGE. Peak observed oil "
            f"transit {cp['peak_oil_mbd']} million b/d ({cp['peak_note']}, "
            f"{cp['peak_src']}) converted to Mt/yr, times "
            f"{cp['non_oil_multiplier']} for the non-oil cargo sharing the "
            f"same water ({cp['non_oil_note']}), times {HEADROOM} headroom. "
            f"NOT an engineering capacity — this is already a "
            f"three-commodity ceiling, which is why modelled_share is 1.0.")
    return value, "derived", note

# --------------------------------------------------------------------------
# EDGES — shipping lanes and pipelines.
# --------------------------------------------------------------------------
# (from, to, distance_km, [chokepoints], commodities, note)
# Distances are great-circle-ish sea route estimates read off a world map,
# tagged `recollection`. Cost is derived from distance: a lane costs
# COST_PER_1000KM per tonne per 1,000 km, so routing preference is driven by
# real geography rather than invented numbers. Pipelines get an explicit
# capacity from a source where one exists.
COST_PER_1000KM = 1.0          # cost units per tonne per 1,000 km
PIPELINE_COST_FACTOR = 0.6     # pipelines are cheaper per tonne-km than sea

# M105: SEA freight is each cargo's own sourced 2025 rate, dollars a tonne
# per 1,000 km, read from the staged file (the human's choices at M103's
# stop). COST_PER_1000KM above is still what a rail lane pays and what the
# pipeline factor multiplies; neither has a source and both say so.
with open(os.path.join(ROOT, "data", "m103_staging", "freight.json"),
          encoding="utf-8") as _f:
    _FREIGHT_STAGED = json.load(_f)
SEA_RATE = dict(_FREIGHT_STAGED["chosen"]["per_1000km"])
_FREIGHT_SRC = {"crude_oil": ["opec_asb_2026_dirty_costs"],
                "grain": ["usda_gtor_2025q4", "usda_brazil_2025"],
                "lng": ["gecf_feature_2026_07"]}


def freight_block():
    ch = _FREIGHT_STAGED["chosen"]
    out = {"note": "What moving one tonne 1,000 km costs, in model cost "
                   "units read as 2025 US dollars. Each sea lane's "
                   "`cost_by_cargo` is its measured distance times the "
                   "cargo's rate here. " + ch["rule"] + " Chosen by the "
                   "human (" + ch["decided"] + "). Every route, its "
                   "source and the arithmetic: data/m103_staging/"
                   "freight.json, by tools/m103_freight.py.",
           "sea_per_1000km": {}}
    for c, rate in SEA_RATE.items():
        out["sea_per_1000km"][c] = q(
            rate, "derived",
            f"the mean of {ch['routes_used'][c]} sourced 2025 routes, each "
            f"dollars a tonne over its distance; sources: "
            + ", ".join(_FREIGHT_SRC[c]))
        out["sea_per_1000km"][c]["sources"] = list(_FREIGHT_SRC[c])
    out["pipeline_per_1000km"] = q(
        COST_PER_1000KM * PIPELINE_COST_FACTOR, "recollection",
        "UNSOURCED, kept by the human's choice (2027-01-01). Published "
        "tariffs (22 to 63 per 1,000 km, staged) repay the pipe and are "
        "not the cost of pumping one more tonne; charged, they emptied "
        "CPC and Atyrau-Samara in the M104 probe.")
    out["overland_per_1000km"] = q(
        COST_PER_1000KM, "recollection",
        "UNSOURCED: no rail tariff was found at M103.")
    return out


def by_cargo(comms, sea_km, land_cost, extra_by_cargo=None):
    """{cargo: q(cost)} for one lane: sea distance at the cargo's own rate,
    plus whatever part of the lane is not sea (a pipe, a railway)."""
    out = {}
    for c in comms:
        cost = sea_km / 1000.0 * SEA_RATE[c] + land_cost
        note = (f"{sea_km:.0f} km of sea / 1000 * {SEA_RATE[c]} "
                f"(freight.sea_per_1000km.{c})" if sea_km else "")
        if land_cost:
            note = (note + " + " if note else "") + f"{land_cost:.4f} overland"
        extra = (extra_by_cargo or {}).get(c)
        if extra:
            cost += extra[0]
            note += extra[1]
        out[c] = q(cost, "derived", note)
    return out
ALL = ("crude_oil", "lng", "grain")
LIQUID = ("crude_oil", "lng")

# M13 — WHAT AN OVERLAND LANE CAN PHYSICALLY CARRY.
# M1 gave every lane all three commodities and `mode: sea`, including the
# five the dataset itself describes as landlocked or overland (see NOT_SEA).
# Measured at M7 and again at M13, the cost of that shortcut is a 1,500 km
# rail-and-pipeline lane moving 109.4 Mt/yr of LNG from the United States
# into Canada — from which Canada, a country producing 2.2 Mt of LNG, then
# "exported" 111.7 Mt to Europe and Japan. The US LNG export business was
# happening from Canada, by rail.
#
# LNG is the commodity that cannot make the trip. An LNG cargo in this model
# is a refrigerated ship's cargo — a cryogenic tanker load — and the world's
# overland gas trade is PIPELINE GAS, a different product this model does not
# carry. Crude and grain genuinely do move by rail and pipe, so they stay,
# and which of the two survives is argued lane by lane in DATA_NOTES.md.
# This is a statement about physical mode, not a cost fudge.
OVERLAND = ("crude_oil", "grain")     # rail and pipe both move these
CRUDE_ONLY = ("crude_oil",)           # a crude pipeline corridor, nothing else

# EDGE CAPACITY: a sea lane has no meaningful ceiling of its own — the ocean
# is not the constraint, the chokepoint is, and that is modelled separately.
# So sea edges are uncapped (capacity None) and the squeeze lives entirely in
# the chokepoints, which is the whole thesis of the project.
#
# A PIPELINE is different: a steel tube with a stated throughput, and two of
# the ones that matter most have capacities from a real source.
#
# PIPELINES CARRY CRUDE ONLY. This is not a detail. The first build gave
# pipelines every commodity, and because pipelines also get a per-tonne-km
# discount, the solver promptly discovered it could push 96 Mt of LNG up the
# Canadian crude pipeline and out to Europe more cheaply than shipping it
# across the Atlantic directly. An oil pipeline does not carry liquefied gas
# or wheat. Restricting them fixes the physics and the exploit at once.
#
# Each entry below emits its OWN edge, separate from any sea lane between
# the same pair, with id "<from>__<to>__pipe".
#   (from, to, km, capacity_million_bbl_per_day, src, note)
PIPELINES = [
    # M101: TWO CORRECTIONS. (1) It ends at Yanbu on the Red Sea, not at
    # oman, so its oil still has a strait to pass. (2) Its ceiling is the
    # smallest link on the way to a ship: the pipe pumps 5 to 7 million
    # b/d, about 2 of that feeds Red Sea refineries, and Yanbu can load
    # about 4.5 (the human's rule: usable beats rated).
    ("saudi_arabia", "saudi_red_sea", 1200,
     _staged_rule("saudi_arabia__oman__pipe")[0], "argus_yanbu_2026",
     "Saudi East-West line (Petroline), Abqaiq to Yanbu. Ceiling: Yanbu's "
     "nominal loading capacity, about 4.5 million b/d (1.5 north terminal + "
     "3 south). The pipe itself is rated 5 (design) to 7 (stated, "
     "untested); the model's lane carries exports only, so what Yanbu can "
     "load is what binds. Replaces 5.0 million b/d ending at oman.", "mbd",
     dict(km_src=("egyptoilgas_sumed_2026", "the East-West line, 1,200 km"))),
    ("uae", "oman", 400, 1.8, "eia_hormuz",
     "UAE Fujairah pipeline, 1.8 million b/d, bypassing Hormuz"),
    # M58.5: THE RECOLLECTION WAS THE WRONG PIPE, and that is why it was
    # so far out. 1.6 Mb/d = 79.67 Mt/yr is almost exactly the ESPO TRUNK
    # line's 80 mtpa (Tayshet-Skovorodino, inside Russia) — but that
    # trunk feeds BOTH the China spur AND the Pacific port at Kozmino,
    # from which crude leaves by SEA. The pipeline that actually reaches
    # China is the Skovorodino-Mohe spur, and it is 30 mtpa.
    #
    # The model was therefore letting the whole ESPO system reach China
    # overland, and M57's demand correction pushed it to exactly that
    # ceiling — the lane ran SATURATED at 79.673 in the baseline, which
    # is what promoted this figure to the top of the M58 hunt list.
    #
    # WHY 30 AND NOT 40: Russia also pipes ~10 Mt/yr to China in TRANSIT
    # THROUGH KAZAKHSTAN, which is real Russia-to-China pipeline flow.
    # But that crude physically rides the Atasu-Alashankou line, which
    # this model caps separately at 17.5 (caspian__china__pipe), and the
    # graph has no russia->caspian edge to carry it. Adding it here
    # would invent capacity the ground does not have: 30 + 17.5 = 47.5
    # matches reality's direct-plus-shared total, where 40 + 17.5 would
    # not. The transit route is out of scope, stated rather than folded
    # into the wrong asset.
    ("russia", "china", 5800, 30.0, "gem_espo_2026",
     "Skovorodino-Mohe spur, 63 km, Transneft-Vostok, operating: the "
     "only crude pipeline from Russia into China. Replaces a "
     "recollection of 1.6 million b/d, which was the ESPO trunk's "
     "capacity rather than the China branch's.", "mtyr"),
    # M57: the one lane capacity the M56 hunt landed at primary tier.
    # KazTransOil, the operator, on the line's 20th year: "the actual
    # throughput capacity of the Atasu-Alashankou trunk oil pipeline
    # reached 17.5 million tonnes of crude oil per year". The 20 Mt/yr
    # often quoted is the DESIGN aspiration, not what the line does. This
    # is BELOW the 19.92 the recollection carried and below what the
    # baseline was pushing through it, so it re-baselines the world —
    # tabled in DATA_NOTES M57 rather than absorbed quietly.
    ("caspian", "china", 4500, 17.5, "kaztransoil_2026",
     "Atasu-Alashankou actual throughput capacity, from the operator's "
     "own press release. Replaces a recollection of 0.4 million b/d "
     "(19.92 Mt/yr), which the baseline was sitting exactly on.", "mtyr"),
    # M58.7: THIS RECOLLECTION WAS RIGHT, and saying so is the point.
    # After two remembered ceilings turned out to be badly wrong in the
    # same way (M58.5's ESPO trunk, M58.6's Baltic terminals — both a
    # pipeline-to-PORT read as a pipeline-to-DESTINATION), the third
    # checks out: Azerbaijan's Ministry of Energy gives BTC's capacity
    # as 1.2 million b/d, the figure the recollection carried. The VALUE
    # does not move; the TIER does, which is the whole job.
    #
    # And BTC does not repeat the port error even though it ends at the
    # Ceyhan marine terminal, because the pipe genuinely crosses into
    # Türkiye — the destination node IS the country it reaches. Crude
    # that carries on by sea leaves over Türkiye's own sea lanes, which
    # the model already has.
    #
    # GRADE CAVEAT: BTC carries Azeri Light and Shah Deniz condensate,
    # both lighter than the 7.33 bbl/t global factor this dataset
    # converts with, so the tonnage is ~3% high. Left on the standard
    # factor deliberately — the conversion note already documents that
    # grade spread, and a bespoke factor for one lane would break the
    # consistency that makes every other figure comparable.
    # M101: two official figures disagree (Azerbaijan's ministry 1.2
    # million b/d = 59.8 Mt; BOTAS, which operates the Turkish section,
    # 50 Mt/yr). The human's rule takes the lower, usable one.
    ("caspian", "turkey", 1800,
     _staged_rule("caspian__turkey__pipe")[0], "botas_crude",
     "Baku-Tbilisi-Ceyhan, 1,768 km: Caspian crude to the Mediterranean. "
     "BOTAS gives 50 Mt/yr; Azerbaijan's energy ministry gives 1.2 million "
     "b/d (59.8 Mt, azmoe_btc_2026), which the dataset carried until M101. "
     "Best year actually carried: 34.9 Mt (2018).", "mtyr"),
    # M101: THE MISSING PIPES. Until now Baku-Ceyhan stood in for every one
    # of them and ran full in the ordinary year.
    ("caspian", "europe_med", 1511,
     _staged_rule("Caspian Pipeline Consortium (CPC)")[0],
     "kaztransoil_ar_2025",
     "Caspian Pipeline Consortium: Tengiz to Novorossiysk, then by tanker "
     "through the Bosphorus. Capacity of the Kazakh section, 72.5 Mt/yr "
     "(the whole line is rated 83). The main way out for the caspian "
     "node's oil: 64.8 Mt of Kazakh oil in 2025.", "mtyr",
     dict(cps=["bosphorus"], sea_leg=("russia", "europe_med"),
          km_src=("tass_cpc_2025", "the CPC line, 1,511 km"))),
    ("caspian", "russia", 700,
     _staged_rule("Atyrau-Samara")[0], "kaztransoil_ar_2025",
     "Atyrau-Samara: Kazakh crude into Russia's own system. Capacity 17.5 "
     "Mt/yr; carried 11.1 Mt in 2025.", "mtyr"),
    ("iraq", "turkey", 986,
     _staged_rule("Iraq-Turkey (Kirkuk-Ceyhan / Silopi-Ceyhan)")[0],
     "botas_crude",
     "Iraq-Turkey line to Ceyhan: a way out of Iraq that does not pass "
     "Hormuz. Ceiling: the best year it ever carried (2019, 194.08 million "
     "bbl = 26.5 Mt). The Turkish section is rated 70.9 Mt/yr, far above "
     "anything the Iraqi half has delivered; it carried 2.7 Mt in 2025.",
     "mtyr", dict(km_src=("enerji_tr_maps", "the Iraq-Turkey line, 986 km"))),
    ("iran", "oman", 1000,
     _staged_rule("Goreh-Jask")[0], "eia_hormuz",
     "Goreh-Jask: Iranian crude to Iran's own coast outside Hormuz, drawn "
     "to oman as the other two bypasses are. Ceiling: the EIA's effective "
     "capacity, about 300,000 b/d (reported capacity 1 million b/d; the "
     "IEA calls it effectively non-operational).", "mbd",
     dict(km_src=("ogme_bypass_2026",
                  "Goreh-Jask, 'more than 1,000 km'; carried as 1,000"))),
    # SUMED runs beside the Suez Canal, Ain Sukhna to Sidi Kerir. The lane
    # here stands for the whole trip from Yanbu to the Mediterranean by
    # that way, so it is PRICED AS THE CANAL LANE BESIDE IT, and charged
    # the canal's crude toll. That charge is an ASSUMPTION (the human's
    # choice, 2026-12-31): SUMED's tariff is not public, and a free pipe
    # beside a tolled canal carried 124 Mt in the probe.
    ("saudi_red_sea", "europe_med", 320,
     _staged_rule("SUMED")[0], "eia_chokepoints",
     "SUMED, Ain Sukhna to Sidi Kerir: 2.5 million b/d of crude past the "
     "canal. Carried about 1 million b/d in 2025. Shuts with the canal in "
     "the suez_closed scenario.", "mbd",
     dict(beside_canal="suez",
          km_src=("egyptoilgas_sumed_2026", "SUMED's twin lines, 320 km"))),
    # M58.8: the last recollection ceiling, and the ENDPOINT TEST pays
    # off a third time — this time by explaining what to LEAVE OUT.
    #
    # Canada's total takeaway capacity from the WCSB is ~5.22 million
    # b/d (CER), and using that would have repeated M58.5/M58.6's error
    # in its purest form: Trans Mountain's 890 Mb/d runs to the BC coast
    # — the Westridge MARINE TERMINAL and the Burnaby refinery — so most
    # of it never crosses into the United States at all. A
    # pipeline-to-port in the ORIGIN country, exactly as Kozmino and
    # Primorsk were.
    #
    # So this is the sum of the CER's own nameplate figures for the
    # lines that actually cross the border:
    #     Enbridge Mainline, ex-Gretna   3.220 MMb/d
    #     Keystone                       0.591
    #     Express (Hardisty -> Casper)   0.310
    #                                    -----
    #                                    4.121 MMb/d
    #
    # DELIBERATELY EXCLUDED: Trans Mountain's Puget Sound spur to the
    # Washington refineries, which does cross the border and is worth
    # roughly 240 Mb/d — but the CER does not publish its capacity in
    # text, and the figure reached only search-summary tier. The M56
    # rule holds: a ceiling is not set from a search summary. The
    # omission makes this ceiling CONSERVATIVE by ~6%, and the lane runs
    # at 35% so it changes no answer.
    #
    # The recollection (4.0) was in the right ballpark and, notably, did
    # NOT make the port error: 4.0 is well below total takeaway. Third
    # remembered pipeline ceiling examined, third one whose endpoints
    # were right.
    ("canada", "united_states", 1500, 4.121, "cer_pipelines_2026",
     "Sum of the Canada Energy Regulator's nameplate capacities for the "
     "three crude lines that cross into the US: Enbridge Mainline "
     "ex-Gretna 3.220 + Keystone 0.591 + Express 0.310 MMb/d. Excludes "
     "Trans Mountain, whose 890 Mb/d runs to the BC coast, and its "
     "Puget Sound spur, whose capacity the CER does not publish."),
    # M58.6: THE SAME TRAP AS ESPO, A SECOND TIME — and the old note
    # confessed it. "Residual Druzhba/BALTIC crude capacity" folded the
    # Baltic Pipeline System into a pipeline-to-Europe ceiling, but BPS
    # terminates at the MARITIME TERMINALS at Primorsk (BPS-1) and
    # Ust-Luga (BPS-2), where crude leaves by TANKER. That is the
    # Kozmino error wearing different geography: a pipeline-to-PORT
    # counted as a pipeline-to-DESTINATION. Baltic crude belongs on the
    # uncapped russia__europe_nw SEA lane, where the model already
    # carries it.
    #
    # What actually pipes into northwest Europe is the NORTHERN branch
    # of Druzhba (Belarus -> Poland -> Germany) at 49.8 mtpa, and the
    # southern branch through Ukraine at 16.7 — one sourced sentence,
    # so both are taken rather than leaving the same pipeline system
    # half-remembered. 49.8 + 16.7 = 66.5 mtpa, which is the 1.2-1.4
    # million b/d the same page gives for Druzhba as a whole.
    ("russia", "europe_nw", 2000, 49.8, "gem_druzhba_2026",
     "Druzhba NORTHERN branch (Belarus -> Poland -> Germany). Replaces "
     "a recollection of 1.5 million b/d that had folded in the Baltic "
     "Pipeline System, which runs to tanker terminals rather than into "
     "Europe.", "mtyr"),
    ("russia", "ukraine", 1000, 16.7, "gem_druzhba_2026",
     "Druzhba SOUTHERN branch (Belarus -> Ukraine -> Hungary, Slovakia, "
     "Czechia) — the reason Ukraine has refineries at all. Replaces a "
     "recollection of 0.3 million b/d from the same sourced sentence as "
     "the northern branch above.", "mtyr"),
]

# --------------------------------------------------------------------------
# PORTS — where each node's cargo actually enters the water (M7).
# --------------------------------------------------------------------------
# Read from the installed package rather than hard-coded, so the provenance
# tag can never drift from the version that actually produced the numbers.
try:
    import searoute as _searoute
    SEAROUTE_VERSION = _searoute.__version__
except ImportError:                                    # pragma: no cover
    SEAROUTE_VERSION = None
# A node is a country or region; a sea route needs a point. Each node gets one
# REPRESENTATIVE PORT, chosen by hand (that choice is judgement, and it is
# documented in DATA_NOTES) but with COORDINATES TAKEN FROM searoute's bundled
# port database, so the numbers are the tool's rather than recalled.
#
# Two choices here are load-bearing and must not be "tidied":
#   * UAE is Das Island and Qatar is Ras Laffan — both INSIDE the Gulf. Using
#     Fujairah for the UAE would route its crude around Hormuz, quietly
#     deleting the single most important chokepoint story in the project.
#   * Oman is Sohar, OUTSIDE Hormuz, which is exactly why the Saudi and UAE
#     bypass pipelines terminate there.
#
# Format: node -> (LOCODE, port name, lon, lat)
PORTS = {
    "united_states":  ("USHOU", "Houston",        -95.287,  29.746),
    "canada":         ("CAVAN", "Vancouver",     -123.149,  49.308),
    "mexico":         ("MXCOA", "Coatzacoalcos",  -94.416,  18.153),
    "brazil":         ("BRSSZ", "Santos",         -46.321, -23.974),
    "argentina":      ("ARROS", "Rosario",        -60.628, -32.963),
    "venezuela":      ("VEAMY", "Amuay",          -70.242,  11.815),
    "europe_nw":      ("NLRTM", "Rotterdam",        4.442,  51.904),
    "europe_med":     ("FRMRS", "Marseille",        5.355,  43.292),
    "norway":         ("NOMON", "Mongstad",         5.033,  60.817),
    "united_kingdom": ("GBIMM", "Immingham",       -0.174,  53.622),
    "ukraine":        ("UAODS", "Odessa",          30.731,  46.500),
    "russia":         ("RUNVS", "Novorossiysk",    37.782,  44.742),
    "turkey":         ("TRMER", "Mersin",          34.617,  36.793),
    "saudi_arabia":   ("SARTA", "Ras Tanura",      50.070,  26.709),
    "iraq":           ("IQUQR", "Umm Qasr",        47.950,  30.017),
    "iran":           ("IRBND", "Bandar Abbas",    56.283,  27.183),
    "kuwait":         ("KWMAA", "Mena Al Ahmadi",  48.144,  29.095),
    "uae":            ("AEDAS", "Das Island",      52.877,  25.148),
    "qatar":          ("QARLF", "Ras Laffan",      51.574,  25.915),
    "oman":           ("OMSOH", "Sohar",           56.750,  24.333),
    # M101: not in searoute's port list. Position from wiki_yanbu.
    "saudi_red_sea":  ("SAYNB", "Yanbu",           38.0619, 24.0894),
    "north_africa":   ("EGALY", "Alexandria",      29.895,  31.199),
    "west_africa":    ("NGBON", "Bonny",            7.158,   4.434),
    "east_africa":    ("KEMBA", "Mombasa",         39.666,  -4.068),
    "south_africa":   ("ZADUR", "Durban",          31.017, -29.867),
    "india":          ("INSIK", "Sikka",           69.907,  22.476),
    "china":          ("CNNGB", "Ningbo",         121.559,  29.872),
    "japan":          ("JPYOK", "Yokohama",       139.635,  35.458),
    "south_korea":    ("KRUSN", "Ulsan",          129.430,  35.497),
    "southeast_asia": ("SGSIN", "Singapore",      103.832,   1.239),
    "australia":      ("AUDAM", "Dampier",        116.727, -20.662),
    # caspian has no port: the Caspian Sea does not reach the ocean. See NOT_SEA.
}

# A country with more than one coast cannot be one point. Russia ships from
# the Black Sea, the Baltic AND the Pacific, and Canada from both seaboards;
# the dataset's own edge notes say which coast each lane leaves from, so the
# port follows the note rather than the country.
LANE_PORTS = {
    ("russia", "europe_nw"): {"russia": ("RUPRI", "Primorsk", 28.739, 60.333)},
    ("russia", "japan"):     {"russia": ("RUNJK", "Nakhodka", 132.883, 42.800)},
    ("canada", "europe_nw"): {"canada": ("CAHAL", "Halifax", -63.574, 44.626)},
}

# Ports whose position did NOT come from searoute's bundled list.
PORT_SRC = {"saudi_red_sea": ("wiki_yanbu",
                              "Yanbu, 24.0894 N 38.0619 E; searoute's "
                              "port list does not carry it")}

# A ceiling shared by lanes that is not a sea passage, so a sea-routing
# tool will never report it and that is not a disagreement.
TERMINALS = {"westridge"}

# Lanes that are NOT sea routes, by the dataset's own description. A
# sea-routing tool cannot measure them, so they keep their hand estimates and
# stay `recollection` — the same honest outcome as the eight pipelines. This
# is the expected result, not a gap to be closed by inventing numbers.
NOT_SEA = {
    "caspian__china":        "the Caspian is landlocked; this is pipeline and rail",
    "caspian__europe_med":   "the Caspian is landlocked; pipeline plus a short sea leg",
    "caspian__turkey":       "the Caspian is landlocked; the BTC pipeline corridor",
    "russia__china":         "the M1 note says 'overland rail and road'",
    "canada__united_states": "the M1 note says 'pipeline and rail'",
}

# --------------------------------------------------------------------------
# M58.9 — CEILINGS ON THE OVERLAND LANES
#
# The five overland lanes have carried NO capacity since M13 (fix-list item
# 9), and M56's absent-ceiling probe measured them as worth ~3.5x the six
# pipeline ceilings put together — the census could never see them, because
# an absent ceiling has no leaf to perturb. M58.5-M58.8 then sourced every
# pipeline ceiling, which made the gap worse rather than better: an uncapped
# rail corridor beside a capped pipe is an infinite bypass around it, and
# that is exactly what the caspian__china pair does.
#
# ONLY ONE LANE IS CAPPED HERE, and the reason is the rule this project has
# applied four times running: a ceiling is not set from a search summary.
# Corridor figures were found for all five, but only Kazakhstan-China's
# survived a DIRECT fetch. The other four are recorded as failed hunts in
# DATA_NOTES M58.9 with what was found and at what tier.
#
# THE SHARE PROBLEM, stated rather than solved. A rail corridor's capacity
# covers ALL freight — containers, ore, metals, coal — and this model carries
# three commodities. M8 met the same problem at the chokepoints and answered
# it with `capacity_real x modelled_share`, the share argued per chokepoint.
# NO SOURCED COMMODITY SPLIT was found for any of these corridors, so the
# share here is 1.0: the ceiling says our three commodities may use the WHOLE
# corridor, which OVERSTATES their access and is therefore generous. It is
# still a vast improvement on infinity, and the overstatement is on the face
# of the note rather than hidden. Narrowing it is a curation decision for the
# human, exactly as M8's shares were.
# M59 — ALL FIVE, AS ONE MILESTONE. M58.9 capped one lane and every
# displaced tonne went straight onto an uncapped neighbour; the human
# reverted it with the instruction "until you can source the rest", and
# this is the rest. Every figure below was fetched and read DIRECTLY;
# tiers are stated per lane; the failed hunts are in DATA_NOTES M59.
#
# THE SHARE IS 1.0 BY CONSTRUCTION on every lane but one. A rail corridor's
# capacity covers ALL freight and this model carries three commodities —
# the problem M8 met at the chokepoints and answered with
# `capacity_real x modelled_share`. No sourced commodity split was found
# for any corridor, so each ceiling lets crude and grain use the whole
# corridor, which OVERSTATES their access and is written at the edge. The
# exception is canada__united_states, whose figures are already
# commodity-specific. Narrowing the shares is a curation decision for the
# human, exactly as M8's were.
# M70 - THE SHARES, NARROWED AS A SET (the human's choice at M69's stop).
# M59 left four corridors at share 1.0 by construction; M69 fetched what
# actually crosses each, by commodity, from the operators and the national
# statistics offices (DATA_NOTES M69 (f)). The edge now carries the M8
# product - capacity = capacity_real x modelled_share - with the share
# DERIVED from observed throughput by commodity, never from a published
# capacity share (none exists), and argued per edge below. All four moved
# together and the baseline was re-frozen once (M58.9's lesson).
OVERLAND_SHARE = {
    "caspian__china": (
        0.04, "derived",
        "crude + grain are 3-4% of what crosses: KTZ reports OIL CARGO of "
        "322,800 t through Dostyk in Jan-Nov 2025 (ktz_dostyk_2025; ~0.35 "
        "Mt/yr) and GRAIN of 328 kt to China in Jan-May 2025 across both "
        "crossings (ktz_grain_2025; ~0.79 Mt/yr), against a corridor "
        "moving ~30 Mt/yr of everything (ore 6.2 Mt, containers, metals). "
        "(0.35 + 0.79) / 28 = 0.041, carried as 0.04 - the corridor's "
        "observed commodity mix, rounded up. Reality moves Kazakh crude to "
        "China by PIPELINE (caspian__china__pipe, 17.5)."),
    "caspian__europe_med": (
        0.517, "derived",
        "the rail leg narrowed to its oil-and-grain share, the pipeline "
        "leg kept whole: Georgia's railway carried 13.3 Mt of ALL freight "
        "in 2025 (geostat_rail_2025), of which coke and refined petroleum "
        "products were 36.4% and agricultural products ~3% (6.8% of "
        "incoming international freight); CRUDE PETROLEUM is not a "
        "reported category, so the share lets crude take the oil-products "
        "slots - an UPPER BOUND. (30 x 0.40 + 7.3 Baku-Supsa, crude only) "
        "/ 37.3 = 0.517. Before M70 the model routed 20.6 Mt of crude "
        "here, more than the railway's entire traffic."),
    "caspian__turkey": (
        0.38, "derived",
        "the BTK rail leg is Georgian transit continued into Turkiye: coke "
        "and refined petroleum products were 38.2% of Georgian TRANSIT "
        "freight in 2025 (geostat_rail_2025) and this lane carries crude "
        "only, so 0.38 - derived by extension, no BTK-specific split "
        "exists; all Georgian transit to Turkiye was ~0.83 Mt."),
    "russia__china": (
        0.12, "derived",
        "an UPPER BOUND: RZD's ten-month 2025 release (seanews_rzd_10m_2025) "
        "names coal 13.7, iron ore 7.4, timber 3.6, paper 1.6, fertiliser "
        "1.4 and oil-and-products 0.19 Mt of 31.6 Mt exported; the "
        "unnamed residual is 3.7 Mt. Oil + residual = 3.9 of 33.6 total = "
        "0.116, carried as 0.12 - everything crude or grain COULD be. "
        "Grain is not reported at all (a failed hunt, DATA_NOTES M69)."),
}

OVERLAND_CAPACITY = {
    "caspian__china": (
        28.0, "timesca_kz_rail_2026",
        "Kazakhstan-China rail, the two border crossings together: "
        "'Together with Dostyk, the two stations handle 28 million tons "
        "annually' (Dostyk-Alashankou + Khorgos-Altynkol); Dostyk alone "
        "has a 'current capacity of 20 million tons annually'. ALL-FREIGHT "
        "capacity, share 1.0 by construction — reality moves Kazakh crude "
        "to China by PIPELINE (caspian__china__pipe, 17.5), so letting "
        "this corridor carry crude at all overstates it. Reporting since "
        "puts 2025 volume at ~32 Mt and a Dec-2025 Dostyk upgrade at +40%, "
        "so this figure is likely STALE ON THE LOW SIDE; it is carried "
        "because it was fetched directly and the higher figures were not."),
    "caspian__turkey": (
        5.0, "aztransit_rail_2026",
        "Baku-Tbilisi-Kars railway, after the 2024 rebuild of its Georgian "
        "section: 'the annual freight capacity increased from 1 million to "
        "5 million tons'. All-freight, share 1.0 by construction. The BTC "
        "PIPELINE beside it is caspian__turkey__pipe and is not in this "
        "figure. The lane carries nothing in the baseline."),
    "caspian__europe_med": (
        37.3, "investingeorgia_2026",
        "The Caspian-to-Black-Sea corridor through Georgia: Georgian "
        "Railway ('currently has around 30 mln t/year capacity', all "
        "freight — the link every overland tonne from the Caspian to the "
        "Mediterranean must cross, whether or not it first crossed the "
        "Caspian by ferry) PLUS the Baku-Supsa pipeline to the Georgian "
        "coast ('150,000 barrels per day (20,000 tons/day)', "
        "azmoe_supsa_2026, = 7.3 Mt/yr, crude only). 30 + 7.3 = 37.3. The "
        "single-number ceiling lets grain use the pipe's 7.3, a small "
        "overstatement; 'around 30' is approximate, and a search-tier "
        "figure puts the binding rail section at 27. Baku-Supsa was "
        "reported idle from spring 2022 until SOCAR took it over in June "
        "2026 — physical capacity, so carried; the LP decides its use."),
    "russia__china": (
        43.9, "intermodalnews_rzd_2024",
        "'43.9 million tonnes of freight were transported by rail through "
        "border crossings on the Sino-Russian border and through Mongolia' "
        "in 2023 — an OBSERVED corridor total, all freight, both "
        "directions, basis observed_peak. NOT Russian Railways' 174 Mt "
        "'on connections with China', which includes rail-to-Pacific-PORT "
        "traffic that then sails — the Kozmino trap in a rail costume. "
        "CONSERVATIVE: the Amur bridge (Nizhneleninskoye-Tongjiang) has a "
        "designed 'maximum throughput of up to 20 million tons' "
        "(tass_amur_2022) and moved only 3 Mt in 2023, so the corridor's "
        "true capacity sits well above this observed figure; 2024 traffic "
        "was ~8% higher. Share 1.0 by construction."),
    "canada__united_states": (
        98.6544, "cer_crude_rail_2018",
        "COMMODITY-MATCHED, the one lane where the share problem does not "
        "arise: the most crude and grain Canada could put on rail in a "
        "year. Crude: the CER's 'approximately 1.2 million barrels per day "
        "(MMb/d) of crude rail loading capacity' in the WCSB = 59.7544 "
        "Mt/yr (loading capacity, basis authority). Grain: Statistics "
        "Canada's 2025 rail carloadings, wheat 31.1 Mt + other cereal "
        "grains 7.8 Mt = 38.9 Mt (statcan_rail_2025; OBSERVED loadings to "
        "all destinations, basis observed_peak — most goes to Canadian "
        "ports, so this bounds the US-bound share generously). Sum "
        "98.6544. Trucks are not in it; the lane runs at ~28% of this."),
}

# searoute's passage names -> this project's chokepoint ids. searoute also
# reports 'gibraltar' and 'northwest'; this model carries neither, so they are
# ignored rather than treated as a disagreement.
PASSAGE_MAP = {"ormuz": "hormuz", "malacca": "malacca", "suez": "suez",
               "babalmandab": "bab_el_mandeb", "panama": "panama",
               "bosporus": "bosphorus"}

# CANALS ARE A CHOICE; STRAITS ARE GEOGRAPHY. Where a lane's chokepoint list
# omits Suez or Panama that is DELIBERATE — those lanes exist precisely so
# that closing the canal has an alternative, and several say "around the Cape"
# in their note. So the canal is restricted when computing them, and the
# result is the route the lane actually means. Leaving this out let searoute
# send the Cape lanes through Suez, which collapsed them onto the canal routes
# and would have quietly deleted the Cape alternative from the model.
CANALS = {"suez": "suez", "panama": "panama"}


def sea_distance_km(frm, to, chokepoints):
    """Measured sea distance and the passages actually traversed.

    Returns (km, [chokepoint ids], from_port, to_port, [restrictions]).
    Raises if searoute is missing — a silent fall back to the old estimates
    would leave the dataset claiming `computed` for a recalled number.
    """
    import searoute  # build-time only; never imported by engine/

    ov = LANE_PORTS.get((frm, to), {})
    pa = ov.get(frm, PORTS[frm])
    pb = ov.get(to, PORTS[to])
    restrict = ["northwest"] + [sr_name for sr_name, ours in CANALS.items()
                                if ours not in set(chokepoints)]
    r = searoute.searoute([pa[2], pa[3]], [pb[2], pb[3]], units="km",
                          restrictions=restrict, return_passages=True)
    km = r["properties"]["length"]
    passages = r["properties"].get("traversed_passages") or []
    got = sorted({PASSAGE_MAP[p] for p in passages if p in PASSAGE_MAP})
    return km, got, pa, pb, [x for x in restrict if x != "northwest"]


EDGES = [
    # --- Persian Gulf outbound: everything squeezes through Hormuz -----
    ("saudi_arabia", "india", 2600, ["hormuz"], ALL, None),
    ("saudi_arabia", "china", 11000, ["hormuz", "malacca"], ALL, None),
    ("saudi_arabia", "japan", 12500, ["hormuz", "malacca"], ALL, None),
    ("saudi_arabia", "south_korea", 12000, ["hormuz", "malacca"], ALL, None),
    ("saudi_arabia", "europe_med", 6400, ["hormuz", "bab_el_mandeb", "suez"], ALL, None),
    ("saudi_arabia", "europe_nw", 11500, ["hormuz"], ALL,
     "around the Cape of Good Hope — the long way, no canal"),
    ("saudi_arabia", "united_states", 15000, ["hormuz"], ALL, None),
    ("iraq", "india", 2900, ["hormuz"], ALL, None),
    ("iraq", "china", 11300, ["hormuz", "malacca"], ALL, None),
    ("iraq", "europe_med", 6100, ["hormuz", "bab_el_mandeb", "suez"], ALL, None),
    ("iran", "china", 10800, ["hormuz", "malacca"], ALL, None),
    ("iran", "india", 2400, ["hormuz"], ALL, None),
    ("kuwait", "china", 11200, ["hormuz", "malacca"], ALL, None),
    ("kuwait", "japan", 12700, ["hormuz", "malacca"], ALL, None),
    ("uae", "china", 10500, ["hormuz", "malacca"], ALL, None),
    ("uae", "japan", 12000, ["hormuz", "malacca"], ALL, None),
    ("uae", "india", 2000, ["hormuz"], ALL, None),
    ("qatar", "india", 2300, ["hormuz"], ALL, None),
    ("qatar", "china", 10700, ["hormuz", "malacca"], ALL, None),
    ("qatar", "japan", 12200, ["hormuz", "malacca"], ALL, None),
    ("qatar", "south_korea", 11700, ["hormuz", "malacca"], ALL, None),
    ("qatar", "europe_nw", 11300, ["hormuz"], ALL, "via the Cape"),
    ("qatar", "europe_med", 6300, ["hormuz", "bab_el_mandeb", "suez"], ALL, None),
    # Gulf -> Southeast Asia direct. Singapore and the Malaysian refineries
    # take Gulf crude straight off a VLCC; leaving these lanes out at first
    # forced the entire Southeast Asian crude demand to relay through India,
    # which made India look like a 208 Mt/yr crude exporter. Distances are
    # consistent with the India legs (Hormuz -> Singapore is about 6,400 km,
    # which is also roughly Gulf -> Mumbai -> Singapore).
    ("saudi_arabia", "southeast_asia", 6400, ["hormuz", "malacca"], ALL, None),
    ("iraq", "southeast_asia", 6700, ["hormuz", "malacca"], ALL, None),
    ("iran", "southeast_asia", 6200, ["hormuz", "malacca"], ALL, None),
    ("kuwait", "southeast_asia", 6600, ["hormuz", "malacca"], ALL, None),
    ("uae", "southeast_asia", 5900, ["hormuz", "malacca"], ALL, None),
    ("qatar", "southeast_asia", 6100, ["hormuz", "malacca"], ALL, None),
    ("oman", "southeast_asia", 5500, ["malacca"], ALL,
     "outside Hormuz by geography"),
    # Oman sits OUTSIDE Hormuz — that is the whole point of Duqm/Salalah.
    ("oman", "india", 1900, [], ALL, "outside the strait by geography"),
    ("oman", "china", 10200, ["malacca"], ALL, None),
    ("oman", "europe_med", 5900, ["bab_el_mandeb", "suez"], ALL, None),
    # M101: out of Yanbu, where the Saudi East-West line ends. Crude only:
    # nothing else arrives there. East means Bab-el-Mandeb; north means
    # the canal (or SUMED, which is in PIPELINES).
    ("saudi_red_sea", "india", 4300, ["bab_el_mandeb"], CRUDE_ONLY, None),
    ("saudi_red_sea", "china", 11500, ["bab_el_mandeb", "malacca"],
     CRUDE_ONLY, None),
    ("saudi_red_sea", "japan", 13000, ["bab_el_mandeb", "malacca"],
     CRUDE_ONLY, None),
    ("saudi_red_sea", "south_korea", 12500, ["bab_el_mandeb", "malacca"],
     CRUDE_ONLY, None),
    ("saudi_red_sea", "southeast_asia", 7500, ["bab_el_mandeb", "malacca"],
     CRUDE_ONLY, None),
    ("saudi_red_sea", "europe_med", 3300, ["suez"], CRUDE_ONLY, None),
    ("saudi_red_sea", "europe_nw", 6800, ["suez"], CRUDE_ONLY, None),
    ("saudi_red_sea", "united_states", 12000, ["suez"], CRUDE_ONLY, None),
    # NOTE: the Hormuz bypass pipelines are NOT sea lanes and are generated
    # from PIPELINES above, not here. Sailing from Saudi Arabia to Oman
    # means going through Hormuz — which is exactly what the pipelines
    # exist to avoid, so modelling them as sea lanes would erase the point.
    # --- Russia and the Caspian ---------------------------------------
    ("russia", "china", 5800, [], OVERLAND,
     "overland rail and road. NO LNG (M13): the Russia-China gas trade is "
     "Power-of-Siberia pipeline gas, a product this model does not carry; "
     "Russian LNG reaches Asia by sea and keeps doing so here"),
    # M7: bosphorus added. Russia's Black Sea port is Novorossiysk, so this
    # lane physically transits the Bosphorus before Suez. searoute reports
    # the passage; the M1 list simply missed it.
    ("russia", "india", 12000, ["bosphorus", "suez", "bab_el_mandeb"], ALL, None),
    ("russia", "europe_nw", 2000, [], ALL, "Baltic and pipeline"),
    ("russia", "turkey", 1100, ["bosphorus"], ALL, None),
    # M7: suez removed. Novorossiysk -> Alexandria is Black Sea to
    # Mediterranean: through the Bosphorus, then done. Suez leads the wrong
    # way, to the Red Sea. The M1 list over-assigned it.
    ("russia", "north_africa", 3000, ["bosphorus"], ALL, None),
    ("russia", "japan", 2500, [], LIQUID, "Sakhalin, Pacific-facing"),
    ("caspian", "china", 4500, [], OVERLAND,
     "overland pipeline and rail. NO LNG (M13): the Caspian basin has no "
     "liquefaction, so there is no cargo to load; Central Asian gas reaches "
     "China as pipeline gas"),
    ("caspian", "europe_med", 3500, ["bosphorus"], OVERLAND,
     "pipeline to a Black Sea port, then a short sea leg through the "
     "Bosphorus. NO LNG (M13): the Caspian basin has no liquefaction"),
    ("caspian", "turkey", 1800, [], CRUDE_ONLY,
     "BTC-style pipeline to the Med. CRUDE ONLY (M13): the dataset's own "
     "description of this lane is a crude pipeline, and nothing else rides "
     "in the tube"),
    ("ukraine", "north_africa", 2200, ["bosphorus"], ("grain",), None),
    ("ukraine", "europe_med", 2000, ["bosphorus"], ALL,
     "Black Sea shipping carries oil products as well as grain"),
    ("ukraine", "southeast_asia", 11000, ["bosphorus", "suez", "bab_el_mandeb", "malacca"], ("grain",), None),
    ("ukraine", "china", 12000, ["bosphorus", "suez", "bab_el_mandeb", "malacca"], ("grain",), None),
    # --- The Atlantic basin -------------------------------------------
    ("united_states", "europe_nw", 6500, [], ALL, None),
    ("united_states", "europe_med", 7500, [], ALL, None),
    ("united_states", "japan", 16000, ["panama"], ALL, None),
    ("united_states", "china", 16500, ["panama"], ALL, None),
    ("united_states", "south_korea", 16200, ["panama"], ALL, None),
    ("united_states", "india", 14000, [], ALL, "via the Cape or Suez-free"),
    ("united_states", "mexico", 2000, [], ALL, None),
    ("united_states", "north_africa", 8000, [], ALL, None),
    ("united_states", "southeast_asia", 17000, ["panama"], ALL, None),
    ("canada", "united_states", 1500, [], OVERLAND,
     "pipeline and rail. NO LNG (M13): Canada-US gas trade is pipeline gas, "
     "not cryogenic cargo. Before this line existed the solver railed "
     "109.4 Mt/yr of US LNG into Canada and shipped it back out again"),
    # M101: CANADA'S CRUDE REACHES A TANKER IN TWO PLACES ONLY. Until now
    # these three lanes had no ceiling and the model shipped 122 Mt of
    # Canadian crude by sea against 43 Mt of real outlets. Crude now has
    # its own lane beside each: the two Pacific ones share the Westridge
    # terminal, the Atlantic one is capped at what the Newfoundland
    # platforms produce. Gas and grain keep the old lanes.
    ("canada", "japan", 8000, [], ("lng", "grain"), "Pacific coast"),
    ("canada", "china", 9000, [], ("lng", "grain"), None),
    ("canada", "europe_nw", 5500, [], ("lng", "grain"), None),
    ("canada", "japan", 8000, ["westridge"], CRUDE_ONLY,
     "crude from the Westridge terminal, Pacific coast", dict(suffix="__crude")),
    ("canada", "china", 9000, ["westridge"], CRUDE_ONLY,
     "crude from the Westridge terminal, Pacific coast", dict(suffix="__crude")),
    ("canada", "europe_nw", 5500, [], CRUDE_ONLY,
     "crude from the Newfoundland offshore platforms",
     dict(suffix="__crude",
          capacity=(_staged_canada("Newfoundland"), "cer_nl_offshore_2026",
                    "Newfoundland offshore production, about 240 thousand "
                    "b/d in 2025: the only Canadian crude that reaches an "
                    "Atlantic tanker. A lane's ceiling, crude only."))),
    ("brazil", "china", 19000, [], ALL, "around the Cape"),
    ("brazil", "europe_nw", 9000, [], ALL, None),
    ("brazil", "united_states", 7000, [], ALL, None),
    ("brazil", "north_africa", 7500, [], ALL, None),
    ("brazil", "southeast_asia", 17000, [], ALL, None),
    ("argentina", "brazil", 2000, [], ALL, None),
    ("argentina", "china", 19500, [], ALL, None),
    ("argentina", "north_africa", 9500, [], ALL, None),
    ("argentina", "southeast_asia", 17500, [], ALL, None),
    ("venezuela", "united_states", 3000, [], ALL, None),
    ("venezuela", "china", 17000, ["panama"], ALL, None),
    ("venezuela", "europe_nw", 7500, [], ALL, None),
    # --- Africa and Europe --------------------------------------------
    ("west_africa", "europe_nw", 6000, [], ALL, None),
    ("west_africa", "china", 15000, [], ALL, "around the Cape"),
    ("west_africa", "india", 11000, [], ALL, None),
    ("west_africa", "united_states", 8500, [], ALL, None),
    ("north_africa", "europe_med", 1500, [], ALL, "short Mediterranean hop"),
    ("north_africa", "europe_nw", 3000, [], ALL, None),
    ("east_africa", "india", 4500, [], ALL, None),
    ("east_africa", "north_africa", 3000, ["bab_el_mandeb", "suez"], ALL, None),
    ("south_africa", "east_africa", 4000, [], ALL, None),
    ("south_africa", "china", 12000, [], ALL, None),
    ("norway", "europe_nw", 1200, [], ALL, None),
    ("norway", "united_kingdom", 900, [], ALL, None),
    ("united_kingdom", "europe_nw", 600, [], ALL, None),
    ("europe_nw", "europe_med", 2500, [], ALL, None),
    ("europe_nw", "turkey", 4000, [], ALL, None),
    ("europe_med", "turkey", 1500, [], ALL, None),
    ("europe_med", "north_africa", 1400, [], ALL, None),
    # --- Asia-Pacific --------------------------------------------------
    ("australia", "china", 8000, [], ALL, None),
    ("australia", "japan", 7000, [], ALL, None),
    ("australia", "south_korea", 7500, [], ALL, None),
    # M7: malacca removed. North-west Australia (Dampier) to north-west
    # India (Sikka) crosses the open Indian Ocean; Malacca is thousands of km
    # off that track. The M1 list over-assigned it, which overstated Malacca's
    # utilization and would have wrongly stranded this lane in a closure.
    ("australia", "india", 8500, [], ALL, None),
    ("australia", "southeast_asia", 5000, [], ALL, None),
    ("southeast_asia", "china", 3500, [], ALL, None),
    ("southeast_asia", "japan", 5000, [], ALL, None),
    ("southeast_asia", "south_korea", 4500, [], ALL, None),
    ("southeast_asia", "india", 3800, ["malacca"], ALL, None),
    ("india", "china", 8000, ["malacca"], ALL, None),
    ("china", "japan", 2000, [], ALL, None),
    ("china", "south_korea", 1000, [], ALL, None),
    ("japan", "south_korea", 1000, [], ALL, None),
]


def build():
    commodities = [
        {"id": "crude_oil", "name": "Crude oil", "unit": "Mt_per_year"},
        {"id": "lng", "name": "Liquefied natural gas", "unit": "Mt_per_year"},
        {"id": "grain", "name": "Grain (wheat + corn)", "unit": "Mt_per_year"},
    ]

    chokepoints = []
    for cp in CHOKEPOINTS:
        oil_mtyr = cp["peak_oil_mbd"] * MBD_TO_MTYR
        real, real_src, real_note = capacity_real_of(cp)
        share = cp["modelled_share"]
        assert cp["basis"] in ALLOWED_CAPACITY_BASES, (
            f"{cp['id']}: capacity_basis {cp['basis']!r} is not one of "
            f"{ALLOWED_CAPACITY_BASES}")
        assert 0.0 < share <= 1.0, (
            f"{cp['id']}: modelled_share {share} must be a fraction of "
            "capacity_real, greater than zero and at most one")
        chokepoints.append({
            "id": cp["id"],
            "name": cp["name"],
            # M101: "strait" for a passage of water, "terminal" for a
            # loading terminal held as a shared ceiling. The engine treats
            # both alike; the health checks and the map do not.
            "kind": cp.get("kind", "strait"),
            "xy": list(cp["xy"]),
            # What KIND of ceiling capacity_real is. Not the same claim as
            # its `src`, which says how the number was made.
            "capacity_basis": cp["basis"],
            "capacity_real": q(real, real_src, real_note),
            "modelled_share": q(share, "derived", cp["share_note"]),
            # What the solver actually consumes. Always the product, so the
            # number on screen can always be taken apart into its two halves.
            "capacity": q(real * share, "derived",
                          f"capacity_real {real:,.1f} Mt/yr x modelled_share "
                          f"{share:g} = {real * share:,.1f} Mt/yr. Basis: "
                          f"{cp['basis']}. See DATA_NOTES.md for the argument "
                          f"behind the share."),
            "observed_oil_transit": q(oil_mtyr, cp["peak_src"], cp["peak_note"]),
        })

    node_ids = {n["id"] for n in NODES}
    cp_ids = {c["id"] for c in CHOKEPOINTS}

    edges = []
    for entry in EDGES:
        frm, to, km, cps, comms, note = entry[:6]
        extra = entry[6] if len(entry) > 6 else {}
        assert frm in node_ids, f"edge from unknown node {frm}"
        assert to in node_ids, f"edge to unknown node {to}"
        for c in cps:
            assert c in cp_ids, f"edge {frm}->{to} names unknown chokepoint {c}"
        is_pipeline = False
        factor = 1.0
        eid = f"{frm}__{to}" + extra.get("suffix", "")
        mode = "sea"

        # M7: measure the lane instead of estimating it, unless it is one of
        # the five the dataset itself says is not a sea route.
        if eid in NOT_SEA:
            dist = q(km, "recollection",
                     "kept as a map estimate: " + NOT_SEA[eid]
                     + " — a sea-routing tool cannot measure it")
            # M13: and it is not a sea lane, so stop calling it one. `mode`
            # was "sea" for all five of these from M1, which is what let the
            # solver put seaborne cargo on a railway. The commodity list is
            # the restriction that bites; the mode is the reason for it, on
            # the record, in the dataset.
            mode = "overland"
        else:
            measured, got, pa, pb, restrict = sea_distance_km(frm, to, cps)
            disagree = sorted((set(cps) - TERMINALS) ^ set(got))
            note = (f"{pa[1]} ({pa[0]}) to {pb[1]} ({pb[0]}), "
                    f"searoute {SEAROUTE_VERSION}"
                    + (f", avoiding {'/'.join(restrict)}" if restrict else "")
                    + f"; map estimate was {km} km")
            if disagree:
                note += f"; passage disagreement on {disagree}"
            dist = q(measured, f"computed:searoute@{SEAROUTE_VERSION}", note)
            km = measured          # cost follows the measured distance

        cost = km / 1000.0 * COST_PER_1000KM * factor
        edge = {
            "id": eid,
            "from": frm,
            "to": to,
            "distance_km": dist,
            "cost": q(cost, "derived",
                      f"{km} km / 1000 * {COST_PER_1000KM}"
                      + (f" * {PIPELINE_COST_FACTOR} (pipeline)"
                         if is_pipeline else "")),
            "chokepoints": list(cps),
            "commodities": list(comms),
            "mode": mode,
        }
        # M105: what the lane charges each cargo. `cost` above is the
        # pre-M105 single figure, kept for the record; NOTHING prices a
        # tonne from it while cost_by_cargo covers every cargo the lane
        # carries (a test holds that).
        edge["cost"]["note"] += ("; SUPERSEDED at M105 by cost_by_cargo, "
                                 "kept as the old one-rate figure")
        if mode == "sea":
            edge["cost_by_cargo"] = by_cargo(comms, km, 0.0)
        else:
            edge["cost_by_cargo"] = by_cargo(comms, 0.0, cost)
        # Uncapped by design — the ocean is not the constraint. See PIPELINES.
        # M58.9: except the overland lanes for which a corridor capacity was
        # sourced; see OVERLAND_CAPACITY.
        if eid in OVERLAND_CAPACITY:
            mt, cap_src, cap_note = OVERLAND_CAPACITY[eid]
            if eid in OVERLAND_SHARE:
                # M70: the M8 product on an overland edge. capacity_real is
                # the sourced all-freight corridor; modelled_share the
                # argued slice; capacity their product, which the loader
                # checks exactly as it checks a chokepoint's.
                share, share_src, share_note = OVERLAND_SHARE[eid]
                edge["capacity_real"] = oil_annual_mt(mt, cap_src, cap_note)
                edge["modelled_share"] = q(share, share_src, share_note)
                edge["capacity"] = oil_annual_mt(
                    round(mt * share, 4), "derived",
                    f"capacity_real {mt} Mt/yr x modelled_share {share} "
                    f"(M70; see both fields)")
            else:
                edge["capacity"] = oil_annual_mt(mt, cap_src, cap_note)
        elif "capacity" in extra:
            # M101: a sea lane out of one terminal has that terminal's
            # ceiling. Everywhere else the ocean is not the constraint.
            edge["capacity"] = oil_annual_mt(*extra["capacity"])
        else:
            edge["capacity"] = None
        if note:
            edge["note"] = note
        edges.append(edge)

    # Pipelines are their own edges: crude only, discounted per tonne-km,
    # and carrying a real throughput ceiling.
    for entry in PIPELINES:
        frm, to, km, cap, src, why = entry[:6]
        unit = entry[6] if len(entry) > 6 else "mbd"
        assert frm in node_ids, f"pipeline from unknown node {frm}"
        assert to in node_ids, f"pipeline to unknown node {to}"
        extra = entry[7] if len(entry) > 7 else {}
        cost = km / 1000.0 * COST_PER_1000KM * PIPELINE_COST_FACTOR
        cost_note = (f"{km} km / 1000 * {COST_PER_1000KM} * "
                     f"{PIPELINE_COST_FACTOR} (pipelines are cheaper per "
                     f"tonne-km than sea freight)")
        pipe_cost, sea_km, extra_c = cost, 0.0, None
        if "sea_leg" in extra:
            # M101: a pipe to a port, then a ship. The sea leg is measured
            # like any sea lane and charged the sea rate.
            a, b = extra["sea_leg"]
            leg, _got, pa, pb, _r = sea_distance_km(a, b, extra["cps"])
            cost += leg / 1000.0 * COST_PER_1000KM
            sea_km = leg
            cost_note += (f", plus the sea leg {pa[1]} to {pb[1]}, "
                          f"{leg:.0f} km / 1000 * {COST_PER_1000KM}")
        if "beside_canal" in extra:
            # M101: priced as the canal lane beside it, plus the canal's
            # crude toll. See the SUMED entry in PIPELINES.
            canal = extra["beside_canal"]
            sea, _got, pa, pb, _r = sea_distance_km(frm, to, [canal])
            toll = CANAL_TOLL[canal]["crude_oil"]
            cost = sea / 1000.0 * COST_PER_1000KM + toll
            pipe_cost, sea_km = 0.0, sea
            extra_c = {"crude_oil": (toll, f" + {toll} a tonne, the canal's "
                                           f"crude toll both ways. THE "
                                           f"CHARGE IS AN ASSUMPTION: this "
                                           f"pipe's tariff is not public.")}
            cost_note = (f"priced as the canal lane beside it: {pa[1]} to "
                         f"{pb[1]}, {sea:.0f} km / 1000 * {COST_PER_1000KM}, "
                         f"plus {toll} a tonne, the canal's crude toll. THE "
                         f"CHARGE IS AN ASSUMPTION: this pipe's tariff is "
                         f"not public.")
        km_src, km_note = extra.get(
            "km_src", ("recollection",
                       "pipeline length estimated from a world map"))
        edges.append({
            "id": f"{frm}__{to}__pipe",
            "from": frm,
            "to": to,
            "distance_km": q(km, km_src, km_note),
            "cost": q(cost, "derived", cost_note + "; SUPERSEDED at M105 "
                      "by cost_by_cargo, kept as the old one-rate figure"),
            "cost_by_cargo": by_cargo(["crude_oil"], sea_km, pipe_cost,
                                      extra_c),
            "chokepoints": list(extra.get("cps", [])),
            "commodities": ["crude_oil"],
            "mode": "pipeline",
            "capacity": (oil(cap, src, why) if unit == "mbd"
                         else oil_annual_mt(cap, src, why)),
            "note": why,
        })

    crude_block = crude_tranches()          # M19.5: one global structure
    nodes_out = []
    for n in NODES:
        cons = dict(n["consumption"])
        rec = {
            "id": n["id"],
            "name": n["name"],
            "xy": list(n["xy"]),
            "production": n["production"],
            "consumption": cons,
        }
        # M18: the demand-side value structure, where the evidence supports
        # one. Nodes without a tranche block keep the uniform penalty — the
        # asymmetry is deliberate (Phase 4 kickoff: evidence-led coverage).
        # M19.5: crude's structure is GLOBAL (world-level anchors), so it
        # attaches to every node that consumes crude at all; the LNG blocks
        # stay per-node. The gate is the SCALED consumption this record
        # actually carries, because the loader rightly refuses a value
        # structure on demand that does not exist.
        tr = dict(n.get("tranches", {}))
        if cons["crude_oil"]["value"] > 0:
            tr["crude_oil"] = crude_block
        if tr:
            rec["tranches"] = tr
        # M24: what this node holds back and can release later. Crude and
        # grain only — see LNG_STORAGE_NOTE for why LNG holds nothing and
        # why that is a finding rather than a default.
        st = stores_for(n["id"])
        if st:
            rec["stores"] = st
        # M31: the seasons, where the sources support them — see the
        # profile builders for why each node has (or pointedly lacks) one.
        if n["id"] in PRODUCTION_PROFILES:
            rec["production_profile"] = PRODUCTION_PROFILES[n["id"]]
        if n["id"] in CONSUMPTION_PROFILES:
            rec["consumption_profile"] = CONSUMPTION_PROFILES[n["id"]]
        # M7: the representative port every sea distance was measured from.
        # Stored rather than left in the build script, because a later phase
        # that wants real geography needs it and should not have to re-derive
        # it. `xy` stays what it always was — schematic map position, not
        # geography — and the two must not be confused.
        p = PORTS.get(n["id"])
        if p and n["id"] in PORT_SRC:
            psrc, pnote = PORT_SRC[n["id"]]
            rec["port"] = {"locode": p[0], "name": p[1],
                           "lon": q(p[2], psrc, pnote),
                           "lat": q(p[3], psrc, pnote)}
        elif p:
            rec["port"] = {
                "locode": p[0], "name": p[1],
                "lon": q(p[2], f"computed:searoute@{SEAROUTE_VERSION}",
                         f"{p[1]} ({p[0]}) from searoute's bundled port "
                         f"database; which port represents this node is a "
                         f"documented judgement, the coordinates are not"),
                "lat": q(p[3], f"computed:searoute@{SEAROUTE_VERSION}",
                         f"{p[1]} ({p[0]}) from searoute's bundled port "
                         f"database"),
            }
        nodes_out.append(rec)

    world = {
        "schema_version": 1,
        "name": "Chokepoint world dataset",
        "baseline_year": 2025,
        "baseline_note":
            "Calendar year 2025 — the last complete undisrupted year in the "
            "sources. The 2026 Persian Gulf disruption visible in EIA STEO "
            "(Aug 2026) is deliberately NOT in the baseline; it becomes a "
            "validation scenario at M3.",
        "unit": "Mt_per_year",
        # M24: the horizon, in periods. The dataset stays ANNUAL whatever
        # this is — dividing by twelve is the solver's job — so setting it
        # to 1 reproduces the pre-clock world bit for bit.
        "periods": PERIODS,
        # M31: which real month period 1 is. Every phase-sensitive number
        # — profiles, store openings — is checked against this one clock;
        # see CALENDAR_ORIGIN for why December 2025 and nothing else.
        "calendar_origin": CALENDAR_ORIGIN,
        "lng_storage": LNG_STORAGE_NOTE,
        "built": "2026-08-26",
        "sources": SOURCES,
        "conversions": CONVERSIONS_NOTE,
        "war_risk": WAR_RISK,
        "canal_tolls": canal_tolls_block(),
        "freight": freight_block(),
        "crude_demand_basis": {
            "value": round(CRUDE_DEMAND_BASIS, 4),
            "src": "derived",
            "note": "fuel use to crude, from two sourced world totals. Since "
                    "M97 it scales only the fuel use that legal stock "
                    "requirements count; crude demand is refinery intake, "
                    "already in crude.",
        },
        "commodities": commodities,
        "nodes": nodes_out,
        "edges": edges,
        "chokepoints": chokepoints,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(world, f, indent=2, ensure_ascii=False)
        f.write("\n")

    # A quick provenance census — the number that matters for honesty.
    tiers = {}

    def walk(obj):
        if isinstance(obj, dict):
            if "src" in obj and "value" in obj:
                tiers[obj["src"]] = tiers.get(obj["src"], 0) + 1
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(world)
    total = sum(tiers.values())
    print(f"wrote {OUT}")
    print(f"  {len(world['nodes'])} nodes, {len(edges)} edges, "
          f"{len(chokepoints)} chokepoints")
    print(f"  {total} quantities by provenance tier:")
    for src, n in sorted(tiers.items(), key=lambda kv: -kv[1]):
        kind = ("SOURCED" if src in SOURCES or src.split(":")[0] in SOURCES
                else src.upper())
        print(f"    {n:5d}  {src:35s} {kind}")
    return world


if __name__ == "__main__":
    build()
