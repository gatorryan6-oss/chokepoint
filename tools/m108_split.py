"""M108: why three possible durations store less gas than two futures.

Phase 24, question (B). At the same total fear, a hedge against a closure
that may end in month 5, 6 or 7 (a third of the fear each) stores less gas
than a hedge against the one sourced duration (ends month 6). M74 had found
the two equal and M105 withdrew that. Predictions were committed first
(data/m107_staging/expectations.md, 651e39c).

NOTHING HERE TOUCHES THE DATASET OR THE ENGINE.

THE INSTRUMENT. For each duration alone (two futures: nothing happens, or
the closure ends in month d) the gas stock at the end of February against
the weight on the event: a staircase. Each step is read from whole-bill
differences across it (M107's rule: never from duals on one side).

THE RULE ON TRIAL. One duration alone buys stock level s once

    gain_d(s) / cost(s)  >=  (1 - w) / w

so the weight w_d(s) at which it first holds s gives
v_d(s) = (1 - w_d) / w_d. Three durations at total fear p, a third each,
should hold s when the AVERAGE of the three v_d(s) is at least (1 - p) / p.
The grid brackets each w_d, so the rule gives a low and a high stock.

TWO STAGES, so the prediction is on record before the case is solved:

    python tools/m108_split.py --staircase   staircases + predicted stock
    (commit snapshots/split_why.json)
    python tools/m108_split.py --solve       the hedges, and the score
    python tools/m108_split.py               both, in that order

THE KNIFE-EDGE RULE (M85): every comparison is at 0.9, 1.1 and 1.3 times
the implied fear, never at it.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                   # noqa: E402
from engine.solver import solve                            # noqa: E402
from engine.world import load                              # noqa: E402
from tools.m40_fear import TARGET, hedge, world_seam       # noqa: E402
from tools.m107_fear_why import (NOW, PATH, PRE, SUMED,    # noqa: E402
                                 _side, jump_between, old_dataset,
                                 rung_world, tolls_of)
from tools.m74_risk import hedge3, three_durations         # noqa: E402

OUT = ROOT / "snapshots" / "split_why.json"
GRID = [round(0.020 + 0.004 * i, 3) for i in range(46)]    # 0.020 .. 0.200
CELL = 0.004
STEP = 2e-3                     # Mt: a smaller change is not a step
MULTIPLES = (0.9, 1.1, 1.3)
HONESTY = ("The implied fear is model- and event-conditional: an implied "
           "volatility, not a hazard rate. The three durations and their "
           "equal thirds are a choice about the question, not a measured "
           "belief of anyone.")


# --------------------------------------------------------------------- #
#  Stage 1: the staircases, and what the rule predicts from them
# --------------------------------------------------------------------- #
def staircase(name, world, scn_d):
    t0 = time.time()
    sides = [_side(world, scn_d, w) for w in GRID]
    raw = [sum(s["seam"].values()) for s in sides]
    stock, top = [], 0.0
    for x in raw:                       # running maximum (see "monotone")
        top = max(top, x)
        stock.append(top)
    steps = []
    for i in range(len(GRID) - 1):
        if abs(raw[i + 1] - raw[i]) <= STEP:
            continue
        j = jump_between(sides[i], sides[i + 1], GRID[i], GRID[i + 1])
        by_month, by_exporter = {}, {}
        for key, v in j["extra_production_by_exporter_month"].items():
            who, month = key.split("|month ")
            by_month[int(month)] = by_month.get(int(month), 0) + v["extra_mt"]
            by_exporter[key] = round(v["extra_mt"], 4)
        f = j["fear_from_the_bills"]
        steps.append({
            "weight_between": [GRID[i], GRID[i + 1]],
            "stock_mt": [raw[i], raw[i + 1]],
            "made_in_month_mt": by_month, "made_by": by_exporter,
            "cost_if_nothing_happens_per_t":
                j["net_cost_if_nothing_happens_per_t"],
            "event_over_quiet_per_t": j["gain_of_the_event_over_quiet_per_t"],
            "fear_from_the_bills": f,
            "explained": GRID[i] - CELL - 1e-9 <= f <= GRID[i + 1] + CELL + 1e-9})
    reach = next((w for w, s in zip(GRID, stock) if s >= TARGET), None)
    rec = {"points": [[w, round(s, 4)] for w, s in zip(GRID, raw)],
           "monotone": all(b >= a - STEP for a, b in zip(raw, raw[1:])),
           "steps": steps, "weight_reaching_target": reach,
           "seconds": round(time.time() - t0, 1)}
    print(f"\n{name}: reaches {TARGET} at weight {reach}, monotone "
          f"{rec['monotone']}, {rec['seconds']}s")
    for s in steps:
        print(f"   {s['weight_between'][0]:.3f}-{s['weight_between'][1]:.3f}  "
              f"{s['stock_mt'][0]:6.3f} -> {s['stock_mt'][1]:6.3f}  cost if "
              f"quiet {s['cost_if_nothing_happens_per_t']:7.2f}  event gain "
              f"{s['event_over_quiet_per_t']:7.2f}  fear from bills "
              f"{s['fear_from_the_bills']:.4f}  "
              f"{'explained' if s['explained'] else 'UNEXPLAINED'}  "
              f"{s['made_by']}", flush=True)
    return rec


def _runmax(points):
    out, top = [], 0.0
    for w, s in points:
        top = max(top, s)
        out.append((w, top))
    return out


def value_bounds(points, s):
    """(low, high) for v_d(s) = (1 - w_d) / w_d, from the grid bracket of
    the weight w_d at which this duration first holds s."""
    pts = _runmax(points)
    hi = next((w for w, x in pts if x >= s - STEP), None)
    below = [w for w, x in pts if x < s - STEP]
    lo = max(below) if below else None
    v_low = 0.0 if hi is None else (1 - hi) / hi
    v_high = float("inf") if lo is None else (1 - lo) / lo
    return v_low, v_high


def predict(stairs, base, p):
    """The rule: hold level s when the average of the three v_d(s) covers
    (1 - p) / p. Returns (low, high) predicted stock."""
    need = (1 - p) / p
    levels = sorted({round(x, 3) for st in stairs.values()
                     for _, x in st["points"] if x > base + STEP})
    low = high = base
    for s in levels:
        b = [value_bounds(st["points"], s) for st in stairs.values()]
        if sum(v[0] for v in b) / len(b) >= need:
            low = max(low, s)
        if sum(v[1] for v in b) / len(b) > need:
            high = max(high, s)
    return low, high


def read_at(points, w):
    """A staircase read at weight w: its stock at the largest grid weight
    not above w (None below the grid)."""
    got = [x for g, x in _runmax(points) if g <= w + 1e-12]
    return got[-1] if got else None


def stage_staircase():
    old_ds = old_dataset()
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    fear = {"today": json.loads(NOW.read_text(encoding="utf-8"))
            ["implied_p_midpoint"],
            "pre_m105": json.loads(PRE.read_text(encoding="utf-8"))
            ["implied_p_midpoint"]}
    worlds = {}
    for label, ch in (("today", PATH), ("pre_m105", ())):
        w = rung_world(world, old_tolls, ch, sumed_old)
        ends, scns = three_durations(w, scn)
        fearless = solve(w)
        unmet = sum(s["volume"] for s in fearless.shortages)
        if unmet > 1e-6:
            raise SystemExit(f"M108: {label} does not feed itself with no "
                             f"fear ({unmet:.4f} Mt unmet).")
        base = world_seam(fearless)[0]
        stairs, foresight = {}, {}
        for e, s in zip(ends, scns):
            stairs[str(e)] = staircase(f"{label}/ends month {e}", w, s)
            foresight[str(e)] = world_seam(solve(shock.apply(w, s)))[0]
        p_star = fear[label]
        rows = []
        for m in MULTIPLES:
            p = m * p_star
            low, high = predict(stairs, base, p)
            third = [read_at(st["points"], p / 3) for st in stairs.values()]
            rows.append({"multiple": m, "fear": p,
                         "predicted_low_mt": low, "predicted_high_mt": high,
                         "each_alone_at_a_third_mt":
                             None if None in third else max(third)})
        worlds[label] = {"implied_fear": p_star, "durations_end_at": ends,
                         "zero_fear_gas_mt": base,
                         "foresight_gas_at_end_february_mt": foresight,
                         "staircases": stairs, "three_duration": rows}
        print(f"\n{label}: p* {p_star:.5f}, zero-fear {base:.3f}, foresight "
              f"{ {k: round(v, 3) for k, v in foresight.items()} }")
        for r in rows:
            print(f"   {r['multiple']} x p*: predicted "
                  f"{r['predicted_low_mt']:.3f} to {r['predicted_high_mt']:.3f}"
                  f"  (each alone at a third: {r['each_alone_at_a_third_mt']})")
    rec = {"what": "M108: the gas stock against the weight on one feared "
                   "duration, and a rule that predicts the three-duration "
                   "stock from it.",
           "expectations": "data/m107_staging/expectations.md (651e39c)",
           "honesty": HONESTY, "target_mt": TARGET, "grid_step": CELL,
           "stage": "staircase: the predicted three-duration stock is "
                    "written; no three-duration hedge has been solved",
           "brief_correction": "The brief says the pre-M105 implied fear was "
                               "0.15; the pre-M105 scorecard says "
                               f"{fear['pre_m105']:.4f}. 0.15 was M74's own, "
                               "older world, which is not tested here.",
           "worlds": worlds}
    OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT.relative_to(ROOT)} (stage 1)")


# --------------------------------------------------------------------- #
#  Stage 2: solve the hedges, and score
# --------------------------------------------------------------------- #
def stage_solve():
    rec = json.loads(OUT.read_text(encoding="utf-8"))
    old_ds = old_dataset()
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    for label, ch in (("today", PATH), ("pre_m105", ())):
        w = rung_world(world, old_tolls, ch, sumed_old)
        ends, scns = three_durations(w, scn)
        blk = rec["worlds"][label]
        for r in blk["three_duration"]:
            p = r["fear"]
            two = world_seam(hedge(w, scn, p))[0]
            h3 = hedge3(w, scns, p, 0.0)
            three, where = world_seam(h3)
            r["two_future_mt"] = two
            r["sourced_duration_staircase_mt"] = read_at(
                blk["staircases"]["6"]["points"], p)
            r["solved_mt"] = three
            r["solved_sits_in"] = where
            r["gap_mt"] = two - three
            r["inside_prediction"] = (r["predicted_low_mt"] - 0.1 <= three
                                      <= r["predicted_high_mt"] + 0.1)
            print(f"{label} {r['multiple']} x p* ({p:.4f}): two futures "
                  f"{two:.3f}, three durations {three:.3f}, predicted "
                  f"{r['predicted_low_mt']:.3f} to "
                  f"{r['predicted_high_mt']:.3f}, each alone at a third "
                  f"{r['each_alone_at_a_third_mt']}", flush=True)
    rec["stage"] = "solved and scored"
    rec["predictions"] = score(rec["worlds"])
    OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print()
    for k, v in rec["predictions"].items():
        print(k, v)


def score(worlds):
    t, o = worlds["today"], worlds["pre_m105"]
    reach = {d: s["weight_reaching_target"] for d, s in t["staircases"].items()}
    h1 = reach["6"] in (0.072, 0.076, 0.080)
    short_ok = reach["5"] is None or (reach["6"] is not None
                                      and reach["5"] >= reach["6"] + 0.008 - 1e-9)
    long_ok = (reach["7"] is not None and reach["6"] is not None
               and reach["7"] <= reach["6"] + 0.004 + 1e-9)
    h3 = all(r["inside_prediction"] for r in t["three_duration"])
    h4 = sum(r["gap_mt"] > 0.5 for r in t["three_duration"]) >= 2
    thirds = [(r["solved_mt"], r["each_alone_at_a_third_mt"])
              for r in t["three_duration"]]
    h5 = (all(a is not None and s >= a - 0.1 for s, a in thirds)
          and any(s > a + 0.5 for s, a in thirds))
    steps = [s for st in t["staircases"].values() for s in st["steps"]]
    share = sum(s["explained"] for s in steps) / len(steps) if steps else 0.0
    h7 = (all(r["inside_prediction"] for r in o["three_duration"])
          and any(r["gap_mt"] > 0.5 for r in o["three_duration"]))
    f = t["foresight_gas_at_end_february_mt"]
    h8 = f["5"] <= f["6"] + 1e-3 and f["6"] <= f["7"] + 1e-3
    return {
        "H1_sourced_staircase_reproduces_m107_6": {
            "held": h1, "weight_reaching_target": reach["6"]},
        "H2_short_duration_is_worth_less": {
            "held": short_ok and long_ok, "weight_reaching_target": reach,
            "short_needs_more": short_ok, "long_needs_no_more": long_ok},
        "H3_the_rule_predicts_three_durations": {
            "held": h3,
            "rows": [[r["multiple"], r["predicted_low_mt"],
                      r["predicted_high_mt"], r["solved_mt"]]
                     for r in t["three_duration"]]},
        "H4_the_gap_is_real_away_from_the_edge": {
            "held": h4, "gaps_mt": [r["gap_mt"] for r in t["three_duration"]]},
        "H5_each_alone_at_a_third_is_too_low": {
            "held": h5, "solved_and_third": thirds},
        "H6_steps_explained_from_the_bills": {
            "held": share >= 0.8, "explained": sum(s["explained"] for s in steps),
            "steps": len(steps)},
        "H7_pre_m105_world": {
            "held": h7,
            "rows": [[r["multiple"], r["predicted_low_mt"],
                      r["predicted_high_mt"], r["solved_mt"], r["gap_mt"]]
                     for r in o["three_duration"]]},
        "H8_foresight_stock_not_larger_when_shorter": {
            "held": h8, "foresight_mt": f},
    }


def main():
    if "--rescore" in sys.argv:
        rec = json.loads(OUT.read_text(encoding="utf-8"))
        rec["predictions"] = score(rec["worlds"])
        OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")
        for k, v in rec["predictions"].items():
            print(k, v)
        return
    if "--solve" not in sys.argv:
        stage_staircase()
    if "--staircase" not in sys.argv:
        stage_solve()


if __name__ == "__main__":
    main()
