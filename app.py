"""app.py — the Flask side of the boundary. Arrives at M4.

The engine (engine/) is headless and never imports Flask; this file is the
only place Flask exists. It loads the curated world and solves the baseline
ONCE at startup — that is why data/world.json is in verify.py's
SERVED_SOURCES: editing the dataset genuinely makes a running server stale.

Routes:
    /               the schematic SVG map (server-rendered by map.html)
    /api/solution   the baseline Solution as structured JSON — the same
                    records the tests and the M5 shock console consume
    /api/map        the view model the page was drawn from, so every number
                    on screen is inspectable as data

Run it two ways, both on the dedicated port 5087:
    python app.py                         (what run.bat does)
    python -m flask --app app run --port 5087   (what verify.py does)
"""
import sys
import time
from pathlib import Path

from flask import Flask, jsonify, render_template

from engine import solver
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


if __name__ == "__main__":
    print(f"Chokepoint on http://127.0.0.1:{PORT}/  "
          f"(baseline solved in {_solve_ms:.0f} ms)")
    app.run(port=PORT)
