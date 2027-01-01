"""M103: what it costs to move a tonne of each cargo, from published rates.

Writes data/m103_staging/freight.json and prints the table. Wired into
nothing: no lane's cost changes until the human has chosen a rate rule (M103's
stop) and seen the probe (M104).

Every figure below was FETCHED on 2027-01-01 unless its source says
otherwise. Distances are the dataset's own lane distances (searoute) where the
benchmark route is a lane the model has, and the source's own distance where
the source states one. The arithmetic is written out in the staged record.

    python tools/m103_freight.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
OUT = ROOT / "data" / "m103_staging" / "freight.json"
NM_KM = 1.852

SOURCES = {
    "opec_asb_2026_dirty_costs": {
        "url": "https://publications.opec.org/asb/chapter/show/154/2846/2850",
        "what": "OPEC Annual Statistical Bulletin 2026, Oil transportation, "
                "'Dirty tanker spot freight costs ($/t)', annual 2021-2025, "
                "nine routes",
        "status": "fetched"},
    "opec_asb_2026_dirty_rates": {
        "url": "https://publications.opec.org/asb/chapter/show/154/2846/2851",
        "what": "the same routes in % of Worldscale (2025: ME/EAST 73, "
                "WAF/EAST 72, WAF/USGC 98, MED/MED 152)",
        "status": "fetched"},
    "usda_gtor_2025q4": {
        "url": "https://www.ams.usda.gov/sites/default/files/media/GTOR4thQtr2025.pdf",
        "what": "USDA AMS Grain Truck and Ocean Rate Advisory, 4th quarter "
                "2025, table 6: ocean rates for bulk grain, $/metric ton, "
                "quarterly and 2025 average (source: O'Neil Commodity "
                "Consulting)",
        "status": "fetched"},
    "usda_brazil_2025": {
        "url": "https://ams-prod.azureedge.us/sites/default/files/media/Brazil_Quarter4_2025.pdf",
        "what": "USDA AMS Brazil Soybean Transportation, 2025 overview, "
                "table 9: ocean rates from Brazilian ports to Shanghai and "
                "Hamburg, US$/metric ton (source: ESALQ/USP)",
        "status": "fetched"},
    "fti_accc_2025_12": {
        "url": "https://www.accc.gov.au/system/files/gas-inquiry-lng-netback-price-series-fti-freight-rates-december-2025-final.pdf",
        "what": "FTI Consulting for the ACCC, LNG freight rate estimates, "
                "December 2025, table 1: the Gladstone-Tokyo round voyage "
                "costed line by line (charter, fuel, boil-off, port fees)",
        "status": "fetched"},
    "gecf_feature_2026_07": {
        "url": "https://www.gecf.org/Portals/0/xBlog/uploads/2026/7/19/Featurearticle_2026-07_LNGshippingasacriticalpillarofenergysecurityamidgeopoliticaluncertainty.pdf",
        "what": "GECF feature article, July 2026: spot LNG shipping cost on a "
                "TFDE carrier, US Gulf to SW Europe and to NE Asia, 2Q25 and "
                "July 2025",
        "status": "fetched"},
    "gecf_agmr_2026": {
        "url": "https://www.gecf.org/Portals/0/xBlog/uploads/2026/3/31/GECFAGMR2026-PUBLICVERSION.pdf",
        "what": "GECF Annual Gas Market Report 2026: the 2025 average TFDE "
                "spot charter rate was $20,000 a day, half of 2024 and a "
                "record low. Its figure 159 charts 2025 shipping cost by "
                "route; the numbers are in the picture, not the text",
        "status": "fetched"},
    "iea_gmr_2026q1": {
        "url": "https://www.iea.org/files/f746c0aa-03f3-47ba-a0d9-b45c3c758150/GasMarketReport%2CQ1-2026.pdf",
        "what": "IEA Gas Market Report Q1-2026: 2025 average spot charter "
                "rates USD 40,250/day Atlantic, 33,000 Pacific; five-year "
                "averages 103,400 and 102,200",
        "status": "fetched"},
    "gaffney_accc_2025_12": {
        "url": "https://www.accc.gov.au/system/files/gas-inquiry-lng-netback-price-series-gaffneycline-december-2025-report-final1.pdf",
        "what": "Gaffney Cline for the ACCC, December 2025: US Gulf to Asia, "
                "9,300 nautical miles with a round-trip Panama fee, "
                "$2.37/MMBtu in 2H 2025, for a NEW vessel at long-term "
                "average charter rates",
        "status": "fetched"},
    "kmg_ar_2025_midstream": {
        "url": "https://ar2025.kmg.kz/pdf/ar/en/strategic-report_operating-review_midstream.pdf",
        "what": "KazMunayGas annual report 2025, midstream: weighted average "
                "export tariffs 2025 (KazTransOil 11,300 tenge per tonne per "
                "1,000 km; CPC $36 a tonne, $38 for Kazakh volumes to the "
                "marine terminal); CPC length 1,511 km",
        "status": "fetched"},
    "kmg_fx_2025": {
        "url": "https://ar2025.kmg.kz/pdf/ar/en/strategic-report_financial-overview.pdf",
        "what": "average 2025 exchange rate 521.31 tenge per US dollar",
        "status": "fetched"},
    "transmountain_tariff_120": {
        "url": "https://docs.transmountain.com/Tolls-and-Tariffs/Interim_Tariff_No._120.pdf",
        "what": "Trans Mountain Interim Tariff No. 120, effective 1 May 2025: "
                "net tolls ex-Edmonton in Canadian dollars per cubic metre. "
                "Westridge heavy crude, tank metered: 87.3017 on the first "
                "schedule (81.2716 fixed + 6.0301 variable), and 79.9133, "
                "74.3721, 72.5250, 67.5379 on the four that follow. The "
                "extract did not carry the schedules' headings, so which "
                "shipper class each belongs to is NOT READ. Westridge dock "
                "charges are extra",
        "status": "fetched"},
    "boc_annual_fx": {
        "url": "https://www.bankofcanada.ca/rates/exchange/annual-average-exchange-rates/",
        "what": "Bank of Canada annual average 2025: 1 US dollar = 1.3978 "
                "Canadian dollars",
        "status": "fetched"},
}

NOT_FOUND = [
    "OPEC's route definitions: ship size, and which ports 'EAST' and 'WEST' "
    "mean. The bulletin's definitions page did not list them. ME/WEST and "
    "WEST/USGC are staged but not used to fit a rate, because the distance "
    "is a guess without them.",
    "A 2025 ANNUAL average LNG shipping cost by route in numbers. GECF's "
    "annual report has it as a chart only. What was found is one quarter "
    "(2Q25), one month (July 2025), one modelled year (FTI) and one long-run "
    "cost (Gaffney Cline).",
    "A grain rate for the Black Sea, Argentina or Australia. The IGC "
    "publishes them; its public file is a sample with scrambled numbers.",
    "Tariffs for Baku-Ceyhan, Iraq-Turkey, Goreh-Jask, the Saudi East-West "
    "line, the UAE line and SUMED. A shipping agent's page gives Baku-Ceyhan "
    "at $3.50 to $5.00 a barrel with no date; it is a search excerpt and is "
    "not staged as a figure.",
    "Any rail tariff for the three rail lanes.",
    "The headings of Trans Mountain's five toll schedules (see the source "
    "note).",
]


def lane_km(world, lane):
    e = next(e for e in world["edges"] if e["id"] == lane)
    return e["distance_km"]["value"]


def main():
    import build_world as bw
    import searoute
    world = json.loads((ROOT / "data" / "world.json").read_text("utf-8"))
    tolls = json.loads((ROOT / "data" / "m101_staging" / "tolls.json")
                       .read_text("utf-8"))
    ports = {n["id"]: n["port"] for n in world["nodes"] if n.get("port")}
    mmbtu_t = bw.MMBTU_PER_TONNE_LNG
    bbl_t = bw.BBL_PER_TONNE_CRUDE

    def cape_km(a, b):
        pa, pb = ports[a], ports[b]
        r = searoute.searoute([pa["lon"]["value"], pa["lat"]["value"]],
                              [pb["lon"]["value"], pb["lat"]["value"]],
                              units="km",
                              restrictions=["northwest", "suez", "panama"])
        return r["properties"]["length"]

    panama_grain = tolls["panama"]["grain"]["laden_per_tonne"]
    panama_lng_rt = tolls["panama"]["lng"]["round_trip_per_tonne"]
    rows = []

    def add(cargo, route, usd_t, km, src, basis, dist_note, toll=0.0,
            note=""):
        net = usd_t - toll
        rows.append({
            "cargo": cargo, "route": route, "usd_per_tonne": round(usd_t, 2),
            "canal_toll_inside": round(toll, 2), "km": round(km),
            "per_1000km": round(net / km * 1000, 3), "basis": basis,
            "source": src, "distance": dist_note, "note": note})

    # ---- crude: OPEC, 2025 annual averages, $/t --------------------------
    for route, usd, lane in (
            ("Middle East to East", 17.19, "saudi_arabia__china"),
            ("West Africa to East", 25.73, "west_africa__china"),
            ("West Africa to US Gulf", 21.27, "west_africa__united_states")):
        add("crude_oil", route, usd, lane_km(world, lane),
            "opec_asb_2026_dirty_costs", "spot, 2025 average",
            f"the model's lane {lane}")
    for route, usd in (("Middle East to West", 13.69),
                       ("West to US Gulf", 15.88),
                       ("Indonesia to East", 18.64),
                       ("Caribbean to US East Coast", 17.02),
                       ("Mediterranean to Mediterranean", 12.54),
                       ("Mediterranean to West", 20.41)):
        rows.append({"cargo": "crude_oil", "route": route,
                     "usd_per_tonne": usd, "km": None, "per_1000km": None,
                     "basis": "spot, 2025 average",
                     "source": "opec_asb_2026_dirty_costs",
                     "distance": "not assigned: the route's ports are not "
                                 "defined in the source",
                     "note": "short routes cost 12 to 20 a tonne whatever "
                             "their length: a sign of a fixed part"})

    # ---- grain: USDA, 2025 annual averages, $/t --------------------------
    add("grain", "US Gulf to Japan", 50.83,
        lane_km(world, "united_states__japan"), "usda_gtor_2025q4",
        "spot, 2025 average", "the model's lane united_states__japan "
        "(through Panama)", toll=panama_grain,
        note="the quoted rate includes the canal; the staged Panama grain "
             "toll is taken out so it is not charged twice")
    add("grain", "US Gulf to China", 49.74,
        lane_km(world, "united_states__china"), "usda_gtor_2025q4",
        "spot, 2025 average", "the model's lane united_states__china "
        "(through Panama)", toll=panama_grain, note="as above")
    add("grain", "US Gulf to Rotterdam", 23.69,
        lane_km(world, "united_states__europe_nw"), "usda_gtor_2025q4",
        "spot, 2025 average", "the model's lane united_states__europe_nw")
    add("grain", "US Gulf to Mexico", 14.94,
        lane_km(world, "united_states__mexico"), "usda_gtor_2025q4",
        "spot, 2025 average", "the model's lane united_states__mexico",
        note="a 1,300 km voyage at 15 a tonne: nearly all fixed cost")
    add("grain", "US Pacific Northwest to Japan", 28.09,
        lane_km(world, "canada__japan__crude"), "usda_gtor_2025q4",
        "spot, 2025 average", "STAND-IN: the model's Vancouver to Yokohama "
        "distance; the model has no US Pacific port")
    add("grain", "Santos to Shanghai", 37.73,
        lane_km(world, "brazil__china"), "usda_brazil_2025",
        "negotiated, 2025 average", "the model's lane brazil__china "
        "(Santos to Ningbo)")
    add("grain", "Santos to Hamburg", 35.40,
        lane_km(world, "brazil__europe_nw"), "usda_brazil_2025",
        "negotiated, 2025 average", "the model's lane brazil__europe_nw "
        "(Santos to Rotterdam)")

    # ---- LNG: $/MMBtu x MMBtu per tonne ----------------------------------
    def lng(route, usd_mmbtu, km, src, basis, dist_note, toll=0.0, note=""):
        add("lng", route, usd_mmbtu * mmbtu_t, km, src, basis, dist_note,
            toll=toll, note=f"{usd_mmbtu} $/MMBtu x {mmbtu_t:.4f} MMBtu/t"
            + (". " + note if note else ""))

    lng("Gladstone to Tokyo, whole voyage cost", 0.86, 3750 * NM_KM,
        "fti_accc_2025_12", "modelled, 2025",
        "the source's 3,750 nautical miles",
        note="round voyage, so the empty return is inside it. 45% of it is "
             "boil-off, which is cargo lost, not freight paid")
    fti = {"charter": 1307, "fuel": 64, "boil_off": 1345, "port": 269,
           "total": 2997, "capacity_mmbtu": 3491021}
    no_boil = (fti["total"] - fti["boil_off"]) * 1000 / fti["capacity_mmbtu"]
    lng("Gladstone to Tokyo, without boil-off", round(no_boil, 4),
        3750 * NM_KM, "fti_accc_2025_12", "modelled, 2025",
        "the source's 3,750 nautical miles",
        note="charter 1,307 + fuel 64 + port 269 thousand dollars over "
             "3,491,021 MMBtu")
    lng("US Gulf to SW Europe", 0.6,
        lane_km(world, "united_states__europe_med"), "gecf_feature_2026_07",
        "spot, 2Q25 only", "the model's lane united_states__europe_med "
        "(Houston to Marseille)")
    lng("US Gulf to NE Asia round the Cape", 1.8,
        cape_km("united_states", "japan"), "gecf_feature_2026_07",
        "spot, 2Q25 only", "searoute, Houston to Yokohama avoiding both "
        "canals")
    lng("US Gulf to NE Asia through Panama", 1.6,
        lane_km(world, "united_states__japan"), "gecf_feature_2026_07",
        "spot, July 2025 only", "the model's lane united_states__japan",
        toll=panama_lng_rt,
        note="the staged round-trip Panama LNG toll is taken out; whether "
             "GECF's figure includes the canal is not stated")
    lng("US Gulf to Asia, new ship at long-run rates", 2.37, 9300 * NM_KM,
        "gaffney_accc_2025_12", "long-run cost, 2H25",
        "the source's 9,300 nautical miles", toll=panama_lng_rt,
        note="includes a round-trip Panama fee, taken out at the staged "
             "toll")

    # ---- pipelines -------------------------------------------------------
    kzt = 521.31
    add("crude_oil (pipeline)", "CPC, Tengiz to Novorossiysk", 38.0, 1511,
        "kmg_ar_2025_midstream", "published tariff, 2025",
        "the source's 1,511 km",
        note="includes the marine terminal; 36 averaged over all shippers")
    add("crude_oil (pipeline)", "KazTransOil export lines (Atyrau-Samara)",
        11300 / kzt, 1000, "kmg_ar_2025_midstream", "published tariff, 2025",
        "per 1,000 km by definition",
        note=f"11,300 tenge at {kzt} to the dollar (kmg_fx_2025)")
    cad = 1.3978
    m3_per_bbl = 1 / 6.289
    for label, cad_m3 in (("highest schedule", 87.3017),
                          ("lowest schedule", 67.5379)):
        usd_bbl = cad_m3 / cad * m3_per_bbl
        add("crude_oil (pipeline)",
            f"Trans Mountain, Edmonton to Westridge, heavy, {label}",
            usd_bbl * bbl_t, 1150, "transmountain_tariff_120",
            "published toll, from May 2025",
            "1,150 km: RECOLLECTION, not in any fetched source",
            note=f"C${cad_m3}/m3 / {cad} / 6.289 bbl per m3 = "
                 f"${usd_bbl:.2f} a barrel, x {bbl_t} bbl/t. Dock charges "
                 "extra")

    def rng(cargo, keep):
        v = [r["per_1000km"] for r in rows
             if r["cargo"] == cargo and r["per_1000km"] and keep(r)]
        return [min(v), max(v)]

    long_haul = lambda r: r["km"] and r["km"] > 5000
    summary = {
        "today": {"sea, every cargo": 1.0, "pipeline": 0.6},
        "crude_oil, sea, long haul": rng("crude_oil", long_haul),
        "grain, sea, long haul": rng("grain", long_haul),
        "lng, sea, 2025 spot": rng("lng", lambda r: "spot" in r["basis"]),
        "lng, sea, modelled or long-run": rng(
            "lng", lambda r: "spot" not in r["basis"]),
        "crude_oil, pipeline tariff": rng("crude_oil (pipeline)",
                                          lambda r: True),
    }
    # the two-route test of decision 3, on the pairs that share a ship class
    def two(a, b):
        ra = next(r for r in rows if r["route"] == a)
        rb = next(r for r in rows if r["route"] == b)
        ua = ra["usd_per_tonne"] - ra.get("canal_toll_inside", 0)
        ub = rb["usd_per_tonne"] - rb.get("canal_toll_inside", 0)
        slope = (ub - ua) / (rb["km"] - ra["km"]) * 1000
        fixed = ua - slope * ra["km"] / 1000
        lo, hi = sorted((ra["per_1000km"], rb["per_1000km"]))
        return {"routes": [a, b], "per_1000km": [lo, hi],
                "disagree_pct": round((hi / lo - 1) * 100, 1),
                "fixed_plus_rate": {"fixed_per_tonne": round(fixed, 2),
                                    "per_1000km": round(slope, 3)}}
    tests = {
        "crude_oil": two("Middle East to East", "West Africa to East"),
        "grain, US Gulf": two("US Gulf to Rotterdam", "US Gulf to Japan"),
        "grain, Brazil": two("Santos to Hamburg", "Santos to Shanghai"),
        "lng, 2Q25 spot": two("US Gulf to SW Europe",
                              "US Gulf to NE Asia round the Cape"),
    }
    def mean(cargo, keep):
        v = [r["per_1000km"] for r in rows
             if r["cargo"] == cargo and r["per_1000km"] and keep(r)]
        return round(sum(v) / len(v), 4), len(v)
    # THE HUMAN'S CHOICES at M103's stop (2027-01-01, "1a 2a 3a 4a"):
    # one rate per cargo, the mean of its long-haul routes; gas at 2025
    # spot; boil-off is not freight; pipelines keep 0.6, unsourced, with the
    # published tariffs probed as a separate case.
    own_lane = lambda r: long_haul(r) and "STAND-IN" not in r["distance"]
    chosen = {
        "decided": "2027-01-01, by the human: 1a 2a 3a 4a",
        "rule": "one rate per cargo per 1,000 km: the mean of its long-haul "
                "routes (over 5,000 km) measured on a real lane. Gas: the "
                "2025 spot rows with no canal toll inside the quote. "
                "Boil-off is not freight. Pipelines and rail are unchanged.",
        "per_1000km": {
            "crude_oil": mean("crude_oil", own_lane)[0],
            "grain": mean("grain", own_lane)[0],
            "lng": mean("lng", lambda r: "spot" in r["basis"]
                        and not r["canal_toll_inside"])[0]},
        "routes_used": {
            "crude_oil": mean("crude_oil", own_lane)[1],
            "grain": mean("grain", own_lane)[1],
            "lng": mean("lng", lambda r: "spot" in r["basis"]
                        and not r["canal_toll_inside"])[1]},
        "pipeline_tariff_case": {
            "caspian__europe_med__pipe": 38.0,
            "caspian__russia__pipe_per_1000km": round(11300 / kzt, 4)},
    }
    out = {"milestone": "M103 (freight by cargo, staged)", "chosen": chosen,
           "retrieved": "2027-01-01", "wired_into": "data/world.json since M105: the three chosen sea rates, through tools/build_world.py",
           "unit": "US dollars per tonne; per_1000km is dollars per tonne "
                   "per 1,000 km after any canal toll inside the quote is "
                   "taken out",
           "conversions": {"mmbtu_per_tonne_lng": mmbtu_t,
                           "bbl_per_tonne_crude": bbl_t,
                           "nautical_mile_km": NM_KM,
                           "cad_per_usd_2025": cad, "kzt_per_usd_2025": kzt,
                           "bbl_per_m3": 6.289},
           "sources": SOURCES, "rows": rows, "summary": summary,
           "two_route_test": tests, "not_found": NOT_FOUND}
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")

    print(f"{'cargo':22}{'route':52}{'$/t':>8}{'km':>8}{'per 1,000 km':>14}"
          "  basis")
    for r in rows:
        if r["km"] is None:
            continue
        print(f"{r['cargo']:22}{r['route'][:50]:52}"
              f"{r['usd_per_tonne']:8.2f}{r['km']:8d}{r['per_1000km']:14.2f}"
              f"  {r['basis']}")
    print()
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print()
    for k, v in tests.items():
        print(f"  {k}: {v['per_1000km']} disagree {v['disagree_pct']}%; "
              f"as fixed + rate: {v['fixed_plus_rate']}")
    print(f"\n  chosen: {chosen['per_1000km']} from {chosen['routes_used']} routes")
    print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
