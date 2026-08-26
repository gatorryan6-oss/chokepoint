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


# ===================================================================== #
#  M5 — the shock console
# ===================================================================== #

from engine import shock  # noqa: E402

SUEZ = {"modifications": [{"op": "close_chokepoint", "chokepoint": "suez"}]}


@pytest.fixture(scope="module")
def suez_response(client):
    r = client.post("/api/shock", json=SUEZ)
    assert r.status_code == 200
    return r.get_json()


@pytest.fixture(scope="module")
def suez_diff(world, solution):
    scenario = dict(SUEZ, name="test suez")
    shocked = shock.apply(world, scenario)
    return shock.diff(solution, solver.solve(shocked))


def test_shock_endpoint_numbers_are_the_engines(suez_response, suez_diff):
    """The console's report must equal what engine.shock computes directly —
    the endpoint is a pipe, not a second implementation."""
    bill = suez_response["vm"]["report"]["bill"]
    assert bill["before"] == pytest.approx(suez_diff.total_cost_before, abs=0.05)
    assert bill["after"] == pytest.approx(suez_diff.total_cost_after, abs=0.05)
    assert bill["delta"] == pytest.approx(suez_diff.total_cost_delta, abs=0.05)
    top = suez_response["vm"]["report"]["impact"][0]
    engine_top = [e for e in suez_diff.impact if e["extra_cost"] > EPS][0]
    assert top["node"] == engine_top["node"]
    assert top["extra_cost"] == pytest.approx(engine_top["extra_cost"], abs=0.05)


def test_shock_endpoint_marks_restriction_and_monotonicity(suez_response):
    rep = suez_response["vm"]["report"]
    assert rep["is_restriction"] is True
    assert rep["monotonic_ok"] is True


def test_delta_arcs_are_exactly_the_changed_flows(suez_response, suez_diff):
    changed = [r for r in suez_diff.flow_changes
               if abs(r["delta"]) > 1e-6 or r["kind"] == "reversed"]
    arcs = suez_response["vm"]["delta_arcs"]
    assert len(arcs) == len(changed)
    for a in arcs:
        assert a["cls"] in ("up", "down", "rev")
        assert a["path"].startswith("M ")


def test_shocked_panel_carries_before_and_after(suez_response, suez_diff):
    """europe_med crude is the M3 reference number: 6.10 -> 11.12. The
    panel must show both, and the change must come from the Diff."""
    entry = suez_response["vm"]["panel"]["europe_med"]["commodities"]["crude_oil"]
    pc = suez_diff.price_change("europe_med", "crude_oil")
    assert entry["change"]["comparable"] is True
    assert entry["change"]["price_before"] == pytest.approx(pc["before"], abs=0.01)
    assert entry["price"]["price"] == pytest.approx(pc["after"], abs=0.01)


def test_closed_chokepoint_badge_and_reopen_saving(suez_response, suez_diff):
    suez_cp = next(c for c in suez_response["vm"]["chokepoints"]
                   if c["id"] == "suez")
    assert suez_cp["closed"] is True and suez_cp["level"] == "closed"
    panel = suez_response["vm"]["chokepoint_panel"]["suez"]
    cc = suez_diff.chokepoint_change("suez")
    assert panel["change"]["reopen_saving"] == pytest.approx(
        cc["rent_after"], abs=0.01)
    assert "cp-closed" in suez_response["svg"]["chokepoints"]


def test_shock_svg_layers_are_server_rendered(suez_response):
    """The map stays server-generated SVG in every state: the endpoint
    hands back rendered layers, and their arc count matches the data."""
    svg = suez_response["svg"]
    assert svg["arcs"].count("<path") == len(suez_response["vm"]["arcs"])
    assert svg["delta_arcs"].count("<path") == len(
        suez_response["vm"]["delta_arcs"])
    assert 'class="arc darc d-' in svg["delta_arcs"]
    assert svg["nodes"].count('class="node') >= 31


def test_shock_leaves_the_baseline_untouched(client, suez_response, solution):
    """apply() purity, observed at the HTTP layer: after any number of
    shocks, the baseline endpoints still answer with baseline numbers."""
    base = client.get("/api/solution").get_json()
    assert base["total_cost"] == pytest.approx(solution.total_cost)
    page = client.get("/").data.decode("utf-8")
    assert IDENTITY_MARKER in page


def test_shock_endpoint_refuses_bad_scenarios_loudly(client):
    r = client.post("/api/shock", json={"modifications": []})
    assert r.status_code == 400
    assert "empty" in r.get_json()["error"]
    r = client.post("/api/shock", json={"modifications": [
        {"op": "close_chokepoint", "chokepoint": "suez_canal"}]})
    assert r.status_code == 400
    assert "Did you mean" in r.get_json()["error"]


def test_scenario_list_and_get(client):
    stems = {s["stem"] for s in
             client.get("/api/scenarios").get_json()["scenarios"]}
    assert "suez_closed" in stems and "hormuz_closed" in stems
    one = client.get("/api/scenarios/suez_closed").get_json()
    assert one["modifications"] == SUEZ["modifications"]
    assert client.get("/api/scenarios/no_such_file").status_code == 404
    assert client.get("/api/scenarios/..%2Fdata%2Fworld").status_code in (400, 404)


def test_scenario_save_roundtrip(client):
    """Save writes a file engine.shock itself can read; overwriting needs
    an explicit flag; a scenario that would not apply is refused unsaved."""
    stem = "test_console_scratch"
    path = ROOT / "scenarios" / f"{stem}.json"
    try:
        body = {"name": "console scratch", "modifications":
                [{"op": "close_chokepoint", "chokepoint": "panama"}]}
        r = client.post(f"/api/scenarios/{stem}", json=body)
        assert r.status_code == 200 and path.exists()
        # the saved file is valid engine format
        s = shock.load_scenario(path)
        world = load(ROOT / "data" / "world.json")
        assert shock.plan(world, s)
        # a second save without the flag is refused
        r2 = client.post(f"/api/scenarios/{stem}", json=body)
        assert r2.status_code == 409 and r2.get_json()["exists"]
        r3 = client.post(f"/api/scenarios/{stem}",
                         json=dict(body, overwrite=True))
        assert r3.status_code == 200
    finally:
        if path.exists():
            path.unlink()


def test_scenario_save_refuses_invalid_content(client):
    stem = "test_console_invalid"
    path = ROOT / "scenarios" / f"{stem}.json"
    r = client.post(f"/api/scenarios/{stem}", json={
        "modifications": [{"op": "explode", "chokepoint": "suez"}]})
    assert r.status_code == 400
    assert not path.exists(), "a scenario that cannot apply must not be saved"
    r2 = client.post("/api/scenarios/bad name!", json={
        "modifications": SUEZ["modifications"]})
    assert r2.status_code in (400, 404)


def test_mapview_is_flask_free():
    """mapview sits with the presentation layer but must stay importable
    headless — it is (world, solution) -> geometry, nothing more."""
    src = (ROOT / "mapview.py").read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+flask", src, re.M), (
        "mapview.py must not import Flask"
    )


# ===================================================================== #
#  M15 — the console reaches the contest, and the panel decomposes it
# ===================================================================== #

CONTESTED = {"modifications": [
    {"op": "scale_capacity", "chokepoint": "hormuz", "factor": 0.1578},
    {"op": "contest_chokepoint", "chokepoint": "hormuz", "severity": 1.0}]}


@pytest.fixture(scope="module")
def contested_response(client):
    r = client.post("/api/shock", json=CONTESTED)
    assert r.status_code == 200, r.get_data(as_text=True)
    return r.get_json()


def test_the_console_pipe_reproduces_the_cli_for_a_contest(contested_response,
                                                           world, solution):
    """The console is a CLIENT of the engine, never a second implementation
    (M5). A contest goes through the same plan -> apply -> solve -> diff, so
    the browser's bill must equal what engine.shock computes directly — the
    M14 backtest numbers, to the digit."""
    scenario = dict(CONTESTED, name="contested backtest")
    shocked = shock.apply(world, scenario)
    d = shock.diff(solution, solver.solve(shocked))
    bill = contested_response["vm"]["report"]["bill"]
    assert bill["after"] == pytest.approx(d.total_cost_after, abs=0.05)
    assert bill["before"] == pytest.approx(d.total_cost_before, abs=0.05)


def test_the_contested_panel_decomposes_rent_from_premium(contested_response):
    """THE M15 REQUIREMENT. The cost of passage is two different KINDS of
    number and the panel must keep them apart: the congestion rent is the
    solver's dual (scarcity, discovered by solving) and the war-risk premium
    is curated data (fear, handed to the solver). Shown as one figure they
    would be untraceable.

    Every number checked here is computed in mapview.py — the browser
    formats and reveals, it never does the arithmetic (the M4 rule)."""
    panel = contested_response["vm"]["chokepoint_panel"]["hormuz"]
    assert panel["contested"] is True
    assert panel["contested_severity"] == pytest.approx(1.0)
    assert panel["contest_note"], "a contested panel must name the mechanism"

    rows = {r["commodity"]: r for r in panel["cost_of_passage"]}
    assert set(rows) == {"crude_oil", "lng", "grain"}
    world_premium = load(ROOT / "data" / "world.json").war_risk_premium
    for c, row in rows.items():
        # the premium is the DATA, at this severity
        assert row["premium"] == pytest.approx(world_premium[c], abs=1e-3)
        # the rent is the DUAL, and it is the same queue for every commodity
        assert row["rent"] == pytest.approx(panel["congestion_rent"], abs=1e-6)
        # and the decomposition adds up, computed in mapview not in JS
        assert row["total"] == pytest.approx(row["rent"] + row["premium"],
                                             abs=1e-3)
    # LNG pays far more than crude to cross — the asymmetry the whole phase
    # turns on, visible on the panel.
    assert rows["lng"]["premium"] > 5 * rows["crude_oil"]["premium"]


def test_an_uncontested_chokepoint_panel_is_unchanged(vm, contested_response):
    """The baseline is never contested, so M15 must add nothing to it —
    and a contest on one strait must not decorate another."""
    for panel in vm["chokepoint_panel"].values():
        assert panel["contested"] is False
        assert "cost_of_passage" not in panel
    suez = contested_response["vm"]["chokepoint_panel"]["suez"]
    assert suez["contested"] is False


def test_the_premium_explainer_reaches_the_view_model(vm):
    """The wording lives in engine/solve.py so the CLI and the console
    cannot drift apart, and it must say which number is a dual and which is
    data — that distinction IS the panel's job."""
    from engine.solve import PREMIUM_EXPLAINER
    assert vm["explainers"]["premium"] == PREMIUM_EXPLAINER
    assert "not a dual" in PREMIUM_EXPLAINER


def test_the_report_action_names_the_premium(contested_response):
    """The 'what changed' block must show the premium the scenario applied,
    not just say the strait was contested."""
    actions = contested_response["vm"]["report"]["actions"]
    contest = [a for a in actions if "CONTESTED" in a]
    assert contest, f"no contest action in the report: {actions}"
    assert "104" in contest[0], (
        f"the action line does not carry the LNG premium: {contest[0]}")


def test_a_contest_scenario_round_trips_through_save_and_load(client):
    """M15: save validates through plan() as always, and the saved file must
    be one the engine itself can read back — the new op included."""
    stem = "test_console_contest"
    path = ROOT / "scenarios" / f"{stem}.json"
    try:
        body = {"name": "console contest", "modifications":
                CONTESTED["modifications"]}
        r = client.post(f"/api/scenarios/{stem}", json=body)
        assert r.status_code == 200 and path.exists()
        s = shock.load_scenario(path)
        world = load(ROOT / "data" / "world.json")
        actions = shock.plan(world, s)
        kinds = {a["kind"] for a in actions}
        assert "chokepoint_contest" in kinds, (
            f"the saved contest did not survive the round trip: {kinds}")
        # and loading it back through the API returns the same modifications
        got = client.get(f"/api/scenarios/{stem}").get_json()
        assert got["modifications"] == CONTESTED["modifications"]
    finally:
        if path.exists():
            path.unlink()


def test_the_shipped_contested_backtest_loads_from_the_picker(client):
    """The M15 checkpoint: loading hormuz_2026_contested.json from the
    console's scenario picker must reproduce M14's numbers."""
    listed = client.get("/api/scenarios").get_json()
    stems = {s["stem"] if isinstance(s, dict) else s
             for s in (listed["scenarios"] if isinstance(listed, dict)
                       else listed)}
    assert "hormuz_2026_contested" in stems, (
        f"the contested backtest is not in the picker: {sorted(stems)}")
    got = client.get("/api/scenarios/hormuz_2026_contested").get_json()
    r = client.post("/api/shock", json={"modifications": got["modifications"]})
    assert r.status_code == 200
    vm = r.get_json()["vm"]
    assert vm["chokepoint_panel"]["hormuz"]["contested"] is True
    # M14: LNG stops crossing entirely. AMENDED AT M19.5: grain is BACK in
    # the strait — with crude's elastic margin valued at 760/t, untranched
    # grain (still worth the full penalty) outbids it for ceiling slots,
    # which also happens to be what reality did (Gulf grain imports never
    # stopped in 2026; M14 listed the old -100% grain row as a known
    # wrong). The claim that survives every re-scoring is that no LNG
    # crosses.
    lanes = vm["chokepoint_panel"]["hormuz"]["lanes"]
    assert all(l["commodity"] != "lng" for l in lanes), (
        "LNG is crossing a contested, throttled Hormuz: "
        f"{[(l['commodity'], l['volume']) for l in lanes]}")
    assert any(l["commodity"] == "crude_oil" for l in lanes)


# ===================================================== M21: shortage's face

def _shock_2022(client):
    got = client.get("/api/scenarios/europe_2022_gas").get_json()
    r = client.post("/api/shock", json={"modifications": got["modifications"]})
    assert r.status_code == 200
    return r.get_json()["vm"]


def test_the_bill_can_be_taken_apart_into_rent_and_freight(client):
    """M24: most of the bill is now RENT on stock nobody is authorised to
    touch — 57% of the baseline — and it is a CONSTANT, so it dilutes every
    percentage the console prints without ever being what a shock moved.
    The view model therefore carries the decomposition, and this reads it
    (the M4 rule: every on-screen number starts life in mapview.py).

    The freight halves are the pre-clock answers exactly: 13,008.5 for the
    baseline and 13,502.4 for suez_closed, which is what the M24 neutrality
    table measured to 1e-09. The console does not display these yet —
    putting the clock on screen is M27 — but they exist rather than the
    screen quietly halving every percentage."""
    r = client.post("/api/shock", json=SUEZ)
    assert r.status_code == 200
    vm = r.get_json()["vm"]
    bill = vm["report"]["bill"]
    rent = bill["carrying_charge"]
    assert rent > 0, "the dataset holds tanks but the bill shows no rent"
    # 0.15 rather than 0.05: the view model rounds each figure to a tenth,
    # so a difference of two rounded numbers can sit a tenth off a rounded
    # difference. The exact pins below are what actually hold this down.
    assert bill["freight_before"] == pytest.approx(bill["before"] - rent,
                                                   abs=0.15)
    assert bill["freight_after"] == pytest.approx(bill["after"] - rent,
                                                  abs=0.15)
    assert bill["freight_before"] == pytest.approx(13008.5, abs=0.1)
    assert bill["freight_after"] == pytest.approx(13502.4, abs=0.1)
    # the delta is the same either way — the rent cancels — but the
    # PERCENTAGE is not, and the freight one is the honest number
    assert bill["freight_pct"] > bill["pct"], (
        "the freight percentage must be larger than the rent-diluted one; "
        "if they are equal the decomposition is not being applied")
    assert bill["freight_pct"] == pytest.approx(3.8, abs=0.05)


def test_the_2022_backtest_loads_from_the_picker(client):
    """The M21 checkpoint's picker half: loading europe_2022_gas.json from
    the console must reproduce M20's numbers to the digit."""
    listed = client.get("/api/scenarios").get_json()
    stems = {s["stem"] if isinstance(s, dict) else s
             for s in (listed["scenarios"] if isinstance(listed, dict)
                       else listed)}
    assert "europe_2022_gas" in stems
    vm = _shock_2022(client)
    # AMENDED AT M24, and the amendment is the whole of the arithmetic.
    # M20/M21 pinned this bill at 21,849.3 on a world with no tanks in it.
    # The dataset now carries the world's crude and grain stocks, and the
    # bill therefore includes the rent on them: 17,440.45 a year, a
    # CONSTANT that no scenario without an `authorize_drawdown` can move.
    # 21,849.3 + 17,440.45 = 39,289.8, and the freight half of the bill is
    # unchanged to 4e-12 — which is the clock's neutrality prediction
    # holding at the console rather than only in the engine.
    assert vm["report"]["bill"]["after"] == pytest.approx(39289.8, abs=0.1)
    assert vm["report"]["bill"]["after"] - 17440.45 == pytest.approx(
        21849.3, abs=0.1), (
        "the freight half of the 2022 bill moved. The tanks were supposed "
        "to add a constant and nothing else — a real change here is a bug "
        "in the clock, not a finding.")
    assert vm["report"]["shortage"]["after"] == pytest.approx(28.9, abs=0.1)


def test_the_node_panel_carries_the_tranche_composition(client):
    """M21: 'japan goes short 12.8 Mt' must decompose on the panel into
    'the captive core was fed; the switchable slice went unserved' — every
    number computed in mapview.py, where this test reads it."""
    vm = _shock_2022(client)
    lng = vm["panel"]["japan"]["commodities"]["lng"]
    by_label = {t["tranche"]: t for t in lng["tranches"]}
    assert set(by_label) == {"captive core", "switchable"}
    core, switch = by_label["captive core"], by_label["switchable"]
    assert core["unmet"] < 0.05
    assert core["served"] == pytest.approx(core["demand"], abs=0.05)
    assert switch["unmet"] == pytest.approx(12.8, abs=0.2)
    assert switch["value"] < core["value"], (
        "the panel's tranche rows must arrive in canonical descending-"
        "value order — the captive core first")


def test_the_report_names_the_unserved_tranches(client):
    """M21: the who-goes-without table in the impact report carries the
    tranche composition for every new shortage row."""
    vm = _shock_2022(client)
    rows = {s["node"]: s for s in vm["report"]["shortage"]["new"]}
    assert "japan" in rows and "south_korea" in rows
    jp = {t["tranche"]: t for t in rows["japan"]["tranches"]}
    assert jp["switchable"]["unmet"] > 12.0
    assert jp["captive core"]["unmet"] < 0.05


def test_the_tranche_explainer_reaches_both_view_models(client):
    """The wording that distinguishes tranche values (data) from duals is
    load-bearing and lives in engine/solve.py so the CLI and the console
    cannot drift — the M15 rule, applied to the M21 explainer."""
    from engine.solve import TRANCHE_EXPLAINER
    base = client.get("/api/map").get_json()
    assert base["explainers"]["tranche"] == TRANCHE_EXPLAINER
    vm = _shock_2022(client)
    assert vm["report"]["explainers"]["tranche"] == TRANCHE_EXPLAINER
    assert "DATA, not a dual" in TRANCHE_EXPLAINER
