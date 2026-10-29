"""M76: stage the sourcing pass for the LNG `switchable` stop-price —
every figure the hunt landed, the arithmetic that turns them into a
band, the expectations for the sweep, and every failed hunt — into
data/m76_staging/.

Wired into NOTHING. `tools/build_world.py` reads none of this; M77 is
where the human's choice (the carried value, off the sweep) turns the
staged band into a dataset leaf with registry entries. Every number
here was read from a document fetched in the M76 session (2026-10-28)
or is labelled recollection; the document and what it says travel
with the figure.

THE MEASURE, written down before use (decision 5): a gas-to-coal
switching price is the gas price at which a gas-fired plant's fuel
cost per MWh equals a coal-fired plant's, so it is a RANGE between the
plant efficiencies compared — the IEA's own convention is a 50%
gas plant against coal plants of 35-42% (Gas Market Report Q3-2026,
pp. 48-49). Per MMBtu of gas, at zero carbon price:

    P_gas = P_coal[$/MMBtu] x (eta_gas / eta_coal)

and with a carbon price P_CO2 [$/t] and emission factors EF [kg/MMBtu]:

    P_gas = (eta_gas/eta_coal) x (P_coal + EF_coal x P_CO2/1000)
            - EF_gas x P_CO2/1000

The coal benchmark is Newcastle FOB 6 000 kcal/kg (the Asian marker;
the four switchable nodes are Asian), 2025 average, from IEA Coal 2025;
6 000 kcal/kg is 23.811 MMBtu/t by the definitions of the units
(4.1868 kJ/kcal, 1 055.056 kJ/MMBtu), and the IEA's own "USD 104/t =
USD 15/MWh" (p. 81) reproduces that conversion (6.978 MWh/t). The
carbon term is a SENSITIVITY, not part of the band: Japan and India
have no comparable carbon price; China's and Korea's are of order
USD 10/t.

Re-run: python tools/m76_stage.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "m76_staging")
RET = "2026-10-28"

# ---- fetched inputs ------------------------------------------------------
NEWCASTLE_2025_USD_T = 104.0        # iea_coal_2025 p.76: "averaged USD 104/t in 2025"
ARA_2025_USD_T = 101.0              # iea_coal_2025 p.76: "averaged USD 101/t in 2025"
KCAL_PER_KG = 6000.0                # the benchmark's grade, stated by the IEA
KJ_PER_KCAL = 4.1868                # definition (thermochemical/IT calorie: 4.1868)
KJ_PER_MMBTU = 1055.056             # definition (1 Btu = 1 055.056 J)
MMBTU_PER_T_COAL = KCAL_PER_KG * KJ_PER_KCAL / KJ_PER_MMBTU        # 23.811
MWH_PER_T_COAL = KCAL_PER_KG * KJ_PER_KCAL / 3600.0                # 6.978
ETA_GAS = 0.50                      # iea_gmr_q3_2026 p.48: "gas-fired power plant with an efficiency of 50%"
ETA_COAL_LOW, ETA_COAL_HIGH = 0.35, 0.42   # p.48 "least efficient coal-fired power plants (around 35%)"; p.49 chart "35-42% efficiency range"
EF_COAL = 95.99                     # eia_co2_coefficients: coal, all types, kg CO2 / MMBtu
EF_GAS = 52.91                      # eia_co2_coefficients: natural gas
MMBTU_PER_T_LNG = 50.5019           # the registry's chain (doe_rglng_uprate x eia_faq_45), build_world.MMBTU_PER_TONNE_LNG
CARRIED = 303.01                    # today's leaf: ~$6/MMBtu x 50.50, recollection (M16 fallback iii)


def write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(path, ROOT))


def switching_price(coal_usd_t, eta_coal, eta_gas=ETA_GAS, p_co2=0.0):
    p_coal = coal_usd_t / MMBTU_PER_T_COAL
    ratio = eta_gas / eta_coal
    return ratio * (p_coal + EF_COAL * p_co2 / 1000.0) - EF_GAS * p_co2 / 1000.0


def per_tonne_lng(usd_mmbtu):
    return round(usd_mmbtu * MMBTU_PER_T_LNG, 2)


def main():
    p_coal_nc = NEWCASTLE_2025_USD_T / MMBTU_PER_T_COAL
    top = switching_price(NEWCASTLE_2025_USD_T, ETA_COAL_LOW)      # gas vs the LEAST efficient coal: the top
    bottom = switching_price(NEWCASTLE_2025_USD_T, ETA_COAL_HIGH)  # gas vs the MOST efficient coal: the bottom
    ara_top = switching_price(ARA_2025_USD_T, ETA_COAL_LOW)
    ara_bottom = switching_price(ARA_2025_USD_T, ETA_COAL_HIGH)
    carbon10_top = switching_price(NEWCASTLE_2025_USD_T, ETA_COAL_LOW, p_co2=10.0)
    carbon10_bottom = switching_price(NEWCASTLE_2025_USD_T, ETA_COAL_HIGH, p_co2=10.0)
    # the IEA's own Europe numbers, reproduced by the same arithmetic
    eu_gas_mwh = 16.0 * 3.412 / ETA_GAS + EF_GAS * 3.412 / ETA_GAS / 1000.0 * 86.0
    eu_coal_mwh_35 = (120.0 / MMBTU_PER_T_COAL) * 3.412 / 0.35 + EF_COAL * 3.412 / 0.35 / 1000.0 * 86.0
    band = {
        "what": "M76: the LNG `switchable` stop-price as a sourced BAND — the gas-to-coal "
                "switching range at the 2025 Newcastle coal price between the plant "
                "efficiencies the IEA's convention compares (gas 50% vs coal 35-42%), "
                "no carbon price (Japan and India have none comparable)",
        "retrieved": RET,
        "carried_today": {"value": CARRIED, "src": "recollection",
                          "note": "~$6/MMBtu x 50.50; M16 fallback (iii), never retrieved"},
        "band": {
            "floor": per_tonne_lng(bottom), "ceiling": per_tonne_lng(top),
            "floor_src": "derived:iea_coal_2025+iea_gmr_q3_2026+units",
            "ceiling_src": "derived:iea_coal_2025+iea_gmr_q3_2026+units",
            "note": (f"FLOOR {per_tonne_lng(bottom)} = ${bottom:.3f}/MMBtu: Newcastle FOB 6 000 kcal/kg "
                     f"2025 average USD {NEWCASTLE_2025_USD_T:.0f}/t (iea_coal_2025 p.76) = "
                     f"${p_coal_nc:.3f}/MMBtu of coal, x (50% gas / 42% coal) — the most efficient "
                     "coal plant the IEA's range admits (and Japan's regulatory threshold, iea_gmr_q3_2026 "
                     f"p.50). CEILING {per_tonne_lng(top)} = ${top:.3f}/MMBtu: the same coal x (50% / 35%) — "
                     "the least efficient coal plant (iea_gmr_q3_2026 p.48). Both DERIVED from fetched inputs "
                     "and the definitions of the units; neither is an observation of a buyer stopping. "
                     "The range is the IEA's switching convention applied to the Asian coal marker at zero "
                     "carbon price; a USD 10/t carbon price (China's CEA 2025 average CNY 62.36, "
                     "lseg_china_ets_2026; Korea's KAU25 KRW 8 580-12 750 = USD 5.9-9.6, ecobusiness_kets_2026) "
                     f"would lift the ends to {per_tonne_lng(carbon10_bottom)}-{per_tonne_lng(carbon10_top)}. "
                     "The carried 303.01 sits inside the band (coal at 36.4% efficiency)."),
        },
        "arithmetic": {
            "coal_mmbtu_per_t": round(MMBTU_PER_T_COAL, 4),
            "coal_mwh_per_t": round(MWH_PER_T_COAL, 4),
            "iea_own_conversion_check": {"stated": "USD 104/t = USD 15/MWh (iea_coal_2025 p.81)",
                                         "computed_usd_per_mwh": round(NEWCASTLE_2025_USD_T / MWH_PER_T_COAL, 2)},
            "newcastle_usd_per_mmbtu": round(p_coal_nc, 4),
            "switching_usd_per_mmbtu": {"gas50_vs_coal42": round(bottom, 4),
                                        "gas50_vs_coal35": round(top, 4),
                                        "carried_implies_coal_efficiency": round(ETA_GAS * p_coal_nc / (CARRIED / MMBTU_PER_T_LNG), 4)},
            "ara_cross_check_usd_per_t_lng": {"gas50_vs_coal42": per_tonne_lng(ara_bottom),
                                              "gas50_vs_coal35": per_tonne_lng(ara_top),
                                              "note": "ARA CIF USD 101/t, 2025 (iea_coal_2025 p.76): the European marker at zero carbon; the Asian nodes use Newcastle"},
            "carbon_sensitivity_usd10_per_t_co2": {"floor": per_tonne_lng(carbon10_bottom),
                                                   "ceiling": per_tonne_lng(carbon10_top),
                                                   "ef_coal_kg_per_mmbtu": EF_COAL, "ef_gas_kg_per_mmbtu": EF_GAS,
                                                   "src": "eia_co2_coefficients"},
            "iea_europe_reproduced": {
                "what": "the IEA's own March-June 2026 EU comparison (iea_gmr_q3_2026 p.48) reproduced by the same formula",
                "inputs": "TTF USD 16/MBtu, Rotterdam coal USD 120/t, EUA USD 86/t, gas 50%, least-efficient coal 35%",
                "gas_usd_per_mwh_computed": round(eu_gas_mwh, 1),
                "iea_states": "over USD 140/MWh",
                "coal35_usd_per_mwh_computed": round(eu_coal_mwh_35, 1),
                "iea_states_coal": "gas stands ABOVE the generation costs of the least efficient coal plants",
            },
            "woodmac_2023_reference": "around US$10/mmbtu for Europe at US$80/t coal with the 2023 EUA (fetched at M69): consistent with the carbon-inclusive European arithmetic, silent on Asia",
            "outer_neighbours": "the 2020 glut floor ~$2/MMBtu (eia_ngwu_1021) and oil parity 613.76/t above (the captive core) — M16's sourced ends, unchanged",
        },
        "what_the_band_does_not_represent": (
            "an observation of any buyer stopping; a forecast; a per-nation figure (one Asian block, "
            "as the registry carries it); interruptible industrial or spot-exposed South Asian buyers, "
            "whose alternatives are not coal plants — the band is the coal-capable power buyer's"),
        "choice_for_the_human": [
            {"option": "keep 303.01", "label": "recollection, now BRACKETED by a sourced band (inside it, at coal 36.4%)"},
            {"option": f"the band's midpoint {round((per_tonne_lng(bottom) + per_tonne_lng(top)) / 2, 2)}", "label": "derived: gas 50% vs coal 38.5%"},
            {"option": f"the ceiling {per_tonne_lng(top)}", "label": "derived: the least efficient coal (35%)"},
            {"option": f"the floor {per_tonne_lng(bottom)}", "label": "derived: the most efficient coal the IEA range admits (42%)"},
        ],
    }
    write("switchable_band.json", band)

    sources = {
        "iea_coal_2025": {
            "title": "IEA — Coal 2025: Analysis and forecast to 2030 (December 2025)",
            "url": "https://www.iea.org/reports/coal-2025 (page behind a bot check; the report PDF "
                   "was fetched from the mirror https://www.bta.bg/upload/11928241/Coal2025.pdf, "
                   "128 pages, cover 'Coal 2025 Analysis and forecast to 2030', CC BY 4.0)",
            "published": "2025-12-17", "retrieved": RET,
            "used_for": "Newcastle FOB 6 000 kcal/kg averaged USD 104/t in 2025 (p.76); ARA CIF USD 101/t (p.76); "
                        "'USD 19/MWh (USD 134/t) in 2024 to USD 15/MWh (USD 104/t) in 2025' (p.81) — the conversion check",
        },
        "iea_gmr_q3_2026": {
            "title": "IEA — Gas Market Report, Q3-2026, 'Spotlight on gas-to-coal switching' (pp. 46-53)",
            "url": "https://iea.blob.core.windows.net/assets/72079a0a-ec1e-48a1-b8e9-3042160b9378/GasMarketReport,Q3-2026.pdf",
            "published": "2026 (Q3)", "retrieved": RET,
            "used_for": "the switching convention: 'a gas-fired power plant with an efficiency of 50%' against "
                        "'the least efficient coal-fired power plants (around 35% of efficiency rate)' and the "
                        "chart's 'Coal-fired power generation cost (35-42% efficiency range)' (pp. 48-49); "
                        "Japan's 42% regulatory threshold (p.50); the EU March-June 2026 figures used as the "
                        "formula's cross-check (TTF > USD 16/MBtu, coal ~USD 120/t, EUA USD 86/t, gas > USD 140/MWh)",
        },
        "eia_epa_8_1": {
            "title": "EIA Electric Power Annual, Table 8.1 — Average operating heat rate for selected energy sources, 2015-2025",
            "url": "https://www.eia.gov/electricity/annual/html/epa_08_01.html",
            "published": "2026", "retrieved": RET,
            "used_for": "US fleet averages 2025: coal 10,647 Btu/kWh (32.0%), natural gas 7,781 (43.9%) — a "
                        "cross-check on the IEA range, not an input to the band",
        },
        "eia_epa_8_2": {
            "title": "EIA Electric Power Annual, Table 8.2 — Average tested heat rates by prime mover and energy source, 2015-2025",
            "url": "https://www.eia.gov/electricity/annual/html/epa_08_02.html",
            "published": "2026", "retrieved": RET,
            "used_for": "2025: coal steam 10,040 Btu/kWh (34.0%); gas combined cycle 7,535 (45.3%); gas turbine 10,975; "
                        "gas steam 10,293 — the US fleet's tested ends, bracketing the IEA convention",
        },
        "eia_co2_coefficients": {
            "title": "EIA — Carbon Dioxide Emissions Coefficients (per million Btu)",
            "url": "https://www.eia.gov/environment/emissions/co2_vol_mass.php",
            "published": "coefficients based on 2022 data", "retrieved": RET,
            "used_for": "natural gas 52.91 kg CO2/MMBtu; coal (all types) 95.99 — the carbon sensitivity only",
        },
        "lseg_china_ets_2026": {
            "title": "LSEG Carbon Research — H1 2026 China ETS Supply, Demand & Price Update (summary)",
            "url": "https://www.lseg.com/content/dam/data-analytics/en_us/documents/reports/lseg-china-ets-supply-demand-and-price-forecast-2026-summary.pdf",
            "published": "2026", "retrieved": RET,
            "used_for": "'In 2025, the Carbon Emission Allowance (CEA) price averaged CNY62.36/tonne, down from the 2024 average CNY96' — the carbon sensitivity only",
        },
        "ecobusiness_kets_2026": {
            "title": "Eco-Business — South Korea carbon prices jump nearly 50 per cent as tighter emissions caps loom (17 Feb 2026), quoting Korea Exchange",
            "url": "https://www.eco-business.com/news/south-korea-carbon-prices-jump-nearly-50-per-cent-as-tighter-emissions-caps-loom",
            "published": "2026-02-17", "retrieved": RET,
            "used_for": "KAU25 KRW 12,750 (US$9.6)/t on 12 Feb 2026, from a low of KRW 8,580 (US$5.94) in Aug 2025 — SECONDARY (quotes KRX); the carbon sensitivity only",
        },
        "instrat_euets_2025": {
            "title": "Instrat — EU ETS 2025 summary (volume-weighted average of primary auctions)",
            "url": "https://energy.instrat.pl/en/eu-ets-2025-summary/",
            "published": "2026", "retrieved": RET,
            "used_for": "'The average CO2 allowance price in 2025 amounted to EUR 73.43 per tCO2' — SECONDARY, no primary "
                        "named; the European cross-check only (not an input to the Asian band)",
        },
    }
    write("sources.json", sources)

    expectations = {
        "what": "M76: expectations for the switchable sweep, written BEFORE the sweep was run (the M58 rule)",
        "band_usd_per_t_lng": [per_tonne_lng(bottom), per_tonne_lng(top)],
        "rows": {
            "M40 implied fear": (
                f"moves INVERSELY with the value, near one-for-one by M40's arithmetic (two months' cryo rent over "
                f"the value): ~0.152 x 303.01/{per_tonne_lng(bottom)} = {0.15171 * 303.01 / per_tonne_lng(bottom):.3f} at the floor and "
                f"{0.15171 * 303.01 / per_tonne_lng(top):.3f} at the ceiling, within +/-0.02 of each"),
            "M19 peel severity": (
                "scales with the value: the peel is where the war-risk premium per tonne (104.17 x severity) meets "
                f"the switchable value, so ~{per_tonne_lng(bottom) / 104.17:.2f} at the floor, ~{CARRIED / 104.17:.2f} "
                f"carried (inside the ladder's 2.5-3.0 step), ~{per_tonne_lng(top) / 104.17:.2f} at the ceiling"),
            "2026 contested: unmet (Mt)": "UNCHANGED — the throttle pins the total (M14/M26's ceiling rule); only its price moves",
            "2026 contested: LNG through Hormuz (Mt)": "0 at every value — the crude penalty outbids the switchable value at every point of the band",
            "M62 induced shortage price (/t)": "EQUALS the value in every column (M17 drops the cheapest-to-lose buyers at their own stop-price)",
            "M62 pooling premium": "moves with the value through its shortage component only: ~2.04 Mt x (value - 303.01)",
            "hormuz_closed bill": "moves by the switchable tonnes stranded under a permanent closure x (value - 303.01): monotone, bracketed",
            "hormuz_2026 bill": "moves by the switchable tonnes stranded x (value - 303.01) — the 2026 shock strands LNG switchable slices (M64's census said so); bracketed",
            "baseline bill": "UNCHANGED — no tranche is at its bound in the undisturbed world",
            "M74 risk weight at p = 0.10": "falls as the value rises (a dearer tail is worth more dread at the same weight); bracketed",
            "M74 event mass at l = 0.5": "falls as the value rises; bracketed",
            "M64 census top group leverage": "scales with the value (the perturbation is +/-20% of the value itself); bracketed",
        },
    }
    write("expectations.json", expectations)

    failed = {
        "what": "M76: hunts that failed, recorded so they are not repeated",
        "rows": [
            "IEA Coal 2025 'Prices and costs' web page: Cloudflare bot check in the browser pane and 403 to the fetch tool — the report PDF was read from a mirror (bta.bg) instead, cover verified",
            "World Bank Pink Sheet (CMO-Historical-Data-Annual.xlsx and -Monthly.xlsx at the documented URL): both files served are the January 2025 edition — 2024 is the last year present (Coal, Australian 136.15 $/t), no 2025 average; the current edition sits at a different document id",
            "EEX / EC primary-auction 2025 annual average EUA price: no official full-year figure found; Instrat's volume-weighted EUR 73.43 kept as a secondary cross-check only",
            "Korea K-ETS 2025 annual average KAU price: not found; the KRX spot levels (via Eco-Business) kept for the carbon sensitivity only",
            "China CEA: LSEG's CNY 62.36 (2025 average) and ICAP's CNY 70.78 (secondary market) differ by series — LSEG's figure cited, the gap noted",
            "a per-nation switching price for the four Asian nodes: no document differentiates them; the IEA spotlight gives policies and volumes per country, not prices — one block, as the registry carries it",
            "EIA Today in Energy 2024-2025 fuel-switching breakevens: none found (older pieces only)",
        ],
    }
    write("failed_hunts.json", failed)
    print(f"\nband: floor {per_tonne_lng(bottom)} / ceiling {per_tonne_lng(top)} $/t LNG "
          f"(${bottom:.3f}-{top:.3f}/MMBtu); carried {CARRIED} implies coal at "
          f"{ETA_GAS * p_coal_nc / (CARRIED / MMBTU_PER_T_LNG):.1%}; "
          f"EU check: gas {eu_gas_mwh:.0f} vs coal35 {eu_coal_mwh_35:.0f} $/MWh")


if __name__ == "__main__":
    main()
