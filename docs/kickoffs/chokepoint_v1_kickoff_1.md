# Chokepoint — Claude Code Kickoff Prompt
### Phase 1: A world trade network simulator — solve the planet's shipping equilibrium, then break it and read the damage

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine and
loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it; build
in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions; set up
git early; patch gaps with decimal milestones (M4.5), never regenerate this
document mid-build. Project state lives in `BUILDLOG.md`, not chat history.

## 1 — What we're building (and why)

A simulator of the world's physical trade plumbing. The world is a graph:
thirty-odd country/region nodes that produce and consume commodities, edges
that are shipping lanes and pipelines with real capacities and costs, and the
handful of maritime chokepoints everything squeezes through — Hormuz, Suez,
Malacca, Panama, Bab-el-Mandeb, the Bosphorus. The engine solves the cheapest
way to satisfy the world's demand (a classic minimum-cost flow problem), which
gives a baseline: who ships what to whom, through where, at what delivered
cost.

Then the fun part: shocks. Close Suez. Sanction a producer. Halve a grain
harvest. The engine re-solves and reports the delta — which flows reroute
around the Cape of Good Hope, whose delivered costs spike, who simply goes
short, and which chokepoint saturates next. It's fault injection at planetary
scale: the same diagnose-the-system instinct as pulling a fuse in the car sim,
pointed at the machinery behind every geopolitical headline.

One honest bonus: the solver's mathematical by-product (the "dual values" —
plain English: how much the world would save if a constraint relaxed by one
unit) *are* the congestion prices of the chokepoints. The economics isn't
bolted on; it falls out of the optimization, and the app explains that
connection on screen.

## 2 — Locked-in design decisions

- **Stylized but honest data, documented.** The world dataset is curated by
  hand from real public figures — regional production, consumption, route
  distances, chokepoint capacities — rounded and simplified, with every
  source and simplification recorded in `DATA_NOTES.md`. This is explicitly
  *not* a live trade-data pipeline; that scope trap is fenced off now.
- **Three commodities in Phase 1:** crude oil, LNG, and grain (wheat and corn
  aggregated). They're bulky, chokepoint-dependent, and geopolitically loud.
  Semiconductors are the tempting fourth — deferred, because their logistics
  work differently and they deserve their own modeling pass.
- **Single-period static equilibrium.** One solve = one snapshot of the world
  in balance. No time steps, stockpiles, or storage in Phase 1 — dynamics are
  a later phase, and the static model already answers "who gets hurt."
- **Inelastic demand with explicit shortage.** Each consumer needs what it
  needs; if the network can't deliver, the unmet remainder is reported as a
  shortage at a painful penalty cost rather than hidden by a fudge. Demand
  elasticity is deferred.
- **Prices come from the duals.** A node's price proxy is the marginal
  delivered cost of one more unit there, read from the solver's dual values —
  and the interface explains what a dual is in one sentence wherever one is
  shown.
- **Shocks are composable JSON scenarios** — a list of modifications (close
  edge, scale capacity, scale production, scale demand). Scenarios are files,
  so they're shareable, stackable, and future historical packs (a stylized
  Suez 2021, a stylized 1973) are data drops, not code.
- **Schematic SVG world map, fully offline.** Nodes sit at approximate
  geographic positions on a clean stylized map — a metro map of world trade,
  not a satellite view. No tile services, no map dependencies.
- **Every solve is deterministic**, and the diff between any two solves
  (baseline vs. shocked) is a first-class object the engine returns as data.

## 3 — Tech stack

- **Python + scipy's linear programming solver (HiGHS)** — the network is a
  few hundred edges, so solves are instant, and scipy exposes the dual values
  we need for prices without adding any new dependency.
- **Engine as a pure-Python package (`engine/`) with no Flask imports** — the
  loader, solver, shock applier, and diff reporter all run headless from the
  command line and the test suite.
- **Flask + thin vanilla JS + SVG** — the map is server-generated SVG with
  flow arcs; the browser displays, hovers, and clicks. No charting or mapping
  libraries.
- **JSON files for the world dataset and scenarios** — human-readable,
  diffable in git, and the natural format for hand-curated data.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a milestone
is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine.

- **M0 — Repo scaffolding.** Copy the standing files from my kit into the repo
  and configure them for this project: `CLAUDE.md` (project memory),
  `BUILDLOG.md` (seed the Current state section), `run.bat` (this project's
  launch line), `verify.py`, `tests/test_invariants.py` (encode §2's locked
  decisions as checks), `.claude/settings.json` (Sonnet pin + Stop hook).
  **This project gets its own port** — never the framework default (Flask's
  5000). Ask me which ports my other projects use and take the next free one;
  set it in `verify.py` (`PORT`) and `run.bat` so they always agree. **Set the
  identity marker**: `MUST_CONTAIN[0]` in `verify.py` must be a string that
  appears in this app's pages and no other project's ("Chokepoint" works).
  Leaving it empty is a failure, not a default. Invariants to encode now:
  `engine/` imports cleanly with Flask absent; solves are deterministic; flow
  is conserved at every node; no edge carries more than its capacity; and the
  monotonicity check — restricting the network (closing an edge, cutting a
  capacity) can never *reduce* the total system cost. That last one is a
  beautiful tripwire: if it ever fires, the model is broken, full stop.
  ✅ *Checkpoint: `python verify.py` passes, and the invariants tests run.*

- **M1 — The world, headless.** Schema for nodes, edges, commodities, and
  chokepoints; the curated world dataset as JSON alongside `DATA_NOTES.md`
  with sources; a loader with integrity checks (every consumer reachable from
  some producer, units consistent, no orphan edges). CLI inspection tools.
  ✅ *Checkpoint: from the command line I can ask who produces oil, what
  routes run from the Persian Gulf to East Asia, and what Malacca's capacity
  is — and the integrity checks pass on the full dataset.*

- **M2 — The equilibrium solver, headless.** Minimum-cost flow per commodity
  via scipy/HiGHS; outputs delivered flows per edge, unmet demand per node,
  and price proxies from the duals. A CLI report: `python -m engine.solve`
  prints the baseline world — top flows, chokepoint utilizations, prices.
  ✅ *Checkpoint: the baseline solves in under a second, oil flows look like
  the real world's (Gulf to Asia through Hormuz and Malacca, and so on), and
  the conservation, capacity, and monotonicity invariants are live.*

- **M3 — Shocks and deltas, headless.** The scenario JSON format; apply a
  scenario, re-solve, and compute the structured diff against baseline —
  rerouted volumes, price changes per node, chokepoint utilization shifts,
  new shortages. CLI: `python -m engine.shock scenarios/suez_closed.json`
  prints an impact report ranked by who got hurt.
  ✅ *Checkpoint: closing Suez visibly reroutes Europe-bound flows around the
  Cape, European delivered costs rise, and the report says all of it in
  numbers I can sanity-check by hand.*

- **M4 — The map.** Flask app rendering the schematic SVG world: flow arcs
  with width proportional to volume, color by commodity, chokepoint badges
  showing utilization, and a click-through node panel — each region's balance
  sheet of production, consumption, imports by route, and price proxy.
  Baseline view only.
  ✅ *Checkpoint: I can see the world's oil, gas, and grain plumbing at a
  glance in the browser, and clicking any node explains its position in it.*

- **M5 — The shock console.** Build scenarios in the interface (toggle
  chokepoints, scale producers and harvests), apply, and get the comparison
  view: changed arcs highlighted on the map, a price-delta table, shortage
  flags, and the who-got-hurt ranking. Save and load scenarios as files.
  ✅ *Checkpoint: I close Hormuz with one click, watch the world reroute on
  the map, and read the damage ranking — then stack a second shock on top and
  watch the system strain somewhere new.*

**STOP at the end of this phase and wait for my confirmation before Phase 2.**

## 5 — Notes / data products

- **The world dataset JSON + `DATA_NOTES.md`** is a real product in its own
  right — it's the curated, sourced, teachable model of world trade, and it
  should be readable by a curious human, not just the loader.
- **Scenario JSON** is the content format: historical packs, classroom
  exercises ("your group's country just lost its main import route — respond"),
  and any future crisis-game phase are all scenario files.
- **The solve result and the diff must be returned as structured data** by
  the engine API — flows, duals, shortages, utilizations, deltas — never just
  drawn into SVG. The tests consume them now; a future dynamics phase,
  crisis-management game layer, or scoring dashboard consumes them later.
- **The engine's public API** — load(world), solve(world), apply(scenario),
  diff(a, b) — is the boundary. Flask stays on its own side of it.
