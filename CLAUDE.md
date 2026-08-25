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
- **Demand volume is fixed; shortage is explicit, and its PRICE is
  structured data** (amended at M17, deliberately, per the Phase 4 spec).
  Unmet demand is a reported number, never absorbed by a fudge — that part
  is unchanged. What changed: a demand may carry TRANCHES (shares of the
  demand with per-tonne values, sourced willingness to pay), and an
  unserved tonne costs its tranche's value; `SHORTAGE_PENALTY` is the
  default value of untranched demand, no longer the universal price of
  failure. Total demand never responds to price — whether the last tranche
  is worth serving is what became a priced question. Absent tranches ≡ one
  tranche at the penalty, BIT-EXACT (test-pinned), which is how M17 landed
  with zero data change.
- **But the BASELINE must feed itself** (M9.5, enforced by
  `test_no_shortage_in_the_baseline`). Shortage belongs to shocked worlds;
  unmet demand with no shock applied means the curated supply and demand
  figures have drifted apart. It is not cosmetic: because demand is
  inelastic, a 1% deficit pins EVERY price for that commodity at the penalty
  and makes all of them fiction. M9 did exactly that and the suite stayed
  green. Reconcile the data — never raise a figure until the shortage stops.
- **A commodity balance is an identity, so check it against a sourced world
  total.** Global trade in a commodity means every tonne imported was
  exported. A 31-node model omits countries on both sides, and if those
  omissions merely cancel, the balance is luck and one honest correction will
  tip it — which is how M9 broke LNG. Both sides reconcile to
  `eia_lng_2025`'s world total within 0.5%; keep it that way.
- **Prices ARE the duals.** A node's price proxy is the solver's dual value,
  carried alongside the raw duals it came from so the number on screen is
  traceable. Never a separate invented calculation.
- **Monotonicity.** Restricting the network can never reduce total system
  cost. If that test fires, the model is broken, full stop.
- **Flow is conserved and capacity is respected**, at every node and every
  edge and chokepoint.
- **A chokepoint ceiling is `capacity_real x modelled_share`** (M8), and it
  carries a `capacity_basis` of `authority`, `study` or `observed_peak`
  saying what kind of ceiling it is. A published capacity covers ALL cargo;
  this model carries three commodities, so handing the solver a raw published
  figure would mean nothing ever saturates again. The share is `derived` and
  argued per chokepoint in `DATA_NOTES.md`. Where no real ceiling was ever
  found the share is 1.0 *by construction* — that number is already a
  three-commodity ceiling — and `capacity_basis` is what warns on screen.
- **No chokepoint saturates in the BASELINE.** The baseline is the
  undisturbed reference everything is compared against; saturation with no
  shock applied means the ceiling or the share is wrong. Bring it to the
  human — never quietly tune the share until it stops happening.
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

**M3 found the flag is incomplete; M3.5 fixed half of it.** The flag asks
only "does this node have demand?", not "is this dual unique?". Two further
degenerate cases got past it:

* *A node cut off completely* — shortage sitting at its upper bound. **Fixed
  at M3.5**, and it was not really a degeneracy at all: demand appears in
  the LP twice, and M2 read only one of its two duals. See "What M3.5
  fixed" below.
* *A node whose supply is exactly exhausted with zero shortage* — one more
  tonne costs the penalty while one fewer saves only the freight, so the
  dual is a genuine KINK and the solver returns an arbitrary end of it.
  **Still open, and inherent** — the price is not a number there, it is a
  range. Measured across the baseline and every shipped scenario: zero
  occurrences, because the world has surplus production. Reproduced only in
  a hand-built toy world, where it is pinned by a test.

`shock.verify_prices(world)` measures every price by adding a tonne of
demand and re-solving, which catches both cases and anything else. Run it on
a new scenario before believing its prices: `--verify-prices` on the CLI.

**Shortage is bounded above by demand.** Shortage means unmet demand, so
more of it than there is demand is meaningless — and the bound also stops a
node with no demand from laundering shortage into exportable supply.

**Pipelines carry crude only.** They also get a per-tonne-km discount, and
the first build let them carry everything: the solver promptly pushed 96 Mt
of LNG up the Canadian crude pipeline to reach Europe more cheaply than
sailing there.

## What M3 added (and what it exposed)

**Scenarios are files, and closing is zero capacity — not deletion.** A
closed lane keeps its row with `capacity = 0.0`, so the map at M4 can draw
Suez greyed out rather than have it vanish, and the diff can say "184 Mt to
nothing" instead of losing the row. `world.py` still rightly rejects a zero
capacity in the *dataset*; a scenario is where a closure belongs.

**`apply()` must not re-run the loader's integrity checks.** Those ask "can
every consumer be reached from a producer?", and a blockade is supposed to
make the answer no. Re-validating would turn every interesting scenario into
a crash.

**Tonnage overstates a reroute.** Measured, not guessed: closing a lane that
carries *nothing* changes total cost by 0.000000 and moves zero prices, yet
still shuffles 73.7 Mt between routes — australia/canada LNG to china/japan
is 16.0 either way, an exact tie, and HiGHS breaks it arbitrarily. So every
flow change carries `cost_delta` and the Diff carries `freight_delta`: a tie
swap moves tonnes at a freight change of zero. **Fixed at M3.5** — the same
probe now moves 7.8e-11 Mt — but `freight_delta` stays, because it is the
honest measure of a reroute either way.

**The "who got hurt" column does not sum to the change in the bill**, and
never will: a price is what the LAST tonne costs, the bill is what ALL of
them cost, and the gap is inframarginal rent. The report says so, because
otherwise someone adds the column up and files a bug.

**`cheapest_route()` needs the solution, not just the world.** Without it,
every producer counts as a source — including the destination, which
produces a little and already sells all of it — so it answered "the cheapest
route to europe_med is europe_med, 0.00/t". True, useless, and it reads as a
claim that Mediterranean crude is free. With the solution it starts only
from producers below their ceiling, which is the question the dual asks.
It is a check ON a dual and never a substitute FOR one; a *negative* gap
against it is fine, because the solver can shuffle cargo already at sea
along residual paths a simple walk cannot use.

## What M3.5 fixed (both bugs M3 logged)

**A price is the sum of TWO duals, not one.** Demand appears twice in the
LP: as the right-hand side of the node's IN row, and as the upper bound on
that node's shortage variable, since you cannot fail to deliver more than
was wanted. M2 read only the first. The second is zero unless the shortage
sits at that bound — meaning the region receives nothing at all — and then
the two sum to exactly `SHORTAGE_PENALTY`. With Hormuz shut, south_africa
returned an IN-row dual of 1,003.50 and a bound dual of −3.50; measuring the
true cost of one more tonne gives exactly 1,000.00. **Both terms are the
solver's own duals**, so "prices are never an invented calculation" still
holds — the calculation was simply unfinished. Every price record now
carries `dual` and `shortage_bound_dual` so the sum can be taken apart, and
the invariants test checks the sum rather than the first term alone.

**Ties are broken canonically, by solving twice.** The first solve finds the
cheapest cost; the second re-solves with that cost as a hard ceiling and a
different objective — minimise a fixed weighted sum of the columns — so that
among equally cheap plans the same one is always chosen. The ceiling is the
first plan's own computed cost, so the first plan is always feasible and the
second can never cost more. Measured drift on all seven scenarios: 1e-12 to
1e-10. Cost: one extra HiGHS call, roughly 12 ms.

**The weights are SQUARES of the column index, and that detail is
load-bearing.** With plain index weights, swapping an outer pair of columns
`a < d` for an inner pair `b < c` leaves the weighted sum unchanged whenever
`a + d == b + c` — which still left 2 of 52 idle-lane probes shuffling 57.8
Mt. Squaring kills it: a swap would need `a + d == b + c` and
`a² + d² == b² + c²` at once, which forces `{a,d} == {b,c}`. Do not
"simplify" those weights back to `arange`.

**The regression test is the probe that found the bug**: close every lane
that carries nothing, and nothing may move.

## What M17 added (tranched demand, probed before designed)

**The mechanism.** Each (node, commodity) demand may split into tranches —
`{label, share, value}`, shares summing to 1, values strictly DESCENDING
(canonical order, loader-enforced). Each tranche gets its own shortage
column: bounded by `share x demand`, costed at `value`. The LP drops the
cheapest-to-lose buyers first, so "some paid, most did not" is something
it can choose — the fix for M14's bang-bang overshoot. Tranches are
SHARES, not tonnes, so `scale_demand` scales every tranche with the demand
and needed no change; `apply()` passes tranches through by reference like
`raw`.

**The price identity, re-derived by probe (scipy 1.18.1, 2026-08-25)
BEFORE the engine was touched.** Demand's second appearance in the LP is
now SEVERAL bounds, and one more tonne of demand raises each by its share:

    price = dual(IN row) + sum_k share_k x upper_dual(tranche_k)

Probed in all five regimes — slack, interior shortage, tranche at bound,
full cut-off, exactly-at-a-boundary — agreeing with perturb-and-resolve to
1e-6 every time, and reducing exactly to M3.5's identity for one tranche.
`shortage_bound_dual` on a price record is now that weighted sum (same
record shape, all M3.5 consumers unchanged); the per-tranche bound duals
are in `solution.shortage_detail`. At a cut-off tranched node the price is
`sum share_k x value_k` — the demand-weighted average of what its buyers
would have paid — NOT the flat penalty. Tests asserting "cut-off price ==
SHORTAGE_PENALTY" are true only for untranched demand.

**Two probe surprises worth keeping.** (1) `verify_prices` needed ZERO
changes: it perturbs via `scale_demand`, which scales every tranche bound
with the demand — exactly the pro-rata question the reported price
answers. The referee and the report were already asking the same question.
(2) The engineered tranche-boundary case is NOT a kink for that pro-rata
question, because the bounds move WITH the demand; the old kink kinds
(supply exactly exhausted) are unchanged and verify_prices remains the
referee.

**Shapes: detail is added, never substituted.** `solution.shortages` keeps
its locked M0 shape (the sum over tranches; invariant-pinned as
aggregate == sum of detail). `solution.shortage_detail` is new:
`{node, commodity, tranche, share, value, demand, unmet, served,
bound_dual}` — explicitly tranched demand reports ALL its rows (served
included: "the captive core was fed" is half the story), untranched
demand only where it goes short. `Diff.shortage_detail_changes` mirrors
it.

**A layout warning for M18.** Tranche columns shift `_index`'s column
layout, and the M3.5 tie-break weighs columns by index — so when the
DATASET gains tranches, exact ties may legitimately re-break into a
different equally-cheap plan (freight_delta 0). Expected, not a bug; a
flow change with a REAL freight delta means a tranche value or the
revealed-preference floor is wrong.

## What M4 added (the map, and two traps)

**The layering is: engine -> mapview.py -> app.py -> template -> JS, and
each layer only consumes.** `mapview.py` (repo root, Flask-free) turns a
World + Solution into drawing geometry and panel data; every number the
browser shows exists in that view model first, where `tests/test_app.py`
reads it. The JS formats and reveals — it computes nothing. Keep it that
way: any new on-screen number starts life in `mapview.py`.

**Arcs are routed THROUGH their chokepoints** using the edge's chokepoint
list, which is in transit order from the edge's `from` end (reversed for
backward flows). Width grows with √volume — linear widths, as the kickoff
literally asked, make most of the world invisible; the page's legend says
so.

**`DISPLAY_NUDGE` displaces a few Gulf nodes for legibility.** Display
only: the dataset's `xy` is untouched, and the nudge applies to node dots
and arc endpoints alike (test-pinned) so lanes still land on their ports.

**Trap: CSS silently beats SVG presentation attributes.** A per-element
`text-anchor="end"` lost to the stylesheet's `text-anchor: middle`;
per-label anchors are inline styles for that reason. Found by measuring
label bounding boxes in the live DOM, which is also how the layout is
checked — 14 collisions at first render, 0 shipped.

**Trap: the offline invariant greps for `http`.** Inline SVG needs no
`xmlns`, so the template carries none, and nothing in templates/ or
static/ may mention a URL, even in a comment.

## What M5 added (the shock console)

**The console is a client of `POST /api/shock`, which is a pipe to the
engine, never a second implementation.** The browser keeps one list of
engine-format modifications; every change POSTs the whole list, and the
server runs `plan -> apply -> solve -> diff` from the startup baseline.
Stacking is list concatenation — the same semantics as the M3 CLI taking
several files — so browser and CLI cannot disagree.

**The SVG stays server-generated in every state.** `templates/_layers.html`
holds the layers as Jinja macros; the initial page renders them, and
`/api/shock` renders them again (via the template-module API) and returns
the strings. The JS swaps whole layers and computes nothing.

**"Changes only" draws the Diff:** one arc per changed lane/commodity,
width from |delta|, green grew/opened, red shrank/closed, purple reversed,
routed through the same chokepoint waypoints. Shocked-view widths share one
vmax with the baseline so a width only changes when a volume did.

**Saving validates first.** A scenario is run through `plan()` before its
file is written, so `scenarios/` can never hold a file the engine refuses;
overwrite needs an explicit flag; stems are `[A-Za-z0-9_-]` only. Scenario
files stay OUT of verify.py's SERVED_SOURCES on purpose — they are read per
request, and saving one must not make the server look stale.

## Data honesty

`DATA_NOTES.md` (arrives at M1) is a product, not paperwork. The rule from
the working agreement applies with full force: a `source:` label may name
only what was actually consulted. Figures recalled from training are marked
as recollection and flagged for checking. Stylized and simplified is fine
and expected; **stylized-but-presented-as-sourced is not**.

## How to run

- `run.bat` — one double-click: the map on port **5087** (or `python app.py`).
- `python verify.py` — smoke test; `--restart` replaces a stale server.
- `python -m pytest tests/ -q` — the full suite (invariants + unit tests).

Headless engine CLI (arrives by milestone):

- `python -m engine.inspect` — query the world dataset (M1).
- `python -m engine.solve` — the baseline world: top flows, chokepoint
  utilizations, prices (M2).
- `python -m engine.shock scenarios/suez_closed.json` — impact report
  ranked by who got hurt (M3).
