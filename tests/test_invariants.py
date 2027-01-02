"""Invariant tests for Chokepoint — the checkable rules from kickoff §2 and §5.

These guard the design decisions that must never silently break:
  (a) verify.py and run.bat agree on this project's dedicated port (5087),
      and that port collides with no other project on this machine,
  (b) the identity marker is set: MUST_CONTAIN[0] == "Chokepoint · world
      trade network", never empty ("Chokepoint" alone is a common word),
  (c) engine/ imports cleanly with Flask absent — the engine is a pure
      headless package; Flask lives on the other side of the API boundary,
  (d) exactly three commodities in Phase 1 (crude oil, LNG, grain), and the
      dataset ships with DATA_NOTES.md recording sources,
  (e) solves are deterministic — same world in, identical numbers out,
  (f) flow is conserved at every node: what arrives + what is produced =
      what leaves + what is consumed + what goes short,
  (g) no edge or chokepoint carries more than its capacity,
  (h) MONOTONICITY — restricting the network (closing an edge, cutting a
      capacity) can never REDUCE total system cost. This is the beautiful
      tripwire: a shrunken feasible set cannot contain a cheaper optimum, so
      if this ever fires, the model is broken, full stop,
  (i) shortage is explicit, never hidden — unmet demand is reported as a
      number, not absorbed by a fudge,
  (j) prices are the solver's duals, not a separate invented calculation,
  (k) single-period static — solve() takes no time/period argument,
  (l) apply() never mutates the world handed to it,
  (m) the map is fully offline — no external URLs in templates/ or static/,
  (n) every sea lane's distance is measured, not recalled (M7),
  (o) every chokepoint names what KIND of ceiling it has, and shows it on
      screen; and NO chokepoint saturates in the baseline — the §2 tripwire,
      because the baseline is the undisturbed reference everything else is
      compared against (M8),
  (p) the BASELINE feeds itself — no unmet demand with no shock applied,
      because shortage belongs to shocked worlds and baseline shortage means
      the curated supply and demand figures have drifted apart (M9.5).

Engine-dependent tests SKIP with a loud reason until the relevant module
exists (world at M1, solver at M2, shock at M3). They arm themselves
automatically — do not delete the skips, just build the milestones.

Run: python -m pytest tests/test_invariants.py -q
"""
import inspect
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Ports already owned by other projects on this machine (surveyed from their
# verify.py files at M0, 2026-08-24). 5000 is Flask's default and belongs to
# nobody — taking it is how two projects end up fighting over one port.
FORBIDDEN_PORTS = {5000, 5050, 5055, 5057, 5077, 5078, 5079, 5080, 5081,
                   5082, 5083, 5084, 5085, 5086, 8000, 8501, 8503, 8504}

IDENTITY_MARKER = "Chokepoint · world trade network"

# Phase 1 commodities, locked by kickoff §2. Semiconductors are deferred.
COMMODITIES = {"crude_oil", "lng", "grain"}

WORLD_FILE = ROOT / "data" / "world.json"

# How close is "equal" for floating-point money and volumes. Flows are at
# millions-of-tonnes scale, so 1e-6 is far below anything meaningful.
TOL = 1e-6


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def _module_or_skip(name, arrives):
    """Import an engine module or skip the calling test loudly."""
    try:
        return __import__(name, fromlist=["_"])
    except ImportError:
        pytest.skip(f"{name} doesn't exist yet (arrives at {arrives}) — "
                    "this invariant arms itself when it does")


def _world_or_skip():
    """Load the curated world, or skip until M1 has built it."""
    if not WORLD_FILE.exists():
        pytest.skip("data/world.json doesn't exist yet (arrives at M1) — "
                    "this invariant arms itself when it does")
    world_mod = _module_or_skip("engine.world", "M1")
    return world_mod.load(WORLD_FILE)


def _solved_or_skip():
    """Baseline world + its solution, or skip until M2 has a solver."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    return world, solver.solve(world)


def _get(obj, name, default=None):
    """Read `name` off an object OR a dict — so these invariants stay true
    whether the engine returns dataclasses or plain dicts. The rules below
    are about the NUMBERS being right, not about which container holds them;
    freezing the container here would fail an honest refactor for no reason.
    """
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


# ---------------------------------------------------------------- (a) port
def test_port_agreement_between_verify_and_runbat():
    vm = re.search(r"^PORT\s*=\s*(\d+)", _read(ROOT / "verify.py"), re.M)
    rm = re.search(r"set\s+PORT\s*=\s*(\d+)", _read(ROOT / "run.bat"), re.I)
    assert vm, "could not find `PORT = <n>` in verify.py"
    assert rm, "could not find `set PORT=<n>` in run.bat"
    assert vm.group(1) == rm.group(1), (
        f"port mismatch: verify.py={vm.group(1)} run.bat={rm.group(1)}"
    )


def test_port_is_dedicated_not_borrowed():
    vm = re.search(r"^PORT\s*=\s*(\d+)", _read(ROOT / "verify.py"), re.M)
    port = int(vm.group(1))
    assert port not in FORBIDDEN_PORTS, (
        f"port {port} belongs to another project on this machine"
    )


# ------------------------------------------------------ (b) identity marker
def test_identity_marker_is_set():
    src = _read(ROOT / "verify.py")
    m = re.search(r"MUST_CONTAIN\s*=\s*\[[^\n]*\n\s*\"([^\"]*)\"", src)
    assert m, "could not find MUST_CONTAIN[0] in verify.py"
    assert m.group(1) == IDENTITY_MARKER, (
        f"MUST_CONTAIN[0] must be the identity marker {IDENTITY_MARKER!r}, "
        f"got {m.group(1)!r} (an empty or generic marker is a failure, "
        "not a default)"
    )


# ------------------------------------- (c) engine imports with Flask absent
def test_engine_imports_cleanly_with_flask_absent():
    """Import engine and EVERY submodule in a subprocess where any attempt
    to import flask raises. If this fails, a Flask import has leaked across
    the API boundary into the headless engine."""
    probe = (
        "import sys, importlib, importlib.abc, pkgutil\n"
        "class _Block(importlib.abc.MetaPathFinder):\n"
        "    def find_spec(self, name, path=None, target=None):\n"
        "        if name == 'flask' or name.startswith('flask.'):\n"
        "            raise ImportError('BLOCKED: engine tried to import flask')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _Block())\n"
        "import engine\n"
        "for m in pkgutil.walk_packages(engine.__path__, 'engine.'):\n"
        "    importlib.import_module(m.name)\n"
        "print('engine imported clean:', "
        "sorted(n for n in sys.modules if n.startswith('engine')))\n"
    )
    out = subprocess.run([sys.executable, "-c", probe], cwd=ROOT,
                         capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, (
        "engine/ failed to import with Flask blocked:\n" + out.stderr
    )


# ------------------------------------------- (d) three commodities, sourced
def test_exactly_three_commodities():
    """Kickoff §2 locks Phase 1 to crude oil, LNG and grain. A fourth
    commodity appearing here means scope crept in without a decision."""
    world = _world_or_skip()
    raw = _get(world, "commodities", [])
    got = {str(_get(c, "id", c)) for c in raw}
    assert got == COMMODITIES, (
        f"Phase 1 commodities are {sorted(COMMODITIES)}; world.json has "
        f"{sorted(got)}. Semiconductors are deferred by decision, not by "
        "oversight — add a commodity only with a kickoff amendment."
    )


def test_data_notes_exist_and_cite_sources():
    """The dataset is stylized but HONEST: every figure's origin and every
    simplification is written down where a curious human can read it."""
    if not WORLD_FILE.exists():
        pytest.skip("world dataset arrives at M1 — this arms itself then")
    notes = ROOT / "DATA_NOTES.md"
    assert notes.exists(), (
        "DATA_NOTES.md is missing. The curated dataset is only defensible "
        "if its sources and simplifications are recorded alongside it."
    )
    text = _read(notes)
    assert len(text) > 500, "DATA_NOTES.md is too thin to document anything"
    for commodity in ("oil", "LNG", "grain"):
        assert commodity.lower() in text.lower(), (
            f"DATA_NOTES.md never mentions {commodity} — every commodity in "
            "the dataset needs its numbers accounted for"
        )


# ---------------------------------------------------------- (e) determinism
def test_solves_are_deterministic():
    """Same world in, identical numbers out — twice, bit for bit. A solver
    that wobbles makes every before/after diff meaningless."""
    world, first = _solved_or_skip()
    solver = sys.modules["engine.solver"]
    second = solver.solve(world)
    assert _get(first, "total_cost") == _get(second, "total_cost"), (
        "two solves of the same world returned different total costs"
    )
    a = json.dumps(_get(first, "flows"), sort_keys=True, default=str)
    b = json.dumps(_get(second, "flows"), sort_keys=True, default=str)
    assert a == b, "two solves of the same world returned different flows"


# ------------------------------------------------------- (f) flow conserved
def test_flow_is_conserved_at_every_node():
    """For each node and commodity:
         production + imports  ==  consumption + exports + shortage
    Anything else means volume is being created or destroyed inside the
    solver, which would make every downstream number a fiction."""
    world, sol = _solved_or_skip()
    solver = sys.modules["engine.solver"]
    residuals = solver.conservation_residuals(world, sol)
    worst = max((abs(_get(r, "residual", 0.0)) for r in residuals), default=0.0)
    assert worst < TOL, (
        f"flow is not conserved; worst node/commodity residual = {worst:g}. "
        f"Offenders: {[r for r in residuals if abs(_get(r, 'residual', 0.0)) >= TOL][:5]}"
    )


# ---------------------------------------------------- (g) capacity respected
def test_no_edge_exceeds_its_capacity():
    world, sol = _solved_or_skip()
    edges = {_get(e, "id"): e for e in _get(world, "edges", [])}
    over = []
    for rec in _get(sol, "flows", []):
        edge = edges.get(_get(rec, "edge"))
        if edge is None:
            continue
        cap = _get(edge, "capacity")
        if cap is not None and _get(rec, "volume", 0.0) > cap + TOL:
            over.append((_get(rec, "edge"), _get(rec, "volume"), cap))
    assert not over, f"edges carrying more than capacity: {over[:5]}"


def test_no_chokepoint_exceeds_its_capacity():
    """Chokepoints are the whole point: a shared ceiling across every lane
    that squeezes through them. If Hormuz can be oversubscribed, the model
    has nothing to say."""
    world, sol = _solved_or_skip()
    over = []
    for rec in _get(sol, "utilizations", []):
        used, cap = _get(rec, "used", 0.0), _get(rec, "capacity")
        if cap is not None and used > cap + TOL:
            over.append((_get(rec, "chokepoint"), used, cap))
    assert not over, f"chokepoints over capacity: {over[:5]}"


# -------------------------------------------------------- (h) MONOTONICITY
def test_restricting_the_network_never_reduces_total_cost():
    """THE tripwire. Closing an edge shrinks the set of possible answers.
    A smaller set cannot contain a better optimum than the bigger set that
    contains it — so the shocked world's total cost must be >= baseline's,
    every time, for every edge. If this fails, something is wrong in the
    formulation itself, not in the data."""
    import dataclasses

    world, base = _solved_or_skip()
    solver = sys.modules["engine.solver"]
    baseline_cost = _get(base, "total_cost")
    failures = []
    # Restrict the world directly rather than through engine.shock: this is
    # a property of the SOLVER, so it should arm at M2 and not wait for the
    # scenario format at M3.
    for edge in list(_get(world, "edges", [])):
        eid = _get(edge, "id")
        restricted = dataclasses.replace(
            world, edges=[e for e in world.edges if e.id != eid])
        cost = _get(solver.solve(restricted), "total_cost")
        if cost < baseline_cost - TOL:
            failures.append((eid, baseline_cost, cost))
    assert not failures, (
        "closing an edge REDUCED total system cost — the model is broken. "
        f"Offenders (edge, baseline, shocked): {failures[:5]}"
    )


# ------------------------------------------------- (i) shortage is explicit
def test_unmet_demand_is_reported_not_hidden():
    """Demand is inelastic: if the network cannot deliver, the remainder is
    a reported shortage at a painful penalty, never quietly absorbed."""
    world, sol = _solved_or_skip()
    assert _get(sol, "shortages") is not None, (
        "the solution has no `shortages` field — unmet demand must be a "
        "first-class reported number, not an absence"
    )
    solver = sys.modules["engine.solver"]
    penalty = _get(solver, "SHORTAGE_PENALTY", None)
    assert penalty is not None, (
        "engine.solver must expose SHORTAGE_PENALTY — the price of going "
        "short has to be a named, inspectable number"
    )
    costs = [_get(e, "cost", 0.0) for e in _get(world, "edges", [])]
    assert penalty > max(costs, default=0.0), (
        f"SHORTAGE_PENALTY ({penalty}) must exceed the most expensive edge "
        f"({max(costs, default=0.0)}), or the solver will choose to starve "
        "a region rather than pay for a long haul"
    )


# ------------------------------------------------- (j) prices are the duals
def test_prices_come_from_the_duals():
    """Kickoff §2: a node's price proxy IS the solver's dual value, not a
    separate invented calculation. This test proves the number the app shows
    is the one HiGHS returned.

    Demand touches TWO duals, not one (found at M3.5): it sets the IN row's
    right-hand side AND the upper bound on that node's shortage variable,
    because you cannot fail to deliver more than was wanted. So the price is
    the SUM of those two duals. The second is zero unless the region is
    receiving nothing at all — which is exactly the case M2 got wrong — so
    checking only the first term would pass on the baseline while missing
    every cut-off region. Check the sum.
    """
    world, sol = _solved_or_skip()
    prices = _get(sol, "prices")
    assert prices, "the solution exposes no `prices`"
    duals = _get(sol, "duals")
    assert duals is not None, (
        "the solution must carry the raw `duals` it read from the solver, "
        "so the price shown on screen can be traced back to them"
    )
    by_key = {(_get(d, "node"), _get(d, "commodity")): d for d in duals}
    mismatched = []
    for p in prices:
        key = (_get(p, "node"), _get(p, "commodity"))
        d = by_key.get(key)
        if d is None:
            mismatched.append((*key, _get(p, "price"), None))
            continue
        composed = _get(d, "value", 0.0) + _get(d, "shortage_bound", 0.0)
        if abs(_get(p, "price", 0.0) - composed) > TOL:
            mismatched.append((*key, _get(p, "price"), composed))
        # and the price record must carry its own parts, so a number on
        # screen can be taken apart without re-deriving it
        assert _get(p, "dual") is not None, (
            f"price at {key} does not carry the dual it came from")
        assert abs(_get(p, "price", 0.0)
                   - _get(p, "dual", 0.0)
                   - _get(p, "shortage_bound_dual", 0.0)) <= TOL, (
            f"price at {key} is not the sum of the two duals it reports")
    assert not mismatched, (
        "price proxies do not equal the duals they claim to come from: "
        f"{mismatched[:5]}"
    )


# --------------------------------------------------- (k) single-period model
def test_solve_is_single_period_static():
    """Phase 1 is one snapshot of the world in balance. If a time, period or
    step argument shows up in solve(), dynamics arrived without a decision."""
    solver = _module_or_skip("engine.solver", "M2")
    params = set(inspect.signature(solver.solve).parameters)
    smuggled = params & {"t", "time", "period", "step", "timestep",
                         "horizon", "periods", "days"}
    assert not smuggled, (
        f"solve() takes time-like arguments {sorted(smuggled)}; Phase 1 is "
        "a single-period static equilibrium by decision (kickoff §2)"
    )


# --------------------------------------------------------- (l) apply is pure
def test_apply_does_not_mutate_the_world_it_is_given():
    """A shock returns a NEW world. If it edited the baseline in place, the
    'before' half of every before/after comparison would quietly change."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    edges = _get(world, "edges", [])
    if not edges:
        pytest.skip("world has no edges to close")
    before = json.dumps(_get(world, "raw", world), sort_keys=True, default=str)
    shock.apply(world, {"modifications": [
        {"op": "close_edge", "edge": _get(edges[0], "id")}]})
    after = json.dumps(_get(world, "raw", world), sort_keys=True, default=str)
    assert before == after, (
        "apply() mutated the world it was handed; it must return a copy"
    )


# ---------------------------------------------------------- (m) fully offline
def test_map_has_no_external_dependencies():
    """The schematic map is server-generated SVG. No tile services, no CDN
    charting libraries — the app must work with the network unplugged."""
    files = [p for d in ("templates", "static")
             for p in (ROOT / d).rglob("*") if p.is_file()]
    if not files:
        pytest.skip("no templates/ or static/ files yet (arrive at M4)")
    offenders = []
    for path in files:
        for n, line in enumerate(_read(path).splitlines(), 1):
            if re.search(r"https?://|(?<!\w)//(cdn|unpkg|tile)", line):
                offenders.append(
                    f"{path.relative_to(ROOT)}:{n}: {line.strip()[:80]}")
    assert not offenders, (
        "external URLs found — the map must be fully offline:\n"
        + "\n".join(offenders[:10])
    )


# ------------------------------------------- (n) sea distances are measured
def test_no_sea_lane_distance_is_recalled():
    """M7: every sea lane's distance is measured by a routing tool, not read
    off a world map.

    THE 8 PIPELINES ARE DELIBERATELY OUTSIDE THIS CHECK — a pipeline is not a
    sea route, and a sea-routing tool cannot measure one. So are the five
    lanes the dataset itself describes as overland or landlocked (the three
    Caspian lanes, russia->china 'overland rail and road', and
    canada->united_states 'pipeline and rail'). Those keeping `recollection`
    is the honest outcome, not a gap to close by inventing numbers.
    """
    allowed = {
        "caspian__china", "caspian__europe_med", "caspian__turkey",
        "russia__china", "canada__united_states",
    }
    world = _world_or_skip()
    offenders = []
    # Read from the raw dataset, so this checks what is actually on disk.
    for e in world.raw["edges"]:
        if e.get("mode") != "sea" or e["id"] in allowed:
            continue
        src = e["distance_km"].get("src", "")
        if src == "recollection":
            offenders.append(e["id"])
    assert not offenders, (
        "these sea lanes still carry a recalled distance:\n  "
        + "\n  ".join(offenders)
        + "\nEither measure them, or add them to `allowed` WITH a written "
          "reason in DATA_NOTES for why a routing tool cannot measure them."
    )


def test_measured_distances_name_the_tool_and_version():
    """A `computed` tag must say what computed it, so the number is
    reproducible and cannot be confused with arithmetic on sourced figures."""
    world = _world_or_skip()
    computed = [e for e in world.raw["edges"]
                if e["distance_km"].get("src", "").startswith("computed:")]
    assert computed, "M7 measured the sea lanes; none are tagged computed"
    for e in computed:
        src = e["distance_km"]["src"]
        assert re.match(r"^computed:[a-z0-9_.-]+@[0-9]+\.[0-9]+", src), (
            f"{e['id']} has a computed tag without tool@version: {src!r}")


# ------------------------------------- (o) chokepoint ceilings say what
#                                           kind of ceiling they are (M8)
def test_every_chokepoint_names_its_capacity_basis():
    """A saturation claim has to name the evidence underneath it.

    Three of the six passages have no published capacity at all — the ceiling
    is inferred from observed traffic — and three do better. Showing one
    blanket caveat on all six hid that difference; `capacity_basis` is what
    makes it visible, so it must be present, allowed, and REACH THE SCREEN.
    """
    world = _world_or_skip()
    world_mod = _module_or_skip("engine.world", "M1")
    allowed = set(world_mod.CAPACITY_BASES)
    assert allowed, "engine.world must publish the allowed CAPACITY_BASES"

    bad = [(c["id"], c.get("capacity_basis"))
           for c in world.raw["chokepoints"]
           if c.get("capacity_basis") not in allowed]
    assert not bad, (
        "these chokepoints carry no allowed capacity_basis "
        f"(allowed: {sorted(allowed)}):\n  "
        + "\n  ".join(f"{cid}: {basis!r}" for cid, basis in bad))


def test_a_ceiling_is_a_real_capacity_times_a_modelled_share():
    """M8: `capacity` is a PRODUCT, and both halves must survive to the
    dataset so the number on screen can be taken apart.

    The share is a fraction: above 1.0 it would be a gross-up wearing a
    share's clothes, which is precisely the confusion this restructure
    removed.
    """
    world = _world_or_skip()
    for c in world.raw["chokepoints"]:
        cid = c["id"]
        real = c["capacity_real"]["value"]
        share = c["modelled_share"]["value"]
        cap = c["capacity"]["value"]
        assert real > 0, f"{cid}: capacity_real must be positive"
        assert 0.0 < share <= 1.0, (
            f"{cid}: modelled_share {share} is not a fraction of "
            "capacity_real")
        assert abs(cap - real * share) < 1e-3, (
            f"{cid}: capacity {cap} != capacity_real {real} x modelled_share "
            f"{share}. The solver consumes the product, so a stated "
            "derivation that does not produce the stated number is a "
            "plausible-but-wrong figure on screen.")
        assert c["modelled_share"].get("note"), (
            f"{cid}: modelled_share carries no reasoning. This is the number "
            "that decides whether saturation still means anything — it gets "
            "argued, not asserted.")


def test_capacity_basis_reaches_the_view_model():
    """Declared architecture: any number the browser shows exists in
    `mapview.py` first. A basis nobody can see is a basis nobody is warned
    by, so this checks the panel actually carries it."""
    world, sol = _solved_or_skip()
    try:
        import mapview
    except ImportError:
        pytest.skip("mapview.py doesn't exist yet (arrives at M4)")
    vm = mapview.view_model(world, sol)
    for cp in world.chokepoints:
        panel = vm["chokepoint_panel"][cp.id]
        assert panel["capacity_basis"] == cp.capacity_basis
        assert panel["capacity_basis_label"], f"{cp.id}: basis has no label"
        assert panel["capacity_basis_note"], f"{cp.id}: basis has no caveat"
        assert panel["capacity_real"] > 0
        assert 0.0 < panel["modelled_share"] <= 1.0


def _straits(world):
    """Ids of the ceilings that are passages of water (M101). A loading
    TERMINAL held as a shared ceiling (Canada's Westridge) is left out of
    the undisturbed-world checks, and the reason is what the checks are
    for: a strait running full with no shock means its ceiling or its
    modelled share is wrong, because no real strait is full in an ordinary
    year. A single export terminal running full is an ordinary state. It is
    still REPORTED: Westridge runs at 100% in the model's ordinary year
    against 73% in the real 2025 (0.459 of 0.63 million b/d), and that gap
    is in DATA_NOTES M101 as a gap, not hidden by this filter."""
    return {c.id for c in world.chokepoints
            if getattr(c, "kind", "strait") == "strait"}


def test_no_chokepoint_saturates_in_the_baseline():
    """THE §2 TRIPWIRE, and it fires as a test rather than waiting to be
    noticed.

    The baseline is the undisturbed reference every scenario is compared
    against. A chokepoint at or above its ceiling with NO shock applied means
    the ceiling or the modelled share is wrong — and the correct response is
    to bring that finding to the human, never to quietly tune the share down
    until it stops happening.
    """
    world, sol = _solved_or_skip()
    hot = [(u["chokepoint"], u["utilization"], u["used"], u["capacity"])
           for u in sol.utilizations if u["utilization"] >= 1.0 - TOL
           and u["chokepoint"] in _straits(world)]
    assert not hot, (
        "these chokepoints saturate with NO shock applied:\n  "
        + "\n  ".join(f"{cid}: {used:,.1f} of {cap:,.1f} Mt/yr "
                       f"({util * 100:.1f}%)"
                       for cid, util, used, cap in hot)
        + "\n\nThat is a finding about the ceiling or the modelled share, "
          "not a number to tune away. See the M8 section of DATA_NOTES.md.")


# --------------------------------- (p) the baseline feeds itself (M9.5)
def test_no_shortage_in_the_baseline():
    """THE TRIPWIRE M9 NEEDED AND DID NOT HAVE.

    Shortage is a legitimate, deliberate output of this model — that is the
    whole point of kickoff §2's inelastic demand. But it belongs to SHOCKED
    worlds. The baseline is the undisturbed reference every scenario is
    measured against, and all three commodities have surplus production in
    the real world, so unmet demand with no shock applied means the curated
    supply and demand figures have drifted out of agreement.

    This is not hypothetical. M9 sourced the LNG demand side, left supply on
    recollection, and tipped world LNG into a 4.1 Mt deficit — which, because
    demand is inelastic, put EVERY LNG price in the world at the shortage
    penalty and made all of them meaningless. Nothing failed. The suite went
    green and the number on screen was fiction. M9.5 fixed the data; this
    test is what stops it happening quietly again.

    If this fires, the fix is to reconcile the dataset — never to raise a
    figure until the shortage disappears.
    """
    world, sol = _solved_or_skip()
    short = [(s["node"], s["commodity"], s["volume"])
             for s in sol.shortages if s["volume"] > 1e-6]
    assert not short, (
        "the BASELINE leaves demand unmet, with no shock applied:\n  "
        + "\n  ".join(f"{n} {c}: {v:,.2f} Mt/yr" for n, c, v in short)
        + "\n\nEvery price for an affected commodity is now pinned near "
          "SHORTAGE_PENALTY and carries no information about relative "
          "scarcity. Reconcile supply and demand against a sourced total — "
          "see the M9.5 section of DATA_NOTES.md — rather than inflating a "
          "figure until the shortage goes away."
    )


# --------------------------------- (q) the 2026 backtest direction (M10)
def test_the_2026_backtest_direction_holds():
    """THE BACKTEST, AS A TRIPWIRE rather than prose.

    Until M10 the 2026 Hormuz backtest lived only in DATA_NOTES.md — it
    scored the dataset but guarded nothing. This encodes its DIRECTIONS:
    throttle Hormuz to what it observably passed in 2Q26 and the model must
    strand Gulf production, sell Saudi and Iraqi crude down, and cut LNG
    through the strait. Any data or model change that breaks that mechanism
    fires here immediately.

    Bands are deliberately rough. The point is to catch the mechanism dying,
    never to freeze today's arithmetic — a data edit that moves Saudi's cut
    from -17% to -12% is a diff to read, not a failure. Observed 2026, from
    eia_steo_3d / eia_steo_chokepoints (all quoted in the scenario file):
    Saudi crude 9.17 -> 6.73 million b/d (-26.6%), Iraq 3.40 -> 1.52
    (-55.3%), Kuwait 2.07 -> 0.79 (-61.8%), LNG through Hormuz 11.7 -> 0.8
    Bcf/d (-93.2%). Model at M10: Saudi -16.7%, Iraq -78.7%, LNG through
    Hormuz -31.6%, 351 Mt/yr of Gulf production stranded.

    The LNG band is wide open downward ON PURPOSE: the model cuts LNG far
    less than reality did (the fix #6 structural miss — the LP rations a
    contested strait by cargo value, reality rationed it by war-risk
    insurance). Asserting the model KEEPS LNG flowing would enshrine the
    miss; if fix #6 ever lands and LNG through Hormuz collapses, this test
    must keep passing.
    """
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    scn_file = ROOT / "scenarios" / "hormuz_2026.json"
    if not scn_file.exists():
        pytest.skip("scenarios/hormuz_2026.json doesn't exist yet "
                    "(arrives at M3) — this invariant arms itself when it does")
    scenario = shock.load_scenario(scn_file)
    before = solver.solve(world)
    after = solver.solve(shock.apply(world, scenario))
    d = shock.diff(before, after)

    # The mechanism's precondition: the throttled strait actually binds.
    hz = d.chokepoint_change("hormuz")
    assert hz["utilization_after"] >= 0.99, (
        f"Hormuz is at {hz['utilization_after']:.1%} under the 2026 backtest "
        "scenario — the throttle no longer binds, so the backtest is not "
        "testing anything. Was the scenario factor or the ceiling changed?")
    assert hz["rent_after"] > TOL, (
        "Hormuz carries no congestion rent under the 2026 throttle — the "
        "constraint the whole backtest turns on is not constraining.")

    prod = {(p["node"], p["commodity"]): p for p in d.production_changes}

    # Saudi crude sold DOWN — observed -26.6%. Held up (rightly) by the
    # sourced East-West bypass pipeline, so the band sits below Iraq's.
    saudi = prod.get(("saudi_arabia", "crude_oil"))
    assert saudi is not None and saudi["delta"] < 0, (
        "Saudi crude sold did not fall under the 2026 Hormuz throttle. "
        "Observed 2026: 9.17 -> 6.73 million b/d.")
    assert -0.60 <= saudi["pct"] <= -0.05, (
        f"Saudi crude sold moved {saudi['pct']:+.1%} — outside the rough "
        "band [-60%, -5%] around the mechanism (bypass pipeline holds most "
        "exports, the rest is cut). Read the diff before touching this band.")

    # Iraqi crude sold DOWN, hard — observed -55.3%, and Iraq has no bypass.
    iraq = prod.get(("iraq", "crude_oil"))
    assert iraq is not None and iraq["delta"] < 0, (
        "Iraqi crude sold did not fall under the 2026 Hormuz throttle. "
        "Observed 2026: 3.40 -> 1.52 million b/d.")
    assert iraq["pct"] <= -0.30, (
        f"Iraqi crude sold moved only {iraq['pct']:+.1%}. Iraq has no "
        "Hormuz bypass, so a throttle this deep must cut it hard "
        "(observed 2026: -55.3%; model at M10: -78.7%).")

    # LNG through Hormuz DOWN — observed -93.2%. See the docstring for why
    # there is deliberately no floor under this one.
    def lng_thru_hormuz(sol):
        return sum(f["volume"] for f in sol.flows
                   if f["commodity"] == "lng" and "hormuz" in f["chokepoints"])
    lng_b, lng_a = lng_thru_hormuz(before), lng_thru_hormuz(after)
    assert lng_b > TOL, "no LNG transits Hormuz in the BASELINE — Qatar fell out of the model?"
    assert lng_a < lng_b * 0.90, (
        f"LNG through Hormuz moved {lng_b:.1f} -> {lng_a:.1f} Mt/yr — not "
        "even a 10% cut under a throttle to 2Q26 transit. Observed 2026: "
        "11.7 -> 0.8 Bcf/d.")

    # Gulf production stranded — wells fine, buyers fine, barrels stuck.
    GULF = {"saudi_arabia", "iraq", "kuwait", "iran", "uae", "qatar"}
    stranded = sum(-p["delta"] for p in d.production_changes
                   if p["delta"] < 0 and p["node"] in GULF)
    assert stranded >= 100.0, (
        f"only {stranded:.1f} Mt/yr of Gulf production is stranded by the "
        "2026 throttle (model at M10: 351). The backtest's central "
        "prediction — Gulf producers cannot sell — is gone.")


# --------------------------------- (r) contested straits (M12)
def _contest(world, shock, severity, chokepoint="hormuz"):
    return shock.apply(world, {"name": f"contest {severity}",
                               "modifications": [
                                   {"op": "contest_chokepoint",
                                    "chokepoint": chokepoint,
                                    "severity": severity}]})


def test_contest_severity_zero_is_a_bitexact_noop():
    """Declared at M12: severity 0 must change NOTHING — not cost, not one
    flow. The baseline is never contested, so the premium machinery being
    inert at zero is what keeps every pre-M12 result exactly reproducible."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    base = solver.solve(world)
    zero = solver.solve(_contest(world, shock, 0.0))
    assert zero.total_cost == base.total_cost, (
        f"a severity-0 contest moved total cost {base.total_cost!r} -> "
        f"{zero.total_cost!r}. Zero fear must be zero change, bit for bit.")
    assert zero.flows == base.flows, (
        "a severity-0 contest changed the flow plan. Zero fear must be "
        "zero change, bit for bit.")


def test_a_contested_world_is_never_cheaper():
    """The cost-side analogue of restriction monotonicity, declared at M12:
    a contest RAISES cost coefficients, and raising a coefficient cannot
    lower the optimum of a minimisation over non-negative variables. It
    also cannot fall as severity rises. If either fires, the model is
    broken, full stop — same standing as the restriction tripwire."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    base = solver.solve(world).total_cost
    at_1 = solver.solve(_contest(world, shock, 1.0)).total_cost
    at_2 = solver.solve(_contest(world, shock, 2.0)).total_cost
    assert at_1 >= base - TOL, (
        f"contesting Hormuz CUT total cost {base:,.1f} -> {at_1:,.1f}. "
        "Raising a cost coefficient cannot lower the optimum.")
    assert at_2 >= at_1 - TOL, (
        f"raising severity 1.0 -> 2.0 CUT total cost {at_1:,.1f} -> "
        f"{at_2:,.1f}. More fear cannot make the world cheaper.")


def test_contest_leaves_the_given_world_untouched():
    """apply() purity covers the new op: contesting a strait returns a NEW
    world; the baseline's chokepoints stay at severity zero."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    shocked = _contest(world, shock, 1.5)
    assert all(c.contested_severity == 0.0 for c in world.chokepoints), (
        "apply() wrote a contest severity back onto the world it was given "
        "— the baseline of every comparison just became the shocked world.")
    assert any(c.contested_severity == 1.5 for c in shocked.chokepoints)


def test_war_risk_premium_carries_provenance():
    """Declared architecture (M12): the premium is DATA with a stated
    derivation. Every quantity in the war_risk block carries a src tag, and
    premium_per_tonne really is rate x hull / cargo — a stated derivation
    that does not produce the stated number is a plausible-but-wrong figure
    reaching the solver's objective."""
    world = _world_or_skip()
    wr = world.raw.get("war_risk")
    assert isinstance(wr, dict), (
        "data/world.json carries no war_risk block — the loader should "
        "have refused it (M12)")
    rate = wr["rate_of_hull_value"]["value"]
    for c in sorted(world.commodities):
        for part in ("hull_value_usd", "cargo_per_transit_t",
                     "premium_per_tonne"):
            q = wr[part][c]
            assert q.get("src"), f"war_risk {part}[{c}] has no src tag"
            assert q.get("note"), f"war_risk {part}[{c}] has no note"
        derived = (rate * wr["hull_value_usd"][c]["value"]
                   / wr["cargo_per_transit_t"][c]["value"])
        stated = wr["premium_per_tonne"][c]["value"]
        assert abs(stated - derived) <= 1e-3, (
            f"war_risk premium_per_tonne[{c}] is {stated} but its own "
            f"components derive {derived:.4f}")
        # And the loader must expose exactly the stated number.
        assert world.war_risk_premium[c] == stated


# ===================================================================== #
#  M13 — THE MODEL WARTS
#  Two invariants declared in the Phase 3 kickoff §5, plus the schema
#  check that makes the first of them enforceable.
# ===================================================================== #

# What each overland lane may carry, and why — the arguments are made lane
# by lane in DATA_NOTES.md (M13). This table is the enforceable half: if
# someone widens a lane's commodity list in tools/build_world.py without
# arguing for it, this fires.
OVERLAND_LANES = {
    "canada__united_states": ("crude_oil", "grain"),
    "caspian__china":        ("crude_oil", "grain"),
    "caspian__europe_med":   ("crude_oil", "grain"),
    "caspian__turkey":       ("crude_oil",),
    "russia__china":         ("crude_oil", "grain"),
}


def test_every_edge_declares_a_transport_mode_the_model_knows():
    """Declared architecture (M13): `mode` is not decoration. It is the
    reason a lane's commodity list is what it is, so an unrecognised value
    would be silently treated as a sea lane — which is exactly the M1 bug
    this milestone fixes, arriving by a different door."""
    world = _world_or_skip()
    world_mod = _module_or_skip("engine.world", "M1")
    known = set(world_mod.TRANSPORT_MODES)
    assert known == {"sea", "pipeline", "overland"}, (
        f"TRANSPORT_MODES is {sorted(known)}. A fourth kind of transport is "
        "a modelling decision, not a commit.")
    for e in world.edges:
        assert e.mode in known, (
            f"edge {e.id!r} has mode {e.mode!r}, which the model does not "
            f"know. Valid modes: {', '.join(sorted(known))}.")


def test_overland_lanes_never_carry_a_commodity_they_cannot():
    """THE M13 INVARIANT. M1 gave every lane `mode: sea` and all three
    commodities, including the five the dataset's own notes describe as
    landlocked or overland. The cost of that shortcut, measured: a 1,500 km
    rail-and-pipeline lane moved 109.4 Mt/yr of LNG from the United States
    into Canada, and Canada — which produces 2.2 Mt of LNG — then shipped
    111.7 Mt of it back out to Europe and Japan. The US LNG export business
    was happening from Canada, by rail.

    LNG is the commodity that cannot make the trip: an LNG cargo here is a
    cryogenic ship's cargo, and the world's overland gas trade is PIPELINE
    GAS, a different product this model does not carry. Crude and grain do
    move by rail and pipe, so which of them survives is argued per lane in
    DATA_NOTES.md — never a global rule, and never a cost fudge."""
    world = _world_or_skip()
    overland = {e.id: e for e in world.edges if e.mode == "overland"}
    assert set(overland) == set(OVERLAND_LANES), (
        f"the overland lanes are now {sorted(overland)}, but this test "
        f"knows {sorted(OVERLAND_LANES)}. A lane changing mode needs its "
        "own argument in DATA_NOTES.md before it changes here.")
    for eid, allowed in OVERLAND_LANES.items():
        got = tuple(sorted(overland[eid].commodities))
        assert got == tuple(sorted(allowed)), (
            f"overland lane {eid!r} carries {got}, expected "
            f"{tuple(sorted(allowed))}. Widening it needs the per-lane "
            "argument in DATA_NOTES.md, not just an edit here.")
        assert "lng" not in got, (
            f"overland lane {eid!r} carries LNG. Overland gas is pipeline "
            "gas, not a cryogenic cargo — this is the M13 wart returning.")


def test_the_canada_us_lane_carries_no_lng_in_the_baseline():
    """The M13 checkpoint as a test, stated in flows rather than schema.
    The lane may exist and may carry crude and grain; what it must never
    again do is float a gas cargo down a railway."""
    world, sol = _solved_or_skip()
    vol = sol.flow_on("canada__united_states", "lng")
    assert vol == 0.0, (
        f"canada__united_states is moving {vol:,.4f} Mt/yr of LNG. Before "
        "M13 this was 109.4 Mt/yr and it is the wart the milestone exists "
        "to remove.")


def test_closing_one_commodity_leaves_the_others_flowing():
    """Declared at M13: `close_edge` takes an optional `commodity`, and a
    sanction on one cargo must not quietly stop the rest. Japan barred
    Russian crude in 2022 and deliberately kept taking Sakhalin LNG; until
    M13 this model could not say so, and `russia_sanctioned.json`'s own
    notes apologised for it."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    base = solver.solve(world)
    lane = "russia__japan"
    assert base.flow_on(lane, "crude_oil") > 0 and base.flow_on(lane, "lng") > 0, (
        f"{lane} no longer carries both crude and LNG in the baseline, so "
        "it can no longer demonstrate this invariant — pick another lane "
        "that does rather than deleting the test.")

    one = shock.apply(world, {"name": "crude only", "modifications": [
        {"op": "close_edge", "edge": lane, "commodity": "crude_oil"}]})
    both = shock.apply(world, {"name": "whole lane", "modifications": [
        {"op": "close_edge", "edge": lane}]})
    assert one.edge(lane).commodities == ["lng"], (
        f"barring crude from {lane} left {one.edge(lane).commodities!r}; "
        "expected the LNG to survive alone (grain was never on this lane).")

    a, b = solver.solve(one), solver.solve(both)
    assert a.flow_on(lane, "crude_oil") == 0.0, "the barred cargo still sails"
    assert a.flow_on(lane, "lng") > 0.0, (
        "the per-commodity closure stopped the LNG too, which is the whole "
        "thing it exists not to do")
    assert b.flow_on(lane, "lng") == 0.0, (
        "closing the whole lane left LNG on it — omitting `commodity` must "
        "still mean what it meant before M13")
    # And the blunt instrument costs more, which is the point of the field.
    assert b.total_cost > a.total_cost, (
        "closing the lane to everything was not dearer than closing it to "
        "crude alone — then the new field buys nothing")


# ===================================================================== #
#  M14 — THE CONTESTED BACKTEST
#  The direction the priced contest produces, encoded. Declared in the
#  Phase 3 kickoff §5, and armed only because the mechanism succeeded.
# ===================================================================== #

def _thru_hormuz(sol, commodity):
    return sum(f["volume"] for f in sol.flows
               if f["commodity"] == commodity and "hormuz" in f["chokepoints"])


def test_the_contested_backtest_cuts_lng_deeper_than_crude():
    """THE PHASE 3 RESULT, AS A TRIPWIRE.

    The 2026 backtest's dominant error was that the LP handed a contested
    strait's surviving capacity to LNG while reality cut LNG first and
    hardest. Phase 3 priced the fear instead of quota-ing the outcome:
    a per-tonne war-risk premium derived from sourced components (rate x
    hull value / cargo per transit — an LNG carrier's hull is worth more
    and carries less, so its per-tonne premium is ~9x crude's). Under the
    contested backtest the ordering now comes out right — LNG is cut
    proportionally DEEPER than crude — and that direction is what this
    guards.

    Bands are deliberately rough, like the M10 tripwire beside it: the
    point is to catch the mechanism dying, never to freeze today's
    arithmetic. Observed 2026 (eia_steo_chokepoints, quoted in the
    scenario file): crude through Hormuz -77.3%, LNG -93.2%. Model at
    M14: crude -70.9%, LNG -100.0%.

    NOTE the model OVERSHOOTS on LNG rather than falling short, and that
    is written up in DATA_NOTES M14 — the LP rations bang-bang where
    reality rationed gradually, and part of the observed -93.2% is Ras
    Laffan being physically offline (M11 finding (d)), which this
    scenario deliberately does not impose. Do not "fix" the overshoot by
    tuning the premium; it is derived data, and tuning it to an outcome
    is the move M8 forbade at chokepoints and M9 at shortages.
    """
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    scn_file = ROOT / "scenarios" / "hormuz_2026_contested.json"
    if not scn_file.exists():
        pytest.skip("scenarios/hormuz_2026_contested.json doesn't exist yet "
                    "(arrives at M14) — this invariant arms itself when it does")

    before = solver.solve(world)
    after = solver.solve(shock.apply(world, shock.load_scenario(scn_file)))

    crude_b, crude_a = _thru_hormuz(before, "crude_oil"), _thru_hormuz(after, "crude_oil")
    lng_b, lng_a = _thru_hormuz(before, "lng"), _thru_hormuz(after, "lng")
    assert crude_b > TOL and lng_b > TOL, (
        "the BASELINE moves no crude or no LNG through Hormuz, so there is "
        "nothing for the contest to ration — check the dataset before this "
        "test.")
    crude_pct = (crude_a - crude_b) / crude_b
    lng_pct = (lng_a - lng_b) / lng_b

    assert lng_pct < crude_pct, (
        f"LNG through Hormuz fell {lng_pct:+.1%} against crude's "
        f"{crude_pct:+.1%} — the contested strait is NOT cutting LNG deeper "
        "than crude, which is the whole finding Phase 3 exists to produce. "
        "Observed 2026: LNG -93.2%, crude -77.3%.")
    assert lng_pct <= -0.80, (
        f"LNG through Hormuz fell only {lng_pct:+.1%} under the contested "
        "backtest (model at M14: -100.0%, observed -93.2%). The premium "
        "asymmetry has stopped biting.")
    # The regression guard: crude was nearly right at M10 and must survive.
    assert -0.95 <= crude_pct <= -0.50, (
        f"crude through Hormuz moved {crude_pct:+.1%}, outside the rough "
        "band [-95%, -50%] around the observed -77.3%. Pricing the contest "
        "must not wreck the rows that were already close.")


def test_pricing_the_contest_does_not_change_how_much_gets_through():
    """The mechanism, stated precisely — and it is easy to get backwards.

    Under a BINDING throttle the ceiling fixes how much crosses the strait,
    so it also fixes how much demand goes unmet. The premium cannot change
    either. What it changes is WHICH cargo fills the ceiling. That is
    exactly what DATA_NOTES fix #6 asked for ('how a contested chokepoint
    rations its remaining capacity'), and stating it as a test stops anyone
    reading the contested backtest as 'the contest made the shortage worse'.
    """
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    files = [ROOT / "scenarios" / f
             for f in ("hormuz_2026.json", "hormuz_2026_contested.json")]
    if not all(f.exists() for f in files):
        pytest.skip("both backtest scenarios arrive by M14 — this invariant "
                    "arms itself when they do")

    sols = [solver.solve(shock.apply(world, shock.load_scenario(f)))
            for f in files]
    throttled, contested = sols
    for s in sols:
        u = s.utilization_of("hormuz")
        assert u["utilization"] >= 0.99, (
            "Hormuz does not bind under a backtest scenario, so this "
            "invariant's premise (a binding ceiling) does not hold.")

    unmet = [sum(x["volume"] for x in s.shortages) for s in sols]
    assert abs(unmet[0] - unmet[1]) <= 0.5, (
        f"unmet demand moved {unmet[0]:,.1f} -> {unmet[1]:,.1f} Mt/yr when "
        "the contest was priced onto an already-binding throttle. With the "
        "ceiling fixed, total delivered tonnage is fixed and so is the "
        "deficit — the premium cannot shorten the queue.")
    # AMENDED AT M19.5, deliberately. The original second assertion was
    # that the shortage COMPOSITION differs between the two worlds — true
    # on the uniform-penalty model, where the premium was the only thing
    # distinguishing one buyer from another and M14 proved it re-sorted
    # the queue. With demand VALUES in the data (M18/M19.5), the values
    # dominate the severity-1.0 fear differentials and the allocation can
    # legitimately be identical in both worlds. What must still be true,
    # and keeps this test non-vacuous: fear is not free — the contested
    # bill exceeds the throttle-only bill by the premium paid by whatever
    # still crosses.
    assert (contested.total_cost - throttled.total_cost) > 100.0, (
        "the contested backtest costs no more than the throttle-only one, "
        "so the premium charged nothing at all — the contest op is dead.")


# --------------------------------------------------------------------- #
#  (r) M17 — tranched demand: the two architecture pins
# --------------------------------------------------------------------- #

def test_absent_tranches_is_the_uniform_penalty_bit_exact():
    """Demand without a tranche block must solve EXACTLY as it did before
    M17 — one implicit tranche covering all demand at SHORTAGE_PENALTY.
    Not approximately: the untranched world's LP must be the identical LP,
    so the totals, flows and prices are equal to the last bit. This is
    what let the mechanism land with zero data change (the M12 pattern:
    dataset unchanged, solution ZERO differences)."""
    solver = _module_or_skip("engine.solver", "M2")
    from engine.world import Edge, Node, World

    def build(tranches):
        a = Node(id="A", name="A", xy=(0, 0),
                 production={"crude_oil": 3.0},
                 consumption={"crude_oil": 0.0})
        c = Node(id="C", name="C", xy=(0, 0),
                 production={"crude_oil": 0.0},
                 consumption={"crude_oil": 10.0},
                 tranches=tranches)
        e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
                 chokepoints=[], commodities=["crude_oil"], mode="sea",
                 distance_km=5000)
        return World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                     chokepoints=[], raw={})

    implicit = solver.solve(build({}))
    explicit = solver.solve(build({"crude_oil": [
        {"label": "demand", "share": 1.0,
         "value": solver.SHORTAGE_PENALTY}]}))
    assert implicit.total_cost == explicit.total_cost
    assert implicit.flows == explicit.flows
    assert implicit.prices == explicit.prices
    assert implicit.shortages == explicit.shortages


def test_aggregate_shortage_is_the_sum_of_its_tranches():
    """`solution.shortages` keeps its locked M0 shape — the sum over
    tranches — so every pre-M17 consumer reads what it always read, and
    the detail must reconcile to it exactly. Checked on the real world
    under a closure (untranched today, tranched after M18: the identity
    must hold either way) and on a hand-tranched toy."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")

    shocked = shock.apply(world, {"name": "shut hormuz", "modifications": [
        {"op": "close_chokepoint", "chokepoint": "hormuz"}]})
    sol = solver.solve(shocked)
    assert sol.shortages, "closing Hormuz must strand someone"

    detail = {}
    for t in sol.shortage_detail:
        key = (t["node"], t["commodity"])
        detail[key] = detail.get(key, 0.0) + t["unmet"]
    for s in sol.shortages:
        key = (s["node"], s["commodity"])
        assert s["volume"] == pytest.approx(detail.get(key, 0.0),
                                            abs=1e-9), (
            f"aggregate shortage at {key} does not equal the sum of its "
            "tranche detail — the two views of one number have drifted")
    # and no detail row claims shortage the aggregate does not know about
    agg = {(s["node"], s["commodity"]): s["volume"] for s in sol.shortages}
    for key, v in detail.items():
        if v > TOL:
            assert key in agg, (
                f"tranche detail reports unmet demand at {key} that the "
                "aggregate list omits")


def test_the_2022_backtest_direction_holds():
    """THE SECOND BACKTEST (M20): the 2022 European gas crisis as a pure
    rationing-by-price event — no chokepoint, no premium, just a desperate
    buyer entering the market. What the tranche mechanism must reproduce,
    and does:

      * Europe's new demand is served in full (nobody outbids a buyer
        still valued at the uniform penalty),
      * every captive/inelastic core stays fed,
      * the ENTIRE shed lands on price-sensitive tranches, and
      * its size is demand-minus-slack (~29 Mt/yr; loose band).

    What this test deliberately does NOT assert: WHICH nodes shed. The
    model sheds japan/south_korea's switchable slices where reality shed
    china/india/pakistan — because the switchable stop-price is one
    global 303.01/t (recollection, the dataset's weakest number) and
    freight then decides the geography. The M20 sensitivity records show
    a 20% asymmetry in that one number moves the shed onto india or
    china, i.e. the geography is a data-resolution question, not a
    mechanism failure — and asserting the model's current geography would
    pin the wrong thing. See DATA_NOTES.md M20."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    scn = ROOT / "scenarios" / "europe_2022_gas.json"
    if not scn.exists():
        pytest.skip("scenarios/europe_2022_gas.json arrives at M20 — this "
                    "invariant arms itself when it does")
    sol = solver.solve(shock.apply(world, shock.load_scenario(scn)))

    eu_unmet = sum(s["volume"] for s in sol.shortages
                   if s["node"] in ("europe_nw", "europe_med",
                                    "united_kingdom"))
    assert eu_unmet < 0.5, (
        f"Europe goes {eu_unmet:,.1f} Mt short of the LNG it is bidding "
        "for — the desperate buyer lost, which is not what 2022 did and "
        "not what a penalty-valued buyer can do against tranche values.")

    core_unmet = sum(t["unmet"] for t in sol.shortage_detail
                     if t["tranche"] in ("captive core", "inelastic core"))
    assert core_unmet < 0.5, (
        f"{core_unmet:,.1f} Mt of CAPTIVE-CORE demand went unserved under "
        "a pure price event — the cores must be the last to go, and in "
        "2022 they demonstrably held.")

    total = sum(s["volume"] for s in sol.shortages)
    # RE-READ AT M86.5, and predicted before the run
    # (snapshots/pre_m86/EXPECTATIONS_M86_5.md, prediction 9: 8-20 Mt).
    # The band was 20-40 around "surge +47.2 minus idle capacity ~18.3".
    # Both terms moved for a stated reason: demand is now NET of what
    # each importer buys from exporters the model leaves out (so the
    # same scenario factor is a smaller surge), and the idle capacity is
    # the SOURCED spare of data/m86_staging/giignl_net.json (26.2 Mt).
    # The shed lands at 13.6. The mechanism on trial is unchanged and is
    # asserted on either side of this line.
    assert 8.0 <= total <= 20.0, (
        f"total unmet is {total:,.1f} Mt/yr; M86.5 measured 13.6 on the "
        "netted LNG ledger (surge minus the sourced 26.2 Mt of spare). "
        "Far outside 8-20, the supply slack or the scenario factor has "
        "drifted — a diff to read, not a number to tune.")

    switch_unmet = sum(t["unmet"] for t in sol.shortage_detail
                       if t["tranche"] in ("switchable", "elastic margin"))
    assert switch_unmet == pytest.approx(total, abs=0.5), (
        "part of the shed landed outside the price-sensitive tranches — "
        "rationing by willingness to pay is the mechanism on trial here.")


def test_the_2022_reserve_release_direction_holds():
    """THE THIRD BACKTEST (M25): handed a sourced authorisation to draw the
    US SPR during a 2022-shaped disruption, what does cost minimisation
    choose to do with it? This guards ONLY the parts the mechanism earned,
    and the parts it did NOT earn are listed below in as much detail,
    because that is the honest half of the record.

    WHAT EMERGED, and is asserted here:

      * the LP DRAWS when merely permitted — an authorisation is a
        permission, never an instruction, so a reserve that sits untouched
        was always a live possibility and it did not happen,
      * it takes the WHOLE authorisation (100.0%, and still 100% at +/-20%
        on both the authorisation and the carrying cost),
      * every drawn tonne falls INSIDE the disruption window, and not one
        falls before it — so the draw is gated by the event even though
        nothing in the LP knows what an "event" is, and
      * with no shortage anywhere, the released tonnes displace PRODUCTION
        one-for-one, and they displace the dearest-to-deliver producer
        first (Iraq, whom the embargo had just made Europe's swing barrel).

    WHAT THIS TEST DELIBERATELY DOES NOT ASSERT — the M25 residual, and it
    is a big one. WHEN inside the window. The model draws in months 3-4
    and is done; reality drew in all twelve months of 2022 and peaked in
    June. Centre of mass 3.35 against observed 6.96 — off by 3.6 months —
    and the shape correlation is NEGATIVE (-0.21). The cause is measured,
    not guessed: holding a tonne one more month costs the carry (1.8325
    /t-month at the sourced $21.99/t-yr), and the largest month-on-month
    rise this event produces anywhere in the US crude price path is 0.9941
    /t. No step covers the carry, so waiting never pays and the reserve
    empties as early as it is allowed to. Bisected: the draw only begins
    timing itself below a carry of 8.19/t-yr (37.2% of the sourced
    figure), and at zero carry the peak moves to month 6 — the month
    reality peaked. The timing MECHANISM is therefore alive and simply
    swamped. Pinning the current timing would pin the swamping.
    See DATA_NOTES.md M25 and snapshots/spr_2022_scorecard.json."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    scn_path = ROOT / "scenarios" / "spr_2022.json"
    if not scn_path.exists():
        pytest.skip("scenarios/spr_2022.json arrives at M25 — this "
                    "invariant arms itself when it does")
    if world.periods < 2:
        pytest.skip("this world has no clock yet (periods < 2)")

    scn = json.loads(scn_path.read_text(encoding="utf-8"))
    auth_mods = [m for m in scn["modifications"]
                 if m["op"] == "authorize_drawdown"]
    assert auth_mods, "the 2022 backtest must authorise a release"
    authorised = sum(m["volume"] for m in auth_mods)
    first_month = min(m["from"] for m in auth_mods)

    # The honest denominator is the TWIN — the same disruption with the
    # authorisation removed — so every difference is the release's doing.
    twin_scn = dict(scn, modifications=[m for m in scn["modifications"]
                                        if m["op"] != "authorize_drawdown"])
    twin = solver.solve(shock.apply(world, twin_scn))
    auth = solver.solve(shock.apply(world, scn))
    d = shock.diff(twin, auth)

    drawn = d.net_drawdown()
    assert drawn > 0.5, (
        f"the reserve was authorised for {authorised:,.2f} Mt and the LP "
        f"drew {drawn:,.2f} Mt — it DECLINED the release. The whole claim "
        "of Phase 5 is that stocks bridge; a reserve nothing wants to "
        "touch is the phase failing, not a number to tune.")
    assert drawn == pytest.approx(authorised, rel=0.02), (
        f"the LP drew {drawn:,.2f} Mt of an authorised {authorised:,.2f} — "
        "M25 measured it taking the whole authorisation, and a partial "
        "draw means the economics of holding stock has moved.")

    # Gated by the event: nothing comes out of THE AUTHORISED STORE
    # before the disruption starts. AMENDED at M31, deliberately: the
    # seasonal world's silos and tanks draw all year as their ordinary
    # work (95.0 Mt of it before month 3, measured — the US grain cycle
    # doing exactly its job), so the guard narrows to the store the
    # authorisation names, which is what the claim was always about.
    auth_stores = {(m["node"], m["store"]) for m in auth_mods}
    early = sum(r["draw_after"] for r in d.stock_changes
                if r["month"] < first_month
                and (r["node"], r["store"]) in auth_stores)
    assert early < 1e-6, (
        f"{early:,.3f} Mt came out of the AUTHORISED store BEFORE month "
        f"{first_month}, which no authorisation covers — the boundary "
        "rule (a floor store's opening level is a floor in every month) "
        "has stopped biting.")

    # No gap in this event, so the release can only stand in for output.
    unmet = sum(s["volume"] for s in auth.shortages)
    assert unmet < 0.5, (
        f"{unmet:,.1f} Mt of demand went unmet — M25 measured this "
        "embargo as a pure REROUTING event with no shortage at all, and "
        "a gap appearing changes what the release is even doing.")
    displaced = -sum(r["delta"] for r in d.production_changes
                     if r["delta"] < 0)
    assert displaced == pytest.approx(drawn, abs=0.01), (
        f"{displaced:,.3f} Mt of production was displaced by a "
        f"{drawn:,.3f} Mt release. With no shortage to relieve, a released "
        "tonne can only stand in for a produced one — if these differ, "
        "the release is leaking somewhere.")
    worst = min(d.production_changes, key=lambda r: r["delta"])
    # RE-PINNED AT M57 (iraq -> kuwait), and the routing economics moved
    # for a reason this test can name. M25 read the displaced barrels as
    # standing in for the dearest-to-deliver producer, which the embargo
    # had made Europe's swing supplier — Iraq. M56 then found that a
    # fifth of European crude demand never existed (the OECD Europe
    # double count), so with 105.8 Mt/yr taken out, Iraq is no longer
    # straining to serve Europe and the marginal barrel is Kuwait's:
    # iraq -17.87 -> -1.53, kuwait -0.19 -> -11.16.
    #
    # M25's ACTUAL finding is the identity asserted just above — a
    # released tonne stands in for a produced one, exactly, because this
    # embargo reroutes rather than removes — and that is untouched. Which
    # producer sits at the margin is the documentary half, and it was
    # always going to move when European demand did.
    # RE-PINNED AGAIN AT M59 (kuwait -> iraq), and the reason is the
    # overland ceilings. Capping caspian__china at 28 Mt/yr sends 20.6
    # Mt of Caspian crude west through Georgia into europe_med, which
    # re-sorts the Gulf suppliers at Europe's margin: iraq goes from
    # -1.527 to -8.325 and kuwait from -15.487 to out of the top four,
    # while russia enters it at -6.300 (its crude now competes at
    # Europe's margin), so the dearest-to-deliver barrel the release stands in
    # for is Iraq's once more, as it was at M25. The identity asserted
    # just above — displaced equals drawn, exactly — is unmoved for the
    # seventh dataset. Which producer sits at the margin is the
    # documentary half, and it moves whenever Europe's supply mix does.
    # RE-PINNED AT M97 (iraq -> west_africa, -18.203 Mt) on the netted oil
    # ledger. The path is in the scorecard: the release keeps Canadian
    # crude out of the US (-53.9 on that pipeline), 17.1 of it goes to
    # north-west Europe instead, and West Africa sells Europe 18.2 less.
    # Displaced still equals drawn to 3e-14.
    # RE-PINNED AT M101 (west_africa -> united_states, -13.957 Mt), and
    # the path is the shortest it has ever been. Canada's crude can no
    # longer leave by sea beyond its two real outlets, so the Canadian oil
    # the release keeps out of the US has nowhere else to go: the released
    # barrels stand in for US wells (-13.96) and for Canadian wells behind
    # the pipeline (-10.60), and nothing else in the world moves. Displaced
    # still equals drawn.
    assert worst["node"] == "united_states", (
        f"the release displaced {worst['node']} hardest, not united_states. "
        "M101 measured the release standing in for US and Canadian output "
        "only - a different answer means the routing economics moved again.")


def test_the_2026_timed_backtest_direction_holds():
    """THE FOURTH BACKTEST (M26): the contested strait GIVEN ITS DURATION.
    The frozen `hormuz_2026_contested.json` ops, values untouched, over the
    sourced March-June window, plus the release the US announced on
    2026-03-11. What a clock changes, and what it does not.

    WHAT EMERGED, and is asserted here (re-measured at M31 on the
    seasonal dataset — the flat-world M26 figures stand in DATA_NOTES.md
    M26 as the record of what the flat world said):

      * STOCKS BRIDGE, and more than before — against the honest
        denominator (the ZERO-STORAGE TWIN of the same timed scenario),
        which in a SEASONAL world starves on the seasons themselves, so
        storage now erases ~90% of the widened gap and ~69% of the CRUDE
        gap,
      * through channels that each erase exactly their own volume: the
        SPR's headroom pre-building before the window, and the authorised
        release inside it,
      * THE LNG TANKS BRIDGE WHAT THEY CAN HOLD — the M24 caveat closed
        at M31 with the GIIGNL capacities, and "nothing bridges LNG"
        (always a statement about an unretrieved number) became a
        measured 57% bridged with a material residual standing, because
        all the LNG tankage on earth holds ~1.2 months of trade,
      * the Phase 4 overshoot is DATED, NOT CLOSED: LNG through Hormuz is
        -100% inside the window against an observed -93.2%, and back at
        baseline outside it,
      * the CEILING pins the total through the strait and storage only
        picks the MIX — M14's finding about the war-risk premium, restated
        with a new instrument, and
      * the reserve DRAWS IN EVERY SHOCKED MONTH and in no other, which is
        M25's timing residual retried on a shock that creates real scarcity
        and passing.

    WHAT THIS TEST DELIBERATELY DOES NOT ASSERT. The exact tonnages (bands
    are loose on purpose — a data edit that moves the erased share from 55%
    to 60% is a diff to read, not a failure). And it does not assert the
    LNG overshoot away: if fix #6 ever lands and LNG stops being rationed
    out of the strait entirely, the `<= -0.99` below is what must be
    revisited, deliberately and with a write-up, rather than loosened.

    THE LIKE-WITH-LIKE RULE is itself pinned here, because it is the
    easiest thing in this milestone to get catastrophically wrong: the
    contested-months figure is what a 2Q26 observation may be compared
    with, and the blended-year figure is a much shallower number that
    answers a different question. The test asserts they really are far
    apart, so nobody quietly starts quoting the annual one.
    See DATA_NOTES.md M26 and snapshots/hormuz_2026_scorecard.json."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    scn_path = ROOT / "scenarios" / "hormuz_2026_timed.json"
    if not scn_path.exists():
        pytest.skip("scenarios/hormuz_2026_timed.json arrives at M26 — this "
                    "invariant arms itself when it does")
    if world.periods < 2:
        pytest.skip("this world has no clock yet (periods < 2)")
    h26 = _module_or_skip("tools.hormuz_2026", "M26")

    scn = json.loads(scn_path.read_text(encoding="utf-8"))
    lo, hi = h26._window(scn)
    noauth_scn = h26._without_authorisation(scn)

    twin = solver.solve(shock.apply(h26.zero_storage(world), noauth_scn))
    noauth = solver.solve(shock.apply(world, noauth_scn))
    auth = solver.solve(shock.apply(world, scn))

    unmet = lambda s, c=None: sum(x["volume"] for x in s.shortages
                                  if c is None or x["commodity"] == c)

    # --- the twin must actually be a world without storage ----------------
    assert not twin.stock_levels, (
        "the zero-storage twin still has stores — it is not the denominator "
        "it claims to be")
    assert unmet(twin) > 1.0, (
        f"the zero-storage twin goes only {unmet(twin):,.2f} Mt short, so "
        "there is no gap for storage to bridge and this backtest is not "
        "testing anything. Did the throttle stop binding?")

    # --- (i) bridging -----------------------------------------------------
    # AMENDED at M31, deliberately, and the amendment IS a finding. The
    # zero-storage twin of a SEASONAL world starves on the seasons
    # themselves (its gap grew from 91.1 to 288.9 Mt — 205.9 of it grain
    # that the silo cycle normally feeds), so the twin's question widened
    # from "what do the reserves do" to "what does ALL storage do in a
    # world with a calendar", and storage now erases ~90% (measured
    # 90.0% at M31, was 55.0% on the flat M24 dataset). The M26 number
    # stands in DATA_NOTES.md M26 as the flat-world measurement.
    erased = unmet(twin) - unmet(auth)
    share = erased / unmet(twin)
    # AMENDED AT M57, deliberately, and the amendment is the phase's
    # headline behavioural finding rather than a band being widened.
    #
    # M56 found that europe_nw and europe_med carried the WHOLE of STEO's
    # OECD Europe aggregate while united_kingdom, turkey and norway — all
    # three inside it — carried their own demand as well. Taking 105.8
    # Mt/yr of crude demand that was never there back out closes this
    # backtest's residual gap completely: unmet under the release goes
    # 28.76 -> 0.0000 Mt, and storage erases 100% of the twin's gap where
    # M31 measured 90.0%.
    #
    # THE MECHANISM IS M26's OWN CEILING IDENTITY, not a new effect.
    # Hormuz's ceiling pins the TOTAL and storage only picks the MIX, so
    # less European crude wanting through the strait frees berth space,
    # and the LNG gap M31 could not close (10.13 Mt residual) closes with
    # it. That the fix arrives through the crude side and lands on the
    # LNG number is the identity working, and the strait-total assertion
    # at the bottom of this test still holds to 1e-3.
    #
    # MEASURED APART (tools/m57_decompose.py): the demand correction did
    # ALL of it. Europe's real tanks — 5.5x the stock, arriving in the
    # same milestone — moved this figure by exactly nothing, because a
    # store whose capacity equals its opening is frozen.
    assert share >= 0.97, (
        f"storage erases only {share:.1%} of the zero-storage twin's gap; "
        "M57 measured 100% (M31's 90.0% was the pre-double-count-fix "
        "figure, M26's 55.0% the flat world's). A fall back below 97% "
        "means the stores or the window have moved materially — a diff "
        "to read, not a band to widen.")
    crude_share = ((unmet(twin, "crude_oil") - unmet(auth, "crude_oil"))
                   / unmet(twin, "crude_oil"))
    assert crude_share > 0.5, (
        f"stocks erase only {crude_share:.1%} of the CRUDE gap; the claim "
        "of Phase 5 is that crude stocks bridge a strait closure, and M26 "
        "measured 72.9%.")

    # Each channel erases exactly its own volume: with the strait binding,
    # a tonne of stock made available inside the window is a tonne served.
    # GENERALISED AT M57. M26's identity was measured in a world whose gap
    # was far larger than the release, so the release could always spend
    # itself in full. With the gap now 0.2393 Mt and the authorisation
    # 23.4652, it plainly cannot — there is not that much left to serve.
    # The identity's real content is that a released tonne is NOT wasted
    # and NOT double-counted, which is what min() says; it reduces to
    # M26's form exactly whenever the gap is the binding side.
    authorised = sum(m["volume"] for m in scn["modifications"]
                     if m["op"] == "authorize_drawdown")
    assert (unmet(noauth) - unmet(auth)) == pytest.approx(
        min(authorised, unmet(noauth)), abs=1e-3), (
        "the authorised release did not erase exactly its own volume of "
        "unmet demand, or all of what remained — the one-for-one identity "
        "M26 measured has broken.")

    # --- (ii) the LNG asymmetry — REVERSED at M31, deliberately, with
    # the write-up the old assertion demanded. The M24 caveat closed: LNG
    # stores exist at the sourced GIIGNL tank capacities, so "nothing
    # bridges LNG" — which was always a statement about an unretrieved
    # number — became "the tanks bridge what they can hold": measured at
    # M31, LNG unmet falls from 23.60 (no tanks) to 10.13 Mt (57%
    # bridged), and a MATERIAL residual still stands because all the LNG
    # tankage on earth is about 1.2 months of trade. Both halves are the
    # sourced asymmetry now: crude's reserves dwarf LNG's tanks.
    assert unmet(twin, "lng") > 1.0, "no LNG gap to be asymmetric about"
    assert unmet(auth, "lng") < unmet(twin, "lng") - 1.0, (
        f"LNG unmet stayed at {unmet(auth, 'lng'):,.4f} against the "
        f"twin's {unmet(twin, 'lng'):,.4f} — the sourced LNG tanks (M31) "
        "bridged nothing, which would mean the stores or their openings "
        "have stopped reaching the LP.")
    # REVERSED AGAIN AT M57, and this is the write-up the M31 assertion
    # demanded rather than a pass slipped past it. That assertion said: if
    # LNG is ever fully bridged, something beyond the tanks moved. It did,
    # and it is named — M56's double count. The tanks did NOT grow; all
    # the LNG tankage on earth is still ~1.2 months of trade against a
    # 4-month closure. What changed is the competition for the strait:
    # with 105.8 Mt/yr of phantom European crude demand gone, crude
    # vacates berth space and LNG takes it, exactly as M26's "the ceiling
    # pins the total, storage picks the mix" says it must. The asymmetry
    # is therefore no longer visible in this scenario's unmet column, and
    # the honest place to read it is the strait MIX, which the ceiling
    # assertion below still measures.
    assert unmet(auth, "lng") == pytest.approx(0.0, abs=1e-3), (
        f"LNG unmet came back at {unmet(auth, 'lng'):,.4f}, where M57 "
        "measured it fully bridged. If a residual has REAPPEARED the "
        "double-count fix or the strait competition has moved, and that "
        "needs a write-up, not a pass.")

    # --- like with like, and the trap it guards --------------------------
    shocked_world = shock.apply(world, scn)
    base = solver.solve(world)
    ids = {e.id for e in shocked_world.edges_through("hormuz")}

    def through(sol, commodity, months=None):
        if months is None:
            return sum(f["volume"] for f in sol.flows
                       if f["edge"] in ids and f["commodity"] == commodity)
        return sum(f["volume"] for f in sol.period_flows
                   if f["edge"] in ids and f["commodity"] == commodity
                   and months[0] <= f["month"] <= months[1])

    # THE LNG CEILING RE-PINNED AT M57 (-0.99 -> -0.60), with the
    # mechanism measured rather than assumed. M56's double-count fix
    # takes 105.8 Mt/yr of phantom European crude demand out of the
    # world, so crude stops competing so hard for Hormuz: crude through
    # the contested months falls 75.0% (M26: 74.3%) and LNG, which used
    # to be squeezed out almost entirely, now keeps 10.13 of 28.43 Mt —
    # a 64.4% fall instead of ~100%.
    #
    # This is M26's finding, not a break in it. The strait TOTAL is
    # 81.3273 Mt in the contested window across all three storage worlds
    # at a spread of 0.00e+00 — the same figure M26 and M31 measured,
    # surviving a re-curation that moved a fifth of European demand — and
    # it is pinned by value below. The ceiling sets the total; only the
    # MIX moves; and LNG "recovering" is crude vacating, exactly as M26
    # warned it must be read.
    for commodity, ceiling in (("lng", -0.60), ("crude_oil", -0.60)):
        b = through(base, commodity, (lo, hi))
        a = through(auth, commodity, (lo, hi))
        in_window = (a - b) / b
        assert in_window <= ceiling, (
            f"{commodity} through Hormuz falls {in_window:.1%} inside the "
            f"contested months, where M26 measured at or below {ceiling:.0%}. "
            "The mechanism the whole backtest turns on has weakened.")
        blended = ((through(auth, commodity) - through(base, commodity))
                   / through(base, commodity))
        assert blended > in_window + 0.25, (
            f"the blended-year fall for {commodity} ({blended:.1%}) is no "
            f"longer much shallower than the in-window fall ({in_window:.1%}). "
            "Those two numbers being far apart is exactly why M26 forbids "
            "scoring a blended year against a quarterly observation — if "
            "they have converged, the window has stopped being a window.")

    # --- the ceiling pins the total; storage picks the mix ---------------
    # RESTATED AT M86.5: the identity is about a BINDING ceiling, and
    # on the netted LNG ledger the fully-stored world stops going short
    # at all (window unmet 0.0), so its strait runs 0.46 Mt under the
    # ceiling in the first contested month - stock substituting for a
    # berth that costs the war-risk premium. A world with nobody short
    # is off trial; every world that IS short must still carry the
    # ceiling's total exactly, and none may carry more.
    totals, short = [], []
    for sol, w in ((twin, shock.apply(h26.zero_storage(world), noauth_scn)),
                   (noauth, shock.apply(world, noauth_scn)),
                   (auth, shocked_world)):
        wid = {e.id for e in w.edges_through("hormuz")}
        totals.append(sum(f["volume"] for f in sol.period_flows
                          if f["edge"] in wid and lo <= f["month"] <= hi))
        short.append(sum(r["volume"] for r in sol.period_shortages
                         if lo <= r["month"] <= hi))
    binding = [t for t, u in zip(totals, short) if u > 1e-6]
    # AND READ, at the same milestone: only the TANKLESS twin still
    # goes short. With tanks, foresight bridges this event whole even
    # without the release (the no-authorisation gap was 8.18 Mt on the
    # M84 world and is 0.0 here: LNG no longer needs the strait, since
    # Gulf LNG is net of sales the model omits and 26.2 Mt of sourced
    # spare sits outside, so crude has the strait to itself). The
    # identity therefore has ONE world to hold on in this test, and it
    # is pinned by value just below; the spread check re-arms itself
    # the moment a second world goes short.
    assert len(binding) >= 1, (
        "no storage world goes short inside the window, not even the "
        "tankless twin - the event has stopped biting at all; read it")
    assert max(binding) - min(binding) < 1e-3, (
        f"total tonnage through the contested strait moved by "
        f"{max(binding) - min(binding):.3e} Mt across the storage worlds "
        "that go short. Under a binding ceiling the total is the "
        "ceiling's to set and storage may only change the MIX — this is "
        "M14's finding about the premium, and it must hold for storage "
        "too.")
    assert max(totals) <= max(binding) + 1e-3, (
        "a storage world carried MORE through the strait than the "
        "ceiling's total")
    # PINNED BY VALUE at M57. 81.3273 Mt has now survived the flat world
    # (M26), the seasons (M31) and a re-curation that removed a fifth of
    # European crude demand and multiplied Europe's tanks by 5.5 (M57) —
    # three datasets that changed almost everything else in this test.
    # A ceiling is physics; this is what that claim looks like when it is
    # measured instead of asserted.
    assert totals[0] == pytest.approx(81.3273, abs=1e-3), (
        f"the contested strait now carries {totals[0]:,.4f} Mt where it "
        "carried 81.3273 at M26, M31 and M57. The ceiling itself has "
        "moved — read capacity_real and the modelled share before "
        "touching this number.")

    # --- (iv) the drawdown shape: M25's retrial --------------------------
    # AMENDED at M31 to read THE AUTHORISED RESERVE's draws (the SPR),
    # not every tank's: the seasonal world's silo and LNG tanks draw all
    # year as their ordinary work, and the retrial was always about the
    # reserve. Measured at M31: 17.04 / 12.59 / 11.40 / 9.11 across the
    # four shocked months and nothing outside — the same shape M26
    # measured on the flat dataset, to the second decimal.
    draw = {}
    for r in auth.stock_levels:
        if r["store"] == "spr":
            draw[r["month"]] = draw.get(r["month"], 0.0) + r["draw"]
    for m in range(lo, hi + 1):
        assert draw.get(m, 0.0) > TOL, (
            f"the reserve drew nothing in month {m}, inside the shocked "
            "window. M25's timing residual was accepted on the express "
            "grounds that a shock creating real scarcity would draw "
            "across the whole window — this is that retrial, and it must "
            "not silently regress to M25's two-month dump.")
    outside = sum(v for m, v in draw.items() if m < lo or m > hi)
    assert outside < TOL, (
        f"{outside:,.3f} Mt came out of the RESERVE outside the shocked "
        f"window, which no authorisation covers before month {lo} and "
        f"nothing motivates after month {hi}.")


def test_every_tranche_value_clears_the_baseline_price():
    """THE REVEALED-PREFERENCE FLOOR (armed at M18). The demand figures are
    observed consumption — those buyers pay today's delivered price — so a
    tranche valuing its slice BELOW the baseline price would be the dataset
    contradicting itself, and the LP would manufacture voluntary shortage
    in the UNDISTURBED world. If this fires, the tranche data is wrong:
    reconcile it, never nudge a value until the test goes quiet (the M9.5
    rule). `test_no_shortage_in_the_baseline` guards the symptom; this
    names the cause."""
    world, sol = _solved_or_skip()
    tranched = [(n, c, t) for n in world.nodes
                for c, ts in (n.tranches or {}).items() for t in ts]
    if not tranched:
        pytest.skip("no tranches in the dataset yet (they arrive at M18) — "
                    "this invariant arms itself when they do")
    for n, c, t in tranched:
        price = sol.price_at(n.id, c)
        assert t["value"] > price + TOL, (
            f"{n.id}/{c} tranche {t['label']!r} values its slice at "
            f"{t['value']:,.2f}/t, but the baseline delivered price there "
            f"is {price:,.2f}/t. A buyer who demonstrably pays the price "
            "cannot value the tonne below it — the value or the demand "
            "figure is wrong."
        )


# --------------------------------------------------------------------- #
#  (s) M23 — the clock: the world carries time, as ONE programme
# --------------------------------------------------------------------- #

def _twelve(world):
    """The same world with a twelve-month clock, for the case where the
    dataset itself has not got one yet."""
    import copy
    w = copy.copy(world)
    w.periods = 12
    return w


def _clock_toy(periods=3, initial=30.0, capacity=30.0, carry=6.0, loss=0.0,
               store=True, tranched=False):
    """A hand-built world with a tank: A produces, C consumes, one lane."""
    from engine.world import Edge, Node, Store, World
    tranches = {"crude_oil": [{"label": "core", "share": 0.6, "value": 700.0},
                              {"label": "switchable", "share": 0.4,
                               "value": 300.0}]} if tranched else {}
    stores = {"crude_oil": [Store(label="tank", capacity=capacity,
                                  initial=initial, carry_cost=carry,
                                  loss_rate=loss, src="toy")]} if store else {}
    a = Node(id="A", name="A", xy=(0, 0), production={"crude_oil": 100.0},
             consumption={"crude_oil": 0.0})
    c = Node(id="C", name="C", xy=(1, 0), production={"crude_oil": 0.0},
             consumption={"crude_oil": 60.0}, tranches=tranches,
             stores=stores)
    e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
             chokepoints=[], commodities=["crude_oil"], mode="sea",
             distance_km=5000)
    return World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                 chokepoints=[], raw={}, periods=periods)


def test_a_frozen_store_is_inert_and_costs_exactly_its_rent():
    """M57's decision-5 prediction, pinned on a toy so it cannot be
    argued about on the real world.

    A store whose capacity equals its opening has exactly one feasible
    level in every period — the floor rule pins it from below and the
    capacity from above — so it can move no cargo. Adding one must
    therefore leave every flow untouched and raise the bill by EXACTLY
    the stock held times its carrying cost.

    This is why M57 could multiply Europe's crude stock by 5.5x and
    measure a freight delta of ZERO: the entire cost of the world's real
    tanks, in this model, is the rent on them. Measured on the real
    dataset at M57 to a residual of 5.4e-10, and the reason M57 could
    tell that apart from the demand correction sitting next to it.
    """
    solver = _module_or_skip("engine.solver", "M2")
    without = solver.solve(_clock_toy(store=False))
    frozen = solver.solve(_clock_toy(initial=10.0, capacity=10.0, carry=3.0))

    fa = {(f["edge"], f["commodity"]): f["volume"] for f in without.flows}
    fb = {(f["edge"], f["commodity"]): f["volume"] for f in frozen.flows}
    for key in set(fa) | set(fb):
        assert fa.get(key, 0.0) == pytest.approx(fb.get(key, 0.0), abs=1e-9), (
            f"a frozen store moved cargo on {key} — it has exactly one "
            "feasible level in every period and cannot move anything")
    assert frozen.total_cost - without.total_cost == pytest.approx(
        30.0, abs=1e-9), ("a frozen store must cost exactly its rent: "
                          "10 t x 3.0/t-yr = 30")
    assert frozen.carrying_charge - without.carrying_charge == pytest.approx(
        30.0, abs=1e-9), "and all of that cost must be CARRY, not freight"


STARVE_MONTH_2 = {"name": "month 2 starved", "modifications": [
    {"op": "scale_production", "node": "A", "commodity": "crude_oil",
     "factor": 0.2, "periods": [2, 2]}]}


def test_one_period_with_no_storage_is_the_old_model_bit_exact():
    """THE M23 REDUCTION, and it is the M17 pattern exactly. A world with
    one period must solve as the pre-clock engine did — not approximately,
    identically — because the period index is the innermost loop of every
    column group and a store emits NO column when there is no second
    period to carry a tonne into. That is what let the clock land with the
    dataset untouched and the whole solution byte-identical (proved
    against snapshots/current.json as well as here)."""
    solver = _module_or_skip("engine.solver", "M2")
    with_tank = solver.solve(_clock_toy(periods=1, store=True))
    without = solver.solve(_clock_toy(periods=1, store=False))
    assert with_tank.total_cost == without.total_cost
    assert with_tank.flows == without.flows
    assert with_tank.prices == without.prices
    assert with_tank.shortages == without.shortages
    assert with_tank.stock_levels == [], (
        "a store emitted rows on a single-period world — with no second "
        "period there is nowhere to carry a tonne to, so it cannot change "
        "the answer and must not change the LP")


def test_solve_still_takes_no_time_argument_after_the_clock():
    """The invariant that forbids a time argument on solve() survives M23
    VERBATIM, and this is the test that says so on purpose rather than by
    accident. Time is a fact about the WORLD — how many periods, what each
    tank holds — and facts about the world live in the World, which is
    where every other one already lives."""
    solver = _module_or_skip("engine.solver", "M2")
    params = set(inspect.signature(solver.solve).parameters)
    assert params == {"world"}, (
        f"solve() takes {sorted(params)}; the clock was supposed to live in "
        "the World, not in the call"
    )


def test_the_clock_preserves_the_annual_answer():
    """Cutting the year into twelve months must not change what the year
    says. With flat seasonality and no stores, the twelve-month solve is
    twelve copies of the static one: the same bill, the same annual lanes,
    the same prices. If this fires, the division by T has drifted somewhere
    — a ceiling divided but a demand not, or the other way round.

    AMENDED at M31: runs on the FLATTENED world (profiles stripped, floor
    rule everywhere), because on the seasonal dataset the clock is
    SUPPOSED to change the answer — that is Phase 6's whole content (the
    spec's amendment 3). The division-by-T drift this test hunts is
    exactly as visible on the flat world as it ever was."""
    world = _flattened(_world_or_skip())
    solver = _module_or_skip("engine.solver", "M2")
    static = solver.solve(world.collapsed())
    timed = solver.solve(world if solver.periods_of(world) >= 2
                         else _twelve(world))

    # M24: with tanks in the dataset the two bills differ by the rent on
    # them, which is a constant. Compare the FREIGHT half — the part the
    # clock was never supposed to touch.
    assert timed.total_cost - timed.carrying_charge == pytest.approx(
        static.total_cost, rel=1e-9)
    fs = {(f["edge"], f["commodity"], f["direction"]): f["volume"]
          for f in static.flows}
    ft = {(f["edge"], f["commodity"], f["direction"]): f["volume"]
          for f in timed.flows}
    assert set(fs) == set(ft), "the twelve-month solve uses different lanes"
    worst = max(abs(ft[k] - v) for k, v in fs.items())
    assert worst < TOL, f"annual lane volumes moved by {worst:g}"

    ps = {(p["node"], p["commodity"]): p["price"]
          for p in static.prices if p["determinate"]}
    pt = {(p["node"], p["commodity"]): p["price"]
          for p in timed.prices if p["determinate"]}
    worst = max(abs(pt[k] - v) for k, v in ps.items())
    assert worst < TOL, f"annual prices moved by {worst:g}"

    # and every month is a copy of every other
    by_month = {}
    for f in timed.period_flows:
        by_month[f["month"]] = by_month.get(f["month"], 0.0) + f["volume"]
    assert len(by_month) == 12
    spread = max(by_month.values()) - min(by_month.values())
    assert spread < TOL, (
        f"the twelve months are not identical (spread {spread:g} Mt). With "
        "flat seasonality and an undisturbed world they must be."
    )


def test_annual_figures_are_the_sum_of_their_months():
    """The locked M0 shapes keep their meaning as ANNUAL figures, and the
    period detail is ADDED beside them — the M17 rule with a time axis. If
    the two views drift, one of them is fiction and nobody can tell which.
    """
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    world = _clock_toy(tranched=True)
    sol = solver.solve(shock.apply(world, STARVE_MONTH_2))

    for key, annual, detail, field in (
            ("flows",
             {(f["edge"], f["commodity"]): f["volume"] for f in sol.flows},
             sol.period_flows, "volume"),
            ("shortages",
             {(s["node"], s["commodity"]): s["volume"]
              for s in sol.shortages},
             sol.period_shortages, "volume"),
            ("production",
             {(p["node"], p["commodity"]): p["volume"]
              for p in sol.production_used},
             sol.period_production, "volume"),
    ):
        summed = {}
        for rec in detail:
            k = ((rec["edge"], rec["commodity"]) if key == "flows"
                 else (rec["node"], rec["commodity"]))
            summed[k] = summed.get(k, 0.0) + rec[field]
        for k, v in annual.items():
            assert summed.get(k, 0.0) == pytest.approx(v, abs=TOL), (
                f"{key} at {k}: the annual figure is {v:g} but its months "
                f"sum to {summed.get(k, 0.0):g}")


def test_the_annual_price_is_the_mean_of_the_monthly_ones():
    """THE PRO-RATA IDENTITY, probed at M23 before the engine was touched.
    One more tonne of ANNUAL demand arrives as 1/T in each month, so what
    it costs is the MEAN of what a tonne costs in each month — not the sum,
    and not the last month's. Because a mean of sums is the sum of the
    means, `price == dual + shortage_bound_dual` survives verbatim, which
    is what kept every M3.5 and M17 consumer working.

    AMENDED AT M30, deliberately, per the Phase 6 spec: the general
    identity is the DEMAND-SHARE-WEIGHTED mean (one more annual tonne
    arrives in proportion to each month's demand — which is what
    scale_demand, and therefore verify_prices, actually does), and it
    REDUCES to the plain mean asserted here because this toy's demand is
    uniform across its months. The weighted case has its own test in the
    M30 section; this one stays as the reduction's pin."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    sol = solver.solve(shock.apply(_clock_toy(tranched=True),
                                   STARVE_MONTH_2))
    by_month = {}
    for p in sol.period_prices:
        by_month.setdefault((p["node"], p["commodity"]), []).append(p)
    for p in sol.prices:
        rows = by_month[(p["node"], p["commodity"])]
        mean = sum(r["price"] for r in rows) / len(rows)
        assert p["price"] == pytest.approx(mean, abs=TOL), (
            f"{p['node']}/{p['commodity']}: the annual price is "
            f"{p['price']:g} but its months average {mean:g}")
        assert p["price"] == pytest.approx(
            p["dual"] + p["shortage_bound_dual"], abs=TOL), (
            "price is no longer dual + shortage bound dual — the M3.5 "
            "identity must survive the clock")


def test_a_store_never_leaves_its_bounds_and_the_floor_is_the_opening_level():
    """THE BOUNDARY RULE, armed. A store's opening level is a floor in
    EVERY period, not just at the horizon's end — measured at M23, because
    with a closing-only floor a flat, perfectly-foreseen world drains every
    tank in month 1 and rebuys in month 12 to dodge the carrying cost, IN
    THE BASELINE. Only an authorization lowers this floor."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    for label, world in (("undisturbed", _clock_toy()),
                         ("shocked", shock.apply(_clock_toy(),
                                                 STARVE_MONTH_2))):
        sol = solver.solve(world)
        store = world.node("C").stores_of("crude_oil")[0]
        assert sol.stock_levels, f"{label}: the tank emitted no rows"
        for rec in sol.stock_levels:
            floor = store.floor_in(rec["month"] - 1)
            assert rec["closing"] >= floor - TOL, (
                f"{label}: the tank closed month {rec['month']} at "
                f"{rec['closing']:g}, below its floor of {floor:g}")
            assert rec["closing"] <= store.capacity + TOL, (
                f"{label}: the tank closed month {rec['month']} at "
                f"{rec['closing']:g}, above its capacity")
        # and with no authorization in play, the floor IS the opening level
        assert all(r["closing"] == pytest.approx(store.initial, abs=TOL)
                   for r in sol.stock_levels), (
            f"{label}: an unauthorised tank moved off its opening level. "
            "Nothing in the model may draw on it.")


def test_stock_accounting_closes_month_by_month():
    """closing == opening x retained - drawn + filled, every month, every
    store. Boil-off is destroyed ON PURPOSE and shows up as `loss` rather
    than as a conservation error, which is exactly why it has to be
    checked here rather than assumed."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    world = shock.apply(_clock_toy(initial=0.0, loss=0.18), STARVE_MONTH_2)
    sol = solver.solve(world)
    store = world.node("C").stores_of("crude_oil")[0]
    retain = store.retain_per_period(world.periods)
    prev = store.initial
    for rec in sorted(sol.stock_levels, key=lambda r: r["month"]):
        assert rec["opening"] == pytest.approx(prev, abs=TOL)
        assert rec["loss"] == pytest.approx(rec["opening"] * (1 - retain),
                                            abs=TOL)
        closed = (rec["opening"] * retain - rec["draw"] + rec["fill"])
        assert rec["closing"] == pytest.approx(closed, abs=TOL), (
            f"month {rec['month']}: the tank does not close where its own "
            "opening, loss, draw and fill say it should")
        assert min(rec["draw"], rec["fill"]) == pytest.approx(0.0, abs=TOL), (
            "a tank was drawn and filled in the same month, which is a "
            "round trip that costs money and achieves nothing")
        prev = rec["closing"]

    worst = max(abs(r["residual"])
                for r in solver.conservation_residuals(world, sol))
    assert worst < TOL, (
        f"conservation fails once tanks are in the accounting: {worst:g}")


def test_authorize_drawdown_is_a_relaxation_not_a_restriction():
    """The one op that RELAXES. It lowers a store's floor, so it can only
    make the world cheaper — which means `is_restriction()` must say False
    and the monotonicity verdict must excuse it rather than judge it. If
    this flipped, every authorised scenario would trip the tripwire that
    exists to catch a broken formulation."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    release = {"op": "authorize_drawdown", "node": "C",
               "commodity": "crude_oil", "store": "tank", "volume": 30.0,
               "from": 1}
    scenario = {"name": "released",
                "modifications": STARVE_MONTH_2["modifications"] + [release]}
    assert not shock.is_restriction(scenario), (
        "authorize_drawdown reads as a restriction; it relaxes a bound and "
        "monotonicity has to excuse it")
    assert shock.is_restriction(STARVE_MONTH_2), (
        "the same scenario WITHOUT the release is a pure restriction, so "
        "the verdict has to come from the op rather than from the months")

    world = _clock_toy(tranched=True)
    frozen = solver.solve(shock.apply(world, STARVE_MONTH_2)).total_cost
    released = solver.solve(shock.apply(world, scenario)).total_cost
    assert released <= frozen + TOL, (
        f"authorising a release made the world DEARER ({released:g} vs "
        f"{frozen:g}). Relaxing a bound cannot raise the optimum of a "
        "minimisation.")


def test_a_mid_horizon_shock_is_bridged_both_ways_round():
    """THE M23 HEADLINE, pinned in both directions. Handed a tank it is
    allowed to draw, the LP bridges a mid-horizon shock — no shortage, the
    stock V-shaped. Handed the same shock with no tank at all, it goes
    short in exactly the shocked month and nowhere else.

    The twin zeroes the tank's CAPACITY rather than merely emptying it,
    and that detail is the probe's, not a preference: an EMPTY tank with
    capacity intact simply fills in month 1 and draws in month 2, bridging
    the shock anyway. Emptying a store does not remove storage from the
    world; removing it does."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    release = {"op": "authorize_drawdown", "node": "C",
               "commodity": "crude_oil", "store": "tank", "volume": 30.0,
               "from": 1}
    scenario = {"name": "released",
                "modifications": STARVE_MONTH_2["modifications"] + [release]}

    bridged = solver.solve(shock.apply(_clock_toy(tranched=True), scenario))
    assert not bridged.shortages, (
        "an authorised tank big enough to cover the gap did not bridge it: "
        f"{bridged.shortages}")
    levels = bridged.stock_curve("C", "crude_oil")
    assert levels[1] < levels[0] - TOL, (
        f"the tank did not draw in the shocked month: {levels}")

    twin = solver.solve(shock.apply(_clock_toy(tranched=True, store=False),
                                    STARVE_MONTH_2))
    assert twin.shortages, "the zero-storage twin bridged a shock it cannot"
    months = sorted({s["month"] for s in twin.period_shortages})
    assert months == [2], (
        f"the twin went short in months {months}; the shock is in month 2 "
        "and nowhere else, so anything else is the clock leaking")


def test_the_forward_spread_is_the_carrying_cost():
    """CALENDAR-SPREAD NO-ARBITRAGE, falling out of the LP rather than
    asserted. Wherever a store carries stock from one month to the next and
    sits strictly inside its bounds, the next month's price must be
    (this month's + the carrying cost) / what survives the carry. This is
    the cleanest evidence the storage duals mean what they claim; probed at
    M23 to a gap of 0.00e+00, with and without boil-off."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    starve_last = {"name": "month 3 starved", "modifications": [
        {"op": "scale_production", "node": "A", "commodity": "crude_oil",
         "factor": 0.2, "periods": [3, 3]}]}
    checked = 0
    for loss in (0.0, 0.18):
        world = shock.apply(_clock_toy(initial=0.0, loss=loss), starve_last)
        sol = solver.solve(world)
        store = world.node("C").stores_of("crude_oil")[0]
        carry = store.carry_cost / world.periods
        retain = store.retain_per_period(world.periods)
        prices = sol.price_curve("C", "crude_oil")
        levels = sol.stock_curve("C", "crude_oil")
        for t in range(world.periods - 1):
            inside = (store.floor_in(t) + TOL < levels[t]
                      < store.capacity - TOL)
            if not inside:
                continue
            checked += 1
            predicted = (prices[t] + carry) / retain
            assert prices[t + 1] == pytest.approx(predicted, abs=1e-6), (
                f"loss {loss}: carrying from month {t + 1} to {t + 2}, the "
                f"spread should be the carrying cost — predicted "
                f"{predicted:g}, got {prices[t + 1]:g}")
    assert checked >= 2, (
        "no store carried strictly inside its bounds, so the identity was "
        "never actually exercised")


def test_the_loader_refuses_a_store_that_cannot_be_one():
    """Make silent failures loud, applied to tanks. A zero carrying cost is
    free time travel; a loss rate of 1.0 is a hole, not a tank; a store
    opening fuller than its capacity is a typo; and an unprovenanced store
    is exactly the figure this project refuses to print."""
    world_mod = _module_or_skip("engine.world", "M1")
    base = {
        "schema_version": 1, "unit": "Mt", "periods": 3,
        "commodities": [{"id": "crude_oil", "unit": "Mt"}],
        "war_risk": {"rate_of_hull_value": 0.01,
                     "premium_per_tonne": {"crude_oil": 1.0},
                     "hull_value_usd": {"crude_oil": 100.0},
                     "cargo_per_transit_t": {"crude_oil": 1.0}},
        "nodes": [
            {"id": "A", "production": {"crude_oil": 100.0},
             "consumption": {"crude_oil": 0.0}},
            {"id": "C", "production": {"crude_oil": 0.0},
             "consumption": {"crude_oil": 60.0}},
        ],
        "edges": [{"id": "AC", "from": "A", "to": "C", "cost": 5.0,
                   "capacity": None, "chokepoints": [],
                   "commodities": ["crude_oil"], "mode": "sea",
                   "distance_km": 5000}],
        "chokepoints": [],
    }
    good = {"label": "tank", "capacity": 30.0, "initial": 10.0,
            "carry_cost": 6.0, "loss_rate": 0.0, "src": "toy"}

    def write(store_overrides, tmp):
        import copy
        raw = copy.deepcopy(base)
        st = dict(good)
        st.update(store_overrides)
        raw["nodes"][1]["stores"] = {"crude_oil": [st]}
        tmp.write_text(json.dumps(raw), encoding="utf-8")
        return tmp

    tmpdir = ROOT / ".pytest_tmp"
    tmpdir.mkdir(exist_ok=True)
    path = tmpdir / "m23_store.json"

    # the good one loads
    world = world_mod.load(write({}, path))
    assert world.periods == 3
    assert world.node("C").stores_of("crude_oil")[0].label == "tank"

    for overrides, expect in (
            ({"carry_cost": 0.0}, "carry_cost"),
            ({"carry_cost": -1.0}, "carry_cost"),
            ({"loss_rate": 1.0}, "loss_rate"),
            ({"loss_rate": -0.1}, "loss_rate"),
            ({"initial": 40.0}, "exceeds capacity"),
            ({"initial": -1.0}, "initial"),
            ({"capacity": 0.0}, "capacity"),
            ({"src": None}, "src"),
    ):
        with pytest.raises(world_mod.WorldIntegrityError) as e:
            world_mod.load(write(overrides, path))
        assert expect in str(e.value), (
            f"loading a store with {overrides} failed for the wrong reason: "
            f"{e.value}")


def test_a_lossy_store_that_opens_full_is_warned_about():
    """The trap the Phase 5 spec named before it could bite: boil-off
    applies to HELD stock, so a lossy store with a positive opening level
    bleeds every month and the floor forces make-up cargo to be bought in
    the UNDISTURBED baseline. Lossy stores model spare capacity and should
    open EMPTY; the loader says so out loud rather than letting the
    stationary baseline quietly stop being stationary."""
    world_mod = _module_or_skip("engine.world", "M1")
    solver = _module_or_skip("engine.solver", "M2")
    world = _clock_toy(initial=10.0, loss=0.18)
    sol = solver.solve(world)
    bled = sum(r["loss"] for r in sol.stock_levels)
    assert bled > TOL, "a lossy store held stock without losing any of it"
    # and the make-up purchase is real, not cosmetic
    lossless = solver.solve(_clock_toy(initial=10.0, loss=0.0))
    assert sol.total_cost > lossless.total_cost + TOL, (
        "boil-off cost the world nothing, so the physics is not in the LP")


def test_period_ranges_and_the_scalars_they_leave_alone():
    """A shock that lasts SOME months keeps every scalar true. That is what
    lets all ten shipped scenarios — none of which names a month — keep
    their exact meaning, and what lets `edge.capacity` still mean the
    lane's whole-horizon ceiling on screen."""
    shock = _module_or_skip("engine.shock", "M3")
    world = _clock_toy()
    shocked = shock.apply(world, STARVE_MONTH_2)

    assert world.node("A").production["crude_oil"] == 100.0, (
        "apply() mutated the world it was given")
    assert shocked.node("A").production["crude_oil"] == 100.0, (
        "a month-2-only shock moved the whole-horizon scalar")
    got = [shocked.node("A").production_in("crude_oil", t) for t in range(3)]
    assert got == [100.0, 20.0, 100.0], got

    # a WHOLE-horizon shock still moves the scalar and writes no schedule,
    # which is what keeps the pre-M23 behaviour bit-exact
    whole = shock.apply(world, {"name": "always", "modifications": [
        {"op": "scale_production", "node": "A", "commodity": "crude_oil",
         "factor": 0.2}]})
    assert whole.node("A").production["crude_oil"] == 20.0
    assert whole.node("A").production_by_period is None

    # and a month range outside the horizon is refused rather than clamped
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(world, {"name": "bad", "modifications": [
            {"op": "close_edge", "edge": "AC", "periods": [2, 9]}]})
    assert "outside this world's horizon" in str(e.value)

    # a month range on a single-period world is refused too: it would read
    # like a timed shock and behave like a permanent one
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(_clock_toy(periods=1), {"name": "bad", "modifications": [
            {"op": "close_edge", "edge": "AC", "periods": [1, 1]}]})
    assert "single period" in str(e.value)


def test_stacking_a_scenario_onto_a_timed_one_keeps_its_months():
    """Applying a second scenario to an already-shocked world must not
    forget the first one's calendar. This is not hypothetical: it is what
    `verify_prices` does on every price it checks, and the first build of
    the clock reset the schedule to the scalars — which showed up as
    measured prices in the hundreds of thousands."""
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    once = shock.apply(_clock_toy(), STARVE_MONTH_2)
    twice = shock.apply(once, {"name": "and again", "modifications": [
        {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
         "factor": 1.01}]})
    got = [twice.node("A").production_in("crude_oil", t) for t in range(3)]
    assert got == [100.0, 20.0, 100.0], (
        f"the month-2 production shock was lost when a second scenario was "
        f"stacked on it: {got}")

    checks = shock.verify_prices(once, months="all")
    bad = [c for c in checks if not c["agrees"] and not c["kink"]]
    assert not bad, (
        "measured prices disagree with the duals on a timed world: "
        f"{bad[:3]}")


# --------------------------------------------------------------------- #
#  (t) M24 — the dataset gets tanks and twelve months
# --------------------------------------------------------------------- #

def _carrying_charge(world):
    """What the world pays a year to hold everything it holds. Computed
    from the dataset rather than from a solve, so a test that compares the
    two is comparing two different things."""
    return sum(st.initial * st.carry_cost
               for n in world.nodes for c in world.commodities
               for st in n.stores_of(c))


def _flattened(world):
    """The seasonal dataset with its seasons stripped: profiles removed,
    every store forced under the floor rule. This is the CONTAINED flat
    case (M31) — the world the M24 stationary invariants keep their full
    force on, exactly as the Phase 6 spec's amendment 1 says. It is a
    test instrument, never scenario vocabulary."""
    from engine.world import Node, Store, World as _W
    nodes = []
    # M52 named the four ENGINE sites that construct a Store and made each
    # carry every field. This is the FIFTH — a test instrument — and it
    # was missed by that audit because it is not in engine/. It dropped
    # `obligation` and `year_opening` silently. Measured when found: zero
    # change to any flat-world result, because this flattener forces every
    # store to `boundary="floor"` and all three of the dataset's mandates
    # compute BELOW their stores' openings, so max(opening, mandate) picks
    # the opening either way. Inert by coincidence, not by design — an
    # obligation above its store's opening would have made this instrument
    # quietly stop measuring what it claims. Carried now; the field-parity
    # test below keeps the next field from slipping through.
    for n in world.nodes:
        stores = {c: [Store(label=s.label, capacity=s.capacity,
                            initial=s.initial, carry_cost=s.carry_cost,
                            loss_rate=s.loss_rate, src=s.src,
                            boundary="floor",
                            authorizations=s.authorizations,
                            obligation=s.obligation,
                            obligation_level=s.obligation_level,
                            year_opening=s.year_opening)
                      for s in held]
                  for c, held in (n.stores or {}).items()}
        nodes.append(Node(id=n.id, name=n.name, xy=tuple(n.xy),
                          production=n.production,
                          consumption=n.consumption,
                          tranches=n.tranches, stores=stores))
    return _W(commodities=world.commodities, nodes=nodes,
              edges=world.edges, chokepoints=world.chokepoints,
              raw=world.raw, war_risk_premium=world.war_risk_premium,
              periods=world.periods,
              calendar_origin=world.calendar_origin,
              # M101: the sixth World field this instrument had to be
              # taught. Without it the flattened world lost its canal
              # tolls and 133 Mt of crude went back through Suez.
              canal_tolls=world.canal_tolls,
              # M105: the seventh, carried the day the field was added.
              lane_costs=world.lane_costs)


def test_the_stationary_baseline_is_twelve_flat_months():
    """THE NEW 'BASELINE FEEDS ITSELF' (M24), and it is five claims at
    once. The undisturbed twelve-month world must be twelve copies of the
    static one: every month moving the same tonnage, storage FLAT at its
    opening level, no month short, nothing saturating in any month, and a
    bill that is the static bill plus exactly the carrying charge on stocks
    nobody is authorised to touch.

    That last clause is the M23 correction to the Phase 5 spec, which
    predicted the two bills would be EQUAL. They cannot be: the boundary
    rule freezes every tank at its opening level, and holding a tonne
    costs money, so the twelve-month world pays a year's rent the static
    world never saw. The rent is a constant and it is computable from the
    dataset alone, which is what makes this an exact test rather than a
    band.

    AMENDED at M31, deliberately, per the Phase 6 spec's amendment 1:
    the dataset now carries SEASONS, so these five claims hold with full
    force on the FLATTENED world — profiles stripped, every store under
    the floor rule — which is the contained case the amendment names.
    The real seasonal baseline has its own invariant
    (test_the_periodic_baseline_breathes_and_returns).

    If this fires, the dataset or the boundary rule is wrong — reconcile,
    never tune (the M9.5 rule, now with a time axis)."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    if solver.periods_of(world) < 2:
        pytest.skip("the dataset has no clock yet (it arrives at M24)")

    world = _flattened(world)
    timed = solver.solve(world)
    static = solver.solve(world.collapsed())

    # 1. the bill: static + the year's rent, exactly
    rent = _carrying_charge(world)
    assert timed.carrying_charge == pytest.approx(rent, abs=1e-6), (
        f"the solve says the world pays {timed.carrying_charge:,.4f} to "
        f"hold its stocks; the dataset says {rent:,.4f}")
    assert timed.total_cost == pytest.approx(static.total_cost + rent,
                                             abs=1e-6), (
        f"the twelve-month bill is {timed.total_cost:,.6f}; the static "
        f"bill plus the carrying charge is {static.total_cost + rent:,.6f}. "
        "With every tank frozen at its opening level those two are the "
        "same number.")

    # 2. storage FLAT — every month closes where it opened
    assert timed.stock_levels, "the dataset has stores but the solve has none"
    worst = max(abs(r["closing"] - r["opening"]) for r in timed.stock_levels)
    assert worst < TOL, (
        f"storage moved in the undisturbed baseline (worst |closing - "
        f"opening| = {worst:g} Mt). Nothing may draw on a tank without an "
        "authorisation, and nothing here has one.")

    # 3. no month goes short
    assert not timed.period_shortages, (
        "the undisturbed twelve-month world goes short in "
        f"{sorted({s['month'] for s in timed.period_shortages})}")

    # 4. nothing saturates in ANY month
    hot = [u for u in timed.period_utilizations if u["utilization"] > 0.999
           and u["chokepoint"] in _straits(world)]
    assert not hot, (
        f"a chokepoint saturates in the undisturbed baseline: "
        f"{[(u['chokepoint'], u['month'], round(u['utilization'], 4)) for u in hot[:3]]}")

    # 5. the twelve months are copies of each other
    moved = {}
    for f in timed.period_flows:
        moved[f["month"]] = moved.get(f["month"], 0.0) + f["volume"]
    assert len(moved) == solver.periods_of(world)
    spread = max(moved.values()) - min(moved.values())
    assert spread < TOL, (
        f"the months are not identical (spread {spread:g} Mt). With the "
        "seasons stripped an undisturbed year has no reason to prefer "
        "one month to another.")


def test_the_periodic_baseline_breathes_and_returns():
    """THE PERIODIC BASELINE (M31) — the seasonal world's own version of
    'the baseline feeds itself', per the Phase 6 spec's amendment 1. Four
    claims: no month goes short, nothing saturates in any month, every
    store ends the year within tolerance of its opening (cycle stores by
    their closing bound, floor stores by their frozen floor, empty spare
    capacity by having no reason to hold anything at the horizon's end —
    no secular drift anywhere), and the year actually BREATHES: the
    months are measurably different, because a dataset that carries
    harvests and winters and produces twelve identical months would mean
    the profiles are not reaching the LP.

    If a month goes short or a chokepoint saturates, the data is
    inconsistent — reconcile the figures, never tune a share or a
    profile until it stops (the M9.5 rule). The first M31 build measured
    exactly such a failure: the US grain store curated to open at the
    Dec-1 PEAK starved the horizon's December beside a full silo, and
    the fix was better curation (the interpolated Jan-1 opening), not a
    band."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    if solver.periods_of(world) < 2:
        pytest.skip("the dataset has no clock yet")
    if not any(n.production_profile or n.consumption_profile
               for n in world.nodes):
        pytest.skip("the dataset has no seasons yet (they arrive at M31)")

    sol = solver.solve(world)
    assert not sol.period_shortages, (
        "the undisturbed seasonal world goes short in months "
        f"{sorted({s['month'] for s in sol.period_shortages})} — "
        "reconcile the data, never tune a profile until it stops")
    hot = [u for u in sol.period_utilizations if u["utilization"] > 0.999
           and u["chokepoint"] in _straits(world)]
    assert not hot, (
        f"a chokepoint saturates in the undisturbed seasonal baseline: "
        f"{[(u['chokepoint'], u['month']) for u in hot[:3]]}")
    opens = {(n.id, c, st.label): st.initial for n in world.nodes
             for c, held in (n.stores or {}).items() for st in held}
    closings = {(r["node"], r["commodity"], r["store"]): r["closing"]
                for r in sol.stock_levels
                if r["month"] == solver.periods_of(world)}
    worst = max(abs(v - opens[k]) for k, v in closings.items())
    assert worst < TOL, (
        f"a store drifted year-over-year by {worst:g} Mt — the periodic "
        "baseline must end where it began or every later year would "
        "start from a different world")
    moved = {}
    for f in sol.period_flows:
        moved[f["month"]] = moved.get(f["month"], 0.0) + f["volume"]
    spread = max(moved.values()) - min(moved.values())
    assert spread > 1.0, (
        f"the seasonal baseline's months differ by only {spread:g} Mt — "
        "the world has harvests and winters in its dataset and is not "
        "breathing, so the profiles are not reaching the LP")


def test_the_collapsed_world_is_the_static_world():
    """COLLAPSE-TO-STATIC (M24). `World.collapsed()` must reproduce the
    pre-clock engine — same lanes, same volumes, same prices, and a bill
    with no rent in it, because at one period a store emits no column at
    all. This is what lets the severity sweeps and the sensitivity records
    keep measuring the thing they were built to measure after the dataset
    grew a clock.

    AMENDED at M31: the annual-agreement half runs against the FLATTENED
    world (profiles stripped, floor rule everywhere) — a SEASONAL world's
    annual answer legitimately differs from the static one, and that
    difference is Phase 6's content, not a bug (the spec's amendment 3).
    collapsed() itself strips profiles, so the static side is unchanged
    either way."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    static = solver.solve(world.collapsed())

    assert static.periods == 1
    assert static.stock_levels == [], (
        "a store emitted rows on the collapsed world; with one period "
        "there is no second month to carry a tonne into, so it cannot "
        "change the answer and must not change the LP")
    assert static.carrying_charge == 0.0, (
        "the collapsed world paid rent on tanks that are not in its LP")

    # and the annual figures agree with the FLATTENED twelve-month world's
    timed = solver.solve(_flattened(world))
    fs = {(f["edge"], f["commodity"], f["direction"]): f["volume"]
          for f in static.flows}
    ft = {(f["edge"], f["commodity"], f["direction"]): f["volume"]
          for f in timed.flows}
    worst = max(abs(ft.get(k, 0.0) - v) for k, v in fs.items())
    assert worst < TOL, f"annual lane volumes differ by {worst:g} Mt"
    ps = {(p["node"], p["commodity"]): p["price"]
          for p in static.prices if p["determinate"]}
    pt = {(p["node"], p["commodity"]): p["price"]
          for p in timed.prices if p["determinate"]}
    worst = max(abs(pt[k] - v) for k, v in ps.items())
    assert worst < TOL, f"annual prices differ by {worst:g}"


def test_a_whole_horizon_shock_reproduces_its_static_answer():
    """THE NEUTRALITY SPOT-CHECK (M24), armed as a standing test on one
    scenario. Every shipped scenario is a WHOLE-HORIZON shock — none names
    a month — and none authorises a drawdown, so no tank may move and the
    clock cannot change the answer. The bill differs by the carrying
    charge, which is the same constant on both sides and therefore cancels
    out of every delta the report prints.

    Measured across all eleven shipped scenarios at M24: worst freight-bill
    gap 1.4e-09, worst price gap 1.1e-13, worst unmet-demand gap 2.3e-13.
    Any REAL deviation here is a bug in the clock, not a finding.

    AMENDED at M31: neutrality is a property of the FLAT world, so this
    runs on the flattened dataset (profiles stripped, floor rule
    everywhere — the spec's amendment 3). On the seasonal world the
    clock legitimately changes the answer; that is the phase's content."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("the dataset has no clock yet (it arrives at M24)")
    path = ROOT / "scenarios" / "suez_closed.json"
    if not path.exists():
        pytest.skip("scenarios/suez_closed.json is missing")

    world = _flattened(world)
    scn = shock.load_scenario(path)
    timed = solver.solve(shock.apply(world, scn))
    static = solver.solve(shock.apply(world.collapsed(), scn))

    freight = timed.total_cost - timed.carrying_charge
    assert freight == pytest.approx(static.total_cost, abs=1e-4), (
        f"the freight half of {path.name}'s bill moved when the clock "
        f"arrived: {freight:,.6f} vs {static.total_cost:,.6f}")
    assert timed.carrying_charge == pytest.approx(
        _carrying_charge(world), abs=1e-6), (
        "a whole-horizon shock moved a tank. Without an authorisation "
        "nothing may draw on one, so the rent is a constant.")
    ps = {(p["node"], p["commodity"]): p["price"]
          for p in static.prices if p["determinate"]}
    pt = {(p["node"], p["commodity"]): p["price"]
          for p in timed.prices if p["determinate"]}
    worst = max(abs(pt[k] - v) for k, v in ps.items())
    assert worst < TOL, f"prices moved by {worst:g} under the clock"


def test_every_store_in_the_dataset_says_where_it_came_from():
    """A tank is a quantity like any other: it carries provenance, a
    strictly positive carrying cost (a free store is free time travel),
    a loss rate the physics can justify, and a capacity it cannot open
    fuller than. The loader enforces the shape; this checks the DATASET
    actually shipped with it rather than merely being able to."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    stores = [(n.id, c, st) for n in world.nodes for c in world.commodities
              for st in n.stores_of(c)]
    if not stores:
        pytest.skip("no stores in the dataset yet (they arrive at M24)")

    for nid, c, st in stores:
        where = f"{nid}/{c}/{st.label}"
        assert st.src, f"{where} has no provenance"
        assert st.carry_cost > 0.0, f"{where} has a free carrying cost"
        assert 0.0 <= st.loss_rate < 1.0, f"{where} loss_rate {st.loss_rate}"
        assert 0.0 <= st.initial <= st.capacity + 1e-9, (
            f"{where} opens at {st.initial} against capacity {st.capacity}")
        # The trap the Phase 5 spec named before it could bite: a lossy
        # store holding stock bleeds every month, and the floor then forces
        # make-up cargo to be bought in the UNDISTURBED baseline.
        assert not (st.initial > 0.0 and st.loss_rate > 0.0), (
            f"{where} opens with stock AND loses some every month. Lossy "
            "stores model spare capacity and must open EMPTY, or the "
            "stationary baseline stops being stationary.")

    # A store on a commodity the node does not trade at all would be a tank
    # with nothing to put in it.
    for nid, c, st in stores:
        node = world.node(nid)
        assert (node.consumption.get(c, 0.0) > 0.0
                or node.production.get(c, 0.0) > 0.0), (
            f"{nid} holds {c} in {st.label!r} but neither produces nor "
            "consumes any")


def test_the_dataset_holds_no_lng_and_says_why():
    """REVISITED AND CLOSED at M31, exactly as the original demanded.
    M22 hunted global terminal tank capacity and did NOT retrieve it
    (the GIIGNL mirror 404'd), so from M24 to M30 the dataset wrote no
    LNG store and this test kept the consequence visible: 'nothing
    bridges an LNG shock' was a statement about an unretrieved number.
    M28's re-hunt LANDED the number — the GIIGNL 2026 per-terminal
    tables, parsed whole — and M31 wrote the stores, deliberately, with
    the write-up in DATA_NOTES.md M31. What this test now guards is the
    closure's honesty: the stores exist at SOURCED capacities, Japan and
    Korea open at their sourced JODI stock readings under the cycle rule
    (their monthly stock series is the sourced seasonal gradient the
    boundary rule requires), everything else opens EMPTY (no inventory
    reading was retrieved, and empty adds no unsourced stock), and the
    dataset's lng_storage note says the caveat closed rather than
    letting the old one linger as a false confession."""
    world = _world_or_skip()
    lng_stores = {n.id: n.stores_of("lng") for n in world.nodes
                  if n.stores_of("lng")}
    assert lng_stores, (
        "the LNG stores are gone. Removing them reopens the M24 caveat "
        "and changes the phase's headline asymmetry — that is a decision "
        "for the human, made in DATA_NOTES, not a quiet edit.")
    for nid in ("japan", "south_korea"):
        held = lng_stores.get(nid)
        assert held, f"{nid} lost its LNG store"
        assert held[0].boundary == "cycle", (
            f"{nid}'s LNG tanks are no longer a cycle store — their "
            "sourced monthly stock series is the seasonal gradient that "
            "justified the rule, so changing it needs the argument "
            "re-made")
        assert held[0].initial > 1.0, (
            f"{nid}'s tanks no longer open at their sourced JODI stock "
            "reading")
    # M70: an opening may be NON-ZERO where an inventory READING was
    # sourced for it — GIE ALSI's gas-day 2025-12-31 LNG in tank, summed
    # per node, opened europe_nw and europe_med. The rule is unchanged in
    # kind: a non-zero opening needs a reading behind it, and the reading's
    # source is on the leaf (never 'derived', never 'recollection').
    raw_nodes = {n["id"]: n for n in world.raw["nodes"]}
    for nid, held in lng_stores.items():
        if nid in ("japan", "south_korea"):
            continue
        for st in held:
            if st.initial == 0.0:
                continue
            raw_store = next(s for s in raw_nodes[nid]["stores"]["lng"]
                             if s["label"] == st.label)
            src = raw_store["initial"].get("src")
            assert src and src not in ("derived", "recollection"), (
                f"{nid}'s LNG tanks open at {st.initial} Mt with no "
                f"sourced inventory reading behind it (src {src!r}) — "
                "empty is the only claim that adds no unsourced stock")
    note = world.raw.get("lng_storage")
    assert note and "CLOSED" in str(note.get("note", "")), (
        "the dataset's lng_storage note no longer says the M24 caveat "
        "closed — an LNG store the note disowns reads as a mistake, and "
        "a closed caveat nobody recorded reads as if it never existed")


# ===================================================================== #
#  M30 — THE SEASONS: profiles, the per-store boundary rule, and the
#  demand-weighted price identity. Every mechanism here was probed at M29
#  before it was built (tools/m29_probe.py), and the human chose the
#  per-store boundary rule off the probe's measured table on 2026-08-26.
# ===================================================================== #

def _seasonal_toy(rule, periods=3, initial=40.0, capacity=60.0):
    """A harvest world: A grows everything in the LAST month, C eats all
    year, and C's tank must bridge the gap. `rule` is the boundary rule
    under test."""
    from engine.world import Edge, Node, Store, World
    stores = {"crude_oil": [Store(label="silo", capacity=capacity,
                                  initial=initial, carry_cost=6.0,
                                  loss_rate=0.0, src="toy",
                                  boundary=rule)]}
    a = Node(id="A", name="A", xy=(0, 0), production={"crude_oil": 100.0},
             consumption={"crude_oil": 0.0},
             production_profile={"crude_oil": [0.0] * (periods - 1)
                                 + [float(periods)]})
    c = Node(id="C", name="C", xy=(1, 0), production={"crude_oil": 0.0},
             consumption={"crude_oil": 60.0}, stores=stores)
    e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
             chokepoints=[], commodities=["crude_oil"], mode="sea",
             distance_km=5000)
    return World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                 chokepoints=[], raw={}, periods=periods,
                 calendar_origin="2026-01")


def test_absent_profile_is_flat_bit_exact():
    """THE CONTAINMENT PATTERN, fourth appearance (M17 tranches, M23 T=1,
    M24 collapse, now profiles): a world with all-ones profiles must solve
    IDENTICALLY to the same world with no profiles at all — not close,
    identical — because an absent profile means flat and flat means the
    old model. The multiply-by-one path and the no-profile path must be
    the same answer to the last bit."""
    solver = _module_or_skip("engine.solver", "M2")
    plain = _clock_toy(tranched=True)
    ones = _clock_toy(tranched=True)
    for n in ones.nodes:
        n.production_profile = {"crude_oil": [1.0] * ones.periods}
        n.consumption_profile = {"crude_oil": [1.0] * ones.periods}
    a, b = solver.solve(plain), solver.solve(ones)
    assert a.total_cost == b.total_cost
    assert a.flows == b.flows
    assert a.prices == b.prices
    assert a.shortages == b.shortages
    assert a.stock_levels == b.stock_levels


def test_a_cycle_store_does_the_silos_job_and_a_floor_store_cannot():
    """The M29 probe's central table, pinned through the ENGINE. In a
    harvest world (all production in the last month), a `cycle` store
    bridges the lean months and closes exactly at its opening; the same
    store under the `floor` rule leaves the lean months starving beside a
    full tank. Both halves are the finding — the split rule exists
    because NEITHER rule can be universal."""
    solver = _module_or_skip("engine.solver", "M2")
    cycled = solver.solve(_seasonal_toy("cycle"))
    floored = solver.solve(_seasonal_toy("floor"))

    assert sum(s["volume"] for s in cycled.shortages) == pytest.approx(
        0.0, abs=TOL), "the cycle store failed to bridge a plain harvest"
    closing = [s for s in cycled.stock_levels if s["month"] == 3][0]
    assert closing["closing"] == pytest.approx(40.0, abs=TOL), (
        "the cycle store must END at its opening level — the periodic "
        "boundary condition is its one obligation")
    assert closing["boundary"] == "cycle"

    assert sum(s["volume"] for s in floored.shortages) == pytest.approx(
        40.0, abs=TOL), (
        "under the floor rule the lean months must starve beside the full "
        "tank — if they did not, the floor rule quietly stopped binding "
        "and authorize_drawdown lost its meaning")


def test_authorize_drawdown_is_rejected_on_a_cycle_store():
    """A cycle store needs no permission to do its seasonal job, so an
    authorization aimed at one would read like a policy decision and
    change nothing. plan() refuses it in plain English instead."""
    shock = _module_or_skip("engine.shock", "M3")
    world = _seasonal_toy("cycle")
    with pytest.raises(shock.ScenarioError) as e:
        shock.plan(world, {"name": "wrong", "modifications": [
            {"op": "authorize_drawdown", "node": "C",
             "commodity": "crude_oil", "store": "silo", "volume": 10.0}]})
    assert "cycle" in str(e.value).lower()
    # ...and the floor twin accepts the same op, so the refusal is about
    # the rule, not the plumbing.
    shock.plan(_seasonal_toy("floor"), {"name": "right", "modifications": [
        {"op": "authorize_drawdown", "node": "C",
         "commodity": "crude_oil", "store": "silo", "volume": 10.0}]})


def test_the_annual_price_is_the_demand_weighted_mean_when_profiled():
    """THE M30 IDENTITY, probed at M29 (five determinate regimes, worst
    gap 1.7e-8): one more tonne of ANNUAL demand arrives in each month in
    proportion to that month's share of the year's demand — that is
    literally what scale_demand does, and scale_demand is how
    verify_prices asks the question. So the annual price is the
    DEMAND-SHARE-WEIGHTED mean of the monthly prices, and the plain mean
    is measurably wrong wherever a profile (or a per-month shock) makes
    the months differ. On uniform months the weights are exactly 1/T and
    the M23 plain mean survives on its old code path, which is what kept
    the real dataset bit-exact through this change."""
    from engine.world import Edge, Node, World
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")

    a = Node(id="A", name="A", xy=(0, 0), production={"crude_oil": 100.0},
             consumption={"crude_oil": 0.0})
    c = Node(id="C", name="C", xy=(1, 0), production={"crude_oil": 0.0},
             consumption={"crude_oil": 60.0},
             consumption_profile={"crude_oil": [1.5, 0.9, 0.6]})
    e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
             chokepoints=[], commodities=["crude_oil"], mode="sea",
             distance_km=5000)
    world = World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                  chokepoints=[], raw={}, periods=3,
                  calendar_origin="2026-01")
    # starve month 1's production so its price differs from the others —
    # a flat price curve cannot tell the two means apart
    shocked = shock.apply(world, {"name": "m1 starved", "modifications": [
        {"op": "scale_production", "node": "A", "commodity": "crude_oil",
         "factor": 0.2, "periods": [1, 1]}]})
    sol = solver.solve(shocked)

    rows = sorted((p for p in sol.period_prices if p["node"] == "C"),
                  key=lambda p: p["month"])
    dems = [r["demand"] for r in rows]
    weighted = sum(d / sum(dems) * r["price"] for d, r in zip(dems, rows))
    plain = sum(r["price"] for r in rows) / len(rows)
    annual = sol.price_at("C", "crude_oil")
    assert annual == pytest.approx(weighted, abs=TOL), (
        f"the annual price is {annual:g} but the demand-weighted mean of "
        f"its months is {weighted:g}")
    assert abs(annual - plain) > 1.0, (
        "the two means coincided, so this toy no longer distinguishes "
        "them and the test has stopped testing anything")
    # the referee agrees: perturb-and-resolve measures the same number
    checks = shock.verify_prices(shocked, sol)
    rec = [r for r in checks if r["node"] == "C" and r["month"] is None][0]
    assert rec["agrees"], (
        f"verify_prices measured {rec['measured_up']:g} against the "
        f"reported {rec['reported']:g} — the report and the referee have "
        "stopped asking the same question")


def test_profiles_survive_apply_and_compose_with_shocks():
    """The M23 _evolve trap's seasonal twin, pre-empted: a shocked world
    must keep its seasons. A whole-horizon demand scale multiplies the
    base layer and the profile re-multiplies on top; a month-ranged
    production shock scales that month's SEASONAL quantity. If this
    fires, apply() has silently deseasonalised the world — measured
    prices in the hundreds of thousands were the M23 symptom."""
    shock = _module_or_skip("engine.shock", "M3")
    world = _seasonal_toy("cycle")

    doubled = shock.apply(world, {"name": "double", "modifications": [
        {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
         "factor": 2.0}]})
    cn = doubled.node("C")
    for t in range(3):
        assert cn.consumption_in("crude_oil", t) == pytest.approx(
            2.0 * 60.0, abs=TOL)  # C's demand is unprofiled in this toy

    halved = shock.apply(world, {"name": "halve m3", "modifications": [
        {"op": "scale_production", "node": "A", "commodity": "crude_oil",
         "factor": 0.5, "periods": [3, 3]}]})
    an = halved.node("A")
    assert an.production_profile, "apply() dropped the production profile"
    assert an.production_in("crude_oil", 2) == pytest.approx(
        0.5 * 100.0 * 3.0, abs=TOL), (
        "a month-ranged shock must scale the month's SEASONAL quantity")
    assert an.production_in("crude_oil", 0) == pytest.approx(0.0, abs=TOL)


def test_collapsed_strips_profiles():
    """The static view is the ANNUAL world, and a profile's mean is 1 by
    loader guarantee, so stripping it is exact rather than approximate. A
    T-long weight list indexed at the single period would instead apply
    one month's season to the whole year — silently."""
    world = _seasonal_toy("cycle")
    static = world.collapsed()
    assert static.periods == 1
    assert static.node("A").production_in("crude_oil", 0) == 100.0
    assert not static.node("A").production_profile


def test_the_loader_holds_the_seasons_to_the_same_standard():
    """Profiles and boundary rules are sourced claims like any other
    quantity: a wrong mean is REJECTED (never renormalised), a wrong
    length cannot name every month once, a shape on a zero figure is a
    shape on nothing, an unknown boundary rule is a rule nobody argued
    for, and any phase-sensitive dataset must say which real month
    period 1 is."""
    import copy
    world_mod = _module_or_skip("engine.world", "M1")
    base = {
        "schema_version": 1, "unit": "Mt", "periods": 3,
        "calendar_origin": "2026-01",
        "commodities": [{"id": "crude_oil", "unit": "Mt"}],
        "war_risk": {"rate_of_hull_value": 0.01,
                     "premium_per_tonne": {"crude_oil": 1.0},
                     "hull_value_usd": {"crude_oil": 100.0},
                     "cargo_per_transit_t": {"crude_oil": 1.0}},
        "nodes": [
            {"id": "A", "production": {"crude_oil": 100.0},
             "consumption": {"crude_oil": 0.0},
             "production_profile": {"crude_oil": {
                 "weights": [0.0, 0.0, 3.0], "src": "toy"}}},
            {"id": "C", "production": {"crude_oil": 0.0},
             "consumption": {"crude_oil": 60.0}},
        ],
        "edges": [{"id": "AC", "from": "A", "to": "C", "cost": 5.0,
                   "capacity": None, "chokepoints": [],
                   "commodities": ["crude_oil"], "mode": "sea",
                   "distance_km": 5000}],
        "chokepoints": [],
    }
    tmpdir = ROOT / ".pytest_tmp"
    tmpdir.mkdir(exist_ok=True)
    path = tmpdir / "m30_profile.json"

    def write(mutate):
        raw = copy.deepcopy(base)
        mutate(raw)
        path.write_text(json.dumps(raw), encoding="utf-8")
        return path

    # the good one loads, and the profile reaches the Node
    world = world_mod.load(write(lambda r: None))
    assert world.calendar_origin == "2026-01"
    assert world.node("A").production_profile["crude_oil"] == [0.0, 0.0, 3.0]

    def prof(r):
        return r["nodes"][0]["production_profile"]["crude_oil"]

    cases = [
        (lambda r: prof(r).update(weights=[0.5, 0.5, 0.5]), "not 1"),
        (lambda r: prof(r).update(weights=[1.0, 1.0]), "horizon"),
        (lambda r: prof(r).update(weights=[-1.0, 1.0, 3.0]),
         "non-negative"),
        (lambda r: prof(r).pop("src"), "src"),
        (lambda r: r["nodes"][1].update(consumption_profile={
            "crude_oil": {"weights": [1.0, 1.0, 1.0], "src": "toy"}},
            consumption={"crude_oil": 0.0}), "nothing"),
        (lambda r: r.pop("calendar_origin"), "calendar_origin"),
        (lambda r: r.update(calendar_origin="March"), "YYYY-MM"),
    ]
    for mutate, expect in cases:
        with pytest.raises(world_mod.WorldIntegrityError) as e:
            world_mod.load(write(mutate))
        assert expect in str(e.value), (
            f"the loader refused for the wrong reason: {e.value}")

    # a cycle store without a calendar origin is refused for the same
    # phase-sensitivity; a bad boundary value is refused by name
    def add_store(r, boundary, origin=True):
        r["nodes"][1]["stores"] = {"crude_oil": [
            {"label": "silo", "capacity": 60.0, "initial": 40.0,
             "carry_cost": 6.0, "loss_rate": 0.0, "src": "toy",
             "boundary": boundary}]}
        del r["nodes"][0]["production_profile"]
        if not origin:
            r.pop("calendar_origin", None)

    world = world_mod.load(write(lambda r: add_store(r, "cycle")))
    assert world.node("C").stores_of("crude_oil")[0].boundary == "cycle"
    with pytest.raises(world_mod.WorldIntegrityError) as e:
        world_mod.load(write(lambda r: add_store(r, "cycle", origin=False)))
    assert "calendar_origin" in str(e.value)
    with pytest.raises(world_mod.WorldIntegrityError) as e:
        world_mod.load(write(lambda r: add_store(r, "elastic")))
    assert "boundary" in str(e.value)


def test_the_op_vocabulary_is_still_eight():
    """Seasonality is DATA, not a shock — no new op arrived with it, and
    the zero-storage twin instrument stays instrumentation (M26's rule).
    A ninth op is a kickoff amendment, not a commit."""
    shock = _module_or_skip("engine.shock", "M3")
    assert len(shock.VALID_OPS) == 8, (
        f"VALID_OPS is {sorted(shock.VALID_OPS)} - the vocabulary changed "
        "without a spec amendment")


def test_the_seasons_backtest_direction_holds():
    """THE FIFTH BACKTEST (M32), and the first to score the BASELINE:
    does the undisturbed world breathe on reality's calendar? Guards the
    earned parts, states the unearned ones.

    WHAT EMERGED, and is asserted here:

      * the US grain cycle TROUGHS IN AUGUST — the observed trough month
        (Sep-1 reading = end-August), emerging from harvest calendars
        and carrying costs alone, with nothing fitted to the stocks
        series,
      * its amplitude is the observed quarterly amplitude within a
        loose band (measured 1.09 — slightly deeper; the reason once
        given here, one silo for every harvest, was WITHDRAWN at M92),
      * the near-harvest readings land within a few percent (Dec-1 and
        Mar-1 both -2.0%), the deep-summer reading is the weakest
        (-34.1% at Sep-1, the point furthest from a harvest), and
      * WHEN NOW MATTERS: the same four-month Hormuz closure costs
        2.2x more landed at month 1 than at month 9 (82.7 vs 37.9 Mt),
        through two named mechanisms — a window at the horizon's start
        has no lead months to pre-build (the M26 headroom channel needs
        warning time), and the deep-winter window overlaps the LNG
        demand peak. With >= 4 months of warning the damage SATURATES
        (months 5-8, 7-10 and 9-12 are identical to a tonne).

    WHAT THIS DELIBERATELY DOES NOT PIN. The Jun-1 and Sep-1 point
    errors' exact values (bands are loose, per M26's discipline). And
    the japan/korea WINTER path: the model dumps its tanks by end-
    February where reality holds 4.7-4.9 Mt through March — M25's
    mechanism measured again (cryogenic carry, 17.25/t-month, dwarfs
    every baseline gradient, so a riskless model never holds for fear).
    That divergence is a RECORDED FINDING in the scorecard; what is
    pinned is the mechanism's footprint, so it cannot silently change
    without a write-up. See DATA_NOTES.md M32 and
    snapshots/seasons_scorecard.json."""
    world, sol = _solved_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    if solver.periods_of(world) < 2 or not any(
            n.production_profile or n.consumption_profile
            for n in world.nodes):
        pytest.skip("no seasons in the dataset yet (they arrive at M31)")
    path = sol.stock_curve("united_states", "grain", "all_positions")
    trough = path.index(min(path)) + 1
    assert trough == 8, (
        f"the US grain cycle troughs in month {trough}, not August — the "
        "harvest calendar has come loose from the cycle it produces")
    obs = {2: 264.488, 5: 159.404, 8: 96.573, 11: 383.542}
    for p, o in obs.items():
        err = (path[p - 1] - o) / o
        band = 0.05 if p in (2, 11) else 0.45
        assert abs(err) < band, (
            f"the model's period-{p} closing is {path[p - 1]:.1f} vs the "
            f"observed {o:.1f} ({err:+.1%}) — outside the band this "
            "backtest recorded. A diff to read, not a number to tune.")
    amp = (max(path) - min(path)) / (383.542 - 96.573)
    assert 0.85 < amp < 1.30, (
        f"the cycle's amplitude ratio is {amp:.3f}; M32 measured 1.09")
    # the mechanism footprint of the recorded LNG divergence: at the
    # sourced carry the tanks are empty by end-February
    jp = sol.stock_curve("japan", "lng", "terminal_tanks")
    assert jp[1] < 1e-6, (
        "japan's tanks now HOLD stock through February in the baseline — "
        "the recorded M32 divergence (model dumps, reality holds) has "
        "silently changed, and that needs a write-up, not a green run")

    # the window sweep, from the stored scorecard (regenerate with
    # `python tools/m32_seasons.py` if stale — the cycle pins above are
    # live, so memory cannot drift far from measurement unnoticed)
    card = ROOT / "snapshots" / "seasons_scorecard.json"
    assert card.exists(), "snapshots/seasons_scorecard.json is missing"
    sweep = json.loads(card.read_text(encoding="utf-8"))["window_sweep"]
    t = {k: v["unmet_total_mt"] for k, v in sweep["sweep"].items()}
    assert t["months_1-4"] > t["months_9-12"] + 20.0, (
        "a no-warning winter window is no longer much worse than a "
        "fully-warned autumn one — the calendar has stopped mattering")
    assert abs(t["months_5-8"] - t["months_9-12"]) < 1e-3, (
        "the saturation-of-warning finding broke: windows with >= 4 "
        "months of lead time were measured identical to a tonne")


# ===================================================================== #
#  M35 — THE SURPRISE: solve_surprise, its reductions, its theorems.
#  Probed at M34 (tools/m34_probe.py) before any of this existed.
# ===================================================================== #

def _hormuz_scn():
    path = ROOT / "scenarios" / "hormuz_2026_timed.json"
    if not path.exists():
        pytest.skip("hormuz_2026_timed.json is missing")
    return json.loads(path.read_text(encoding="utf-8"))


def test_full_warning_is_perfect_foresight_bit_exact():
    """THE REDUCTION (M35): announced=1 means the world knew everything
    from the start, which IS the perfect-foresight model — so
    solve_surprise at month 1 must return the ordinary solve's answer
    identically, not approximately. The containment pattern, sixth
    appearance."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    fore = solver.solve(shock.apply(world, scn))
    a1 = shock.solve_surprise(world, scn, 1)
    assert a1.announced == 1
    assert a1.total_cost == fore.total_cost
    assert a1.flows == fore.flows
    assert a1.prices == fore.prices
    assert a1.shortages == fore.shortages
    assert a1.stock_levels == fore.stock_levels


def test_a_surprise_that_never_comes_changes_nothing():
    """TIME-CONSISTENCY (M35, probed at M34 at 0.00e+00 on toys): the
    tail of an optimal plan is optimal for the tail problem, so a
    'surprise' carrying no physical change must reproduce the baseline.
    Ties may legitimately re-break across the seam (the M18 rule), so
    the pin is the BILL and the PRICES, not the primal bit for bit."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    base = solver.solve(world)
    noop = {"name": "nothing happens", "modifications": [
        {"op": "scale_demand", "node": "china", "commodity": "grain",
         "factor": 1.0}]}
    st = shock.solve_surprise(world, noop, 4)
    assert st.total_cost == pytest.approx(base.total_cost, abs=1e-6), (
        "a surprise that never came changed the bill — the stitch has "
        "broken time-consistency, which means the seam or the "
        "remaining-horizon world is wrong")
    ps = {(p["node"], p["commodity"]): p["price"]
          for p in base.prices if p["determinate"]}
    pt = {(p["node"], p["commodity"]): p["price"]
          for p in st.prices if p["determinate"]}
    # RESTATED AT M93, where grain prices moved 1.32 under a non-event at
    # an identical bill. Measured: iraq's grain is worth 24.1763 for a tonne
    # more AND a tonne less when the whole year is one plan, but once the
    # first three months are locked in it is a RANGE, 22.41 to 25.18 (seven
    # silos leave the tail nowhere free to give), and the solver reports an
    # end of it. So a moved price must be such a range, and the baseline's
    # price must lie inside it. One region is checked for each distinct
    # shift: a shared shift is one connected market.
    moved = {}
    for k, v in ps.items():
        if abs(pt[k] - v) > 1e-6:
            moved.setdefault(round(pt[k] - v, 3), k)
    worst = sorted(moved.items(), key=lambda kv: -abs(kv[0]))[:2]
    T = solver.periods_of(world)
    for shift, (node, com) in worst:
        weight = {m: world.node(node).consumption_in(com, m)
                  for m in range(4, T + 1)}
        demand = sum(weight.values()) / T
        flat = sum(weight[p["month"]] * p["price"] for p in base.period_prices
                   if (p["node"], p["commodity"]) == (node, com)
                   and p["month"] >= 4) / sum(weight.values())
        ends = []
        for sign in (-1, 1):
            f = 1 + sign * 0.02 / demand
            nudged = shock.solve_surprise(world, {
                "name": "a tonne", "modifications": [
                    {"op": "scale_demand", "node": node, "commodity": com,
                     "factor": f, "periods": [4, T]}]}, 4)
            ends.append((nudged.total_cost - st.total_cost)
                        / ((f - 1) * demand))
        assert ends[0] - 1e-3 <= flat <= ends[1] + 1e-3, (
            f"{node} {com}: the baseline price {flat:.4f} is outside the "
            f"range {ends} the locked-in tail allows, so the {shift:+.3f} "
            "move under a non-event is not a kink; the stitch is wrong")


def test_surprise_is_never_cheaper_and_earlier_news_never_hurts():
    """THE TWO THEOREMS (M35), armed on the shipped backtest scenario.
    The stitched plan is feasible for the full-foresight LP (nothing
    physical changes before the announcement), so restricting
    information cannot cheapen the plan; and a later-announced plan is
    feasible for every earlier-announced problem, so cost is monotone
    in the announcement month. A violation is a stitch bug, full stop
    — these are theorems, not measurements."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    costs = [shock.solve_surprise(world, scn, a).total_cost
             for a in (1, 2, 3)]
    for earlier, later in zip(costs, costs[1:]):
        assert later >= earlier - 1e-6, (
            f"earlier news HURT: costs by announcement month are "
            f"{[round(c, 2) for c in costs]}")
    assert costs[-1] >= costs[0] - 1e-6


def test_the_bill_decomposes_by_month():
    """period_costs (M35): the objective taken apart by month, the
    solver's own numbers, summing back to the bill within the tie-break
    drift M3.5 documented (the canonical primal may differ from the
    first solve's optimum by 1e-12..1e-10)."""
    world, sol = _solved_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    assert len(sol.period_costs) == solver.periods_of(world)
    assert sum(sol.period_costs) == pytest.approx(sol.total_cost,
                                                  abs=1e-6)


def test_the_surprise_rejects_what_it_cannot_mean():
    """Announced after the physics started would need the believed
    world to carry constraints it does not believe in (discovery lags
    are out of scope, per the Phase 7 spec) — refused in plain English,
    naming the first physical month. And the signature discipline
    holds: solve() still takes exactly one argument, and
    solve_surprise's announcement stays a parameter of the QUESTION,
    never world state."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_surprise(world, scn, 4)
    assert "first month" in str(e.value) or "physically" in str(e.value)
    assert set(inspect.signature(solver.solve).parameters) == {"world"}
    assert set(inspect.signature(shock.solve_surprise).parameters) == \
        {"world", "scenario", "announced"}


def test_committed_months_are_marked_as_believed():
    """A stitched month's price is the dual of the stage that COMMITTED
    it. Months before the announcement carry the believed plan's duals
    — the M34 probe measured the seam term and found its 'correction'
    exactly as vertex-unstable as the classic kinks, so the honest
    treatment is a pre_announcement marker, not an invented number."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    st = shock.solve_surprise(world, _hormuz_scn(), 3)
    for r in st.period_prices:
        assert r["pre_announcement"] == (r["month"] < 3)


def test_the_foresight_backtest_direction_holds():
    """THE SIXTH BACKTEST (M36): the same shocks under less knowledge.
    Guards the earned parts, states the unearned.

    WHAT EMERGED, and is asserted here:

      * THE VALUE OF FORESIGHT IS THE PRE-BUILD, TONNE FOR TONNE: on the
        2026 window, losing all warning costs exactly what full warning
        pre-built (39.2191 Mt both, residual 0.0) — M26's
        each-channel-erases-its-own-volume identity reappearing on the
        information axis, because under a binding ceiling every
        pre-built tonne is a served tonne,
      * THE RELEASE CHANNEL SURVIVES SURPRISE FULLY: the authorisation
        arrives with the news, and it erases exactly its own volume at
        every announcement month (residual 0.0 at a = 1, 2, 3),
      * 2022 IS KNOWLEDGE-INSENSITIVE: foresight and the sourced
        March-1 announcement produce the same answer to the digit (cost
        delta 0.0, same draw, same peak month) — M25's no-scarcity
        reading confirmed from a new axis: the early months had nothing
        worth doing, so knowing early was worth nothing, and
      * the value of foresight is ROBUST TO RIGIDITY: identical at the
        fourth decimal under SPR carry +/-20% and window +/-1 month,
        because it is pinned by the two warning months' logistics
        capacity and by nothing else the sensitivity moved.

    WHAT THIS DELIBERATELY DOES NOT PIN: the cost-side value of
    foresight (23,030 — freight- and penalty-mixed, data-sensitive),
    and the December spillover month (the tail honouring the silo's
    year-end bound; recorded in the scorecard, owned by the seasonal
    dataset, not the stitch). See DATA_NOTES.md M36 and
    snapshots/foresight_scorecard.json."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()

    fore = shock.solve_surprise(world, scn, 1)
    onset = shock.solve_surprise(world, scn, 3)
    u = lambda s: sum(x["volume"] for x in s.shortages)
    value = u(onset) - u(fore)
    assert value > 20.0, (
        f"the value of foresight collapsed to {value:.2f} Mt — the "
        "surprise has stopped costing anything, so either the stitch or "
        "the pre-build channel broke")

    base = solver.solve(world)
    lvl = lambda s, m: sum(r["closing"] for r in s.stock_levels
                           if r["month"] == m)
    prebuild = lvl(fore, 2) - lvl(base, 2)
    # RESTATED AT M86.5. M36's identity (value == pre-build) is the
    # scarce-world case of a wider one. On the netted LNG ledger the
    # foreseen event leaves NOBODY short, so foresight has erased the
    # whole gap and the pre-build runs 0.4639 Mt past it - and that
    # excess is, to the digit, the strait tonnage foresight chose not
    # to send (stock is cheaper than a berth carrying the war-risk
    # premium). So: pre-build == unmet erased + strait berths vacated.
    # With foresight still short the last term is zero and this is
    # M36's identity verbatim.
    hz = {e.id for e in world.edges_through("hormuz")}
    win = lambda s: sum(f["volume"] for f in s.period_flows
                        if f["edge"] in hz and 3 <= f["month"] <= 6)
    vacated = win(onset) - win(fore)
    assert vacated > -1e-6, (
        "foresight sent MORE through the contested strait than the "
        "surprised world, which sits at the ceiling")
    assert prebuild == pytest.approx(value + vacated, abs=0.01), (
        f"the pre-build ({prebuild:.4f}) no longer equals the unmet it "
        f"erased ({value:.4f}) plus the strait tonnage it replaced "
        f"({vacated:.4f}) — the tonne-for-tonne identity M36 measured "
        "has broken")
    if u(fore) > 1e-6:
        assert vacated < 1e-3, (
            "foresight still goes short yet left strait capacity unused")

    card = ROOT / "snapshots" / "foresight_scorecard.json"
    assert card.exists(), "snapshots/foresight_scorecard.json is missing"
    stored = json.loads(card.read_text(encoding="utf-8"))
    assert abs(stored["hormuz_2026"]["headline"]
               ["value_of_foresight_unmet_mt"] - value) < 0.05, (
        "the stored scorecard is stale — re-run "
        "`python tools/m36_foresight.py`")
    for k, r in stored["hormuz_2026"]["headline"][
            "release_identity_residual_by_a"].items():
        assert abs(r) < 1e-3, (
            f"the release stopped erasing exactly its own volume ({k})")
    s22 = stored["spr_2022"]
    # AMENDED AT M59, with the write-up the old assertion demanded.
    #
    # M36 measured 2022 as knowledge-insensitive TO THE DIGIT: the
    # embargo is a no-scarcity event, so knowing early gives the early
    # months nothing worth doing, and value_of_foresight_cost was
    # 0.0000 at every milestone since. At M59 it reads 0.0578, and the
    # probe (tools-side, DATA_NOTES M59) shows where it comes from.
    # Before M59 no overland lane was at its ceiling in any month and
    # the foresight and announced-at-onset plans were IDENTICAL, cell
    # for cell. After M59 thirty-three overland lane-months bind —
    # caspian__china in every month, canada__united_states in month 1
    # (a seasonal grain spike hitting its 98.65 Mt/yr ceiling) — and the
    # two plans differ in exactly THREE cells, all grain: Canada-US in
    # months 2 and 4, Russia-China in month 2, 2.97 Mt annualised moved
    # between two near-tied grain routes. The announcement date resolves
    # that near-tie differently, and 0.0578 on a 37,430 bill is what the
    # difference costs.
    #
    # THE SUBSTANCE OF M36 SURVIVES and is asserted below: unmet demand
    # is zero under both announcement calendars and the reserve draws
    # the identical volume on the identical schedule — a no-scarcity
    # event still gives foresight nothing to do WITH THE RESERVE. What
    # is new is that a binding rail ceiling puts a tiny price on grain
    # TIMING, which is a fact about the ceilings, not about the embargo.
    # RE-PINNED at M70 (0.0578 -> 0.0000, to the digit). The three grain
    # cells M59 found were near-ties resolved by the announcement date
    # on lanes at or near their ceilings; M70 narrowed russia__china from
    # 43.9 to 5.27 Mt/yr (grain 27.8 -> 4.9) and the near-tie is gone, so
    # the foresight and announced-at-onset plans coincide cell for cell
    # again and 2022 is knowledge-insensitive TO THE DIGIT, as M36 first
    # measured. The pin follows the measurement, with the reason here.
    # RE-PINNED at M93 (0.0000 -> 1.5318), traced before it was moved:
    # seven growers now hold silos with harvests to time, and the embargo
    # pushes Russian crude onto Caspian lanes that grain shares. Knowing
    # in January lets a few hundred thousand tonnes of canadian, argentine
    # and caspian grain sit differently. It is grain logistics, 0.004% of
    # the bill; the reserve and the unmet demand are still identical under
    # both calendars, which the loop below asserts.
    # RE-PINNED at M97 (1.5318 -> 0.3876), traced the same way: the two
    # plans still differ only in when grain moves and in under half a
    # million tonnes a month of Caspian, West African and Venezuelan crude
    # beside it. 0.001% of the bill.
    # RE-PINNED at M101 (0.3876 -> 0.0065). The reserve now empties in one
    # month under both calendars (it took two), and the two plans differ
    # by under a hundredth of a unit. Still zero to every digit that
    # matters; the reserve and unmet demand are identical, asserted below.
    # RE-PINNED at M105 (0.0065 -> 0.8539), traced first as asked: the two
    # plans differ in WHEN 7.1 Mt-moves of grain travel (Canada to the US
    # in month 1 or month 3, a few South African and Ukrainian silo
    # months) and in 1.18 Mt of crude that India's strategic tank takes a
    # month early. 0.0015% of the bill; nobody short under either calendar
    # and the reserve identical, asserted below. Freight by cargo made
    # grain timing dearer, which is all this is.
    assert abs(s22["value_of_foresight_cost"] - 0.8539) < 5e-2, (
        f"2022's value of foresight is {s22['value_of_foresight_cost']:.4f} "
        "where M105 measured 0.8539 (0.0065 at M101, 0.3876 at M97, 1.5318 "
        "at M93, 0.0000 at M70, 0.0578 at M59, 0.0000 at M36). Read which flows and silos differ "
        "between the two calendars before touching this pin.")
    for key in ("unmet_mt", "spr_drawn_mt", "peak_draw_month"):
        assert s22["foresight"][key] == pytest.approx(
            s22["announced_3_sourced"][key], abs=1e-6), (
            f"2022 {key} differs between foresight and the sourced "
            "announcement — the RESERVE has become knowledge-sensitive, "
            "which is the M36 finding actually breaking, not a grain "
            "re-sort")
    assert not stored["sensitivity"]["sign_flips"]


# ===================================================================== #
#  M39 — THE HEDGE: solve_hedged, its reductions, its theorems.
#  Probed at M38 (tools/m38_probe.py) before any of this existed.
# ===================================================================== #

def test_a_single_certain_future_is_the_ordinary_solve():
    """THE REDUCTION (M39): one branch at probability 1 IS certainty,
    and solve_hedged delegates to the ordinary solve literally (the M35
    a=1 pattern — a block-assembled matrix cannot be column-identical
    to the monolith, so the reduction IS the delegation). Both flavours:
    the null future is solve(world); a certain scenario is
    solve(apply(world, scenario)). Bit for bit."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    base = solver.solve(world)
    h = shock.solve_hedged(world, [{"probability": 1.0,
                                    "scenario": None}], 3)
    assert h.total_cost == base.total_cost
    assert h.flows == base.flows
    assert h.prices == base.prices
    scn = _hormuz_scn()
    fore = solver.solve(shock.apply(world, scn))
    hs = shock.solve_hedged(world, [{"probability": 1.0,
                                     "scenario": scn}], 3)
    assert hs.total_cost == fore.total_cost
    assert hs.flows == fore.flows


def test_knowing_beats_hedging_beats_not_hedging():
    """THE TWO PREMIUM INEQUALITIES (M39), armed on the shipped backtest
    scenario at p = 0.05: the probability-weighted foresight mix bounds
    the hedge from below (information has value), and the fearless
    plan's expected realized cost bounds it from above (the hedge is
    optimal among committed plans, and fearlessness is one of them —
    its event cell is exactly solve_surprise, which is the Phase 7
    cross-check riding along for free). Feasibility theorems, not
    measurements; a violation is an assembly bug, full stop."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    p = 0.05
    base = solver.solve(world)
    fore = solver.solve(shock.apply(world, scn))
    surp = shock.solve_surprise(world, scn, 3)
    h = shock.solve_hedged(world, [
        {"probability": 1 - p, "scenario": None},
        {"probability": p, "scenario": scn}], 3)
    know = (1 - p) * base.total_cost + p * fore.total_cost
    fearless = (1 - p) * base.total_cost + p * surp.total_cost
    assert know - 1e-6 <= h.total_cost <= fearless + 1e-6, (
        f"E[hedge] {h.total_cost:.2f} escaped "
        f"[{know:.2f}, {fearless:.2f}]")
    # the expected cost decomposes into the branches' realized costs
    mix = sum(b["probability"] * b["realized_cost"] for b in h.branches)
    assert mix == pytest.approx(h.total_cost, abs=1e-4)
    # and period_costs stays the bill's decomposition, now in expectation
    assert sum(h.period_costs) == pytest.approx(h.total_cost, abs=1e-4)


def test_the_hedge_rejects_what_it_cannot_mean():
    """Probabilities must be strictly positive and sum to 1 (rejected,
    never renormalised — the M30 rule); a branch whose physics starts
    before the branch month would rewrite the shared past; branch
    months below 3 would sever the store link through the M23
    single-period rule; and the signature stays a question, not world
    state."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    two = [{"probability": 0.6, "scenario": None},
           {"probability": 0.5, "scenario": scn}]
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_hedged(world, two, 3)
    assert "sum" in str(e.value)
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_hedged(world, [
            {"probability": 1.0, "scenario": None},
            {"probability": 0.0, "scenario": scn}], 3)
    assert "cannot happen" in str(e.value)
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_hedged(world, [
            {"probability": 0.5, "scenario": None},
            {"probability": 0.5, "scenario": scn}], 5)
    assert "before the branch month" in str(e.value)
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_hedged(world, [
            {"probability": 0.5, "scenario": None},
            {"probability": 0.5, "scenario": scn}], 2)
    assert "single-period" in str(e.value) or "M23" in str(e.value)
    # AMENDED AT M73, deliberately, per the Phase 16 kickoff (decision
    # 1): the hedge gains `risk=None` — the planner's risk preference,
    # a parameter of the QUESTION like the announcement (M34), the fear
    # (M38) and the belief (M66); its default keeps every existing
    # caller bit-exact (tools/m73_reduction.py proves it). The signature
    # stays pinned so a FIFTH parameter is a conversation, not a commit.
    assert set(inspect.signature(shock.solve_hedged).parameters) == \
        {"world", "branches", "branch_month", "risk"}
    assert inspect.signature(shock.solve_hedged).parameters["risk"].default is None
    assert set(inspect.signature(solver.solve).parameters) == {"world"}
    assert len(shock.VALID_OPS) == 8


def test_the_hedged_solution_carries_expected_shapes_and_branch_detail():
    """The locked shapes hold EXPECTED values on a hedged Solution —
    stated, and pinned here: annual flows are the expected annual
    flows, every branch's conditional Solution rides in branch_detail
    beside them (detail added, never substituted), and the branch
    metadata prices the 2x2's realized cells."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    p = 0.2
    h = shock.solve_hedged(world, [
        {"probability": 1 - p, "scenario": None},
        {"probability": p, "scenario": scn}], 3)
    assert h.branches and len(h.branches) == 2
    assert set(h.branch_detail) == {b["name"] for b in h.branches}
    # expected unmet == p-weighted branch unmet (head is shortage-free,
    # the periodic-baseline invariant again)
    exp_unmet = sum(s["volume"] for s in h.shortages)
    mix_unmet = sum(b["probability"] * b["unmet_mt"] for b in h.branches)
    assert exp_unmet == pytest.approx(mix_unmet, abs=1e-6)
    # a branch's detail is a full Solution with its own consistent bill
    for b in h.branches:
        det = h.branch_detail[b["name"]]
        assert det.periods == solver.periods_of(world) - 2


def test_the_implied_fear_extraction_direction_holds():
    """THE SEVENTH BACKTEST (M40): the probability behind the winter
    tanks. Guards the earned parts, states the unearned.

    WHAT EMERGED, and is asserted here:

      * THE JAPAN-TARGET EXTRACTION FAILS IDENTIFIABLY, AND THE FAILURE
        IS THE FINDING: no disruption probability prices japan's OWN
        tanks (flat at zero through p = 0.2), because even FULL
        FORESIGHT of the event drains japan by February, parks the
        pre-build in other nations' spare tanks, and eats japan's ~3 Mt
        unmet. No p can close what p = 1 leaves open, never tuned.
        (M40 EXPLAINED this by "a WORLD planner insures COLLECTIVELY at
        the cheapest tank; reality's stocks are NATIONAL". WITHDRAWN AT
        M61: pinning japan to the observed level costs EXACTLY 0.0, so
        the planner is indifferent and M3.5's tie-break is what picks —
        see test_the_location_of_the_precaution_is_indeterminate, which
        is the armed guard on that retraction. The observation this
        test asserts is untouched; only its cause is gone,)
      * THE FEAR PRICES THE WORLD'S TANKS: the world LNG seam stock
        rises from ~0.3 Mt at p = 0.05 to ~12.5 at p = 0.2, and over
        that leg each stored tonne erases one event-branch unmet tonne
        (M26's identity on the fear axis),
      * THE IMPLIED FEAR IS A TIGHT INTERVAL near p = 0.10 — bracketed
        here, its exact value deliberately unpinned (event-conditional,
        model-conditional, moves with carry BY DESIGN),
      * THE HEDGE AT THE IMPLIED P IS DEEP IN THE MONEY: break-even p
        well below the implied p. This is a THEOREM, not a measurement:
        the fearless plan is feasible for the hedged programme (its
        event cell is exactly solve_surprise), so E[hedge] <= E[fear-
        less] forces break_even <= p at every p where the target holds,
      * SENSITIVITY HAS THE RIGHT SHAPE: the implied p RISES with the
        rent on the tank (carry +/-20% moves it to ~0.127 / ~0.079 —
        fear must pay the carry) and does NOT move with the window
        length (+/-1 month: identical to the digit — the seam decision
        prices the event's ONSET, and the pre-build saturates on
        logistics before duration matters).

    WHAT THIS DELIBERATELY DOES NOT PIN: the implied midpoint itself,
    the insurance magnitudes (freight-mixed, data-sensitive), and the
    rolling-fear gap (the null branch dumps after the reveal; reality
    rolls its fear forward — rolling-horizon territory, out of scope).
    See DATA_NOTES.md M40 and snapshots/fear_scorecard.json."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()

    def seam(sol, commodity=None, node=None):
        return sum(r["closing"] for r in sol.stock_levels
                   if r["month"] == 2
                   and (commodity is None or r["commodity"] == commodity)
                   and (node is None or r["node"] == node))

    lo = shock.solve_hedged(world, [
        {"probability": 0.95, "scenario": None},
        {"probability": 0.05, "scenario": scn}], 3)
    hi = shock.solve_hedged(world, [
        {"probability": 0.8, "scenario": None},
        {"probability": 0.2, "scenario": scn}], 3)
    # M105: SCORED BY THE CAP, NOT THE LEVEL (M84's rule, which this test
    # had not been given). It asserted japan's tank held under 0.5 Mt in
    # both hedges; on the freight-by-cargo world the p = 0.2 hedge leaves
    # 0.755 Mt there, and capping the tank at zero costs -7e-11. A tie
    # re-broken, not an address chosen. The cap is M72's own instrument.
    sys.path.insert(0, str(ROOT / "tools"))
    import m72_probe as m72
    japan = {("japan", "lng", "terminal_tanks"): 0.0}
    for p in (0.05, 0.2):
        asm = m72.assemble(world, [None, scn], [1 - p, p], 3)
        free = m72.solve_real(asm, [1 - p, p], 0.0, None)
        capped = m72.solve_real(asm, [1 - p, p], 0.0, None, caps=japan)
        penalty = capped["objective"] - free["objective"]
        assert abs(penalty) < 1e-6 * free["objective"], (
            f"capping japan's own tanks at the seam costs {penalty:.4f} "
            f"at p = {p}: the address has become CHOSEN. That puts M61's "
            "retirement on trial; re-run tools/m40_fear.py and read it, "
            "do not re-pin")
    gain = seam(hi, "lng") - seam(lo, "lng")
    # RE-PINNED AT M57 (5.0 -> 4.0). The channel is intact — the gain is
    # 4.87 Mt — but the curve moved along the p axis: M56's double-count
    # fix raised the implied fear from 0.10229 to 0.17437, because a
    # world with a fifth less European crude demand needs a bigger fright
    # to justify holding the same LNG. The p window sampled here (0.05 to
    # 0.20) therefore now straddles the implied point instead of sitting
    # above it, and captures slightly less of the staircase. What this
    # assertion guards is that the pre-build channel still RESPONDS to
    # fear at all, which it plainly does.
    # RE-READ AT M86.5 (4.0 -> 3.0): the gain is 3.96 Mt. The whole
    # staircase is shorter on the netted ledger - foresight's own LNG
    # pre-build fell from 14.46 to 11.62 Mt, because demand is net of
    # purchases from omitted exporters - so the same p window climbs
    # fewer steps. The guard is still "the channel responds to fear".
    assert gain > 3.0, (
        f"the fear stopped pricing the world's tanks (LNG seam gain "
        f"{gain:.2f} Mt from p=0.05 to p=0.2) — the hedge's "
        "pre-build channel broke")
    # CORRECTED AT M57, and this is a test bug fixed rather than a band
    # moved. M40's identity is ALL-COMMODITY on both sides — its own
    # words: "the all-commodity seam gain tonne for tonne, splitting
    # into LNG 12.537 + crude 26.682" — but this assertion compared the
    # LNG-ONLY seam gain against the all-commodity unmet erased. That
    # matched only while crude contributed nothing across this p window.
    # After M56's double-count fix crude contributes 10.53 of the 15.40,
    # and the mismatched pairing failed while the identity itself was
    # exact. Measured now: all-commodity seam gain 15.4024 against
    # 15.4024 erased, residual 6.0e-14.
    erased = lo.branches[1]["unmet_mt"] - hi.branches[1]["unmet_mt"]
    all_gain = seam(hi) - seam(lo)
    assert all_gain == pytest.approx(erased, abs=0.1), (
        f"a seam tonne no longer erases an unmet tonne ({all_gain:.3f} "
        f"stored vs {erased:.3f} erased) — M26's identity broke on "
        "the fear axis")
    assert gain > 0.0 and gain <= all_gain + 1e-9, (
        "the LNG share of the seam gain is not a share of it")

    fore = solver.solve(shock.apply(world, scn))
    # M86.5 (0.05 -> 0.5, the hedged assertion's own threshold above):
    # foresight leaves 0.088 Mt in japan's 8.4 Mt of tankage. M84's rule
    # applies - a level read off a tie is not a finding - and japan's
    # tank IS a tie inside a 3.79 Mt free region
    # (snapshots/location_trial.json), so a few hundredths of a Mt is
    # the tie-break's choice. The diagnosis is "drained", and it is.
    assert seam(fore, "lng", "japan") < 0.5, (
        "foresight now HOLDS japan's tanks through February — the "
        "M40 diagnosis (no p can close what p=1 leaves open) no "
        "longer stands; the japan extraction may now succeed")
    jp_unmet = sum(s["volume"] for s in fore.shortages
                   if s["node"] == "japan" and s["commodity"] == "lng")
    # RE-PINNED at M53 (was > 2.0 against a measured 3.05): korea's
    # 9-day gas mandate redistributes LNG flows and japan's foresight
    # unmet fell to 1.98. The DIAGNOSIS is untouched — japan still goes
    # materially short while its own tanks sit at zero (the seam check
    # above), which is what "no p can close what p=1 leaves open"
    # rests on. The band moves with the measured world; the identity
    # does not.
    #
    # AMENDED AT M57, and the amendment must be read carefully because
    # HALF of M40's finding survives and half became untestable HERE.
    #
    # SURVIVES, and is still asserted above: japan's own LNG tanks hold
    # 0.0000 at the seam while the world holds 12.5366 — in china
    # (8.60), india (1.61), south_korea (1.13), europe_med (0.83),
    # brazil (0.37). That is M40's OBSERVATION and it is untouched.
    #
    # ITS EXPLANATION IS NOT. M40 read the split above as a world
    # planner insuring COLLECTIVELY at whichever tank is cheapest, and
    # M61 withdrew that: M60 measured every one of those nations at a
    # pin penalty of 0.0e+00, so the split is M3.5's squared-index
    # tie-break and not a preference. The tonnes are real; the reason
    # given for WHERE they sit was not.
    #
    # BECAME UNTESTABLE IN THIS SCENARIO: japan no longer goes short at
    # all (1.98 -> 0.0000). M56's double-count fix took a fifth of
    # European crude demand out, crude vacated Hormuz, LNG took the
    # freed berth space, and the shortage this scenario used to produce
    # closed completely. "No p can close what p=1 leaves open" needs
    # something left open, and nothing is. The claim is not refuted —
    # it is simply not on trial here any more, and a scenario that puts
    # it back on trial is Phase 13's to build.
    assert jp_unmet == pytest.approx(0.0, abs=1e-3), (
        f"japan is short {jp_unmet:,.4f} Mt of LNG under foresight, "
        "where M57 measured zero. A shortage REAPPEARING means the "
        "strait competition moved back and M40's diagnosis is on trial "
        "again — read it, do not re-pin it.")

    card = ROOT / "snapshots" / "fear_scorecard.json"
    assert card.exists(), "snapshots/fear_scorecard.json is missing"
    stored = json.loads(card.read_text(encoding="utf-8"))
    p_lo, p_hi = stored["implied_p_interval"]
    assert 0.05 < p_lo <= p_hi < 0.2 and p_hi - p_lo < 0.02, (
        "the implied fear left its bracket — re-run "
        "`python tools/m40_fear.py` and re-read the write-up")
    rows = stored["curve_p_to_seam"]["rows"]
    cols = stored["curve_p_to_seam"]["columns"]
    jp_col = cols.index("japan_lng_seam_mt")
    # RESTATED AT M93. This asserted japan's column under 0.5 Mt, which
    # reads a level off a TIE (M61, and M84 fixed the same thing in the
    # risk scorecard). The p = 0.3 row now leaves 1.2068 Mt there. What is
    # claimed is that the address is not chosen, so that is what is
    # measured: at the row where japan holds most, emptying its tank must
    # cost nothing.
    most = max(rows, key=lambda r: r[jp_col])
    if most[jp_col] > 1e-6:
        sys.path.insert(0, str(ROOT / "tools"))
        import m72_probe
        import m85_probe
        probs = [1 - most[0], most[0]]
        asm = m72_probe.assemble(world, [None, scn], probs, 3)
        free = m85_probe.hedge_cell(asm, probs)
        capped = m85_probe.hedge_cell(asm, probs, cap=0.0)
        cost = capped["objective"] - free["objective"]
        assert abs(cost) < 1e-6 * free["objective"], (
            f"emptying japan's tank costs {cost:.4f} at fear {most[0]}: the "
            "address is CHOSEN there and the M61 retraction is on trial. "
            "Read it, do not re-pin it.")
    lng_col = cols.index("world_lng_seam_mt")
    live_02 = next(r[lng_col] for r in rows if r[0] == 0.2)
    assert abs(live_02 - seam(hi, "lng")) < 0.05, (
        "the stored scorecard is stale — re-run "
        "`python tools/m40_fear.py`")
    ident = stored["plateau_identity"]
    assert abs(ident["all_seam_gain_mt"] - ident["unmet_erased_mt"]) \
        < 0.05, ("the all-commodity seam gain stopped equalling the "
                 "unmet erased")
    table = stored["insurance_table"]
    assert table["premium_paid_in_quiet_years"] > 0
    assert table["loss_avoided_in_the_loud_one"] > 0
    assert table["break_even_p"] < p_lo, (
        "break-even crossed the implied p — the feasibility theorem "
        "(E[hedge] <= E[fearless]) says this cannot happen; an "
        "assembly bug, full stop")
    assert table["unmet_hedged_event_mt"] <= \
        table["unmet_fearless_event_mt"] + 1e-6
    sens = stored["sensitivity"]
    mid = lambda k: sum(sens[k]["implied_p_interval"]) / 2
    assert mid("lng_carry_+20%") > mid("lng_carry_-20%"), (
        "the implied p stopped rising with the rent on the tank")
    base_mid = (p_lo + p_hi) / 2
    # OVERTURNED AT M57, deliberately, and recorded as a finding rather
    # than silenced. M40 measured the implied fear as moving with the
    # rent on the tank near one-for-one and with the event's LENGTH not
    # at all, and read that as: the seam prices the event's ONSET,
    # because the pre-build saturates on two months' logistics long
    # before duration matters.
    #
    # That reading no longer holds. Measured at M57: base 0.17437,
    # window -1 month 0.23628, window +1 month 0.13169 — moves of +0.062
    # and -0.043 where M40 measured none. The DIRECTION is coherent (a
    # shorter event does less damage, so it takes more fear to justify
    # the same stock, and a longer one less), and the cause is M56's
    # double-count fix: with a fifth of European crude demand gone the
    # shortage this scenario used to produce closes, so what the seam is
    # insuring against is no longer a logistics-capped pre-build against
    # a gap, and duration re-enters the pricing.
    #
    # The carry sensitivity above is UNCHANGED in direction and still
    # asserted. Window-insensitivity is not: it is now pinned as the
    # measured sensitivity it is, so a return to insensitivity would
    # itself be a finding.
    #
    # RE-PINNED AT M70.5 (window -1: 0.23628 -> 0.19585; window +1:
    # 0.13169 -> 0.10396; base 0.17358 -> 0.15171), against the world the
    # human chose at M70's stop. This tripwire FIRED at M70 (base
    # 0.05945, window -1 0.06013): two sourced European LNG openings
    # written as FLOOR stores sat frozen at the seam and were counted as
    # precaution, so a third of the fear closed the target. Cycling them
    # (M70.5) returns the implied p most of the way (0.059 -> 0.152
    # against 0.174 before M70); the residual is M70's other data (the
    # sourced crude production block, +0.31 Mt net LNG demand). The
    # window DIRECTION below is unchanged, and still asserted.
    #
    # RE-PINNED AT M84 (window -1: 0.19585 -> 0.17974; window +1: 0.10396 ->
    # 0.09876; base 0.15171 -> 0.1311), after all eleven LNG exporters were
    # taken from GIIGNL 2026's exports table. Predicted before the run
    # (snapshots/pre_m84/EXPECTATIONS.md row 4: "falls, 0.10 to 0.15").
    # The window still matters in the same direction; DATA_NOTES M84.
    #
    # RE-PINNED AT M86.5 (window -1: 0.17974 -> 0.24859; window +1:
    # 0.09876 -> 0.13423; base 0.1311 -> 0.16362), on the netted LNG
    # ledger. Predicted before the run for the base (EXPECTATIONS_M86_5:
    # 0.08 to 0.20). The window still matters in the same direction,
    # and more steeply on the short side; DATA_NOTES M86.5.
    #
    # RE-PINNED AT M97 (window -1: 0.24859 -> 0.15903; window +1: 0.13423
    # -> 0.09827; base 0.16362 -> 0.09827), on the netted oil ledger. The
    # base fell just under its predicted range (0.10 to 0.20), so row 3 of
    # snapshots/pre_m97/EXPECTATIONS.md is scored wrong. AND ONE SIDE HAS
    # GONE FLAT: a month longer now leaves the implied fear where it was,
    # to the digit, while a month shorter still raises it. So the last
    # assertion below is "never harder", no longer "strictly easier".
    #
    # RE-PINNED AT M101 (window -1: 0.15903 -> 0.16470; base 0.09827 ->
    # 0.09944, inside its predicted 0.06 to 0.16). The longer window did
    # not move at all (0.09827), so it sits a hair BELOW the base again.
    #
    # RE-PINNED AT M105 (window -1: 0.16470 -> 0.07454; window +1: 0.09827
    # -> 0.07454; base 0.09944 -> 0.07454), on freight by cargo. BOTH
    # SIDES ARE FLAT NOW: a month shorter or longer leaves the implied
    # fear where it is, to the digit, which is what M40 first measured and
    # M57 overturned. DATA_NOTES M57 gave the cause of the overturning as
    # "no gap for the pre-build to be capped against"; whether that is
    # what came back is NOT measured here. The rent still moves it
    # (0.101 / 0.053 at carry +/-20%). The base FELL where row 3 of
    # snapshots/pre_m105/EXPECTATIONS.md said it would rise: scored wrong.
    for k, expected in (("window_-1_month", 0.07454),
                        ("window_+1_month", 0.07454)):
        assert abs(mid(k) - expected) < 5e-3, (
            f"the implied p under {k} moved to {mid(k):.5f}, where M105 "
            f"measured {expected:.5f}. M40's window-INsensitivity was "
            "overturned at M57; if it has come back, or moved again, "
            "read DATA_NOTES M57 before touching this pin.")
    assert mid("window_-1_month") >= base_mid - 5e-5 \
        and mid("window_+1_month") <= base_mid + 5e-5, (
        "the implied fear no longer falls as the feared event lengthens "
        "— a longer disruption must make the same stock easier to "
        "justify, not harder")


# ===================================================================== #
#  M47 — THE ROLL: solve_rolling, its reductions, its theorem.
#  Probed at M46 (tools/m46_probe.py) before any of this existed.
# ===================================================================== #

def test_a_fearless_roll_is_the_ordinary_solve():
    """THE FIRST REDUCTION (M47): hazard 0 with nothing to learn IS the
    baseline — time-consistency composed T times, since the tail of an
    optimal plan is optimal for the tail problem. Delegation, so it is
    bit-exact for free (the M35 a=1 and M39 S=1 pattern)."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    base = solver.solve(world)
    rolled = shock.solve_rolling(world, _hormuz_scn(), 0.0)
    assert rolled.total_cost == base.total_cost
    assert rolled.flows == base.flows
    assert rolled.prices == base.prices


def test_a_fearless_roll_with_a_truth_is_the_surprise():
    """THE SECOND REDUCTION (M47): hazard 0 with a truth learned at
    month a IS solve_surprise(world, truth, a), parameter for parameter
    — a fearless roll is the Phase 7 stitch. Measured exact at M46 on
    the toy before the engine had either."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    first = shock.first_physical_month(world, scn) or 2
    for a in (1, max(1, first - 1), first):
        surprise = shock.solve_surprise(world, scn, a)
        rolled = shock.solve_rolling(world, scn, 0.0, truth=scn,
                                     announced=a)
        assert rolled.total_cost == surprise.total_cost, (
            f"a fearless roll stopped being the surprise at a={a}")
        assert rolled.flows == surprise.flows


def test_a_renewing_fear_costs_something_and_holds_something():
    """THE FEASIBILITY THEOREM plus the phase's own fingerprint, on the
    real dataset.

    The theorem: a rolled plan is FEASIBLE for the full-information LP,
    so a rolled quiet year can never be cheaper than the foresight
    baseline. That direction is an argument, not a measurement, and a
    violation is an assembly bug rather than a finding.

    The fingerprint is the reason Phase 10 exists: a fear that RENEWS
    holds stock continuously, where M40's one-shot fear dumped
    everything the moment its branch resolved quiet. Measured on the
    months the fearless baseline leaves empty.

    NOT asserted here: that the quiet-year bill is monotone in the
    hazard. It is expected and was measured at M46, but no feasibility
    argument delivers it — each roll optimises a different objective and
    the realized cost is not that objective — so it is a
    STOP-and-report finding, never a pinned band (the Phase 10 spec
    says so in as many words)."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    base = solver.solve(world)
    rolled = shock.solve_rolling(world, _hormuz_scn(), 0.05)
    assert rolled.total_cost >= base.total_cost - 1e-6, (
        "a rolled quiet year came in CHEAPER than foresight — the "
        "rolled plan is feasible for the full-information LP, so this "
        "cannot happen; an assembly bug, full stop")

    def held(sol, commodity="lng"):
        by_month = {}
        for r in sol.stock_levels:
            if r["commodity"] == commodity:
                by_month[r["month"]] = (by_month.get(r["month"], 0.0)
                                        + r["closing"])
        return by_month

    fearless, feared = held(base), held(rolled)
    empty = [m for m, v in fearless.items() if v < 1e-6]
    if empty:
        assert any(feared.get(m, 0.0) > 1e-3 for m in empty), (
            "the renewing fear held NOTHING in a month the fearless "
            "baseline leaves empty — the hold-persistence signature "
            "(M46) has died, and with it the reason for this phase")


def test_the_roll_rejects_what_it_cannot_mean():
    """The plain-English refusals, and the signature pins for all four
    solve modes. `solve()` still takes exactly one argument (the M23
    test, alive since the clock), and `VALID_OPS` is still 8 — a fear
    is a parameter of the QUESTION, never new scenario vocabulary."""
    import inspect
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    for bad in (-0.1, 1.5):
        with pytest.raises(shock.ScenarioError):
            shock.solve_rolling(world, scn, bad)
    with pytest.raises(shock.ScenarioError):        # nothing to dread
        shock.solve_rolling(world, {"name": "empty", "modifications": []},
                            0.05)
    with pytest.raises(shock.ScenarioError):        # a discovery lag
        first = shock.first_physical_month(world, scn) or 1
        shock.solve_rolling(world, scn, 0.05, truth=scn,
                            announced=first + 1)
    assert set(inspect.signature(shock.solve_rolling).parameters) == \
        {"world", "feared", "hazard", "truth", "announced"}
    assert set(inspect.signature(solver.solve).parameters) == {"world"}
    assert len(shock.VALID_OPS) == 8


def test_a_block_keeps_its_store_columns_at_one_period():
    """THE M46 FINDING, pinned: the M23 no-store-columns rule is about
    standalone WORLDS, and a one-period BLOCK of a joint programme is a
    different object — a seam feeds it and a cycle store's year-end
    bound can land on it. `as_block` is that exception, and it must not
    leak into ordinary solves: a standalone one-period world still
    emits no store columns, which is what keeps the M23 reduction
    bit-exact."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    zero = {(n.id, c, st.label): 0.0 for n in world.nodes
            for c, held in (n.stores or {}).items() for st in held}
    last = shock._remaining_world(world, solver.periods_of(world), zero)
    assert solver.periods_of(last) == 1
    assert len(solver._build(last).stock_cols) == 0, (
        "a standalone one-period world grew store columns — the M23 "
        "rule and its bit-exact reduction have been broken")
    assert len(solver._build(last, as_block=True).stock_cols) > 0, (
        "a one-period BLOCK lost its store columns — the seam has "
        "nowhere to land and the joint LP goes infeasible (M46)")


def test_the_implied_hazard_extraction_direction_holds():
    """M48's earned parts, pinned against the stored scorecard so the
    findings cannot rot silently. Reads
    `snapshots/rolling_scorecard.json`; the extraction itself is ~30
    minutes of solving and does not belong in a test run.

    What is pinned, and only what M48 actually earned:
      * the implied hazard is BRACKETED (the extraction did not fail
        the way M40's japan-target extraction did)
      * the arithmetic explains it FIRST-ORDER — one month's cryo rent
        over the switchable tranche value, within 25%
      * the HOLD PERSISTS through every reading month, which is the
        whole reason the phase exists and the thing M40's one-shot fear
        could not do
      * the implied hazard moves with the RENT ON THE TANK and not with
        the event's depth or duration (M40's finding, on the rolling
        axis)
      * a store held flat by fear earns nothing in the forward curve

    NOT pinned: the quiet-year bill's monotonicity in the hazard (no
    feasibility argument delivers it — measured, and a fall is a
    STOP-and-report finding), and the raw bands, which are readings
    rather than theorems."""
    card = ROOT / "snapshots" / "rolling_scorecard.json"
    if not card.exists():
        pytest.skip("M48 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))

    lo, hi = stored["implied_hazard_interval"]
    assert lo is not None, (
        "the implied-hazard extraction stopped bracketing its target — "
        "report the failure and its cause, do not widen the grid")
    implied = (lo + hi) / 2
    assert 0.0 < implied < 1.0

    ratio = stored["implied_over_predicted"]
    assert 0.75 <= ratio <= 1.25, (
        f"the implied hazard stopped tracking its arithmetic "
        f"(ratio {ratio}) — one month's cryo rent over the switchable "
        "tranche value is what explains this number first-order, and "
        "if it no longer does, the write-up is wrong")

    r = stored["rescored"]
    assert r["held_through_all_reading_months"], (
        "the renewing fear stopped holding through the reading months — "
        "that IS the phase's finding, and M40's one-shot dump is what "
        "it was measured against")
    # AMENDED AT M58, and the cause is a milestone boundary rather than
    # a regression. M53 deliberately left the rolling scorecard on
    # Phase 10's UNMANDATED numbers ("it is Phase 10's record of the
    # unmandated world"), and the Phase 12 spec asked M58 to re-run it.
    # So this instrument is seeing korea's 9-day gas mandate for the
    # first time, and the fearless baseline is no longer EMPTY — it
    # holds exactly the legal minimum, 1.1281 Mt, in every reading
    # month. That is M54's "law is a floor, not a level" arriving in the
    # rolling instrument: without fear the world holds what statute
    # requires and not one tonne more.
    #
    # The phase's finding is untouched and is asserted below: renewing
    # fear holds 5.36 / 4.33 / 4.74 Mt against JODI's observed 4.69 /
    # 4.80 / 4.89, where the fearless world holds only the mandate.
    # M86.5: READ FROM THE DATASET, never carried as a literal (the
    # M62.5 rule). The mandate is nine days of korea's LNG demand, and
    # that demand is now net of what korea buys from exporters the
    # model omits, so the legal minimum moved 1.1281 -> 1.0973.
    mandate = next(s for s in _world_or_skip().node("south_korea")
                   .stores["lng"]).obligation_level
    for m, v in r["fearless_mt"].items():
        assert abs(v - mandate) < 1e-3, (
            f"the fearless baseline holds {v:,.4f} Mt in month {m}, where "
            f"the dataset's korea mandate is {mandate:.4f}. Empty "
            "would mean the mandate stopped reaching the LP; more would "
            "mean the fearless world started storing on its own.")
    for m, v in r["held_mt"].items():
        assert v > mandate + 1.0, (
            f"renewing fear holds {v:,.4f} Mt in month {m}, barely above "
            "the mandate — the dread has stopped doing work the law was "
            "not already doing, which is the phase's whole finding")
    for m, v in r["held_mt"].items():
        assert v > 1.0, f"month {m} holds nothing under the fear"

    sens = stored["sensitivity"]
    mid = lambda k: (sum(sens[k]) / 2) if sens[k][0] is not None else None
    assert mid("lng_carry_+20%") > implied > mid("lng_carry_-20%"), (
        "the implied hazard stopped rising with the rent on the tank")
    # READ AT M86.5: ONE of the four moved. throttle_+20% reads 0.114
    # against an implied 0.0596, and the other three stay inside 5e-3.
    # So the implied hazard is no longer insensitive to the event's
    # DEPTH in that one direction. It is the round's common cause seen
    # from this instrument: on the netted ledger the base event is
    # close to the edge of costing nothing, and the hazard that
    # justifies a fixed stock climbs steeply as the event nears that
    # edge. "The fear prices the onset and the rent" survives for
    # duration and for the other depth direction; it is recorded as
    # QUALIFIED, in BUILDLOG M86.5, not silently dropped.
    #
    # READ AT M97: gone again, as that explanation says it should be. On
    # the netted oil ledger the base event strands 55 Mt unforeseen, well
    # clear of the edge, and throttle_+20% reads 0.0626 against 0.0607. So
    # M48's finding holds without the qualification on this world.
    for k in ("throttle_+20%", "throttle_-20%",
              "window_+1_month", "window_-1_month"):
        assert abs(mid(k) - implied) < 5e-3, (
            f"the implied hazard became sensitive to the event's depth "
            f"or duration ({k}) — M40 measured that the fear prices the "
            "ONSET and the tank's rent, and that reading needs revisiting")

    fc = stored["forward_curve_on_plateaus"]
    assert abs(fc["price_step_median"]) < 1.0, (
        "a store held flat by fear started earning a forward-curve "
        "return — the convenience-yield reading (the whole carry IS "
        "the insurance) needs revisiting")
    assert stored["fear_in_prices"]["plateau_store_months_fearless"] == 0, (
        "the FEARLESS baseline grew fear-held plateaus, which is a "
        "contradiction in terms — the classifier is wrong")
    # M70.5: this fired, and the classifier WAS wrong — six store-months
    # of tanks flat AT CAPACITY (held by their walls, not by dread) were
    # being counted as fear. They are classified apart now, as
    # mandate-held months have been since M58, and the record says so.
    assert "capacity_held_store_months_fearless" in stored["fear_in_prices"], (
        "the rolling scorecard predates the M70.5 classifier — re-run "
        "tools/m48_rolling.py")


# ===================================================================== #
#  M52 — THE OBLIGATION: sourced reserve mandates as per-store data.
#  Probed at M51 (tools/m51_probe.py) before any of this existed.
# ===================================================================== #

def _obligated_toy(rule="cycle", level=15.0, periods=3):
    """The M51 toy through the ENGINE: a harvest world whose tank the
    fearless plan drains, with an obligation set directly on the store
    (the loader's computation is tested separately, from a file)."""
    world = _seasonal_toy(rule, periods=periods)
    st = world.node("C").stores["crude_oil"][0]
    st.obligation = {"kind": "days_of_cover", "days": 1.0,
                     "basis": "consumption", "src": "toy"}
    st.obligation_level = level
    return world


def test_an_absent_obligation_is_bit_exact():
    """THE CONTAINMENT PATTERN, fifth appearance (M17 tranches, M23 T=1,
    M24 collapse, M30 profiles, now obligations): a store with no
    obligation must produce the identical LP — the field defaults are
    the old model, and the snapshot suite pins the real dataset. Here:
    a zero-level obligation and no obligation are the same solve."""
    solver = _module_or_skip("engine.solver", "M2")
    plain = _seasonal_toy("cycle")
    zeroed = _obligated_toy("cycle", level=0.0)
    a, b = solver.solve(plain), solver.solve(zeroed)
    assert a.total_cost == b.total_cost
    assert a.flows == b.flows
    assert a.stock_levels == b.stock_levels


def test_an_obligation_floor_stops_a_cycle_store_draining():
    """THE MECHANISM THE PHASE RESTS ON (M51 section B, through the
    engine): an unobligated cycle store drains first-chance; a mandated
    one holds its floor in EVERY month. The obligation is the only
    difference between the two worlds."""
    solver = _module_or_skip("engine.solver", "M2")
    free = solver.solve(_seasonal_toy("cycle"))
    bound = solver.solve(_obligated_toy("cycle", level=15.0))
    free_min = min(r["closing"] for r in free.stock_levels)
    bound_min = min(r["closing"] for r in bound.stock_levels)
    assert free_min < 1e-6, "the toy stopped draining unaided"
    assert bound_min >= 15.0 - 1e-9, (
        "the mandate did not hold the tank — the phase's mechanism")
    assert bound.total_cost >= free.total_cost - 1e-9


def test_an_obligation_weaker_than_the_floor_changes_nothing():
    """Two reductions from the M51 probe, through the engine: on a
    FLOOR store (whose curated floor is its opening, 40), an obligation
    of 10 idles inside the max; an obligation exactly equal to the
    opening is likewise already the floor."""
    solver = _module_or_skip("engine.solver", "M2")
    plain = solver.solve(_seasonal_toy("floor"))
    for level in (10.0, 40.0):
        ob = solver.solve(_obligated_toy("floor", level=level))
        assert ob.total_cost == plain.total_cost, level
        assert ob.stock_levels == plain.stock_levels, level


def test_the_obligation_survives_every_store_construction_site():
    """THE PHASE'S NAMED SILENT BUG (the review's finding): four places
    construct a Store — the loader, apply(), _remaining_world and
    _head_world — and each must carry the mandate, or surprise, hedge
    and rolling solves silently measure an unobligated world while
    reporting an obligated one (M23's _evolve trap in its Phase 11
    costume). One assertion per site; the loader's is the file test
    below."""
    shock = _module_or_skip("engine.shock", "M3")
    world = _obligated_toy("cycle", level=15.0)

    def level_of(w):
        return w.node("C").stores["crude_oil"][0].obligation_level

    applied = shock.apply(world, {"name": "noop", "modifications": [
        {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
         "factor": 1.0}]})
    assert level_of(applied) == 15.0, "apply() dropped the mandate"
    assert applied.node("C").stores["crude_oil"][0].obligation, \
        "apply() dropped the obligation record"

    zero = {("C", "crude_oil", "silo"): 0.0}
    tail = shock._remaining_world(world, 2, zero)
    assert level_of(tail) == 15.0, "_remaining_world dropped the mandate"

    head = shock._head_world(world, 3)
    assert level_of(head) == 15.0, "_head_world dropped the mandate"
    # and the head's floor still binds even though its cycle closing
    # bound is disabled (year_opening=0.0)
    hst = head.node("C").stores["crude_oil"][0]
    assert hst.floor_in(0) == 15.0


def test_an_authorisation_releases_an_obligation_floor():
    """M51 section D through the engine: `authorize_drawdown` on a
    MANDATED cycle store is now legal (the M30 rejection's scope
    amendment — the mandate IS a floor, and a real release is a
    temporary suspension of it), lowers the floor from its `from` month
    only, and can only cheapen the world. On an UNMANDATED cycle store
    the M30 rejection stands verbatim in substance."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    world = _obligated_toy("cycle", level=15.0)
    scn = {"name": "release", "modifications": [
        {"op": "authorize_drawdown", "node": "C", "commodity": "crude_oil",
         "store": "silo", "volume": 10.0, "from": 2}]}
    released = shock.apply(world, scn)
    st = released.node("C").stores["crude_oil"][0]
    assert st.floor_in(0) == 15.0, "the release bit before its month"
    assert st.floor_in(1) == 5.0, "the release did not lower the mandate"
    a = solver.solve(world)
    b = solver.solve(released)
    assert b.total_cost <= a.total_cost + 1e-9, \
        "an authorisation is a relaxation and cannot cost"
    with pytest.raises(shock.ScenarioError):
        shock.plan(_seasonal_toy("cycle"), scn)   # unmandated: rejected
    assert len(shock.VALID_OPS) == 8


def test_the_loader_holds_obligations_to_the_same_standard():
    """An obligation is a sourced quantity like any other: unknown
    kinds and bases are rejected in plain English (so the M52.5 shape
    cannot arrive by accident), non-positive days are rejected, an
    unprovenanced mandate is rejected, and an obligation the tank
    cannot hold is REJECTED rather than shrunk (the M50
    feasibility-screen rule). The good one loads, computes its level
    from the node's annual figures, and a net exporter's obligation is
    vacuous by construction."""
    import copy
    world_mod = _module_or_skip("engine.world", "M1")
    base = {
        "schema_version": 1, "unit": "Mt", "periods": 3,
        "calendar_origin": "2026-01",
        "commodities": [{"id": "crude_oil", "unit": "Mt"}],
        "war_risk": {"rate_of_hull_value": 0.01,
                     "premium_per_tonne": {"crude_oil": 1.0},
                     "hull_value_usd": {"crude_oil": 100.0},
                     "cargo_per_transit_t": {"crude_oil": 1.0}},
        "nodes": [
            {"id": "A", "production": {"crude_oil": 100.0},
             "consumption": {"crude_oil": 0.0}},
            {"id": "C", "production": {"crude_oil": 20.0},
             "consumption": {"crude_oil": 93.0},
             "stores": {"crude_oil": [
                 {"label": "tank", "capacity": 40.0, "initial": 10.0,
                  "carry_cost": 6.0, "loss_rate": 0.0, "src": "toy",
                  "obligation": {"kind": "days_of_cover", "days": 90,
                                 "basis": "net_imports", "src": "toy"}}
             ]}},
        ],
        "edges": [{"id": "AC", "from": "A", "to": "C", "cost": 5.0,
                   "capacity": None, "chokepoints": [],
                   "commodities": ["crude_oil"], "mode": "sea",
                   "distance_km": 5000}],
        "chokepoints": [],
    }
    tmpdir = ROOT / ".pytest_tmp"
    tmpdir.mkdir(exist_ok=True)
    path = tmpdir / "m52_obligation.json"

    def write(mutate):
        raw = copy.deepcopy(base)
        mutate(raw)
        path.write_text(json.dumps(raw), encoding="utf-8")
        return path

    def ob(r):
        return r["nodes"][1]["stores"]["crude_oil"][0]["obligation"]

    # the good one: level = (93 - 20) x 90 / 365, computed by the loader
    world = world_mod.load(write(lambda r: None))
    st = world.node("C").stores["crude_oil"][0]
    assert st.obligation_level == pytest.approx(73.0 * 90 / 365.0)
    assert st.obligation["src"] == "toy"

    # a net exporter's obligation is vacuous by construction
    def exporter(r):
        r["nodes"][1]["production"]["crude_oil"] = 200.0
    world = world_mod.load(write(exporter))
    assert world.node("C").stores["crude_oil"][0].obligation_level == 0.0

    # M97: a law may count fuel used at home instead of the node's demand;
    # 90 days of (60 - 20), not of (93 - 20)
    world = world_mod.load(write(lambda r: ob(r).update(
        home_use={"value": 60.0, "src": "toy"})))
    assert world.node("C").stores["crude_oil"][0].obligation_level == \
        pytest.approx(40.0 * 90 / 365.0)

    cases = [
        (lambda r: ob(r).update(home_use={"value": 60.0}), "home_use"),
        (lambda r: ob(r).update(home_use={"value": 0, "src": "toy"}),
         "home_use"),
        (lambda r: ob(r).update(home_use=60.0), "home_use"),
        (lambda r: ob(r).update(kind="fill_fraction"), "shape"),
        (lambda r: ob(r).update(basis="sales"), "basis"),
        (lambda r: ob(r).update(days=0), "days"),
        (lambda r: ob(r).update(days=-3), "days"),
        (lambda r: ob(r).pop("src"), "src"),
        # 90 days of consumption = 22.9 > capacity 40? no: use 200 days
        (lambda r: ob(r).update(days=300), "cannot hold"),
    ]
    for mutate, _why in cases:
        with pytest.raises(world_mod.WorldIntegrityError):
            world_mod.load(write(mutate))


def test_the_dataset_carries_exactly_the_sourced_obligations():
    """M53 (retiring M52's tripwire deliberately, as it demanded): the
    dataset carries EXACTLY the three obligations the M50 hunt sourced
    — japan crude 90d of imports (statutory, meti_aperc_2025), korea
    crude 40d of sales (korea_papsa_40d, the refiners-vs-strategic
    caveat on its face), korea gas 9d of demand (argus_kogas_2021, the
    M54 retrial's subject) — with the loader-computed levels the M50
    feasibility screen predicted, and NOTHING else. A fourth obligation
    appearing without an M50-grade sourcing memo is a data bug, not
    diligence."""
    world = _world_or_skip()
    found = {}
    for n in world.nodes:
        for comm, held in (n.stores or {}).items():
            for st in held:
                if getattr(st, "obligation", None) is not None:
                    found[(n.id, comm, st.label)] = st
    assert set(found) == {
        ("japan", "crude_oil", "strategic"),
        ("south_korea", "crude_oil", "strategic"),
        ("south_korea", "lng", "terminal_tanks"),
        ("europe_nw", "crude_oil", "emergency"),
        ("europe_med", "crude_oil", "emergency"),
    }, f"the obligation set drifted: {sorted(found)}"
    # M57 added the two EU rows, with an M50-grade memo behind them
    # (DATA_NOTES M56): Directive 2009/119 Art. 3(1) quoted verbatim,
    # landing on the EMERGENCY layer that Eurostat publishes and the
    # Directive actually governs. The commercial layer beside it carries
    # NO obligation, and that is asserted below rather than assumed.
    jp = found[("japan", "crude_oil", "strategic")]
    assert jp.obligation["days"] == 90
    assert jp.obligation["basis"] == "net_imports"
    assert jp.obligation_level == pytest.approx(28.60, abs=0.05)
    assert jp.obligation_level < jp.initial, (
        "japan's mandate should sit BELOW its curated floor — idle in "
        "the baseline (M51 reduction ii), teeth only under releases")
    kc = found[("south_korea", "crude_oil", "strategic")]
    assert kc.obligation["days"] == 40
    assert kc.obligation["basis"] == "consumption"
    assert kc.obligation_level < kc.initial
    kg = found[("south_korea", "lng", "terminal_tanks")]
    assert kg.boundary == "cycle"
    assert kg.obligation["days"] == 9
    # M86.5: 1.128 -> 1.097. Nine days of a demand that is now NET of
    # korea's purchases from exporters the model omits (44.5, was 48.7).
    # A stated limit, see DATA_NOTES.md M86.5: every days-of-cover
    # figure scales with the netted demand, not the nation's whole use.
    assert kg.obligation_level == pytest.approx(1.097, abs=0.01)
    assert kg.floor_in(0) == kg.obligation_level, (
        "the mandate is korea's gas floor — the phase's one LP-visible "
        "obligation")
    # --- M57: the two EU obligations ---------------------------------
    # RE-PINNED at M70: europe_med 37.154 -> 38.450. The obligation is 90
    # days of NET IMPORTS, and M70 replaced europe_med's recalled crude
    # production (9.96 Mt) with the sourced 4.71 (EIA IES: Italy, Croatia,
    # Greece), so net imports rose by 5.25 Mt and 90/365 of that is
    # +1.296 — the arithmetic, not a drift. Still met by the 44.76 opening.
    # M97: 52.048 -> 57.240 and 38.450 -> 37.408. The base is still fuel used
    # at home; what moved is home OUTPUT, now read from the EIA: 8.8 Mt at
    # europe_nw where a residual of 29.9 stood, 8.9 at europe_med.
    for nid, level in (("europe_nw", 57.240), ("europe_med", 37.408)):
        eu = found[(nid, "crude_oil", "emergency")]
        assert eu.obligation["days"] == 90
        assert eu.obligation["basis"] == "net_imports", (
            f"{nid} carries the wrong leg of Art. 3(1); "
            "test_the_carried_leg_is_the_greater says which is right")
        assert eu.obligation["src"] == "eurlex_2009_119"
        assert eu.obligation_level == pytest.approx(level, abs=0.05)
    # and the commercial layer beside it is UNOBLIGATED, by design: the
    # Directive governs emergency stock, not industry's own working
    # inventory. A commercial store growing an obligation is a curation
    # bug.
    for nid in ("europe_nw", "europe_med"):
        node = next(n for n in world.nodes if n.id == nid)
        comm = [s for s in node.stores["crude_oil"] if s.label == "commercial"]
        assert len(comm) == 1, f"{nid} lost its commercial layer"
        assert comm[0].obligation is None, (
            f"{nid}'s COMMERCIAL store grew an obligation; the Directive "
            "governs the emergency layer only")

    # M97: a crude stock law counts fuel used at home, never refinery intake
    for key, st in found.items():
        assert ("home_use" in st.obligation) == (key[1] == "crude_oil"), key

    # the sourced capacity that rode along: ISPRL's built size
    ind = [s for n in world.nodes if n.id == "india"
           for s in (n.stores or {}).get("crude_oil", [])][0]
    assert ind.capacity == pytest.approx(5.33, abs=1e-6)


def test_every_carried_obligation_is_met_by_its_opening():
    """M57's compliance rule, and it guards a SILENT FAILURE OF TWO KINDS.

    Every obligation this dataset carries computes to a level at or below
    its store's opening. That is not a coincidence to be admired, it is
    the curation rule: reality's reserve holders comply with their own
    laws, so a modelled mandate above a modelled opening means the level
    or the basis is wrong — not that the country is a lawbreaker.

    What it prevents:

    * at a store WITH headroom, an obligation above the opening is a
      forced month-1 build, which breaks the periodic baseline;
    * at a `capacity == opening` store — which is every store here bar
      the SPR, the US silo and the LNG tanks — it is an INFEASIBLE LP,
      because the floor would sit above the ceiling. That is M26's
      arithmetic, and it is why M26's zero-storage twin REMOVES stores
      rather than zeroing their capacity.

    The Europe rows are what made the rule necessary: M50 computed a
    2009/119 obligation of 67.7 Mt against 12.1 of modelled tankage and
    read the cause as curatorial. It was half that and half a demand bug
    (M56's double count). This is the check that would have caught
    either one on the way in.
    """
    world = _world_or_skip()
    for n in world.nodes:
        for comm, held in (n.stores or {}).items():
            for st in held:
                if getattr(st, "obligation", None) is None:
                    continue
                assert st.obligation_level <= st.initial + 1e-9, (
                    f"{n.id}/{comm}/{st.label} opens at {st.initial:,.3f} Mt "
                    f"but its law needs {st.obligation_level:,.3f} — either "
                    "the mapping or the basis is wrong. See DATA_NOTES M56; "
                    "never soften the mandate to fit the tank.")
                assert st.obligation_level <= st.capacity + 1e-9, (
                    f"{n.id}/{comm}/{st.label} is mandated above its own "
                    f"capacity ({st.obligation_level:,.3f} > "
                    f"{st.capacity:,.3f}): the floor would sit above the "
                    "ceiling and the LP is infeasible, not merely wrong")


def test_the_carried_leg_is_the_greater():
    """Directive 2009/119 Art. 3(1) says "whichever of the two quantities
    is greater", and this dataset carries ONE basis per obligation — so
    the greater leg is chosen at curation time, and this is what stops
    that choice going stale.

    Measured on this dataset, net imports win at both EU nodes (57.24 vs
    40.27 at europe_nw, 37.41 vs 26.85 at europe_med). The margin is not
    large, and European crude demand has now moved twice — at M1 and
    again at M57 — so a third move could flip a leg while the note still
    claimed the first. The model would then be enforcing the wrong half
    of a real law with nothing to say so.

    Only rows citing the Directive are checked; japan and korea sit
    under different instruments with their own single bases.
    """
    world = _world_or_skip()
    checked = 0
    for n in world.nodes:
        for comm, held in (n.stores or {}).items():
            for st in held:
                ob = getattr(st, "obligation", None)
                if not ob or ob.get("src") != "eurlex_2009_119":
                    continue
                checked += 1
                # M97: the Directive counts fuel used at home, which since
                # M97 is not the node's demand (refineries also export)
                cons = ob["home_use"]["value"]
                prod = n.production.get(comm, 0.0)
                by_imports = max(0.0, cons - prod) * 90 / 365
                by_consumption = cons * 61 / 365
                greater = ("net_imports" if by_imports >= by_consumption
                           else "consumption")
                assert ob["basis"] == greater, (
                    f"{n.id}/{comm}: the dataset carries the "
                    f"{ob['basis']!r} leg but {greater!r} is now the greater "
                    f"({by_imports:,.2f} vs {by_consumption:,.2f} Mt). "
                    "Art. 3(1) says the greater of the two — recurate the "
                    "obligation, do not re-word the note.")
    assert checked == 2, (
        f"expected the two EU rows to cite the Directive, found {checked}")



def test_the_mandated_baseline_still_feeds_itself_and_holds_the_floor():
    """The M53 invariant sweep's heart: with the obligations in the
    data, the undisturbed baseline must STILL feed itself and nothing
    may saturate (the standing rules), and korea's gas tank — the one
    store whose mandate is LP-visible — must sit AT or above its legal
    floor in every month. The measured shape (the retrial's preview):
    the cost-minimiser holds the legal MINIMUM, 1.128 flat, where the
    unmandated model drained to zero — law explains the floor, and
    whatever reality holds above it needs a different explanation
    (Phase 10 priced one)."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    sol = solver.solve(world)
    assert sum(x["volume"] for x in sol.shortages) < 1e-6, (
        "the mandated baseline goes short — the M9.5 rule: reconcile "
        "the data, never soften the obligation")
    assert max(u["utilization"] for u in sol.utilizations
               if u["chokepoint"] in _straits(world)) < 1.0 - 1e-9
    kg = [s for n in world.nodes if n.id == "south_korea"
          for s in (n.stores or {}).get("lng", [])][0]
    floor = kg.obligation_level
    for r in sol.stock_levels:
        if r["node"] == "south_korea" and r["commodity"] == "lng":
            assert r["closing"] >= floor - 1e-6, (
                f"month {r['month']} sits below the mandated floor")


def test_the_national_backtest_direction_holds():
    """M54's earned parts, pinned against the stored scorecard
    (`snapshots/national_scorecard.json`; the extraction is minutes of
    solving and does not belong in a test run).

    What is pinned:
      * the retrial's verdict — the mandated floor HELD in every month,
        and the model sat AT it in every non-December month: law is a
        floor, not a level
      * the control — the mandate's footprint is LOCAL (no determinate
        price moved away from korea) and japan's idle mandate changed
        nothing
      * the shadow-price referee — d(bill)/d(level) equals the SUM of
        the attributed mandate duals (the M51 attribution rule, proven
        by perturbation on the real dataset)
      * the deep-empty months price at the FULL monthly cryo rent
        (M48's convenience-yield reading, from a second instrument)
      * the rider — the implied hazard on the mandated world sits BELOW
        Phase 10's unmandated 0.05932 (the law absorbs dread, however
        little) and the rent still moves it while the mandate's own
        size barely does

    NOT pinned: the raw hazard bands (readings, not theorems), and the
    quantitative split of korea's observed level into law/fear — the
    scorecard states it as a reading with its circularity notes."""
    card = ROOT / "snapshots" / "national_scorecard.json"
    if not card.exists():
        pytest.skip("M54 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))

    r = stored["retrial"]
    assert r["floor_held_all_months"], (
        "the mandated floor broke — the mechanism died in the data")
    assert r["months_at_floor_exactly"] == 11, (
        "the model stopped holding the LEGAL MINIMUM — if it now holds "
        "MORE than the law demands with no fear in the solve, something "
        "other than cost minimisation is choosing levels; find it")

    c = stored["control"]
    assert c["japan_crude_path_unchanged"], (
        "japan's idle mandate changed its stock path — an obligation "
        "below the curated floor must be invisible (M51 reduction ii)")
    # OVERTURNED AT M70.5, deliberately, and recorded as a finding rather
    # than silenced. M54 measured the mandate's footprint as LOCAL (no
    # determinate price moved away from korea) on a world whose only
    # seasonal LNG stores were japan's and korea's. With Europe's two
    # sourced tanks cycling (the human's choice at M70's stop), korea's
    # 1.128 Mt floor shifts the WORLD's seasonal LNG build by one month
    # (china's tank starts filling in month 6 instead of 5), and because
    # every LNG importer's forward curve is the carry staircase anchored
    # at that build, each annual price moves by exactly 7/12 of the
    # monthly cryo rent — 10.0649/t at 8 of 12 importers, china 10.81 —
    # while NO crude or grain price moves at all. The mandate's QUANTITY
    # effect is still local (korea's own path, the twin); its PRICE
    # footprint travels through the calendar. That is the finding, and
    # it is pinned as the uniform shift it is, so a return to locality
    # would itself be a finding.
    far = c["largest_price_move_away_from_korea"]
    #
    # AND RETURNED TO LOCALITY AT M86.5 - which M70.5 said "would
    # itself be a finding", so it is recorded as one. On the netted LNG
    # ledger the mandate's largest price move away from korea is
    # 0.0115/t: M54's local footprint again. The one-month shift of the
    # world's seasonal build that M70.5 measured does not happen on
    # this world. WHY is not measured (the build's timing depends on
    # where the sourced spare supply sits) and is not claimed.
    assert far[0] < 1.0, (
        f"the mandate's far footprint is {far[0]:.4f}/t at {far[1]} "
        f"({far[2]}); M86.5 measured it LOCAL again (0.0115/t), where "
        "M70.5 had measured a 10.065/t shift of the LNG carry "
        "staircase. A footprint this size means the staircase shift is "
        "back — read it, do not re-pin it")

    sp = stored["shadow_price"]
    assert sp["referee_gap"] < 1e-4, (
        "the attributed mandate duals stopped summing to the measured "
        "d(bill)/d(level) — the M51 attribution rule broke in the "
        "engine")
    rent = 207.06 / 12.0
    deep = [x["mandate_dual"] for x in sp["records"]
            if x["governs"] and 2 <= x["month"] <= 5]
    # RE-READ AT M86.5: three of the four deep-empty months still price
    # at the cryo rent to the cent; month 5 prices 1.157/t ABOVE it
    # (18.411). The mandate's dual is never below the rent and never
    # far above it; what the extra 1.16 is (a seasonal freight term is
    # the obvious candidate) is not measured and not claimed.
    # RE-READ AT M105. The four months read 16.219 / 18.289 / 17.254 /
    # 17.254: February is 1.035 BELOW the rent and March 1.035 above, so
    # "never below the rent" is no longer true month by month. Their MEAN
    # is the rent to the cent, which is the convenience-yield reading
    # stated properly: over the months the tank sits empty at its legal
    # minimum, the law costs the rent. The 1.035 that moves between two
    # months is a seasonal difference in what gas costs to deliver (gas
    # freight tripled at M105); which lanes it comes from is not measured.
    assert deep and all(abs(d - rent) < 1.5 for d in deep), (
        "a deep-empty month prices far from the cryo rent — the "
        "convenience-yield reading (M48/M54) needs revisiting")
    assert sum(deep) / len(deep) == pytest.approx(rent, abs=0.01), (
        "the deep-empty months no longer AVERAGE the cryo rent")
    assert sum(abs(d - rent) < 0.01 for d in deep) >= 2
    dec = next(x for x in sp["records"] if x["month"] == 12)
    assert not dec["governs"] and dec["mandate_dual"] == 0.0, (
        "December's closing-bound month read as mandate-governed — "
        "the attribution rule's canonical case")

    lo, hi = stored["rider"]["implied_hazard_interval"]
    assert lo is not None, "the rider's extraction stopped bracketing"
    # RETIRED AT M86.5, and it is the M62.5 rule again: this compared
    # today's mandated hazard against the LITERAL 0.05932, Phase 10's
    # unmandated figure on a world four data rounds gone. On the netted
    # ledger the mandated hazard reads 0.0596, which says nothing about
    # the mandate because the other side of the comparison is not this
    # world's. The same-world unmandated twin has not been measured
    # (26 minutes an extraction) and is listed as open in BUILDLOG
    # M86.5. What can be held without it: the extraction brackets, and
    # the hazard is a small probability.
    assert 0.0 < lo <= hi < 0.15, (
        f"the rider's implied hazard interval is ({lo}, {hi}) — outside "
        "anything this instrument has read; re-measure")
    sens = stored["sensitivity"]
    mid = lambda k: (sum(sens[k]) / 2 if sens[k][0] is not None else None)
    assert mid("lng_carry_+20%") > hi > mid("lng_carry_-20%"), (
        "the rider stopped tracking the rent on the tank")


def test_the_flattener_carries_every_store_field():
    """THE FIFTH STORE-CONSTRUCTION SITE, pinned generically.

    M52's review named the four places in engine/ that build a Store and
    demanded one survival test each, because a new field silently dropped
    at any of them makes a solve measure one world while reporting
    another. `_flattened` is the fifth — a test instrument — and it was
    missed by that audit precisely because it is not in engine/: it
    dropped `obligation` and `year_opening` from M52 until this test was
    written.

    Rather than name today's fields, this compares the flattener's output
    against its input field by field, so the NEXT field added to Store is
    caught without anyone remembering to come back. `boundary` is the one
    thing the instrument deliberately changes (that is what flattening
    IS), so it is the only exemption."""
    import dataclasses
    from engine.world import Store
    world = _world_or_skip()
    flat = _flattened(world)
    deliberate = {"boundary"}
    names = [f.name for f in dataclasses.fields(Store)]
    assert "obligation" in names and "year_opening" in names, (
        "Store lost a field this test was written to guard")
    seen = 0
    for n_in, n_out in zip(sorted(world.nodes, key=lambda n: n.id),
                           sorted(flat.nodes, key=lambda n: n.id)):
        assert n_in.id == n_out.id
        for comm, held in (n_in.stores or {}).items():
            out = (n_out.stores or {}).get(comm) or []
            assert len(out) == len(held), f"{n_in.id}/{comm}: stores lost"
            for a, b in zip(held, out):
                for name in names:
                    if name in deliberate:
                        continue
                    assert getattr(a, name) == getattr(b, name), (
                        f"_flattened dropped {name!r} on "
                        f"{n_in.id}/{comm}/{a.label} — a Store field added "
                        "without updating the flattener, which is how a "
                        "flat-world test quietly stops measuring what it "
                        "claims")
                seen += 1
    assert seen > 0, "no stores compared — the guard proved nothing"


# ===================================================================== #
#  M61 — THE LOCATION DETERMINACY FLAG, and the claim it retired
# ===================================================================== #

def test_a_location_pin_restores_the_stores_composed_floor():
    """THE PIN IS A RESTRICTION AND NOTHING ELSE — the regression test for
    the bug that nearly shipped a saving as a finding.

    `shock._pin_store` floors a store through a window using M52's
    `obligation_level` and releases it afterwards with an
    `authorize_drawdown` entry. The release has to be computed from the
    store's COMPOSED floor (opening composed by max with its mandate), not
    from the obligation alone. M60's hand-built pin released
    `level - obligation_level`, which is right for a cycle store — whose
    floor IS its obligation — and wrong for a floor store with a positive
    opening level: it hands back more than it took, so the store spends
    the months after the window BELOW its curated opening. On the US SPR
    that priced a pin at -1,068.51, a restriction making the world a
    thousand units cheaper.

    This checks the floor month by month rather than the cost, so it says
    WHY rather than only that something is wrong: at least `level` inside
    the window, and exactly the original floor outside it."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    T = solver.periods_of(world)
    if T < 3:
        pytest.skip("needs a horizon to pin a window inside")

    seen = 0
    for node in world.nodes:
        for comm, stores in (node.stores or {}).items():
            for st in stores:
                nat = shock._composed_floor(st)
                if st.capacity - nat <= 1e-9:
                    continue          # nothing to pin it up to
                level = nat + (st.capacity - nat) * 0.5
                pinned = shock._pin_store(world, node.id, comm, st.label,
                                          level, 2)
                fresh = [s for s in pinned.node(node.id).stores[comm]
                         if s.label == st.label][0]
                for t in range(T):
                    was, now = st.floor_in(t), fresh.floor_in(t)
                    if t < 2:
                        assert now >= level - 1e-9, (
                            f"{node.id}/{comm}/{st.label} month {t + 1}: the "
                            f"pin asked for {level:,.4f} and the floor is "
                            f"{now:,.4f} — the pin is weaker than the level "
                            "it names, so its penalty measures something "
                            "else")
                    else:
                        assert now == pytest.approx(was, abs=1e-9), (
                            f"{node.id}/{comm}/{st.label} month {t + 1}: the "
                            f"floor was {was:,.4f} and the pin left it at "
                            f"{now:,.4f}. A pin that RELAXES a later month "
                            "is not a restriction, and its 'penalty' is a "
                            "saving wearing a minus sign — this is the "
                            "-1,068.51 bug")
                seen += 1
    assert seen > 0, "no store had headroom — the guard proved nothing"


def test_a_location_pin_never_makes_the_world_cheaper():
    """MONOTONICITY, ON THE INSTRUMENT ITSELF. Restricting the network can
    never reduce total system cost, and `verify_locations` RAISES rather
    than reporting a negative penalty — that rule is what caught both this
    pin's bug and M60's mandate-suspension bug. Here the sweep is run for
    real on a shocked world, so the raise is armed against the dataset and
    not only against a toy."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    scn = _hormuz_scn()
    if solver.periods_of(world) < 3:
        pytest.skip("needs a clock")

    shocked = shock.apply(world, scn)
    recs = shock.verify_locations(shocked, through=2)
    for r in recs:
        if r["penalty"] is None:
            continue
        assert r["penalty"] >= -1e-6, (
            f"{r['node']}/{r['commodity']}/{r['store']} priced a PIN at "
            f"{r['penalty']:,.6f} — a restriction cannot make the world "
            "cheaper, so the instrument is wrong, not the model")


def test_verify_locations_says_what_kind_of_answer_each_level_is():
    """THE M2 DISCIPLINE, ONE LEVEL UP (M61). A price carries
    `determinate` because a dual at a node with no demand is pinned only
    to a range. A stock LOCATION now carries the same flag, measured by
    pinning the tank and re-solving, because M60 found the identical error
    in a published finding rather than in a number on screen.

    What is asserted here, all measured on the real dataset:

      * EVERY STORE GETS A ROW, `physics` ones included. A flag whose
        denominator nobody can see is the failure the flag exists to stop,
      * `physics` means what it says — no headroom, or a path already at
        the ceiling. Most of this world is here: M24 set capacity equal to
        the opening level wherever no tank size was published, so most of
        these levels were never a choice at all,
      * THE UNDISTURBED BASELINE HAS NO TIES. In a flat world with a
        positive carrying cost, holding a tonne costs money, so every
        level is pinned from above by cost. The indeterminacy is a
        property of the SHOCKED world, which is exactly the state M40's
        and M48's retired claim was made about,
      * a `tie` row really is free: the measured penalty is zero, not
        merely small."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    if solver.periods_of(world) < 2:
        pytest.skip("needs a clock")

    base = shock.verify_locations(world, through=1)
    stores = [(n.id, c, s.label) for n in world.nodes
              for c, ss in (n.stores or {}).items() for s in ss]
    assert len(base) == len(stores), (
        f"{len(base)} rows for {len(stores)} stores — a store with no row "
        "is a location reported with no flag on it")
    assert {r["basis"] for r in base} <= {"physics", "cost", "tie"}

    for r in base:
        if r["basis"] == "physics":
            assert r["penalty"] is None and r["determinate"], (
                f"{r['node']}/{r['store']} is flagged physics but was "
                "priced — physics means there was nothing to price")
            assert (r["headroom"] <= 1e-3
                    or r["capacity"] - r["held_floor"] <= 1e-3), (
                f"{r['node']}/{r['store']} claims physics with "
                f"{r['headroom']:,.4f} Mt of headroom and a path "
                f"{r['capacity'] - r['held_floor']:,.4f} below its "
                "ceiling — that is room, so the level was a choice")
        else:
            assert r["determinate"] == (r["basis"] == "cost")

    ties = [r for r in base if r["basis"] == "tie"]
    assert not ties, (
        "the UNDISTURBED baseline now has an indeterminate stock location "
        f"({', '.join(r['node'] + '/' + r['store'] for r in ties)}). Every "
        "baseline stock figure is the reference a diff is measured "
        "against, and a tie means the tie-break picked it — read this, do "
        "not re-pin it")


def test_the_location_of_the_precaution_is_indeterminate():
    """THE RETIREMENT, ARMED (M61). M40 and M48 reported that a
    cost-minimising WORLD planner insures COLLECTIVELY at whichever tank
    is cheapest to fill, and that this is why japan's own tanks stay empty
    at every disruption probability. M60 measured it and the claim is
    WITHDRAWN: forcing japan to hold JODI's observed 4.803 Mt through the
    seam costs EXACTLY nothing, and the free region runs to 5.984 Mt with
    the observed level 1.18 Mt inside it. The planner is not choosing a
    cheaper tank over japan's — it is indifferent, and M3.5's
    squared-index tie-break is what picks.

    This test is the measurement that killed the claim, so the claim
    cannot silently return. If pinning japan starts to COST something,
    then the location has become determinate, the tie-break is no longer
    what chose it, and the retired sentence may be live again — READ IT,
    do not re-pin the number.

    What survives, and is deliberately NOT retried here: M40's
    OBSERVATION that no p makes the hedged model hold japan's observed
    stock, and every QUANTITY finding (M60 row (b) measured the world's
    seam total at 12.537 Mt whichever tanks hold it).

    THE ARMING WAS PROVED, not assumed — an armed test that cannot fail
    guards nothing. Multiplying japan's LNG carry by 1.5 makes the same
    pin cost 84.19 and this assertion FIRE (x3.0: 332.80). So the tie is
    a measured property of today's world and not an artifact of the
    tolerance.

    See DATA_NOTES.md M61, snapshots/location_trial.json (M60's table) and
    snapshots/location_determinacy.json."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    scn = _hormuz_scn()
    if solver.periods_of(world) < 3:
        pytest.skip("needs a clock")
    if not any(s.label == "terminal_tanks"
               for s in (world.node("japan").stores or {}).get("lng", [])):
        pytest.skip("japan holds no LNG store to pin")

    # READ AT M86.5, AS THIS TEST ASKED. It fired: on the netted LNG
    # ledger pinning the OBSERVED 4.803 Mt costs 1.19 (0.003% of the
    # bill). What moved is the SIZE of the free region, not its
    # existence: M60's bisection now puts its edge at 3.79 Mt (it was
    # 5.98), so the observed level sits 1.01 Mt OUTSIDE it. Inside the
    # region the pin still costs exactly nothing and the tie-break still
    # chooses, so the retirement stands for every level up to the edge.
    # Above the edge the planner has a small, real preference against
    # japan's tank (about 1.2/t on the excess, all freight and relay,
    # none of it carry) - the model's japan buys no Gulf LNG, so stock
    # there beyond what japan itself can absorb has to displace cargo
    # that then sails on to the nations that are short. That is a cost,
    # it is tiny, and it is reported to the human rather than argued
    # away here. The edge is READ from M60's record, never carried.
    trial = ROOT / "snapshots" / "location_trial.json"
    if not trial.exists():
        pytest.skip("M60's trial has not been run")
    edge = json.loads(trial.read_text(encoding="utf-8"))[
        "rows"]["a1b_free_edge"]["free_up_to_mt"]
    assert edge > 1.0, (
        f"japan's free region has shrunk to {edge:.3f} Mt — the tie that "
        "retired the claim is nearly gone; read it")
    level = min(4.803, 0.9 * edge)

    shocked = shock.apply(world, scn)
    free = solver.solve(shocked)
    pinned = solver.solve(shock._pin_store(
        shocked, "japan", "lng", "terminal_tanks", level, 2))
    penalty = pinned.total_cost - free.total_cost
    assert penalty == pytest.approx(0.0, abs=1e-6), (
        f"forcing japan to hold {level:.3f} Mt through the seam — INSIDE "
        f"the free region M60 measured — now costs {penalty:,.6f}. The "
        "location of the world's precaution has become determinate, so "
        "M40's and M48's withdrawn 'held where the tanks are cheapest' is "
        "on trial again — read it, do not re-pin this number")
    if edge < 4.803:
        at_observed = solver.solve(shock._pin_store(
            shocked, "japan", "lng", "terminal_tanks", 4.803, 2))
        cost = at_observed.total_cost - free.total_cost
        assert 0 <= cost < 1e-3 * free.total_cost, (
            f"pinning japan at the observed 4.803 Mt costs {cost:,.2f}, "
            "no longer a rounding of the bill (M86.5: 1.19). The planner "
            "now has a material preference about the address — read it")

    # and it behaves like a reserve for that nothing: held through both
    # seam months, drawn down in the event's first shocked month
    path = pinned.stock_curve("japan", "lng", "terminal_tanks")
    assert path[0] == pytest.approx(level, abs=1e-3)
    assert path[1] == pytest.approx(level, abs=1e-3)
    assert path[2] < path[1] - 1e-3, (
        "pinned through the seam, japan's tank no longer draws in the "
        "event's first shocked month — the pin is holding stock the model "
        "has no use for, which is a different measurement")


def test_the_location_determinacy_table_is_committed():
    """M61's table, pinned against the stored snapshot
    (`snapshots/location_determinacy.json`; the bisections are minutes of
    solving and do not belong in a test run).

    What is pinned:
      * the instrument reproduces M60's hand-built, single-store
        bisection to its own resolution — the reduction proof for a
        general instrument built out of a one-off probe,
      * the observed 4.803 Mt target sits INSIDE japan's free region,
      * the basis census keeps its shape: the baseline free of ties, the
        shocked seam carrying them.

    NOT pinned: the exact free-region edges (readings that move with the
    dataset, and the resolution is stated beside each)."""
    card = ROOT / "snapshots" / "location_determinacy.json"
    if not card.exists():
        pytest.skip("M61 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))

    c = stored["cross_check"]
    # M70.5: the cross-check is only a cross-check if both instruments
    # measured the SAME world. M70's regeneration ran M61 before M60 and
    # compared the new world's instrument against the old world's trial
    # (a 0.127 Mt "disagreement" that was a driver-ordering artifact —
    # re-run in order it is 2e-04, inside resolution). The tool now
    # records the ordering; a stale trial is a regeneration-order error,
    # said so by name, never a measurement.
    assert not c.get("trial_predates_world"), (
        "snapshots/location_trial.json predates data/world.json — run "
        "tools/m60_probe.py BEFORE tools/m61_locations.py and re-read "
        "the cross-check; the stored verdict compares two worlds")
    if c.get("m60_free_edge_mt") is not None:
        assert c["agrees_within_resolution"], (
            f"the general instrument reads japan's free edge at "
            f"{c['m61_free_to_mt']} where M60's hand bisection read "
            f"{c['m60_free_edge_mt']} — a gap of {c['gap_mt']:.2e} Mt. One "
            "of the two is measuring a different question")
    # RE-READ AT M86.5: the observed 4.803 Mt is OUTSIDE the free region
    # on the netted LNG ledger (edge 3.79 Mt; see the test above for the
    # reading). What M61's retirement rests on is that a free region
    # EXISTS and the tank's basis is a tie; that is what is pinned.
    assert c["m61_free_to_mt"] > 1.0, (
        "japan's free region has all but vanished, which is the whole "
        "basis of M61's retirement")
    assert c["basis"] == "tie"

    assert stored["rows"]["baseline"]["census"].get("tie", 0) == 0, (
        "the committed table shows an indeterminate location in the "
        "UNDISTURBED baseline — regenerate it and read the result")
    seam = stored["rows"]["hormuz_2026_seam"]["census"]
    assert seam.get("tie", 0) > 0, (
        "the shocked seam shows NO indeterminate location, where M60 and "
        "M61 both measured a flat cost surface across the LNG tanks. If "
        "that is now genuinely determinate, M40's and M48's withdrawn "
        "claim is back on trial — read it")


def test_verify_locations_refuses_what_it_cannot_measure():
    """The instrument says no rather than measuring something else.

    An authorization already inside the pin's window makes the pin weaker
    than the level it names — the floor is released in the very months the
    pin is supposed to bind — so the penalty would answer a question
    nobody asked. Every shipped release starts at month 3, so this is a
    guard against the next scenario, not against today's."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    T = solver.periods_of(world)
    scn = _hormuz_scn()
    if T < 3:
        pytest.skip("needs a clock")

    with pytest.raises(shock.ScenarioError, match="outside this world"):
        shock.verify_locations(world, through=T + 1)
    with pytest.raises(shock.ScenarioError, match="outside this world"):
        shock.verify_locations(world, through=0)
    with pytest.raises(shock.ScenarioError, match="through at least month 1"):
        shock._pin_store(world, "japan", "lng", "terminal_tanks", 1.0, 0)
    with pytest.raises(shock.ScenarioError, match="no store"):
        shock._pin_store(world, "japan", "lng", "no_such_tank", 1.0, 2)

    released = shock.apply(world, scn)
    authorised = [(n.id, c, s) for n in released.nodes
                  for c, ss in (n.stores or {}).items() for s in ss
                  if s.authorizations]
    if not authorised:
        pytest.skip("no shipped scenario authorises a drawdown any more")
    nid, comm, st = authorised[0]
    frm = min(f for f, _v in st.authorizations)
    with pytest.raises(shock.ScenarioError, match="already authorised"):
        shock._pin_store(released, nid, comm, st.label, st.capacity, frm)


# ===================================================================== #
#  M62 — THE POOLING PREMIUM, and what it is made of
# ===================================================================== #

def test_verify_locations_refuses_a_solution_it_cannot_difference():
    """A pin's penalty is `solve(pinned).total_cost - solution.total_cost`,
    so the two sides have to be the same question.

    A hedged Solution's total is an EXPECTED value over branches and a
    surprise's is a stitched one; differencing either against a plain
    foresight re-solve would produce a number that means nothing and
    could come back negative for a reason that is not a bug. Added at
    M62, when the pooling premium needed the hedged path and this was the
    hole it would have fallen into."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    scn = _hormuz_scn()
    if solver.periods_of(world) < 3:
        pytest.skip("needs a clock")

    hedged = shock.solve_hedged(world, [
        {"probability": 0.9, "scenario": None},
        {"probability": 0.1, "scenario": scn}], 3)
    with pytest.raises(shock.ScenarioError, match="HEDGED"):
        shock.verify_locations(world, hedged)

    surprise = shock.solve_surprise(world, scn, 3)
    with pytest.raises(shock.ScenarioError, match="SURPRISE"):
        shock.verify_locations(world, surprise)


def test_equal_cover_holds_the_total_and_respects_every_tank():
    """M62's TWIN, checked as arithmetic before anything is solved on it.

    "Every nation holds its own reserve" is EQUAL MONTHS OF COVER —
    pro-rata by own consumption, which is the `days_of_cover` concept the
    dataset already carries in M52's obligations. Two properties have to
    hold or the premium measures something else:

      * the allocation SUMS to the total it was given, so the premium
        compares two worlds holding the same quantity and is a
        measurement of ownership rather than of how much is stored (the
        like-with-like rule M26 pinned a test against),
      * no nation is asked to hold more than its tank, since the
        water-filling caps and re-spreads.

    And the two facts the twin has to state rather than hide: argentina
    is excluded because it has no tank at all (M61's count correction),
    and above the frontier the twin is INFEASIBLE rather than dear."""
    world = _world_or_skip()
    m62 = _module_or_skip("tools.m62_ownership", "M62")
    cap = m62.lng_capacity(world)
    dem = m62.lng_demand(world)
    if not cap:
        pytest.skip("this world holds no LNG stores")

    # RE-READ at M70: argentina GAINED a store — GIIGNL 2026's Escobar
    # FSRU (125,000 m3, 0.0525 Mt), which the M28 parser had missed and
    # M69 found by hand. Every LNG consumer now has a tank, so the twin
    # excludes no one; M62's "argentina is excluded" sentence is a dated
    # record of the world before M70.
    assert set(dem) - set(cap) == set(), (
        "the set of LNG consumers with no tank changed. Since M70 every "
        "LNG consumer carries a store (argentina's Escobar FSRU closed "
        "the last gap); a nation losing its tank needs the argument "
        "re-made, not a re-pin")

    for total in (1.0, 4.441, 12.537, sum(cap.values())):
        levels, rep = m62.equal_cover(world, total)
        assert sum(levels.values()) == pytest.approx(total, abs=1e-9), (
            f"equal_cover was given {total} and allocated "
            f"{sum(levels.values())} — the premium would then blend "
            "ownership with quantity")
        for nid, lv in levels.items():
            assert lv <= cap[nid] + 1e-9, (
                f"{nid} was asked to hold {lv:,.4f} into a "
                f"{cap[nid]:,.4f} Mt tank")
        # M70: argentina HAS a tank now (Escobar, 0.0525 Mt), so the twin
        # gives it its equal-cover share like everyone else.
        assert "argentina" in levels
        assert rep["frontier_mt"] > 0

    # the frontier is a real edge: strict shares fit below it, not above
    _, lo = m62.equal_cover(world, 1.0)
    S = lo["frontier_mt"]
    assert m62.equal_cover(world, S * 0.99)[1]["strict_feasible"]
    assert not m62.equal_cover(world, S * 1.01)[1]["strict_feasible"]


def test_a_national_floor_costs_supply_and_the_identity_holds():
    """THE POOLING PREMIUM, measured live on the real dataset (two solves,
    so it belongs in a test run; the sensitivities and the hedged reading
    do not and live in the scorecard).

    What is asserted, and each is a THEOREM or an identity rather than a
    reading:

      * THE PREMIUM IS POSITIVE. National floors are a restriction, and
        restricting the network can never reduce total system cost — the
        monotonicity invariant. A negative premium is the instrument,
      * THE FOUR-WAY DECOMPOSITION CLOSES. freight + shortage + carry +
        relay must reconstruct the bill, or the split being published is
        not the objective's,
      * EXTRA STOCK HELD == DEMAND NOT SERVED, tonne for tonne. A floor
        is a lower bound, so the national world holds more than the pool
        chose to; with the strait at its ceiling every extra stored tonne
        is a tonne never delivered. M26's each-channel-erases-its-own-
        volume identity, running backwards on the ownership axis,
      * IT IS A SUPPLY COST, NOT A LOCATION COST: freight and relay
        together FALL. Storing at home is cheaper to move than pooling
        in china and relaying out.

    NOT asserted here: the premium's magnitude (a reading that moves with
    the dataset — the scorecard carries it with its band)."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    m62 = _module_or_skip("tools.m62_ownership", "M62")
    scn = _hormuz_scn()
    if solver.periods_of(world) < 3 or not m62.lng_capacity(world):
        pytest.skip("needs a clock and LNG stores")

    shocked = shock.apply(world, scn)
    pooled = solver.solve(shocked)
    S = m62.seam_total(pooled)
    levels, _ = m62.equal_cover(world, S)
    national = solver.solve(m62.pin_seam(shocked, levels))
    d = m62.decompose(shocked, national, pooled)

    assert d["premium"] > 0, (
        f"equal national cover priced at {d['premium']:,.6f} — a floor is "
        "a restriction and a restriction cannot make the world cheaper, "
        "so this is the instrument and not a finding")
    assert d["closure_gap"] <= 1e-6 * max(1.0, abs(d["premium"])), (
        f"the decomposition misses by {d['closure_gap']:.2e}; one of the "
        "objective's four terms is not what M62 thinks it is")

    extra = m62.seam_total(national) - S
    # M97: INDUCED unmet. The pooled world is itself 1.54 Mt short now, and
    # only what ownership adds belongs in the identity.
    unmet = (sum(s["volume"] for s in national.shortages)
             - sum(s["volume"] for s in pooled.shortages))
    # READ AT M86.5, AS ASKED. On the netted LNG ledger the national
    # world holds NO more than the pool (extra 0.0) and nobody goes
    # short: equal cover at foresight's total fits inside the tanks the
    # floors name, so the "floor is a lower bound" mechanism has nothing
    # to push on and the premium (58.7, was 501.5) is rent and freight.
    # The identity below still holds, as 0 == 0, and the supply-cost
    # reading is asserted only when there is a shortage to read it off.
    assert extra > -1e-6, "the national world holds LESS than its floors"
    # RESTATED AT M105: extra stock == demand not served + SUPPLY BROUGHT
    # FORWARD. On the freight-by-cargo world the floors make the world
    # hold 0.793 Mt more at the seam and nobody goes short: exactly 0.793
    # Mt more gas is produced in months 1-2, from wells with room, and the
    # year's production is unchanged. M62's form was the case where that
    # term is zero (M86's regime change had already left the wells room).
    early = sum(sign * r["volume"]
                for sign, sol in ((1, national), (-1, pooled))
                for r in sol.period_production
                if r["commodity"] == "lng" and r["month"] <= 2)
    assert extra == pytest.approx(unmet + early, abs=1e-6), (
        f"extra stock {extra:,.6f} Mt against unmet {unmet:,.6f} Mt "
        f"plus {early:,.6f} Mt produced earlier. "
        "M26's identity says a tonne of stock made available inside a "
        "binding window is a tonne of demand served; backwards, a tonne "
        "forced into a tank nobody wanted it in is a tonne never "
        "delivered. If these have come apart, the strait is no longer at "
        "its ceiling and the identity is off trial")
    if unmet > 1e-6:
        assert d["freight_component"] + d["relay_component"] < 0, (
            "storing at home is no longer cheaper to MOVE. That sign is "
            "the phase's point — the pooling premium is a supply cost, "
            "not a location cost — so read it rather than re-pinning it")
    else:
        assert abs(d["shortage_component"]) < 1e-6, (
            "nobody more is short yet the premium carries a shortage term")


def test_the_pooling_premium_scorecard_direction_holds():
    """M62's earned parts, pinned against the stored scorecard
    (`snapshots/national_ownership_scorecard.json`; the hedged readings
    and the sensitivities are minutes of solving).

    What is pinned:
      * the CONFIRMATION agrees with the fear scorecard it was checked
        against — M61 changed no world, so a hedged solve at the implied
        fear must still reproduce M40's committed seam figures,
      * japan is STILL short of its own observed level, which is the
        failure this phase explained rather than fixed,
      * the frontier BRACKETS the two totals: equal national cover is
        feasible at the stock a frightened world holds and infeasible at
        the stock foresight holds,
      * the shortage prices at the `switchable` LNG tranche, so it is the
        cheapest-to-lose buyers who go without (M17 choosing),
      * japan's own row is freight-POSITIVE — the tank is the right place
        to store and the wrong place to pay rent,
      * every sensitivity case keeps the premium positive.

    NOT pinned: the premium itself, the implied p, or the frontier's
    exact value — readings that move with the dataset, each carried in
    the scorecard with what it was measured against."""
    card = ROOT / "snapshots" / "national_ownership_scorecard.json"
    if not card.exists():
        pytest.skip("M62 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))
    r = stored["rows"]

    c = r["confirmation"]
    assert c["agrees_world"] and c["agrees_japan"], (
        f"the hedged solve at the implied fear reads world seam "
        f"{c['world_seam_mt']} / japan {c['japan_seam_mt']} against the "
        f"fear scorecard's {c['world_seam_stored']} / "
        f"{c['japan_seam_stored']}. M61 changed no world, so something "
        "moved that no milestone claimed to move — find it")
    assert c["japan_gap_to_observed_mt"] > 1.0, (
        "japan now holds its own observed LNG level. That is the failure "
        "Phase 8 recorded and Phase 13 explained rather than fixed — if "
        "it has closed, re-read M62's verdict, do not re-pin this")

    f = r["premium_foresight"]
    assert f["premium"] > 0, "a national floor made the world cheaper"
    assert f["closure_gap"] <= 1e-6 * max(1.0, abs(f["premium"]))
    ind = f["induced"]
    assert ind["identity_gap_mt"] <= 1e-6, (
        f"extra stock == unmet is off by {ind['identity_gap_mt']:.2e} Mt")
    # M86.5: the supply-cost reading (freight and relay FALL; the
    # induced shortage prices at the switchable tranche) is asserted
    # when the national world goes short. On the netted LNG ledger it
    # does not, and the scorecard's own headline says so.
    if ind["unmet_mt"] > 1e-6:
        assert f["freight_component"] + f["relay_component"] < 0, (
            "the committed scorecard no longer shows storing at home as "
            "cheaper to move")
        assert ind["price_per_tonne"] == pytest.approx(303.01, abs=0.5), (
            f"the shortage prices at {ind['price_per_tonne']:,.2f}/t "
            "where the dataset's `switchable` LNG tranche is 303.01. A "
            "different price means a different set of buyers was "
            "dropped — read which")
    else:
        assert ind["price_per_tonne"] is None
        assert "RENT AND FREIGHT" in stored["rows"]["verdict"]["headline"], (
            "nobody goes short, yet the scorecard's headline still calls "
            "the premium a supply cost")

    fr = r["frontier"]
    assert fr["implied_fear_feasible"] and not fr["foresight_feasible"], (
        f"the frontier no longer brackets the two totals: S* = "
        f"{fr['frontier_mt']:.4f} against a fear total of "
        f"{fr['implied_fear_total_mt']:.4f} and a foresight total of "
        f"{fr['foresight_total_mt']:.4f}. That bracket is the phase's "
        "sharpest sentence — read it before re-pinning")
    assert fr["binds_first"] == "europe_nw", (
        f"the frontier now binds first on {fr['binds_first']}, not "
        "europe_nw, whose tank is only its sourced STRATEGIC layer "
        "(M31). A different binding nation means the tankage curation "
        "moved")

    jp = r["flag_reread"]["nodes"]["japan"]
    assert jp["rest_component"] < 0, (
        "forcing stock into japan no longer saves freight and relay. "
        "'The right place on freight, the wrong place on rent' is M62's "
        "mechanism for M40's observation — re-read it")
    assert jp["carry_component"] > jp["premium"], (
        "japan's carry no longer exceeds the whole penalty, so the rent "
        "is no longer the binding term")

    caps = f["caps"]
    # M86.5: europe_med joined the set. Its opening has been SOURCED
    # since M70 (ALSI), and on the netted ledger its equal-cover share
    # fell below that opening. So the claim reads as it always did -
    # the twin is blocked only by nations whose openings were sourced -
    # and it is now asserted in that form.
    sourced_openings = {"japan", "south_korea", "europe_med", "europe_nw"}
    assert {"japan", "south_korea"} <= set(caps["blocked_by"]) \
        <= sourced_openings, (
        f"the fixed-total twin is now blocked by {caps['blocked_by']}. "
        "It was blocked only by nations whose opening levels this "
        "project SOURCED, which is the shape of the curation asymmetry "
        "— if a nation outside that set appears, the curation moved")

    for label, case in r.get("sensitivity", {}).items():
        if label == "seconds":
            continue
        assert case["infeasible"] or case["premium"] > 0, (
            f"sensitivity case {label} priced a national floor at "
            f"{case['premium']} — a restriction cannot pay")


def test_no_measured_figure_is_hardcoded_where_it_can_go_stale():
    """THE STALENESS CLASS, armed (M62). Three times now this project has
    published a MEASURED figure from a hardcoded copy that the next
    re-measurement did not update:

      * `tools/m60_probe.py` carried `IMPLIED_P = 0.17437`, labelled as
        M57's re-extraction, while M58.5 and M58.6 moved the scorecard to
        0.17124 and then 0.17358,
      * `templates/map.html` carried `value="10.3"` with a title calling
        it "the implied fear", from M41 — four re-extractions out of
        date, so the page called 17.4% "10.3%",
      * `snapshots/leverage_census.json` was stale against today's bill
        AND blind — CLOSED at M64, and owned by
        `test_the_leverage_census_still_sees_what_it_claims_to_rank`
        rather than by this test, because its failure is a different
        shape: not a hardcoded copy of a measured figure, but a
        generated record whose own aim had stopped measuring anything.

    A figure that was MEASURED belongs to the artifact that measured it.
    Both live copies now READ the scorecard, and this checks they still
    agree with it — including the console's, which is what the browser
    actually shows a user.

    If this fires, do not re-pin the number: make the consumer read the
    scorecard, which is the fix that stops it firing again."""
    card = ROOT / "snapshots" / "fear_scorecard.json"
    if not card.exists():
        pytest.skip("snapshots/fear_scorecard.json is missing")
    implied = json.loads(card.read_text(encoding="utf-8"))[
        "implied_p_midpoint"]

    mapview = _module_or_skip("mapview", "M4")
    assert mapview.IMPLIED_FEAR == pytest.approx(implied, abs=1e-9), (
        f"mapview.IMPLIED_FEAR is {mapview.IMPLIED_FEAR} against the "
        f"scorecard's {implied} — the console would show a stale implied "
        "fear. It is meant to READ the scorecard, so this firing means "
        "someone hardcoded it again")

    # M70.5: the hazard too — the one copy M62.5 left hardcoded, caught
    # one data round later at 5.93% on screen against a measured 5.87%.
    rolling = ROOT / "snapshots" / "rolling_scorecard.json"
    if rolling.exists():
        lo, hi = json.loads(rolling.read_text(encoding="utf-8"))[
            "implied_hazard_interval"]
        assert mapview.IMPLIED_HAZARD == pytest.approx((lo + hi) / 2,
                                                       abs=1e-9), (
            f"mapview.IMPLIED_HAZARD is {mapview.IMPLIED_HAZARD} against "
            f"the rolling scorecard's {(lo + hi) / 2} — the console would "
            "show a stale dread. It is meant to READ the scorecard")

    # M75: the console's default risk weight — the M74 backtest's
    # quoted row — is the fourth live copy of a measured figure, and it
    # reads its scorecard from day one.
    risk_card = ROOT / "snapshots" / "risk_scorecard.json"
    if risk_card.exists():
        quoted = json.loads(risk_card.read_text(encoding="utf-8"))[
            "d_curve"]["quoted"]["l_at_p_0.10"]["implied_l"]
        assert mapview.IMPLIED_RISK_WEIGHT == pytest.approx(quoted, abs=1e-9), (
            f"mapview.IMPLIED_RISK_WEIGHT is {mapview.IMPLIED_RISK_WEIGHT} "
            f"against the risk scorecard's {quoted} — it is meant to READ "
            "the scorecard")

    # and the markup must not carry its own copy
    tpl = (ROOT / "templates" / "map.html").read_text(encoding="utf-8")
    i = tpl.find('id="fears-prob"')
    assert i > 0, "the fear input is gone from the console"
    block = tpl[i:i + 400]
    assert "vm.implied_fear_pct" in block, (
        "the console's fear input no longer reads vm.implied_fear_pct. "
        "Every on-screen number starts life in mapview.py (the M4 rule), "
        "and a literal in the markup is exactly how 10.3% survived four "
        "re-extractions")

    m60 = _module_or_skip("tools.m60_probe", "M60")
    assert m60.IMPLIED_P == pytest.approx(implied, abs=1e-9), (
        f"tools/m60_probe.py hedges at {m60.IMPLIED_P} against the "
        f"scorecard's {implied}. It is meant to read the scorecard")


def test_the_clock_neutrality_record_still_describes_this_world():
    """CLOCK NEUTRALITY, ARMED (M64) — the item the build log carried
    unowned since Phase 13, closed by correcting it rather than deleting
    it.

    M24 measured that the static and twelve-month worlds give the same
    freight answer, and stated its own precondition in as many words:
    "no store may move". Phase 6 broke that precondition on purpose —
    three CYCLE stores exist to move stock across months, and
    `collapsed()` strips the seasons as well — so M58 re-read the
    identity, found a gap of 182.3 and wrote it up as EXPIRED. Nothing
    was checking it, which is why it took three phases to look again.

    **It was not expired. It was mis-stated.** Restore the precondition
    on BOTH sides and the clock changes nothing, to the solver's own
    canonicalisation noise: this asserts that live. What Phase 6 added
    was not a broken clock but two NAMED mechanisms, and the snapshot
    decomposes the gap into them.

    Two things are guarded here, and the second is the point:

      (a) THE IDENTITY, re-measured live — restricted to the world M24
          actually described, the clock is still neutral.
      (b) THE RECORD, against that live measurement. `leverage_census
          .json` went stale for three phases because a generated file
          had nothing checking it against the world it claimed to
          describe. This is the same hazard and the same fix (M62.5's
          rule: a figure that was measured belongs to the artifact that
          measured it, and something must check the artifact still
          means what it says).

    If this fires, do not widen the band: run `python tools/m64_clock.py`
    and read what moved. A change in the two mechanism terms is a real
    finding about the dataset; a change in `clock_alone` is a bug in the
    clock."""
    card = ROOT / "snapshots" / "clock_neutrality.json"
    if not card.exists():
        pytest.skip("snapshots/clock_neutrality.json is missing")
    rec = json.loads(_read(card))
    if "decomposition" not in rec:
        pytest.fail(
            "snapshots/clock_neutrality.json is still M24's pre-Phase-6 "
            "table, which measured a world that no longer exists. "
            "Regenerate it: python tools/m64_clock.py")

    world = _world_or_skip()
    _module_or_skip("engine.solver", "M2")
    clock = _module_or_skip("tools.m64_clock", "M64")
    if world.periods < 2:
        pytest.skip("the dataset has no clock yet (it arrives at M24)")

    live = clock.decompose(world, verbose=False)
    floor = rec["decomposition"]["tie_break_noise_floor"]

    # (a) THE IDENTITY — the clock, on its own, changes nothing.
    assert abs(live["clock_alone"]) < floor, (
        f"the twelve-month world's freight differs from the static "
        f"world's by {live['clock_alone']:.3e} with the SEASONS STRIPPED "
        f"and every CYCLE STORE frozen to a floor — that is M24's own "
        f"precondition restored, so the clock should change nothing. "
        f"This is a bug in the clock, not a finding about the data")

    # and it is exact in the sense that matters: noise on the magnitude
    # it sits on, not merely a small absolute number
    assert live["clock_alone_relative"] < 1e-12, (
        f"clock drift is {live['clock_alone_relative']:.3e} of the "
        f"freight bill — too large to be double-precision noise")

    # (b) THE RECORD still describes this world.
    for key, was in rec["decomposition"].items():
        if key in ("tie_break_noise_floor",):
            continue
        assert live[key] == pytest.approx(was, rel=1e-9, abs=1e-6), (
            f"snapshots/clock_neutrality.json records {key} = {was!r} "
            f"where this world measures {live[key]!r}. The record has "
            f"gone stale — regenerate it with "
            f"python tools/m64_clock.py, and read what moved before "
            f"committing it")

    # the decomposition must actually close, or it explains nothing
    assert live["closes"] < 1e-9, (
        f"clock + cycle stores + seasons misses the total gap by "
        f"{live['closes']:.3e}")

    # (c) and the two mechanisms are still the reason the naive
    # comparison fails — if either went inert, the framing above is
    # wrong and the file needs rewriting, not regenerating.
    assert abs(live["cycle_stores_term"]) > floor, (
        "the cycle stores no longer move freight at all, so the "
        "decomposition's headline mechanism has gone inert")
    assert rec["cycle_stores"], "no cycle stores recorded"
    assert rec["profiles"], "no seasonal profiles recorded"

    # (d) M24's table, restated where it is true: every scenario that
    # HAS a static twin must still show neutrality on the flat world.
    comparable = [r for r in rec["scenarios"] if r["comparable"]]
    assert comparable, "no scenario in the record has a static twin"
    worst = max(abs(r["freight_gap"]) for r in comparable)
    assert worst < TOL, (
        f"the flattened world's worst per-scenario freight gap is "
        f"{worst:g} — on the flat world a whole-horizon shock must "
        f"reproduce its static answer")
    for row in rec["scenarios"]:
        if not row["comparable"]:
            assert row.get("why"), (
                f"{row['scenario']} is recorded as having no static twin "
                f"without saying why")


def test_the_leverage_census_still_sees_what_it_claims_to_rank():
    """THE CENSUS CANNOT GO BLIND AGAIN (M64) — the second half of the
    staleness class, and the failure it guards was visible in the record
    for three phases while nobody looked.

    `snapshots/leverage_census.json` ranks remembered figures by what
    they move. 41 of the 77 recollection leaves are TRANCHE figures —
    demand stop-prices and shares — and those move nothing at all unless
    a tranche sits at its bound, which needs a world that goes short. So
    the census measures every leaf in a shocked world as well as the
    undisturbed one.

    M56 aimed it at `hormuz_2026_timed`. By M58 that scenario had
    stopped going short, and the census recorded `unmet: 0` on its own
    face while reporting all 41 tranche leaves at leverage EXACTLY 0.0 —
    ranked inert by construction rather than by measurement, and quietly
    aiming the next sourcing round away from the whole Phase 4 effort.
    M58 spotted it and wrote down the fix; three phases passed before
    M64 applied it.

    Nothing here needs a shocked solve: the blindness was legible in the
    record. This asserts what nobody asserted.

    If this fires, re-aim the census — `python tools/m56_leverage.py
    --survey` prints what each shipped scenario exposes — and do not
    settle for regenerating it in place."""
    card = ROOT / "snapshots" / "leverage_census.json"
    if not card.exists():
        pytest.skip("snapshots/leverage_census.json is missing")
    rec = json.loads(_read(card))

    if "shocks" not in rec:
        pytest.fail(
            "snapshots/leverage_census.json is still aimed at a single "
            "shock (the pre-M64 schema). Re-aim and regenerate it: "
            "python tools/m56_leverage.py")
    assert rec.get("aim"), (
        "the census does not say on its face which shocks it is aimed "
        "at and why — which is how the last aim went blind unnoticed")

    # (a) EVERY SHOCKED WORLD MUST ACTUALLY GO SHORT. This is the
    # measurement that was sitting in the file, unread, since M58.
    shocked = {k: v for k, v in rec["worlds"].items() if k != "baseline"}
    assert shocked, "the census records no shocked world at all"
    for label, w in shocked.items():
        assert w["unmet"] > 0, (
            f"the census is aimed at {label}, which goes 0 Mt short. A "
            f"world with no gap cannot price a stop-price, so every "
            f"tranche figure ranks zero by construction. Re-aim it — "
            f"python tools/m56_leverage.py --survey")

    # (b) AND THE BLIND CLASS MUST ACTUALLY RANK. 41 tranche leaves at
    # exactly 0.0 is the fingerprint of the M58 failure, not a finding
    # that stop-prices do not matter.
    tranche = [r for r in rec["leaves"] if ".tranches." in r["name"]]
    assert tranche, "no tranche leaves in the census at all"
    live = [r for r in tranche
            if not r["unperturbable"] and r["leverage"] > 1e-6]
    assert live, (
        f"all {len(tranche)} tranche leaves rank at zero. That is what a "
        f"blind aim looks like: a stop-price moves nothing unless its "
        f"tranche sits at its bound. Re-aim the census")

    # (c) and the record must still describe TODAY's world, or its ranks
    # are a hunt list for a world that no longer exists.
    _, sol = _solved_or_skip()
    assert rec["worlds"]["baseline"]["bill"] == pytest.approx(
        sol.total_cost, rel=1e-9), (
        f"the census was generated against a baseline bill of "
        f"{rec['worlds']['baseline']['bill']:,.3f} where this world "
        f"solves to {sol.total_cost:,.3f}. It is stale — regenerate it "
        f"with python tools/m56_leverage.py before reading its ranks")


# ===================================================================== #
#  M66 — the duration surprise: right that it comes, wrong how long
# ===================================================================== #

def _duration_toy(tranched=False):
    """M65's hand-checkable toy. C needs 10 a month; A can ship 20 a
    month through a strait (freight 5); C's tank opens EMPTY (so its
    floor is zero and it is freely usable), capacity 60, carry 1 a
    tonne-month. Twelve months."""
    from engine.world import Chokepoint, Edge, Node, Store, World
    tranches = {"crude_oil": [{"label": "core", "share": 0.6, "value": 700.0},
                              {"label": "switchable", "share": 0.4,
                               "value": 300.0}]} if tranched else {}
    a = Node(id="A", name="A", xy=(0, 0), production={"crude_oil": 240.0},
             consumption={"crude_oil": 0.0})
    c = Node(id="C", name="C", xy=(1, 0), production={"crude_oil": 0.0},
             consumption={"crude_oil": 120.0}, tranches=tranches,
             stores={"crude_oil": [Store(label="tank", capacity=60.0,
                                         initial=0.0, carry_cost=12.0,
                                         loss_rate=0.0, src="toy")]})
    e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
             chokepoints=["strait"], commodities=["crude_oil"], mode="sea",
             distance_km=5000)
    cp = Chokepoint(id="strait", name="strait", xy=(0.5, 0), capacity=600.0)
    return World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                 chokepoints=[cp], raw={}, periods=12)


_TOY_CLOSURE = {"name": "toy closure 5-8", "modifications": [
    {"op": "close_chokepoint", "chokepoint": "strait", "periods": [5, 8]}]}


def test_a_wrong_duration_costs_what_hand_arithmetic_says():
    """M65's toy, through the ENGINE's entry point rather than the
    probe's. The strait shuts months 5-8, so foresight pre-builds 10 a
    month for four months: freight 600 + carry 160 = 760. A world that
    believes 5-6 builds only 20, in months 3-4; at month 7 it is caught
    out with an empty tank and a shut strait and goes 20 Mt short:
    340 + 20,000 + 200 = 20,540. Believing too LONG costs nothing here —
    the pre-build is already at its logistics limit, so the believed
    plan's first eight months ARE the truth's."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    w = _duration_toy()
    fore = solver.solve(shock.apply(w, _TOY_CLOSURE))
    assert fore.total_cost == pytest.approx(760.0, abs=1e-6)

    short = shock.solve_duration_surprise(w, _TOY_CLOSURE, 6)
    assert short.total_cost == pytest.approx(20540.0, abs=1e-6)
    assert sum(s["volume"] for s in short.shortages) == pytest.approx(20.0)
    assert {r["month"] for r in short.period_shortages} == {7, 8}
    assert (short.believed_end, short.true_end, short.learned_at) == (6, 8, 7)
    assert sum(short.period_costs) == pytest.approx(short.total_cost,
                                                    abs=1e-6)
    assert short.carrying_charge == pytest.approx(40.0, abs=1e-9)

    long = shock.solve_duration_surprise(w, _TOY_CLOSURE, 10)
    assert long.learned_at == 9, "too long is learned when it REOPENS"
    assert long.total_cost == pytest.approx(760.0, abs=1e-6)

    # the marks: committed months carry the believed plan's duals and
    # say so; months from the learning on carry neither mark
    for r in short.period_prices:
        assert r["pre_announcement"] is False
        assert r["believed_duration"] is (r["month"] < 7)


def test_the_duration_belief_is_a_question_and_its_absence_is_today():
    """The signature is pinned, the vocabulary is untouched, and THE
    ABSENT PARAMETER IS TODAY'S BEHAVIOUR — including for a scenario
    with two windows, which a duration QUESTION refuses but which never
    asked one. Refusals are plain English about what the belief cannot
    mean."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    sig = inspect.signature(shock.solve_duration_surprise)
    assert list(sig.parameters) == ["world", "scenario", "believed_end",
                                    "announced"]
    assert sig.parameters["believed_end"].default is None
    assert sig.parameters["announced"].default == 1
    assert set(inspect.signature(solver.solve).parameters) == {"world"}
    assert len(shock.VALID_OPS) == 8

    w = _duration_toy()
    fore = solver.solve(shock.apply(w, _TOY_CLOSURE))
    for belief in (None, 8):
        same = shock.solve_duration_surprise(w, _TOY_CLOSURE, belief)
        assert same.total_cost == fore.total_cost, "must be BIT-exact"
        assert same.learned_at is None

    two_windows = {"name": "two windows", "modifications": [
        {"op": "close_chokepoint", "chokepoint": "strait", "periods": [5, 8]},
        {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
         "factor": 1.1, "periods": [2, 3]}]}
    plain = solver.solve(shock.apply(w, two_windows))
    absent = shock.solve_duration_surprise(w, two_windows)
    assert absent.total_cost == plain.total_cost, (
        "with no belief given the function must delegate BEFORE its "
        "one-ending rule can refuse anything")
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_duration_surprise(w, two_windows, 6)
    assert "end in the same month" in str(e.value)

    # ...but a PHASED shock — different starts, ONE ending — is one claim
    # and must be accepted (2022's embargo is this shape; the first cut
    # of the rule refused it). Believed to end at 6, the phase that only
    # starts at 7 is not believed in at all, and the world is caught out
    # at month 7 by BOTH.
    phased = {"name": "phased", "modifications": [
        {"op": "close_chokepoint", "chokepoint": "strait", "periods": [5, 8]},
        {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
         "factor": 1.1, "periods": [7, 8]}]}
    assert shock.physical_window(w, phased) == (5, 8)
    believed = shock._believed(phased, 6, 12)
    assert [m["periods"] for m in believed["modifications"]] == [[5, 6]]
    caught = shock.solve_duration_surprise(w, phased, 6)
    twin = solver.solve(shock.apply(w, phased))
    assert caught.learned_at == 7
    assert caught.total_cost >= twin.total_cost - 1e-6

    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_duration_surprise(w, _TOY_CLOSURE, 4)
    assert "before it" in str(e.value)
    with pytest.raises(shock.ScenarioError):
        shock.solve_duration_surprise(w, _TOY_CLOSURE, 13)
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_duration_surprise(w, _TOY_CLOSURE, 6, announced=6)
    assert "announced" in str(e.value)
    # an authorisation is NEWS, not physics: a scenario made only of one
    # has no duration to be wrong about
    only_news = {"name": "release only", "modifications": [
        {"op": "authorize_drawdown", "node": "C", "commodity": "crude_oil",
         "store": "tank", "volume": 5.0, "from": 3}]}
    with pytest.raises(shock.ScenarioError) as e:
        shock.solve_duration_surprise(_clock_toy(periods=12), only_news, 6)
    assert "nothing physical" in str(e.value)


def test_post_learning_prices_are_the_derivative_under_a_wrong_duration():
    """THE PRICE IDENTITY, RE-VERIFIED LIVE (M66's checkpoint). From the
    learning month on, a month's dual must BE the cost of one more tonne
    there — measured by rebuilding the truth's tail from the stitched
    path's own seam, bumping that month's demand, and re-solving. The
    bump rides WITH the information structure (M34's rule): a
    post-learning bump is revealed at the learning, so the committed
    head must not see it. Tranched, so the M17 weighted-bound identity is
    what is on trial: a cut-off month prices at sum(share x value) =
    0.6 x 700 + 0.4 x 300 = 540, an open month at the freight, 5."""
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    w = _duration_toy(tranched=True)
    sol = shock.solve_duration_surprise(w, _TOY_CLOSURE, 6)
    L = sol.learned_at
    assert L == 7
    seam = {(r["node"], r["commodity"], r["store"]): r["closing"]
            for r in sol.stock_levels if r["month"] == L - 1}
    tail_world = shock._remaining_world(shock.apply(w, _TOY_CLOSURE), L, seam)
    base_tail = solver.solve(tail_world)
    price = {r["month"]: r for r in sol.period_prices if r["node"] == "C"}
    step = 0.01
    for month, expected in ((7, 540.0), (8, 540.0), (10, 5.0)):
        local = month - (L - 1)
        bumped = shock.apply(tail_world, {"name": "bump", "modifications": [
            {"op": "scale_demand", "node": "C", "commodity": "crude_oil",
             "factor": 1.0 + step, "periods": [local, local]}]})
        measured = ((solver.solve(bumped).total_cost - base_tail.total_cost)
                    / (step * price[month]["demand"]))
        rec = price[month]
        assert rec["price"] == pytest.approx(
            rec["dual"] + rec["shortage_bound_dual"], abs=1e-9)
        assert rec["price"] == pytest.approx(expected, abs=1e-6)
        assert measured == pytest.approx(rec["price"], abs=1e-4), (
            f"month {month}: the reported price is {rec['price']:.4f} but "
            f"one more tonne there measurably costs {measured:.4f}")


def test_a_wrong_duration_is_never_cheaper_than_its_same_window_twin():
    """THE THEOREM ON THE DURATION AXIS, on the real dataset, with the
    HONEST DENOMINATOR baked into the assertion: a wrong belief is
    compared against the foresight solve of the SAME TRUE WINDOW. The
    stitched plan is feasible for that LP, so it can never be cheaper —
    a negative regret is the instrument, never the model.

    And the structured data must survive the stitch: `shortages` is the
    sum of `shortage_detail`, the annual price is dual + bound dual, and
    the bound dual is the share-weighted sum of the tranche bound duals
    (M17) — NON-TRIVIALLY, which is asserted, because an identity
    between zeros proves nothing. This is the test that would catch the
    new per-month tranche records going wrong."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    assert shock.physical_window(world, scn) == (3, 6), (
        "the frozen 2026 window moved — re-read M26 before this test")
    fore = solver.solve(shock.apply(world, scn))

    regrets = {}
    for believed in (5, 7):
        sol = shock.solve_duration_surprise(world, scn, believed)
        regrets[believed] = sol.total_cost - fore.total_cost
        assert regrets[believed] >= -1e-6, (
            f"believing month {believed} came out CHEAPER than knowing "
            f"the truth by {-regrets[believed]:.6f}. The stitched plan is "
            "feasible for the truth's LP, so this is the instrument.")
        assert sol.learned_at == min(believed, 6) + 1
        assert sum(sol.period_costs) == pytest.approx(sol.total_cost,
                                                      abs=1e-6)
        agg = {(s["node"], s["commodity"]): s["volume"]
               for s in sol.shortages}
        det, bound = {}, {}
        for d in sol.shortage_detail:
            key = (d["node"], d["commodity"])
            det[key] = det.get(key, 0.0) + d["unmet"]
            bound[key] = bound.get(key, 0.0) + d["share"] * d["bound_dual"]
        for key, v in det.items():
            assert v == pytest.approx(agg.get(key, 0.0), abs=1e-9)
        for key in agg:
            assert key in det, f"{key} is short but has no tranche rows"
        for p in sol.prices:
            assert p["price"] == pytest.approx(
                p["dual"] + p["shortage_bound_dual"], abs=1e-9)
            key = (p["node"], p["commodity"])
            if key in bound:
                assert bound[key] == pytest.approx(
                    p["shortage_bound_dual"], abs=1e-9)
        if believed == 5:
            assert any(abs(v) > 1e-6 for v in bound.values()), (
                "no tranche bound priced anywhere in a year that went "
                "short — the bound identity above was checked on zeros")

    # M65's measured DIRECTION: at the true event, too short still costs
    # more than too long. The factor of ten went at M97, when the US
    # reserve began filling for the true event and too long started to
    # strand demand as well; test_the_duration_backtest_direction_holds
    # carries the mechanism, and M67's scorecard the figures.
    assert regrets[5] > regrets[7] > 0


def test_the_duration_belief_composes_with_the_announcement():
    """Onset surprise and duration surprise are two parameters of ONE
    question. A belief equal to the truth must reduce to the shipped
    `solve_surprise` BIT-EXACT at a late announcement (it is a
    delegation), and a wrong belief at that announcement can never be
    cheaper than its same-window, SAME-ANNOUNCEMENT twin — the
    like-with-like rule with both of its axes."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    if solver.periods_of(world) < 2:
        pytest.skip("no clock in the dataset yet")
    scn = _hormuz_scn()
    twin = shock.solve_surprise(world, scn, 2)
    same = shock.solve_duration_surprise(world, scn, 6, announced=2)
    assert same.total_cost == twin.total_cost, "must be BIT-exact"
    assert same.announced == 2 and same.learned_at is None

    wrong = shock.solve_duration_surprise(world, scn, 7, announced=2)
    assert wrong.total_cost - twin.total_cost >= -1e-6
    marks = {(r["pre_announcement"], r["believed_duration"])
             for r in wrong.period_prices}
    assert marks == {(True, False), (False, True), (False, False)}, (
        "a late-announced wrong belief has THREE kinds of month: "
        "believed-baseline, believed-duration, and known")


def test_the_duration_backtest_direction_holds():
    """M67's scorecard, ARMED — re-measured live, never trusted (M64's
    rule: something has to check that an artifact still means what it
    says). Four things, in the order they would hurt:

    (1) THE RECORD STILL DESCRIBES THIS WORLD: the recorded twin bill and
        the two headline regrets are re-solved and must match.
    (2) THE MECHANISM (restated at M97; it read "more than 10 to 1").
        Too short strands demand. Too long costs only RENT while the US
        reserve still has room to store more, and strands demand too once
        it is full, because then expecting another month means holding oil
        back. The netted oil ledger fills the tank for the TRUE event, so
        18 to 1 became 1.7 to 1. The record keeps both sides of the line: a
        month shorter and too long is rent again, a month longer and it is
        the dearer mistake.
    (3) THE LIKE-WITH-LIKE TRIPWIRE, this phase's easiest arithmetic
        error. Against its SAME-TRUE-WINDOW twin a too-long belief has a
        positive regret (the theorem). Against the foresight solve of the
        BELIEVED window — a different event — the same run comes out
        NEGATIVE: "being wrong is cheaper than knowing". The two must
        stay on opposite sides of zero and far apart, the way
        `test_the_2026_timed_backtest_direction_holds` keeps M26's two
        figures from quietly merging. A tripwire firing is a
        STOP-and-report, never a band to widen.
    (4) WHAT THE RECORD SAYS ABOUT ITSELF: 2022 strands nothing (the
        no-scarcity caveat, a third instrument), and every bracket held.
        The exchange rate now DOES admit one number, which this docstring
        said would be a finding to read. Read at M97: the first month of
        onset warning lost used to cost little (966 of 14,480 for two),
        because the other month could build nearly all the stock needed.
        Now each month of warning is used to its limit, about 27 Mt built,
        so both kinds of warning cost about the same per month lost."""
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    path = ROOT / "snapshots" / "duration_scorecard.json"
    if not path.exists():
        pytest.skip("snapshots/duration_scorecard.json arrives at M67")
    rec = json.loads(path.read_text(encoding="utf-8"))
    scn = _hormuz_scn()

    curve = rec["hormuz_2026"]["curves"]["announced_1"]
    rows = {r["believed_end"]: r for r in curve["rows"]}
    twin = solver.solve(shock.apply(world, scn))
    assert curve["twin_cost"] == pytest.approx(twin.total_cost, rel=1e-9), (
        f"the scorecard's foresight twin is {curve['twin_cost']:,.3f} "
        f"where this world solves to {twin.total_cost:,.3f}. It is stale "
        "— regenerate it with python tools/m67_duration.py")
    live, short = {}, {}
    for believed in (5, 7):
        sol = shock.solve_duration_surprise(world, scn, believed)
        live[believed] = sol.total_cost - twin.total_cost
        short[believed] = sum(s["volume"] for s in sol.period_shortages)
        assert rows[believed]["regret"] == pytest.approx(
            live[believed], rel=1e-6, abs=1e-6)

    assert live[5] > live[7] > 0
    spr = next(s for s in world.node("united_states").stores_of("crude_oil")
               if s.label == "spr")
    eve = next(r["closing"] for r in twin.stock_levels
               if r["node"] == "united_states" and r["store"] == "spr"
               and r["month"] == 2)
    # READ AT M101, as the message this assertion carried asked. It said
    # the reserve was FULL on the eve of the true event (97.41 Mt), which
    # was M97's reason a too-long belief strands people. With 41 Mt a year
    # more oil able to leave the Gulf without the strait, the foreseen plan
    # fills it to 92.05 and leaves room. A too-long belief still strands
    # people (4.83 Mt, from 8.83) and the ratio is 2.8 to 1 (from 1.7), so
    # "both mistakes strand people" stands and is asserted just below; the
    # full reserve is no longer the reason. Why it still strands is not
    # measured.
    assert eve <= spr.capacity + 1e-6
    already = sum(s["volume"] for s in twin.period_shortages)
    assert short[5] > short[7] > already + 1.0
    cases = rec["sensitivity"]["cases"]
    shorter, longer = cases["window_-1_month"], cases["window_+1_month"]
    assert shorter["long_extra_unmet_mt"] < 1e-6 and shorter["asymmetry"] > 10
    assert longer["long_extra_unmet_mt"] > 1.0 and longer["asymmetry"] < 1
    head = rec["hormuz_2026"]["headline"]
    assert head["one_month_short"] == pytest.approx(live[5], rel=1e-6)
    assert head["one_month_long"] == pytest.approx(live[7], rel=1e-6)

    believed_world = solver.solve(shock.apply(world,
                                              shock._believed(scn, 7, 12)))
    wrong = (twin.total_cost + live[7]) - believed_world.total_cost
    pair = rec["like_with_like_pair"]
    assert pair["difference_against_the_BELIEVED_window_foresight"] == \
        pytest.approx(wrong, rel=1e-6)
    assert live[7] > 0 > wrong, (
        "the honest twin and the believed-window twin have stopped "
        "disagreeing about the SIGN of a too-long belief. STOP and read "
        "it — do not widen anything.")
    assert live[7] - wrong > 500, (
        f"the two denominators are only {live[7] - wrong:.1f} apart; "
        "they answer different questions and must not quietly merge")

    assert rec["bracket_holds_everywhere"] is True
    assert rec["spr_2022"]["largest_unmet_mt"] < 1e-6
    assert rec["spr_2022"]["largest_regret"] < 0.01 * live[5]
    ex = rec["exchange_rate"]
    ratios = ex["cost_ratio_continuation_over_onset_by_months_lost"]
    # READ AT M101: False again (it was True at M97, False before). A
    # month of continuation warning is worth 0.98 of a month of onset
    # warning read at one month and 0.77 read at two: spread 1.28. So
    # "about the same per month" holds at one month only, and the shape is
    # the finding once more, as M67 first said.
    assert ex["admits_one_number"] is False
    assert 0.5 < min(ratios.values()) and max(ratios.values()) < 1.05
    assert max(ratios.values()) / min(ratios.values()) == pytest.approx(
        ex["ratio_spread_across_read_points"])
    assert rec["sensitivity"]["sign_flips"] == ["window_+1_month"]


# ---------------------------------------------------------------------------
# M76 — the switchable sweep still brackets the committed scorecards
# ---------------------------------------------------------------------------
def test_the_switchable_sweep_still_brackets_the_scorecards():
    """M76's sweep (`snapshots/switchable_sweep.json`, tools/m76_sweep.py)
    re-measures every headline that rests on the LNG `switchable`
    stop-price at the sourced band's floor, the carried value and the
    ceiling — the M71 guard's twin. Pinned:

      * the sweep's band is the band the dataset carries (the staged
        band until M77 lands it on the leaf; the leaf's thereafter) and
        its carried column is the dataset's carried value;
      * the carried column agrees with the committed scorecard that
        measured each headline;
      * the throttled 2026 event's unmet does NOT move with the value
        (the ceiling pins the total — M14/M26), and the induced
        shortage prices at the value itself in every column (M17 drops
        the cheapest-to-lose buyers at their own stop-price);
      * the shocked bills are MONOTONE in the value.

    NOT pinned: which headlines are robust (the implied fear's
    robustness was M76's finding, recorded in DATA_NOTES, not a law; at
    M97 it moves, 0.114 to 0.094 across the band).
    A firing is a STOP-and-report; "band" is the sourced interval on a
    value, never a tolerance on a test."""
    card = ROOT / "snapshots" / "switchable_sweep.json"
    if not card.exists():
        pytest.skip("M76 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))
    world = _world_or_skip()

    values, bands = set(), set()
    for n in world.nodes:
        for t in (n.tranches or {}).get("lng", []):
            if t["label"] == "switchable":
                values.add(round(t["value"], 6))
                b = t.get("band")
                if b:
                    bands.add((b.get("floor"), b.get("ceiling")))
    assert len(values) == 1, "the switchable values no longer agree across nodes"
    assert round(stored["band"]["carried"], 6) in values, (
        "the sweep's carried column is not the dataset's carried value — "
        "regenerate the sweep")
    if bands:
        (floor, ceiling), = bands
        assert stored["band"]["floor"] == floor and stored["band"]["ceiling"] == ceiling, (
            "the sweep's band is not the leaf's band — regenerate the sweep")
    else:
        staged = ROOT / "data" / "m76_staging" / "switchable_band.json"
        if staged.exists():
            b = json.loads(staged.read_text(encoding="utf-8"))["band"]
            assert stored["band"]["floor"] == b["floor"] and stored["band"]["ceiling"] == b["ceiling"]

    by = {h["headline"]: h for h in stored["headlines"]}
    for name, h in by.items():
        chk = h.get("carried_cross_check") or {}
        if chk.get("committed") is not None:
            assert chk["agrees"], (
                f"the sweep's carried column for '{name}' reads "
                f"{h['values']['carried']} against the committed "
                f"{chk['committed']} in {chk['generator_record']} — the sweep "
                "describes a world that is gone; regenerate it")

    unmet = by["2026 contested: unmet (Mt)"]["values"]
    assert max(unmet.values()) - min(unmet.values()) < 1e-6, (
        "the throttled event's unmet moved with the switchable value; the "
        "ceiling is meant to pin the total")
    price = by["M62 induced shortage price (/t)"]["values"]
    cols = stored["columns"]
    for c, v in price.items():
        if v is None:
            # M86.5: no induced shortage on the netted LNG ledger, so
            # there is no price to read; the M62 scorecard says so.
            continue
        assert v == pytest.approx(cols[c], abs=0.5), (
            f"the induced shortage prices at {v} in the {c} column where the "
            f"value is {cols[c]} — a different set of buyers was dropped")
    for name in ("hormuz_2026 bill", "hormuz_closed bill"):
        assert by[name]["monotone_in_value"], f"{name} is no longer monotone in the value"


# ---------------------------------------------------------------------------
# M71 — the stop-price sweep still brackets the committed scorecards
# ---------------------------------------------------------------------------
def test_the_stop_price_sweep_still_brackets_the_scorecards():
    """M71's sweep (`snapshots/stop_price_sweep.json`, tools/m71_sweep.py)
    re-measures every headline that rests on the crude `inelastic core`
    stop-price at the band's floor, the carried value and the ceiling.
    It is a data product, and a data product that drifts from the world
    reads as measurement while being memory (M64's lesson), so this pins:

      * the sweep's band IS the dataset's band — floor, ceiling and the
        carried value read off the leaf, never a tool constant;
      * the CARRIED column agrees with the committed scorecard that
        measured each headline (the cross-check the sweep records);
      * the one world deep enough to cut into the core, `hormuz_closed`,
        has a bill MONOTONE in the value and an unmet that does NOT move
        (the number prices a fixed shortfall — M69's preview, measured);
      * the headlines the kickoff named — M67's regrets, M62's premium,
        the baseline bill — are ROBUST across the band, because the core
        never binds in a world without a crude shortage (M64's depth
        rule).

    NOT pinned: any figure's value, or which way a bracketed headline
    leans. A firing is a STOP-and-report: regenerate the sweep and read
    which side moved, never widen the band — "band" here is the sourced
    interval on a value, not a tolerance on a test."""
    card = ROOT / "snapshots" / "stop_price_sweep.json"
    if not card.exists():
        pytest.skip("M71 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))
    world = _world_or_skip()

    bands, values = set(), set()
    for n in world.nodes:
        for t in (n.tranches or {}).get("crude_oil", []):
            if t["label"] == "inelastic core":
                b = t.get("band") or {}
                bands.add((b.get("floor"), b.get("ceiling")))
                values.add(round(t["value"], 6))
    assert len(bands) == 1 and len(values) == 1, (
        "the crude cores no longer carry one band and one value")
    (floor, ceiling), = bands
    sb = stored["band"]
    assert sb["floor"] == floor and sb["ceiling"] == ceiling, (
        f"the sweep's band ({sb['floor']}, {sb['ceiling']}) is not the "
        f"dataset's ({floor}, {ceiling}) — regenerate the sweep")
    assert round(sb["carried"], 6) in values, (
        "the sweep's carried column is not the dataset's carried value")

    by = {h["headline"]: h for h in stored["headlines"]}
    for name, h in by.items():
        chk = h.get("carried_cross_check") or {}
        if chk.get("committed") is not None:
            assert chk["agrees"], (
                f"the sweep's carried column for '{name}' reads "
                f"{h['values']['carried']} against the committed "
                f"{chk['committed']} in {chk['generator_record']} — the "
                "sweep describes a world that is gone; regenerate it")

    closed = by["hormuz_closed bill"]["values"]
    assert closed["floor"] < closed["carried"] < closed["ceiling"], (
        "hormuz_closed's bill is no longer monotone in the core value — "
        "the one world where the core binds has stopped pricing it")
    unmet = by["hormuz_closed unmet_mt"]["values"]
    assert max(unmet.values()) - min(unmet.values()) < 1e-6, (
        "hormuz_closed's unmet moved with the core value; it is meant to "
        "price a FIXED shortfall (M69's preview), so the value has started "
        "changing WHAT goes short rather than what it costs — read it")

    for name in ("baseline bill", "hormuz_2026 bill", "hormuz_2026 unmet_mt",
                 "M67 one_month_short regret", "M67 one_month_long regret",
                 "M62 pooling premium"):
        assert by[name]["robust"], (
            f"'{name}' is now BRACKETED by the core's band "
            f"({by[name]['values']}); M71 measured it robust because the "
            "core never binds in a world without a crude shortage. If it "
            "binds now, that world has started going short of crude — "
            "a finding, not a re-pin")


# ---------------------------------------------------------------------------
# M70 — a banded value sits inside its band; an overland ceiling is a product
# ---------------------------------------------------------------------------
def test_a_banded_value_sits_inside_its_band():
    """M69 found the crude core's stop-price has never been observed and
    landed it as a BAND: a sourced floor (2011's $111.26 Brent x 7.33 =
    815.5, with world demand growing) and a derived ceiling (the 1980 oil
    burden, 6.80% of world GDP, at 2025 income: 1,548.8). The human chose
    the carried value (1,096.6, the equal-burden anchor) at the M69 stop.
    The band rides ON the leaf so the M71 sweep reads it from data, and
    this pins three things: every banded value is inside its band; the
    floor is the registry's own figure and not a recollection restated;
    and the crude core still carries one (losing it would make the sweep
    describe a band the dataset no longer states)."""
    world = _world_or_skip()
    banded = []
    for n in world.raw["nodes"]:
        for comm, tlist in (n.get("tranches") or {}).items():
            for t in tlist:
                band = t.get("band")
                if band is None:
                    continue
                value = t["value"]["value"]
                banded.append((n["id"], comm, t["label"]))
                assert band["floor"] < value < band["ceiling"], (
                    f"{n['id']} {comm} {t['label']!r}: value {value} is "
                    f"outside its band [{band['floor']}, {band['ceiling']}]")
                assert "derived" in str(band.get("ceiling_src", "")), (
                    "the ceiling is DERIVED and must say so")
                if (comm, t["label"]) == ("crude_oil", "inelastic core"):
                    assert band["floor"] == pytest.approx(111.26 * 7.33, abs=0.05), (
                        "the crude floor must be the sourced 2011 Brent x 7.33 "
                        "(eia_tie_4550), not a restated recollection")
                    assert band.get("floor_src") == "eia_tie_4550"
                elif (comm, t["label"]) == ("lng", "switchable"):
                    # M77: the switching range at the 2025 Newcastle price
                    # between the IEA's efficiency ends (gas 50%, coal 42% /
                    # 35%) — both ends DERIVED from fetched inputs, the
                    # arithmetic in data/m76_staging/switchable_band.json
                    assert band["floor"] == pytest.approx(262.61, abs=0.01)
                    assert band["ceiling"] == pytest.approx(315.13, abs=0.01)
                    assert str(band.get("floor_src", "")).startswith("derived:iea_coal_2025")
                else:
                    raise AssertionError(
                        f"{n['id']} {comm} {t['label']!r} carries a band this "
                        "test does not know — add its rule here")
    cores = [b for b in banded if b[2] == "inelastic core" and b[1] == "crude_oil"]
    # M97: ukraine and east_africa refine nothing, so they have no crude
    # demand to split into tranches. Every node that does must carry it.
    buyers = [n.id for n in world.nodes
              if n.consumption.get("crude_oil", 0.0) > 0]
    assert len(buyers) == 29
    assert sorted(b[0] for b in cores) == sorted(buyers), (
        f"{len(cores)} crude inelastic-core tranches carry a band where "
        f"{len(buyers)} nodes buy crude — one global block, one band")
    switch = [b for b in banded if b[2] == "switchable" and b[1] == "lng"]
    assert len(switch) == 4, (
        f"{len(switch)} LNG switchable tranches carry a band; all 4 did at "
        "M77 — one Asian block, one band")


def test_an_overland_ceiling_is_a_real_capacity_times_a_modelled_share():
    """M70: the four corridors the human narrowed as a set at M69's stop
    carry the M8 product on the edge — `capacity = capacity_real x
    modelled_share` — with the share DERIVED from observed throughput by
    commodity (DATA_NOTES M69 (f)) and argued at the edge. The loader
    checks the product; this pins the set: exactly these four, every share
    a fraction with its reasoning, the Canada-US lane commodity-matched at
    1.0, and no sea lane carrying a share at all."""
    world = _world_or_skip()
    raw_edges = {e["id"]: e for e in world.raw["edges"]}
    narrowed = {e.id: e for e in world.edges
                if e.mode == "overland" and e.modelled_share < 1.0}
    assert set(narrowed) == {"caspian__china", "caspian__europe_med",
                             "caspian__turkey", "russia__china"}, (
        f"the narrowed set is {sorted(narrowed)}; it moves as a SET "
        "(M58.9) or not at all")
    for eid, e in narrowed.items():
        assert 0.0 < e.modelled_share < 1.0
        assert e.capacity == pytest.approx(e.capacity_real * e.modelled_share,
                                           abs=1e-6)
        rs = raw_edges[eid]["modelled_share"]
        assert rs.get("src") == "derived" and rs.get("note"), (
            f"{eid}: modelled_share carries no reasoning — it is the "
            "number that decides how much crude and grain a corridor can "
            "take, and it must say what it was derived from")
    cu = next(e for e in world.edges if e.id == "canada__united_states")
    assert cu.modelled_share == 1.0 and cu.capacity == cu.capacity_real
    for e in world.edges:
        if e.mode != "overland":
            assert e.modelled_share == 1.0, (
                f"{e.id} is a {e.mode} lane with a share — the ocean is not "
                "the constraint and a pipeline's ceiling is its own")


# ---------------------------------------------------------------------------
# M73 — the `risk` parameter on the hedge, as probed at M72
# ---------------------------------------------------------------------------
def _risk_fixture():
    """A two-branch real-world question small enough for a test: the 2026
    timed scenario at p = 0.2, branch month 3. Each hedge is a few
    seconds; the tests below share this and solve as little as they
    can."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    if solver.periods_of(world) < 3:
        pytest.skip("the hedge needs a clock")
    scn = _hormuz_scn()
    branches = [{"probability": 0.8, "scenario": None},
                {"probability": 0.2, "scenario": scn}]
    return world, shock, scn, branches


def _risk(alpha, weight):
    return {"measure": "cvar", "alpha": alpha, "weight": weight}


def test_a_zero_risk_weight_delegates_to_the_plain_hedge():
    """M73: weight 0 IS the plain hedge — the CVaR columns are never
    emitted (a free eta with no cost would hand the tie-break an
    unbounded second LP), so the delegation is literal and bit-exact,
    the S = 1 and believed_end = None precedent."""
    world, shock, scn, branches = _risk_fixture()
    plain = shock.solve_hedged(world, branches, 3)
    zero = shock.solve_hedged(world, branches, 3, risk=_risk(0.9, 0.0))
    assert zero.risk is None
    assert zero.total_cost == plain.total_cost
    assert zero.expected_cost == plain.total_cost
    assert [b["effective_weight"] for b in zero.branches] == [0.8, 0.2]
    assert sorted((r["edge"], r["commodity"], r["direction"], r["month"],
                   r["volume"]) for r in zero.period_flows) == \
        sorted((r["edge"], r["commodity"], r["direction"], r["month"],
                r["volume"]) for r in plain.period_flows)


def test_a_two_branch_risk_averse_hedge_is_the_plain_hedge_at_p_prime():
    """M72's theorem, test-armed on the real world: with two futures the
    risk-averse hedge is the plain hedge at the relabelled probability
    p' = p + l (1 - p) (the tail inside the event, a >= 1 - p) — the same
    OBJECTIVE and the same world LNG seam. Flows are not compared: the
    CVaR columns change the column set the tie-break canonicalises, so a
    tied tank may differ (M72 measured japan's doing exactly that at a
    penalty of 0.0)."""
    world, shock, scn, branches = _risk_fixture()
    m40 = _module_or_skip("tools.m40_fear", "M40")
    lam, p = 0.5, 0.2
    pp = p + lam * (1 - p)
    ra = shock.solve_hedged(world, branches, 3, risk=_risk(0.9, lam))
    plain = shock.solve_hedged(world, [
        {"probability": 1 - pp, "scenario": None},
        {"probability": pp, "scenario": scn}], 3)
    assert ra.total_cost == pytest.approx(plain.total_cost, rel=1e-9), (
        "with two branches a risk weight must be a relabelling of the "
        "fear (M72's theorem) — the objectives differ, so either the "
        "CVaR assembly or the closed form is wrong")
    assert m40.world_seam(ra)[0] == pytest.approx(m40.world_seam(plain)[0],
                                                  abs=1e-6)
    assert [round(b["effective_weight"], 9) for b in ra.branches] == \
        [round(1 - pp, 9), round(pp, 9)]
    assert ra.branches[1]["in_tail"] and not ra.branches[0]["in_tail"]


def test_the_minimax_corner_is_the_worst_branch():
    """l = 1 with the tail narrower than the smallest branch is the
    worst branch alone: the objective equals the dearest realised cost,
    and CVaR equals the objective."""
    world, shock, scn, branches = _risk_fixture()
    corner = shock.solve_hedged(world, branches, 3, risk=_risk(0.99, 1.0))
    worst = max(b["realized_cost"] for b in corner.branches)
    assert corner.total_cost == pytest.approx(worst, rel=1e-9)
    assert corner.cvar == pytest.approx(worst, rel=1e-9)
    assert corner.branches[1]["effective_weight"] == pytest.approx(1.0, abs=1e-9)


def test_risk_aversion_raises_the_expected_bill_and_lowers_the_tail():
    """The two monotone theorems (M72 B2/D4): the risk-neutral plan is
    feasible for the risk-averse programme and optimal for E, so E can
    only rise with l; and the risk-averse plan is optimal for the
    blended objective, so CVaR can only fall."""
    world, shock, scn, branches = _risk_fixture()
    neutral = shock.solve_hedged(world, branches, 3)
    averse = shock.solve_hedged(world, branches, 3, risk=_risk(0.9, 0.5))
    assert averse.expected_cost >= neutral.expected_cost - 1e-6, (
        "a risk-averse plan beat the risk-neutral one on the expected "
        "bill, which the feasibility argument forbids")
    n_cvar = shock._cvar_of([b["realized_cost"] for b in neutral.branches],
                            [b["probability"] for b in neutral.branches], 0.9)
    assert averse.cvar <= n_cvar + 1e-6, (
        "the risk-averse plan has a worse tail than the risk-neutral one")
    assert averse.total_cost == pytest.approx(
        0.5 * averse.expected_cost + 0.5 * averse.cvar, rel=1e-9), (
        "the objective is not the blend it claims to be")


def test_effective_weights_are_a_probability_and_tails_normalise():
    """w_s = (1 - l) p_s + mu_s sums to 1 and is non-negative; the
    normalised tail weights mu_s / l sum to 1; in_tail follows them."""
    world, shock, scn, branches = _risk_fixture()
    averse = shock.solve_hedged(world, branches, 3, risk=_risk(0.9, 0.5))
    w = [b["effective_weight"] for b in averse.branches]
    tw = [b["tail_weight"] for b in averse.branches]
    assert sum(w) == pytest.approx(1.0, abs=1e-9) and min(w) >= -1e-12
    assert sum(tw) == pytest.approx(1.0, abs=1e-9) and min(tw) >= -1e-12
    assert all(b["in_tail"] == (b["tail_weight"] > 1e-9)
               for b in averse.branches)
    assert averse.eta is not None and averse.risk == _risk(0.9, 0.5)


def test_a_risk_averse_branch_price_obeys_the_identity_under_its_weight():
    """Each branch's conditional prices are its duals divided by its
    EFFECTIVE weight (M72 B3, exact against the reweighted hedge). Two
    things pinned: M17's identity term for term inside every branch
    detail, and the event branch's determinate prices equal to the same
    branch's in the plain hedge at the effective weights."""
    world, shock, scn, branches = _risk_fixture()
    lam = 0.5
    ra = shock.solve_hedged(world, branches, 3, risk=_risk(0.9, lam))
    w = [b["effective_weight"] for b in ra.branches]
    rew = shock.solve_hedged(world, [
        {"probability": w[0], "scenario": None},
        {"probability": w[1], "scenario": scn}], 3)
    for name, det in ra.branch_detail.items():
        for r in det.prices:
            assert r["price"] == pytest.approx(
                r["dual"] + r["shortage_bound_dual"], abs=1e-9), (
                f"{name}: a branch price is no longer the sum of its "
                "two duals")
    event = ra.branches[1]["name"]
    a = {(r["node"], r["commodity"]): r for r in ra.branch_detail[event].prices}
    b = {(r["node"], r["commodity"]): r for r in rew.branch_detail[event].prices}
    checked, differ = 0, {}
    for k, ra_r in a.items():
        rw_r = b.get(k)
        if rw_r is None or not (ra_r["determinate"] and rw_r["determinate"]):
            continue
        if ra_r["price"] == pytest.approx(rw_r["price"], abs=1e-6):
            checked += 1
        else:
            differ[k] = (ra_r["price"], rw_r["price"])
    # M93: argentina's grain came back 3.5143 against 3.4996. A tonne more
    # costs 3.5143 and a tonne less saves 3.4996, so both are the price: it
    # is a kink and the two programmes report opposite ends. A wrong WEIGHT
    # would move every price, so at most a couple may differ, and each must
    # lie inside its own measured range.
    # M105: five differ, all grain, each inside its own measured range
    # (checked below). M94.5 had already measured that every grain price is
    # a range once months are locked in, so "at most two" was a count of
    # how many kinks happened to show, not a rule. What a wrong weight
    # would do is move oil and gas prices, which have no such ranges.
    assert checked > 10 and all(com == "grain" for _n, com in differ), (
        f"{len(differ)} conditional prices differ from the reweighted "
        f"hedge's, and not all are grain: {sorted(differ)} — the duals "
        "were divided by the wrong weight")
    assert len(differ) <= 8
    T = world.periods
    for (node, com), pair in differ.items():
        demand = sum(world.node(node).consumption_in(com, m)
                     for m in range(3, T + 1)) / T
        ends = []
        for sign in (-1, 1):
            f = 1 + sign * 0.01 / demand
            nudged = shock.solve_hedged(world, [
                {"probability": w[0], "scenario": None},
                {"probability": w[1], "scenario": {
                    **scn, "modifications": scn["modifications"] + [
                        {"op": "scale_demand", "node": node, "commodity": com,
                         "factor": f, "periods": [3, T]}]}}], 3)
            ends.append((nudged.total_cost - rew.total_cost)
                        / ((f - 1) * demand) / w[1])
        assert all(ends[0] - 1e-3 <= p <= ends[1] + 1e-3 for p in pair), (
            f"{node} {com}: prices {pair} are not both inside the measured "
            f"range {ends}")


def test_the_risk_parameter_is_validated_in_plain_english():
    world, shock, scn, branches = _risk_fixture()
    for bad, needle in ((_risk(1.0, 0.5), "alpha"), (_risk(0.9, 1.5), "weight"),
                        (_risk(0.9, -0.1), "weight"),
                        ({"measure": "variance", "alpha": 0.9, "weight": 0.5},
                         "measure"), ("cvar", "mapping")):
        with pytest.raises(shock.ScenarioError, match=needle):
            shock.solve_hedged(world, branches, 3, risk=bad)


def test_the_risk_parameter_lives_on_the_question_not_the_world():
    """A risk preference is a parameter of the QUESTION (the M34/M38/M66
    precedent): solve() keeps its one argument, the op vocabulary is
    untouched, and the hedge's signature names `risk` with a default of
    None so every existing caller is unchanged."""
    import inspect
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    assert set(inspect.signature(solver.solve).parameters) == {"world"}
    assert len(shock.VALID_OPS) == 8
    sig = inspect.signature(shock.solve_hedged)
    assert "risk" in sig.parameters and sig.parameters["risk"].default is None


def test_the_risk_scorecard_direction_holds():
    """M74's earned parts, pinned against the stored scorecard
    (`snapshots/risk_scorecard.json`; the identification curve is tens
    of minutes of solving and does not belong in a test run).

    What is pinned:
      * THE RELABELLING is exact — with two futures the risk-averse
        hedge equals the plain hedge at p' to the digit (M72's theorem,
        through the engine),
      * the SAME-SET denominator: every l row is a delta from the
        three-duration risk-neutral row, and that row holds the same
        seam as M40's two-branch hedge at p*,
      * the two monotone theorems on the ladder, and the seam at the
        FORESIGHT pre-build from l = 0.25 on, and at foresight of the
        LONGEST duration at l = 1 (M97),
      * the identification curve is downward-sloping and its p* end
        reads l = 0 by construction,
      * the insurance table's break-even sits below its row's p,
      * the ADDRESS is reported as a tie — japan's tanks fill under the
        CVaR columns, stay empty under the plain hedge at the same
        weights, and M72's cap penalties are 0.0.

    NOT pinned: any curve value, the premium, or which tank holds what.
    A firing is a STOP-and-report: if japan's capped penalty is ever
    positive, the objective has started choosing the address and M61's
    retirement is back on trial — read it, do not re-pin it."""
    card = ROOT / "snapshots" / "risk_scorecard.json"
    probe = ROOT / "snapshots" / "risk_probe.json"
    if not card.exists() or not probe.exists():
        pytest.skip("M74 has not been run yet")
    stored = json.loads(card.read_text(encoding="utf-8"))
    pr = json.loads(probe.read_text(encoding="utf-8"))

    a = stored["a_relabelling"]
    assert a["worst_relative_gap"] < 1e-9 and a["worst_seam_gap"] < 1e-4, (
        "with two futures a risk weight must relabel the fear exactly; "
        "the stored rows disagree with the plain hedge at p' — the CVaR "
        "assembly or the closed form has changed")

    b = stored["b_neutral_row"]
    assert b["two_branch_seam_at_p_star"] is not None
    # LOOSENED AT M86.5 (1e-3 -> 1.0 Mt), under M85's rule 1: the hedge
    # AT the implied fear is a knife edge, where one more stored tonne
    # pays for itself exactly, so world seam totals there differ by tie
    # and must not be quoted. The two seams read 3.881 and 4.569 on the
    # netted ledger. Whether that 0.69 Mt is the knife edge or a real
    # effect of the split is NOT measured, and is listed as open in
    # BUILDLOG M86.5.
    # OFF TRIAL AT M105, and M86.5's open question is answered: the gap is
    # REAL. Measured on the freight-by-cargo world either side of p*
    # (two-branch / three-duration, Mt at the seam): 3.88 / 1.10 at 0.9 p*,
    # 3.88 / 1.21 at 0.98, 4.99 / 1.60 at p*, 5.44 / 1.60 at 1.02, 6.11 /
    # 2.87 at 1.1, 6.13 / 5.15 at 1.3. A knife edge would close within a
    # hair of p*; this one is open across the whole neighbourhood. So M74's
    # "the seam responds to the event MASS, not its split" does not hold on
    # this world: split over three durations, the same fear stores less,
    # and reaches the two-future level only near 1.3 p*. Why is not
    # measured. What stands is M74's denominator rule: a risk-weight row is
    # compared only with the three-duration neutral row, never with M40's.
    assert b["seam_lng"] > 0 and b["seam_lng"] < b["two_branch_seam_at_p_star"] + 1.0

    ladder = stored["c_ladder"]
    for r0, r1 in zip(ladder, ladder[1:]):
        assert r1["expected"] >= r0["expected"] - 1e-6
        assert r1["cvar"] <= r0["cvar"] + 1e-6
    # M84: read from M60's record of THIS world, not from M72's dated
    # probe. The probe's 14.5258 belonged to the world before the GIIGNL
    # exports round; the foresight pre-build is 14.4588 now, and a dread
    # that buys "the foresight pre-build" must be checked against today's.
    fore = json.loads((ROOT / "snapshots" / "location_trial.json").read_text(
        encoding="utf-8"))["rows"]["a1_foresight"]["free_seam_total"]
    assert abs(stored["foresight_prebuild_mt"] - fore) < 1e-6, (
        "the risk scorecard was generated against a different foresight "
        "pre-build than location_trial.json now holds - regenerate "
        "tools/m60_probe.py and then tools/m74_risk.py, in that order")
    # RE-READ AT M86.5: the dread still buys the whole foresight
    # pre-build, but not by l = 0.25. On the netted ledger the seam
    # reads 10.47 at a quarter weight (90% of foresight's 11.62) and
    # reaches it at l = 0.75. M74 had already found the top of the
    # plateau carry-sensitive; it is weight-sensitive too.
    #
    # RE-READ AT M97: the ceiling was the wrong foresight. The ladder
    # dreads three durations, and at full weight the seam is 15.0274 Mt,
    # which is foresight of the LONGEST one (ends month 7) to the fourth
    # decimal; foresight of the event itself (11.6235) is reached at a
    # quarter weight. Until now the ladder stopped at the event's figure
    # and the two could not be told apart by this test. So: dread buys the
    # stock for the worst future it can see, solved live here.
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    longest = solver.solve(shock.apply(world, shock._believed(
        _hormuz_scn(), max(stored["event"]["durations_end_at"]),
        solver.periods_of(world))))
    worst = sum(r["closing"] for r in longest.stock_levels
                if r["month"] == 2 and r["commodity"] == "lng")
    for r0, r1 in zip(ladder, ladder[1:]):
        assert r1["seam_lng"] >= r0["seam_lng"] - 1e-6, (
            "a heavier dread stored LESS LNG at the seam")
    for r in ladder:
        assert r["seam_lng"] <= worst + 1e-3, (
            f"at l={r['l']} the dread stores {r['seam_lng']:.4f}, more "
            f"than foresight of the longest duration, {worst:.4f}")
        # RE-READ AT M101: by l = 0.5, not 0.25. With the missing pipes in,
        # the six-month future strands nobody (it was 1.54 Mt short), so a
        # quarter weight buys 10.47 Mt, which is M86.5's reading again; a
        # half weight buys 13.09, past foresight of the event itself.
        # RE-READ AT M105: by l = 0.75, and the top rung stops short of
        # the longest duration (13.09 against 15.03). Nothing about the
        # dread changed; the implied fear fell to 0.0745, under 1 - alpha,
        # so even at full weight a quarter of the effective weight stays
        # on the quiet future. The seam is the same staircase in the
        # weight on each event future it was at M101 (10.47 up to 0.14,
        # 13.09 from 0.18 to 0.26, 15.03 at 0.33); the rungs slid down it.
        if r["l"] >= 0.75:
            assert r["seam_lng"] >= fore - 1e-3, (
                f"at l={r['l']} the seam is {r['seam_lng']:.4f}, under the "
                f"foresight pre-build {fore:.4f} M60 measured")
        if r["l"] == 1.0 and r["effective_weights"][0] < 0.01:
            # only when the whole weight is on the event futures
            assert abs(r["seam_lng"] - worst) < 1e-3
        assert r["tail_identity_residual"] < 1e-6

    d = stored["d_curve"]
    ls = [c["implied_l"] for c in d["l_at_p"] if c["implied_l"] is not None]
    assert all(x >= y - 1e-9 for x, y in zip(ls, ls[1:])), (
        "the identification curve is no longer downward-sloping in p")
    assert d["quoted"]["l_at_p_star"]["implied_l"] == 0.0

    e = stored["e_insurance"]
    assert e["premium_in_quiet_years"] > 0
    assert all(v > 0 for v in e["loss_avoided_by_branch"])
    assert e["break_even_p"] is not None and e["break_even_p"] < e["p"], (
        "break-even crossed the row's p — the feasibility theorem says "
        "this cannot happen")

    f = stored["f_address"]
    assert any(r["japan_seam"] > 0.5 for r in f["rows"]), (
        "japan's tanks no longer fill under the CVaR columns; the tie "
        "re-broke — not wrong, but M74's address paragraph is stale")
    # M84: the address is judged by what the CAP costs on the current
    # world, under both objectives - never by the level the plain hedge
    # happens to leave in japan, which is a tie-break outcome (it was 0.0
    # until M84 and 0.175 after, at a cap penalty of 3e-11 both times).
    caps = f["cap_penalty_on_this_world_by_l"]
    assert caps, "the scorecard carries no cap measurement of its own"
    for l, c in caps.items():
        for which in ("cvar_objective", "plain_hedge_at_effective_weights"):
            assert abs(c[which]) < 1e-6, (
                f"capping japan's tanks costs {c[which]} at l={l} "
                f"({which}): the objective has started CHOOSING the "
                "address, and M61's retirement is on trial — read it, do "
                "not re-pin it")
        assert abs(c["seam_lng_free"] - c["seam_lng_capped"]) < 1e-3, (
            "the cap changed HOW MUCH is held, not only where")


def test_the_readme_quotes_the_scorecards():
    """THE M62.5 RULE, applied to the front door (M82). The README quotes
    measured figures, and a README is exactly the kind of place a figure
    goes stale: nobody re-reads it after a data round. So each quoted
    figure is FORMATTED HERE from the committed scorecard that measured
    it, and the resulting string must appear on the page.

    If this fires after a data round, the scorecard moved and the page
    did not: re-read the sentence against the scorecard and update the
    README. Never edit a scorecard to match the page, and never delete
    the figure from this test to make it pass."""
    readme = ROOT / "README.md"
    if not readme.exists():
        pytest.skip("README.md arrives at M82")
    page = readme.read_text(encoding="utf-8")
    snap = ROOT / "snapshots"

    def card(name):
        path = snap / name
        if not path.exists():
            pytest.skip(f"snapshots/{name} is missing")
        return json.loads(path.read_text(encoding="utf-8"))

    h26 = card("hormuz_2026_scorecard.json")
    ref = h26["reference_conclusions"]
    obs = h26["through_the_strait"]["observed_2q26"]
    fore = card("foresight_scorecard.json")["hormuz_2026"]["headline"]
    dur = card("duration_scorecard.json")["hormuz_2026"]["headline"]
    fear = card("fear_scorecard.json")
    risk = card("risk_scorecard.json")
    own = card("national_ownership_scorecard.json")["rows"]

    quarter = [row for row in risk["c_ladder"]
               if row["l"] == pytest.approx(0.25)]
    assert len(quarter) == 1, (
        "the risk ladder no longer has exactly one row at weight 0.25, "
        "which is the row the README quotes")

    quoted = {
        "crude through the strait, model, in-window":
            f"{abs(ref['crude_in_window_pct']) * 100:.1f}%",
        "crude through the strait, observed":
            f"{abs(obs['crude_oil']) * 100:.1f}%",
        "LNG through the strait, model, in-window":
            f"{abs(ref['lng_in_window_pct']) * 100:.1f}%",
        "LNG through the strait, observed":
            f"{abs(obs['lng']) * 100:.1f}%",
        "the value of foresight":
            f"{fore['value_of_foresight_unmet_mt']:.1f} Mt",
        "the duration asymmetry":
            f"{dur['asymmetry']:.0f} to 1",
        "the implied fear":
            f"{fear['implied_p_midpoint'] * 100:.1f}%",
        "the LNG seam under a quarter risk weight":
            f"{quarter[0]['seam_lng']:.1f} Mt",
        "the pooling premium's share of the bill":
            f"{own['premium_foresight']['premium_share_of_bill'] * 100:.1f}%",
    }
    # M106: the figures the page reads from the DATASET and from a staged
    # source table are held the same way
    raw = json.loads((ROOT / "data" / "world.json").read_text(encoding="utf-8"))
    sea = raw["freight"]["sea_per_1000km"]
    matrix = json.loads((ROOT / "data" / "m86_staging" / "giignl_matrix.json")
                        .read_text(encoding="utf-8"))
    qatar_to_europe = matrix["received_2025_mt"]["rows"]["EUROPE"]["cells"]["Qatar"]
    quoted.update({
        "sea freight by cargo":
            f"oil {sea['crude_oil']['value']:.2f}, grain "
            f"{sea['grain']['value']:.2f}\nand gas {sea['lng']['value']:.2f}",
        "the source registry's size":
            f"registry of {len(raw['sources'])} sources",
        "Qatar's real gas sales to Europe":
            f"{qatar_to_europe:.1f} Mt of gas to Europe",
    })
    stale = {what: text for what, text in quoted.items() if text not in page}
    assert not stale, (
        "README.md no longer quotes what the scorecards say. Expected "
        f"these strings on the page and did not find them: {stale}. The "
        "scorecard is the measurement; update the README's sentence.")

    # and the pictures the page shows must exist, or the front door
    # renders with two broken images
    for plate in ("atlas-baseline.png", "atlas-suez-closed.png"):
        assert f"docs/img/{plate}" in page
        assert (ROOT / "docs" / "img" / plate).is_file(), (
            f"docs/img/{plate} is missing — regenerate it with "
            "python tools/make_screenshots.py")



def _lng_ledger():
    stage = json.loads((ROOT / "data" / "m84_staging" / "giignl_exports.json")
                       .read_text(encoding="utf-8"))
    matrix = json.loads((ROOT / "data" / "m86_staging" / "giignl_matrix.json")
                        .read_text(encoding="utf-8"))
    net = json.loads((ROOT / "data" / "m86_staging" / "giignl_net.json")
                     .read_text(encoding="utf-8"))
    raw = json.loads((ROOT / "data" / "world.json").read_text(encoding="utf-8"))
    nodes = raw["nodes"] if isinstance(raw["nodes"], list) else list(raw["nodes"].values())
    return stage, matrix, net, nodes


def test_lng_exports_reconcile_to_the_giignl_table():
    """THE LNG IDENTITY, EXPORT SIDE, armed at M84 and restated at M86.5.
    CLAUDE.md has said since M9.5 that both sides of the LNG balance
    reconcile to a sourced world total within 0.5%, and until M84 nothing
    checked it.

    Every exporter comes from ONE report (GIIGNL 2026). Since M86.5 a node's
    production is not its 2025 exports but a CEILING for the modelled world:
    what it sold to modelled importers plus its spare capacity
    (tools/m86_net.py, data/m86_staging/giignl_net.json). So: the dataset
    must carry exactly the staged ceiling at every exporting node; no node
    may export LNG the table does not list; every ceiling must cover what
    the node demonstrably sold; and the table itself must still close,
    modelled exports + omitted exporters == its TOTAL within 0.5%.

    If this fires, a production figure was changed without the table, or a
    new exporter was added without moving it off the omitted list. Fix the
    data - never the band.
    """
    stage, _matrix, net, nodes = _lng_ledger()
    carried = {n["id"]: n["production"]["lng"] for n in nodes
               if n["production"]["lng"]["value"] > 0}
    assert set(carried) == set(stage["node_map"]) == set(net["exporters"]), (
        "the set of LNG-exporting nodes no longer matches the GIIGNL table: "
        f"{sorted(set(carried) ^ set(stage['node_map']))}")
    for nid, countries in stage["node_map"].items():
        rec = net["exporters"][nid]
        assert rec["exports_2025_mt"] == pytest.approx(sum(countries.values()), abs=1e-6), (
            f"{nid}: the netted ledger and the export table disagree on 2025 exports")
        assert carried[nid]["value"] == pytest.approx(rec["production_mt"], abs=1e-6), (
            f"{nid} carries {carried[nid]['value']} Mt of LNG production; "
            f"the netted ledger says {rec['production_mt']}")
        assert carried[nid]["src"] == "giignl_2026"
        assert rec["production_mt"] == pytest.approx(
            rec["to_modelled_mt"] + rec["spare_mt"], abs=0.051)
        assert rec["spare_mt"] >= 0, f"{nid}: a ceiling below its own 2025 exports"
        for country, c in rec["countries"].items():
            assert c["ceiling_mt"] >= max(c["exports_2025_mt"], c["exports_2024_mt"]) - 1e-9
            assert c["ceiling_mt"] <= c["in_service_end_2025_mtpa"] + 1e-9 or \
                c["basis"] == "observed_peak", (
                f"{country}: a nominal ceiling above the capacity in service")
            assert abs(c["to_modelled_mt"] + c["to_omitted_mt"]
                       - c["exports_2025_mt"]) < 0.35, (
                f"{country}: its matrix column and its export figure differ "
                "by more than rounding")
    modelled = sum(rec["exports_2025_mt"] for rec in net["exporters"].values())
    omitted = sum(stage["omitted_exporters"].values())
    total = stage["table_total"]
    gap = (modelled + omitted - total) / total
    assert abs(gap) < 0.005, (
        f"LNG exports no longer reconcile: {modelled:.1f} modelled + "
        f"{omitted:.1f} omitted = {modelled + omitted:.1f} against the "
        f"table's {total} ({gap:+.2%})")
    # the verbatim rows must really contain every figure the map uses
    printed = " | ".join(stage["rows_verbatim"])
    for group in list(stage["node_map"].values()) + [stage["omitted_exporters"]]:
        for country, mt in group.items():
            assert f"{country} {mt} " in printed, (
                f"{country} {mt} is in the node map but not in the rows "
                "copied from the document")


def test_lng_imports_reconcile_to_the_giignl_table():
    """THE LNG IDENTITY, IMPORT SIDE, armed at M86. Imports come from the
    same report as exports: the row totals of GIIGNL's 2025 trade matrix,
    read by position (tools/m86_matrix.py). Since M86.5 a node's demand is
    its imports LESS what it bought from exporters the model leaves out.

    So: the dataset must carry exactly the staged demand at every importing
    node; modelled imports + omitted importers must come to the table's
    total within 0.5%; and nothing may be netted off a node except purchases
    from exporters that really are omitted.

    If this fires, fix the data - never the band.
    """
    stage, matrix, net, nodes = _lng_ledger()
    carried = {n["id"]: n["consumption"]["lng"] for n in nodes
               if n["consumption"]["lng"]["value"] > 0}
    assert set(carried) == set(net["importers"]) == set(matrix["imports_by_node"]), (
        "the set of LNG-importing nodes no longer matches the GIIGNL matrix: "
        f"{sorted(set(carried) ^ set(net['importers']))}")
    omitted_exporters = set(stage["omitted_exporters"])
    for nid, rec in net["importers"].items():
        assert carried[nid]["value"] == pytest.approx(rec["demand_mt"], abs=1e-6), (
            f"{nid} carries {carried[nid]['value']} Mt of LNG demand; the "
            f"netted ledger says {rec['demand_mt']}")
        assert carried[nid]["src"] == "giignl_2026"
        assert rec["imports_mt"] == pytest.approx(
            matrix["imports_by_node"][nid]["total_mt"], abs=1e-6)
        assert rec["demand_mt"] == pytest.approx(
            rec["imports_mt"] - rec["from_omitted_mt"], abs=1e-6)
        for c in rec["countries"].values():
            assert set(c["from_omitted_exporters"]) <= omitted_exporters, (
                f"{nid}: netted a purchase from an exporter that is modelled")
    modelled = sum(rec["imports_mt"] for rec in net["importers"].values())
    omitted = sum(matrix["omitted_importers"].values())
    total = stage["table_total"]
    gap = (modelled + omitted - total) / total
    assert abs(gap) < 0.005, (
        f"LNG imports no longer reconcile: {modelled:.1f} modelled + "
        f"{omitted:.1f} omitted = {modelled + omitted:.1f} against the "
        f"table's {total} ({gap:+.2%})")


def test_the_lng_slack_is_the_sourced_spare_and_nothing_else():
    """M86.5. A 31-node model leaves countries out on both sides, and if the
    buyers left out are bigger than the sellers left out, the modelled
    exporters are handed supply with no buyer. M86 measured it: 26 Mt of
    slack that nobody had sourced, and slack is what soaks up a shock (the
    2022 backtest's shed fell from 29.6 to 16.4 Mt on it).

    So the modelled world trades only with itself: what modelled exporters
    sold to modelled importers must equal what those importers bought,
    within 0.5%, and the gap between the dataset's LNG supply and demand
    must be the exporters' SPARE CAPACITY, each tonne of it carrying a basis.
    """
    _stage, _matrix, net, nodes = _lng_ledger()
    supply = sum(n["production"]["lng"]["value"] for n in nodes)
    demand = sum(n["consumption"]["lng"]["value"] for n in nodes)
    sold = sum(e["to_modelled_mt"] for e in net["exporters"].values())
    spare = sum(e["spare_mt"] for e in net["exporters"].values())
    assert abs(sold - demand) / demand < 0.005, (
        f"the netted ledger does not close: {sold:.1f} sold to modelled "
        f"importers, {demand:.1f} bought by them")
    assert (supply - demand) == pytest.approx(spare + (sold - demand), abs=0.11), (
        f"LNG slack is {supply - demand:.1f} Mt but the sourced spare is "
        f"{spare:.1f}: some of the slack is unaccounted for")
    for nid, e in net["exporters"].items():
        for country, c in e["countries"].items():
            assert c["basis"] in ("observed_peak", "nominal"), (nid, country)


def test_the_m105_round_record_still_describes_this_world():
    """THE M64 LESSON, applied to the round's own record. `hardening_m105.json`
    stores each headline's value after the M105 round. If a later round
    moves a scorecard and nobody re-runs `tools/m105_rerun.py`, the record
    would go stale in place. It solves nothing, so this is cheap: every
    stored "after" must equal what the live scorecard says now.

    (M84's, M86's, M93's and M101's records are history and live in
    snapshots/pre_m86/, pre_m93/, pre_m101/ and pre_m105/, as their own
    tests said they should.)

    If this fires after a NEW data round, that is expected: archive this
    record under the new round's folder and point this test at the new one.
    Do not regenerate it to make it pass.
    """
    sys.path.insert(0, str(ROOT / "tools"))
    import m105_rerun
    stored = json.loads((ROOT / "snapshots" / "hardening_m105.json")
                        .read_text(encoding="utf-8"))
    by_name = {r["headline"]: r for r in stored["rows"]}
    for name, fname, read, _prediction, _test in m105_rerun.ROWS:
        live = read(json.loads((ROOT / "snapshots" / fname)
                               .read_text(encoding="utf-8")))
        assert by_name[name]["after"] == pytest.approx(live, rel=1e-9, abs=1e-12), (
            f"hardening_m105.json says {name!r} is {by_name[name]['after']} "
            f"but snapshots/{fname} now says {live}")
    assert stored["wrong"] == m105_rerun.KNOWN_WRONG, (
        "the M105 record's score changed; the rows that missed their "
        f"prediction were {m105_rerun.KNOWN_WRONG}")


def test_the_holder_probe_record_still_describes_this_world():
    """M85. The probe's record must have been taken at today's implied fear
    (M62.5: a measured figure belongs to its artifact, and something has to
    check the artifact still means what it says), its toy must match the
    hand calculation, and japan's address must be a tie in every cell. If
    an address ever comes back CHOSEN the phase's finding is on trial:
    read it, do not re-pin it."""
    import json
    snaps = Path(__file__).resolve().parent.parent / "snapshots"
    rec = json.loads((snaps / "holder_probe.json").read_text(encoding="utf-8"))
    fear = json.loads((snaps / "fear_scorecard.json").read_text(encoding="utf-8"))
    assert rec["setup"]["implied_p"] == fear["implied_p_midpoint"], (
        "holder_probe.json was taken at a different implied fear than the "
        "fear scorecard now holds; re-run tools/m85_probe.py")
    assert rec["toy"]["worst_gap"] < 1e-6
    cells = rec["foresight"]["rules"] + rec["hedge"]["rules"]
    assert len(cells) == 12
    for c in cells:
        assert c["address"] == "tie", (
            f"japan's tank is no longer a tie under {c['rule']}: the address "
            f"has become determinate. That is a finding, not a failure to fix.")
        # M101: the level is NOT asserted any more (it was "< 0.5"). One
        # cell left 0.697 Mt in the tank and capping it costs -1e-11: a
        # tie-break outcome. M84's rule: score what the restriction costs,
        # never the level the solver happened to leave.
        assert abs(c["japan_cap_penalty"]) < 1e-6
    floors = {r["floor"]: r for r in rec["hedge"]["floors"]}
    # M97: one cargo costs 0.003 where it was free, and the feared event now
    # leaves people short (8.33 Mt), so the stock a floor adds or displaces
    # shows up there, tonne for tonne. It used to be 0 on both sides.
    # M105: 0.003 -> 0.039 (the bound was 0.01). A floor is a restriction
    # and its cost here is freight; gas freight tripled. Still under a
    # millionth of the bill.
    assert floors["sbl_one_cargo"]["cost_against_pooled_twin"] < 0.1
    assert 0 < floors["observed"]["cost_against_pooled_twin"] < 20
    for r in floors.values():
        assert r["extra_event_unmet_mt"] == pytest.approx(
            -r["extra_world_seam_mt"], abs=1e-6), r
    # M86.5: 4 -> 3. M85's eight predictions were written for the M84
    # world; re-scored on the netted LNG ledger, prediction 7 (the
    # hedge's floors) no longer holds. The count is a re-reading of old
    # predictions on a new world, not a new experiment.
    # M97: 3 -> 5. Predictions 4 and 5 hold again: the strict lane rule
    # strands 11.4 Mt under foresight, where M86.5's world had none to strand.
    # M101: 5 -> 4. Prediction 4 asked for more than 5 Mt stranded by the
    # strict lane rule; with the missing pipes in it strands 4.50.
    # M105: 4 -> 3. Prediction 5 compares stranded tonnes under two rule
    # strengths, and the strict lane rule strands nobody again (it costs
    # 472, of which 307 is relay charges). The record itself calls the
    # prediction void on such a world (M85's rule 2); the count follows.
    assert rec["held"] == 3 and rec["scored"] == 8


def test_the_exposure_probe_record_still_describes_this_world():
    """M87. With GIIGNL's contracts forced onto the lanes, japan's tank
    stopped being an exact tie under the hedge: the first positive cap
    penalty in the project, and a small one. This reads the record (no
    solve) and holds its shape. If contracts alone ever make the address a
    tie again under the hedge, or CHOSEN under foresight, the finding is on
    trial: read it, do not re-pin it."""
    import json
    root = Path(__file__).resolve().parent.parent
    rec = json.loads((root / "snapshots" / "exposure_probe.json").read_text(encoding="utf-8"))
    fear = json.loads((root / "snapshots" / "fear_scorecard.json").read_text(encoding="utf-8"))
    table = json.loads((root / "data" / "m87_staging" / "contracts.json").read_text(encoding="utf-8"))
    assert rec["setup"]["implied_p_committed"] == fear["implied_p_midpoint"], (
        "exposure_probe.json was taken at a different implied fear than the "
        "fear scorecard now holds; re-run tools/m87_probe.py")
    assert rec["setup"]["contracts"]["japan_through_the_strait_mt"] == \
        table["japan"]["contract_through_hormuz_mt"]
    assert rec["toy"]["worst_gap"] < 1e-6
    assert all(rec["instrument_checks"].values()), rec["instrument_checks"]
    # the contracted baseline is still a healthy reference
    for row in rec["baseline"]["rows"]:
        assert row["unmet_mt"] < 1e-6 and row["worst_utilization"] < 1.0
    fore = {(r["world"], r["rule"]): r for r in rec["foresight"]["rows"]}
    hedge = {(r["world"], r["rule"]): r for r in rec["hedge"]["rows"]}
    assert len(fore) == 9 and len(hedge) == 9
    assert hedge[("no contracts", "none")]["address"] == "tie"
    for (world, rule), r in fore.items():
        if rule == "none":
            assert r["address"] == "tie", (
                f"under foresight, contracts alone now pin japan's tank "
                f"({world}): a finding, not a failure to fix")
        # M97: foresight is 1.54 Mt short with no contracts at all, so what
        # is claimed is that contracts never leave LESS unmet than that.
        assert r["unmet_mt"] >= fore[("no contracts", "none")]["unmet_mt"] - 1e-6
    for world in ("world-wide, suspend", "world-wide, prorata"):
        assert fore[(world, "lane s=0")]["address"] == "CHOSEN"
        r = hedge[(world, "none")]
        assert r["address"] == "CHOSEN", (
            f"the hedge no longer pins japan's tank under {world}")
        # chosen, and WEAKLY. M97: the feared event leaves people short now
        # (8.33 Mt without contracts), and contracts leave fewer short.
        assert 0 < r["japan_cap_penalty"] < 1e-4 * r["expected_bill"]
        assert r["event_unmet_mt"] < \
            hedge[("no contracts", "none")]["event_unmet_mt"]
    # the level is pinned from both sides, and is far below the observation
    pinned = rec["how_much_is_pinned"]
    held = pinned["japan_holds_mt"]
    caps = sorted((r["level_mt"], r["cost"]) for r in pinned["sweep"] if r["pin"] == "cap")
    floors = sorted((r["level_mt"], r["cost"]) for r in pinned["sweep"] if r["pin"] == "floor")
    assert all(a[1] >= b[1] - 1e-9 for a, b in zip(caps, caps[1:])), caps
    assert all(a[1] <= b[1] + 1e-9 for a, b in zip(floors, floors[1:])), floors
    assert caps[0][1] > 0.1 and abs(caps[-1][1]) < 1e-3 and floors[-1][1] > 1.0
    assert 0.5 < held < 0.5 * rec["setup"]["seam_target_mt"]
    # M101: 5 -> 6. Prediction 7 (a foreseen closure leaves under 1 Mt
    # unserved on the contracted world) holds again; it missed at M97 by
    # the 1.54 Mt of crude that foresight no longer strands.
    assert rec["held"] == 6 and rec["scored"] == 8


def test_the_exposure_why_record_still_says_two_futures():
    """M87.5. Why the hedge pins japan's tank and foresight does not: NOT
    scarcity of stock (foresight on any stock budget caps the tank for
    nothing) but the two futures the shared months serve. Reads the record,
    no solve. If a stock budget ever shows a cap penalty under foresight,
    scarcity is back on trial: read it, do not re-pin it."""
    import json
    root = Path(__file__).resolve().parent.parent
    rec = json.loads((root / "snapshots" / "exposure_why.json").read_text(encoding="utf-8"))
    probe = json.loads((root / "snapshots" / "exposure_probe.json").read_text(encoding="utf-8"))
    held = next(r["world_lng_seam_mt"] for r in probe["hedge"]["rows"]
                if r["world"] == "world-wide, suspend" and r["rule"] == "none")
    assert abs(rec["hedge_held_mt"] - held) < 1e-9, (
        "exposure_why.json was taken against a different exposure probe; "
        "re-run tools/m87_why.py after tools/m87_probe.py")
    for r in rec["B_foresight_on_a_budget"]:
        assert abs(r["japan_cap_penalty"]) < 1e-6, r
    # M97: a stock budget now has something to strand. Every tonne of LNG
    # the budget forbids is a tonne unserved (M26's identity), and even so
    # the tank is still a tie.
    #
    # RESTATED AT M101: foresight strands nobody again, so the first
    # tonnes a budget takes away cost no supply (11.62 down to 6.26 Mt is
    # free of shortage). Below that the identity is back, tonne for tonne,
    # so it is asserted between the rows that ARE short.
    rows = rec["B_foresight_on_a_budget"]
    short = sorted((r for r in rows if r["unmet_mt"] > 1e-6),
                   key=lambda r: r["world_lng_seam_mt"])
    assert len(short) >= 2, "no two budget rows go short; nothing to check"
    for r in short[:-1]:
        assert r["unmet_mt"] - short[-1]["unmet_mt"] == pytest.approx(
            short[-1]["world_lng_seam_mt"] - r["world_lng_seam_mt"], abs=1e-6)
    for r in rows:
        if r["unmet_mt"] <= 1e-6:
            assert r["world_lng_seam_mt"] > short[-1]["world_lng_seam_mt"]
    sweep = rec["A_fear_sweep"]
    pinned = [r for r in sweep if r["japan_cap_penalty"] > 1e-3]
    assert len(pinned) >= 6
    for r in pinned:
        # the cost lands on at least one future, and the split closes
        assert max(r["cap_costs_the_event_future"], r["cap_costs_the_quiet_future"]) > 0.5
        mix = (r["fear"] * r["cap_costs_the_event_future"]
               + (1 - r["fear"]) * r["cap_costs_the_quiet_future"])
        assert abs(mix - r["japan_cap_penalty"]) < 1e-6
    low, high = min(pinned, key=lambda r: r["fear"]), max(pinned, key=lambda r: r["fear"])
    assert low["cap_costs_the_event_future"] > low["cap_costs_the_quiet_future"]
    assert high["cap_costs_the_quiet_future"] > high["cap_costs_the_event_future"]
    assert rec["held"] == 3 and rec["scored"] == 4

def test_the_grain_probe_record_still_describes_this_world():
    """M92. Reads the record, solves nothing. The US silo's summer gap: the
    world's harvests do not explain it (D), spare crop explains part
    (base_tight), and spare crop plus counted silos elsewhere explain most
    (B_tight). Every verdict is read off the same-bill RANGE, never a level.
    A firing means re-run tools/m92_probe.py and read it, not re-pin it."""
    import json
    root = Path(__file__).resolve().parent.parent
    rec = json.loads((root / "snapshots" / "grain_probe.json").read_text(encoding="utf-8"))
    # the probe asked its question of the world as it stood before M93
    card = json.loads((root / "snapshots" / "pre_m93" / "seasons_scorecard.json").read_text(encoding="utf-8"))
    worlds = rec["worlds"]
    for a, b in zip(card["us_grain_cycle"]["monthly_closing_path_mt"],
                    worlds["base"]["us_path_mt"]):
        assert abs(a - b) < 0.01, (
            "the probe's base is no longer the committed US silo path; "
            "re-run tools/m92_probe.py")
    assert all(rec["instrument_checks"].values()), rec["instrument_checks"]
    gap = {n: w["points"]["Sep 1"]["same_bill_error_pct"] for n, w in worlds.items()}
    assert all(w["unmet_mt"] < 1e-6 for w in worlds.values())
    assert max(gap["base"]) < min(gap["base_tight"]) < max(gap["B_tight"]) < 0
    assert max(gap["D"]) < -8, "every grower's own silo now closes the gap"
    assert min(gap["B_tight"]) > max(gap["B"]), "spare crop no longer matters"
    # negative monthly grain prices come with the spare crop, and are not new
    assert worlds["base"]["months_with_a_negative_grain_price"]
    assert not worlds["base_tight"]["months_with_a_negative_grain_price"]
    assert rec["held"] == 4 and rec["scored"] == 9


def test_the_staged_grain_ledger_closes_on_sourced_spare():
    """M93 (staged). Spare crop in the netted ledger IS the grain that went
    into stock in 2025/26, and nothing else; every season averages 1."""
    import json
    root = Path(__file__).resolve().parent.parent
    net = json.loads((root / "data" / "m93_staging" / "psd_net.json").read_text(encoding="utf-8"))
    nodes = net["nodes"].values()
    spare = sum(r["production_mt"] - r["demand_mt"] for r in nodes)
    built = sum(max(0.0, r["stock_build"]) for r in nodes)
    assert abs(spare - built) < 0.05
    assert all(r["production_mt"] >= 0 and r["demand_mt"] >= 0 for r in nodes)
    for g, rec in net["seasons"].items():
        assert abs(sum(rec["weights"]) / 12 - 1) < 1e-9 and min(rec["weights"]) >= 0, g
        assert rec["capacity_mt"] >= rec["opening_mt"], g
    # negative monthly prices fade with the spare crop and go only at ~zero
    rows = json.loads((root / "snapshots" / "grain_ledger_check.json").read_text(encoding="utf-8"))["rows"]
    lows = [r["lowest_monthly_price"] for r in rows if r["case"] != "map as it stands"]
    assert lows == sorted(lows) and lows[-1] == 0.0 and lows[-2] < 0
    assert all(r["unmet_mt"] < 1e-6 and not r["negative_annual_prices"] for r in rows)


def test_the_dataset_carries_the_netted_grain_ledger():
    """M93. Every grain crop, grain use and counted silo in the dataset is
    the staged ledger's own figure, so neither side can be moved alone."""
    import json
    root = Path(__file__).resolve().parent.parent
    net = json.loads((root / "data" / "m93_staging" / "psd_net.json").read_text(encoding="utf-8"))
    from engine.world import load
    world = load(root / "data" / "world.json")
    for node in world.nodes.values() if isinstance(world.nodes, dict) else world.nodes:
        rec = net["nodes"].get(node.id, {"production_mt": 0, "demand_mt": 0})
        assert abs(node.production.get("grain", 0) - rec["production_mt"]) < 2e-3, node.id
        assert abs(node.consumption.get("grain", 0) - rec["demand_mt"]) < 2e-3, node.id
        if node.id in net["seasons"]:
            silos = node.stores["grain"]
            assert len(silos) == 1, f"{node.id} holds the same grain twice"
            assert silos[0].boundary == "cycle"
            assert abs(silos[0].initial - net["seasons"][node.id]["opening_mt"]) < 2e-3


def test_a_grain_price_never_falls_further_than_storage_rent_explains():
    """M93 (the human's choice: label negative prices, and bound them). Zero
    is the farm price. Grain can be worth less than that only by the rent
    still owed on it, and the longest it can be owed is until December."""
    from engine.solver import solve
    from engine.world import load
    world = load(Path(__file__).resolve().parent.parent / "data" / "world.json")
    rent = max(s.carry_cost for n in (world.nodes.values() if isinstance(world.nodes, dict) else world.nodes)
               for s in (n.stores or {}).get("grain", []))
    sol = solve(world)
    T = sol.periods
    low = 0.0
    for p in sol.period_prices:
        if p["commodity"] == "grain" and p["determinate"]:
            floor = -rent * (T - p["month"]) / T
            assert p["price"] >= floor - 1e-6, (
                f"{p['node']} month {p['month']}: {p['price']:.2f} is below "
                f"{floor:.2f}, which storage rent cannot explain. STOP and read it.")
            low = min(low, p["price"])
    assert low < 0, "no negative month left: the label can be simplified"
    assert all(p["price"] >= -1e-6 for p in sol.prices
               if p["commodity"] == "grain" and p["determinate"])


# ===================================================================== #
#  M94 - each new silo against its own readings, and a Black Sea closure
#  landed in each month of the year.
# ===================================================================== #

def test_the_silo_scores_still_describe_this_world():
    """M94: six of the seven silos track their readings better than a silo
    that never moves, whichever equally cheap plan is read. Argentina's does
    not, and is a recorded finding: the model empties it by April while the
    counted stock hardly moves. If argentina starts to pass, or another
    starts to fail, write it up; do not move the line."""
    world, sol = _solved_or_skip()
    root = Path(__file__).resolve().parent.parent
    rows = json.loads((root / "snapshots" / "seasons_scorecard.json")
                      .read_text(encoding="utf-8"))["silo_cycles"]
    counted = {n.id for n in world.nodes for s in n.stores_of("grain")
               if s.label == "counted_silo"}
    assert set(rows) == counted, "a counted silo has no score, or the reverse"
    for node, row in rows.items():
        live = sol.stock_curve(node, "grain", "counted_silo")
        assert live == pytest.approx(row["monthly_closing_path_mt"],
                                     abs=0.011), (
            f"{node}: the scorecard was built on another world; re-run "
            "tools/m32_seasons.py")
        used = [p for p in row["points"].values() if p["anchor"] is None]
        assert len(used) == row["scored_readings"] >= 2
        mean = sum(abs(p["model_mt"] - p["observed_mt"])
                   for p in used) / len(used)
        assert mean == pytest.approx(row["mean_error_mt"], abs=0.002)
    fails = {n for n, r in rows.items() if r["skill_same_bill"][0] <= 0}
    assert fails == {"argentina"}, f"silos with no skill: {fails}"


def test_the_black_sea_sweep_still_describes_this_world():
    """M94: nobody goes short in any month, and working silos are what make
    the closure cheap. Which month is dearest is NOT a finding: it changes
    with how the New Year stocks are treated, and the record must keep
    showing both. The April row is re-solved live."""
    world, sol = _solved_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    shock = _module_or_skip("engine.shock", "M3")
    root = Path(__file__).resolve().parent.parent
    card = json.loads((root / "snapshots" / "grain_window_sweep.json")
                      .read_text(encoding="utf-8"))
    assert all(card["instrument_checks"].values()), card["instrument_checks"]
    rows = card["sweeps"]["today"]
    assert [r["month"] for r in rows] == list(range(1, 13))
    scn = json.loads((root / "scenarios" / "black_sea_grain_closed.json")
                     .read_text(encoding="utf-8"))
    shut = solver.solve(shock.apply(world, scn))
    assert shut.total_cost - sol.total_cost == pytest.approx(
        rows[3]["rise"], abs=1e-3), (
        "the April row no longer matches; re-run tools/m94_window.py")
    assert not shut.shortages
    for r in rows:
        assert max(r["unmet_grain_mt"], r["unmet_grain_no_warning_mt"]) < 1e-3
    mean = {k: v["mean_rise"] for k, v in card["summary"].items()}
    assert max(mean["today"], mean["silos_only"]) < 0.5 * mean["us_only"], (
        "working silos no longer halve the cost of the closure")
    free = max(rows, key=lambda r: r["rise"])["starts"]
    pinned = max(rows, key=lambda r: r["rise_holding_new_year"])["starts"]
    assert free != pinned, (
        "both ways of turning the year now agree on the dearest month, so "
        "the ranking may have become a finding; read it before changing this")


# M101: nodes that are a place on the map and not an economy. They produce
# and use nothing, so no sourced ledger lists them.
PLACES = {"saudi_red_sea"}


def test_the_oil_hunt_record_adds_up():
    """M95: the staged oil tables agree with their own totals, and every
    figure this project had to choose or read by hand is named in the file."""
    rec = json.loads((ROOT / "data" / "m95_staging" / "oil_tables.json")
                     .read_text(encoding="utf-8"))
    world = json.loads((ROOT / "data" / "world.json")
                       .read_text(encoding="utf-8"))
    # M101: saudi_red_sea is a pipe's end, not a country; no ledger has it.
    assert set(rec["nodes"]) == {n["id"] for n in world["nodes"]} - PLACES
    for name, node in rec["nodes"].items():
        for field in ("production", "intake", "imports", "exports"):
            total = sum(c[field] or 0.0 for c in node["countries"].values())
            assert abs(total - node[field]) < 1e-9, (name, field)
        for code, c in node["countries"].items():
            for field in ("intake", "imports", "exports"):
                # a blank is recorded as missing, never as a quiet zero
                assert (c[field] is None) == (c[field + "_src"] == "missing")
                if c[field + "_src"] == "read":
                    assert code in rec["intake_read"], (code, field)
    spare = sum(n["spare"] for n in rec["nodes"].values())
    uae = rec["uae_spare"]["spare_mbd"] * 1000 * 365 / 7.33 / 1000
    assert abs(spare - uae - rec["world_mt"]["spare_eia_opec_members"]) < 1e-6


def test_the_oil_ledger_closes_and_the_probe_read_it():
    """M96: demand plus named spare IS capacity, and the shortage from a
    closed Hormuz is what the outside needs from the Gulf less the bypass
    pipelines. If the first fails, spare oil exists that no source names."""
    net = json.loads((ROOT / "data" / "m96_staging" / "oil_net.json")
                     .read_text(encoding="utf-8"))
    hunt = json.loads((ROOT / "data" / "m95_staging" / "oil_tables.json")
                      .read_text(encoding="utf-8"))
    book = net["chosen"]
    rows = book["nodes"].values()
    slack = sum(r["capacity"] - r["demand"] for r in rows)
    named = sum(n["spare"] for n in hunt["nodes"].values()) + \
        hunt["world_mt"]["stock_build_eia_all_liquids"]
    assert abs(slack - named) < 1e-6
    probe = json.loads((ROOT / "snapshots" / "oil_probe.json")
                       .read_text(encoding="utf-8"))
    for name, world in probe["worlds"].items():
        need = world["undisturbed"]["gulf_dependence"]["needed_from_the_gulf"]
        short = world["hormuz_closed"]["unmet"]["crude_oil"]
        assert 330 < need - short < 339, name   # the two bypass pipelines
    assert sum(probe["worlds"]["net"]["undisturbed"]["unmet"].values()) < 1e-6


def test_the_dataset_carries_the_netted_oil_ledger():
    """M97. Every crude output and crude demand in the dataset is the netted
    ledger's own figure, and the only spare oil is oil a source names: the
    EIA's spare capacity plus what went into storage in 2025. Moving one side
    alone is how the gas and grain ledgers went wrong (M84, M92)."""
    net = json.loads((ROOT / "data" / "m96_staging" / "oil_net.json")
                     .read_text(encoding="utf-8"))["chosen"]
    world = _world_or_skip()
    assert {n.id for n in world.nodes} - PLACES == set(net["nodes"])
    for n in world.nodes:
        if n.id in PLACES:
            assert not n.production.get("crude_oil") and \
                not n.consumption.get("crude_oil"), n.id
            continue
        rec = net["nodes"][n.id]
        assert abs(n.production["crude_oil"] - rec["capacity"]) < 1e-3, n.id
        assert abs(n.consumption["crude_oil"] - rec["demand"]) < 1e-3, n.id
    out, use = world.balance("crude_oil")
    assert abs(out - use - net["spare_capacity_mt"] - net["stored_mt"]) < 0.01


def test_the_pipes_hunt_still_describes_this_world():
    """M99 staged what the sources say about every pipeline. Every figure
    must name a source the record holds and say how it was read.

    AMENDED at M101: this test also required the dataset's ceilings to equal
    the ones M99 measured THAT DAY. M101 moved them on purpose, to the
    staged rule values, and `test_the_pipes_are_the_staged_pipes` holds them
    there now."""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    rec = json.loads((root / "data" / "m99_staging" / "pipes.json").read_text(encoding="utf-8"))
    for row in rec["existing"] + rec["missing"]:
        for label, value, unit, src in row["figures"]:
            assert src.startswith("dataset") or src in rec["sources"], (row["name"], label, src)
    assert {v["tier"] for v in rec["sources"].values()} <= {"fetched", "search_excerpt"}


def test_the_pipes_are_the_staged_pipes():
    """M101: every bypass ceiling is the figure the human's rule picked from
    M99's staged table (usable where a source gives one below rated, else
    rated), every pipe ends where it really ends, and Canada's crude reaches
    a tanker only through its two real outlets. Nothing here solves.

    RETIRED with this test: `test_the_pipes_probe_used_the_staged_ceilings`,
    which guarded M100's in-memory proposal and said to retire it the day
    the Red Sea place entered the dataset. `snapshots/pipes_probe.json`
    stays as a dated record of the proposal."""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    rec = json.loads((root / "data" / "m99_staging" / "pipes.json").read_text(encoding="utf-8"))
    k = rec["measured_today"]["mbd_to_mtyr"]
    world = json.loads((root / "data" / "world.json").read_text(encoding="utf-8"))
    edges = {e["id"]: e for e in world["edges"]}

    def rule(row):
        _label, value, unit = row["rule_value"]
        return value * k if unit == "mbd" else value
    existing = {r["edge"]: r for r in rec["existing"]}
    missing = {r["name"]: r for r in rec["missing"]}
    want = {   # dataset edge: (staged ceiling, from, to, straits it passes)
        "saudi_arabia__saudi_red_sea__pipe":
            (rule(existing["saudi_arabia__oman__pipe"]), "saudi_arabia", "saudi_red_sea", []),
        "uae__oman__pipe": (rule(existing["uae__oman__pipe"]), "uae", "oman", []),
        "caspian__turkey__pipe": (rule(existing["caspian__turkey__pipe"]), "caspian", "turkey", []),
        "caspian__china__pipe": (rule(existing["caspian__china__pipe"]), "caspian", "china", []),
        "caspian__europe_med__pipe":
            (rule(missing["Caspian Pipeline Consortium (CPC)"]), "caspian", "europe_med", ["bosphorus"]),
        "caspian__russia__pipe": (rule(missing["Atyrau-Samara"]), "caspian", "russia", []),
        "iraq__turkey__pipe":
            (rule(missing["Iraq-Turkey (Kirkuk-Ceyhan / Silopi-Ceyhan)"]), "iraq", "turkey", []),
        "iran__oman__pipe": (rule(missing["Goreh-Jask"]), "iran", "oman", []),
        "saudi_red_sea__europe_med__pipe": (rule(missing["SUMED"]), "saudi_red_sea", "europe_med", []),
    }
    for eid, (cap, frm, to, cps) in want.items():
        e = edges[eid]
        assert abs(e["capacity"]["value"] - cap) < 1e-3, (eid, e["capacity"]["value"], cap)
        assert (e["from"], e["to"], e["chokepoints"]) == (frm, to, cps), eid
        assert e["commodities"] == ["crude_oil"], eid
    assert "saudi_arabia__oman__pipe" not in edges, "the Saudi line ends on the Red Sea, not at oman"
    # out of Yanbu every sea lane passes a strait: that is the point of the ending
    out = [e for e in world["edges"] if e["from"] == "saudi_red_sea" and e["mode"] == "sea"]
    assert out and all(e["chokepoints"] and e["commodities"] == ["crude_oil"] for e in out)
    assert all(("suez" in e["chokepoints"]) != ("bab_el_mandeb" in e["chokepoints"]) for e in out)
    # the SUMED lane is charged the canal's crude toll, and says it is assumed
    sumed, canal = edges["saudi_red_sea__europe_med__pipe"], edges["saudi_red_sea__europe_med"]
    toll = world["canal_tolls"]["suez"]["crude_oil"]["value"]
    # M105: the lane's price is its cost_by_cargo, and the toll is both ways
    sc, cc = (e["cost_by_cargo"]["crude_oil"] for e in (sumed, canal))
    assert abs(sc["value"] - (cc["value"] + toll)) < 1e-3
    assert "ASSUMPTION" in sc["note"]
    # Canada: crude leaves by sea through Westridge or from Newfoundland only
    canada = next(m for m in rec["missing"] if m["from"] == "canada")
    figs = {f[0]: f[1] * (k if f[2] == "mbd" else 1) for f in canada["figures"]}
    pacific = next(v for n, v in figs.items() if "Westridge" in n and "+" not in n)
    atlantic = next(v for n, v in figs.items() if "Newfoundland" in n and "+" not in n)
    cp = {c["id"]: c for c in world["chokepoints"]}
    assert cp["westridge"]["kind"] == "terminal"
    assert abs(cp["westridge"]["capacity"]["value"] - pacific) < 1e-3
    sea_crude = {e["id"]: e for e in world["edges"]
                 if e["from"] == "canada" and e["mode"] == "sea" and "crude_oil" in e["commodities"]}
    assert set(sea_crude) == {"canada__japan__crude", "canada__china__crude", "canada__europe_nw__crude"}
    assert sea_crude["canada__japan__crude"]["chokepoints"] == ["westridge"]
    assert sea_crude["canada__china__crude"]["chokepoints"] == ["westridge"]
    assert abs(sea_crude["canada__europe_nw__crude"]["capacity"]["value"] - atlantic) < 1e-3
    assert [c["id"] for c in world["chokepoints"] if c.get("kind", "strait") == "strait"] == \
        ["hormuz", "malacca", "suez", "bab_el_mandeb", "panama", "bosphorus"]


def test_the_canal_tolls_are_the_staged_tolls():
    """M101: what the dataset charges at Suez and Panama is the figure
    `tools/m101_tolls.py` worked out from the two authorities' tariffs.

    AMENDED at M105, deliberately, by the human (2027-01-01, after the M104
    probe). M101 charged the loaded passage only and HELD LNG's toll OUT
    until gas freight was sourced. Gas freight is sourced now, so gas pays;
    and all three cargoes pay BOTH passages, because a freight rate covers
    a round voyage and a one-way toll beside it put Yanbu at 115 Mt against
    a real 38 in the probe. Gas leaves Suez under its toll: the probe
    measured that at every freight rate, and it is reported, not tuned."""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    staged = json.loads((root / "data" / "m101_staging" / "tolls.json").read_text(encoding="utf-8"))
    raw_world = json.loads((root / "data" / "world.json").read_text(encoding="utf-8"))
    raw = raw_world["canal_tolls"]
    world = _world_or_skip()
    for canal in ("suez", "panama"):
        for c in ("crude_oil", "grain", "lng"):
            want = staged[canal][c]["round_trip_per_tonne"]
            assert want > staged[canal][c]["laden_per_tonne"]
            assert raw[canal][c]["value"] == want, (canal, c)
            assert world.canal_tolls[canal][c] == want
            assert raw[canal][c]["src"] in raw_world["sources"], (canal, c)
            assert "HELD OUT" not in raw[canal][c]["note"]


def test_a_canal_toll_rides_through_every_world_the_engine_builds():
    """M101: the toll is dataset state, so every world the engine derives
    from the dataset must still carry it: a scenario applied, the collapsed
    world and the stitched tail. (The test suite's own flattener dropped it
    on the first run and 133 Mt went back through Suez.) And a lane's bill
    includes the toll: unit cost times volume is what the lane is charged."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    solver = _module_or_skip("engine.solver", "M2")
    assert world.canal_tolls
    one = {"name": "one idle lane", "modifications": [
        {"op": "scale_capacity", "edge": "uae__oman__pipe", "factor": 0.99}]}
    assert shock.apply(world, one).canal_tolls == world.canal_tolls
    assert world.collapsed().canal_tolls == world.canal_tolls
    assert _flattened(world).canal_tolls == world.canal_tolls
    by_id = {e.id: e for e in world.edges}
    edge = by_id["saudi_red_sea__europe_med"]
    assert solver.lane_toll(world, edge, "crude_oil") == world.canal_tolls["suez"]["crude_oil"]
    # M105: gas pays the canal too (it was held out until gas freight was
    # sourced); a lane through no canal still pays nothing
    assert solver.lane_toll(world, by_id["qatar__japan"], "lng") == 0.0
    sol = solver.solve(world.collapsed())
    tolled = 0
    for f in sol.flows:
        e = by_id[f["edge"]]
        toll = solver.lane_toll(world, e, f["commodity"])
        tolled += toll > 0
        unit = solver.lane_cost(world, e, f["commodity"]) + toll
        assert abs(f["cost"] - unit * f["volume"]) < 1e-6, f["edge"]
    assert tolled, "no tolled lane carries anything; the check above proved nothing"


def test_the_freight_hunt_still_describes_this_world():
    """M103: the staged freight rates are arithmetic on fetched figures and
    on this dataset's own lane distances. If a lane's distance moves, or a
    staged toll, the per-kilometre figures the human chose from are stale.
    M105 wrote the three chosen rates into the dataset; the test that
    holds them there is test_each_lane_charges_each_cargo_its_staged_rate."""
    staged = json.loads((ROOT / "data" / "m103_staging" / "freight.json")
                        .read_text(encoding="utf-8"))
    assert "M105" in staged["wired_into"]
    assert {s["status"] for s in staged["sources"].values()} <= {
        "fetched", "search_excerpt"}
    raw = json.loads((ROOT / "data" / "world.json").read_text("utf-8"))
    # only a fetched source may enter the dataset
    for sid in set(staged["sources"]) & set(raw["sources"]):
        assert staged["sources"][sid]["status"] == "fetched", sid
    dist = {e["id"]: e["distance_km"]["value"] for e in raw["edges"]
            if isinstance(e.get("distance_km"), dict)}
    checked = 0
    for r in staged["rows"]:
        if r["km"] is None:
            assert r["per_1000km"] is None
            continue
        net = r["usd_per_tonne"] - r.get("canal_toll_inside", 0.0)
        assert r["per_1000km"] == pytest.approx(net / r["km"] * 1000,
                                                rel=2e-3), r["route"]
        if "the model's lane " in r["distance"]:
            lane = r["distance"].split("the model's lane ")[1].split()[0]
            assert r["km"] == round(dist[lane]), (
                f"{lane} is no longer {r['km']} km: re-run "
                "tools/m103_freight.py")
            checked += 1
    assert checked >= 8
    # the finding the stop rests on: every sourced sea rate is above today's
    # 1.0, gas is dearer than oil, and a pipeline tariff is far above both
    s = staged["summary"]
    assert s["crude_oil, sea, long haul"][0] > 1.0
    assert s["lng, sea, 2025 spot"][0] > s["crude_oil, sea, long haul"][1]
    assert s["crude_oil, pipeline tariff"][0] > 10 * s[
        "crude_oil, sea, long haul"][1]


def test_the_freight_probe_still_describes_this_world():
    """M104: the probe re-priced every sea lane in memory at the rates the
    human chose. Its record is only worth reading while its `today` case IS
    this dataset and its rates ARE the staged ones. The findings the stop
    rests on are held here so they cannot drift unseen: no shortage moves,
    the loaded-only toll lets Yanbu run far past its real volume, and the
    gas toll empties Suez of gas at either freight rate."""
    rec = json.loads((ROOT / "snapshots" / "freight_probe.json")
                     .read_text(encoding="utf-8"))
    staged = json.loads((ROOT / "data" / "m103_staging" / "freight.json")
                        .read_text(encoding="utf-8"))
    assert rec["rates_per_1000km"] == staged["chosen"]["per_1000km"]
    und = {k: v["undisturbed"] for k, v in rec["worlds"].items()}
    world, solved = _solved_or_skip()
    if not world.lane_costs:                     # until M105 wrote the rates
        assert und["today"]["bill"] == pytest.approx(
            solved.total_cost, rel=1e-9), (
            "the dataset has moved since the probe: re-run tools/m104_probe.py")
    held = [r["held"] for r in rec["scored"]]
    assert (sum(held), len(held)) == (11, 12)
    for run in ("hormuz_closed", "hormuz_2026_timed", "suez_closed",
                "black_sea_grain_closed", "spr_2022"):
        a, b = rec["worlds"]["today"][run], rec["worlds"]["all"][run]
        for c in a["unmet"]:
            assert b["unmet"][c] == pytest.approx(a["unmet"][c], abs=1e-6)
    real = rec["real_2025"]["yanbu"]
    assert und["all"]["yanbu"] > 2.5 * real          # loaded-only toll
    assert und["all_rt"]["yanbu"] < real             # toll both ways
    for case in ("gastoll_only", "all_gastoll", "all_rt_gastoll"):
        assert und[case]["through"]["suez"].get("lng", 0.0) < 1e-6
    assert all(not u["through"]["panama"] for u in und.values())


def test_each_lane_charges_each_cargo_its_staged_rate():
    """M105: sea freight is each cargo's own sourced 2025 rate. The dataset's
    `freight` block must BE the staged choice (data/m103_staging/
    freight.json, the human's, 2027-01-01), every sea lane must charge each
    cargo its measured distance times that rate, and every lane must price
    EVERY cargo it carries, so that the old single `cost` prices nothing.
    Pipelines and rail keep their unsourced rates and say so."""
    staged = json.loads((ROOT / "data" / "m103_staging" / "freight.json")
                        .read_text(encoding="utf-8"))
    raw = json.loads((ROOT / "data" / "world.json").read_text("utf-8"))
    world = _world_or_skip()
    solver = _module_or_skip("engine.solver", "M2")
    block = raw["freight"]
    rate = {c: r["value"] for c, r in block["sea_per_1000km"].items()}
    assert rate == staged["chosen"]["per_1000km"]
    for c, r in block["sea_per_1000km"].items():
        for sid in r["sources"]:
            assert sid in raw["sources"], sid
            assert staged["sources"][sid]["status"] == "fetched", sid
    assert block["pipeline_per_1000km"]["src"] == "recollection"
    assert block["overland_per_1000km"]["src"] == "recollection"
    by_id = {e.id: e for e in world.edges}
    for e in raw["edges"]:
        assert set(e["cost_by_cargo"]) == set(e["commodities"]), e["id"]
        for c, rec in e["cost_by_cargo"].items():
            assert solver.lane_cost(world, by_id[e["id"]], c) == rec["value"]
            if e["mode"] == "sea":
                want = e["distance_km"]["value"] / 1000 * rate[c]
                assert rec["value"] == pytest.approx(want, abs=1e-3), e["id"]
            elif e["mode"] == "overland":
                assert rec["value"] == e["cost"]["value"], e["id"]
    # gas pays more than oil on the same water, and grain sits between
    both = by_id["united_states__japan"]
    assert (solver.lane_cost(world, both, "lng")
            > solver.lane_cost(world, both, "grain")
            > solver.lane_cost(world, both, "crude_oil"))


def test_a_lane_cost_rides_through_every_world_the_engine_builds():
    """M105, the decision-5 audit as a test. Every place a World is built
    must carry `lane_costs` (M101 found the suite's own flattener had
    dropped the tolls), and nothing in the engine or the live tools may
    price a tonne from `edge.cost`: that is `solver.lane_cost`'s job."""
    world = _world_or_skip()
    shock = _module_or_skip("engine.shock", "M3")
    assert world.lane_costs
    one = {"name": "one idle lane", "modifications": [
        {"op": "scale_capacity", "edge": "uae__oman__pipe", "factor": 0.99}]}
    scn = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_timed.json")
    built = {"apply": shock.apply(world, one),
             "collapsed": world.collapsed(),
             "flattened": _flattened(world),
             "remaining": shock._remaining_world(
                 shock.apply(world, scn), 4, {}),
             "head": shock._head_world(world, 3)}
    for name, w in built.items():
        assert w.lane_costs == world.lane_costs, name
    import re
    # every World(...) in the engine names the field
    for path in (ROOT / "engine").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert text.count("canal_tolls=") == text.count("lane_costs="), (
            f"{path.name} builds a World that carries canal_tolls but not "
            "lane_costs")
    # and nobody prices from the single cost
    pricing = re.compile(r"\b(e|edge|by_id\[[^\]]+\])\.cost\b")
    allowed = {"solver.py": 3,      # all three inside lane_cost itself
               "__main__.py": 0, "shock.py": 0}
    for path in list((ROOT / "engine").glob("*.py")) + [
            ROOT / "mapview.py", ROOT / "tools" / "m62_ownership.py"]:
        hits = [ln for ln in path.read_text(encoding="utf-8").splitlines()
                if pricing.search(ln) and "cost=e.cost" not in ln]
        assert len(hits) <= allowed.get(path.name, 0), (path.name, hits)


def test_the_fear_decomposition_still_describes_this_world():
    """M107 (`snapshots/fear_why.json`): why the implied fear fell when
    freight got dearer. The record's last rung IS today's world, so it must
    carry today's implied fear; and the fear read from the bills across
    each jump must be the fear that was extracted.

    If the first check fires, a data round moved the implied fear: run
    `tools/m107_fear_why.py` (after `m40_fear`) and READ the new table
    before touching anything here. If the second fires, the reading of the
    threshold is broken: stop and report, never widen the 1e-3."""
    rec = json.loads((ROOT / "snapshots" / "fear_why.json")
                     .read_text(encoding="utf-8"))
    card = json.loads((ROOT / "snapshots" / "fear_scorecard.json")
                      .read_text(encoding="utf-8"))
    got = rec["rungs"]["whole"]["implied_fear"]
    want = card["implied_p_interval"]
    assert max(abs(a - b) for a, b in zip(got, want)) < 1e-5, (
        f"fear_why.json ends at {got}; the fear scorecard says {want}. "
        "The decomposition describes an older world. Regenerate it with "
        "tools/m107_fear_why.py and read the table again.")
    for name, j in rec["jump"].items():
        gap = abs(j["fear_from_the_bills"] - j["fear_extracted"])
        assert gap < 1e-3, (
            f"rung {name}: the bills give {j['fear_from_the_bills']:.5f}, "
            f"the extraction {j['fear_extracted']:.5f}. Stop and report.")
        assert max(j["unmet_in_shared_months"]) < 1e-6
    assert "NOT a hazard rate" in rec["honesty"]
    # the two ends are the only rungs the records can check; say so
    assert abs(sum(rec["single_moves"].values()) - rec["fall"]) < 0.01


def test_the_flat_season_record_still_describes_this_world():
    """M107.5 (`snapshots/fear_flat.json`): gas demand seasons removed in
    memory, to test whether they explain M107's freight saving. They do
    not. The record quotes the seasonal world from `fear_why.json`, so it
    must agree with it; and its verdict must follow from its own numbers.

    If the first check fires, run `tools/m107_5_flat.py` (after
    `m107_fear_why`) and READ the new table. If the verdict has changed,
    that is a finding: report it, do not edit the record."""
    rec = json.loads((ROOT / "snapshots" / "fear_flat.json")
                     .read_text(encoding="utf-8"))
    why = json.loads((ROOT / "snapshots" / "fear_why.json")
                     .read_text(encoding="utf-8"))
    for rung in ("old", "whole"):
        got = rec["seasonal_world_from_fear_why"][rung]["implied_fear_mid"]
        want = why["rungs"][rung]["implied_fear_mid"]
        assert abs(got - want) < 1e-5, (
            f"fear_flat.json quotes the seasonal {rung} fear as {got}; "
            f"fear_why.json says {want}. Regenerate with "
            "tools/m107_5_flat.py and read the table again.")
    flat = rec["worlds"]["flat"]
    change = flat["whole"]["implied_fear_mid"] - flat["old"]["implied_fear_mid"]
    assert abs(change - rec["change_in_fear"]["flat"]) < 1e-9
    f2 = rec["predictions"]["F2_the_fall_disappears"]
    assert f2["a5_wrong"] == (change < -0.010)
    assert f2["held"] == (change >= -0.002)
    for block in rec["worlds"].values():
        for rung in ("old", "whole"):
            j = block[rung]["jump"]
            assert abs(j["fear_from_the_bills"] - j["fear_extracted"]) < 1e-3
            assert max(j["unmet_in_shared_months"]) < 1e-6
    assert "not a hazard rate" in rec["honesty"]


def test_the_january_saving_record_still_describes_this_world():
    """M107.6 (`snapshots/fear_january.json`): the freight a January tonne
    of gas saves while it waits comes from the four cycle gas tanks
    draining in January. Its control world IS today's world, so its target
    step must agree with `fear_why.json` and the fear scorecard; and the
    finding itself is re-read from the record.

    If the first checks fire, regenerate (`m107_fear_why`, `m107_5_flat`,
    then `m107_6_january`) and READ the new staircases. If the finding
    check fires, the explanation no longer holds on this world: report
    it, and take the sentence out of the README."""
    rec = json.loads((ROOT / "snapshots" / "fear_january.json")
                     .read_text(encoding="utf-8"))
    why = json.loads((ROOT / "snapshots" / "fear_why.json")
                     .read_text(encoding="utf-8"))
    card = json.loads((ROOT / "snapshots" / "fear_scorecard.json")
                      .read_text(encoding="utf-8"))

    def january(block):
        return [s for s in block["steps"]
                if s["months_held"] is not None and s["months_held"] > 1.95]

    for rung in ("old", "whole"):
        got = january(rec["worlds"]["control"][rung])[0][
            "cost_if_nothing_happens_per_t"]
        want = why["jump"][rung]["net_cost_if_nothing_happens_per_t"]
        assert abs(got - want) < 0.05, (
            f"control/{rung}: a January tonne costs {got:.2f} if nothing "
            f"happens; fear_why.json says {want:.2f}. Regenerate and read.")
    reach = rec["worlds"]["control"]["whole"]["fear_reaching_target_on_grid"]
    lo, hi = card["implied_p_interval"]
    assert reach - rec["grid_step"] - 1e-9 <= lo and hi <= reach + 1e-9, (
        f"the control staircase reaches the target by fear {reach}; the "
        f"fear scorecard says {lo} to {hi}. Regenerate and read.")
    # the finding: no January drain, no saving, and dear freight no longer
    # lowers the fear
    low = rec["worlds"]["tanks_open_low"]
    for rung in ("old", "whole"):
        worst = max(s["saving_per_t"] for s in low[rung]["steps"]
                    if s["saving_per_t"] is not None)
        assert worst <= 2.0, (
            f"tanks_open_low/{rung}: a step still saves {worst:.2f} a "
            "tonne. The cycle tanks no longer explain the saving.")
    assert (low["whole"]["fear_reaching_target_on_grid"]
            >= low["old"]["fear_reaching_target_on_grid"] - rec["grid_step"])
    assert "not a hazard rate" in rec["honesty"]


def test_the_split_record_still_describes_this_world():
    """M108 (`snapshots/split_why.json`): three feared durations store less
    gas than two futures because the CRUDE stored ahead differs by duration
    and crude and gas stock are substitutes through the strait. The
    sourced duration's staircase IS M40's two-future hedge, so it must
    agree with the fear scorecard and with the hedges solved beside it;
    and the finding itself is re-read from the record.

    If the first checks fire, regenerate (`m108_split`, after
    `m107_6_january`) and READ the new record. If the finding check fires,
    the explanation no longer holds on this world: report it."""
    rec = json.loads((ROOT / "snapshots" / "split_why.json")
                     .read_text(encoding="utf-8"))
    card = json.loads((ROOT / "snapshots" / "fear_scorecard.json")
                      .read_text(encoding="utf-8"))
    today = rec["worlds"]["today"]
    assert abs(today["implied_fear"] - card["implied_p_midpoint"]) < 1e-9, (
        "split_why.json was measured at another implied fear. Regenerate.")
    reach = today["staircases"]["6"]["weight_reaching_target"]
    lo, hi = card["implied_p_interval"]
    assert reach - rec["grid_step"] - 1e-9 <= lo and hi <= reach + 1e-9, (
        f"the sourced staircase reaches the target by weight {reach}; the "
        f"fear scorecard says {lo} to {hi}. Regenerate and read.")
    pts = today["staircases"]["6"]["points"]
    for r in today["three_duration"]:
        # the grid is coarser than a step, so the hedge must sit between
        # the staircase's two neighbouring points
        below = max(x for w, x in pts if w <= r["fear"])
        above = min(x for w, x in pts if w >= r["fear"])
        assert below - 0.01 <= r["two_future_mt"] <= above + 0.01, (
            f"at {r['multiple']} x the fear the two-future hedge holds "
            f"{r['two_future_mt']:.3f} Mt; the staircase brackets it with "
            f"{below:.3f} to {above:.3f}.")
    # the finding: a gap today, none without the crude pre-build
    why = rec["why_the_rule_failed"]
    gaps = why["H9_no_gap_without_the_crude_prebuild"]["gaps_mt"]
    assert sum(g[1] > 0.5 for g in gaps) >= 2, (
        "three durations no longer store less than two futures; the M108 "
        "finding has nothing to explain. Read the record.")
    assert all(abs(g[2]) <= 0.5 for g in gaps), (
        "the gap survives without the crude pre-build: crude stock no "
        "longer explains it. Report it.")
    assert "not a hazard rate" in rec["honesty"]
