"""M94: the same Black Sea grain closure, landed in each month of the year.

    .venv\\Scripts\\python.exe tools/m94_window.py

Design, instrument checks and eight predictions: data/m94_staging/
expectations.md, committed before this file existed.

THE CALENDAR IS TURNED, NOT THE CLOSURE. The closure always covers months 4
onward of a twelve-month run, and the run starts in a different calendar month
each time. So every row has the same warning before it and the same time to
recover after it, and only the season differs. M32's sweep slid the closure
along one January to December year, which mixes all three.

Writes snapshots/grain_window_sweep.json and scores its own predictions.
"""
import copy
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock                                          # noqa: E402
from engine.solver import _build, solve                                 # noqa: E402
from engine.world import load                                     # noqa: E402

OUT = ROOT / "snapshots" / "grain_window_sweep.json"
LEDGER = ROOT / "data" / "m93_staging" / "psd_net.json"
HIT, LENGTH = 4, 4          # the closure starts in month 4 and lasts 4 months
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def closure(world, start, length, everything=False):
    span = [start, start + length - 1]
    if everything:
        mods = [{"op": "close_chokepoint", "chokepoint": "bosphorus",
                 "periods": span}]
    else:
        mods = [{"op": "close_edge", "edge": e.id, "commodity": "grain",
                 "periods": span} for e in world.edges
                if "bosphorus" in e.chokepoints and "grain" in e.commodities]
        if not mods:
            raise SystemExit("no grain lane passes the Bosphorus")
    return {"name": "black sea closure", "modifications": mods}


@lru_cache(maxsize=None)
def base_world(kind):
    w = load(ROOT / "data" / "world.json")
    if kind == "us_only":       # M93's seven growers flat and frozen again
        for g in json.loads(LEDGER.read_text("utf-8"))["seasons"]:
            node = w.node(g)
            del node.production_profile["grain"]
            for s in node.stores_of("grain"):
                s.boundary, s.capacity = "floor", s.initial   # full, so frozen
    elif kind == "silos_only":  # POST HOC: their silos work, crops are flat
        for g in json.loads(LEDGER.read_text("utf-8"))["seasons"]:
            del w.node(g).production_profile["grain"]
    elif kind == "flat":        # nobody has a season and nothing cycles
        for n in w.nodes:
            n.production_profile, n.consumption_profile = {}, {}
            for held in n.stores.values():
                for s in held:
                    s.boundary = "floor"
    return w, solve(w)


def turned(kind, shift):
    """The same year, started `shift` months later."""
    world, sol = base_world(kind)
    w = copy.deepcopy(world)
    if shift:
        turn = lambda p: list(p[shift:]) + list(p[:shift])
        for n in w.nodes:
            n.production_profile = {c: turn(p)
                                    for c, p in n.production_profile.items()}
            n.consumption_profile = {c: turn(p)
                                     for c, p in n.consumption_profile.items()}
            for com, held in n.stores.items():
                for s in held:
                    level = sol.stock_curve(n.id, com, s.label)[shift - 1]
                    if s.boundary == "floor" and level > s.initial + 1e-9:
                        # Spare room holding stock that is passing through.
                        # A floor would lock it in; it must only be there
                        # again when the turned year ends.
                        if s.initial > 0:
                            raise SystemExit(f"{n.id} {com} {s.label}: built "
                                             "above a reserve; not handled")
                        s.boundary = "cycle"
                    s.initial = min(max(level, 0.0), s.capacity)
        w.calendar_origin = shock._shift_origin(w.calendar_origin, shift)
    return w


def short(sol, commodity=None):
    return sum(r["volume"] for r in sol.shortages
               if commodity in (None, r["commodity"]))


def bill_holding_new_year(w, kind, shift):
    """The bill when every store must also stand at its sourced 1 January
    level on 31 December, wherever that month now falls in the run. That is
    what the January year does by construction: it opens at that level. The
    run must also end exactly where it began: left free, it ends with extra
    Argentine grain in store and pushes that rent past the end of the year."""
    lp = _build(w)
    bounds = [tuple(x) for x in lp.bounds]
    home = base_world(kind)[0]
    if shift:
        at = 11 - shift                       # December's place, from 0
        first = min(t for *_, t in lp.stock_cols)
        for (n, com, j, t), col in lp.stock_cols.items():
            s = home.node(n).stores_of(com)[j]
            if t - first == at:
                bounds[col] = (s.initial, s.initial)
            if t - first == 11:
                start = w.node(n).stores_of(com)[j].initial
                bounds[col] = (start, start)
    r = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=lp.A_ub,
                b_ub=lp.b_ub, bounds=bounds, method="highs")
    if not r.success:
        raise SystemExit(f"New Year solve failed: {r.message}")
    return float(r.fun)


def rows_for(job):
    """Every closure for one world and one starting month."""
    kind, month, variants = job
    shift = (month - HIT) % 12
    w = turned(kind, shift)
    calm = solve(w)
    # A scenario that changes nothing must cost nothing. It once cost 1,800:
    # apply() dropped Store.year_opening until M94.5, so an earlier way of turning the
    # year froze gas in place in the shut world only.
    nothing = solve(shock.apply(w, {"name": "nothing", "modifications": [
        {"op": "scale_demand", "node": "china", "commodity": "grain",
         "factor": 1.0}]}))
    out = []
    for length, everything in variants:
        scn = closure(w, HIT, length, everything)
        world = shock.apply(w, scn)
        shut = solve(world)
        r = {"world": kind, "starts": MONTHS[month - 1], "month": month,
             "length": length, "everything": everything,
             "undisturbed_bill": calm.total_cost,
             "undisturbed_unmet_mt": round(short(calm), 6),
             "doing_nothing_costs": nothing.total_cost - calm.total_cost,
             "rise": shut.total_cost - calm.total_cost,
             "unmet_grain_mt": round(short(shut, "grain"), 4),
             "unmet_all_mt": round(short(shut), 4),
             "goes_short": {
                 f"{x['node']} {x['commodity']}": round(x["volume"], 3)
                 for x in shut.shortages if x["volume"] > 1e-4}}
        if kind == "today" and (length, everything) == (LENGTH, False):
            r.update(detail(kind, month, shift, w, scn, world, calm, shut))
        out.append(r)
    return out


def detail(kind, month, shift, w, scn, world, calm, shut):
    surprise = shock.solve_surprise(w, scn, HIT)
    held = bill_holding_new_year(w, kind, shift)
    through = lambda s: sum(
        f["volume"] for f in s.period_flows if f["commodity"] == "grain"
        and HIT <= f["month"] < HIT + LENGTH
        and "bosphorus" in w.edge(f["edge"]).chokepoints)
    crop = lambda s, who: sum(r["volume"] for r in s.period_production
                              if r["commodity"] == "grain" and r["node"] in who)
    sea = ("russia", "ukraine")
    extra = {n.id: crop(shut, (n.id,)) - crop(calm, (n.id,))
             for n in w.nodes if n.id not in sea}
    out = {
        "rise_no_warning": surprise.total_cost - calm.total_cost,
        "unmet_grain_no_warning_mt": round(short(surprise, "grain"), 4),
        "undisturbed_bill_holding_new_year": held,
        "rise_holding_new_year": bill_holding_new_year(world, kind, shift)
        - held,
        "grain_stopped_mt": round(through(calm), 3),
        "grain_still_passing_mt": round(through(shut), 9),
        "black_sea_crop_never_grown_mt": round(
            crop(calm, sea) - crop(shut, sea), 3),
        "extra_crop_from": {n: round(v, 2) for n, v in sorted(
            extra.items(), key=lambda kv: -kv[1]) if v > 0.05},
        "rent_change": shut.carrying_charge - calm.carrying_charge}
    if month - 1 + LENGTH <= 12:   # the January-start year, as M32 did it
        plain_world, sol = base_world(kind)
        plain = solve(shock.apply(plain_world,
                                  closure(plain_world, month, LENGTH)))
        out["rise_in_the_january_year"] = plain.total_cost - sol.total_cost
    return out


def main():
    today = [(LENGTH, False), (2, False), (6, False), (LENGTH, True)]
    jobs = [("today", m, today) for m in range(1, 13)]
    jobs += [(k, m, today[:1]) for k in ("us_only", "silos_only", "flat")
             for m in range(1, 13)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = [r for rs in pool.map(rows_for, jobs) for r in rs]
    pick = lambda kind, n=LENGTH, e=False: [
        r for r in rows if (r["world"], r["length"], r["everything"])
        == (kind, n, e)]
    sweeps = {"today": pick("today"), "us_only": pick("us_only"),
              "silos_only": pick("silos_only"), "flat": pick("flat"), "two_months": pick("today", 2),
              "six_months": pick("today", 6),
              "oil_too": pick("today", LENGTH, True)}
    summary = {}
    for name, rs in sweeps.items():
        rise = {r["starts"]: r["rise"] for r in rs}
        dear, cheap = max(rise, key=rise.get), min(rise, key=rise.get)
        summary[name] = {
            "mean_rise": sum(rise.values()) / 12, "dearest_start": dear,
            "dearest_rise": rise[dear], "cheapest_start": cheap,
            "cheapest_rise": rise[cheap],
            "dearest_over_cheapest": rise[dear] / rise[cheap],
            "spread": rise[dear] - rise[cheap],
            "most_unmet_grain_mt": max(r["unmet_grain_mt"] for r in rs)}
    main_rows, s = sweeps["today"], summary
    home = base_world("today")[1].total_cost
    checks = {
        "a_world_with_no_seasons_gives_twelve_identical_rows":
            s["flat"]["spread"] < 1e-4,
        "no_warning_is_never_cheaper": all(
            r["rise_no_warning"] >= r["rise"] - 1e-4 for r in main_rows),
        "a_closure_is_never_cheaper_than_none": all(
            r["rise"] >= -1e-6 for r in rows),
        "april_unturned_is_the_plain_solve": abs(
            main_rows[3]["rise"] - main_rows[3]["rise_in_the_january_year"])
            < 1e-6,
        "nothing_passes_while_shut": all(
            r["grain_still_passing_mt"] < 1e-6 for r in main_rows),
        "doing_nothing_costs_nothing": all(
            abs(r["doing_nothing_costs"]) < 1e-6 for r in rows),
        "holding_new_year_gives_the_same_undisturbed_bill": all(
            abs(r["undisturbed_bill_holding_new_year"] - home) < 1e-3
            for r in main_rows),
        "every_undisturbed_year_is_fed": all(
            r["undisturbed_unmet_mt"] < 1e-4 for r in rows),
    }
    ratio = s["six_months"]["mean_rise"] / s["today"]["mean_rise"]
    held = [
        ("1 nobody goes short of grain, warned or not", all(
            max(r["unmet_grain_mt"], r["unmet_grain_no_warning_mt"]) < 1e-3
            for r in main_rows)),
        ("2 the bill rises 100 to 400 in every row", all(
            100 <= r["rise"] <= 400 for r in main_rows)),
        ("3 dearest is 1.1 to 1.6 times cheapest",
         1.1 <= s["today"]["dearest_over_cheapest"] <= 1.6),
        ("4 the dearest start is July to October",
         s["today"]["dearest_start"] in MONTHS[6:10]),
        ("5 no warning adds under 10% in every month", all(
            r["rise_no_warning"] < 1.1 * r["rise"] for r in main_rows)),
        ("6 the spread is wider than with only US seasons",
         s["today"]["spread"] > s["us_only"]["spread"]),
        ("7 six months costs 1.3 to 1.8 times four", 1.3 <= ratio <= 1.8),
        ("8 shutting oil too costs 5x and varies less by month",
         s["oil_too"]["mean_rise"] >= 5 * s["today"]["mean_rise"]
         and s["oil_too"]["dearest_over_cheapest"]
         < s["today"]["dearest_over_cheapest"]),
    ]
    out = {
        "what": "M94: a Black Sea grain closure landed in each month of the "
                "year, with the calendar turned so warning and recovery time "
                "are the same in every row",
        "built_with": "tools/m94_window.py",
        "undisturbed_bill_january_year": home,
        "turning_the_year_changes_the_undisturbed_bill_by": [
            min(r["undisturbed_bill"] - home for r in main_rows),
            max(r["undisturbed_bill"] - home for r in main_rows)],
        "post_hoc": ["silos_only", "rise_holding_new_year"],
        "instrument_checks": checks, "summary": summary, "sweeps": sweeps,
        "predictions": [{"prediction": p, "held": bool(h)} for p, h in held],
        "held": sum(bool(h) for _, h in held), "scored": len(held)}
    OUT.write_text(json.dumps(out, indent=1) + "\n", "utf-8")
    print(f"{'starts':7}{'rise':>9}{'no warn':>9}{'NewYear':>9}{'Jan year':>9}{'short':>8}"
          f"{'stopped':>9}{'lost crop':>10}{'rent':>7}{'us_only':>9}{'silos':>9}"
          f"{'2 mo':>8}{'6 mo':>9}{'oil too':>10}  extra crop from")
    for i, r in enumerate(main_rows):
        jan = r.get("rise_in_the_january_year")
        print(f"{r['starts']:7}{r['rise']:9.1f}{r['rise_no_warning']:9.1f}"
              f"{r['rise_holding_new_year']:9.1f}"
              + (f"{jan:9.1f}" if jan is not None else f"{'':>9}")
              + f"{r['unmet_grain_mt']:8.2f}{r['grain_stopped_mt']:9.1f}"
              f"{r['black_sea_crop_never_grown_mt']:10.1f}{r['rent_change']:7.1f}"
              f"{sweeps['us_only'][i]['rise']:9.1f}"
              f"{sweeps['silos_only'][i]['rise']:9.1f}"
              f"{sweeps['two_months'][i]['rise']:8.1f}"
              f"{sweeps['six_months'][i]['rise']:9.1f}"
              f"{sweeps['oil_too'][i]['rise']:10.1f}  "
              f"{dict(list(r['extra_crop_from'].items())[:3])}")
    print("undisturbed bill moves when the year is turned:",
          out["turning_the_year_changes_the_undisturbed_bill_by"])
    print(json.dumps(summary, indent=1))
    print(checks)
    for p in out["predictions"]:
        print("HELD " if p["held"] else "WRONG", p["prediction"])
    if not all(checks.values()):
        raise SystemExit("an instrument check failed; no result is readable")


if __name__ == "__main__":
    main()
