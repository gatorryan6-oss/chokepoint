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
_solution = solver.solve(_world)
_solve_ms = (time.perf_counter() - _t0) * 1000.0
_vm = mapview.view_model(_world, _solution, solve_ms=_solve_ms)


@app.route("/")
def map_page():
    return render_template("map.html", vm=_vm)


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
    return jsonify(_vm)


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
        "chokepoints": str(layers.chokepoints(vm["chokepoints"])),
        "nodes": str(layers.nodes(vm["nodes"])),
    }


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
    try:
        actions = shock.plan(_world, scenario)
        shocked = shock.apply(_world, scenario)
    except shock.ScenarioError as e:
        return jsonify({"error": str(e)}), 400

    t0 = time.perf_counter()
    try:
        shot = solver.solve(shocked)
    except solver.SolverError as e:
        return jsonify({"error": str(e)}), 400
    solve_ms = (time.perf_counter() - t0) * 1000.0

    d = shock.diff(_solution, shot)
    vm = mapview.shock_view_model(
        _world, _solution, shocked, shot, d, actions, scenario,
        restriction=shock.is_restriction(scenario))
    return jsonify({
        "vm": vm,
        "svg": _svg_layers(vm),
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
