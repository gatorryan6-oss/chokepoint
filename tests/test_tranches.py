"""Unit tests for M17 — tranched demand, on worlds small enough to check
by hand.

The mechanism this phase exists for: split a node's demand into tranches
with different per-tonne values, so the LP can serve some of a nation's
demand through a squeeze or a premium while dropping the rest — "some paid,
most did not" as something the solver can CHOOSE, instead of the bang-bang
rationing M14 measured.

The price identity these tests pin was re-derived by probe against the
installed scipy 1.18.1 before the engine was touched (the M0 hard rule):

    price = dual(IN row) + sum_k share_k * upper_dual(tranche_k)

agreeing with perturb-and-resolve in every regime a tranche can be in.

Run: python -m pytest tests/test_tranches.py -q
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver  # noqa: E402
from engine.world import Chokepoint, Edge, Node, World  # noqa: E402

P = solver.SHORTAGE_PENALTY

# The worked example used throughout: a buyer whose demand is 30% captive
# core (worth 100/t to its buyer — think Japanese power plants) and 70%
# switchable (worth 8/t — buyers with a cheaper alternative fuel).
CORE_SWITCH = [{"label": "captive core", "share": 0.3, "value": 100.0},
               {"label": "switchable", "share": 0.7, "value": 8.0}]


def node(nid, produces=0.0, consumes=0.0, tranches=None):
    return Node(id=nid, name=nid, xy=(0, 0),
                production={"crude_oil": produces},
                consumption={"crude_oil": consumes},
                tranches={"crude_oil": tranches} if tranches else {})


def edge(eid, frm, to, cost, capacity=None, chokepoints=()):
    return Edge(id=eid, frm=frm, to=to, cost=cost, capacity=capacity,
                chokepoints=list(chokepoints), commodities=["crude_oil"],
                mode="sea", distance_km=cost * 1000)


def tiny(nodes, edges, chokepoints=(), premium=None):
    return World(commodities=["crude_oil"], nodes=list(nodes),
                 edges=list(edges), chokepoints=list(chokepoints), raw={},
                 war_risk_premium=premium or {})


# ------------------------------------------------- the headline mechanism
def test_a_binding_squeeze_drops_the_switchable_tranche_first():
    """Capacity for 3 of the 10 demanded. The LP must fill the captive core
    (worth 100/t) and leave the switchable buyers (worth 8/t) unserved —
    partial rationing, not bang-bang."""
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=CORE_SWITCH)],
             [edge("AC", "A", "C", cost=5.0, chokepoints=["strait"])],
             [Chokepoint(id="strait", name="strait", xy=(0, 0),
                         capacity=3.0)])
    s = solver.solve(w)
    assert s.flow_on("AC") == pytest.approx(3.0)
    assert s.shortage_at("C", "crude_oil") == pytest.approx(7.0)
    detail = {t["tranche"]: t for t in
              s.shortage_detail_at("C", "crude_oil")}
    assert detail["captive core"]["unmet"] == pytest.approx(0.0, abs=1e-9)
    assert detail["captive core"]["served"] == pytest.approx(3.0)
    assert detail["switchable"]["unmet"] == pytest.approx(7.0)


def test_the_rationing_flips_when_the_values_flip():
    """Same squeeze, but now the LARGE tranche is the valuable one. The
    shortfall must land on the small cheap tranche first and only then eat
    into the big one — the allocation follows the values, not the labels
    or the layout (the M12 pattern: pin the flip both ways round)."""
    flipped = [{"label": "industry", "share": 0.7, "value": 100.0},
               {"label": "flex", "share": 0.3, "value": 8.0}]
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=flipped)],
             [edge("AC", "A", "C", cost=5.0, chokepoints=["strait"])],
             [Chokepoint(id="strait", name="strait", xy=(0, 0),
                         capacity=3.0)])
    s = solver.solve(w)
    detail = {t["tranche"]: t for t in
              s.shortage_detail_at("C", "crude_oil")}
    assert detail["flex"]["unmet"] == pytest.approx(3.0), (
        "the cheap tranche must be dropped entirely first")
    assert detail["industry"]["unmet"] == pytest.approx(4.0), (
        "only the remainder of the shortfall may reach the valuable tranche")
    assert detail["industry"]["served"] == pytest.approx(3.0)


def test_a_premium_prices_out_the_switchable_tranche_but_not_the_core():
    """THE phase's mechanism in miniature: nothing is throttled — the
    strait is wide open — but a war-risk premium of 10/t makes delivery
    cost 15/t. The switchable buyers (worth 8/t) stop buying; the captive
    core (worth 100/t) pays the fear and keeps sailing. Some paid, most
    did not."""
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=CORE_SWITCH)],
             [edge("AC", "A", "C", cost=5.0, chokepoints=["strait"])],
             [Chokepoint(id="strait", name="strait", xy=(0, 0),
                         capacity=100.0)],
             premium={"crude_oil": 10.0})
    base = solver.solve(w)
    assert base.shortage_at("C", "crude_oil") == pytest.approx(0.0), (
        "uncontested, freight is 5/t and even the switchable tranche "
        "(worth 8/t) is worth serving")

    contested = shock.apply(w, {"name": "contest", "modifications": [
        {"op": "contest_chokepoint", "chokepoint": "strait",
         "severity": 1.0}]})
    s = solver.solve(contested)
    assert s.flow_on("AC") == pytest.approx(3.0), (
        "only the captive core's 3 Mt should still sail at 15/t delivered")
    detail = {t["tranche"]: t for t in
              s.shortage_detail_at("C", "crude_oil")}
    assert detail["captive core"]["served"] == pytest.approx(3.0)
    assert detail["switchable"]["unmet"] == pytest.approx(7.0)
    # And the price is the pro-rata marginal tonne: 30% of it is served
    # core demand at the contested freight, 70% is switchable demand that
    # goes (voluntarily) unmet at its own value.
    assert s.price_at("C", "crude_oil") == pytest.approx(
        0.3 * 15.0 + 0.7 * 8.0)


# ------------------------------------------------- the price identity
def test_cutoff_price_is_the_weighted_average_of_tranche_values():
    """Cut off completely, a tranched node prices at what its buyers would
    have paid — the share-weighted average of the tranche values — instead
    of a flat penalty. And the record's own identity still holds: the
    price IS dual + shortage_bound_dual, both the solver's numbers."""
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=CORE_SWITCH)],
             [edge("AC", "A", "C", cost=5.0, capacity=None)],
             [])
    cut = shock.apply(w, {"name": "cut", "modifications": [
        {"op": "close_edge", "edge": "AC"}]})
    s = solver.solve(cut)
    rec = next(p for p in s.prices if p["node"] == "C")
    assert rec["cut_off"] is True
    assert rec["price"] == pytest.approx(0.3 * 100.0 + 0.7 * 8.0)
    assert rec["price"] == pytest.approx(
        rec["dual"] + rec["shortage_bound_dual"])


def test_verify_prices_agrees_on_a_tranched_world():
    """The referee, unchanged: verify_prices perturbs via scale_demand,
    which scales every tranche with the demand — exactly the pro-rata
    tonne the reported price answers for. Measured and reported must
    agree, with no kinks, on both the premium world and the cut-off
    world."""
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=CORE_SWITCH)],
             [edge("AC", "A", "C", cost=5.0, chokepoints=["strait"])],
             [Chokepoint(id="strait", name="strait", xy=(0, 0),
                         capacity=100.0)],
             premium={"crude_oil": 10.0})
    contested = shock.apply(w, {"name": "contest", "modifications": [
        {"op": "contest_chokepoint", "chokepoint": "strait",
         "severity": 1.0}]})
    for world in (w, contested):
        for check in shock.verify_prices(world):
            assert check["agrees"], check
            assert not check["kink"], check


# ------------------------------------------------- shares follow demand
def test_scale_demand_scales_every_tranche_with_the_demand():
    """Tranches are SHARES of demand, so a scaled demand scales every
    slice and the values stay put — a bigger (or smaller) appetite, the
    same willingness to pay."""
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=CORE_SWITCH)],
             [edge("AC", "A", "C", cost=5.0, chokepoints=["strait"])],
             [Chokepoint(id="strait", name="strait", xy=(0, 0),
                         capacity=3.0)])
    halved = shock.apply(w, {"name": "half", "modifications": [
        {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
         "factor": 0.5}]})
    s = solver.solve(halved)
    detail = {t["tranche"]: t for t in
              s.shortage_detail_at("C", "crude_oil")}
    assert detail["captive core"]["demand"] == pytest.approx(1.5)
    assert detail["switchable"]["demand"] == pytest.approx(3.5)
    assert detail["captive core"]["value"] == pytest.approx(100.0)
    assert detail["switchable"]["value"] == pytest.approx(8.0)
    # capacity 3 against demand 5: the shortfall of 2 still lands on the
    # switchable slice first
    assert detail["switchable"]["unmet"] == pytest.approx(2.0)
    assert detail["captive core"]["unmet"] == pytest.approx(0.0, abs=1e-9)


# ------------------------------------------------- the records
def test_tranched_demand_reports_served_rows_too():
    """'The captive core was fed' is half the story, so explicitly
    tranched demand gets ALL its tranche rows — served ones included —
    while untranched demand stays economical and appears only where it
    actually goes short."""
    w = tiny([node("A", produces=20),
              node("C", consumes=10, tranches=CORE_SWITCH),
              node("D", consumes=5)],
             [edge("AC", "A", "C", cost=5.0),
              edge("AD", "A", "D", cost=5.0)])
    s = solver.solve(w)
    assert s.shortages == []
    assert len(s.shortage_detail_at("C", "crude_oil")) == 2, (
        "tranched demand reports every tranche, even fully served")
    assert s.shortage_detail_at("D", "crude_oil") == [], (
        "untranched, fully served demand needs no detail row")


def test_diff_carries_the_tranche_composition():
    """The Diff gains a detail view beside the aggregate: which tranche
    the shortage delta landed on."""
    w = tiny([node("A", produces=20), node("C", consumes=10,
                                           tranches=CORE_SWITCH)],
             [edge("AC", "A", "C", cost=5.0, chokepoints=["strait"])],
             [Chokepoint(id="strait", name="strait", xy=(0, 0),
                         capacity=100.0)],
             premium={"crude_oil": 10.0})
    before = solver.solve(w)
    contested = shock.apply(w, {"name": "contest", "modifications": [
        {"op": "contest_chokepoint", "chokepoint": "strait",
         "severity": 1.0}]})
    after = solver.solve(contested)
    d = shock.diff(before, after)
    rec = next(r for r in d.shortage_detail_changes
               if r["node"] == "C" and r["tranche"] == "switchable")
    assert rec["before"] == pytest.approx(0.0, abs=1e-9)
    assert rec["after"] == pytest.approx(7.0)
    assert rec["delta"] == pytest.approx(7.0)
    core = next(r for r in d.shortage_detail_changes
                if r["node"] == "C" and r["tranche"] == "captive core")
    assert core["after"] == pytest.approx(0.0, abs=1e-9)
    assert core["served_after"] == pytest.approx(3.0)
    assert "shortage_detail_changes" in d.as_dict()
