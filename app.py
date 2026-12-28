"""app.py — the Flask side of the boundary. Arrives at M4.

The engine (engine/) is headless and never imports Flask; this file is the
only place Flask exists. It loads the curated world and solves the baseline
ONCE at startup — that is why data/world.json is in verify.py's
SERVED_SOURCES: editing the dataset genuinely makes a running server stale.

Routes:
    /               the schematic SVG map (server-rendered by map.html)
    /api/solution   the baseline Solution as structured JSON
    /api/map        the view model the page was drawn from, so every number
                    on screen is inspectable as data
    /api/shock          POST a modification list: plan -> apply -> solve ->
                        diff, returns the shocked view model, the impact
                        report, and freshly server-rendered SVG layers
    /api/scenarios      GET the scenario files on disk; POST /<name> saves
                        one; GET /<name> loads one. Scenario files are read
                        per request BY DESIGN (they are deliberately not in
                        verify.py's SERVED_SOURCES), so authoring one never
                        needs a server restart.

Run it two ways, both on the dedicated port 5087:
    python app.py                         (what run.bat does)
    python -m flask --app app run --port 5087   (what verify.py does)
"""
import json
import re
import sys
import time
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from engine import shock, solver
from engine.ranges import mark_price_ranges
from engine.world import load

import mapview

# Windows consoles default to a legacy codepage; the identity marker has a
# non-ASCII middle dot, so force UTF-8 before anything prints.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent
PORT = 5087   # dedicated to this project — MUST match verify.py and run.bat

app = Flask(__name__)

# ---- solve the baseline once, at startup --------------------------------
_world = load(ROOT / "data" / "world.json")
_t0 = time.perf_counter()
_solution = mark_price_ranges(solver.solve(_world), _world)
_solve_ms = (time.perf_counter() - _t0) * 1000.0
_vm = mapview.view_model(_world, _solution, solve_ms=_solve_ms)


@app.route("/")
def map_page():
    return render_template("map.html", vm=_wire_vm(_vm),
                           month_layers=_month_layers(_vm))


@app.route("/api/solution")
def api_solution():
    """The baseline Solution, exactly as the engine returned it."""
    return jsonify({
        "total_cost": _solution.total_cost,
        "flows": _solution.flows,
        "shortages": _solution.shortages,
        "prices": _solution.prices,
        "duals": _solution.duals,
        "utilizations": _solution.utilizations,
        "production_used": _solution.production_used,
        "status": _solution.status,
        "tie_broken": _solution.tie_broken,
    })


@app.route("/api/map")
def api_map():
    """The view model the page was rendered from."""
    return jsonify(_wire_vm(_vm))


# ---- the shock console --------------------------------------------------

SCENARIO_DIR = ROOT / "scenarios"
# Scenario filenames the save/load endpoints will touch: a plain stem, no
# separators, so a request can never reach outside scenarios/.
_SCENARIO_STEM = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,60}$")


def _svg_layers(vm):
    """Render the SVG layers server-side through the SAME macros the page
    itself was built from, so the map stays server-generated in every state
    — the JS only swaps whole layers in."""
    layers = app.jinja_env.get_template("_layers.html").module
    return {
        "arcs": str(layers.arcs(vm["arcs"])),
        "delta_arcs": str(layers.delta_arcs(vm["delta_arcs"])),
        "ghost_arcs": str(layers.ghost_arcs(vm.get("ghost_arcs") or [])),
        "chokepoints": str(layers.chokepoints(vm["chokepoints"])),
        "nodes": str(layers.nodes(vm["nodes"])),
    }


def _month_layers(vm):
    """M27: one rendered layer set per month, so scrubbing the calendar is
    a swap in the browser rather than a round trip.

    THE CHOICE THIS ENCODES (measured at M27, human's call): render all
    twelve up front rather than one per scrub step. It costs ~88 ms of
    server time per solve and grows the response, and it buys a scrub with
    NO latency at all — but the deciding reason is architectural. A
    per-step endpoint cannot re-solve (that is ~900 ms), so it would have
    to cache the last solve server-side, which is state this app does not
    have: /api/shock is a pure plan -> apply -> solve -> diff pipe, and it
    stays one.

    A STATIONARY WORLD SHIPS ONE SET, not twelve. `months.stationary` is
    measured, not assumed, so the undisturbed baseline — twelve provably
    identical months — costs the page nothing while a shocked world gets
    full fidelity. The JS clamps its index into whatever it is given.
    """
    mv = vm.get("months")
    if not mv:
        return None
    layers = app.jinja_env.get_template("_layers.html").module
    chosen = mv["months"][:1] if mv["stationary"] else mv["months"]
    return {
        "periods": mv["periods"],
        "stationary": mv["stationary"],
        "stationary_drift": mv["stationary_drift"],
        # M33: the months' names, or None for a dataset with no calendar
        # origin — the JS falls back to "month N" exactly as before.
        "labels": mv.get("labels"),
        "sets": [{
            "month": m["month"],
            "arcs": str(layers.arcs(m["arcs"])),
            "delta_arcs": str(layers.delta_arcs(m["delta_arcs"])),
            "chokepoints": str(layers.chokepoints(m["chokepoints"])),
            "nodes": str(layers.nodes(m["nodes"])),
        } for m in chosen],
    }


def _wire_vm(vm):
    """The view model as it goes over the wire.

    `mapview.months_view` builds everything a RENDERER needs; the browser
    needs strictly less than that, because the layers were already rendered
    server-side. So three things are dropped here, and only here — the
    object `mapview` returns is untouched, and that is the object the tests
    read, so nothing on screen stops being traceable to it:

      * `path` on every month arc — the SVG carries the geometry already;
      * `months[].nodes` and `months[].chokepoints` entirely — they exist
        to be drawn, and the panels get their per-month figures from
        `panel[...].price_strip` / `stores` and
        `chokepoint_panel[...].utilization_by_month` instead;
      * every month after the first when the world is measurably
        STATIONARY, matching `_month_layers`, since twelve identical copies
        of one month is twelve times nothing.

    What survives is what the browser actually reads: per-month arcs and
    delta arcs for tooltips, and per-month `meta` for the scrubber readout.
    """
    mv = vm.get("months")
    if not mv:
        return vm
    keep = mv["months"][:1] if mv["stationary"] else mv["months"]
    thin = dict(vm)
    thin["months"] = dict(mv, months=[
        {"month": m["month"],
         "meta": m["meta"],
         "arcs": [{k: v for k, v in a.items() if k != "path"}
                  for a in m["arcs"]],
         "delta_arcs": [{k: v for k, v in a.items() if k != "path"}
                        for a in m["delta_arcs"]]}
        for m in keep])
    return thin


@app.route("/api/shock", methods=["POST"])
def api_shock():
    """Apply a modification list to the baseline, re-solve, diff, and hand
    back everything the console shows. The baseline is never touched:
    apply() is pure, and both Solutions feeding the diff are per-request."""
    body = request.get_json(silent=True) or {}
    scenario = {
        "name": body.get("name") or "console scenario",
        "source_file": "the shock console",
        "modifications": body.get("modifications"),
    }
    announced = body.get("announced")
    contemplate = body.get("contemplate")
    rolling = body.get("rolling")
    believed_end = body.get("believed_end")
    # M75: the planner's risk preference — a parameter of the hedge's
    # question and nothing else's, so it is refused outside the hedge
    # in plain English (the surprise, the belief and the roll each ask a
    # different question, and none has a tail of futures to dread).
    risk = body.get("risk")
    if risk and float(risk.get("weight", 0.0)) > 0.0 and not contemplate:
        return jsonify({"error":
                        "a risk preference needs a contemplated risk: it "
                        "weights the worst of the futures a hedge weighs. "
                        "Turn on 'the world fears: these shocks' first — "
                        "the surprise, the belief and the renewing fear "
                        "each ask a different question, and none of them "
                        "has a tail of futures to dread at once."}), 400
    if believed_end is not None and (contemplate or rolling):
        return jsonify({"error":
                        "a duration belief cannot combine with a "
                        "contemplated risk or a renewing fear. It is "
                        "about a shock the world KNOWS is coming; a hedge "
                        "or a rolling fear is about one it only dreads. "
                        "Being wrong about the length of something merely "
                        "feared is a different question, and nothing here "
                        "answers it yet. Pick one."}), 400
    if contemplate and announced is not None and int(announced) > 1:
        return jsonify({"error":
                        "a contemplated risk and a late announcement "
                        "cannot combine — the hedge already reveals its "
                        "truth at the branch month. Pick one."}), 400
    if rolling and contemplate:
        return jsonify({"error":
                        "a renewing fear and a one-shot contemplated "
                        "risk cannot combine — they are two answers to "
                        "the same question, and the whole point of the "
                        "rolling one is that it does NOT stop at a "
                        "branch month. Pick one."}), 400
    if rolling and announced is not None and int(announced) > 1:
        return jsonify({"error":
                        "a renewing fear and a late announcement cannot "
                        "combine here: the console rolls a QUIET year, "
                        "which is what the dread itself costs and buys. "
                        "A truth arriving mid-roll is a CLI question "
                        "(--feared with a truth file). Pick one."}), 400
    try:
        actions = shock.plan(_world, scenario)
        shocked = shock.apply(_world, scenario)
    except shock.ScenarioError as e:
        return jsonify({"error": str(e)}), 400

    t0 = time.perf_counter()
    try:
        # M41: the hedge mode. The modification list becomes a FEARED
        # future at a probability, revealed at the branch month —
        # nothing physical changes today, so the view model draws the
        # BASELINE world and the expected Solution on it. Still a pure
        # stateless pipe: solve_hedged is deterministic given its
        # inputs, exactly like the other two modes.
        # M49: the roll. The modification list becomes the event the
        # world dreads EVERY month, and the console rolls a quiet year:
        # nothing physical happens, so — like the hedge — the view model
        # draws the BASELINE world with the realized plan on it. Still a
        # pure stateless pipe: solve_rolling is deterministic given its
        # inputs. It is also the SLOWEST mode by a wide margin (~29 s
        # against ~1 s ordinary), which is why the console says so
        # before it asks.
        if rolling:
            shot = shock.solve_rolling(
                _world, scenario, float(rolling.get("hazard")))
            shocked = _world
        elif contemplate:
            p = float(contemplate.get("probability"))
            b = int(contemplate.get("branch_month"))
            risk_param = None
            if risk and float(risk.get("weight", 0.0)) > 0.0:
                risk_param = {"measure": "cvar",
                              "alpha": float(risk.get("alpha", 0.9)),
                              "weight": float(risk.get("weight"))}
            shot = shock.solve_hedged(_world, [
                {"probability": 1.0 - p, "scenario": None},
                {"probability": p, "scenario": scenario}], b,
                risk=risk_param)
            shocked = _world
        # M68: the duration mode. Still a pure stateless pipe —
        # solve_duration_surprise is deterministic given (world,
        # scenario, believed_end, announced) — and it COMPOSES with the
        # announcement (M65 measured that), so this branch takes both
        # and must come before the surprise one. A belief equal to the
        # truth delegates to the ordinary solve, bit-exact (M66).
        elif believed_end is not None:
            shot = shock.solve_duration_surprise(
                _world, scenario, int(believed_end),
                int(announced) if announced is not None else 1)
        # M37: the surprise mode. The pipe stays pure and stateless —
        # solve_surprise is deterministic given (world, scenario,
        # announced), exactly like the ordinary plan -> apply -> solve.
        elif announced is not None and int(announced) > 1:
            shot = shock.solve_surprise(_world, scenario, int(announced))
        else:
            shot = solver.solve(shocked)
        # M94.5: before anything is shown, say which prices are ranges
        mark_price_ranges(shot, shocked)
    except (solver.SolverError, shock.ScenarioError,
            ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    solve_ms = (time.perf_counter() - t0) * 1000.0

    d = shock.diff(_solution, shot)
    vm = mapview.shock_view_model(
        _world, _solution, shocked, shot, d, actions, scenario,
        restriction=shock.is_restriction(scenario))
    return jsonify({
        "vm": _wire_vm(vm),
        "svg": _svg_layers(vm),
        "month_layers": _month_layers(vm),
        "solve_ms": round(solve_ms),
    })


@app.route("/api/scenarios")
def api_scenarios():
    """The scenario files on disk, read fresh per request."""
    out = []
    for p in sorted(SCENARIO_DIR.glob("*.json")):
        try:
            s = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        out.append({
            "stem": p.stem,
            "name": s.get("name", p.stem),
            "description": s.get("description", ""),
            "n_modifications": len(s.get("modifications") or []),
        })
    return jsonify({"scenarios": out})


@app.route("/api/scenarios/<stem>")
def api_scenario_get(stem):
    if not _SCENARIO_STEM.match(stem):
        return jsonify({"error": f"invalid scenario name {stem!r}"}), 400
    try:
        s = shock.load_scenario(SCENARIO_DIR / f"{stem}.json")
    except shock.ScenarioError as e:
        return jsonify({"error": str(e)}), 404
    return jsonify(s)


@app.route("/api/scenarios/<stem>", methods=["POST"])
def api_scenario_save(stem):
    """Save the console's modification list as a scenario file — the same
    format engine.shock reads, so a saved file works from the CLI too. The
    scenario is validated with plan() BEFORE writing: a file that would not
    apply is refused, not saved broken."""
    if not _SCENARIO_STEM.match(stem):
        return jsonify({"error":
                        f"invalid scenario name {stem!r} — letters, digits, "
                        "dash and underscore only"}), 400
    body = request.get_json(silent=True) or {}
    scenario = {
        "schema_version": 1,
        "name": body.get("name") or stem.replace("_", " "),
        "description": body.get("description")
        or "Saved from the shock console.",
        "modifications": body.get("modifications"),
    }
    try:
        shock.plan(_world, dict(scenario, source_file=f"save {stem!r}"))
    except shock.ScenarioError as e:
        return jsonify({"error": str(e)}), 400
    path = SCENARIO_DIR / f"{stem}.json"
    if path.exists() and not body.get("overwrite"):
        return jsonify({"error": f"{path.name} already exists — pass "
                        '"overwrite": true to replace it',
                        "exists": True}), 409
    path.write_text(json.dumps(scenario, indent=2) + "\n", encoding="utf-8")
    return jsonify({"saved": path.name})


if __name__ == "__main__":
    print(f"Chokepoint on http://127.0.0.1:{PORT}/  "
          f"(baseline solved in {_solve_ms:.0f} ms)")
    app.run(port=PORT)
