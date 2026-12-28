"""M32: the seasons backtest — does the model breathe on reality's calendar?

Three questions, three sections, one stored scorecard
(snapshots/seasons_scorecard.json):

(a) THE CYCLE. The first backtest in this project that scores the
    BASELINE — the undisturbed world's emergent stock cycle against the
    observed one. Like-with-like (M26's discipline): the NASS quarterly
    readings are stocks ON Dec 1 / Mar 1 / Jun 1 / Sep 1, which are the
    CLOSINGS of periods 11 / 2 / 5 / 8 under the 2026-01 origin, so the
    comparison happens at exactly those four points — never a blended
    year, and never an interpolated month scored as if observed. Japan
    and Korea LNG are scored against JODI's monthly closing stocks, the
    same series their openings came from (later months of it — the
    opening used Dec 2025; the scorecard reads Jan-Jun 2026).

(b) SENSITIVITY, per the Phase 4 store: the grain carry, the LNG carry
    and the harvest amplitude each perturbed +/-20%, and which
    conclusions flip recorded queryably. A conclusion that dies inside
    its own numbers' uncertainty is labelled, never quoted bare.

(c) THE WINDOW SWEEP — the question only a seasonal world can ask: the
    same four-month Hormuz closure (the frozen contested ops, values
    untouched) landed at five different starting months. If the calendar
    is real, WHEN now changes WHO GOES SHORT.

Circularity: the NASS quarterly SHAPE and JODI's 2026 monthly levels are
SCORECARD (they anchor nothing in the dataset — the profiles came from
harvest calendars and import shapes, the openings from 2025 readings).
The one shared link is stated in section (a): the US store's opening
interpolates the Dec-1/Mar-1 readings, so the Mar-1 comparison point is
partially constrained by curation and is flagged in the output.

Instrumentation, never scenario vocabulary — like tools/hormuz_2026.py.
Run:  python tools/m32_seasons.py
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                  # noqa: E402
from engine.solver import solve, periods_of               # noqa: E402
from engine.world import load                             # noqa: E402

OUT = ROOT / "snapshots" / "seasons_scorecard.json"

# The observed quarterly path, corn + wheat, Mt (nass_grst_2025_26 +
# usda_ah697 — the same figures staged at M28; SCORECARD side).
OBSERVED_US_GRAIN = {  # closing of period -> (label, Mt)
    2: ("Mar 1 2026", 9.02 * 25.4 + 1.30 * 27.2155),
    5: ("Jun 1 2026", 5.29 * 25.4 + 0.920 * 27.2155),
    8: ("Sep 1 2025", 1.53 * 25.4 + 2.12 * 27.2155),
    11: ("Dec 1 2025", 13.3 * 25.4 + 1.68 * 27.2155),
}
# JODI closing stocks, million m3 gaseous, Jan-Jun 2026 (jodi_gas;
# SCORECARD side — the dataset used only the Dec 2025 reading).
GAS_MM3_PER_MT = 48.7 * 28.316846592
OBSERVED_LNG_MM3 = {
    "japan": {1: 6473.0, 2: 6623.0, 3: 6749.0},
    "south_korea": {1: 4414.0, 2: 3732.0, 3: 3363.0},
}


def stock_path(sol, node, commodity, store):
    return sol.stock_curve(node, commodity, store)


def scale_store(world, node_id, commodity, factor):
    """A copy of the world with one (node, commodity)'s store carry
    costs scaled — instrumentation on the World objects, pure."""
    w = copy.deepcopy(world)
    for st in w.node(node_id).stores_of(commodity):
        st.carry_cost *= factor
    return w


def scale_profile_amplitude(world, node_id, commodity, factor):
    """Production-profile weights pulled toward (factor<1) or away from
    (factor>1) flat: w' = 1 + factor*(w-1), clipped at zero and
    rescaled to mean exactly 1. Stated method, and the clip matters —
    a harvest profile holds zero months."""
    w = copy.deepcopy(world)
    n = w.node(node_id)
    prof = n.production_profile[commodity]
    scaled = [max(0.0, 1.0 + factor * (x - 1.0)) for x in prof]
    k = len(scaled) / sum(scaled)
    n.production_profile[commodity] = [x * k for x in scaled]
    return w


def grain_cycle_metrics(sol):
    path = stock_path(sol, "united_states", "grain", "all_positions")
    points = {}
    for p, (label, obs) in OBSERVED_US_GRAIN.items():
        model = path[p - 1]
        points[label] = {"period_closing": p, "observed_mt": round(obs, 3),
                         "model_mt": round(model, 3),
                         "error_pct": round((model - obs) / obs * 100, 1)}
    trough_month = path.index(min(path)) + 1
    peak_month = path.index(max(path)) + 1
    amp_model = max(path) - min(path)
    amp_obs = (max(v for _, v in OBSERVED_US_GRAIN.values())
               - min(v for _, v in OBSERVED_US_GRAIN.values()))
    return {
        "monthly_closing_path_mt": [round(v, 2) for v in path],
        "points": points,
        "trough_month": trough_month,
        "peak_month": peak_month,
        "amplitude_model_mt": round(amp_model, 2),
        "amplitude_observed_quarterly_mt": round(amp_obs, 2),
        "amplitude_ratio": round(amp_model / amp_obs, 4),
    }


def main():
    world = load(ROOT / "data" / "world.json")
    T = periods_of(world)
    base = solve(world)

    # ---- (a) the cycle ------------------------------------------------
    grain = grain_cycle_metrics(base)
    grain["caveats"] = [
        "the Mar-1 point is PARTIALLY CONSTRAINED: the store's opening "
        "interpolates the Dec-1 and Mar-1 readings, so agreement there "
        "is earned only against the interpolation's linearity",
        "WITHDRAWN at M92: this said the drawdown is too deep because one "
        "silo bridges the whole world's seasons. Measured, that is not the "
        "cause: giving every grower its own harvest and full-size silo "
        "leaves most of the Sep-1 gap. Spare crop that the real world does "
        "not have, and stock held elsewhere, each explain more. See "
        "snapshots/grain_probe.json",
    ]

    lng_cycles = {}
    for nid, obs in OBSERVED_LNG_MM3.items():
        path = stock_path(base, nid, "lng", "terminal_tanks")
        rows = {}
        for month, mm3 in obs.items():
            rows[f"month_{month}"] = {
                "observed_mt": round(mm3 / GAS_MM3_PER_MT, 3),
                "model_mt": round(path[month - 1], 3)}
        lng_cycles[nid] = {
            "monthly_closing_path_mt": [round(v, 2) for v in path],
            "observed_vs_model": rows,
            "finding": (
                "the model DUMPS the opening stock at the first "
                "opportunity and rebuilds at the last month the closing "
                "bound allows; reality holds through winter. The same "
                "mechanism M25 measured on the SPR: waiting pays only "
                "when the month-on-month price rise covers the carry, "
                "and cryogenic carry (17.25/t-month) dwarfs this "
                "baseline's gradients. A riskless model holds stock for "
                "arbitrage or a bound, never for fear; the gap between "
                "these rows is the price of assuming away the tail."),
        }

    # ---- (b) sensitivity ---------------------------------------------
    def conclusions(sol):
        g = grain_cycle_metrics(sol)
        jp = stock_path(sol, "japan", "lng", "terminal_tanks")
        return {
            "grain_trough_month": g["trough_month"],
            "grain_amplitude_ratio": g["amplitude_ratio"],
            "no_month_short": not sol.period_shortages,
            "japan_tank_empty_by_end_feb": jp[1] < 1e-6,
        }

    base_c = conclusions(base)
    sensitivity = {"base": base_c, "cases": {}}
    cases = {
        "grain_carry_+20%": scale_store(world, "united_states", "grain", 1.2),
        "grain_carry_-20%": scale_store(world, "united_states", "grain", 0.8),
        "lng_carry_+20%": scale_store(world, "japan", "lng", 1.2),
        "lng_carry_-20%": scale_store(world, "japan", "lng", 0.8),
        "harvest_amplitude_+20%": scale_profile_amplitude(
            world, "united_states", "grain", 1.2),
        "harvest_amplitude_-20%": scale_profile_amplitude(
            world, "united_states", "grain", 0.8),
    }
    for name, w in cases.items():
        c = conclusions(solve(w))
        flips = [k for k in base_c
                 if isinstance(base_c[k], bool) and c[k] != base_c[k]]
        sensitivity["cases"][name] = {**c, "flips": flips}

    # ---- (c) the window sweep ----------------------------------------
    frozen = json.loads(
        (ROOT / "scenarios" / "hormuz_2026_timed.json").read_text())
    ops = [m for m in frozen["modifications"]
           if m["op"] != "authorize_drawdown"]   # the shock alone
    sweep = {}
    for start in (1, 3, 5, 7, 9):
        end = start + 3
        mods = [dict(m, periods=[start, end]) for m in ops]
        sol = solve(shock.apply(world, {"name": f"hormuz m{start}-{end}",
                                        "modifications": mods}))
        by_c = {}
        for s in sol.shortages:
            by_c[s["commodity"]] = by_c.get(s["commodity"], 0.0) + s["volume"]
        sweep[f"months_{start}-{end}"] = {
            "unmet_total_mt": round(sum(by_c.values()), 3),
            "unmet_by_commodity": {k: round(v, 3)
                                   for k, v in sorted(by_c.items())},
        }

    totals = {k: v["unmet_total_mt"] for k, v in sweep.items()}
    worst = max(totals, key=totals.get)
    best = min(totals, key=totals.get)
    windows = {
        "note": ("the frozen hormuz_2026_contested ops, values untouched, "
                 "four months long, landed at five different starting "
                 "months — no authorisation, so this is the shock alone. "
                 "Before the seasons every window was the same window."),
        "sweep": sweep,
        "worst_window": worst,
        "best_window": best,
        "spread_mt": round(totals[worst] - totals[best], 3),
    }

    from m94_silos import score_silos, show   # late: it imports m92, which
    silo_cycles = score_silos()               # imports this file

    out = {
        "what": "M32 — the seasons backtest: the baseline's own cycle "
                "scored like-with-like, the sensitivities, and the "
                "window sweep",
        "built_with": "tools/m32_seasons.py",
        "us_grain_cycle": grain,
        "silo_cycles": silo_cycles,
        "lng_cycles": lng_cycles,
        "sensitivity": sensitivity,
        "window_sweep": windows,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"wrote {OUT}")
    show(silo_cycles)
    print(f"grain: trough month {grain['trough_month']}, amplitude ratio "
          f"{grain['amplitude_ratio']}, point errors "
          f"{[p['error_pct'] for p in grain['points'].values()]}%")
    print(f"window sweep: worst {worst} ({totals[worst]} Mt), best {best} "
          f"({totals[best]} Mt), spread {windows['spread_mt']} Mt")
    for name, c in sensitivity["cases"].items():
        if c["flips"]:
            print(f"  FLIPS under {name}: {c['flips']}")


if __name__ == "__main__":
    main()
