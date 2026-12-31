"""M101: what each canal charges a tonne of each cargo, from the published tariffs.

Reads nothing from the dataset except the cargo sizes it already carries.
Writes data/m101_staging/tolls.json. Wired into nothing: the probe reads the
staged file, and the dataset is not touched until the human has seen the
probe.

Every input below was FETCHED WHOLE on 2026-12-31 unless its note says
otherwise. The arithmetic is this file's own and is written out in the
staged record so each toll can be taken apart.

    python tools/m101_tolls.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "m101_staging" / "tolls.json"

SOURCES = {
    "sca_circular_7_2023": {
        "url": "https://www.suezcanal.gov.eg/Arabic/Navigation/NavigationCirculars/Documents/english72023.pdf",
        "what": "Suez Canal Authority, transit dues schedules applicable from "
                "15 January 2024 (SDR per Suez Canal net ton, banded)",
        "status": "fetched"},
    "leth_suez_calculator": {
        "url": "http://lethagencies.com/suez-calculator",
        "what": "Leth Agencies: Suez Canal net tonnage for standard ship sizes",
        "status": "fetched"},
    "canalagent_surcharges_2026": {
        "url": "https://canalagent.com/suez-canal-tolls-and-surcharges-2026",
        "what": "surcharges before 15 July 2026: crude laden 25% / ballast "
                "15%, dry bulk 10%, LNG 7% (citing SCA periodicals 16-26/2026)",
        "status": "fetched"},
    "gcaptain_suez_2023": {
        "url": "https://gcaptain.com/suez-canal-authority-raises-toll-surcharges-for-tankers",
        "what": "the 25% laden / 15% ballast crude surcharge took effect on "
                "1 April 2023",
        "status": "search_excerpt"},
    "imf_quarterly_2025_07": {
        "url": "https://www.imf.org/-/media/files/data/imf-finance/quarterly-financial-statements/2025/q1-fy2026-quarterly-report-for-posting-revised.pdf",
        "what": "SDR 1 = US$1.35491 at 31 July 2025",
        "status": "fetched"},
    "acp_tariff_1010": {
        "url": "https://pancanal.com/en/maritime-services/maritime-tariff",
        "what": "Panama Canal Authority, tolls item 1010: fixed tariff per "
                "transit plus a capacity tariff, effective 1 January 2025",
        "status": "fetched"},
    "acp_notes_2025": {
        "url": "https://pancanal.com/wp-content/uploads/2021/08/Notes-on-tolls-maritime-tariffs-jan-2025-final.pdf",
        "what": "size categories (regular / super / neopanamax); a ship in "
                "ballast pays 85% of the laden toll",
        "status": "fetched"},
    "waypoint_panama_charts": {
        "url": "https://waypointports.com/panama-canal/transit-estimation-charts",
        "what": "a Suezmax tanker: 71,727 PC/UMS, 159,031 dwt, 130,000 t of "
                "cargo; a Panamax bulker: 75,000 dwt",
        "status": "fetched"},
}

SDR_USD = 1.35491
BANDS = (5000, 5000, 10000, 20000, 30000, 50000)      # then "the rest"

# SDR per Suez Canal net ton, by band: (laden, ballast)
SUEZ_RATES = {
    "crude_oil": ((11.04, 7.82, 5.91, 2.93, 2.53, 2.17, 2.13),
                  (9.40, 6.64, 5.04, 2.50, 2.14, 1.85, 1.82)),
    "grain": ((10.13, 7.74, 6.12, 2.24, 1.97, 1.85, 1.77),
              (8.62, 6.58, 5.21, 1.89, 1.68, 1.58, 1.50)),
    "lng": ((10.42, 8.11, 7.02, 5.43, 5.03, 4.80, 4.67),
            (8.87, 6.89, 5.97, 4.61, 4.27, 4.08, 3.97)),
}
# surcharge on the normal dues in force through 2025: (laden, ballast)
SUEZ_SURCHARGE = {"crude_oil": (0.25, 0.15), "grain": (0.10, 0.10),
                  "lng": (0.07, 0.07)}

# The ship each cargo is priced on. One ship per cargo, used at both canals
# wherever the source allows it.
LNG_T_PER_M3 = 72000.0 / 170000.0     # the dataset's own riviera_lng figure
SHIPS = {
    "crude_oil": {
        "ship": "Suezmax tanker",
        "scnt": 78500, "scnt_note": "centre of Leth's 74,000-83,000",
        "cargo_t": 130000.0, "cargo_note": "waypoint_panama_charts",
        "panama": ("neopanamax", 300000.0, 3.25, 71727,
                   "PC/UMS tons (waypoint_panama_charts)")},
    "grain": {
        "ship": "Panamax bulk carrier",
        "scnt": 40500, "scnt_note": "centre of Leth's 39,000-42,000",
        "cargo_t": 65000.0,
        "cargo_note": "the dataset's own usgc_vessels figure",
        "panama": ("super", 100000.0, 1.50, 75000,
                   "deadweight tons (waypoint_panama_charts)")},
    "lng": {
        "ship": "membrane LNG carrier",
        "scnt": 85000,
        "scnt_note": "Leth: about 85,000 for a 145,000 m3 membrane ship",
        "cargo_t": round(145000 * LNG_T_PER_M3, 1),
        "cargo_note": "145,000 m3 x the dataset's 72,000 t per 170,000 m3",
        "panama": ("neopanamax", 300000.0, 2.05, 170000,
                   "m3 of cargo capacity; carries the dataset's 72,000 t"),
        "panama_cargo_t": 72000.0},
}


def suez_dues(rates, scnt):
    """Banded dues in SDR for one transit."""
    left, total = scnt, 0.0
    for size, rate in zip(BANDS, rates):
        take = min(left, size)
        total += take * rate
        left -= take
    return total + left * rates[-1]


def main():
    out = {"milestone": "M101 (the canal tolls, staged)",
           "retrieved": "2026-12-31", "wired_into": "nothing",
           "unit": "US dollars per tonne of cargo, one model cost unit read "
                   "as one dollar per tonne (the war_risk block's reading)",
           "tariff_year": "2025, the dataset's baseline year",
           "sdr_usd": SDR_USD, "sources": SOURCES, "suez": {}, "panama": {},
           "not_modelled": [
               "pilotage, tugs, mooring and agency fees",
               "the SCA's rebates for long-haul routes between the Americas "
               "and Asia (canalagent_surcharges_2026)",
               "Panama's reservation, auction and fresh-water charges",
               "the 2026 surcharge rises (37% / 22% / 19% from 15 July 2026)"],
           "open": [
               "SUMED's tariff is not public; the probe tries it at the "
               "canal's crude toll and at nothing",
               "whether the cargo also pays for the empty ship's return: "
               "both are staged, the human chooses",
               "the dry bulk and LNG surcharges are sourced as 'before 15 "
               "July 2026'; their start dates were not found"]}
    for c, ship in SHIPS.items():
        laden_r, ballast_r = SUEZ_RATES[c]
        s_laden, s_ballast = SUEZ_SURCHARGE[c]
        laden = suez_dues(laden_r, ship["scnt"]) * (1 + s_laden) * SDR_USD
        ballast = suez_dues(ballast_r, ship["scnt"]) * (1 + s_ballast) * SDR_USD
        cargo = ship["cargo_t"]
        out["suez"][c] = {
            "ship": ship["ship"], "scnt": ship["scnt"],
            "scnt_note": ship["scnt_note"], "cargo_t": cargo,
            "cargo_note": ship["cargo_note"],
            "surcharge_laden": s_laden, "surcharge_ballast": s_ballast,
            "laden_usd": round(laden), "ballast_usd": round(ballast),
            "laden_per_tonne": round(laden / cargo, 4),
            "round_trip_per_tonne": round((laden + ballast) / cargo, 4)}
        cat, fixed, rate, units, unit_note = ship["panama"]
        p_laden = fixed + rate * units
        p_cargo = ship.get("panama_cargo_t", cargo)
        out["panama"][c] = {
            "ship": ship["ship"], "category": cat, "fixed_usd": fixed,
            "rate_usd": rate, "units": units, "unit_note": unit_note,
            "cargo_t": p_cargo, "laden_usd": round(p_laden),
            "ballast_usd": round(0.85 * p_laden),
            "laden_per_tonne": round(p_laden / p_cargo, 4),
            "round_trip_per_tonne": round(1.85 * p_laden / p_cargo, 4)}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for canal in ("suez", "panama"):
        for c, r in out[canal].items():
            print(f"{canal:7s}{c:10s} laden {r['laden_per_tonne']:6.2f}  "
                  f"round trip {r['round_trip_per_tonne']:6.2f}  $/t")


if __name__ == "__main__":
    main()
