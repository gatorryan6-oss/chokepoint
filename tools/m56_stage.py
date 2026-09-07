"""M56(b): the sourcing pass, staged — Europe's stocks, the law's own
arithmetic, and the lanes.

Writes `data/m56_staging/europe.json`, wired into NOTHING. Everything
here names the document actually consulted this session; anything from a
search-result summary carries `derived:search_summary` on its face, and
every failed hunt is recorded so the next round does not repeat it.

The load-bearing retrieval is Eurostat's own dissemination API, pulled
directly rather than through a page summary (M50 saw these numbers only
through a search result and its failed-hunts note demanded a direct
fetch before any re-curation — this is that fetch). It carries, per
member state and per month:

    STKCL_EUE / O4000      emergency stock held, ALL oil, thousand tonnes
    STKCL_EUE / O4100_TOT  the CRUDE component of that stock
    STK_CL    / O4000      total stock (emergency + commercial)
    STK_MIN_CAL            that country's OWN calculated minimum

That last series is why the measure trap can be closed rather than
argued: the obligation does not have to be recomputed from the model's
demand on a guessed basis, because the EU publishes each member's own
computed minimum on the same measure as the stock it is compared to.

Run:  python tools/m56_stage.py
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "data" / "m56_staging"
BASE = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/"
        "data/{ds}?format=JSON&lang=EN")
HEADERS = {"User-Agent": "chokepoint-m56/1.0 (research; contact via repo)"}

# The model's baseline month. M24 curated every crude store from
# December 2025 figures, so the re-curation must read the same month or
# it would be comparing two different worlds.
MONTH = "2025-12"

EU27 = ["BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR",
        "IT", "CY", "LV", "LT", "LU", "HU", "MT", "NL", "AT", "PL", "PT",
        "RO", "SI", "SK", "FI", "SE"]


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=90) as resp:
        return json.load(resp)


def _flat(order, sizes, idx, keys):
    pos = [idx[k][keys[k]] for k in order]
    out = 0
    for p, s in zip(pos, sizes):
        out = out * s + p
    return str(out)


def series(dataset, month, **filters):
    """{geo code: value} for one Eurostat series at one month."""
    url = BASE.format(ds=dataset) + f"&time={month}"
    for k, v in filters.items():
        url += f"&{k}={v}"
    data = fetch(url)
    order, sizes = data["id"], data["size"]
    idx = {k: data["dimension"][k]["category"]["index"] for k in order}
    labels = data["dimension"]["geo"]["category"]["label"]
    vals, out = data["value"], {}
    for geo in idx["geo"]:
        keys = {k: (geo if k == "geo" else
                    list(idx[k])[0] if k != "time" else month)
                for k in order}
        for k, v in filters.items():
            if k in keys:
                keys[k] = v
        got = vals.get(_flat(order, sizes, idx, keys))
        if got is not None:
            out[geo] = got
    return out, labels


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    today = time.strftime("%Y-%m-%d")
    print(f"M56 staging — Eurostat, {MONTH}")

    held, labels = series("nrg_stk_oilm", MONTH, unit="THS_T",
                          stk_flow="STKCL_EUE", siec="O4000")
    crude, _ = series("nrg_stk_oilm", MONTH, unit="THS_T",
                      stk_flow="STKCL_EUE", siec="O4100_TOT")
    total, _ = series("nrg_stk_oilm", MONTH, unit="THS_T",
                      stk_flow="STK_CL", siec="O4000")
    minimum, _ = series("nrg_stk_oem", MONTH, unit="THS_T",
                        stk_flow="STK_MIN_CAL")
    days, _ = series("nrg_stk_oem", MONTH, unit="NR",
                     stk_flow="STK_EUE_DIR")

    # Sweden does not report at the baseline month; the nearest month it
    # does is carried with the substitution stated rather than silently
    # interpolated or dropped.
    substitutions = {}
    if "SE" not in held:
        alt = "2025-11"
        se_held, _ = series("nrg_stk_oilm", alt, unit="THS_T",
                            stk_flow="STKCL_EUE", siec="O4000", geo="SE")
        se_crude, _ = series("nrg_stk_oilm", alt, unit="THS_T",
                             stk_flow="STKCL_EUE", siec="O4100_TOT", geo="SE")
        se_total, _ = series("nrg_stk_oilm", alt, unit="THS_T",
                             stk_flow="STK_CL", siec="O4000", geo="SE")
        if se_held.get("SE") is not None:
            held["SE"], substitutions["SE"] = se_held["SE"], alt
            crude["SE"] = se_crude.get("SE")
            total["SE"] = se_total.get("SE")

    countries = []
    for geo in EU27:
        if geo not in held:
            continue
        countries.append({
            "geo": geo, "name": labels.get(geo, geo),
            "emergency_all_oil_kt": held[geo],
            "emergency_crude_kt": crude.get(geo),
            "total_stock_kt": total.get(geo),
            "own_calculated_minimum_kt": minimum.get(geo),
            "days_of_cover": days.get(geo),
            "month": substitutions.get(geo, MONTH),
        })

    sums = {
        "emergency_all_oil_mt": sum(c["emergency_all_oil_kt"]
                                    for c in countries) / 1000,
        "emergency_crude_mt": sum(c["emergency_crude_kt"] or 0
                                  for c in countries) / 1000,
        "total_stock_mt": sum(c["total_stock_kt"] or 0
                              for c in countries) / 1000,
        "own_calculated_minimum_mt": sum(c["own_calculated_minimum_kt"] or 0
                                         for c in countries) / 1000,
        "countries": len(countries),
    }
    sums["crude_share_of_emergency"] = (sums["emergency_crude_mt"]
                                        / sums["emergency_all_oil_mt"])

    doc = {
        "_readme": [
            "M56 staging (2026-09-06): Europe's real oil stocks, the EU's",
            "own computed obligation, the Directive's conversion factors,",
            "and the lane capacities. WIRED INTO NOTHING. Every figure",
            "names the document consulted this session; search-summary",
            "figures say so on their face. The reconciliation table that",
            "reads this file is tools/m56_reconcile.py; the human's ONE",
            "choice at the M56 stop is which mapping M57 carries.",
        ],
        "generated": today,
        "baseline_month": MONTH,
        "sources_consulted": {
            "eia_ieo_appm": {
                "url": "https://www.eia.gov/outlooks/ieo/pdf/appm.pdf",
                "what": "EIA International Energy Outlook, Appendix M "
                        "'Regional definitions' — retrieved as PDF and read "
                        "via pypdf. Region 4 OECD Europe's membership, "
                        "quoted verbatim below.",
                "date_consulted": today, "tier": "sourced"},
            "eia_steo_3a_2026_08": {
                "url": "https://www.eia.gov/outlooks/steo/tables/pdf/3atab.pdf",
                "what": "STEO Table 3a (August 2026), read via pypdf: the "
                        "OECD Europe consumption row (2025 annual 13.43 "
                        "Mb/d — the figure the dataset uses) and footnote "
                        "(d), the OECD membership list.",
                "date_consulted": today, "tier": "sourced"},
            "eurostat_nrg_stk": {
                "url": "https://ec.europa.eu/eurostat/api/dissemination/"
                       "statistics/1.0/data/nrg_stk_oilm and nrg_stk_oem",
                "what": "Eurostat dissemination API, pulled DIRECTLY (M50 "
                        "saw these only through a search summary and its "
                        "failed-hunts note demanded this fetch). Per member "
                        "state at 2025-12: emergency stock all-oil and its "
                        "crude component, total stock, each country's own "
                        "calculated minimum, and days of cover.",
                "date_consulted": today, "tier": "sourced"},
            "eurlex_2009_119_annexes": {
                "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/"
                       "?uri=CELEX%3A32009L0119",
                "what": "Directive 2009/119/EC, Annex III (crude oil "
                        "equivalent of product stocks) and Annex I (net "
                        "imports), quoted verbatim below. M50 had read only "
                        "Article 3(1).",
                "date_consulted": today, "tier": "sourced"},
            "kaztransoil_2026": {
                "url": "https://kaztransoil.kz/en/press_centre/news/"
                       "6066-atasu-alashankou-trunk-oil-pipeline-marks-20-years",
                "what": "KazTransOil (the operator) on the Atasu-Alashankou "
                        "line's 20th year: initial capacity 7 Mt/yr, ACTUAL "
                        "throughput capacity now 17.5 Mt/yr, >200 Mt "
                        "cumulative since 2006.",
                "date_consulted": today, "tier": "sourced"},
            "search_espo_branch": {
                "url": "web search summary (Transneft/Interfax/GEM coverage)",
                "what": "ESPO's Skovorodino-Mohe branch to China: 15 Mt/yr "
                        "from 2011, doubled to 30 Mt/yr from 1 Jan 2018 via "
                        "a parallel line.",
                "date_consulted": today, "tier": "derived:search_summary",
                "caveat": "no operator page retrieved; label search_summary "
                          "until Transneft's own figure is fetched."},
            "search_uk_cso": {
                "url": "web search summary (IEA/gov.uk/trade-press coverage)",
                "what": "UK post-Brexit: no longer under 2009/119; governed "
                        "by the IEA 90-day net-import rule discounted 25% to "
                        "67.5 days for North Sea production. Company-level "
                        "obligations quoted as 67.1 days of net domestic "
                        "consumption (refiners) and 58 days (importers).",
                "date_consulted": today, "tier": "derived:search_summary",
                "caveat": "iea.org returned HTTP 403 again (the M11/M50 "
                          "genre). NOT sufficient to carry an obligation."},
            "search_turkey_stock": {
                "url": "web search summary (IEA policy page, Petroleum "
                       "Market Law No. 5015 commentary)",
                "what": "Türkiye: 90 days of net imports (IEA member; "
                        "Petroleum Market Law No. 5015 Art. 16, National Oil "
                        "Stock Commission). Licensees additionally hold 20 "
                        "days of average daily supply.",
                "date_consulted": today, "tier": "derived:search_summary",
                "caveat": "no primary legal text retrieved."},
        },

        "THE_DOUBLE_COUNT": {
            "verdict": "CONFIRMED",
            "what_was_suspected": "europe_nw and europe_med together carry "
                                  "100% of STEO's OECD Europe consumption "
                                  "(60% + 40% of 13.43 Mb/d) while "
                                  "united_kingdom, turkey and norway are "
                                  "SEPARATE nodes with their own "
                                  "consumption — so those three would be "
                                  "counted twice.",
            "the_evidence": {
                "eia_ieo_appm_verbatim":
                    "Region 4-OECD Europe: Austria, Belgium, Czech Republic, "
                    "Denmark, Estonia, Finland, France, Germany, Greece, "
                    "Hungary, Iceland, Ireland, Italy, Luxembourg, "
                    "Netherlands, Norway, Poland, Portugal, Slovakia, "
                    "Slovenia, Spain, Sweden, Switzerland, Turkey, United "
                    "Kingdom. (Note: Israel is included in OECD Europe for "
                    "statistical reporting purposes.)",
                "eia_steo_3a_footnote_d_verbatim":
                    "OECD = Organization for Economic Cooperation and "
                    "Development: Australia, Austria, Belgium, Canada, "
                    "Chile, Czech Republic, Denmark, Estonia, Finland, "
                    "France, Germany, Greece, Hungary, Iceland, Ireland, "
                    "Israel, Italy, Japan, Latvia, Lithuania, Luxembourg, "
                    "Mexico, Netherlands, New Zealand, Norway, Poland, "
                    "Portugal, Slovakia, Slovenia, South Korea, Spain, "
                    "Sweden, Switzerland, Turkiye, United Kingdom, and "
                    "United States.",
                "reading": "Norway, Türkiye and the United Kingdom are OECD "
                           "members in Europe, so they are inside the OECD "
                           "Europe aggregate the dataset assigns wholly to "
                           "europe_nw + europe_med. The double count is "
                           "real. Two INDEPENDENT EIA documents say so, one "
                           "of them the very table the 13.43 came from.",
            },
            "also_note": "OECD Europe additionally covers Switzerland, "
                         "Iceland and Israel, which the model has no node "
                         "for. That is an OVER-coverage in the opposite "
                         "direction and is small; it is stated, not fixed, "
                         "because inventing nodes is a graph change.",
            "the_arithmetic_is_M57s_to_apply": "europe_nw + europe_med "
                "should carry OECD Europe MINUS the three modelled "
                "countries' own consumption; the residual for "
                "Switzerland/Iceland/Israel is a curation call at M57.",
        },

        "directive_2009_119": {
            "article_3_1_verbatim":
                "at the very least, 90 days of average daily net imports or "
                "61 days of average daily inland consumption, whichever of "
                "the two quantities is greater",
            "annex_iii_verbatim_a":
                "include all other stocks of the petroleum products "
                "identified in the first paragraph of Section 3.1 of Annex C "
                "to Regulation (EC) No 1099/2008 and calculate the crude oil "
                "equivalent by multiplying the quantities by a factor of "
                "1,065",
            "annex_iii_verbatim_b":
                "include stocks of only the following products: motor "
                "gasoline, aviation gasoline, gasoline-type jet fuel "
                "(naphtha-type jet fuel or JP4), kerosene-type jet fuel, "
                "other kerosene, gas/diesel oil (distillate fuel oil) and "
                "fuel oil (high sulphur content and low sulphur content) and "
                "calculate the crude oil equivalent by multiplying the "
                "quantities by a factor of 1,2",
            "annex_i_net_imports":
                "net imports of crude oil, NGL, refinery feedstocks and "
                "other hydrocarbons, adjusted for stock changes, less 4% for "
                "naphtha yield, plus net imports of all other petroleum "
                "products excluding naphtha (also stock-adjusted) multiplied "
                "by 1,065; international marine bunkers excluded",
            "why_this_matters": "the Directive's own unit is CRUDE OIL "
                "EQUIVALENT, and product stocks enter it at 1.065 (or 1.2 "
                "on the narrow list). So the Eurostat all-oil tonnage is "
                "NOT the same measure as the model's crude commodity, and "
                "it is not the Directive's measure either without the "
                "factor. This is the crude-vs-products trap named at M50, "
                "and the mapping table is how it gets resolved.",
        },

        "eurostat_stocks": {
            "month": MONTH,
            "substituted_months": substitutions,
            "note": "Emergency stock is what is held UNDER the Directive "
                    "(government agencies plus industry's obligated share). "
                    "'own_calculated_minimum_kt' is that member state's own "
                    "computed obligation, published on the same measure as "
                    "the stock beside it — which is what lets the "
                    "reconciliation avoid recomputing the law from the "
                    "model's demand.",
            "eu27_totals": sums,
            "countries": countries,
        },

        "lanes": [
            {"edge": "caspian__china__pipe", "commodity": "crude_oil",
             "current_value_mt_yr": 19.9181, "current_tier": "recollection",
             "sourced_capacity_mt_yr": 17.5, "src": "kaztransoil_2026",
             "quote": "the actual throughput capacity of the "
                      "Atasu-Alashankou trunk oil pipeline reached 17.5 "
                      "million tonnes of crude oil per year",
             "note": "BELOW the model's current ceiling AND below what the "
                     "baseline currently pushes through it (19.92, "
                     "saturated) — a re-baseline case under decision 6, not "
                     "a free swap. The 20 Mt/yr often quoted is the DESIGN "
                     "aspiration; the operator's own figure for what the "
                     "line actually does is 17.5."},
            {"edge": "russia__china__pipe", "commodity": "crude_oil",
             "current_value_mt_yr": 79.6726, "current_tier": "recollection",
             "sourced_capacity_mt_yr": 30.0, "src": "search_espo_branch",
             "quote": "the Skovorodino-Mohe branch: 15 Mt/yr from 2011, "
                      "doubled to 30 Mt/yr from 1 January 2018",
             "note": "The model's 79.67 (1.6 Mb/d) is 2.7x the sourced "
                     "pipeline figure. Baseline flow is 24.86, UNDER 30, so "
                     "correcting it does not move the baseline — but it "
                     "roughly halves how much crude can escape east when a "
                     "strait shuts, which is exactly the regime this model "
                     "runs. SEARCH-SUMMARY TIER: do not carry without a "
                     "Transneft or operator figure."},
        ],
        "overland_absent_ceilings": {
            "what": "The five overland lanes have carried NO capacity since "
                    "M13 (fix-list item 9). The leverage census CANNOT see "
                    "them, because an absent ceiling has no leaf to "
                    "perturb — so they were measured with their own probe: "
                    "give each a ceiling at half what it carries and re-solve.",
            "measured_2026_09_06": {
                "canada__united_states": {"carries_mt_yr": 24.72,
                                          "bill_at_half_ceiling": 49.63},
                "caspian__china": {"carries_mt_yr": 46.08,
                                   "bill_at_half_ceiling": 23.25},
                "russia__china": {"carries_mt_yr": 27.81,
                                  "bill_at_half_ceiling": 24.67},
                "caspian__europe_med": {"carries_mt_yr": 0.0,
                                        "bill_at_half_ceiling": 0.0},
                "caspian__turkey": {"carries_mt_yr": 0.0,
                                    "bill_at_half_ceiling": 0.0},
            },
            "finding": "The three overland lanes that carry anything are "
                       "worth ~97.5 of bill between them — about 3.5x the "
                       "~28 the six remembered PIPELINE ceilings are worth. "
                       "The census's blind spot is bigger than what the "
                       "census could see. It also explains why capping a "
                       "pipeline barely bites: caspian__china__pipe is "
                       "SATURATED in the baseline, yet moving its ceiling "
                       "±20% moves the bill only ±7.17, because the cargo "
                       "simply rides its UNCAPPED overland twin.",
            "no_capacity_sourced": "No throughput figure was retrieved for "
                                   "any of the five corridors this session. "
                                   "They keep capacity: null and the failed "
                                   "hunt is recorded.",
        },

        "failed_hunts": [
            "EIA International Energy Statistics: M9's route is GONE. The "
            "series ids M9 recorded (INTL.<product>-<activity>-<ISO3>-"
            "<unit>.A) now return empty, and the page's own API has moved to "
            "opaque bitmask parameters (location32=..., products32=g). The "
            "products/ and activities/ endpoints still answer, so the host "
            "is fine — the series addressing changed. Watched live in the "
            "browser to confirm. THIS BLOCKS the census's top finding (see "
            "'THE_CENSUS_REORDERED_THE_HUNT'); re-open by capturing a "
            "request from the page with one country selected.",
            "iea.org: HTTP 403 on the UK and Türkiye legislation pages — "
            "third phase running (M11, M50, M56). Treat iea.org as "
            "unfetchable and stop trying.",
            "EIA STEO Table 3d does NOT break out non-OPEC+ countries: "
            "Norway, the UK, Argentina, India, Qatar and Australia are "
            "inside 'Non-OPEC+ excluding United States'. Read via pypdf and "
            "confirmed row by row — this is WHY those production figures "
            "were left on the recollection tier at M1, and it means 3d can "
            "never close them.",
            "Energy Institute Statistical Review would cover every missing "
            "producer in one workbook, but its oil-production series is "
            "crude+NGL (total liquids) — the M1 measure trap exactly. NOT "
            "used; a wrong-measure figure is worse than a remembered one.",
            "No European crude TANK CAPACITY figure was retrieved, so the "
            "Europe stores keep M24's capacity=opening rule and stay frozen "
            "(spec decision 5's prediction stands).",
        ],

        "THE_CENSUS_REORDERED_THE_HUNT": {
            "what_the_spec_predicted": "the six pipelines and the five "
                                       "overland lanes near the top",
            "what_was_measured": "they are NOT. The pipelines rank 25, 26, "
                                 "27, 78, 80 and 83 of 83; their largest "
                                 "effect is 14.93 on a 34,200 bill (0.04%).",
            "what_is_actually_load_bearing": "remembered PRODUCTION "
                "figures, by a wide margin: norway 6,829 (20% of the bill), "
                "argentina 2,955, united_kingdom 2,661, india 2,625, qatar "
                "1,592, australia 1,148 — then the LNG switchable "
                "stop-price at 614 as a group.",
            "consequence": "the aimed hunt for the next round is crude "
                           "production by country on a CRUDE-ONLY measure, "
                           "and its one known route (EIA IES) is the failed "
                           "hunt above. Brought to the human at the stop.",
            "also_measured": "47 of 83 leaves move the bill by less than "
                             "1e-6 in BOTH worlds — genuinely inert, and "
                             "recorded so they are never hunted again. The "
                             "crude core stop-price (1,000/t, copied to 31 "
                             "nodes) is among them: zero in both worlds, "
                             "even as a group.",
        },
    }

    path = OUT / "europe.json"
    path.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"  {len(countries)} member states at {MONTH}"
          f"{' (SE substituted from ' + substitutions['SE'] + ')' if substitutions else ''}")
    print(f"  emergency all-oil   {sums['emergency_all_oil_mt']:8.1f} Mt")
    print(f"  of which crude      {sums['emergency_crude_mt']:8.1f} Mt "
          f"({sums['crude_share_of_emergency']:.1%})")
    print(f"  total stock         {sums['total_stock_mt']:8.1f} Mt")
    print(f"  EU's own minimum    {sums['own_calculated_minimum_mt']:8.1f} Mt")
    print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
