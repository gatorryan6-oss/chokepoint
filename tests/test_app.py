"""tests/test_app.py — M4: the map, tested as data.

The map's whole design is that everything on screen exists as structured
data first (mapview.view_model), and the SVG/JS layer only formats it. So
these tests read the view model and the rendered page, and check that what
the browser would show equals what the engine computed — the same standard
the CLI reports were held to.
"""
import math
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import mapview  # noqa: E402
from engine import solver  # noqa: E402
from engine.world import load  # noqa: E402

IDENTITY_MARKER = "Chokepoint · world trade network"
EPS = 1e-9


@pytest.fixture(scope="module")
def world():
    return load(ROOT / "data" / "world.json")


@pytest.fixture(scope="module")
def solution(world):
    return solver.solve(world)


@pytest.fixture(scope="module")
def vm(world, solution):
    return mapview.view_model(world, solution, solve_ms=1.0)


@pytest.fixture(scope="module")
def client():
    import app
    return app.app.test_client()


# ---------------------------------------------------------------- the page
def test_page_serves_with_identity_marker(client):
    r = client.get("/")
    assert r.status_code == 200
    body = r.data.decode("utf-8")
    assert IDENTITY_MARKER in body
    assert "<svg" in body


def test_page_draws_every_flow_and_only_real_flows(client, solution):
    body = client.get("/").data.decode("utf-8")
    n_arcs = len(re.findall(r'class="arc ', body))
    assert n_arcs == len(solution.flows), (
        f"the page draws {n_arcs} arcs but the solution has "
        f"{len(solution.flows)} flows — the map must draw exactly what the "
        "solver returned, no more, no less"
    )


def test_page_explains_the_dual_wherever_prices_appear(client):
    """Kickoff §2: the interface explains what a dual is, in one sentence,
    wherever one is shown. The explainer ships in the page's data and the
    panel shows it whenever a price is on screen."""
    body = client.get("/").data.decode("utf-8")
    assert "DUAL VALUE" in body
    assert "congestion rent" in body.lower()


def test_api_solution_is_the_engines_solution(client, solution):
    data = client.get("/api/solution").get_json()
    assert data["total_cost"] == pytest.approx(solution.total_cost)
    assert len(data["flows"]) == len(solution.flows)
    assert len(data["prices"]) == len(solution.prices)
    # the raw duals ride along, so any number on screen is traceable
    assert len(data["duals"]) == len(solution.duals)


def test_api_map_matches_what_the_page_embeds(client, vm):
    data = client.get("/api/map").get_json()
    assert len(data["arcs"]) == len(vm["arcs"])
    assert data["meta"]["total_cost"] == vm["meta"]["total_cost"]


# ------------------------------------------------------------ the view model
def test_every_arc_is_a_flow_with_positive_volume(vm, solution):
    assert len(vm["arcs"]) == len(solution.flows)
    for a in vm["arcs"]:
        assert a["volume"] > 0
        assert a["path"].startswith("M ")


def test_arc_widths_grow_with_volume(vm):
    arcs = sorted(vm["arcs"], key=lambda a: a["volume"])
    assert arcs[-1]["width"] == pytest.approx(mapview.MAX_ARC_WIDTH), (
        "the biggest flow on the map must get the maximum width"
    )
    for smaller, bigger in zip(arcs, arcs[1:]):
        assert smaller["width"] <= bigger["width"] + EPS


def test_arcs_route_through_their_chokepoints(world, solution):
    """The schematic's core claim: a flow's arc passes through the straits
    the lane actually uses, at the chokepoints' own dataset coordinates
    (within the small per-commodity offset that separates parallel lanes)."""
    checked = 0
    for f in solution.flows:
        if not f["chokepoints"]:
            continue
        points = mapview.arc_points(world, f)
        interior = points[1:-1]
        for cp_id in f["chokepoints"]:
            cx, cy = mapview._px(world.chokepoint(cp_id).xy)
            nearest = min(math.hypot(px - cx, py - cy)
                          for px, py in interior)
            assert nearest <= max(abs(o) for o in
                                  mapview.LANE_OFFSET.values()) + EPS, (
                f"flow on {f['edge']} claims to pass {cp_id} but its arc "
                f"misses that chokepoint's position by {nearest:.1f}px"
            )
            checked += 1
    assert checked > 0, "no chokepoint-routed flows were checked at all"


def test_backward_flows_visit_chokepoints_in_reverse_order(world, solution):
    """An edge's chokepoint list is in transit order from its `from` end;
    a flow the solver sent the other way must visit them reversed."""
    flow = next((f for f in solution.flows
                 if len(f["chokepoints"]) >= 2), None)
    if flow is None:
        pytest.skip("no multi-chokepoint flow in the baseline")
    edge = world.edge(flow["edge"])
    expected = list(edge.chokepoints)
    if flow["direction"] == "backward":
        expected = expected[::-1]
    points = mapview.arc_points(world, flow)
    # match each interior waypoint back to the chokepoint it sits on
    interior = points[1:-1]
    visited = []
    for px, py in interior:
        for cp in world.chokepoints:
            cx, cy = mapview._px(cp.xy)
            if math.hypot(px - cx, py - cy) <= 6.0:
                visited.append(cp.id)
    assert visited == expected


def test_display_nudges_move_dots_and_arcs_together(world, solution):
    """The legibility nudges are display-only, but they must apply to arc
    endpoints and node dots ALIKE — a lane that visibly misses its own
    port would read as a data error."""
    vm = mapview.view_model(world, solution)
    pos = {n["id"]: (n["x"], n["y"]) for n in vm["nodes"]}
    for f in solution.flows[:20]:
        points = mapview.arc_points(world, f)
        for end, nid in ((points[0], f["from"]), (points[-1], f["to"])):
            nx, ny = pos[nid]
            assert math.hypot(end[0] - nx, end[1] - ny) < 0.6, (
                f"arc for {f['edge']} ends {end} but node {nid} is drawn "
                f"at {(nx, ny)}"
            )


def test_panel_numbers_are_the_solvers_numbers(vm, world, solution):
    """Spot-check the click-through balance sheet against the Solution:
    production used, consumption, price. The panel must never do its own
    arithmetic beyond rounding."""
    used = {(r["node"], r["commodity"]): r["volume"]
            for r in solution.production_used}
    price = {(r["node"], r["commodity"]): r["price"]
             for r in solution.prices}
    for nid in ("china", "united_states", "saudi_arabia"):
        panel = vm["panel"][nid]
        node = world.node(nid)
        for c, entry in panel["commodities"].items():
            assert entry["production_used"] == pytest.approx(
                used.get((nid, c), 0.0), abs=0.01)
            assert entry["consumption"] == pytest.approx(
                node.consumption.get(c, 0.0), abs=0.01)
            if entry["price"] is not None and entry["price"]["determinate"]:
                assert entry["price"]["price"] == pytest.approx(
                    price[(nid, c)], abs=0.01)


def test_panel_never_shows_an_indeterminate_price_as_a_number(vm, solution):
    """The M2 rule carried onto the screen: where a node has no demand, the
    dual is a range and any point in it is fiction. The panel data must
    keep the flag so the page can refuse to print it."""
    flags = {(p["node"], p["commodity"]): p["determinate"]
             for p in solution.prices}
    seen_indeterminate = 0
    for nid, panel in vm["panel"].items():
        for c, entry in panel["commodities"].items():
            if entry["price"] is None:
                continue
            assert entry["price"]["determinate"] == flags[(nid, c)]
            if not entry["price"]["determinate"]:
                seen_indeterminate += 1
    assert seen_indeterminate > 0, (
        "the baseline has nodes with no demand for some commodity, so the "
        "panel data should carry at least one indeterminate price flag"
    )


def test_panel_prices_carry_both_duals(vm):
    """A price is dual + shortage_bound_dual (M3.5). The panel must carry
    both parts so the number on screen can be taken apart."""
    for panel in vm["panel"].values():
        for entry in panel["commodities"].values():
            p = entry["price"]
            if p is None or not p["determinate"]:
                continue
            assert p["price"] == pytest.approx(
                p["dual"] + p["shortage_bound_dual"], abs=0.01)


def test_chokepoint_badges_match_utilizations(vm, solution):
    utils = {u["chokepoint"]: u for u in solution.utilizations}
    assert len(vm["chokepoints"]) == len(utils)
    for cp in vm["chokepoints"]:
        u = utils[cp["id"]]
        assert cp["utilization"] == pytest.approx(u["utilization"], abs=1e-3)
        assert cp["congestion_rent"] == pytest.approx(
            u["congestion_rent"], abs=1e-3)


def test_idle_chokepoint_carries_its_expected_note(vm):
    """Panama sits at 0% because its real traffic is cargo this model does
    not carry (M2 deferral) — the page must say so, or 0% reads as a bug."""
    panama = vm["chokepoint_panel"]["panama"]
    if panama["used"] <= EPS:
        assert panama["note"], "an idle chokepoint must explain itself"
    busy = vm["chokepoint_panel"]["hormuz"]
    assert busy["note"] is None


def test_mapview_is_flask_free():
    """mapview sits with the presentation layer but must stay importable
    headless — it is (world, solution) -> geometry, nothing more."""
    src = (ROOT / "mapview.py").read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+flask", src, re.M), (
        "mapview.py must not import Flask"
    )
