"""Unit tests for engine/solver.py, on worlds small enough to check by hand.

The invariants suite proves properties of the real solve. These prove the
solver gets specific, hand-worked answers right — including the one economic
claim the whole project rests on: that the congestion price of a chokepoint
is the dual on its capacity, and equals what the world would save if the
chokepoint could pass one more tonne.

Run: python -m pytest tests/test_solver.py -q
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import solver  # noqa: E402
from engine.world import Chokepoint, Edge, Node, World, load  # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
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


# ------------------------------------------------- the simplest possible
def test_one_lane_one_producer_one_consumer():
    """A makes 10, C needs 10, one lane costing 5 a tonne. The bill is 50,
    the price at C is 5, and the price at the wellhead is nothing."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    assert s.total_cost == pytest.approx(50.0)
    assert s.flow_on("AC") == pytest.approx(10.0)
    assert s.price_at("C", "crude_oil") == pytest.approx(5.0)
    assert s.shortages == []


def test_price_is_marked_indeterminate_where_there_is_no_demand():
    """"What would one more tonne of demand here cost?" has no determinate
    answer at a node with no demand: the dual is pinned only to a range and
    the solver returns an arbitrary point in it. Such a number must never
    be shown as a price, so it is flagged rather than quietly printed."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    at_a = next(p for p in s.prices if p["node"] == "A")
    at_c = next(p for p in s.prices if p["node"] == "C")
    assert at_a["determinate"] is False, (
        "A consumes nothing, so its price cannot be determinate"
    )
    assert at_c["determinate"] is True
    assert at_c["price"] == pytest.approx(5.0)


def test_a_producer_with_spare_capacity_prices_the_next_tonne_at_zero():
    """A has room to make more, so one more tonne of local demand costs the
    world nothing to satisfy."""
    w = tiny([node("A", produces=20, consumes=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    assert s.price_at("A", "crude_oil") == pytest.approx(0.0, abs=1e-9)


def test_a_producer_at_its_ceiling_prices_the_next_tonne_at_the_penalty():
    """A is making everything it can. The next tonne of demand anywhere
    cannot be produced, so it is worth what going without costs."""
    w = tiny([node("A", produces=10, consumes=10)], [])
    s = solver.solve(w)
    assert s.total_cost == pytest.approx(0.0)
    assert s.price_at("A", "crude_oil") == pytest.approx(P)


def test_prices_are_exactly_the_duals():
    """Kickoff §2: the price shown IS the solver's dual, not a parallel
    calculation. Same number, every node."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    by_key = {(d["node"], d["commodity"]): d["value"] for d in s.duals}
    for p in s.prices:
        assert p["price"] == by_key[(p["node"], p["commodity"])]


# ------------------------------------------------------------- shortage
def test_shortage_appears_and_is_priced_at_the_penalty():
    """A can only make 3 of the 10 C needs. The missing 7 must be reported
    as shortage, not hidden — and the marginal tonne of demand is then worth
    the shortage penalty, because that is what not having it costs."""
    w = tiny([node("A", produces=3), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    assert s.flow_on("AC") == pytest.approx(3.0)
    assert s.shortage_at("C", "crude_oil") == pytest.approx(7.0)
    assert s.total_cost == pytest.approx(3 * 5.0 + 7 * P)
    assert s.price_at("C", "crude_oil") == pytest.approx(P)


def test_shortage_can_never_exceed_demand():
    """Shortage is unmet DEMAND; more shortage than demand is meaningless,
    and allowing it would let a node with no demand launder shortage into
    exportable supply."""
    w = tiny([node("A", produces=0), node("C", consumes=4)],
             [edge("AC", "A", "C", cost=1.0)])
    s = solver.solve(w)
    assert s.shortage_at("C", "crude_oil") == pytest.approx(4.0)
    assert s.shortage_at("A", "crude_oil") == pytest.approx(0.0)


# --------------------------------------------------- THE congestion claim
def test_congestion_rent_is_the_dual_on_the_chokepoint():
    """The economic heart of the project, on a world small enough to check
    with a pen.

    A makes 10 and C needs 10. Two routes: a cheap one costing 1 that must
    squeeze through chokepoint K, which can only pass 4; and an expensive
    one costing 5 that avoids K entirely.

    The cheapest plan sends 4 the cheap way and 6 the dear way:
        cost = 4*1 + 6*5 = 34
    The marginal tonne into C has to take the dear route, so C's price is 5.
    And one more tonne of room at K would let one tonne move off the dear
    route onto the cheap one, saving 5 - 1 = 4. That saving IS the
    congestion rent, and it must come back as the dual on K's capacity.
    """
    w = tiny(
        [node("A", produces=10), node("C", consumes=10)],
        [edge("cheap", "A", "C", cost=1.0, chokepoints=["K"]),
         edge("dear", "A", "C", cost=5.0)],
        [Chokepoint(id="K", name="K", xy=(0, 0), capacity=4.0)],
    )
    s = solver.solve(w)
    assert s.flow_on("cheap") == pytest.approx(4.0)
    assert s.flow_on("dear") == pytest.approx(6.0)
    assert s.total_cost == pytest.approx(34.0)
    assert s.price_at("C", "crude_oil") == pytest.approx(5.0)

    u = s.utilization_of("K")
    assert u["used"] == pytest.approx(4.0)
    assert u["utilization"] == pytest.approx(1.0)
    assert u["congestion_rent"] == pytest.approx(4.0), (
        "the rent must equal what one more tonne of chokepoint capacity "
        "would save the world"
    )


def test_no_rent_when_the_chokepoint_is_not_binding():
    """A chokepoint with room to spare earns nothing. Zero rent means
    nobody is queuing — it is a real answer, not a missing one."""
    w = tiny(
        [node("A", produces=10), node("C", consumes=10)],
        [edge("cheap", "A", "C", cost=1.0, chokepoints=["K"])],
        [Chokepoint(id="K", name="K", xy=(0, 0), capacity=999.0)],
    )
    s = solver.solve(w)
    assert s.utilization_of("K")["congestion_rent"] == pytest.approx(0.0)


def test_edge_capacity_is_respected():
    w = tiny(
        [node("A", produces=10), node("C", consumes=10)],
        [edge("cheap", "A", "C", cost=1.0, capacity=4.0),
         edge("dear", "A", "C", cost=5.0)],
    )
    s = solver.solve(w)
    assert s.flow_on("cheap") == pytest.approx(4.0)
    assert s.flow_on("dear") == pytest.approx(6.0)


# ------------------------------------------------------- transshipment
def test_relaying_through_a_node_costs_something():
    """A -> B -> C costs 1 + 1 in freight, but B is neither making nor
    using the cargo, so it pays the handling charge once. That is what
    stops the network treating every port as a free relay."""
    w = tiny(
        [node("A", produces=10), node("B"), node("C", consumes=10)],
        [edge("AB", "A", "B", cost=1.0), edge("BC", "B", "C", cost=1.0)],
    )
    s = solver.solve(w)
    assert s.total_cost == pytest.approx(10 * (1.0 + 1.0) + 10 * H)
    assert s.price_at("C", "crude_oil") == pytest.approx(2.0 + H)


def test_direct_wins_when_relaying_costs_more():
    """Same shape, but now the direct lane is cheap enough that the handling
    charge decides it. Freight alone would pick the relay (2 < 2.5); with
    handling the relay costs 2 + H and direct wins."""
    direct = 2.0 + H - 0.25
    w = tiny(
        [node("A", produces=10), node("B"), node("C", consumes=10)],
        [edge("AB", "A", "B", cost=1.0), edge("BC", "B", "C", cost=1.0),
         edge("AC", "A", "C", cost=direct)],
    )
    s = solver.solve(w)
    assert s.flow_on("AC") == pytest.approx(10.0)
    assert s.flow_on("AB") == pytest.approx(0.0)


def test_producing_for_yourself_is_free():
    """A country consuming its own production pays no freight and no
    handling. Getting this wrong is what forced the US to export its crude
    to Canada and buy it straight back — see solver.py."""
    w = tiny([node("A", produces=20, consumes=10), node("C", consumes=0)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    assert s.total_cost == pytest.approx(0.0)
    assert s.flow_on("AC") == pytest.approx(0.0)
    assert s.price_at("A", "crude_oil") == pytest.approx(0.0, abs=1e-9)


def test_exporting_your_own_production_is_not_charged_handling():
    """Only cargo that ARRIVES and then LEAVES is relaying. A producer
    shipping its own output out must not be charged as a relay."""
    w = tiny([node("A", produces=10), node("C", consumes=10)],
             [edge("AC", "A", "C", cost=5.0)])
    s = solver.solve(w)
    assert s.total_cost == pytest.approx(50.0), (
        "a producer's own exports were charged a handling fee"
    )


# --------------------------------------------- properties of the real world
@pytest.mark.skipif(not WORLD_FILE.exists(), reason="world not built yet")
def test_real_world_has_no_lane_flowing_both_ways_at_once():
    """Pushing cargo both ways down one lane AT THE SAME TIME is
    physically absurd and always wasteful, so an optimal solve must never
    do it. When it did, it was the symptom of a missing path inside the
    node.

    AMENDED at M31: 'at once' now means what it says — within one MONTH.
    A lane reversing across the YEAR is the seasons working, and the
    seasonal dataset produces exactly one, honestly: canada__united_states
    grain runs south in the Canadian harvest months and NORTH through the
    lean spring, the US silo feeding Canada until the new crop lands. The
    annualised lane list legitimately shows both directions there; no
    single month may."""
    w = load(WORLD_FILE)
    s = solver.solve(w)
    seen = {}
    for f in s.period_flows:
        seen.setdefault((f["edge"], f["commodity"], f["month"]),
                        set()).add(f["direction"])
    both = [k for k, v in seen.items() if len(v) > 1]
    assert not both, (
        f"lanes carrying both directions within one month: {both[:5]}")


@pytest.mark.skipif(not WORLD_FILE.exists(), reason="world not built yet")
def test_real_world_solves_fast_enough_to_explore():
    """The checkpoint bar: fast enough that somebody will play with it.

    THE BAR WAS RAISED FROM 1.0 s TO 3.0 s ON 2026-08-26, deliberately and
    at the human's instruction, and the reasoning belongs here rather than
    only in the log.

    M2 wrote the 1.0 s bar when a solve was 14-38 ms — a world with ONE
    period. M23 gave the world a clock and M24 set `periods` to twelve, so
    the LP is now twelve times wider, and a `solve()` is a canonical PAIR
    of HiGHS calls (the M3.5 tie-break) rather than one. M23 measured that
    pair at 998 ms and recorded the bar the human approved for the timed
    world as **~3 s**; nobody went back and told this test. The repo
    therefore carried two different bars for the same solve, and the older
    one was left sitting almost exactly on the measurement.

    That is not a hypothetical: at M26 this test failed once inside a full
    suite run at 1.226 s and then passed five times out of five in
    isolation. Measured directly on this machine, the T=12 baseline solve
    runs 818-1121 ms, median 940 — straddling its own threshold, so the
    test was reporting machine load rather than model speed.

    3.0 s is still a real bar, not a rubber stamp: it is roughly three
    times the median, so a genuine slowdown (an accidentally quadratic
    index build, a lost sparsity, a third HiGHS call) still fires it. If
    this test starts failing again, measure the solve before touching the
    number — the whole point of writing this down is that the NEXT person
    to find it red should suspect the model first and the threshold last.
    """
    import time
    w = load(WORLD_FILE)
    t0 = time.perf_counter()
    solver.solve(w)
    elapsed = time.perf_counter() - t0
    assert elapsed < 3.0, (
        f"the baseline solved in {elapsed:.3f} s against a 3.0 s bar. "
        "Measure it before changing this number — see the docstring.")


@pytest.mark.skipif(not WORLD_FILE.exists(), reason="world not built yet")
def test_gulf_oil_reaches_asia_through_hormuz_and_malacca():
    """The kickoff's own sanity check: the baseline should look like the
    real world, with Gulf crude reaching East Asia through Hormuz and
    Malacca. If this stops being true, either the data or the costs have
    drifted somewhere strange."""
    w = load(WORLD_FILE)
    s = solver.solve(w)
    gulf = {"saudi_arabia", "iraq", "iran", "kuwait", "uae", "qatar"}
    asia = {"china", "japan", "south_korea", "southeast_asia", "india"}
    gulf_to_asia = [f for f in s.flows
                    if f["commodity"] == "crude_oil"
                    and f["from"] in gulf and f["to"] in asia]
    assert gulf_to_asia, "no Gulf crude reaches Asia at all"
    moved = sum(f["volume"] for f in gulf_to_asia)
    assert moved > 500, f"only {moved:,.0f} Mt of Gulf crude reaches Asia"
    through_hormuz = sum(f["volume"] for f in gulf_to_asia
                         if "hormuz" in f["chokepoints"])
    assert through_hormuz / moved > 0.8, (
        "most Gulf crude bound for Asia should pass through Hormuz"
    )
    assert any("malacca" in f["chokepoints"] for f in gulf_to_asia), (
        "no Gulf crude reaches Asia via Malacca"
    )


# ======================================================= M3.5: tie-breaking

def test_the_solution_says_whether_ties_were_broken():
    """If the canonical second solve ever silently fails, the solver falls
    back to an arbitrary plan — which is the bug it exists to prevent. It
    has to say so rather than quietly regress."""
    assert solver.solve(load(WORLD_FILE)).tie_broken is True


def test_breaking_ties_does_not_change_the_answer():
    """The tie-break chooses AMONG plans that cost the optimum. It must
    never buy a canonical plan with real money."""
    world = load(WORLD_FILE)
    canonical = solver.solve(world)

    original = solver._break_ties
    try:                      # solve again with the tie-break disabled
        solver._break_ties = lambda *a: (a[-1].x, False)
        raw = solver.solve(world)
    finally:
        solver._break_ties = original

    assert raw.tie_broken is False
    assert canonical.total_cost == pytest.approx(raw.total_cost, abs=1e-9)
    assert canonical.price_at("europe_med", "crude_oil") == pytest.approx(
        raw.price_at("europe_med", "crude_oil"))


def test_a_shock_that_changes_nothing_moves_nothing():
    """THE M3.5 regression test, and the probe that found the bug.

    Closing a lane that carries no cargo cannot matter: the cheapest plan
    did not use it, so the cheapest plan is still available. Before the fix,
    doing this left total cost identical to twelve decimal places and moved
    zero prices, yet still shuffled 73.7 Mt between exactly-tied routes —
    australia/canada LNG to china/japan costs 16.0 whichever way round it
    goes — and the diff reported that as cargo rerouting.

    Runs over EVERY idle lane, not a sample, because the tie that broke it
    was one specific quartet of columns.
    """
    from engine import shock

    world = load(WORLD_FILE)
    base = solver.solve(world)
    carrying = {f["edge"] for f in base.flows}
    idle = sorted(e.id for e in world.edges if e.id not in carrying)
    assert idle, "no idle lanes to probe with"

    offenders = []
    for eid in idle:
        shocked = shock.apply(world, {"name": "null probe", "modifications": [
            {"op": "close_edge", "edge": eid}]})
        after = solver.solve(shocked)
        assert after.total_cost == pytest.approx(base.total_cost, abs=1e-6), (
            f"closing idle lane {eid} changed the total cost"
        )
        moved = sum(abs(r["delta"])
                    for r in shock.diff(base, after).flow_changes)
        if moved > 1e-6:
            offenders.append((eid, moved))
    assert not offenders, (
        "closing lanes that carry nothing still moved cargo — the solver is "
        f"breaking cost ties differently between the two worlds: {offenders[:5]}"
    )


def test_the_canonical_plan_is_stable_under_an_irrelevant_change():
    """The same property on a hand-worked tie. Two routes from A to C cost
    3 apiece; adding a third, more expensive route must not disturb which of
    the two the solver picked."""
    two_ways = [edge("cheap1", "A", "C", cost=3.0),
                edge("cheap2", "A", "C", cost=3.0)]
    w1 = tiny([node("A", produces=10), node("C", consumes=10)], two_ways)
    w2 = tiny([node("A", produces=10), node("C", consumes=10)],
              two_ways + [edge("dear", "A", "C", cost=9.0)])
    s1, s2 = solver.solve(w1), solver.solve(w2)
    assert s1.total_cost == pytest.approx(s2.total_cost)
    assert s1.flow_on("cheap1") == pytest.approx(s2.flow_on("cheap1"))
    assert s1.flow_on("cheap2") == pytest.approx(s2.flow_on("cheap2"))
    assert s2.flow_on("dear") == pytest.approx(0.0)


# ================================================ M3.5: the two-dual price

def test_a_price_is_the_sum_of_both_duals_demand_touches():
    """Demand sets the IN row's right-hand side AND the ceiling on that
    node's shortage, so the price is both duals added. The second term is
    zero everywhere except at a region receiving nothing at all."""
    world = load(WORLD_FILE)
    sol = solver.solve(world)
    for p in sol.prices:
        assert p["price"] == pytest.approx(
            p["dual"] + p["shortage_bound_dual"], abs=1e-9)
        if not p["cut_off"]:
            assert p["shortage_bound_dual"] == pytest.approx(0.0, abs=1e-9)

