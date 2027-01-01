"""Unit tests for engine/shock.py, on worlds small enough to check by hand.

The invariants suite proves properties that must hold for every world. These
prove the shock machinery gets specific, hand-worked answers right: that a
closure really closes, that a scenario never touches the world it was given,
that the diff's arithmetic is the arithmetic a person would do with a pencil,
and — the strongest check in this file — that a price really is the marginal
cost of one more tonne, verified by adding one more tonne and looking at the
bill.

Run: python -m pytest tests/test_shock.py -q
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver  # noqa: E402
from engine.world import Chokepoint, Edge, Node, World, load  # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
SCENARIOS = sorted((ROOT / "scenarios").glob("*.json"))
P = solver.SHORTAGE_PENALTY
H = solver.TRANSSHIPMENT_COST


def node(nid, produces=0.0, consumes=0.0):
    return Node(id=nid, name=nid, xy=(0, 0),
                production={"crude_oil": produces},
                consumption={"crude_oil": consumes})


def edge(eid, frm, to, cost, capacity=None, chokepoints=()):
    return Edge(id=eid, frm=frm, to=to, cost=cost, capacity=capacity,
                chokepoints=list(chokepoints), commodities=["crude_oil"],
                mode="sea", distance_km=cost * 1000)


def tiny(nodes, edges, chokepoints=()):
    return World(commodities=["crude_oil"], nodes=list(nodes),
                 edges=list(edges), chokepoints=list(chokepoints), raw={})


def scenario(*mods, name="test"):
    return {"name": name, "modifications": list(mods)}


def detour_world():
    """A produces 10, C needs 10. Two ways there:
         A -> B -> C   1 + 1 handling + 1  = 3 a tonne   (the cheap way)
         A -> C                              5 a tonne   (the long way)
    So the baseline bill is 30 and the price at C is 3."""
    return tiny([node("A", produces=10), node("B"), node("C", consumes=10)],
                [edge("AB", "A", "B", cost=1.0),
                 edge("BC", "B", "C", cost=1.0),
                 edge("AC", "A", "C", cost=5.0)])


# ============================================================== the format

def test_unknown_op_is_refused_by_name():
    w = detour_world()
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, scenario({"op": "delete_country", "node": "A"}))
    assert "delete_country" in str(e.value)
    assert "close_node" in str(e.value), "the error should list the real ops"


def test_unknown_ids_are_refused_with_a_hint():
    w = detour_world()
    for mod, bad in (({"op": "close_edge", "edge": "AZ"}, "AZ"),
                     ({"op": "close_node", "node": "Z"}, "Z"),
                     ({"op": "close_chokepoint", "chokepoint": "Z"}, "Z")):
        with pytest.raises(shock.ScenarioError) as e:
            shock.plan(w, scenario(mod))
        assert bad in str(e.value)


def test_a_mistyped_id_suggests_the_real_one():
    w = load(WORLD_FILE)
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, scenario({"op": "close_node", "node": "saudi_arabiaa"}))
    assert "saudi_arabia" in str(e.value)


def test_negative_factor_is_refused():
    w = detour_world()
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, scenario({"op": "scale_production", "node": "A",
                                "factor": -1}))
    assert "negative" in str(e.value).lower()


def test_empty_modifications_is_refused_not_silently_ignored():
    """A scenario that changes nothing would report 'no impact', which looks
    exactly like a scenario that was never finished being written."""
    w = detour_world()
    with pytest.raises(shock.ScenarioError):
        shock.plan(w, {"name": "empty", "modifications": []})


def test_missing_modifications_key_is_refused():
    w = detour_world()
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, {"name": "typo", "modifcations": []})
    assert "modifications" in str(e.value)


def test_future_schema_version_is_refused():
    w = detour_world()
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, {"schema_version": 2, "modifications": [
            {"op": "close_edge", "edge": "AB"}]})
    assert "schema_version" in str(e.value)


def test_scaling_an_uncapped_sea_lane_is_refused():
    """The ocean is not the constraint, so an uncapped lane has no ceiling
    to scale. Silently doing nothing would be the worst answer."""
    w = detour_world()
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, scenario({"op": "scale_capacity", "edge": "AB",
                                "factor": 0.5}))
    assert "close_edge" in str(e.value), "the error should say what to do"


def test_scale_capacity_needs_exactly_one_target():
    w = detour_world()
    for mod in ({"op": "scale_capacity", "factor": 0.5},
                {"op": "scale_capacity", "factor": 0.5,
                 "edge": "AB", "chokepoint": "X"}):
        with pytest.raises(shock.ScenarioError):
            shock.plan(w, scenario(mod))


def test_plan_records_the_value_before_and_after():
    w = detour_world()
    actions = shock.plan(w, scenario({"op": "close_edge", "edge": "AB"}))
    assert len(actions) == 1
    assert actions[0] == {"kind": "edge_capacity", "target": "AB",
                          "was": None, "value": 0.0, "op": "close_edge"}


def test_plan_drops_changes_that_change_nothing():
    """Scaling a commodity a region produces none of is not an error — a
    blanket 'halve everything' is a legitimate thing to write — but it is
    not an impact either, and padding the report with non-events would
    make a big scenario look bigger than it is."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    actions = shock.plan(w, scenario({"op": "scale_production", "node": "C",
                                      "factor": 0.5}))
    assert actions == [], "C produces nothing, so halving it changes nothing"


def test_omitting_the_commodity_means_all_of_them():
    w = load(WORLD_FILE)
    actions = shock.plan(w, scenario({"op": "scale_production",
                                      "node": "united_states",
                                      "factor": 0.0}))
    assert {a["commodity"] for a in actions} == set(w.commodities)


# ============================================================== apply()

def test_apply_returns_a_new_world_and_leaves_the_old_one_alone():
    """Not fussiness: the product is a before/after comparison, so if
    apply() edited in place the 'before' half would become the 'after'."""
    w = detour_world()
    before = json.dumps([(e.id, e.capacity) for e in w.edges])
    shocked = shock.apply(w, scenario({"op": "close_edge", "edge": "AB"}))
    assert json.dumps([(e.id, e.capacity) for e in w.edges]) == before
    assert shocked is not w
    assert shocked.edge("AB").capacity == 0.0
    assert w.edge("AB").capacity is None


def test_apply_copies_the_node_dictionaries_too():
    """A shallow copy would share the production dict, so scaling
    production in the copy would silently scale it in the original."""
    w = detour_world()
    shocked = shock.apply(w, scenario({"op": "scale_production", "node": "A",
                                       "factor": 0.5}))
    assert w.node("A").production["crude_oil"] == 10.0
    assert shocked.node("A").production["crude_oil"] == 5.0
    assert shocked.node("A").production is not w.node("A").production


def test_apply_warns_that_raw_still_shows_the_unshocked_dataset():
    w = detour_world()
    shocked = shock.apply(w, scenario({"op": "close_edge", "edge": "AB"}))
    assert any("UNSHOCKED" in x for x in shocked.warnings), (
        "a shocked world's `raw` still holds the baseline figures; reading "
        "it as the current state must not be a silent mistake"
    )


def test_scenarios_stack_in_either_arrangement():
    """Two files applied in sequence must equal one file listing both."""
    w = detour_world()
    a = {"op": "close_edge", "edge": "AB"}
    b = {"op": "scale_production", "node": "A", "factor": 0.5}
    stacked = shock.apply(shock.apply(w, scenario(a)), scenario(b))
    combined = shock.apply(w, scenario(a, b))
    assert solver.solve(stacked).total_cost == \
        solver.solve(combined).total_cost


# =============================================== the shocks, hand-worked

def test_closing_a_lane_forces_the_long_way_round():
    """Cheap route 3 a tonne, long route 5. Close the cheap one and the
    bill goes 30 -> 50 while the price at C goes 3 -> 5."""
    w = detour_world()
    base = solver.solve(w)
    assert base.total_cost == pytest.approx(30.0)
    assert base.price_at("C", "crude_oil") == pytest.approx(3.0)

    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AB"})))
    assert after.total_cost == pytest.approx(50.0)
    assert after.price_at("C", "crude_oil") == pytest.approx(5.0)
    assert after.flow_on("AB") == pytest.approx(0.0)
    assert after.flow_on("AC") == pytest.approx(10.0)


def test_closing_a_chokepoint_closes_every_lane_through_it():
    w = tiny([node("A", produces=10), node("B"), node("C", consumes=10)],
             [edge("AB", "A", "B", cost=1.0, chokepoints=["X"]),
              edge("BC", "B", "C", cost=1.0),
              edge("AC", "A", "C", cost=5.0)],
             [Chokepoint(id="X", name="X", xy=(0, 0), capacity=100.0)])
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_chokepoint", "chokepoint": "X"})))
    assert after.total_cost == pytest.approx(50.0)
    assert after.utilization_of("X")["used"] == pytest.approx(0.0)
    assert after.utilization_of("X")["capacity"] == pytest.approx(0.0)


def test_squeezing_a_chokepoint_prices_the_squeeze():
    """Cheap route 1 a tonne through X, expensive route 5. Cut X to 5 Mt and
    half the cargo must pay 5: the bill is 5*1 + 5*5 = 30, the price at C is
    the marginal route's 5, and X's congestion rent is the 4 a tonne it
    saves whoever gets through it."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("cheap", "A", "C", cost=1.0, chokepoints=["X"]),
              edge("dear", "A", "C", cost=5.0)],
             [Chokepoint(id="X", name="X", xy=(0, 0), capacity=20.0)])
    base = solver.solve(w)
    assert base.total_cost == pytest.approx(10.0)
    assert base.utilization_of("X")["congestion_rent"] == pytest.approx(0.0)

    after = solver.solve(shock.apply(w, scenario(
        {"op": "scale_capacity", "chokepoint": "X", "factor": 0.25})))
    assert after.total_cost == pytest.approx(30.0)
    assert after.flow_on("cheap") == pytest.approx(5.0)
    assert after.flow_on("dear") == pytest.approx(5.0)
    assert after.price_at("C", "crude_oil") == pytest.approx(5.0)
    assert after.utilization_of("X")["congestion_rent"] == pytest.approx(4.0)


def test_blockading_a_node_leaves_it_to_feed_itself():
    """close_node is a blockade, not a shut-in: B keeps producing 1 and
    keeps needing 4, so it goes short by exactly 3."""
    w = tiny([node("A", produces=10), node("B", produces=1, consumes=4)],
             [edge("AB", "A", "B", cost=1.0)])
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_node", "node": "B"})))
    assert after.shortage_at("B", "crude_oil") == pytest.approx(3.0)
    assert after.total_cost == pytest.approx(3.0 * P)
    assert after.price_at("B", "crude_oil") == pytest.approx(P)


def test_cutting_production_turns_into_shortage_one_for_one():
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    after = solver.solve(shock.apply(w, scenario(
        {"op": "scale_production", "node": "A", "factor": 0.6})))
    assert after.flow_on("AC") == pytest.approx(6.0)
    assert after.shortage_at("C", "crude_oil") == pytest.approx(4.0)
    assert after.total_cost == pytest.approx(6.0 * 1.0 + 4.0 * P)


def test_raising_demand_raises_the_bill_in_proportion():
    w = tiny([node("A", produces=20), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    after = solver.solve(shock.apply(w, scenario(
        {"op": "scale_demand", "node": "C", "factor": 1.5})))
    assert after.flow_on("AC") == pytest.approx(15.0)
    assert after.total_cost == pytest.approx(15.0)


# ================================================= restriction vs. change

def test_is_restriction_knows_which_shocks_can_only_make_things_worse():
    assert shock.is_restriction(scenario({"op": "close_edge", "edge": "AB"}))
    assert shock.is_restriction(scenario(
        {"op": "scale_capacity", "chokepoint": "X", "factor": 0.5}))
    assert shock.is_restriction(scenario(
        {"op": "scale_production", "node": "A", "factor": 0.0}))
    # Changing demand changes the PROBLEM rather than shrinking the feasible
    # set, so monotonicity says nothing about it.
    assert not shock.is_restriction(scenario(
        {"op": "scale_demand", "node": "C", "factor": 1.25}))
    # Neither does adding capacity.
    assert not shock.is_restriction(scenario(
        {"op": "scale_capacity", "chokepoint": "X", "factor": 1.5}))


def test_cutting_demand_really_does_make_the_world_cheaper():
    """The reason scale_demand is excluded from is_restriction, made
    concrete: this is a legitimate fall in total cost, not a broken model."""
    w = tiny([node("A", produces=20), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "scale_demand", "node": "C", "factor": 0.5})))
    assert after.total_cost < base.total_cost


# ============================================================== diff()

def test_diff_of_a_solve_against_itself_is_all_zeros():
    """The identity check. If this ever reports damage, every other diff in
    the project is suspect."""
    s = solver.solve(detour_world())
    d = shock.diff(s, s)
    assert d.total_cost_delta == pytest.approx(0.0)
    assert d.volume_rerouted == pytest.approx(0.0)
    assert d.freight_delta == pytest.approx(0.0)
    assert all(r["kind"] == "unchanged" for r in d.flow_changes)
    assert all(r["delta"] == pytest.approx(0.0)
               for r in d.price_changes if r["comparable"])
    assert d.production_changes == []
    assert all(e["extra_cost"] == pytest.approx(0.0) for e in d.impact)


def test_diff_labels_what_happened_to_each_lane():
    w = detour_world()
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AB"})))
    d = shock.diff(base, after)
    assert d.flow_change("AB", "crude_oil")["kind"] == "closed"
    assert d.flow_change("BC", "crude_oil")["kind"] == "closed"
    assert d.flow_change("AC", "crude_oil")["kind"] == "opened"
    assert d.flow_change("AC", "crude_oil")["after"] == pytest.approx(10.0)
    assert d.flow_change("AC", "crude_oil")["direction_after"] == "A -> C"


def test_diff_reports_the_freight_bill_not_just_the_tonnage():
    """Tonnage overstates a reroute, because the solver breaks exact ties
    arbitrarily and cargo swaps between equally cheap routes for free. The
    freight change is the number that separates the two."""
    w = detour_world()
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AB"})))
    d = shock.diff(base, after)
    # 10 Mt now pays 5 instead of 1 + 1; the handling charge at B is not
    # freight, so it shows in the bill but not here.
    assert d.freight_delta == pytest.approx(50.0 - 20.0)
    assert d.total_cost_delta == pytest.approx(20.0)


def test_diff_refuses_to_compare_a_price_that_has_no_meaning():
    """At a node with no demand the dual is pinned only to a range, so
    subtracting two arbitrary points in it would manufacture a price change
    out of nothing."""
    w = detour_world()
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AB"})))
    d = shock.diff(base, after)
    assert d.price_change("A", "crude_oil")["comparable"] is False
    assert d.price_change("A", "crude_oil")["delta"] is None
    assert d.price_change("C", "crude_oil")["comparable"] is True
    assert d.price_change("C", "crude_oil")["delta"] == pytest.approx(2.0)


def test_diff_reports_production_that_can_no_longer_be_sold():
    """A producer is hurt by not being able to SELL. No price or shortage
    figure captures that: the wells are fine and the buyers are fine."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AC"})))
    d = shock.diff(base, after)
    stranded = [q for q in d.production_changes if q["node"] == "A"]
    assert len(stranded) == 1
    assert stranded[0]["before"] == pytest.approx(10.0)
    assert stranded[0]["after"] == pytest.approx(0.0)
    assert stranded[0]["idle_after"] == pytest.approx(10.0)


def test_the_hurt_ranking_is_demand_times_the_price_rise():
    """C needs 10 and loses its cheap route: 3 -> 5 a tonne, so 10 x 2 = 20.
    D needs 5 and is untouched, so nothing. C outranks D."""
    w = tiny([node("A", produces=30), node("B"),
              node("C", consumes=10), node("D", consumes=5)],
             [edge("AB", "A", "B", cost=1.0),
              edge("BC", "B", "C", cost=1.0),
              edge("AC", "A", "C", cost=5.0),
              edge("AD", "A", "D", cost=2.0)])
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AB"})))
    d = shock.diff(base, after)
    assert d.impact_for("C")["extra_cost"] == pytest.approx(20.0)
    assert d.impact_for("D")["extra_cost"] == pytest.approx(0.0)
    assert d.impact[0]["node"] == "C"
    assert d.impact_for("C")["worst_commodity"] == "crude_oil"
    assert d.impact_for("C")["worst_price_pct"] == pytest.approx(2.0 / 3.0)


def test_the_diff_survives_a_round_trip_through_json():
    """kickoff §5: the diff is structured data the browser and later phases
    consume, so it has to serialise without special handling."""
    w = detour_world()
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, scenario(
        {"op": "close_edge", "edge": "AB"})))
    text = json.dumps(shock.diff(base, after).as_dict())
    assert json.loads(text)["total_cost_delta"] == pytest.approx(20.0)


# ========================================= the independent price check

def test_cheapest_route_only_starts_from_a_producer_with_spare_capacity():
    """C produces a little and sells all of it, so it cannot be its own
    source for one more tonne. Counting it would return 'the cheapest route
    to C is C, 0.00' — true, useless, and it would read as a claim that
    crude is free there."""
    w = tiny([node("A", produces=100), node("C", produces=2, consumes=10)],
             [edge("AC", "A", "C", cost=4.0)])
    sol = solver.solve(w)
    cost, path = shock.cheapest_route(w, "C", "crude_oil", sol)
    assert path == ["A", "C"]
    assert cost == pytest.approx(4.0)
    assert cost == pytest.approx(sol.price_at("C", "crude_oil"))


def test_cheapest_route_charges_handling_at_every_stop_but_not_the_first():
    w = tiny([node("A", produces=100), node("B"), node("C", consumes=10)],
             [edge("AB", "A", "B", cost=1.0),
              edge("BC", "B", "C", cost=1.0),
              edge("AC", "A", "C", cost=5.0)])
    sol = solver.solve(w)
    cost, path = shock.cheapest_route(w, "C", "crude_oil", sol)
    assert path == ["A", "B", "C"]
    assert cost == pytest.approx(1.0 + H + 1.0)
    assert cost == pytest.approx(sol.price_at("C", "crude_oil"))


def test_cheapest_route_finds_nothing_when_every_producer_is_maxed_out():
    """Then there is no spare tonne anywhere, so the walk has nowhere to
    start and the report has to say so rather than print a route."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    sol = solver.solve(w)
    assert shock.cheapest_route(w, "C", "crude_oil", sol) == (None, None)


# ================================= THE strong check: a price IS a dual

@pytest.mark.parametrize("bump", [0.001, 0.01, 1.0])
def test_the_price_is_what_one_more_tonne_actually_costs(bump):
    """Kickoff §2 says a price proxy IS the marginal delivered cost. This
    does not inspect the number — it adds `bump` more tonnes of demand and
    checks that the world's bill rises by the price times the bump. If the
    duals were ever replaced by an invented calculation, this is the test
    that would notice."""
    w = tiny([node("A", produces=100), node("B"), node("C", consumes=10)],
             [edge("AB", "A", "B", cost=1.0),
              edge("BC", "B", "C", cost=1.0)])
    base = solver.solve(w)
    price = base.price_at("C", "crude_oil")
    assert price == pytest.approx(3.0)

    bumped = shock.apply(w, scenario(
        {"op": "scale_demand", "node": "C", "factor": (10 + bump) / 10}))
    assert solver.solve(bumped).total_cost - base.total_cost == \
        pytest.approx(price * bump)


def test_the_price_is_a_real_marginal_cost_on_the_real_shocked_world():
    """The same check on the full 31-region world with Suez shut — where
    the price comes out BELOW the cheapest single route, because the solver
    can shuffle cargo already at sea instead of shipping along one path."""
    w = load(WORLD_FILE)
    shocked = shock.apply(w, shock.load_scenario(
        ROOT / "scenarios" / "suez_closed.json"))
    base = solver.solve(shocked)
    price = base.price_at("europe_med", "crude_oil")
    demand = shocked.node("europe_med").consumption["crude_oil"]

    bumped = shock.apply(shocked, scenario(
        {"op": "scale_demand", "node": "europe_med",
         "commodity": "crude_oil", "factor": (demand + 1.0) / demand}))
    assert solver.solve(bumped).total_cost - base.total_cost == \
        pytest.approx(price, rel=1e-6)


def _true_marginal(world, node_id, commodity, base, step=0.01):
    """What one more tonne of demand ACTUALLY costs the world, measured by
    adding it and re-solving. This is the definition a dual is supposed to
    report, computed without going near the dual."""
    dem = world.node(node_id).consumption[commodity]
    bumped = shock.apply(world, scenario(
        {"op": "scale_demand", "node": node_id, "commodity": commodity,
         "factor": (dem + step) / dem}))
    return (solver.solve(bumped).total_cost - base.total_cost) / step


def test_every_price_the_baseline_report_shows_is_the_true_marginal_cost():
    """The whole economics claim, checked exhaustively on the real world:
    for every price the report is willing to print, adding one more tonne of
    that demand really does raise the world's bill by that amount. Costs ~70
    extra solves and is worth every one of them."""
    world = load(WORLD_FILE)
    base = solver.solve(world)
    wrong = []
    for p in base.prices:
        if not p["determinate"]:
            continue
        actual = _true_marginal(world, p["node"], p["commodity"], base)
        if abs(actual - p["price"]) > 1e-4:
            wrong.append((p["node"], p["commodity"], p["price"], actual))
    assert not wrong, f"prices that are not marginal costs: {wrong[:5]}"


def test_a_dual_is_a_range_when_supply_exactly_equals_demand():
    """A KNOWN GAP in M2's `determinate` flag, pinned down here so it cannot
    drift. The flag asks only "does this node have demand?". It does not ask
    whether the dual is unique. When production is exactly exhausted and
    shortage is exactly zero, one MORE tonne costs the penalty while one
    FEWER saves only the freight — the dual is the whole range between them
    and HiGHS returns an arbitrary end of it.

    Asserted as a range rather than as the wrong number, so that fixing the
    flag makes this test pass rather than fail."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=1.0)])
    base = solver.solve(w)
    reported = base.price_at("C", "crude_oil")
    assert 1.0 - 1e-9 <= reported <= P + 1e-9
    assert _true_marginal(w, "C", "crude_oil", base) == pytest.approx(P)


def test_a_cut_off_node_is_priced_at_exactly_the_penalty():
    """FIXED at M3.5. A region receiving nothing has its shortage sitting at
    its upper bound, and that bound IS its demand — so raising demand
    relaxes the bound as well as the IN row, and the price is the sum of
    both duals. M2 read only the IN row and reported 1,003.50 for
    south_africa with Hormuz shut, where the truth is exactly 1,000.00."""
    w = tiny([node("A", produces=10, consumes=10), node("C", consumes=5)],
             [edge("AC", "A", "C", cost=1.0)])
    base = solver.solve(w)
    assert base.shortage_at("C", "crude_oil") == pytest.approx(5.0)
    rec = next(p for p in base.prices if p["node"] == "C")
    assert rec["cut_off"] is True
    assert rec["price"] == pytest.approx(P)
    assert rec["price"] == pytest.approx(
        rec["dual"] + rec["shortage_bound_dual"])
    assert _true_marginal(w, "C", "crude_oil", base) == pytest.approx(P)


def test_the_real_world_case_the_m3_5_price_fix_was_built_for():
    """south_africa cut off from crude — the one price in the shipped
    scenarios that M2 got wrong. Pinned so it cannot come back.

    AMENDED AT M19.5, deliberately: south_africa's crude demand now
    carries the global crude tranche structure, so a cut-off node prices
    at the SHARE-WEIGHTED AVERAGE of its tranche values (the M17 probe's
    identity), not at the flat penalty. The relationship M3.5 actually
    proved — price = dual + shortage_bound_dual, both the solver's own
    numbers — is unchanged and asserted first, as always."""
    # M97: closing Hormuz alone no longer cuts south_africa off. Its crude
    # demand is refinery intake now, 12.4 Mt where 26.4 stood, and 7.0 of it
    # still arrives. So its sea lanes and its own wells (0.02) go too. Hormuz alone is kept as
    # the partly served case: same price, because the first buyers to go
    # without are all without already.
    base = load(WORLD_FILE)
    hormuz = shock.load_scenario(ROOT / "scenarios" / "hormuz_closed.json")

    def crude_there(world):
        return next(p for p in solver.solve(world).prices
                    if p["node"] == "south_africa"
                    and p["commodity"] == "crude_oil")

    partly = crude_there(shock.apply(base, hormuz))
    lanes = [e.id for e in base.edges
             if "south_africa" in e.id.split("__")]
    assert lanes, "south_africa has no lanes to close"
    w = shock.apply(base, dict(hormuz, modifications=hormuz["modifications"] + [
        {"op": "close_edge", "edge": e} for e in lanes] + [
        {"op": "scale_production", "node": "south_africa",
         "commodity": "crude_oil", "factor": 0.0}]))
    rec = crude_there(w)
    assert rec["cut_off"] is True and partly["cut_off"] is False
    assert partly["price"] == pytest.approx(rec["price"], abs=1e-6)
    # THE CLAIM M3.5 PROVED, generalised at M17: at a cut-off node the two
    # duals sum to what the node's buyers would have paid — the
    # share-weighted tranche values (the flat penalty is the one-tranche
    # special case). Assert the relationship first; it must never break.
    node = next(n for n in w.nodes if n.id == "south_africa")
    expected = sum(t["share"] * t["value"]
                   for t in solver.tranches_of(node, "crude_oil"))
    assert rec["dual"] + rec["shortage_bound_dual"] == pytest.approx(
        expected, abs=1e-6)
    assert rec["price"] == pytest.approx(expected, abs=1e-6)
    # THE SPLIT IS NOT AN INVARIANT, and M24 showed exactly how far that
    # goes. It is data-dependent — 1003.50/-3.50 on M1's estimates,
    # 1001.3055/-1.3055 after M7, 1000.6784 after the M19.5 crude tranches
    # — and with a clock it is also PER MONTH and not always unique: under
    # this shock eleven months report a dual of 1000.6784 and one reports
    # 1000.0004, with each month's bound dual moving the opposite way so
    # that every month's PRICE is the same 983.2133. The annual figure is
    # the mean of the twelve, which is why it landed 0.0565 below the M19.5
    # pin when the tanks arrived — and it moved again by 0.0565 when the
    # M31 seasons re-tied the months (dual 1000.6784, bound -17.4651).
    # What must never move is asserted above: the sum, and the price it
    # makes — and 983.2133 has now survived four datasets unchanged.
    # RE-PINNED at M57 (1000.6784 -> 1000.0255), the fifth dataset this
    # documentary split has moved on and exactly what the paragraph above
    # says will keep happening: the M56 double-count fix changed what
    # south_africa's marginal tonne competes against. The INVARIANTS —
    # the sum, and the 983.2133 price it makes — are asserted above and
    # are unmoved, which is the whole point of splitting the assertions.
    # RE-PINNED at M58.5 (1000.0255 -> 1000.0509), the sixth dataset.
    # The invariants above — the sum, and the 983.2133 price — are
    # unmoved, as they have been through every one of them.
    # RE-PINNED at M59 (1000.0509 -> 1000.0000), the seventh dataset.
    # The invariants above -- the sum, and the 983.2133 price -- are
    # unmoved, as they have been through every one of them.
    # RE-PINNED at M70, AND THIS TIME THE PRICE MOVED TOO -- by arithmetic,
    # not by drift. The crude core's stop-price went 1,000 (recollection)
    # -> 1,096.6 (the equal-burden anchor, derived at M69, chosen by the
    # human), so a cut-off tranched node now prices at 0.93 x 1,096.6 +
    # 0.07 x 760.19 = 1,073.0513: the M17 identity, with a sourced core.
    # The split: dual 1,096.6, bound dual 0.07 x (760.19 - 1,096.6) =
    # -23.5487. 983.2133 had survived seven datasets because none of them
    # touched the core value; the eighth did, on purpose.
    assert rec["dual"] == pytest.approx(1096.6000, abs=1e-4)
    assert rec["shortage_bound_dual"] == pytest.approx(-23.5487, abs=1e-4)
    # and the two still make the price, which is the whole point:
    assert rec["dual"] + rec["shortage_bound_dual"] == pytest.approx(
        1073.0513, abs=1e-4)


# ==================================== the scenarios that ship with the repo

def test_the_repo_ships_scenarios():
    assert SCENARIOS, "scenarios/ is empty; M3 ships a scenario pack"
    assert (ROOT / "scenarios" / "suez_closed.json").exists(), (
        "the kickoff's worked example is "
        "`python -m engine.shock scenarios/suez_closed.json`"
    )


@pytest.mark.parametrize("path", SCENARIOS, ids=lambda p: p.name)
def test_every_shipped_scenario_loads_and_applies(path):
    w = load(WORLD_FILE)
    s = shock.load_scenario(path)
    assert s.get("description"), f"{path.name} has no description"
    actions = shock.plan(w, s)
    assert actions, f"{path.name} changes nothing about the world"
    shocked = shock.apply(w, s)
    assert shocked is not w


@pytest.mark.parametrize("path", SCENARIOS, ids=lambda p: p.name)
def test_every_shipped_restriction_obeys_monotonicity(path):
    """The tripwire, armed by real scenarios rather than synthetic ones: a
    scenario that only takes things away cannot make the world cheaper."""
    s = shock.load_scenario(path)
    if not shock.is_restriction(s):
        pytest.skip(f"{path.name} changes demand or adds capacity, so "
                    "monotonicity does not apply to it")
    w = load(WORLD_FILE)
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, s))
    assert after.total_cost >= base.total_cost - 1e-6, (
        f"{path.name} REDUCED total system cost — the model is broken"
    )


def test_every_op_in_the_format_is_exercised_by_a_shipped_scenario():
    """The scenario files are the documentation for the format (kickoff §5).
    An op nobody has an example of is an op nobody will use correctly.

    M23 ADDED A PRECONDITION, and it makes this test stronger rather than
    looser. `authorize_drawdown` relaxes a STORE's floor from a given
    MONTH, so a valid example of it needs a dataset that has both — and
    M23 deliberately ships the mechanism without touching `world.json`,
    because a dataset unchanged is what proves the single-period reduction
    is bit-exact. Demanding an example today would demand a file that
    cannot be valid.

    So the rule below is now "every op the dataset can express", and the
    precondition is checked against the dataset rather than hard-coded:
    the moment M24 sets `periods` and writes the first tank, this test
    starts demanding the example again by itself. Nobody has to remember.
    """
    used = set()
    for path in SCENARIOS:
        for mod in shock.load_scenario(path)["modifications"]:
            used.add(mod["op"])

    w = load(WORLD_FILE)
    has_clock = solver.periods_of(w) >= 2
    has_store = any(n.stores_of(c) for n in w.nodes for c in w.commodities)
    expected = set(shock.VALID_OPS)
    if not (has_clock and has_store):
        missing = []
        if not has_clock:
            missing.append(f"periods = {solver.periods_of(w)}")
        if not has_store:
            missing.append("no node holds a store")
        assert "authorize_drawdown" not in used, (
            "there is now a worked example of authorize_drawdown, but the "
            f"dataset still cannot carry it ({'; '.join(missing)}) — so the "
            "example cannot be valid. Either the example is wrong or the "
            "dataset moved and this precondition should go."
        )
        expected.discard("authorize_drawdown")

    assert used == expected, (
        f"ops with no worked example: {sorted(expected - used)}"
    )


def test_per_commodity_closure_has_a_worked_example_too():
    """M13's optional `commodity` on close_edge is a new meaning for an old
    op, so the op-coverage test above cannot see it. The format's
    documentation is the scenario files; a field with no example is a field
    nobody will use correctly."""
    examples = [p.name for p in SCENARIOS
                for mod in shock.load_scenario(p)["modifications"]
                if mod["op"] == "close_edge" and mod.get("commodity")]
    assert examples, (
        "no shipped scenario closes a lane to ONE commodity. That field "
        "settles the deferral russia_sanctioned.json apologises for, and "
        "scenarios/russia_oil_embargo.json is meant to be its example."
    )


def test_closing_suez_reroutes_europe_and_raises_its_delivered_cost():
    """The M3 checkpoint, as a test. Closing Suez must strand the Gulf ->
    Mediterranean crude lane, empty the canal, and make Mediterranean crude
    dearer."""
    w = load(WORLD_FILE)
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, shock.load_scenario(
        ROOT / "scenarios" / "suez_closed.json")))
    d = shock.diff(base, after)

    assert d.chokepoint_change("suez")["used_after"] == pytest.approx(0.0)
    assert d.chokepoint_change("suez")["capacity_after"] == pytest.approx(0.0)
    # M101: with the canal toll charged, the only crude through Suez in an
    # ordinary year is Saudi oil from Yanbu. It goes by the canal or by the
    # SUMED pipe beside it at the same cost (a tie: read nothing off which),
    # and the scenario shuts both.
    yanbu_med = ("saudi_red_sea__europe_med", "saudi_red_sea__europe_med__pipe")
    def crude(sol):
        return sum(f["volume"] for f in sol.flows
                   if f["edge"] in yanbu_med and f["commodity"] == "crude_oil")
    assert crude(base) > 1.0 and crude(after) == pytest.approx(0.0, abs=1e-6)
    # M105: the gas lane is no longer in the diff, because no gas uses the
    # canal to begin with. With gas paying the toll (21.59 a tonne for the
    # two passages) Qatar sells east and Europe buys Atlantic gas: M104's
    # swap. What the closure strands now is grain and the Yanbu crude.
    def through_suez(sol, commodity):
        return sum(f["volume"] for f in sol.flows
                   if f["commodity"] == commodity
                   and "suez" in (w.edge(f["edge"]).chokepoints or []))
    assert through_suez(base, "lng") == pytest.approx(0.0, abs=1e-6)
    assert through_suez(base, "grain") > 1.0
    assert through_suez(after, "grain") == pytest.approx(0.0, abs=1e-6)
    med = d.price_change("europe_med", "crude_oil")
    assert med["comparable"] and med["delta"] > 0, (
        "European delivered costs must rise when the canal shuts"
    )
    assert d.impact[0]["extra_cost"] > 0


# ==================================== contested chokepoints (M12)

def two_cargo_strait(crude_premium, lng_premium, strait_cap=10.0):
    """P produces 10 crude and 10 LNG; B needs 10 of each; ONE strait
    between them passes `strait_cap` in total. With the strait at half of
    total demand, the solver must choose which cargo gets the slots — the
    situation the whole mechanism exists for."""
    return World(
        commodities=["crude_oil", "lng"],
        nodes=[Node(id="P", name="P", xy=(0, 0),
                    production={"crude_oil": 10.0, "lng": 10.0},
                    consumption={"crude_oil": 0.0, "lng": 0.0}),
               Node(id="B", name="B", xy=(1, 0),
                    production={"crude_oil": 0.0, "lng": 0.0},
                    consumption={"crude_oil": 10.0, "lng": 10.0})],
        edges=[Edge(id="PB", frm="P", to="B", cost=5.0, capacity=None,
                    chokepoints=["strait"],
                    commodities=["crude_oil", "lng"],
                    mode="sea", distance_km=5000.0)],
        chokepoints=[Chokepoint(id="strait", name="Strait", xy=(0.5, 0),
                                capacity=strait_cap)],
        raw={},
        war_risk_premium={"crude_oil": crude_premium, "lng": lng_premium})


def contest(severity=1.0, chokepoint="strait"):
    return scenario({"op": "contest_chokepoint", "chokepoint": chokepoint,
                     "severity": severity})


def test_premium_asymmetry_decides_who_wins_the_marginal_slot():
    """THE HEADLINE MECHANISM, pinned on a hand-built world. At a binding
    strait every shipped tonne averts the same shortage penalty, so the
    war-risk premium is what separates the cargoes: whichever pays less
    fear per tonne takes the slots. Run the same world both ways round so
    the test pins the ASYMMETRY deciding, not some accident of ordering."""
    # LNG premium 10x crude -> crude sails, LNG goes short.
    w = two_cargo_strait(crude_premium=10.0, lng_premium=100.0)
    sol = solver.solve(shock.apply(w, contest()))
    assert sol.flow_on("PB", "crude_oil") == pytest.approx(10.0)
    assert sol.shortage_at("B", "lng") == pytest.approx(10.0)
    # Premiums reversed -> the SAME world flips: LNG sails, crude short.
    w2 = two_cargo_strait(crude_premium=100.0, lng_premium=10.0)
    sol2 = solver.solve(shock.apply(w2, contest()))
    assert sol2.flow_on("PB", "lng") == pytest.approx(10.0)
    assert sol2.shortage_at("B", "crude_oil") == pytest.approx(10.0)


def test_contest_charges_the_premium_but_closes_nothing():
    """Fear is a price, not a wall: with the strait UNCONSTRAINED, a
    contest changes what shipping costs and nothing about what can move.
    10 crude + 10 LNG at freight 5, premiums 10 and 100 at severity 2:
    bill = 20 x 5 + 10 x (2x10) + 10 x (2x100) = 2,300."""
    w = two_cargo_strait(crude_premium=10.0, lng_premium=100.0,
                         strait_cap=1000.0)
    sol = solver.solve(shock.apply(w, contest(severity=2.0)))
    assert sol.flow_on("PB", "crude_oil") == pytest.approx(10.0)
    assert sol.flow_on("PB", "lng") == pytest.approx(10.0)
    assert not sol.shortages
    assert sol.total_cost == pytest.approx(20 * 5 + 10 * 20 + 10 * 200)


def test_contest_severities_stack_by_addition():
    """Stacking means escalation: two contests of the same strait ADD, the
    way two halvings of a capacity compound — and addition is what keeps
    every stacked contest cost-monotone against the baseline."""
    w = two_cargo_strait(10.0, 100.0)
    both = scenario(
        {"op": "contest_chokepoint", "chokepoint": "strait",
         "severity": 1.0},
        {"op": "contest_chokepoint", "chokepoint": "strait",
         "severity": 0.5})
    actions = shock.plan(w, both)
    assert [a["value"] for a in actions] == [1.0, 1.5]
    assert [a["was"] for a in actions] == [0.0, 1.0]
    shocked = shock.apply(w, both)
    assert shocked.chokepoint("strait").contested_severity == 1.5
    # And the action carries the resulting premiums so a report can show
    # them without re-deriving: 1.5 x 10 and 1.5 x 100.
    assert actions[-1]["premiums_per_tonne"] == {"crude_oil": 15.0,
                                                 "lng": 150.0}


def test_contest_validation_refuses_nonsense_loudly():
    w = two_cargo_strait(10.0, 100.0)
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, contest(chokepoint="straut"))
    assert "straut" in str(e.value), "the error should name the bad id"
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, contest(severity=-1.0))
    assert "negative" in str(e.value).lower()
    with pytest.raises(shock.ScenarioError):
        shock.plan(w, contest(severity="scary"))
    # A world with no premium schedule cannot be contested — a silent no-op
    # here would look exactly like a finding ("fear changes nothing").
    bare = tiny([node("A", produces=10), node("C", consumes=10)],
                [edge("AC", "A", "C", cost=5.0, chokepoints=["x"])],
                chokepoints=[Chokepoint(id="x", name="X", xy=(0, 0),
                                        capacity=100.0)])
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(bare, scenario({"op": "contest_chokepoint",
                                   "chokepoint": "x"}))
    assert "war_risk" in str(e.value)


def test_cheapest_route_pays_the_premium_too():
    """The hand-walk must see the same economics as the LP, or every
    contested dual would sit above the check by exactly the premium and
    the gap would be misread as congestion."""
    w = two_cargo_strait(10.0, 100.0, strait_cap=1000.0)
    shocked = shock.apply(w, contest(severity=2.0))
    base_cost, _ = shock.cheapest_route(w, "B", "crude_oil")
    hot_cost, _ = shock.cheapest_route(shocked, "B", "crude_oil")
    assert base_cost == pytest.approx(5.0)
    assert hot_cost == pytest.approx(5.0 + 2.0 * 10.0)


# ===================================================================== #
#  M13 — close_edge takes an optional commodity
# ===================================================================== #

def test_omitting_the_commodity_still_closes_the_whole_lane():
    """Every scenario written before M13 must keep its exact meaning. The
    old form sets capacity to zero and leaves the commodity list alone —
    closing is zero-capacity, not deletion (M3), so the map can still draw
    a shut lane rather than lose the row."""
    w = load(WORLD_FILE)
    for mod in ({"op": "close_edge", "edge": "russia__japan"},
                {"op": "close_edge", "edge": "russia__japan",
                 "commodity": "all"},
                {"op": "close_edge", "edge": "russia__japan",
                 "commodity": "*"}):
        after = shock.apply(w, {"name": "x", "modifications": [mod]})
        assert after.edge("russia__japan").capacity == 0.0, mod
        assert after.edge("russia__japan").commodities ==             w.edge("russia__japan").commodities, mod


def test_a_per_commodity_closure_leaves_capacity_alone():
    """The two halves of `close_edge` are different claims. Barring one
    cargo does not shut the lane, so the capacity must not move — otherwise
    a per-commodity ban would silently be a closure with extra steps."""
    w = load(WORLD_FILE)
    after = shock.apply(w, {"name": "x", "modifications": [
        {"op": "close_edge", "edge": "russia__japan",
         "commodity": "crude_oil"}]})
    e = after.edge("russia__japan")
    assert e.capacity == w.edge("russia__japan").capacity
    assert e.commodities == ["lng"]


def test_closing_a_commodity_a_lane_does_not_carry_is_an_error():
    """Make silent failures loud. A pipeline carries crude and nothing
    else, so banning grain from it would change nothing while reading like
    a sanction that bit."""
    w = load(WORLD_FILE)
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, {"name": "x", "modifications": [
            {"op": "close_edge", "edge": "russia__europe_nw__pipe",
             "commodity": "grain"}]})
    assert "does not carry" in str(e.value)
    assert "crude_oil" in str(e.value), (
        "the message should name what the lane DOES carry")


def test_closing_an_unknown_commodity_is_an_error():
    w = load(WORLD_FILE)
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, {"name": "x", "modifications": [
            {"op": "close_edge", "edge": "russia__japan",
             "commodity": "semiconductors"}]})
    assert "unknown commodity" in str(e.value)


def test_per_commodity_closures_stack_and_the_second_ban_is_refused():
    """Stacking is list concatenation, and the running state has to be
    tracked or a repeated ban would report itself twice as an impact."""
    w = load(WORLD_FILE)
    after = shock.apply(w, {"name": "x", "modifications": [
        {"op": "close_edge", "edge": "russia__japan",
         "commodity": "crude_oil"},
        {"op": "close_edge", "edge": "russia__japan", "commodity": "lng"}]})
    assert after.edge("russia__japan").commodities == []
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(w, {"name": "x", "modifications": [
            {"op": "close_edge", "edge": "russia__japan",
             "commodity": "crude_oil"},
            {"op": "close_edge", "edge": "russia__japan",
             "commodity": "crude_oil"}]})
    assert "does not carry" in str(e.value)


def test_a_per_commodity_closure_is_still_a_restriction():
    """It only ever takes a column away from the LP, so the monotonicity
    guarantee still applies to it and the report may still make the claim."""
    assert shock.is_restriction({"modifications": [
        {"op": "close_edge", "edge": "russia__japan",
         "commodity": "crude_oil"}]})
    w = load(WORLD_FILE)
    base = solver.solve(w)
    after = solver.solve(shock.apply(w, {"name": "x", "modifications": [
        {"op": "close_edge", "edge": "russia__japan",
         "commodity": "crude_oil"}]}))
    assert after.total_cost >= base.total_cost - 1e-6
