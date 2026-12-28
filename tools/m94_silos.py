"""M94: the seven silos added at M93, scored against their own readings.

Called by tools/m32_seasons.py, which writes the result into
snapshots/seasons_scorecard.json as `silo_cycles`, beside the US block. Run
alone it prints the table and writes nothing:

    .venv\\Scripts\\python.exe tools/m94_silos.py

The rules were fixed in data/m94_staging/expectations.md before any score was
computed. Three matter when reading a row. An ANCHOR (a reading that set the
silo's opening or size) is shown and never scored. A level the solver returns
may be one of many at the same bill, so each is shown with its range. And the
benchmark is a silo that never moves: a model silo that is no closer to the
readings than that has no skill.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine.solver import solve, _build                    # noqa: E402
from engine.world import load                              # noqa: E402

STOCKS = ROOT / "data" / "m91_staging" / "stocks.json"
LEDGER = ROOT / "data" / "m93_staging" / "psd_net.json"
# M92 set these growers' seasonal share from the SIZE of the observed swing.
SWING_IS_CIRCULAR = ("russia", "ukraine", "argentina", "india")
# Grain the readings count: india's stock series has no corn.
CROPS = {"south_africa": ("corn",), "india": ("wheat",)}


def readings(node, record):
    """{'2026-03': Mt} for the crops the model silo stands for."""
    series = [record[c] for c in CROPS.get(node, ("wheat", "corn"))]
    out = {m: sum(s[m] for s in series)
           for m in set.intersection(*(set(s) for s in series))}
    if node == "caspian":       # corn (0.1 to 0.3 Mt) is missing in March
        out["2026-03"] = record["wheat"]["2026-03"]
    if node == "russia":
        whole = record["processors_all_grain"]
        share = ((record["processors_wheat"]["2025-12"]
                  + record["processors_corn"]["2025-12"]) / whole["2025-12"])
        out = {m: v + whole[m] * share for m, v in out.items() if m in whole}
        out["2026-09"] = record["derived_total"]["2026-09"]["value"]
    return out


def by_month(series):
    """Calendar month -> (label, Mt): the 2026 reading, or else 2025's."""
    out = {}
    for label in sorted(series):          # 2024 < 2025 < 2026: latest wins
        if label >= "2025":
            out[int(label[5:])] = (label, series[label])
    # The model's year opens on 31 December 2025 and closes a year later.
    if "2025-12" in series:
        out[12] = ("2025-12", series["2025-12"])
    return out


def one_silo(node):
    from m92_probe import level_range     # late: m92 imports m32
    world = load(ROOT / "data" / "world.json")
    sol = solve(world)
    lp = _build(world)
    store = world.node(node).stores_of("grain")[0]
    path = sol.stock_curve(node, "grain", store.label)
    cols = [c for (n, com, _j, _t), c in sorted(
        lp.stock_cols.items(), key=lambda kv: kv[0][3])
        if n == node and com == "grain"]
    if len(cols) != len(path):
        raise SystemExit(f"{node}: {len(cols)} level columns for {len(path)} "
                         "months; the range would be read off the wrong month")
    record = json.loads(STOCKS.read_text("utf-8"))["growers"][node]
    basis = json.loads(LEDGER.read_text("utf-8"))["seasons"][node][
        "capacity_basis"]
    points, scored = {}, []
    for month, (label, seen) in sorted(by_month(readings(node, record)).items()):
        anchor = None
        if month == 12:
            anchor = "sets the opening"
        elif basis == "observed_peak" and abs(seen - store.capacity) < 1e-3:
            anchor = "sets the size"
        lo, hi = level_range(lp, cols[month - 1], sol.total_cost)
        points[f"month_{month}"] = {
            "reading": label, "observed_mt": round(seen, 3),
            "model_mt": round(path[month - 1], 3),
            "error_mt": round(path[month - 1] - seen, 3),
            "same_bill_range_mt": [round(lo, 3), round(hi, 3)],
            "observed_inside_range": bool(lo - 1e-3 <= seen <= hi + 1e-3),
            "anchor": anchor}
        if anchor is None:
            scored.append((seen, path[month - 1], lo, hi))
    if not scored:
        raise SystemExit(f"{node}: every reading is an anchor; nothing to score")
    n = len(scored)
    mean_error = sum(abs(m - s) for s, m, _, _ in scored) / n
    # the kindest and harshest reading the tie allows
    best = sum(max(lo - s, s - hi, 0.0) for s, _, lo, hi in scored) / n
    worst = sum(max(abs(lo - s), abs(hi - s)) for s, _, lo, hi in scored) / n
    still = sum(abs(store.initial - s) for s, *_ in scored) / n
    seen_path = {m: v for m, (_, v) in by_month(readings(node, record)).items()}
    model_at = {m: path[m - 1] for m in seen_path}
    swing = lambda d: max(d.values()) - min(d.values())
    low = lambda d: min(d, key=d.get)
    return {
        "monthly_closing_path_mt": [round(v, 2) for v in path],
        "points": points, "scored_readings": n,
        "mean_error_mt": round(mean_error, 3),
        "mean_error_same_bill_mt": [round(best, 3), round(worst, 3)],
        "mean_error_if_the_silo_never_moved_mt": round(still, 3),
        "skill": round(1 - mean_error / still, 3),
        "skill_same_bill": [round(1 - worst / still, 3),
                            round(1 - best / still, 3)],
        "low_month_model": path.index(min(path)) + 1,
        "low_month_observed": low(seen_path),
        "low_month_model_at_the_reading_months": low(model_at),
        "swing_ratio_at_the_reading_months": round(
            swing(model_at) / swing(seen_path), 3),
        "swing_is_circular": node in SWING_IS_CIRCULAR,
        "all_holders_counted": record["complete"],
    }


def score_silos():
    names = list(json.loads(LEDGER.read_text("utf-8"))["seasons"])
    with ProcessPoolExecutor(max_workers=4) as pool:
        return dict(zip(names, pool.map(one_silo, names)))


def show(rows):
    print(f"{'silo':14}{'scored':>7}{'error Mt':>10}{'if still':>10}"
          f"{'skill':>7}{'   skill at the same bill':25}"
          f"{'low month: model/seen':>23}{'swing':>7}")
    for n, r in sorted(rows.items(), key=lambda kv: -kv[1]["skill"]):
        print(f"{n:14}{r['scored_readings']:7}{r['mean_error_mt']:10.2f}"
              f"{r['mean_error_if_the_silo_never_moved_mt']:10.2f}"
              f"{r['skill']:7.2f}   {str(r['skill_same_bill']):22}"
              f"{r['low_month_model_at_the_reading_months']:>15}/"
              f"{r['low_month_observed']:<7}"
              f"{r['swing_ratio_at_the_reading_months']:7.2f}"
              + (" (circular)" if r["swing_is_circular"] else ""))


if __name__ == "__main__":
    result = score_silos()
    show(result)
    if "-v" in sys.argv:
        for name, row in result.items():
            print(name)
            for m, p in row["points"].items():
                print("  ", m, p)
