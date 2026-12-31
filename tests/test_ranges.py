"""M94.5: a price is a number or a range, and the map must say which.

Every range is checked against the plain definition: add a tonne to one
region's demand and re-solve, then take one away."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import linprog

import mapview
from engine import shock, solver
from engine.ranges import mark_price_ranges, price_range
from engine.world import load

ROOT = Path(__file__).resolve().parent.parent
STEP = 1e-3        # Mt


def scenario(name):
    return json.loads((ROOT / "scenarios" / f"{name}.json").read_text(
        encoding="utf-8"))


@pytest.fixture(scope="module")
def world():
    return load(ROOT / "data" / "world.json")


VIEWS = {
    "surprise": lambda w: shock.solve_surprise(
        w, scenario("hormuz_2026_timed"), 3),
    "believed": lambda w: shock.solve_duration_surprise(
        w, scenario("hormuz_2026_timed"), 4, 2),
    "dreaded": lambda w: shock.solve_hedged(w, [
        {"probability": 0.8, "scenario": None},
        {"probability": 0.2, "scenario": scenario("hormuz_2026_timed")}], 3,
        risk={"measure": "cvar", "alpha": 0.9, "weight": 0.5}),
    "rolled": lambda w: shock.solve_rolling(
        w, scenario("hormuz_2026_timed"), 0.05),
}


def measured(stage, node, commodity, month):
    """What one tonne fewer saves and one more costs, by re-solving. A view
    with several futures reports an expected price, so the tonne arrives in
    every future at once."""
    (c, Aeq, Aub, bub, bounds, x), blocks = (
        stage.problem() if callable(stage.problem)
        else (stage.problem, stage.blocks))
    cost = {}
    for sign in (-1, 0, 1):
        b, bd = Aeq @ x, list(bounds)
        for lp, row0, col0, scale, weight, offset in blocks:
            key = (node, commodity, month - 1 - offset)
            if key not in lp.in_of:
                continue
            tonne = sign * STEP * weight / scale
            b[row0 + lp.in_of[key]] += tonne
            for tr, col in zip(solver.tranches_of(lp.node_by_id[node],
                                                  commodity),
                               lp.short_cols[key]):
                lo, hi = bd[col0 + col]
                bd[col0 + col] = (lo, hi + tonne * tr["share"])
        r = linprog(c, A_eq=Aeq, b_eq=b, A_ub=Aub, b_ub=bub, bounds=bd,
                    method="highs")
        assert r.success, r.message
        cost[sign] = r.fun
    return (cost[0] - cost[-1]) / STEP, (cost[1] - cost[0]) / STEP


@pytest.mark.parametrize("view", sorted(VIEWS))
def test_a_range_is_what_a_tonne_more_and_a_tonne_less_really_cost(
        world, view):
    sol = mark_price_ranges(VIEWS[view](world))
    rows = [r for r in sol.period_prices if r["determinate"]]
    loose = sorted((r for r in rows if not r["firm"]),
                   key=lambda r: r["low"] - r["high"])
    firm = [r for r in rows if r["firm"]]
    assert loose, f"{view}: no price is a range; the check proves nothing"
    for r in loose[:2] + loose[len(loose) // 2:][:2] + firm[::len(firm) // 2]:
        stage = next(s for s in sol.pricing_stages if r["month"] in s.months)
        low, high = measured(stage, r["node"], r["commodity"], r["month"])
        assert (r["low"], r["high"]) == pytest.approx((low, high), abs=0.01), (
            f"{view}: {r['node']} {r['commodity']} month {r['month']}")


def test_an_ordinary_year_has_no_ranges(world):
    """Planned as one piece, every price is one number. If this fails, find
    out why that price became a range before touching the test."""
    sol = mark_price_ranges(solver.solve(world), world)
    records = sol.prices + sol.period_prices
    assert [r for r in records if price_range(r)] == []
    for r in records:
        assert ("firm" in r) == r["determinate"]


def test_the_range_the_owner_was_told_about(world):
    """Iraq's grain when nothing happens but three months are locked in: the
    case that exposed this. The world solved whole says one number, and that
    number lies inside the range."""
    nothing = {"name": "nothing", "modifications": [
        {"op": "scale_demand", "node": "china", "commodity": "grain",
         "factor": 1.0}]}
    sol = mark_price_ranges(shock.solve_surprise(world, nothing, 4))
    whole = {(p["node"], p["commodity"]): p["price"]
             for p in solver.solve(world).prices if p["determinate"]}
    loose = {(p["node"], p["commodity"]): price_range(p)
             for p in sol.prices if price_range(p)}
    assert ("iraq", "grain") in loose
    for p in sol.prices:
        if p["determinate"]:
            key = p["node"], p["commodity"]
            low, high = loose.get(key, (p["price"], p["price"]))
            assert low - 1e-5 <= whole[key] <= high + 1e-5, key


def test_the_map_and_the_report_show_both_ends(world):
    scn = scenario("hormuz_2026_timed")
    base = mark_price_ranges(solver.solve(world), world)
    shot = mark_price_ranges(shock.solve_surprise(world, scn, 3))
    d = shock.diff(base, shot)
    vm = mapview.shock_view_model(
        world, base, shock.apply(world, scn), shot, d,
        shock.plan(world, scn), scn, restriction=True)
    # M101: the node is FOUND, not named. This read iraq's grain until the
    # canal tolls went in; on that world the surprise leaves one grain price
    # a range (argentina's) and iraq's firm. Which prices are ranges is a
    # property of the world; that a range reaches the screen is the test.
    node = next(p["node"] for p in shot.prices
                if p["commodity"] == "grain" and price_range(p))
    grain = vm["panel"][node]["commodities"]["grain"]
    low, high = grain["price"]["range"]
    assert low < high and low <= grain["price"]["price"] <= high
    assert any(m["range"] for m in grain["price_strip"])
    assert vm["panel"]["japan"]["commodities"]["crude_oil"]["price"][
        "range"] is None
    ranged = [e for e in d.impact if e["extra_cost_range"]]
    assert ranged
    for e in ranged:
        lo, hi = e["extra_cost_range"]
        assert lo - 1e-6 <= e["extra_cost"] <= hi + 1e-6
    js = (ROOT / "static" / "map.js").read_text(encoding="utf-8")
    for field in ("p.range", "extra_cost_range", "price_after_range",
                  "explainers.range"):
        assert field in js, f"the page never reads {field}"


def test_apply_keeps_the_years_opening_level(world):
    """The M94 bug: a scenario that changes nothing dropped `year_opening`
    from a world cut mid-year, so floor stores froze whatever they held."""
    whole = solver.solve(world)
    seam = {(r["node"], r["commodity"], r["store"]): r["closing"]
            for r in whole.stock_levels if r["month"] == 6}
    cut = shock._remaining_world(world, 7, seam)
    again = shock.apply(cut, {"name": "nothing", "modifications": [
        {"op": "scale_demand", "node": "china", "commodity": "grain",
         "factor": 1.0}]})

    def openings(w):
        return {(n.id, c, s.label): s.year_opening for n in w.nodes
                for c, held in (n.stores or {}).items() for s in held}
    assert any(v is not None for v in openings(cut).values())
    assert openings(again) == openings(cut)
    assert solver.solve(again).total_cost == pytest.approx(
        solver.solve(cut).total_cost, abs=1e-6)
