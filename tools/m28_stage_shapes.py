"""M28 staging: candidate monthly demand shapes from the retrieved series.

Build-time tool; engine/ never imports it. Run from the repo root:

    python tools/m28_stage_shapes.py

Inputs (all in data/m28_staging/raw/, all retrieved 2026-08-26):
  eurostat_gas_multi.json   nrg_cb_gasm, IC_OBS (inland consumption,
                            observed), natural gas, TJ_GCV, monthly,
                            EU27+DE,NL,FR,BE,IT,ES,EL,TR, 2023-01 on
  eurostat_lng_ti.json      nrg_ti_gasm, LNG imports (siec G3200,
                            partner TOTAL), TJ_GCV, monthly,
                            EU27+IT,ES,FR,NL,BE, 2023-01 on
  jodi_implng_jp_kr_cn_in.csv  JODI-Gas world database, IMPLNG flow,
                            JP/KR/CN/IN, monthly (M3 = million m3 of
                            gaseous equivalent; TJ rows also present)
  steo_world_liquids_monthly.json  EIA STEO table 3a, world total liquid
                            fuels consumption, Mb/d, monthly

Outputs:
  data/m28_staging/lng_monthly_shapes.json
  data/m28_staging/crude_seasonality.json

A "candidate weight" is the average of a calendar month's values over the
COMPLETE years in the averaging window, normalised so the twelve weights
have mean exactly 1 - the exact form World profiles will take at M30.
Staging carries the weights AND the underlying monthly series; which
shape a node's demand actually gets (consumption-shaped vs
import-shaped, and the missing-gas-storage caveat that separates them)
is a curation argument made at M31 in DATA_NOTES.md, not here.
"""
import csv
import json
from pathlib import Path
from statistics import mean

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "m28_staging" / "raw"
OUT = REPO / "data" / "m28_staging"

YEARS = (2023, 2024, 2025)  # complete calendar years in every series
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def jsonstat_series(doc):
    """JSON-stat 2.0 -> {geo: {'YYYY-MM': value}}."""
    dims = doc["id"]
    sizes = doc["size"]
    cat = {d: doc["dimension"][d]["category"]["index"] for d in dims}
    geo_labels = {v: k for k, v in cat["geo"].items()}
    time_labels = {v: k for k, v in cat["time"].items()}
    n_time = sizes[dims.index("time")]
    out = {}
    for flat, val in doc["value"].items():
        flat = int(flat)
        t = flat % n_time
        g = (flat // n_time) % sizes[dims.index("geo")]
        out.setdefault(geo_labels[g], {})[time_labels[t]] = val
    return out


def candidate_weights(series, years=YEARS):
    """Average each calendar month over `years`, normalise to mean 1."""
    by_month = {m: [] for m in range(1, 13)}
    for period, val in series.items():
        y, m = int(period[:4]), int(period[5:7])
        if y in years and val is not None:
            by_month[m].append(val)
    if any(not v for v in by_month.values()):
        return None
    avg = [mean(by_month[m]) for m in range(1, 13)]
    grand = mean(avg)
    return [round(a / grand, 4) for a in avg]


def shape_stats(weights):
    return {
        "max_month": MONTHS[weights.index(max(weights))],
        "min_month": MONTHS[weights.index(min(weights))],
        "max_over_min": round(max(weights) / min(weights), 3),
    }


def main():
    # --- Eurostat ---------------------------------------------------
    cons = jsonstat_series(json.loads(
        (RAW / "eurostat_gas_multi.json").read_text(encoding="utf-8")))
    lng = jsonstat_series(json.loads(
        (RAW / "eurostat_lng_ti.json").read_text(encoding="utf-8")))

    # --- JODI -------------------------------------------------------
    jodi = {}
    with (RAW / "jodi_implng_jp_kr_cn_in.csv").open() as f:
        for r in csv.DictReader(f):
            if r["UNIT_MEASURE"] == "M3":
                jodi.setdefault(r["REF_AREA"], {})[r["TIME_PERIOD"]] = \
                    float(r["OBS_VALUE"])

    entries = {}
    for label, series, src, meaning in (
        [(f"gas_consumption_{g}", s, "eurostat_nrg_cb_gasm",
          "inland natural gas consumption (IC_OBS), TJ_GCV")
         for g, s in sorted(cons.items())]
        + [(f"lng_imports_{g}", s, "eurostat_nrg_ti_gasm",
            "LNG imports from all partners (siec G3200), TJ_GCV")
           for g, s in sorted(lng.items())]
        + [(f"lng_imports_{g}", s, "jodi_gas",
            "LNG imports (IMPLNG), million m3 gaseous equivalent")
           for g, s in sorted(jodi.items())]
    ):
        w = candidate_weights(series)
        if w is None:
            entries[label] = {"src": src, "note": "incomplete years - no "
                              "candidate weights computed"}
            continue
        entries[label] = {
            "src": src,
            "series_meaning": meaning,
            "averaging_years": list(YEARS),
            "candidate_weights": w,
            **shape_stats(w),
        }

    shapes = {
        "what": "Candidate monthly demand-shape weights (mean 1) for LNG "
                "and gas, from series retrieved 2026-08-26",
        "circularity_side": "INPUT. A seasonal shape is climate and "
                            "custom, published for decades; it anchors "
                            "profiles. Nothing here is a scorecard.",
        "curation_warning": "Consumption shape and LNG-import shape "
                            "DIFFER because real gas systems put "
                            "underground storage and pipeline swing "
                            "between them; this model has neither. "
                            "Which shape a node's LNG demand honestly "
                            "carries is argued per node at M31.",
        "entries": entries,
    }
    (OUT / "lng_monthly_shapes.json").write_text(
        json.dumps(shapes, indent=1), encoding="utf-8")

    # --- crude ------------------------------------------------------
    steo = json.loads((RAW / "steo_world_liquids_monthly.json")
                      .read_text(encoding="utf-8"))
    hist = {}
    for key, val in steo["monthly_mbd"].items():
        y, mon = key.split("-")
        if int(y) in (2024, 2025):
            hist[f"{y}-{MONTHS.index(mon)+1:02d}"] = val
    w = candidate_weights(hist, years=(2024, 2025))
    crude = {
        "what": "World liquid fuels consumption seasonality, measured "
                "from EIA STEO monthly history (2024-2025)",
        "src": "eia_steo_m",
        "candidate_weights": w,
        **shape_stats(w),
        "amplitude_pct": round((max(w) - min(w)) / 2 * 100, 2),
        "finding": "The measured amplitude is ~2% of the mean. Against "
                   "this model's shocks (prices moving 160x) that is "
                   "noise: crude demand stays FLAT, and this record is "
                   "the argument. Flat-by-measurement, not "
                   "flat-by-omission.",
    }
    (OUT / "crude_seasonality.json").write_text(
        json.dumps(crude, indent=1), encoding="utf-8")

    for name, e in entries.items():
        if "candidate_weights" in e:
            print(f"{name:<28} max {e['max_month']} min {e['min_month']} "
                  f"ratio {e['max_over_min']}")
    print(f"crude amplitude +/-{crude['amplitude_pct']}% "
          f"(max {crude['max_month']}, min {crude['min_month']})")
    print("wrote lng_monthly_shapes.json, crude_seasonality.json")


if __name__ == "__main__":
    main()
