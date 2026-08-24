# Build log — Chokepoint

Single source of truth for project state. Newest entry at the top of the
Milestones section. Claude Code: read this whole file at session start; append
an entry at the end of every milestone. Never delete or rewrite old entries.

Entry format:

```
## YYYY-MM-DD — M[n]: [milestone name]
- Shipped: [what now works, one or two lines]
- Deferred: [anything pushed to later, with the milestone it moved to]
- Open bugs: [anything known-broken, even if minor]
- Decisions: [any design/architecture choice made mid-milestone]
```

---

## Current state

- **Committed:** M0 (repo scaffolding). Next up: **M1 — the world, headless**
  (schema for nodes/edges/commodities/chokepoints, the curated world dataset
  as JSON, `DATA_NOTES.md` with sources, a loader with integrity checks, and
  CLI inspection tools).
- **Port:** 5087. Surveyed every `verify.py` on this machine at M0: 5055,
  5077–5086, 8501, 8503 and 8504 are taken by other projects; 5000 is Flask's
  default and belongs to nobody. The registry lives in
  `tests/test_invariants.py` (`FORBIDDEN_PORTS`).
- **Identity marker:** `Chokepoint · world trade network` (must appear on
  every page; `MUST_CONTAIN[0]` in verify.py).
- **Environment:** `.venv` with scipy 1.18.1, numpy 2.5.2, flask 3.1.3,
  pytest 9.1.1 on Python 3.13.15.
- **Model pin:** `claude-opus-5` in `.claude/settings.json`. The kickoff said
  Sonnet; the human raised it to Opus on 2026-08-24.
- **Engine API contract (kickoff §5):** `load(path) -> World`,
  `solve(world) -> Solution`, `apply(world, scenario) -> World`,
  `diff(before, after) -> Diff`. The invariants tests already encode the
  shapes each must return — see "Shapes locked at M0" below.

### Shapes locked at M0 (cheap to change now, expensive later)

`tests/test_invariants.py` had to commit to what the engine returns in order
to check §2's rules at all. Everything is a **list of JSON-friendly records**,
so it serialises straight to the browser and diffs cleanly in git:

- `solution.total_cost` — float
- `solution.flows` — `{"edge", "commodity", "volume"}`
- `solution.shortages` — `{"node", "commodity", "volume"}`
- `solution.prices` — `{"node", "commodity", "price"}`
- `solution.duals` — `{"node", "commodity", "value"}` (the raw solver output
  the prices are derived from, kept so the screen number is traceable)
- `solution.utilizations` — `{"chokepoint", "used", "capacity", "utilization"}`
- `engine.solver.SHORTAGE_PENALTY` — a named, inspectable module constant
- `engine.solver.conservation_residuals(world, solution)` — returns
  `{"node", "commodity", "residual"}` so the conservation test can check the
  model's own arithmetic rather than re-implementing it
- scenario = `{"modifications": [{"op": "close_edge", "edge": <id>}, ...]}`

The tests read these through a `_get()` helper that accepts either an object
or a dict, so dataclass-vs-dict is still an open choice at M1.

---

## Milestones

## 2026-08-24 — M0: Repo scaffolding

- Shipped: the standing kit, configured for this project. `git init`; `.venv`
  with scipy/flask/pytest; `verify.py` (port 5087, identity marker set);
  `run.bat` (same port, and a useful message for the pre-M4 period when
  there's no app to launch yet); `tests/test_invariants.py` with 16
  invariants; `CLAUDE.md`; `.claude/settings.json` (Opus 5 pin + blocking
  Stop hook); `pytest.ini`, `.gitignore`, `requirements.txt`; and
  `engine/__init__.py` documenting the API boundary.
  **Checkpoint met:** `python verify.py` → PASS (vacuous — app.py arrives at
  M4); `python -m pytest tests/test_invariants.py -q` → 4 passed, 12 skipped.
  The 12 skips are by design: each arms itself when its milestone lands.

- Deferred: nothing yet.

- Open bugs: none.

- Decisions:
  * **Port 5087**, chosen by surveying the machine rather than by asking —
    every other project's `verify.py` was read directly, which is better
    evidence than memory. Noted in passing: **`Desktop/Sharp` and
    `Desktop/projects/Cooking app` both claim 5081.** Not this project's
    problem, but it will bite whoever runs both at once.
  * **Identity marker is `Chokepoint · world trade network`**, not bare
    "Chokepoint" — the kickoff suggested the bare word, but it is common
    enough in English prose to false-positive against another project's page.
  * **`data/*.json` IS in `verify.py`'s `SERVED_SOURCES`**, unlike the kit
    template. Here the world dataset is read-only input loaded at startup, so
    editing it genuinely does make a running server stale. `scenarios/*.json`
    is deliberately excluded — those are read per request, so authoring one
    must not force a restart.
  * **The LP formulation was probed against the installed scipy before
    designing M2** — and it caught a real trap. See "The LP formulation" in
    `CLAUDE.md`: with production fixed equal to consumption, the node-balance
    constraints are linearly dependent and the dual *levels* are arbitrary
    (HiGHS returned a price of 0 at the consuming node). Explicit shortage
    variables plus production-as-capacity fix it, and both were already
    required by kickoff §2. The probes live in the session scratchpad;
    the conclusion is recorded in `CLAUDE.md` because that is what survives.
  * **Model pin raised from Sonnet to Opus 5** at the human's instruction.
