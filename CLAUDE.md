# Chokepoint — project memory

**Read `BUILDLOG.md` before doing anything.** It is the single source of truth
for project state: which milestones are committed, what's deferred, and what
bugs are open. Do not rely on conversation history for any of that.

## What this repo is

A simulator of the world's physical trade plumbing. The world is a graph:
country/region nodes that produce and consume crude oil, LNG and grain; edges
that are shipping lanes and pipelines with real capacities and costs; and the
maritime chokepoints everything squeezes through — Hormuz, Suez, Malacca,
Panama, Bab-el-Mandeb, the Bosphorus. The engine solves the cheapest way to
satisfy world demand (minimum-cost flow), which gives a baseline: who ships
what to whom, through where, at what delivered cost. Then you shock it —
close Suez, sanction a producer, halve a harvest — it re-solves, and reports
the delta: what reroutes, whose costs spike, who goes short, which chokepoint
saturates next. The full spec is `chokepoint_v1_kickoff_1.md` — read it before
proposing changes.

Priorities in order: a correct LP formulation > honest, sourced data >
the structured solve/diff data products > the map UI. Framing to preserve:
this is fault injection at planetary scale. The economics is not bolted on —
the congestion prices ARE the solver's dual values.

## Standing rules

1. **A milestone is not done until verification passes.** Before declaring any
   milestone complete: run `python verify.py` (smoke test) and
   `python -m pytest tests/test_invariants.py -q` (architecture checks).
   Both must pass on THIS machine — "the code looks right" doesn't count.
2. **Append to `BUILDLOG.md` at the end of every milestone.** Entry format is
   in that file's header. Log deferrals and open bugs there the moment they
   appear — that is how they survive to the next session.
3. **Extend earlier phases, never rebuild them.** If an earlier phase's code
   seems wrong, say so and stop; don't quietly rewrite it.
4. **Patch, don't regenerate.** Gaps become decimal milestones (M4.5), inserted
   when the build reaches that point. Never rewrite the kickoff mid-build.
5. **Commit at every milestone** so any change rolls back cleanly.
6. **Never fabricate provenance.** `DATA_NOTES.md` may cite only sources
   actually consulted. A figure recalled from training is labelled as
   recollection, not dressed as a citation. See "Data honesty" below.

## Architecture invariants

These are enforced as tests in `tests/test_invariants.py`. If a test blocks
something you're trying to do, the test is right until the human says otherwise.

- **Three commodities, by decision.** `crude_oil`, `lng`, `grain`. Semis are
  deferred — adding a fourth needs a kickoff amendment, not a commit.
- **Single-period static.** One solve = one snapshot of the world in balance.
  `solve()` takes no time/period/step argument (enforced by test).
- **Demand is inelastic; shortage is explicit.** Unmet demand is a reported
  number at `SHORTAGE_PENALTY`, never absorbed by a fudge.
- **Prices ARE the duals.** A node's price proxy is the solver's dual value,
  carried alongside the raw duals it came from so the number on screen is
  traceable. Never a separate invented calculation.
- **Monotonicity.** Restricting the network can never reduce total system
  cost. If that test fires, the model is broken, full stop.
- **Flow is conserved and capacity is respected**, at every node and every
  edge and chokepoint.
- **The engine is headless.** `engine/` never imports Flask (enforced by a
  blocked-import test). Public API: `load(path)`, `solve(world)`,
  `apply(world, scenario)`, `diff(before, after)`. Flask (app.py) stays on
  its own side of that boundary.
- **Solve results and diffs are structured data**, returned by the engine
  API — never only drawn into SVG. The map is a consumer, not the owner.
- **`apply()` is pure** — it returns a new world, never mutates the one given.
- **Fully offline.** No tile services, no CDN charting libraries; the map is
  server-generated SVG (enforced by a no-external-URLs test).
- **Dedicated port 5087.** Never Flask's default 5000; the machine port
  registry lives in `tests/test_invariants.py` (`FORBIDDEN_PORTS`).

## The LP formulation — verified, not remembered (M0)

Probed against the scipy actually installed here (1.18.1) on 2026-08-24.
This is load-bearing and was nearly a silent bug:

- **`linprog(..., method="highs")` exposes duals** as `res.eqlin.marginals`
  (one per equality constraint) and capacity/bound duals as
  `res.upper.marginals`.
- **The trap:** if production is modelled as a fixed quantity exactly equal
  to consumption, the node-balance equalities are linearly dependent (they
  must sum to zero), so the dual vector is defined only up to an additive
  constant. In the probe HiGHS returned levels `A=-3, B=-2, C=0` — only the
  *differences* meant anything. Printing those as prices would be fiction.
- **The fix** (which kickoff §2 already implies): give every consumer a
  **shortage variable**, and treat production as a **capacity** (produce up
  to X) rather than a fixed quantity. Both add columns that break the
  dependency. Re-probed: duals came back `A=0, B=1, C=3` — exactly the
  marginal delivered cost at each node.
- **Congestion prices fall out.** Squeezing the cheap lane's capacity moved
  `dual_C` from 3 to 5 and put `-2` on that lane's `upper.marginals` — the
  congestion rent per unit. Sign convention: capacity duals come back
  negative; the rent is the magnitude.

## What M2 added to the formulation (and three traps it hit)

**One joint LP, not three.** The kickoff says "min-cost flow per commodity",
but a chokepoint is ONE ceiling shared by oil, LNG and grain — Suez has no
separate canal for wheat. Solving the commodities independently would mean
guessing each one's private slice of Hormuz in advance, and the guess would
determine the answer. So it is a single multi-commodity flow. Still one
HiGHS call, ~14–38 ms.

**Nodes are split, with TWO internal arcs.** Passing through a node must
cost something or the network treats every port as a free relay:

    IN  : inflow + shortage + domestic - transit = consumption
    OUT : production + transit - domestic - outflow = 0
    transit   IN -> OUT, costs TRANSSHIPMENT_COST (the relay charge)
    domestic  OUT -> IN, free (local production meeting local demand)

The `domestic` arc is not optional. Without it there is no path from
production (which enters at OUT) to consumption (drawn at IN), so a country
cannot consume what it produces — and the solver's answer was to make the US
export 468 Mt of its own crude to Canada and buy 461 Mt straight back.
Totals looked fine; only the lane list gave it away.

**Prices are the IN-row duals, and some of them are meaningless.** At a node
with no demand for a commodity, "what would one more tonne here cost?" has
no determinate answer — the dual is pinned only to a range and HiGHS returns
an arbitrary point in it (a test node came back at −1.0). Every price record
therefore carries `determinate`, and only determinate prices are ever shown.
**Do not remove that flag**; printing an indeterminate dual as a price is
exactly the plausible-but-wrong number this project keeps almost producing.

**Shortage is bounded above by demand.** Shortage means unmet demand, so
more of it than there is demand is meaningless — and the bound also stops a
node with no demand from laundering shortage into exportable supply.

**Pipelines carry crude only.** They also get a per-tonne-km discount, and
the first build let them carry everything: the solver promptly pushed 96 Mt
of LNG up the Canadian crude pipeline to reach Europe more cheaply than
sailing there.

## Data honesty

`DATA_NOTES.md` (arrives at M1) is a product, not paperwork. The rule from
the working agreement applies with full force: a `source:` label may name
only what was actually consulted. Figures recalled from training are marked
as recollection and flagged for checking. Stylized and simplified is fine
and expected; **stylized-but-presented-as-sourced is not**.

## How to run

- `run.bat` — one double-click (Flask app arrives at M4, port **5087**).
- `python verify.py` — smoke test; `--restart` replaces a stale server.
- `python -m pytest tests/ -q` — the full suite (invariants + unit tests).

Headless engine CLI (arrives by milestone):

- `python -m engine.inspect` — query the world dataset (M1).
- `python -m engine.solve` — the baseline world: top flows, chokepoint
  utilizations, prices (M2).
- `python -m engine.shock scenarios/suez_closed.json` — impact report
  ranked by who got hurt (M3).
