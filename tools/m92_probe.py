"""M92 probe - when other growers have harvests and silos too, does the US
silo stop being drawn 28% too far by the end of summer?

    .venv\\Scripts\\python.exe tools/m92_probe.py

The worlds, the two rival causes and nine predictions are defined in
data/m92_staging/expectations.md, committed at fff31d0 before this file
existed. Seasons and silos are put on World objects in memory. Nothing here
is data: M93 writes the dataset, after the human has chosen.

THE RANGE is the instrument that matters. A stock level the solver returns
may be one of many at the same bill (M60, M84), so at each reading date the
US silo is also pushed as low and as high as it will go with the bill held
within BILL_SLACK. Every verdict is read off that range, never off the level.

B_small (B with the eight small nodes on USDA's figures) was added after the
first run and carries no prediction; the predictions are scored on the
committed worlds only.

Writes snapshots/grain_probe.json and scores its own predictions.
"""
import copy
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import solver                                         # noqa: E402
from engine.world import load, Store                              # noqa: E402
from m32_seasons import OBSERVED_US_GRAIN                         # noqa: E402
import m91_table as m91                                           # noqa: E402

OUT = ROOT / "snapshots" / "grain_probe.json"
CARD = ROOT / "snapshots" / "pre_m93" / "seasons_scorecard.json"
STAGE = ROOT / "data" / "m91_staging"
BILL_SLACK = 1e-3
TIGHT_SLACK_MT = 5.0
FULL = ("canada", "south_africa", "caspian")
PART = ("russia", "ukraine", "argentina", "india")
READINGS = {2: "Mar 1", 5: "Jun 1", 8: "Sep 1", 11: "Dec 1"}

# Openings that are not simply the staged series' December 2025 closing.
RUSSIA = 37.09          # stocks.json derived_total 2025-12, barley left out
UKRAINE = round((20.6 + 20.8) / 2 * (6.2 + 10.45) / 18.4, 1)   # INFERRED
RUSSIA_PEAK = 45.55     # stocks.json derived_total 2026-09

# D only: three growers with a calendar and no stock series.
EXTRA_WINDOWS = {
    "china": {"wheat": {5: 2, 6: 2, 7: 1}, "corn": {7: 1, 8: 1, 9: 2, 10: 1}},
    "europe_med": {"wheat": {6: 1, 7: 1, 8: 1}, "corn": {9: 1, 10: 1}},
    "australia": {"wheat": {10: 1, 11: 1, 12: 1}},
}
EXTRA_CROPS = {"china": {"wheat": 141.0, "corn": 307.0},
               "europe_med": {"wheat": 134.492, "corn": 50.2},
               "australia": {"wheat": 28.0}}


def tables():
    """Windows, crops and counted silos for every grower, from the staging."""
    calendar = json.loads((STAGE / "calendars.json").read_text("utf-8"))
    growers = json.loads((STAGE / "growers.json").read_text("utf-8"))["rows"]
    windows = {**{k: dict(v) for k, v in m91.WINDOWS.items()}, **EXTRA_WINDOWS}
    months = calendar["growers"]["south_africa"]["corn"]["deliveries_mt"]
    windows["south_africa"]["corn"] = {int(m): v for m, v in months.items()}
    crops = {**m91.CROPS, **EXTRA_CROPS}
    silos = {}
    for g, r in growers.items():
        opening = {"russia": RUSSIA, "ukraine": UKRAINE}.get(
            g, r["january_opening_mt"])
        peak = RUSSIA_PEAK if g == "russia" else r["peak_mt"]
        last = max(m for w in windows[g].values() for m in w)
        after = opening + (12 - last) * sum(crops[g].values()) / 12 * phi_of(g, r)
        silos[g] = {"opening": opening, "peak_read": peak,
                    "capacity": round(max(peak, after), 4),
                    "phi": phi_of(g, r)}
    return windows, crops, silos


def phi_of(g, row):
    return 1.0 if g in FULL else row["seen_over_needed"]


def profile(total, crops, windows, phi):
    """Monthly weights averaging 1: phi of the crop arrives in its harvest
    months, everything else arrives evenly."""
    arrive = np.zeros(12)
    for crop, tonnes in crops.items():
        w = windows[crop]
        for m, k in w.items():
            arrive[m - 1] += phi * tonnes * k / sum(w.values())
    arrive += (total - arrive.sum()) / 12
    weights = arrive * 12 / total
    return (weights / weights.mean()).tolist()


def ideal_silo(crops, windows):
    """The pile a harvest needs if it leaves evenly: size, and the level on
    31 December. Invented, for world D only."""
    arrive = np.zeros(12)
    for crop, tonnes in crops.items():
        w = windows[crop]
        for m, k in w.items():
            arrive[m - 1] += tonnes * k / sum(w.values())
    path = np.cumsum(arrive - sum(crops.values()) / 12)
    path -= path.min()
    return float(path[11]), float(path.max())


def build(name, base):
    """One named world, as a fresh copy."""
    w = copy.deepcopy(base)
    windows, crops, silos = tables()
    carry = w.node("united_states").stores_of("grain")[0].carry_cost
    kind = name.replace("_tight", "").replace("_small", "")
    who = {"base": (), "A": FULL, "B": FULL + PART, "B_as_read": FULL + PART,
           "B_silos_only": FULL + PART, "C": FULL + PART + ("brazil",),
           "D": tuple(crops), "zero": FULL + PART}[kind]
    for g in who:
        node = w.node(g)
        total = node.production["grain"]
        if kind == "zero":      # instrument check: phi 0 and no new silo
            node.production_profile["grain"] = profile(
                total, crops[g], windows[g], 0.0)
            continue
        phi = {"C": 1.0, "D": 1.0, "B_silos_only": 0.0}.get(
            kind, silos.get(g, {}).get("phi"))
        node.production_profile["grain"] = profile(
            total, crops[g], windows[g], phi)
        if kind == "D":
            opening, capacity = ideal_silo(crops[g], windows[g])
            keep = list(node.stores_of("grain"))
        else:
            s = silos[g]
            opening = s["opening"]
            capacity = s["peak_read"] if kind == "B_as_read" else s["capacity"]
            keep = []           # the counted silo replaces the frozen one
        node.stores["grain"] = keep + [Store(
            "counted_silo", capacity, opening, carry, 0.0,
            "M92 probe, never data", "cycle")]
    if name.endswith("_small"):  # POST HOC: not in the committed list
        small = json.loads((STAGE / "small_consumers.json").read_text("utf-8"))
        for g, r in small["nodes"].items():
            w.node(g).consumption["grain"] = r["psd_mt"]["consumption"]
            if w.node(g).production.get("grain"):
                w.node(g).production["grain"] = r["psd_mt"]["production"]
    if name.endswith("_tight"):
        others = [n for n in w.nodes
                  if n.id != "united_states" and n.production.get("grain")]
        supply = sum(n.production["grain"] for n in others)
        need = sum(n.consumption.get("grain", 0.0) for n in w.nodes)
        us = w.node("united_states").production["grain"]
        k = (need + TIGHT_SLACK_MT - us) / supply
        for n in others:
            n.production["grain"] *= k
    return w


def us_columns(lp):
    return {t: c for (n, com, _j, t), c in lp.stock_cols.items()
            if n == "united_states" and com == "grain"}


def level_range(lp, col, bill):
    """Lowest and highest value of one column with the bill held."""
    row = csr_matrix(np.asarray(lp.cost, float).reshape(1, -1))
    A = row if lp.A_ub is None else vstack([lp.A_ub, row]).tocsr()
    b = np.concatenate([[] if lp.A_ub is None else np.asarray(lp.b_ub, float),
                        [bill + BILL_SLACK]])
    out = []
    for sign in (1.0, -1.0):
        c = np.zeros(len(lp.cost))
        c[col] = sign
        r = linprog(c=c, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=A, b_ub=b,
                    bounds=lp.bounds, method="highs")
        if not r.success:
            raise SystemExit(f"range solve failed: {r.message}")
        out.append(float(r.x[col]))
    return out


def pin_cost(lp, col, low, bill):
    """What holding one column at or below `low` costs."""
    bounds = list(map(tuple, lp.bounds))
    bounds[col] = (bounds[col][0], low + 1e-9)
    r = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=lp.A_ub,
                b_ub=lp.b_ub, bounds=bounds, method="highs")
    if not r.success:
        raise SystemExit(f"pin solve failed: {r.message}")
    return float(r.fun) - bill


def measure(name):
    base = load(ROOT / "snapshots" / "pre_m93" / "world.json")
    w = build(name, base)
    sol = solver.solve(w)
    path = sol.stock_curve("united_states", "grain", "all_positions")
    unmet = {}
    for r in sol.period_shortages:
        key = f"{r['commodity']} month {r['month']}"
        unmet[key] = unmet.get(key, 0.0) + r["volume"]
    row = {
        "world": name, "bill": sol.total_cost, "rent": sol.carrying_charge,
        "unmet_mt": round(sum(unmet.values()), 4),
        "unmet_by_month": {k: round(v, 3) for k, v in unmet.items()
                           if v > 1e-6},
        "worst_utilization": max(u["utilization"]
                                 for u in sol.period_utilizations),
        "lowest_grain_price": min(p["price"] for p in sol.period_prices
                                  if p["commodity"] == "grain"
                                  and p["determinate"]),
        "months_with_a_negative_grain_price": sorted(
            {p["month"] for p in sol.period_prices if p["commodity"] == "grain"
             and p["determinate"] and p["price"] < -1e-6}),
        "nodes_with_a_negative_annual_grain_price": {
            p["node"]: round(p["price"], 3) for p in sol.prices
            if p["commodity"] == "grain" and p["determinate"]
            and p["price"] < -1e-6},
        "us_path_mt": [round(v, 3) for v in path],
        "us_crop_taken_mt": round(sum(
            r["volume"] for r in sol.period_production
            if r["node"] == "united_states" and r["commodity"] == "grain"), 2),
        "spare_mt": round(sum(n.production.get("grain", 0.0)
                              - n.consumption.get("grain", 0.0)
                              for n in w.nodes), 2),
        "silos": {n.id: {"capacity": n.stores_of("grain")[-1].capacity,
                         "opening": round(n.stores_of("grain")[-1].initial, 3),
                         "path_mt": [round(v, 2) for v in sol.stock_curve(
                             n.id, "grain", "counted_silo")]}
                  for n in w.nodes
                  if any(s.label == "counted_silo"
                         for s in n.stores_of("grain"))},
        "profiles_ok": all(
            abs(sum(n.production_profile["grain"]) / 12 - 1) < 1e-9
            and min(n.production_profile["grain"]) >= 0
            for n in w.nodes if "grain" in n.production_profile),
    }
    lp = solver._build(w)
    x = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=lp.A_ub,
                b_ub=lp.b_ub, bounds=lp.bounds, method="highs").x
    part = {k: sum(float(np.sum(lp.cost[c] * x[c]))
                    for c in map(np.atleast_1d, getattr(lp, k).values()))
            for k in ("flow_cols", "transit_cols", "stock_cols",
                      "short_cols")}
    row["bill_parts"] = {k[:-5]: round(float(v), 3) for k, v in part.items()}
    row["bill_gap"] = abs(sum(part.values()) - sol.total_cost)
    cols = us_columns(lp)
    first = min(cols)
    row["points"] = {}
    for month, label in READINGS.items():
        observed = OBSERVED_US_GRAIN[month][1]
        lo, hi = level_range(lp, cols[first + month - 1], sol.total_cost)
        pct = lambda v: round((v - observed) / observed * 100, 1)
        row["points"][label] = {
            "observed_mt": round(observed, 2),
            "model_mt": round(path[month - 1], 3),
            "error_pct": pct(path[month - 1]),
            "same_bill_range_mt": [round(lo, 3), round(hi, 3)],
            "same_bill_error_pct": [pct(lo), pct(hi)]}
    if name == "B":
        lo = row["points"]["Sep 1"]["same_bill_range_mt"][0]
        row["pin_at_low_end_costs"] = pin_cost(
            lp, cols[first + 7], lo, sol.total_cost)
    return row


def score(rows):
    b, sep = rows["base"], lambda n: rows[n]["points"]["Sep 1"]
    wide = lambda n: sep(n)["same_bill_range_mt"][1] - sep(n)["same_bill_range_mt"][0]
    healthy = lambda r: (r["unmet_mt"] < 1e-6 and r["worst_utilization"] < 1
                         and r["lowest_grain_price"] > -1e-6)
    inside = lambda n, lo, hi: all(lo <= e <= hi
                                   for e in sep(n)["same_bill_error_pct"])
    rise = rows["B"]["bill"] - b["bill"]
    rent = rows["B"]["rent"] - b["rent"]
    out = [
        ("1 A and B are healthy", healthy(rows["A"]) and healthy(rows["B"])),
        ("2 A moves the Sep 1 error by under 5 points",
         all(abs(e - sep("base")["error_pct"]) < 5
             for e in sep("A")["same_bill_error_pct"])),
        ("3 B's Sep 1 error lies in -25..-5%", inside("B", -25, -5)),
        ("4 B's Sep 1 range is over 10 Mt wide, base's under 1",
         wide("B") > 10 and wide("base") < 1),
        ("5 C goes short", rows["C"]["unmet_mt"] > 1e-6),
        ("6 D's Sep 1 error is within 12%", inside("D", -12, 12)),
        ("7 base_tight's Sep 1 error lies in -20..-5%",
         inside("base_tight", -20, -5)),
        ("8 B's bill rises 500..2500, over 80% rent",
         500 <= rise <= 2500 and rent > 0.8 * rise),
        ("9 B_as_read is fed", rows["B_as_read"]["unmet_mt"] < 1e-6),
    ]
    return [{"prediction": p, "held": bool(h)} for p, h in out]


def main():
    names = ["base", "A", "B", "B_as_read", "B_silos_only", "C", "D",
             "base_tight", "B_tight", "zero", "B_small"]
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows = dict(zip(names, pool.map(measure, names)))
    card = json.loads(CARD.read_text("utf-8"))["us_grain_cycle"]
    zero = rows.pop("zero")
    checks = {
        "base_reproduces_the_scorecard": max(
            abs(a - b) for a, b in zip(card["monthly_closing_path_mt"],
                                       rows["base"]["us_path_mt"])) < 0.01,
        "profiles_average_one": all(r["profiles_ok"] for r in rows.values()),
        "level_inside_its_range": all(
            p["same_bill_range_mt"][0] - 0.01 <= p["model_mt"]
            <= p["same_bill_range_mt"][1] + 0.01
            for r in rows.values() for p in r["points"].values()),
        "low_end_is_really_free": rows["B"]["pin_at_low_end_costs"] < 0.01,
        "bill_adds_up": max(r["bill_gap"] for r in rows.values()) < 1e-3,
        "phi_zero_is_base": abs(zero["bill"] - rows["base"]["bill"]) < 1e-6,
    }
    scored = score(rows)
    out = {"what": "M92: seasons and silos for growers outside the US, "
                   "probed in memory; see data/m92_staging/expectations.md",
           "built_with": "tools/m92_probe.py", "bill_slack": BILL_SLACK,
           "growers": tables()[2], "instrument_checks": checks,
           "post_hoc_worlds": ["B_small"], "worlds": rows, "predictions": scored,
           "held": sum(s["held"] for s in scored), "scored": len(scored)}
    OUT.write_text(json.dumps(out, indent=1) + "\n", "utf-8")
    print(f"{'world':13}{'bill':>10}{'rent':>9}{'unmet':>7}{'util':>6}"
          f"{'low price':>10}{'spare':>7}{'US crop':>9}   "
          + "".join(f"{l:>22}" for l in READINGS.values()))
    for n, r in rows.items():
        cells = "".join(
            f"{p['error_pct']:>8}[{p['same_bill_error_pct'][0]:>5},"
            f"{p['same_bill_error_pct'][1]:>5}]" + " "
            for p in r["points"].values())
        print(f"{n:13}{r['bill']:10.1f}{r['rent']:9.1f}{r['unmet_mt']:7.1f}"
              f"{r['worst_utilization']:6.2f}{r['lowest_grain_price']:10.3f}"
              f"{r['spare_mt']:7.1f}{r['us_crop_taken_mt']:9.1f}   {cells}")
    print(checks)
    for s in scored:
        print("HELD " if s["held"] else "WRONG", s["prediction"])
    if not all(checks.values()):
        raise SystemExit("an instrument check failed; no result is readable")


if __name__ == "__main__":
    main()
