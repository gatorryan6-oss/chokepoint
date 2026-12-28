"""M99 -- the pipes and rails hunt, staged and tabled. Wired into NOTHING.

    python tools/m99_pipes.py            write data/m99_staging/pipes.json, print the table
    python tools/m99_pipes.py --check    read the staged file and re-check it against the dataset

Every figure below was read this session (2026-12-28), either on a page
fetched whole ("fetched") or in the excerpt a web search returned for that
address ("search_excerpt" -- the weaker tier, and labelled so).  Nothing here
is a recollection.  Tonnes are barrels a day x the dataset's own conversion.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "m99_staging" / "pipes.json"
RETRIEVED = "2026-12-28"

SOURCES = {
 "eia_hormuz": {"tier": "fetched", "url": "https://www.eia.gov/todayinenergy/detail.php?id=65504",
   "says": "East-West 5 million b/d, Abqaiq to Yanbu on the Red Sea, temporarily 7.0 in 2019; UAE line 1.8 million b/d to Fujairah; about 2.6 million b/d of the two could be available to bypass; Goreh-Jask effective capacity around 300,000 b/d, under 70,000 b/d used in summer 2024"},
 "iea_hormuz": {"tier": "fetched", "url": "https://www.iea.org/about/oil-security-and-emergency-response/Strait-of-hormuz",
   "says": "East-West design 5 mb/d, Aramco reported 7 mb/d in March 2025 'but sustainable flows have not been tested at this level'; about 2 mb/d used in early 2026; ADCOP nameplate 1.5 mb/d, reported current capacity close to 1.8, about 1.1 used; 3.5 to 5.5 mb/d of available bypass capacity in all; Goreh-Jask reported 1 mb/d, 'effectively non-operational'"},
 "argus_yanbu_2026": {"tier": "fetched", "url": "https://www.argusmedia.com/en/news-and-insights/latest-market-news/2798868-yanbu-gives-aramco-limited-option-for-rerouting-crude",
   "says": "about 2mn b/d goes to Red Sea refineries, leaving about 5mn b/d of pipeline capacity for export; Yanbu nominal loading capacity about 4.5mn b/d (1.5 North + 3 South); market sources put effective capacity closer to 4mn b/d, untested (10 March 2026)"},
 "reuters_yanbu_2026": {"tier": "fetched", "url": "https://www.reuters.com/business/energy/saudi-crude-exports-yanbu-approach-capacity-hormuz-workaround-2026-03-30",
   "says": "Yanbu exports around 4.6 million b/d in one week, 'near capacity'; maximum capacity to export about 5 million b/d; Asia takes over 80% of Yanbu exports"},
 "botas_crude": {"tier": "fetched", "url": "https://botas.gov.tr/pages/crude-oil/359",
   "says": "Iraq-Turkiye (now Silopi-Ceyhan) 70.9 Mt/yr, 1,520,000 b/d; carried 194,084 thousand bbl in 2019 (its best year in the table), 19,440 in 2025; BTC 50 Mt/yr; carried 255,770 thousand bbl in 2018 (best), 206,434 in 2025"},
 "forbesme_kirkuk_2026": {"tier": "search_excerpt", "url": "https://www.forbesmiddleeast.com/industry/energy/iraq-opens-kirkuk-station-with-300000-bpd-oil-export-capacity-to-turkey",
   "says": "Iraq's oil ministry: the rehabilitated federal line can pump 300,000 b/d, 500,000 once a second station is done (27 Nov 2026)"},
 "eia_chokepoints": {"tier": "search_excerpt", "url": "https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints",
   "says": "SUMED, Ain Sukhna to Sidi Kerir, capacity 2.5 million b/d"},
 "egyptoilgas_sumed_2026": {"tier": "search_excerpt", "url": "https://egyptoil-gas.com/reports/from-transit-to-storage-and-trade-egypt%CA%BCs-evolving-role-in-regional-oil-logistics",
   "says": "SUMED moved about 365 million barrels in 2025, 1 million b/d against a nominal 2.5"},
 "tass_cpc_2025": {"tier": "search_excerpt", "url": "https://tass.com/economy/2092233",
   "says": "CPC loaded 70.52 Mt at Novorossiysk in 2025; system can carry about 72.5 Mt/yr from Kazakhstan and up to 83 via Russia"},
 "kaztransoil_ar_2025": {"tier": "search_excerpt", "url": "https://kaztransoil.kz/en/to_shareholders_and_investors/annual_reports?doc=2786&sc=ART",
   "says": "Kazakh export pipeline capacity about 110 Mt: CPC 72.5 (Kazakh section), Atyrau-Samara 17.5, Atasu-Alashankou 20; Kazakh oil through CPC 64.8 Mt in 2025; Atyrau-Samara carried 11.134 Mt; 11.086 Mt handed to Atasu-Alashankou"},
 "socar_wrep": {"tier": "search_excerpt", "url": "https://socarmidstream.az/infrastruktur/western-route-export-pipeline-baku-supsa",
   "says": "Baku-Supsa capacity 90,000 b/d (maximum 106,000); oil goes on 'to Europe through the Bosphorus'"},
 "caliber_supsa_2026": {"tier": "search_excerpt", "url": "https://caliber.az/en/post/caspian-crossroads-oil-chooses-the-azerbaijani-route",
   "says": "Baku-Supsa carried 90,000 tonnes in 2024 (Azerbaijan energy ministry annual report); current capacity estimated 5.2 Mt/yr"},
 "georgianrailway_ar_2025": {"tier": "search_excerpt", "url": "https://www.railway.ge/app/uploads/sites/5/2026/07/Annual-Report-2025_07.pdf",
   "says": "'The share of crude oil transported by the Group in terms of total transportation volume dropped to 0% in 2025, compared to 32% in 2010'"},
 "transmountain_2025": {"tier": "search_excerpt", "url": "https://docs.transmountain.com/Sustainability-Report/Trans-Mountain-2025-Sustainability-Report.pdf",
   "says": "pipeline nominal capacity 890,000 b/d; Westridge Marine Terminal can export up to 630,000 b/d; 2025 throughput 761,000 b/d"},
 "cer_pipeline_system_2026": {"tier": "search_excerpt", "url": "https://www.cer-rec.gc.ca/en/data-analysis/facilities-we-regulate/canadas-pipeline-system/2026/crude-oil",
   "says": "Canada exported 3.9 MMb/d to the US in 2025; non-US exports about 403 Mb/d; exports by tanker 550 Mb/d (13% of exports); 140 Mb/d re-exported from the US Gulf Coast"},
 "cer_nl_offshore_2026": {"tier": "search_excerpt", "url": "https://cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2026/market-snapshot-canada-newfoundland-labrador-offshore-oil-production-mature-fields-and-new-frontiers.html",
   "says": "Newfoundland offshore production averaged about 240 thousand b/d in 2025"},
}

# mbd = million barrels a day; mt = million tonnes a year where the source gives tonnes
EXISTING = [
 {"edge": "saudi_arabia__oman__pipe", "name": "Saudi East-West (Petroline)",
  "ends_model": "oman (outside every strait)", "ends_real": "Yanbu, on the Red Sea: Asia-bound oil must pass Bab-el-Mandeb, Europe-bound oil Suez",
  "figures": [["design", 5.0, "mbd", "iea_hormuz"], ["stated maximum, untested", 7.0, "mbd", "iea_hormuz"],
              ["to Red Sea refineries (home use, not export)", 2.0, "mbd", "argus_yanbu_2026"],
              ["Yanbu loading, nominal", 4.5, "mbd", "argus_yanbu_2026"], ["Yanbu loading, effective (untested, March)", 4.0, "mbd", "argus_yanbu_2026"],
              ["Yanbu loading, maximum", 5.0, "mbd", "reuters_yanbu_2026"], ["best observed week of exports", 4.6, "mbd", "reuters_yanbu_2026"]],
  "rule_value": ["Yanbu loading, nominal", 4.5, "mbd"],
  "note": "The model's lane carries EXPORTS only (Saudi refineries are fed by the home arc), so the ceiling that matters is what Yanbu can load, not what the pipe can pump. Today's 5 mb/d equals the top of that range by coincidence: it was written as the pipe's design size."},
 {"edge": "uae__oman__pipe", "name": "UAE Habshan-Fujairah (ADCOP)",
  "ends_model": "oman (outside every strait)", "ends_real": "Fujairah, on the Gulf of Oman: outside every strait. Correct.",
  "figures": [["nameplate", 1.5, "mbd", "iea_hormuz"], ["reported current capacity", 1.8, "mbd", "iea_hormuz"], ["pre-2026 use", 1.1, "mbd", "iea_hormuz"]],
  "rule_value": ["reported current capacity", 1.8, "mbd"], "note": "No change."},
 {"edge": "caspian__turkey__pipe", "name": "Baku-Tbilisi-Ceyhan",
  "ends_model": "turkey", "ends_real": "Ceyhan, Mediterranean coast of Turkey. Correct.",
  "figures": [["capacity, Azerbaijan ministry (in the dataset)", 1.2, "mbd", "dataset:azmoe_btc_2026"], ["capacity, BOTAS", 50.0, "mt", "botas_crude"],
              ["best year carried (2018, 255.77 million bbl)", 34.894, "mt", "botas_crude"], ["carried in 2025 (206.43 million bbl)", 28.163, "mt", "botas_crude"]],
  "rule_value": ["capacity, BOTAS", 50.0, "mt"],
  "note": "Two official figures disagree (59.8 against 50). The model runs this pipe FULL at 59.8 in the undisturbed world, more than twice what it really carried in 2025, because the pipe Kazakh oil really uses (CPC) is missing."},
 {"edge": "caspian__china__pipe", "name": "Atasu-Alashankou",
  "ends_model": "china", "ends_real": "Alashankou, China. Correct.",
  "figures": [["actual throughput capacity (in the dataset)", 17.5, "mt", "dataset:kaztransoil_2026"], ["capacity, operator annual report", 20.0, "mt", "kaztransoil_ar_2025"],
              ["handed to this pipe by KazTransOil in 2025", 11.086, "mt", "kaztransoil_ar_2025"]],
  "rule_value": ["actual throughput capacity (in the dataset)", 17.5, "mt"], "note": "Kept: the operator's own 2026 statement of ACTUAL capacity is the more specific of its two figures."},
 {"edge": "caspian__europe_med", "name": "Caspian to Black Sea through Georgia (rail + Baku-Supsa)",
  "ends_model": "europe_med through the Bosphorus", "ends_real": "Georgian Black Sea coast, then the Bosphorus. Correct.",
  "figures": [["ceiling in the dataset (rail 30 x 0.40 + Baku-Supsa 7.3)", 19.2841, "mt", "dataset"],
              ["crude's share of what Georgian Railway carried in 2025", 0.0, "share", "georgianrailway_ar_2025"],
              ["Baku-Supsa capacity (90,000 b/d)", 0.09, "mbd", "socar_wrep"], ["Baku-Supsa maximum (106,000 b/d)", 0.106, "mbd", "socar_wrep"],
              ["Baku-Supsa carried in 2024", 0.09, "mt", "caliber_supsa_2026"]],
  "rule_value": None,
  "note": "The lane runs full at 19.3 Mt in the undisturbed world. The railway's own report says it carried no crude in 2025, and the pipe beside it carried 0.09 Mt. The 12 Mt of rail room for crude is room nobody uses; what the corridor can physically take is the human's call (decision 6)."},
]
NOT_REHUNTED = ["russia__china__pipe", "russia__europe_nw__pipe", "russia__ukraine__pipe", "canada__united_states__pipe",
                "canada__united_states", "russia__china", "caspian__china", "caspian__turkey"]

MISSING = [
 {"name": "Caspian Pipeline Consortium (CPC)", "from": "caspian", "to": "europe_med", "via": ["bosphorus"],
  "figures": [["capacity, Kazakh section", 72.5, "mt", "kaztransoil_ar_2025"], ["capacity, whole line", 83.0, "mt", "tass_cpc_2025"],
              ["Kazakh oil carried in 2025", 64.8, "mt", "kaztransoil_ar_2025"], ["loaded at Novorossiysk in 2025", 70.52, "mt", "tass_cpc_2025"]],
  "rule_value": ["capacity, Kazakh section", 72.5, "mt"], "recommend": "add",
  "why": "It is the main export route of the model's caspian node and carried more than every Caspian lane in the model put together."},
 {"name": "Atyrau-Samara", "from": "caspian", "to": "russia", "via": [],
  "figures": [["capacity", 17.5, "mt", "kaztransoil_ar_2025"], ["carried in 2025", 11.134, "mt", "kaztransoil_ar_2025"]],
  "rule_value": ["capacity", 17.5, "mt"], "recommend": "add",
  "why": "Sourced, joins two nodes the model has. Not on the brief's list: found while reading the operator's report."},
 {"name": "Iraq-Turkey (Kirkuk-Ceyhan / Silopi-Ceyhan)", "from": "iraq", "to": "turkey", "via": [],
  "figures": [["capacity, Turkish section", 70.9, "mt", "botas_crude"], ["Iraqi federal line, usable today", 0.3, "mbd", "forbesme_kirkuk_2026"],
              ["Iraqi federal line, target", 0.5, "mbd", "forbesme_kirkuk_2026"], ["best year carried (2019, 194.08 million bbl)", 26.478, "mt", "botas_crude"],
              ["carried in 2025 (19.44 million bbl)", 2.652, "mt", "botas_crude"]],
  "rule_value": ["best year carried (2019, 194.08 million bbl)", 26.478, "mt"], "recommend": "add",
  "why": "A real way out of Iraq that does not pass Hormuz. The Turkish half is rated far above anything the Iraqi half has ever delivered, so the usable figure is the best year actually carried."},
 {"name": "Goreh-Jask", "from": "iran", "to": "oman", "via": [],
  "figures": [["reported capacity", 1.0, "mbd", "iea_hormuz"], ["effective capacity", 0.3, "mbd", "eia_hormuz"], ["used, summer 2024", 0.07, "mbd", "eia_hormuz"]],
  "rule_value": ["effective capacity", 0.3, "mbd"], "recommend": "add",
  "why": "Bypasses Hormuz. The IEA calls it effectively non-operational; the EIA's effective figure is the usable one. It ends on Iran's own coast outside the strait, drawn to oman as the other two bypasses are."},
 {"name": "SUMED", "from": "Red Sea (Ain Sukhna)", "to": "Mediterranean (Sidi Kerir)", "via": [],
  "figures": [["capacity", 2.5, "mbd", "eia_chokepoints"], ["carried in 2025", 1.0, "mbd", "egyptoilgas_sumed_2026"]],
  "rule_value": ["capacity", 2.5, "mbd"], "recommend": "human",
  "why": "It joins no two nodes: it runs beside the Suez Canal. It can only enter as extra crude room at Suez, or as a lane between Red Sea and Mediterranean nodes if a Red Sea node is added."},
 {"name": "Trans Mountain / Canada's tanker exports", "from": "canada", "to": "sea", "via": [],
  "figures": [["pipeline nominal", 0.89, "mbd", "transmountain_2025"], ["Westridge terminal, can export", 0.63, "mbd", "transmountain_2025"],
              ["Newfoundland offshore production, 2025 (all leaves by tanker)", 0.24, "mbd", "cer_nl_offshore_2026"],
              ["all Canadian exports by tanker, 2025", 0.55, "mbd", "cer_pipeline_system_2026"], ["exports to the US, 2025", 3.9, "mbd", "cer_pipeline_system_2026"]],
  "rule_value": ["Westridge + Newfoundland", 0.87, "mbd"], "recommend": "human",
  "why": "This is a missing CEILING, not a missing pipe. Canada's oil reaches a tanker only at Westridge or from the Newfoundland platforms. The model's Canadian sea lanes have no ceiling at all."},
]
NOT_FOUND = [
 "A published capacity for the Kurdistan-region pipeline that fed Iraq-Turkey from 2014 to 2023 (so the best year carried stands in for it).",
 "A sustained, tested export rate for Yanbu: every source says the terminals have not been tested at their rated figure for a full year.",
 "Any crude tonnage on the Kazakhstan-China or Russia-China railways beyond what M69 staged; those two rail lanes and the Baku-Tbilisi-Kars railway were not hunted again.",
 "The Druzhba, Skovorodino-Mohe and Canada-US pipelines were sourced at M56 and M70 and were not hunted again this round.",
 "Capacity of the Puget Sound spur (203,000 b/d delivered in late 2025; the regulator publishes no capacity).",
]


def measure():
    sys.path.insert(0, str(ROOT))
    from engine.world import load
    from engine.solver import solve
    from engine.shock import apply
    d = json.loads((ROOT / "data" / "world.json").read_text(encoding="utf-8"))
    mode = {e["id"]: e["mode"] for e in d["edges"]}
    cap = {e["id"]: (e["capacity"] or {}).get("value") for e in d["edges"]}
    w = load(str(ROOT / "data" / "world.json"))
    out = {"mbd_to_mtyr": d["conversions"]["mbd_to_mtyr"]["value"], "ceiling": {k: v for k, v in cap.items() if mode[k] != "sea"}, "flow": {}, "canada_sea_crude": {}}
    for tag, s in (("baseline", solve(w)), ("hormuz_closed", solve(apply(w, json.loads((ROOT / "scenarios" / "hormuz_closed.json").read_text()))))):
        fl, sea = {}, 0.0
        for f in s.flows:
            if mode[f["edge"]] != "sea":
                fl[f["edge"]] = fl.get(f["edge"], 0.0) + f["volume"]
            elif f["commodity"] == "crude_oil" and f["from"] == "canada":
                sea += f["volume"]
        out["flow"][tag] = {k: round(fl.get(k, 0.0), 4) for k in out["ceiling"]}
        out["canada_sea_crude"][tag] = round(sea, 4)
    return out


def mt(fig, k):
    return round(fig[1] * k, 2) if fig[2] == "mbd" else fig[1]


def build():
    m = measure()
    return {"milestone": "M99", "retrieved": RETRIEVED, "wired_into": "nothing",
            "tiers": {"fetched": "the page was fetched and read", "search_excerpt": "read in the excerpt a web search returned for that address; weaker, and to be fetched whole before any figure enters the dataset"},
            "sources": SOURCES, "existing": EXISTING, "not_rehunted": NOT_REHUNTED, "missing": MISSING, "not_found": NOT_FOUND, "measured_today": m}


def table(rec):
    k = rec["measured_today"]["mbd_to_mtyr"]; m = rec["measured_today"]
    print("PIPES AND RAILS IN THE MODEL TODAY  (Mt a year)")
    print(f"{'lane':28}{'ceiling':>9}{'normal':>9}{'shut':>9}   what the sources say")
    for e in rec["existing"]:
        i = e["edge"]
        print(f"{i:28}{m['ceiling'][i]:9.1f}{m['flow']['baseline'][i]:9.1f}{m['flow']['hormuz_closed'][i]:9.1f}   {e['name']}")
        for f in e["figures"]:
            v = f"{f[1]:.2f} share" if f[2] == "share" else f"{mt(f, k):7.1f}"
            print(f"{'':57}{v}  {f[0]}  [{f[3]}]")
        print(f"{'':57}model end: {e['ends_model']}\n{'':57}real end:  {e['ends_real']}")
    print("\nnot hunted again this round:", ", ".join(rec["not_rehunted"]))
    print("\nREAL ROUTES THE MODEL LACKS")
    for p in rec["missing"]:
        print(f"  {p['name']}  ({p['from']} -> {p['to']})  builder: {p['recommend']}")
        for f in p["figures"]:
            print(f"      {mt(f, k):7.1f}  {f[0]}  [{f[3]}]")
    c = m["canada_sea_crude"]
    print(f"\nCanadian crude leaving by sea in the model: {c['baseline']:.1f} normally, {c['hormuz_closed']:.1f} with Hormuz shut;"
          f" the two real tanker outlets together: {0.87 * k:.1f}")
    print("\nLOOKED FOR AND NOT FOUND")
    for n in rec["not_found"]:
        print("  -", n)


if __name__ == "__main__":
    if "--check" in sys.argv:
        rec = json.loads(OUT.read_text(encoding="utf-8")); now = measure()
        bad = [k for k, v in rec["measured_today"]["ceiling"].items() if now["ceiling"].get(k) != v]
        print("stale ceilings:", bad or "none"); sys.exit(1 if bad else 0)
    rec = build()
    OUT.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    table(rec)
