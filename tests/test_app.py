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
    # widths are rounded to 2dp on the record, so two near-equal volumes
    # can round into a one-hundredth inversion; the quantum is allowed,
    # a real inversion is not (M31: the seasonal flow set produced the
    # first such pair, 1.39 vs 1.40 on volumes ~0.3% apart).
    for smaller, bigger in zip(arcs, arcs[1:]):
        assert smaller["width"] <= bigger["width"] + 0.01 + EPS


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
    # match each interior waypoint back to the chokepoint it sits on. A
    # cargo with its own lane through a strait sits LANE_OFFSET to the side
    # on purpose (M83); M93's first multi-strait flow is grain, the first
    # time this test met one that is not drawn down the middle.
    reach = 6.0 + abs(mapview.LANE_OFFSET[flow["commodity"]])
    interior = points[1:-1]
    visited = []
    for px, py in interior:
        for cp in world.chokepoints:
            cx, cy = mapview._px(cp.xy)
            if math.hypot(px - cx, py - cy) <= reach:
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
    # AMENDED at M83: each band now has a casing (a field-coloured outline)
    # under it, so the layer holds two paths per flow. What must equal the
    # data is the BANDS; the casings must match them one for one.
    n = len(suez_response["vm"]["arcs"])
    assert svg["arcs"].count('class="arc ') == n
    assert svg["arcs"].count('class="casing ') == n
    assert svg["arcs"].count("<path") == 2 * n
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
    # M101: the scenario file also shuts the SUMED pipeline by name (a lane
    # of its own since the Red Sea ending went in); SUEZ here is the bare
    # canal closure the older tests post.
    assert one["modifications"][0] == SUEZ["modifications"][0]
    assert {"op": "close_edge", "edge": "saudi_red_sea__europe_med__pipe"} \
        in one["modifications"]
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
    # M98: `freight_before` is the baseline less the BASELINE's rent. This
    # test used to subtract the shocked rent from both, which agreed with
    # the bug it should have caught.
    import app as flask_app
    base = flask_app._solution
    assert bill["freight_before"] == pytest.approx(
        base.total_cost - base.carrying_charge, abs=0.06)
    assert bill["freight_after"] == pytest.approx(bill["after"] - rent,
                                                  abs=0.15)
    # RE-PINNED at M31: the seasonal dataset moved the freight half
    # (13,008.5 -> 13,206.6 — the seasons' own reroutes), and the rent is
    # no longer a scenario-independent constant (a shock reshapes the
    # stock paths, so the carrying charge responds: 20,911.9 in the
    # baseline, 20,903.5 under Suez). The DECOMPOSITION is what this test
    # guards, and it holds by construction either way.
    # RE-PINNED at M53: korea's 9-day gas mandate (the phase's one
    # LP-visible obligation) holds 1.128 Mt that used to flow, so the
    # freight half moved 13,206.6 -> 13,199.2 (and the rent half rose
    # by the mandated stock's carry). The decomposition is still the
    # test's cargo; the M31 figures stand above as the record.
    # RE-PINNED at M57 (13,199.2 -> 12,256.9), and the cause is a DATA
    # BUG FIXED rather than a world reshaped: europe_nw and europe_med
    # were carrying the whole of STEO's OECD Europe aggregate while
    # united_kingdom, turkey and norway — all three INSIDE it — carried
    # their own demand as well. Removing 105.8 Mt/yr of crude demand
    # that was never there removes the freight that was serving it.
    # Europe's real tanks arrived in the same milestone and moved this
    # number by EXACTLY zero: a store whose capacity equals its opening
    # is frozen, so all 3,038.9 of its cost is rent (tools/
    # m57_decompose.py measures the two apart). See DATA_NOTES M56/M57.
    # RE-PINNED at M58.5 (12,256.9 -> 12,287.7): the sourced ESPO spur
    # ceiling (30 Mt/yr, gem_espo_2026) replaced a recollection that was
    # the ESPO TRUNK's 80 mtpa, so 49.673 Mt of Russian crude that used
    # to reach China overland now sails or goes west instead. Freight
    # rises 30.80; the rent half does not move at all.
    # RE-PINNED at M58.6 (12,287.7 -> 12,295.7): the sourced Druzhba
    # branch ceilings (gem_druzhba_2026) replaced a recollection that had
    # folded in the Baltic Pipeline System — which runs to TANKER
    # TERMINALS, not into Europe. 17.914 Mt of Russian crude sails
    # instead of piping. Freight +8.07; the rent half unmoved again.
    # RE-PINNED at M59 (12,295.7 -> 12,308.1): all five OVERLAND lanes
    # ceilinged as a SET from directly-fetched figures. caspian__china
    # binds at 28 Mt/yr and 20.6 Mt of Caspian crude goes west through
    # Georgia instead -- the same reroute M58.9 produced and the revert
    # undid, now inside a sourced 37.3 Mt ceiling rather than on an
    # infinite lane. Freight +20.0; rent +0.78 (a grain-silo timing
    # shift of a tenth of a tonne).
    # RE-PINNED at M70 (12,308.1 -> 12,653.6): data hardening round 4.
    # Nine crude production figures sourced (the UK and india both lose
    # the stale 34.86 Mt that stood on each), four LNG consumption
    # figures from GIIGNL, and the four overland corridors narrowed AS A
    # SET to their observed commodity shares -- caspian__china 28 -> 1.12
    # Mt/yr, so Caspian crude goes by BTC to Ceyhan and on by tanker to
    # Mediterranean Europe (turkey relays 20.6 Mt), the route it takes in
    # reality. Freight +291.8 on the undisturbed world; rent +468.5, of
    # which the two European LNG openings (frozen floors) are 422.6.
    # RE-PINNED at M70.5 (12,653.6 -> 12,655.5; after 13,035.2 ->
    # 13,032.1): the two European LNG openings are CYCLE stores now (the
    # human's choice at M70's stop), so they drain first-chance and
    # rebuild by December as japan's and korea's do. Rent -176.07 on the
    # undisturbed world (the frozen stock no longer held all year);
    # freight +1.93 (1.3 Mt of US LNG displaces Qatari in the annual
    # mix). Prices did not move at all.
    assert bill["freight_before"] == pytest.approx(27611.9, abs=0.1)  # M105: was 14619.8 at one freight rate for every cargo; sourced rates are 1.6 (oil), 2.6 (grain) and 3.0 (gas) times it
    assert bill["freight_after"] == pytest.approx(28047.6, abs=0.1)  # M105: was 14800.4; closing Suez now adds 435.7 of freight (was 180.6): the grain that detours pays 2.6 times the old rate
    # M98: the README's picture caption quotes this change, and had said
    # 1.1% for two data rounds after it stopped being true.
    # M105: compared with the scenario FILE the picture loads, which also
    # shuts the SUMED pipe. This test's own shock shuts the canal only; the
    # two rounded alike until M105 (0.8% here, 0.9% in the picture).
    import json as _json
    pictured = client.post("/api/shock", json={"modifications": _json.loads(
        (ROOT / "scenarios" / "suez_closed.json").read_text(
            encoding="utf-8"))["modifications"]}).get_json()["vm"]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert (f"the bill up {pictured['report']['bill']['pct']:.1f}%"
            in readme), (
        "re-run tools/make_screenshots.py and update the Suez caption")
    # the freight percentage is the honest number — the rent dilutes pct
    assert bill["freight_pct"] > bill["pct"], (
        "the freight percentage must be larger than the rent-diluted one; "
        "if they are equal the decomposition is not being applied")
    # RE-PINNED at M57 (3.72 -> 2.50): Suez costs the same tonnes the same
    # detour, but the rent half of the bill grew by Europe's real tanks
    # (+3,038.9) while the freight half shrank with the phantom demand
    # (-942.3), so the SAME reroute is now a smaller share of a
    # differently-composed bill. The inequality above is the invariant;
    # this figure is the record.
    # RE-PINNED at M58.5 (2.50 -> 2.32): Suez still costs the same
    # detour, but the freight half of the bill grew by the ESPO
    # reroute, so the same detour is a smaller share of it.
    # RE-PINNED at M70 (2.08 -> 3.02): the Suez detour costs MORE freight
    # on the hardened world (381.6 against 262.6) because the narrowed
    # overland corridors leave less Caspian crude reaching the
    # Mediterranean by land, so more of what Suez carried has to sail
    # round when it closes; the rent half is unchanged by the closure.
    # RE-PINNED at M70.5 (3.02 -> 2.98): the same detour (376.6 of
    # freight) on a freight half that barely moved; the record, not the
    # invariant.
    # RE-PINNED at M86.5 (2.98 -> 3.09): the same detour on a smaller
    # freight half (12,290 against 12,656) after the netted LNG ledger.
    assert bill["freight_pct"] == pytest.approx(1.58, abs=0.05)  # M105: was 1.24; the grain that detours round Africa pays 2.6 times the old freight


def test_the_2022_backtest_loads_from_the_picker(client):
    """The M21 checkpoint's picker half: loading europe_2022_gas.json from
    the console must reproduce M20's numbers to the digit."""
    listed = client.get("/api/scenarios").get_json()
    stems = {s["stem"] if isinstance(s, dict) else s
             for s in (listed["scenarios"] if isinstance(listed, dict)
                       else listed)}
    assert "europe_2022_gas" in stems
    vm = _shock_2022(client)
    # AMENDED AT M24 and RE-PINNED at M31. M20/M21 pinned this bill at
    # 21,849.3 on a world with no tanks; M24 added the frozen tanks'
    # constant rent (39,289.8 total). M31's seasons ended the constancy:
    # the winter shock now works through a world whose stocks CYCLE, so
    # both halves respond (freight 22,063.6, rent 20,611.9 — the flat
    # figures stand in DATA_NOTES M20/M24 as the record). What survives
    # to the digit — and is the test's real cargo — is the SHORTAGE:
    # 28.9 Mt of Asian LNG goes unserved in the 2022 squeeze on the flat
    # world and the seasonal one alike.
    # RE-PINNED at M53 (42,675.4 -> 42,777.9): the 2022 squeeze now
    # works through a world where korea's gas mandate holds 1.128 Mt it
    # would rather burn — the shock pays the mandate's price too. The
    # 28.9 Mt Asian LNG shortage, the test's real cargo, is unchanged.
    # RE-PINNED at M57 (42,777.9 -> 44,874.5): the M56 double-count fix
    # took 105.8 Mt/yr of phantom European crude demand out (freight
    # down) and Europe's real emergency tanks came in frozen (rent up by
    # 3,038.9, freight by exactly nothing) — the net is +2,096.6, the
    # same figure the undisturbed bill moved by, because neither change
    # is about gas. THE 28.9 Mt ASIAN LNG SHORTAGE IS AGAIN UNCHANGED,
    # which is the whole reason this pin is allowed to move.
    # RE-PINNED at M58.5 (44,874.5 -> 44,905.3): +30.80, the same
    # freight the ESPO ceiling costs the undisturbed world. The 28.9 Mt
    # Asian LNG shortage, this test's real cargo, is unchanged AGAIN.
    # RE-PINNED at M58.6 (44,905.3 -> 44,913.4): +8.07, the same freight
    # the Druzhba ceilings cost the undisturbed world. The 28.9 Mt Asian
    # LNG shortage, this test's real cargo, is unchanged for the fourth
    # data milestone running.
    # RE-PINNED at M59 (44,913.4 -> 44,934.2): +20.8, the overland
    # ceilings' cost to the undisturbed world. The 28.9 Mt Asian LNG
    # shortage, this test's real cargo, is unchanged for the sixth data
    # milestone running.
    # RE-PINNED at M70 (44,934.2 -> 45,776.5): +842.3, the hardened
    # world's own +760.3 plus the 2022 squeeze costing more on it. AND
    # THE CARGO MOVED for the first time in seven data milestones: the
    # Asian LNG shortage reads 29.2, not 28.9. M70 added 0.31 Mt of net
    # LNG demand (GIIGNL's 2025 imports for turkey, brazil, mexico and
    # argentina replacing four recollections) and froze 2.04 Mt of
    # European tankage at sourced openings, which is consistent with the
    # +0.3 but was not decomposed -- recorded, not explained away.
    # RE-PINNED at M70.5 (45,776.5 -> 45,594.6): -181.9, the cycle flip's
    # -174.1 on the undisturbed world plus the squeeze costing 7.8 less
    # on a world whose European tanks may now swing. The 29.2 Mt Asian
    # LNG shortage stands: cycling Europe's 2.04 Mt does not feed Asia.
    assert vm["report"]["bill"]["after"] == pytest.approx(59256.6, abs=0.1)  # M105: was 45556.3 before freight by cargo (the ordinary bill rose 13,068 with it)
    b = vm["report"]["bill"]
    # M98: the undisturbed world has ONE freight figure, whichever shock it
    # is compared with (the Suez test pins the same number).
    assert b["freight_before"] == pytest.approx(27611.9, abs=0.1)  # M105: freight by cargo
    assert b["freight_after"] == pytest.approx(
        b["after"] - b["carrying_charge"], abs=0.15), (
        "the bill no longer decomposes into freight + rent")
    assert vm["report"]["shortage"]["after"] == pytest.approx(13.6, abs=0.1)  # M86.5: was 29.6; netted demand and 26.2 Mt of sourced spare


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
    # RE-PINNED at M31: japan's switchable slice went 12.8 Mt unserved on
    # the flat dataset; with the sourced LNG tanks (M31) japan bridges
    # 4.2 Mt of its own squeeze and 8.55 stands. The composition story —
    # core fed, switchable dropped — is unchanged, which is the test.
    # RE-PINNED at M70 (8.55 -> 8.77): japan's switchable slice goes 0.22
    # Mt more unserved on the hardened world -- the same +0.3 that moved
    # the Asian shortage above, landing on the buyer who drops first.
    # RE-PINNED at M70.5 (8.77 -> 8.61): with Europe's tanks cycling,
    # 0.16 Mt of japan's switchable slice is served that the frozen
    # floors had kept out of reach; the 29.2 total is unchanged to the
    # tenth, the 0.16 landing elsewhere in the same four switchable
    # slices (japan 8.61, china 8.06, korea 7.93, india 4.63).
    # RE-PINNED at M86.5 (8.61 -> 2.35): the whole 2022 shed fell from
    # 29.6 to 13.6 Mt on the netted LNG ledger (predicted before the
    # run), and japan's slice of it fell with it. Core fed, switchable
    # dropped - the composition story is unchanged.
    # RE-PINNED at M105 (2.35 -> 3.18). The whole shed is 13.5606 Mt
    # before and after, to the fourth decimal; it is shared among four
    # switchable slices that all stop at the same price, so WHO sheds is
    # decided by freight, and gas freight tripled. Core fed, switchable
    # dropped: unchanged.
    assert switch["unmet"] == pytest.approx(3.18, abs=0.2)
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
    # RE-PINNED at M31 (was > 12.0 on the tankless flat dataset; the
    # sourced LNG tanks bridge a third of japan's squeeze)
    # M86.5: > 8.0 -> > 1.5 (japan's slice is 2.35 of a 13.6 Mt shed)
    assert jp["switchable"]["unmet"] > 1.5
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


# ===================================================================== #
#  M27 — the clock on screen
# ===================================================================== #
#
# The M4 rule with a calendar attached: every per-month number the browser
# shows exists in the view model first, and these read it there. Anything
# only the JS could produce would be untestable, which is why the JS
# produces nothing.

TIMED = ROOT / "scenarios" / "hormuz_2026_timed.json"


@pytest.fixture(scope="module")
def timed_vm(world, solution):
    """The M26 backtest as a shock view model — a genuinely timed world,
    so the months differ and every per-month path is exercised."""
    if world.periods < 2 or not TIMED.exists():
        pytest.skip("no clock in the dataset, or hormuz_2026_timed.json "
                    "is missing (both arrive by M26)")
    scenario = shock.load_scenario(TIMED)
    actions = shock.plan(world, scenario)
    shocked = shock.apply(world, scenario)
    shot = solver.solve(shocked)
    d = shock.diff(solution, shot)
    return mapview.shock_view_model(
        world, solution, shocked, shot, d, actions, scenario,
        restriction=shock.is_restriction(scenario)), shot, d


def test_the_view_model_carries_one_drawable_month_per_period(world, vm):
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet (arrives at M24)")
    mv = vm["months"]
    assert mv["periods"] == world.periods
    assert len(mv["months"]) == world.periods
    assert [m["month"] for m in mv["months"]] == list(
        range(1, world.periods + 1))
    for m in mv["months"]:
        for key in ("arcs", "nodes", "chokepoints", "delta_arcs", "meta"):
            assert key in m, f"month {m['month']} is missing {key}"


def test_a_drawn_month_is_annualized_so_widths_stay_comparable(
        world, solution, vm):
    """THE RULE THAT MAKES A SCRUBBER READABLE. A month's tonnage is 1/T of
    an annual one, so drawing it raw would collapse every arc to its
    minimum width the instant the scrubber moved — and the eye would read
    that as the world shutting down. Multiplying back by T puts each month
    on the baseline's scale.

    AMENDED at M31: the baseline now has SEASONS, so month 1 is a real
    January and no longer a copy of the year — the stationary exactness
    moved to the flattened world's invariants. What survives on screen,
    and is asserted across every month: the x T rule itself
    (volume == volume_month x T, to display rounding), the year's lanes
    being exactly the union of the months' lanes, and each lane's twelve
    monthly tonnages summing to its annual volume — the aggregate-equals-
    sum-of-detail rule, read off the page."""
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    # keyed WITH direction: the seasonal world's one reversing lane
    # (canada__united_states grain, north through the lean spring and
    # south at harvest) legitimately appears once per direction in the
    # annual list, and collapsing the key would splice the two together
    annual = {(a["edge"], a["commodity"], a["from"]): a for a in vm["arcs"]}
    summed = {}
    seen_lanes = set()
    for m in vm["months"]["months"]:
        for b in m["arcs"]:
            key = (b["edge"], b["commodity"], b["from"])
            seen_lanes.add(key)
            assert abs(b["volume_month"] * world.periods - b["volume"]) \
                < 0.02, (
                f"{key} month {m['month']}: the x T rule has broken — "
                f"{b['volume_month']} x {world.periods} != {b['volume']}")
            summed[key] = summed.get(key, 0.0) + b["volume_month"]
    assert seen_lanes == set(annual), (
        "the year's lane set is not the union of the months' lane sets")
    for key, a in annual.items():
        assert abs(summed[key] - a["volume"]) < 0.05, (
            f"{key}: the months sum to {summed[key]:.3f} but the year "
            f"shows {a['volume']:.3f} — quantities must SUM over months")


def test_a_stock_level_is_never_annualized(world, solution, vm):
    """Flows are rates and get x T; a stock LEVEL is tonnes held and scaling
    it by twelve would be nonsense. This pins the distinction, because it
    is exactly the kind of thing that gets "fixed" into consistency later."""
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    from_solution = {(r["node"], r["commodity"], r["store"], r["month"]):
                     r["closing"] for r in solution.stock_levels}
    if not from_solution:
        pytest.skip("no stores in the dataset yet")
    seen = 0
    for node in world.nodes:
        panel = vm["panel"][node.id]
        for cid, c in panel["commodities"].items():
            for st in c.get("stores") or []:
                for row in st["per_month"]:
                    key = (node.id, cid, st["store"], row["month"])
                    assert abs(row["closing"]
                               - from_solution[key]) < 0.01, (
                        f"{key}: the panel says {row['closing']} where the "
                        f"solve says {from_solution[key]} — a level has "
                        "been scaled")
                    seen += 1
    assert seen, "no store rows reached the panel"


def test_months_of_cover_is_stock_over_that_months_demand(world, vm):
    """The figure policymakers actually quote, and the one M24's curation
    was checked against. Recomputed here from the dataset rather than
    trusted."""
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    checked = 0
    for node in world.nodes:
        for cid, c in vm["panel"][node.id]["commodities"].items():
            monthly = node.consumption.get(cid, 0.0) / world.periods
            for st in c.get("stores") or []:
                for row in st["per_month"]:
                    if monthly <= 1e-9:
                        assert row["months_of_cover"] is None, (
                            f"{node.id}/{cid} consumes nothing, so months "
                            "of cover is undefined rather than infinite")
                        continue
                    # Both sides are ROUNDED for display: cover to one
                    # decimal (half a unit is 0.05) and the closing level
                    # to two (0.005 Mt, which is 0.005 / monthly months).
                    # The bound is that arithmetic, not a tolerance to
                    # tune. It read a flat 0.06 until M84, which a small
                    # consumer (brazil LNG, 0.158 Mt a month) exceeded by
                    # rounding alone.
                    slack = 0.05 + 0.005 / monthly + 1e-9
                    assert abs(row["months_of_cover"]
                               - row["closing"] / monthly) < slack, (
                        f"{node.id}/{cid} months of cover is "
                        f"{row['months_of_cover']}")
                    checked += 1
    if not checked:
        pytest.skip("no store meets demand in this dataset")


def test_the_annual_price_is_the_mean_of_the_price_strip(world, vm):
    """M23's conversion rule, read off the panel: quantities SUM over the
    months, prices and rents AVERAGE over them. So the twelve figures in a
    node's price strip must average to the one annual price shown above
    them — otherwise the panel would be quoting two different prices for
    the same tonne.

    AMENDED at M31 to the M30 identity: the average is DEMAND-WEIGHTED
    (one more annual tonne arrives in proportion to each month's demand),
    which is why the strip now ships each month's demand beside its
    price. On unprofiled nodes the weights are uniform and this is the
    plain mean it always was."""
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    checked = 0
    for node in world.nodes:
        for cid, c in vm["panel"][node.id]["commodities"].items():
            strip = c.get("price_strip") or []
            if not strip or not c["price"] or not c["price"]["determinate"]:
                continue
            if any(p["price"] is None for p in strip):
                continue
            total = sum(p["demand"] for p in strip)
            if total <= 0:
                continue
            mean = sum(p["demand"] / total * p["price"] for p in strip)
            assert abs(mean - c["price"]["price"]) < 0.02, (
                f"{node.id}/{cid}: the strip's demand-weighted mean is "
                f"{mean:.4f} but the annual price is "
                f"{c['price']['price']:.4f}")
            checked += 1
    assert checked > 10, "hardly any price strips were checkable"


def test_the_chokepoint_panel_carries_its_per_month_shape(world, solution, vm):
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    live = {}
    for u in solution.period_utilizations:
        live[(u["chokepoint"], u["month"])] = u["utilization"]
    for cp in world.chokepoints:
        rows = vm["chokepoint_panel"][cp.id]["utilization_by_month"]
        assert len(rows) == world.periods
        for r in rows:
            # 1e-4 because the panel rounds utilization to four places for
            # display; anything larger would be the panel and the solve
            # genuinely disagreeing.
            assert abs(r["utilization"]
                       - live[(cp.id, r["month"])]) < 1e-4, (
                f"{cp.id} month {r['month']}: the panel and the solve "
                "disagree about how full the strait ran")
            # a ratio needs no annualizing, and used/capacity are shown on
            # the annual scale so they read against the ceiling on screen
            assert 0.0 <= r["utilization"] <= 1.0 + 1e-9


def test_stationarity_is_measured_not_assumed(world, vm, timed_vm):
    """The undisturbed world is twelve identical months, so the page ships
    ONE layer set for it; a shocked world is not, and gets twelve. The flag
    comes from measuring the flows, never from asking whether a scenario
    exists — and the raw measurement rides along so the flag can never hide
    the number it came from."""
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    # AMENDED at M31, deliberately: the dataset now carries SEASONS, so
    # the undisturbed baseline is measured NON-stationary — harvests and
    # winters are real months doing different things — and the page ships
    # all twelve layer sets for it. What this test guards is unchanged:
    # the flag FOLLOWS the measurement (the drift rides along), never an
    # assumption about whether a scenario exists. M24's stationary
    # baseline survives as the flattened world's property, pinned in
    # test_invariants.
    assert vm["months"]["stationary"] is False, (
        "the SEASONAL baseline came back stationary — the profiles are "
        "not reaching the flows the page measures")
    assert vm["months"]["stationary_drift"] > 1e-6, (
        "the flag says non-stationary but the measured drift is at the "
        "noise floor — the flag has come loose from its measurement")
    svm = timed_vm[0]
    assert svm["months"]["stationary"] is False, (
        "a four-month Hormuz throttle produced twelve identical months")


def test_the_timeline_block_matches_the_diffs_own_accessors(timed_vm):
    """The console's timeline and the CLI's timeline block are the same
    four figures read off the same Diff accessors, which is what makes
    'the numbers match the CLI to the digit' true by construction rather
    than by coincidence."""
    vm, shot, d = timed_vm
    tl = vm["report"]["timeline"]
    assert tl is not None, "a twelve-month shock produced no timeline"
    assert tl["periods"] == d.periods
    assert tl["months_in_shortage"] == d.months_in_shortage()
    assert abs(tl["stocks_drawn"] - d.stocks_drawn()) < 0.01
    assert abs(tl["net_drawdown"] - d.net_drawdown()) < 0.01
    worst = d.worst_month()
    if worst is None:
        assert tl["worst_month"] is None
    else:
        assert tl["worst_month"]["month"] == worst["month"]
    assert len(tl["rows"]) == d.periods
    # the month's OWN tonnage, not annualized — the CLI prints that column
    by_month = {}
    for r in d.period_flow_changes:
        by_month[r["month"]] = by_month.get(r["month"], 0.0) + r["after"]
    for row in tl["rows"]:
        assert abs(row["moved"] - by_month.get(row["month"], 0.0)) < 0.05, (
            f"month {row['month']}: the timeline says {row['moved']} moved "
            "where the CLI's own sum says "
            f"{by_month.get(row['month'], 0.0)} — one of them is "
            "annualizing and they must not disagree")


def test_a_timed_shock_draws_a_different_map_each_month(timed_vm):
    """The whole point of a scrubber. If every month drew the same picture
    there would be nothing to scrub, and the M26 window would not be
    visible on screen at all."""
    vm = timed_vm[0]
    months = vm["months"]["months"]
    shape = [tuple(sorted((a["edge"], a["commodity"], round(a["volume"], 3))
                          for a in m["arcs"])) for m in months]
    assert len(set(shape)) > 1, "all twelve months drew an identical map"
    # and the shocked window must differ from the clear months
    assert shape[3] != shape[9], (
        "month 4 (inside the throttle) draws the same map as month 10 "
        "(after it reopens)")


# ------------------------------------------------- the app's own plumbing

def test_the_page_ships_month_layers_and_they_are_server_rendered(client):
    """Server-generated SVG in EVERY state, now including every month. If
    the browser ever had to build an arc itself the offline/no-JS-drawing
    invariant would be gone."""
    import app as appmod
    if appmod._world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    html = client.get("/").get_data(as_text=True)
    assert "CHOKEPOINT_MONTHS" in html, (
        "the page does not carry its per-month layers")
    assert 'id="month-scrub"' in html, "no month scrubber on the console"
    with appmod.app.app_context():
        ml = appmod._month_layers(appmod._vm)
    assert ml["periods"] == appmod._world.periods
    # AMENDED at M31: the seasonal baseline is measured non-stationary,
    # so the page ships all twelve layer sets for it — the one-set
    # economy was the flat world's dividend, and the measurement (not an
    # assumption) is what decides.
    assert ml["stationary"] is False and \
        len(ml["sets"]) == appmod._world.periods, (
        "the seasonal baseline should ship twelve layer sets — one per "
        "month of a world that breathes")
    for key in ("arcs", "delta_arcs", "chokepoints", "nodes"):
        assert isinstance(ml["sets"][0][key], str)
    assert "<path" in ml["sets"][0]["arcs"]


def test_a_timed_shock_response_carries_twelve_layer_sets(client):
    import app as appmod
    if appmod._world.periods < 2 or not TIMED.exists():
        pytest.skip("no clock, or hormuz_2026_timed.json is missing")
    scenario = shock.load_scenario(TIMED)
    r = client.post("/api/shock", json={"modifications":
                                        scenario["modifications"]})
    assert r.status_code == 200, r.get_data(as_text=True)
    data = r.get_json()
    ml = data["month_layers"]
    assert ml["stationary"] is False
    assert len(ml["sets"]) == appmod._world.periods
    assert [s["month"] for s in ml["sets"]] == list(
        range(1, appmod._world.periods + 1))
    # the wire view model drops what the browser cannot use
    m1 = data["vm"]["months"]["months"][0]
    assert "path" not in m1["arcs"][0], (
        "arc paths are still on the wire; the rendered layers already "
        "carry the geometry")
    assert "nodes" not in m1 and "chokepoints" not in m1, (
        "per-month node and chokepoint geometry is render input the "
        "browser never reads")
    assert m1["meta"]["moved"] and "unmet" in m1["meta"]
    assert data["vm"]["report"]["timeline"]["periods"] == \
        appmod._world.periods


def test_the_foresight_warning_travels_with_every_multi_month_result(vm):
    """The Phase 5 spec: FORESIGHT_EXPLAINER appears wherever a multi-month
    result does. It is taken from engine/solve.py so the console and the
    CLI cannot drift apart."""
    from engine.solve import FORESIGHT_EXPLAINER, STORE_EXPLAINER
    assert vm["explainers"]["foresight"] == FORESIGHT_EXPLAINER
    assert vm["explainers"]["store"] == STORE_EXPLAINER
    assert "annualized" in vm["explainers"]


# ===================================================================== #
#  M33 — the seasons on screen
# ===================================================================== #

def test_months_have_names_because_the_dataset_earned_them(world, vm):
    """M27 refused month names: the dataset made no calendar claim, and
    'March' for period 3 would have been an invention. M31's
    calendar_origin IS the dataset making the claim, so M33 reverses that
    decision deliberately (the Phase 6 kickoff's decision 5): the view
    model computes the labels from the origin — never the JS, which only
    reveals — and a world WITHOUT an origin still gets none."""
    if world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    assert world.calendar_origin == "2026-01"
    assert vm["months"]["labels"] == [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # and a dataset that makes no calendar claim keeps numbered periods
    from engine.world import Edge, Node, World
    a = Node(id="A", name="A", xy=(0, 0), production={"crude_oil": 100.0},
             consumption={"crude_oil": 0.0})
    c = Node(id="C", name="C", xy=(1, 0), production={"crude_oil": 0.0},
             consumption={"crude_oil": 60.0})
    e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
             chokepoints=[], commodities=["crude_oil"], mode="sea",
             distance_km=5000)
    toy = World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                chokepoints=[], raw={}, periods=3)
    tvm = mapview.view_model(toy, solver.solve(toy))
    assert tvm["months"]["labels"] is None, (
        "a dataset with no calendar origin was given month names — that "
        "is exactly the invented claim M27 refused")


def test_the_page_ships_the_month_names(client):
    """The labels ride in CHOKEPOINT_MONTHS, so the scrubber readout and
    the panels can say 'Aug' — server-computed, JS-revealed."""
    import app as appmod
    if appmod._world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    with appmod.app.app_context():
        ml = appmod._month_layers(appmod._vm)
    assert ml["labels"] == appmod._vm["months"]["labels"]
    html = client.get("/").get_data(as_text=True)
    assert '"Jan"' in html and '"Dec"' in html, (
        "the month names do not reach the page")


M33_PAYLOAD_CEILING = 1_400_000   # bytes; M68's shock payload reads it too


def test_the_seasonal_page_stays_under_a_measured_ceiling(client):
    """M27 measured the stationary baseline at 241 KB (one layer set)
    against 907 KB for a shocked world, and noted the choice was
    'reversible if the payload ever matters'. M31 spent the stationary
    economy — the baseline breathes, so it ships all twelve sets — and
    M33 measured the page at 868 KB. This pins a loose ceiling so the
    payload cannot grow unnoticed; if it fires, re-measure and either
    accept the new number out loud or revisit M27's rendering choice."""
    html = client.get("/").get_data(as_text=True)
    assert len(html) < M33_PAYLOAD_CEILING, (
        f"the page is {len(html):,} bytes against M33's measured 868 KB "
        "— re-measure and decide, don't just raise the number")


# ===================================================================== #
#  M37 — the surprise on screen
# ===================================================================== #

def test_the_shock_pipe_takes_an_announcement(client):
    """M37: /api/shock accepts `announced` and stays a pure stateless
    pipe — the surprise solve is deterministic given its inputs, and the
    numbers the console shows are solve_surprise's own (checked against
    a direct engine call). The vm carries `announced` so the badge
    follows the SERVER's answer, never the select."""
    import app as appmod
    from engine import shock as shock_mod
    if appmod._world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    scn_path = ROOT / "scenarios" / "hormuz_2026_timed.json"
    if not scn_path.exists():
        pytest.skip("hormuz_2026_timed.json is missing")
    import json as _json
    mods = _json.loads(scn_path.read_text(encoding="utf-8"))[
        "modifications"]

    r = client.post("/api/shock", json={"modifications": mods,
                                        "announced": 3})
    assert r.status_code == 200
    vm = r.get_json()["vm"]
    assert vm["announced"] == 3
    direct = shock_mod.solve_surprise(
        appmod._world, {"name": "t", "modifications": mods}, 3)
    assert vm["report"]["bill"]["after"] == pytest.approx(
        direct.total_cost, abs=0.1)
    # foresight run: no announced -> vm.announced is None, bill differs
    r2 = client.post("/api/shock", json={"modifications": mods})
    vm2 = r2.get_json()["vm"]
    assert vm2["announced"] is None
    assert vm2["report"]["bill"]["after"] < vm["report"]["bill"]["after"], (
        "the surprise bill is not above the foresight bill on screen — "
        "the theorem holds in the engine, so the console is showing the "
        "wrong solve")
    # a refusal arrives as a plain-English 400, not a stack trace
    r3 = client.post("/api/shock", json={"modifications": mods,
                                         "announced": 9})
    assert r3.status_code == 400
    assert "physically" in r3.get_json()["error"] or "first month" in \
        r3.get_json()["error"]


def test_the_surprise_control_ships_and_the_explainer_names_the_mode(client):
    """The control is in the page, the badge exists to be shown, and the
    FORESIGHT explainer — shared by CLI and console via engine/solve.py,
    the M15 rule — now names the surprise mode instead of claiming
    'month 1 is the first shocked month', which M26's pre-build had
    already made stale."""
    from engine.solve import FORESIGHT_EXPLAINER
    html = client.get("/").get_data(as_text=True)
    assert 'id="learns-select"' in html
    assert 'id="surprise-badge"' in html
    assert "SURPRISE MODE" in FORESIGHT_EXPLAINER
    assert "first shocked month" not in FORESIGHT_EXPLAINER


# ===================================================================== #
#  M41 — the fear on screen
# ===================================================================== #

def test_the_shock_pipe_takes_a_contemplated_risk(client):
    """M41: /api/shock accepts `contemplate` and stays a pure stateless
    pipe — the modification list becomes a FEARED future at a
    probability, the server runs solve_hedged, and the numbers the
    console shows are its own (checked against a direct engine call).
    Nothing physical changes today, so the lanes render open; the vm
    carries `contemplated` (the Solution's own branch records) so the
    badge follows the SERVER's answer, never the inputs."""
    import app as appmod
    from engine import shock as shock_mod
    if appmod._world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    scn_path = ROOT / "scenarios" / "hormuz_2026_timed.json"
    if not scn_path.exists():
        pytest.skip("hormuz_2026_timed.json is missing")
    import json as _json
    mods = _json.loads(scn_path.read_text(encoding="utf-8"))[
        "modifications"]

    r = client.post("/api/shock", json={
        "modifications": mods,
        "contemplate": {"probability": 0.103, "branch_month": 3}})
    assert r.status_code == 200
    vm = r.get_json()["vm"]
    assert vm["contemplated"] and len(vm["contemplated"]) == 2
    probs = sorted(b["probability"] for b in vm["contemplated"])
    assert probs == pytest.approx([0.103, 0.897])
    assert all(b["branch_month"] == 3 for b in vm["contemplated"])
    assert vm["announced"] is None
    direct = shock_mod.solve_hedged(appmod._world, [
        {"probability": 0.897, "scenario": None},
        {"probability": 0.103, "scenario":
         {"name": "t", "modifications": mods}}], 3)
    assert vm["report"]["bill"]["after"] == pytest.approx(
        direct.total_cost, abs=0.1)
    # the feared closure has NOT happened: the chokepoint renders open
    hormuz = next(c for c in vm["chokepoints"] if c["id"] == "hormuz")
    assert not hormuz.get("closed")
    # an ordinary run of the same mods: no contemplated branches
    r2 = client.post("/api/shock", json={"modifications": mods})
    assert r2.get_json()["vm"]["contemplated"] is None
    # the two knowledge modes cannot combine — plain-English 400
    r3 = client.post("/api/shock", json={
        "modifications": mods, "announced": 3,
        "contemplate": {"probability": 0.1, "branch_month": 3}})
    assert r3.status_code == 400
    assert "cannot combine" in r3.get_json()["error"]
    # an impossible fear is refused by the engine, as a 400
    r4 = client.post("/api/shock", json={
        "modifications": mods,
        "contemplate": {"probability": 1.0, "branch_month": 3}})
    assert r4.status_code == 400


def test_the_fear_control_ships_and_the_explainer_names_the_mode(client):
    """The control is in the page, the badge exists to be shown, and the
    FORESIGHT explainer — shared by CLI and console via engine/solve.py,
    the M15 rule — now names the hedge mode beside the surprise mode."""
    from engine.solve import FORESIGHT_EXPLAINER
    html = client.get("/").get_data(as_text=True)
    assert 'id="fears-select"' in html
    assert 'id="fears-prob"' in html
    assert 'id="hedged-badge"' in html
    assert "HEDGE MODE" in FORESIGHT_EXPLAINER
    assert "EXPECTED value" in FORESIGHT_EXPLAINER


def test_the_mandate_reaches_the_store_panel(client):
    """M55: the obligation is on the store panel's view model —
    server-computed in mapview (the M4 rule), the shadow price
    ATTRIBUTED per the M51 rule. Korea's gas mandate is the one
    LP-visible obligation, so its strip is where every claim is
    checked: the level, the source, the binding months, the attributed
    price where it binds — and December NOT binding, because the
    year-end closing bound governs there and quoting the raw column
    dual would price the law at the rebuild's cost."""
    vm = client.get("/api/map").get_json()
    st = vm["panel"]["south_korea"]["commodities"]["lng"]["stores"][0]
    ob = st["obligation"]
    assert ob is not None, "the mandate never reached the panel"
    assert ob["days"] == 9
    assert ob["basis"] == "consumption"
    assert ob["src"] == "argus_kogas_2021"
    assert ob["level"] == pytest.approx(1.097, abs=0.01)  # M86.5: nine days of korea's NETTED demand
    by_month = {r["month"]: r for r in ob["binds_by_month"]}
    assert len(by_month) == 12
    assert by_month[2]["binds"], "month 2 must bind (the tank sits at " \
        "the legal minimum)"
    # M105: the months the tank sits empty at its minimum AVERAGE the
    # monthly cryo rent (17.25); February alone reads 16.22 and March
    # 18.29. See test_the_national_backtest_direction_holds.
    deep = [by_month[m]["shadow_price"] for m in (2, 3, 4, 5)]
    assert all(by_month[m]["binds"] for m in (2, 3, 4, 5))
    assert sum(deep) / 4 == pytest.approx(17.25, abs=0.01), (
        "the attributed shadow price over the deep-empty months is the "
        "monthly cryo rent — the M48 convenience-yield reading")
    assert not by_month[12]["binds"], (
        "December is the year-end closing bound's month; the mandate "
        "does not govern there (the M51 attribution rule)")
    # and an unmandated store shows no obligation block at all
    us_stores = vm["panel"]["united_states"]["commodities"][
        "crude_oil"]["stores"]
    assert all(s["obligation"] is None for s in us_stores)
    # japan's crude mandate is carried but IDLE below the curated floor:
    # present on the panel, binding nowhere
    job = vm["panel"]["japan"]["commodities"]["crude_oil"][
        "stores"][0]["obligation"]
    assert job is not None and job["days"] == 90
    assert not any(r["binds"] for r in job["binds_by_month"]), (
        "japan's mandate computes below its curated floor and must "
        "never read as binding")


# ===================================================================== #
#  M68 — the world's guess on screen
# ===================================================================== #

def _timed_mods():
    import json as _json
    scn_path = ROOT / "scenarios" / "hormuz_2026_timed.json"
    if not scn_path.exists():
        pytest.skip("hormuz_2026_timed.json is missing")
    return _json.loads(scn_path.read_text(encoding="utf-8"))["modifications"]


def test_the_shock_pipe_takes_a_duration_belief(client):
    """M68: /api/shock accepts `believed_end` and stays a pure stateless
    pipe. The numbers on screen are solve_duration_surprise's own
    (checked against a direct engine call AND against M67's scorecard,
    so console, engine and record cannot drift apart), and the stamp
    follows the SERVER's answer: a belief equal to the truth comes back
    with NO stamp, because M66 makes it the ordinary solve."""
    import json as _json
    import app as appmod
    from engine import shock as shock_mod
    if appmod._world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    mods = _timed_mods()

    r = client.post("/api/shock", json={"modifications": mods,
                                        "believed_end": 5})
    assert r.status_code == 200
    body = r.get_json()
    vm = body["vm"]
    b = vm["believed"]
    assert (b["believed_end"], b["true_end"], b["learned_at"]) == (5, 6, 6)
    assert b["direction"] == "too_short"
    # the stamp's WORDS are the server's, with the months' names (M33)
    assert b["stamp"].startswith("MISJUDGED")
    assert "May" in b["stamp"] and "Jun" in b["stamp"]
    assert "caught out" in b["stamp"]
    # a stamp is a CAPTION (DESIGN.md "Stamps"; SURPRISE / HEDGED /
    # ROLLED run ~60 characters). The first cut printed a 200-character
    # paragraph in capitals; the rest now rides as the hover slip.
    assert len(b["stamp"]) <= 90, (
        f"the MISJUDGED stamp is {len(b['stamp'])} characters — a stamp "
        "is a caption; put the explanation in `detail`")
    # ...and the slip carries what the stamp left out: when it learned,
    # and the phase's honest denominator (M66's same-true-window twin)
    assert "learned the truth in Jun" in b["detail"]
    assert "same-true-window twin" in b["detail"]
    assert "baseline" in b["detail"]

    direct = shock_mod.solve_duration_surprise(
        appmod._world, {"name": "t", "modifications": mods}, 5)
    assert vm["report"]["bill"]["after"] == pytest.approx(
        direct.total_cost, abs=0.1)
    card = ROOT / "snapshots" / "duration_scorecard.json"
    if card.exists():
        rec = _json.loads(card.read_text(encoding="utf-8"))
        row = next(x for x in rec["hormuz_2026"]["curves"]["announced_1"]
                   ["rows"] if x["believed_end"] == 5)
        assert vm["report"]["bill"]["after"] == pytest.approx(
            row["cost"], abs=0.1)

    # the twin: no belief -> no stamp, and a CHEAPER bill (the theorem,
    # on screen)
    twin = client.post("/api/shock",
                       json={"modifications": mods}).get_json()["vm"]
    assert twin["believed"] is None
    assert twin["report"]["bill"]["after"] < vm["report"]["bill"]["after"]

    # a belief equal to the truth IS the twin — same bill, no stamp
    same = client.post("/api/shock", json={"modifications": mods,
                                           "believed_end": 6}).get_json()["vm"]
    assert same["believed"] is None
    assert same["report"]["bill"]["after"] == twin["report"]["bill"]["after"]

    # too long says so
    late = client.post("/api/shock", json={"modifications": mods,
                                           "believed_end": 7}).get_json()["vm"]
    assert late["believed"]["direction"] == "too_long"
    assert late["believed"]["learned_at"] == 7
    assert "over-prepared" in late["believed"]["stamp"]
    assert "Jul" in late["believed"]["stamp"]
    assert "learned the truth in Jul" in late["believed"]["detail"]

    # the payload, against M33's ceiling: a stitched year ships twelve
    # layer sets like any other shocked world, and no more (measured at
    # M68: 940-957 KB across the three beliefs driven, twin 929 KB)
    assert len(r.get_data()) < M33_PAYLOAD_CEILING


def test_the_duration_belief_composes_with_learns_and_refuses_the_fears(
        client):
    """It rides WITH a late announcement (M65 measured that they compose)
    and both marks come back; it REFUSES a hedge or a rolling fear in
    plain English; and a month that means nothing is a 400 with the
    engine's own sentence, never a stack trace."""
    import app as appmod
    from engine import shock as shock_mod
    if appmod._world.periods < 2:
        pytest.skip("no clock in the dataset yet")
    mods = _timed_mods()

    r = client.post("/api/shock", json={"modifications": mods,
                                        "believed_end": 7, "announced": 2})
    assert r.status_code == 200
    vm = r.get_json()["vm"]
    assert vm["announced"] == 2 and vm["believed"]["believed_end"] == 7
    direct = shock_mod.solve_duration_surprise(
        appmod._world, {"name": "t", "modifications": mods}, 7, 2)
    assert vm["report"]["bill"]["after"] == pytest.approx(
        direct.total_cost, abs=0.1)

    for extra in ({"contemplate": {"probability": 0.1, "branch_month": 3}},
                  {"rolling": {"hazard": 0.05}}):
        bad = client.post("/api/shock", json={"modifications": mods,
                                              "believed_end": 5, **extra})
        assert bad.status_code == 400
        assert "only dreads" in bad.get_json()["error"]

    early = client.post("/api/shock", json={"modifications": mods,
                                            "believed_end": 2})
    assert early.status_code == 400
    assert "before it" in early.get_json()["error"]


def test_the_duration_control_ships_and_the_explainer_names_the_mode(client):
    """The control is in the page beside its siblings, the stamp exists
    EMPTY (its words are the server's, so none are baked into the
    markup), and the shared explainer names the mode and its honest
    denominator (the M15 rule)."""
    from engine.solve import FORESIGHT_EXPLAINER
    html = client.get("/").get_data(as_text=True)
    assert 'id="expects-select"' in html
    assert "as long as it does" in html
    assert re.search(r'id="misjudged-badge" hidden>\s*</span>', html), (
        "the MISJUDGED stamp must ship empty — its text is vm.believed."
        "stamp, the server's answer")
    assert "DURATION MODE" in FORESIGHT_EXPLAINER
    assert "same-true-window twin" in FORESIGHT_EXPLAINER


# ===================================================================== #
#  M68.5 — an emptied console takes every knowledge stamp down
# ===================================================================== #

def test_an_emptied_shock_list_takes_every_knowledge_stamp_down():
    """DESIGN.md reserves the alarm ink for SHOCKED states, and every
    knowledge stamp prints in it. From M37 to M68 a stamp was lit by a
    solve's answer and never taken down when the shock list emptied, so
    CLEAR ALL left SURPRISE / HEDGED / ROLLED printed over the
    undisturbed baseline (found by driving M68, whose MISJUDGED stamp
    made the same mistake). And a SECOND door: the empty-list branch did
    not supersede a solve still in flight, so a slow reply landing after
    CLEAR ALL painted the whole shocked world back — measured at M68.5,
    a hedged bill of 37,091.3 on screen beside zero chips.

    The console has no JS test runner, so this pins the rule where it
    lives (the M62.5 markup-grep precedent): every `.warn` stamp in the
    template has an `update<Name>Badge` in map.js, and applyMods'
    empty-list branch both bumps `applySeq` and calls each one with
    null. A fifth knowledge mode that forgets either fails here."""
    html = (ROOT / "templates" / "map.html").read_text(encoding="utf-8")
    js = (ROOT / "static" / "map.js").read_text(encoding="utf-8")
    stamps = re.findall(r'class="console-label warn" id="([a-z]+)-badge"',
                        html)
    assert {"surprise", "misjudged", "hedged", "rolled"} <= set(stamps), (
        f"expected the four knowledge stamps in the template, found "
        f"{stamps}")

    start = js.index("if (state.mods.length === 0) {",
                     js.index("async function applyMods"))
    branch = js[start:js.index("return;", start)]
    assert "++applySeq" in branch, (
        "applyMods' empty-list branch must supersede any solve still in "
        "flight (++applySeq), or a slow reply lands after CLEAR ALL and "
        "paints the shocked world back over an empty shock list")
    for name in stamps:
        fn = f"update{name.capitalize()}Badge"
        assert f"function {fn}(" in js, (
            f"the {name!r} stamp has no {fn}() in static/map.js — every "
            "knowledge stamp follows the server's answer through one")
        assert f"{fn}(null)" in branch, (
            f"applyMods' empty-list branch never calls {fn}(null), so the "
            f"{name.upper()} stamp stays printed in the alarm ink over the "
            "undisturbed baseline after CLEAR ALL")


def test_the_shock_pipe_takes_a_risk_preference(client):
    """M75: /api/shock accepts `risk` beside `contemplate` and stays a
    pure stateless pipe; the vm carries `risk` (the Solution's own
    parameters, the two figures the objective blends, and the stamp text
    built in mapview) so the HEDGED stamp's second line follows the
    SERVER's answer. And the live-drive claim, checked here without a
    browser: with two futures the bill at (p, l) equals the plain hedge
    at p' = p + l(1 - p) to the digit (M72's theorem on screen)."""
    import app as appmod
    from engine import shock as shock_mod
    if appmod._world.periods < 3:
        pytest.skip("no clock in the dataset yet")
    scn_path = ROOT / "scenarios" / "hormuz_2026_timed.json"
    if not scn_path.exists():
        pytest.skip("hormuz_2026_timed.json is missing")
    import json as _json
    mods = _json.loads(scn_path.read_text(encoding="utf-8"))["modifications"]
    p, lam = 0.15, 0.25
    r = client.post("/api/shock", json={
        "modifications": mods,
        "contemplate": {"probability": p, "branch_month": 3},
        "risk": {"alpha": 0.9, "weight": lam}})
    assert r.status_code == 200, r.get_json()
    vm = r.get_json()["vm"]
    assert vm["risk"] and vm["risk"]["weight"] == lam and vm["risk"]["alpha"] == 0.9
    assert vm["risk"]["stamp"].startswith("RISK-AVERSE")
    assert len(vm["risk"]["stamp"]) <= 90, "a stamp is a caption, not a paragraph"
    assert "risk-adjusted probability" in vm["risk"]["detail"]
    pp = p + lam * (1 - p)
    assert vm["contemplated"][1]["effective_weight"] == pytest.approx(pp, abs=1e-9)
    plain = client.post("/api/shock", json={
        "modifications": mods,
        "contemplate": {"probability": pp, "branch_month": 3}}).get_json()["vm"]
    assert vm["report"]["bill"]["after"] == pytest.approx(
        plain["report"]["bill"]["after"], abs=0.1), (
        "the risk-averse bill is not the plain hedge's at p' — M72's "
        "theorem failed on screen")
    assert plain["risk"] is None
    # the blend is what it claims to be
    assert vm["risk"]["objective"] == pytest.approx(
        (1 - lam) * vm["risk"]["expected_cost"] + lam * vm["risk"]["cvar"],
        rel=1e-9)
    # a weight of zero is the plain hedge and carries no risk record
    r0 = client.post("/api/shock", json={
        "modifications": mods,
        "contemplate": {"probability": p, "branch_month": 3},
        "risk": {"alpha": 0.9, "weight": 0.0}})
    assert r0.status_code == 200 and r0.get_json()["vm"]["risk"] is None
    # a risk preference outside the hedge is refused in plain English
    r2 = client.post("/api/shock", json={
        "modifications": mods, "risk": {"alpha": 0.9, "weight": lam}})
    assert r2.status_code == 400 and "needs a contemplated risk" in r2.get_json()["error"]
    r3 = client.post("/api/shock", json={
        "modifications": mods, "announced": 3,
        "risk": {"alpha": 0.9, "weight": lam}})
    assert r3.status_code == 400
    # an impossible weight is the engine's refusal, as a 400
    r4 = client.post("/api/shock", json={
        "modifications": mods,
        "contemplate": {"probability": p, "branch_month": 3},
        "risk": {"alpha": 0.9, "weight": 1.5}})
    assert r4.status_code == 400 and "weight" in r4.get_json()["error"]


def test_the_risk_row_ships_and_reads_its_default_from_the_scorecard(client):
    """The control is in the page inside the fear's parameters; its
    default weight is the M74 scorecard's quoted row through the view
    model (never a literal — the M62.5 rule); the risk line lives INSIDE
    the hedged stamp so the M68.5 takedown covers it; and the JS reveals
    the server's stamp text rather than composing one."""
    import json as _json
    import mapview
    html = client.get("/").get_data(as_text=True)
    assert 'id="risk-select"' in html and 'id="risk-weight"' in html
    assert 'id="hedged-risk"' in html
    tpl = (ROOT / "templates" / "map.html").read_text(encoding="utf-8")
    i = tpl.find('id="risk-weight"')
    assert "vm.implied_risk_weight_pct" in tpl[i:i + 400], (
        "the risk input's default must come from the view model")
    card = ROOT / "snapshots" / "risk_scorecard.json"
    if card.exists():
        quoted = _json.loads(card.read_text(encoding="utf-8"))[
            "d_curve"]["quoted"]["l_at_p_0.10"]["implied_l"]
        assert mapview.IMPLIED_RISK_WEIGHT == pytest.approx(quoted, abs=1e-9)
        assert f'value="{quoted * 100:.1f}"' in html
    js = (ROOT / "static" / "map.js").read_text(encoding="utf-8")
    body = js[js.index("function updateHedgedBadge("):]
    body = body[:body.index("\n}\n")]
    assert "hedgedRisk" in body and "risk.stamp" in body, (
        "the hedged badge's updater must reveal the server's risk stamp, "
        "so that updateHedgedBadge(null) takes the line down with it")
    assert '"risk": state.risk' in js.replace("risk: state.risk", '"risk": state.risk')


def test_the_panel_tranche_row_carries_the_leaf_band(client):
    """M77: a tranche value the record BRACKETS (M70's crude core, M76's
    LNG switchable) shows its band on the panel. The band is read off the
    dataset leaf by mapview; the JS only formats it. Under the 2022 gas
    squeeze japan's LNG rows are explicit, so the switchable row is on
    the panel with its band and the captive core (no band) without."""
    vm = _shock_2022(client)
    lng = vm["panel"]["japan"]["commodities"]["lng"]
    by = {t["tranche"]: t for t in lng["tranches"]}
    assert by["switchable"]["band"] is not None
    assert by["switchable"]["band"]["floor"] == pytest.approx(262.61, abs=0.01)
    assert by["switchable"]["band"]["ceiling"] == pytest.approx(315.13, abs=0.01)
    assert by["switchable"]["band"]["floor"] < by["switchable"]["value"] < by["switchable"]["band"]["ceiling"]
    assert by["captive core"]["band"] is None
    js = (ROOT / "static" / "map.js").read_text(encoding="utf-8")
    assert "t.band" in js and "t.band.floor" in js, (
        "the panel's tranche row must render the band the view model carries")


# ===================================================================== #
#  M83 — the hull-paint redesign: legibility, armed
# ===================================================================== #

def _palette():
    css = (Path(mapview.__file__).parent / "static" / "style.css"
           ).read_text(encoding="utf-8")
    return dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-f]{6});", css))


def _contrast(a, b):
    """WCAG contrast ratio between two #rrggbb colours, 1 (same) to 21."""
    def lum(h):
        parts = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
                   for c in parts]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_everything_readable_clears_its_background():
    """The complaint that caused M83 was 'washed out, hard to read'. The old
    grain band sat at 3.1 to 1 on its paper. Lettering and cargo colours
    must clear the field by the 4.5 to 1 that small text needs, and the
    controls' lettering must clear the controls."""
    c = _palette()
    for name in ("ink", "ink-soft", "crude", "lng", "grain", "alarm",
                 "sound", "rev"):
        for ground in ("field", "deep"):
            r = _contrast(c[name], c[ground])
            assert r >= 4.5, f"--{name} on --{ground} is only {r:.1f} to 1"
    assert _contrast(c["ink"], c["lift"]) >= 4.5
    for block in ("crude", "lng", "grain", "alarm"):
        assert _contrast(c["deep"], c[block]) >= 4.5, (
            f"dark lettering on a --{block} block is hard to read")


def test_red_is_never_a_cargo_colour(client):
    """Red only ever means trouble. The old crude ink (#a34a26) and alarm ink
    (#a02818) were nearly the same red-brown, so an alarm could not stand
    out. And the undisturbed page may not carry a shut strait or a shortage."""
    import colorsys

    def hue(h):
        r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        hh, _, sat = colorsys.rgb_to_hls(r, g, b)
        return hh * 360 if sat > 0.05 else None
    c = _palette()
    alarm = hue(c["alarm"])
    for cargo in ("crude", "lng", "grain"):
        h = hue(c[cargo])
        gap = 180 if h is None else abs((h - alarm + 180) % 360 - 180)
        assert gap > 30, f"--{cargo} is within {gap:.0f} degrees of red"
    body = client.get("/").data.decode("utf-8")
    svg = body[body.index('<svg id="map"'):body.index("</svg>")]
    for mark in ("cp-high", "cp-closed", "node short", "SHUT"):
        assert mark not in svg, f"the undisturbed map prints '{mark}'"


def test_the_map_fills_its_canvas_and_nothing_leaves_it(vm):
    """The old map used the middle half of its frame. Places and straits must
    span most of the canvas and stay inside it."""
    w, h = vm["canvas"]["w"], vm["canvas"]["h"]
    marks = vm["nodes"] + vm["chokepoints"]
    xs, ys = [m["x"] for m in marks], [m["y"] for m in marks]
    assert min(xs) > 0 and max(xs) < w and min(ys) > 0 and max(ys) < h
    assert (max(xs) - min(xs)) / w > 0.85
    assert (max(ys) - min(ys)) / h > 0.80


def test_no_cargo_hides_another_down_a_shared_strait(world):
    """Bands are opaque since M83, so lanes through a strait must sit side by
    side: the offset has to clear half of the widest band, and every strait
    needs its own sideways direction or lanes would cross inside it."""
    widest_half = mapview.MAX_ARC_WIDTH / 2
    for c in ("lng", "grain"):
        assert abs(mapview.LANE_OFFSET[c]) > widest_half, (
            f"{c} would be drawn over the middle of the crude trunk")
    assert mapview.LANE_OFFSET["lng"] * mapview.LANE_OFFSET["grain"] < 0
    for cp in world.chokepoints:
        assert cp.id in mapview.STRAIT_SIDE, (
            f"{cp.id} has no sideways direction in mapview.STRAIT_SIDE")
        assert math.hypot(*mapview.STRAIT_SIDE[cp.id]) == pytest.approx(
            1.0, abs=0.01)


def test_a_lane_shut_to_one_cargo_says_which_on_its_chip():
    """M94: "close lane russia__turkey" on a grain-only closure claimed the
    oil had stopped too."""
    js = (Path(__file__).resolve().parent.parent / "static" / "map.js"
          ).read_text(encoding="utf-8")
    case = js.split('case "close_edge":')[1].split('case "close_node"')[0]
    assert "m.commodity" in case and "nodeNames" in case


def test_the_report_says_when_a_shock_applies_and_rounds_once(client):
    """M98, both found by driving the page. The impact report printed a
    four-month closure as if it lasted all year, an authorised release as
    'store_authorization 0.0', and a bill change of +7.5% as +7.6%
    because the server rounded before the page did."""
    mods = client.get("/api/scenarios/hormuz_2026_timed").get_json()["modifications"]
    report = client.post("/api/shock", json={"modifications": mods}).get_json()["vm"]["report"]
    closure, contest, release = report["actions"]
    assert closure.endswith("Mar to Jun") and contest.endswith("Mar to Jun")
    assert "may release up to 23.5 Mt" in release and "from Mar on" in release
    assert not any("_" in a for a in report["actions"]), "raw engine word on screen"
    bill = report["bill"]
    import app as flask_app
    before = flask_app._solution.total_cost
    exact = 100 * (bill["after"] - before) / before
    assert f"{bill['pct']:.1f}" == f"{exact:.1f}"


def test_the_header_counts_regions_and_straits_not_places(vm, world):
    """M102: the page said "32 regions, 7 chokepoints" for a day. Yanbu is a
    pipe's end and Westridge a loading terminal; the header counts regions
    that produce or use something and passages of water, and names the
    terminal beside them. Under a closed Hormuz the map must also draw the
    Saudi bypass where it really runs: out of Yanbu and east through
    Bab el-Mandeb, with nothing through the shut strait."""
    meta = vm["meta"]
    assert meta["n_nodes"] == len(world.nodes) - 1
    assert meta["n_chokepoints"] == 6 and meta["n_terminals"] == 1
    scn = shock.load_scenario(ROOT / "scenarios" / "hormuz_closed.json")
    after = solver.solve(shock.apply(world, scn))
    out = {f["edge"]: f for f in after.flows
           if f["edge"].startswith("saudi_red_sea__") and f["volume"] > 1}
    assert out and all("bab_el_mandeb" in f["chokepoints"] for f in out.values())
    pipe = next(e for e in world.edges
                if e.id == "saudi_arabia__saudi_red_sea__pipe")
    carried = sum(f["volume"] for f in after.flows if f["edge"] == pipe.id)
    assert carried == pytest.approx(pipe.capacity, abs=1e-3)
    used = {u["chokepoint"]: u for u in after.utilizations}
    assert used["hormuz"]["used"] == pytest.approx(0.0, abs=1e-6)
    assert used["bab_el_mandeb"]["utilization"] < 1.0
