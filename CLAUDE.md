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
saturates next. The full spec is `docs/kickoffs/chokepoint_v1_kickoff_1.md`
(every phase's brief lives in `docs/kickoffs/` since M82) — read it before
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
- **The world carries a clock (AMENDED at M23, deliberately, per the Phase 5
  spec).** Until M23 this read "single-period static: one solve = one
  snapshot of the world in balance." It now reads: **T periods with storage
  linking them, solved as ONE programme with perfect foresight inside the
  horizon; a world with one period and no storage IS the old snapshot,
  BIT-EXACT** (test-pinned, and proved on the real dataset by a zero-diff
  snapshot). Two things about the amendment's shape. First, **`solve()`
  STILL takes no time, period or step argument** — the enforcing test
  survives verbatim, because time lives in the World (`World.periods`),
  which is where every other fact about the world already lives. Second, the
  old model is not replaced but CONTAINED, exactly as M17's absent-tranches
  reduction was. Storage is bounded by a per-store BOUNDARY RULE — a store's
  opening level is a floor in every period — relaxed only by a scenario's
  `authorize_drawdown`; see "What M23 added" for why that rule and not the
  spec's original one. **AMENDED AGAIN at M30, deliberately, per the Phase
  6 spec: the boundary rule is now PER-STORE DATA** — `boundary: "floor"`
  (M23's rule, the default, every pre-Phase-6 store bit-exact) or
  `"cycle"` (closing >= opening only — working stock with a seasonal job),
  chosen by the human off the M29 probe's measured table: a floor store
  cannot do a silo's job (80 of 120 short in the harvest toy) and a cycle
  store in a FLAT world end-dumps in the undisturbed baseline, so NEITHER
  rule can be universal and `cycle` is curation, argued per store.
  `authorize_drawdown` is REJECTED on cycle stores — a seasonal store
  needs no permission to do its seasonal job.
- **The world carries SEASONS as dataset state (M30, per the Phase 6
  spec).** A (node, commodity) demand or production may carry a `profile`:
  T non-negative weights whose mean the loader REQUIRES to be exactly 1
  (reject, never renormalise) — the sourced ANNUAL figure keeps its
  meaning and the profile only distributes it; month t gets
  `value x w_t / T`. Absent ≡ flat, BIT-EXACT (test-pinned, and proved on
  the real dataset by a zero-diff pre/post-M30 snapshot). Profiles ride
  through `apply()` by reference and multiply ON TOP of scenario state:
  the `_evolve` books read the BASE layer (`*_base_in` accessors) so a
  shock composes with the season instead of flattening it. Chokepoint and
  edge capacities take NO profile — a ceiling is physics; a seasonal
  capacity event is a scenario. `World.collapsed()` STRIPS profiles
  (exact, because mean 1). Any profile or cycle store requires a dataset
  `calendar_origin` ("YYYY-MM") — both are phase-sensitive, and the M29
  probe measured both misalignment directions (opening low → phantom
  shortage; opening high → NEGATIVE baseline prices from trapped
  surplus).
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
- **The BASELINE is STATIONARY as well as fed (M24).** The undisturbed
  twelve-month world must be twelve copies of the static one: storage FLAT
  at its opening level (measured: worst drift 0.00e+00 over 252 rows), no
  month short, nothing saturating in any month, prices unchanged to
  1.8e-15 — and a bill that is the static bill PLUS exactly the carrying
  charge on frozen stock. The Phase 5 spec predicted the two bills would be
  EQUAL; they cannot be, because the boundary rule freezes every tank and
  holding a tonne costs money. The charge is 17,440.45 a year — **57% of
  the bill** — is computable from the dataset alone, and is CONSTANT unless
  a scenario authorises a release, so it cancels out of every delta.
  `Solution.carrying_charge` carries it so the total can be taken apart.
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
  traceable. Never a separate invented calculation. **M23: with a clock the
  reported ANNUAL price is the MEAN of the monthly duals** (one more annual
  tonne arrives as 1/T per month), the per-month duals are in
  `solution.period_prices`, and `price == dual + shortage_bound_dual` still
  holds term for term because a mean of sums is the sum of the means.
  **AMENDED at M30: the general rule is the DEMAND-SHARE-WEIGHTED mean** —
  one more annual tonne arrives in each month in proportion to that
  month's demand, which is literally what `scale_demand` (and therefore
  `verify_prices`) does — reducing to the plain mean ON ITS OLD CODE PATH
  wherever the months are uniform, which is every world before profiles
  and every whole-horizon shock (bit-exact, snapshot-proved). Probed at
  M29 to 1.7e-8 in five determinate regimes; the plain mean is measurably
  WRONG under profiled demand. `price == dual + shortage_bound_dual`
  survives term for term because both terms carry the same weights.
- **A STOCK LOCATION CARRIES A DETERMINACY BASIS, and only one of the
  three licenses a finding (M61).** The M2 rule about duals applies to
  WHERE stock sits, because M60 found the identical error there — in a
  published finding rather than in a number on screen.
  `shock.verify_locations` pins each store and re-solves; every store
  gets a `basis` the way a chokepoint gets a `capacity_basis`:
  `physics` (no room to hold more — capacity IS the store's floor;
  twenty of thirty-five stores, because M24 declined to invent tank
  sizes), `cost` (there is room and using it costs money — quotable),
  or `tie` (there is room and using it is FREE — **M3.5's squared-index
  tie-break chose it, and nothing about the planner's preferences may
  be read off it**). `determinate` is `basis != "tie"`. Measured, not
  structural: a NEGATIVE penalty RAISES, because a pin is a restriction
  and that is the rule that caught two instrument bugs. The
  UNDISTURBED BASELINE has no ties at all (carry pins every level);
  ties are a property of SHOCKED worlds, which is where the retired
  claim was made.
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
  **M23 ADDS period detail, never substitutes it**: `flows`, `shortages`,
  `utilizations`, `shortage_detail` and `prices` keep their locked shapes as
  ANNUAL figures, and `period_flows`, `period_prices`, `period_shortages`,
  `period_utilizations`, `period_production` and `stock_levels` arrive
  beside them. Quantities SUM over the months; prices and rents AVERAGE
  over them. Tests pin aggregate == sum (or mean) of detail.
- **`apply()` is pure** — it returns a new world, never mutates the one given.
  **M23: it must also read the world's PER-PERIOD values, not its scalars**,
  or stacking a scenario onto an already-timed world silently resets that
  world's calendar — which is what `verify_prices` does on every price.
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

## What M23 added (the clock, probed before designed)

**The world carries a clock, and `solve()` still takes no time argument.**
`World.periods` is T; time is a fact about the world, which is where every
other fact already lives. The single-period invariant test survives verbatim
and now has a companion asserting `solve`'s parameters are exactly
`{"world"}`.

**The formulation.** Per (node, commodity, PERIOD) the M2 split stands, with
one new term:

    IN [n,c,t]: inflow + shortage + domestic - transit
                      + sum_stores(retain*S[t-1] - S[t])  =  consumption/T
    OUT[n,c,t]: production + transit - domestic - outflow =  0

**A store adds NO rows.** Its level column carries -1 in the IN row of its
own month and +retain in the IN row of the next; the opening level is a
constant and lands on month 1's right-hand side. Stores hang off the IN row,
not the OUT row, and that is deliberate: importing into a tank should not pay
the relay charge, while drawing a tank in order to EXPORT should, and IN gets
both.

**The period index is INNERMOST in every column group, and that is
load-bearing.** At T=1 the layout collapses to the pre-M23 one column for
column, and a store emits NO column at all (with no second period there is
nowhere to carry a tonne to, so it cannot change the answer and must not
change the LP). That is what makes the reduction bit-exact for free instead
of engineered — measured on the real dataset: `tools/snapshot.py diff`
reports **ZERO differences**, total cost identical to the last bit.

**The dataset stays ANNUAL; dividing by T is the solver's job.** Demand,
production capacity and every ceiling are Mt/yr in the file and divided by T
in the solver. `carry_cost` is per tonne-YEAR (divided by T); `loss_rate` is
per YEAR and COMPOUNDS — `retain = (1 - loss_rate) ** (1/T)`, exact rather
than a linear approximation. T=1 means the period IS the year, so nothing
converts.

**The conversion rule between the two views, in one line: quantities SUM over
the months, prices and rents AVERAGE over them.** Not a convention — one more
tonne of ANNUAL demand arrives as 1/T in each month, so what it costs is the
mean of what a tonne costs in each month.

### The probe (scipy 1.18.1, 2026-08-25), BEFORE the engine was touched

- **The per-month price identity is M17's, unchanged**: `price(t) = dual(IN
  row, t) + sum_k share_k * upper_dual(tranche_k, t)`. Agreed with
  perturb-and-resolve to **1.8e-10** in seven regimes — slack, interior
  shortage, tranche at bound, full cut-off, store at capacity, store empty,
  store at its closing bound.
- **The annual price is the MEAN of the monthly duals** (agreed to 4e-11).
  Because a mean of sums is the sum of the means, `price == dual +
  shortage_bound_dual` survives verbatim and every M3.5 and M17 consumer is
  untouched. `shortage_detail`'s `bound_dual` is likewise the mean.
- **`verify_prices` needed no change for the annual check — the second time
  this has happened.** It perturbs via `scale_demand`, which with no
  `periods` range scales every month by the same factor, so the tonne it adds
  arrives 1/T per month: exactly the pro-rata tonne the reported price
  answers. The referee and the report ask the same question by construction.
  `months=` adds the per-month check on top (one re-solve per price per
  month, so exhaustive on toys and sampled on the real world).
- **The forward spread falls out of the LP**: while a store carries stock
  strictly inside its bounds, `price(t+1) == (price(t) + carry_per_period) /
  retain`. Gap **0.00e+00**, with and without boil-off. Calendar-spread
  no-arbitrage, emerging rather than asserted, and it is a test.
- **The kinks are the old kinds wearing a month.** One new occurrence found:
  production exactly exhausted in a SINGLE month (one more tonne cost 298,
  one fewer saved 5). Nothing new in kind; `verify_prices` remains the
  referee.
- **Solve time at the real dataset's dimensions x 12**: first solve 85 ms,
  tie-break 913 ms, **canonical pair 998 ms** against the ~3 s bar. The
  tie-break is 91% of it and the squared-index weights extend over the new
  columns unchanged. Measured again on the real world at T=12: **701 ms.**

### THE BOUNDARY RULE, and why it is not what the spec first said

**A store's opening level is a FLOOR IN EVERY PERIOD, not only at the
horizon's end.** The Phase 5 spec asked for `closing >= opening`, and the
probe showed that rule cannot do the job it was given. Measured on a toy
world, three rules:

| rule | baseline stock path | baseline bill vs static |
|---|---|---|
| closing >= opening only | `[0, 0, 10]` — drains month 1, refills month 3 | 320 vs 300 |
| **opening is a floor every month** | `[10, 10, 10]` FLAT | 360 (= static + the year's carry) |
| carry charged on deviation | `[10, 10, 10]` FLAT | 300.000000 — exactly static |

The cause is structural, not a tuning matter: **in a flat, perfectly-foreseen
world with a positive carrying cost, stock that may be drawn freely is worth
draining at the first opportunity and buying back at the last.** A
closing-only floor therefore drains every tank on earth in month 1 and
refills it in month 12 — IN THE BASELINE, the reference every diff is
measured against. The proof is short: the forward-spread identity says a
store carrying strictly inside its bounds needs `price(t+1) = price(t) +
carry`, but a stationary baseline has flat prices; so a store sitting flat at
a positive level MUST be at a bound, and the only bound that can hold it
there is a floor at its opening level.

The human chose the per-period floor on 2026-08-25, over the spec-literal
rule and over a deviation-cost variant that would have charged the sourced
$/bbl-month for being BELOW normal — a friction no source covers.

**What this buys, and what it costs.** Every Phase 5 invariant survives: flat
stationary baseline, end-dump impossible, the authorization's `from` month
genuinely bites, and the op is a pure relaxation. The cost is that **no store
bridges anything unless a scenario authorizes it** — which is honest rather
than limiting: this model has no risk and no surprise, so it cannot explain
why anyone holds stock; the reason lives outside it, and drawing on it takes
an explicit decision that is now visible on screen. A store curated to open
EMPTY has a floor of zero and IS freely usable, so the dataset's curation is
what says "spare capacity" versus "somebody's reserve".

**`authorize_drawdown` {node, commodity, store, volume, from?}** is that
decision. From month `from` to the end of the horizon the store may sit
`volume` below its opening level; volumes ADD when stacked, exactly as
contest severities do. It is an AUTHORIZATION, not an instruction — whether,
when and how fast the LP draws stays cost minimisation's choice, which is
what M25 and M26 put on trial. Measured: authorized from month 2 the toy
bridges (`[30, 10, 0]`, no shortage); authorized from month 3 the same
shortage stands. `VALID_OPS` is 8; `is_restriction()` returns False for it
and monotonicity excuses it.

**The rejected alternative, measured rather than dismissed.** Crediting
terminal stock at a per-tonne value was bisected to a knife edge at exactly
**7.000/t** (= the 5.00 delivered cost + 2.00 carry per period): below it the
store dumps to zero and the end-dump survives; above it the store hoards to
capacity and total system cost goes NEGATIVE. Nothing in between.

### Two traps this hit, both worth keeping

**`_evolve` must read the PER-PERIOD value, never the scalar.** The first
build initialised its books from `e.capacity`, `n.production` and friends,
which silently reset a timed shock to the baseline whenever a second scenario
was stacked on it. That is not hypothetical: `verify_prices` perturbs an
already-shocked world on every price it checks, and the symptom was measured
prices in the hundreds of thousands. On an unshocked world the two readings
are identical, which is why nothing before M23 could tell the difference.
Pinned by `test_stacking_a_scenario_onto_a_timed_one_keeps_its_months`.

**Emptying a store does not remove storage from the world.** The intended
toy pin was "the same shock with the store emptied goes short in exactly the
shocked months", and it does not: an empty tank with its capacity intact
simply fills in the cheap month before and draws in the shocked one, bridging
the shock anyway. The honest twin zeroes the store's CAPACITY — which is
also exactly the diagnostic instrument M26 needs.

**A whole-horizon change still writes the scalar and no schedule**, so all
ten shipped scenarios and every consumer of `edge.capacity` are untouched bit
for bit; a shock naming months writes only the schedule and leaves the scalar
telling the truth about the rest of the year.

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

## What M24 added (the tanks, and what they cost)

**Twenty-one stores across fifteen nodes, `periods` 12, and not one flow
figure touched.** 397.6 Mt of crude and 460.3 Mt of grain, every figure
from the M22 pass. Months of cover land where reality's do without anyone
fitting them: US crude 1.7 months, Japan 3.7, China grain 7.6.

- **Capacity equals the opening level wherever no tank size was
  published** — only the SPR has a sourced capacity (714 Mbbl), so only the
  SPR can build stock ahead. Conservative on purpose: the phase claims
  stocks bridge, and inventing tank sizes would put a thumb on that scale.
- **Carrying costs take the NORMAL-TIMES end of each sourced band**: crude
  $21.99/t-year (25c/bbl-month, the pre-squeeze reading of
  `okenergy_cushing`), grain $18.90/t-year (`farmdoc_2024`). Loss rates are
  all ZERO and that is stated, not measured — grain shrink is real,
  unsourced and unmodelled.
- **NO LNG STORE IS WRITTEN, and it is the phase's weakest link.** The
  capacity hunt came back empty, so "nothing bridges an LNG shock" in this
  model follows from an unretrieved number rather than sourced physics.
  M26's asymmetry finding must carry that caveat;
  `test_the_dataset_holds_no_lng_and_says_why` fires if a store appears
  without it being revisited.
- **Europe holds only its STRATEGIC layer** — EIA published both layers for
  the US and China and only one for everyone else — so europe_nw shows 0.5
  months of cover where the real EU holds far more. A gap in the sources,
  not a finding, and M26's European result inherits it.
- **The clock is NEUTRAL on every shipped scenario**, measured: worst
  freight-bill gap 1.4e-09, prices 1.1e-13, unmet demand 2.3e-13, carrying
  charge drift 0.00e+00. The only lane-list differences are one lane
  carrying 1.05e-06 Mt — one tonne a year, straddling the EPS threshold —
  which is the M18 layout-shift warning arriving exactly as predicted.
  **QUALIFIED at M64, and the qualification was always implicit in M24's
  own precondition ("no store may move").** Phase 6 broke that
  precondition deliberately — three CYCLE stores move stock by design
  and `collapsed()` strips the seasons too — so on the SEASONAL world
  the clock legitimately changes the answer, and M58 read the 182.3
  residue as an identity that had EXPIRED. **It had not. It was
  mis-stated.** Restore the precondition on both sides (seasons
  stripped, every cycle store back under the floor rule) and the
  twelve-month world reproduces the static one's freight to **9.8e-11
  on a 12,127 figure, a relative 8e-15** — so the claim above holds
  verbatim on the FLAT world and nowhere else. The residue is not decay
  but two NAMED mechanisms pulling opposite ways: cycle stores
  **+249.81**, seasons **−69.28**, total **+180.53**, closing to 0.0.
  Freezing the cycle stores while the seasons run costs **+179,052**,
  which is M30's per-store boundary rule confirmed on the real dataset.
  `snapshots/clock_neutrality.json` carries the decomposition,
  `tools/m64_clock.py` regenerates it, and
  `test_the_clock_neutrality_record_still_describes_this_world` is the
  direction test M24's record never had.
- **`World.collapsed()` is the static world**, and the severity sweeps and
  sensitivity records now replay against it. They are measurements OF the
  static engine; without collapsing they would quietly become measurements
  of whatever the dynamic world does next.
- **M3.5's dual split is non-unique PER MONTH.** Under a closure eleven
  months report a south_africa dual of 1000.6784 and one reports 1000.0004,
  each month's bound dual moving the opposite way so every month's PRICE is
  identical. The tie-break canonicalises the primal, not the dual. Pin the
  price; document the decomposition.

## What M25 added (the 2022 backtest, and the rule that governs any release)

**THE RULE, and it generalises past this backtest.** A reserve waits only
if the month-on-month price rise covers the carry. That is M23's
forward-spread identity read backwards (`price(t+1) = price(t) + carry`
while a store sits strictly inside its bounds), and it decides the TIMING
of every drawdown this model will ever produce. In the 2022 scenario the
carry is **1.8325/t-month** (the sourced $21.99/t-yr) and the largest
monthly step the event produces anywhere in the US crude price path is
**0.9941/t** — so waiting never pays, and the reserve empties as early as
the authorisation allows. **Before diagnosing any drawdown shape, measure
those two numbers against each other.** They are what `spread_diagnosis()`
in `tools/spr_2022.py` reports.

**The result, and it is deliberately unfinished.** Three questions, three
answers: the LP **draws** (100.0% of the authorisation, robust to ±20% on
carry and authorisation alike); it draws **inside the disruption window
and nowhere else** but times it wrong (peak month 3 vs reality's 6, centre
of mass 3.35 vs 6.96, shape correlation −0.211); and **there is no gap to
send barrels to** — this embargo reroutes rather than removes, unmet
demand is 0.0000 Mt either way, so the tonnes displace PRODUCTION
one-for-one (exact to 1.07e-14 Mt) and hit Iraq hardest. Bisected: timing
only appears below **8.1902/t-yr — 37.2% of the sourced carry** — and at
zero carry the peak lands on month 6, the month reality peaked. **The
timing mechanism is alive and swamped, not absent**, which is why
`test_the_2022_reserve_release_direction_holds` pins the earned parts and
says explicitly that it does not pin the timing. M25 stopped for the
human's decision (spec §4's stop clause) and **the human answered on
2026-08-26: accept the residual, proceed to M26.** The three candidate
readings are in `BUILDLOG.md` and `DATA_NOTES.md` M25, live if M26 also
disappoints. **M26 inherits an obligation from that choice**: its Hormuz
shock is a CAPACITY shock and so creates the scarcity this embargo never
did, making it the retrial of M25's one failure — **report the drawdown
SHAPE (peak month, centre of mass, months drawn), not only the bridging
volume.** The prior is that it works: M24's Hormuz worked example drew
13.1 / 11.4 / 9.1 / 6.2 / 5.7 / 5.7 across all six shocked months, with a
pre-build ahead of them.

**An event with no scarcity makes a reserve worth its rent, not its
insurance.** Of the release's 546.21 benefit, **434.35 — 79.5% — is
carrying cost saved** and only 111.86 is freight. When a scenario produces
no shortage, the only saving on offer is the rent on the tank, and the LP
takes it immediately. That is the timing failure seen from the cost side,
and it is the number to look at first when a drawdown looks unmotivated.

**THE HONEST DENOMINATOR FOR A RELEASE IS THE TWIN, not the baseline** —
the identical scenario with `authorize_drawdown` removed, so every
difference is the release's own doing. Built at M25, and **M26 needs the
same instrument for its zero-storage twin.** Comparing a release against
the baseline instead blends the release with the disruption: the CLI
report shows Iraq at −60.4 Mt (both effects) where the twin shows −17.9
(the release alone). Both are correct; they answer different questions.

**Two things that pass but must never be quoted as findings.** (1) The US
`commercial` store not moving agrees with reality's 2022 (the draw came
from the SPR, commercial barely moved) — but M24 gave it capacity equal to
its opening level, so it has zero headroom and an unauthorised floor: it
agrees **by construction**. (2) The +20% authorisation sensitivity happens
to bracket 2022's fuller programmed total (216 vs the real 219.8 Mbbl once
mandated sales are added) — a coincidence worth noting, not a validation.

## What M26 added (the strait given its duration, and one finding nobody predicted)

**THE CEILING PINS THE TOTAL; STORAGE ONLY PICKS THE MIX.** Across four
different amounts of storage the total through the contested strait is
**81.327 Mt every time — spread 1.42e-14 Mt — at utilisation 1.0000**.
Only the composition moves: under an IEA-wide release, crude 71.94 → 59.48
buys LNG 0.00 → 12.47, an exact swap. **This is M14's finding restated with
a new instrument** — the war-risk premium does not change how much crosses,
it changes which cargo crosses, and neither does storage. The consequence
matters when reading any future result: **LNG "recovering" under a bigger
crude release is crude vacating the strait, not LNG winning anything.** The
Phase 4 overshoot is untouched as a mechanism.

**AND ONLY STOCK HELD BEHIND THE CONSTRAINT FREES CAPACITY INSIDE IT.** The
US SPR draws the identical 50.15 Mt whether or not Asia is also releasing,
and moves the strait mix NOT AT ALL; what moves it is japan (15.70 Mt) and
south_korea (4.72) drawing their own strategic stocks, because those tonnes
substitute for cargo that was transiting Hormuz. Atlantic-basin stock helps
its own region and cannot buy a berth through the strait.

**THE LIKE-WITH-LIKE RULE, and it is the easiest arithmetic error in the
project.** A timed shock must be scored over its CONTESTED MONTHS, never
blended across the year. Measured: crude through Hormuz is **−74.3% in the
window** (observed −77.3%) and **−23.3% blended**, because the clear months
dilute it and months 1–2 run ABOVE baseline while the world fills tanks.
The blended number is not a worse estimate of the same thing; it answers a
different question. For the same reason nothing is scored against the
permanent shock's 273.3 Mt, a twelve-month figure for a twelve-month shock.
`test_the_2026_timed_backtest_direction_holds` asserts the two figures stay
far apart so the trap cannot quietly reopen.

**THE ZERO-STORAGE TWIN REMOVES THE STORE — it does not zero its
capacity.** The reason is arithmetic: a store's opening level is a floor in
every period, so capacity 0 with a positive opening level puts the lower
bound above the upper bound and the LP is infeasible. M23 had already
established the other half (emptying a store does not remove storage — an
empty tank with capacity intact fills beforehand and bridges anyway). The
twin also has to DROP the authorisation, since a world with no tanks has
nothing to authorise. It lives in `tools/hormuz_2026.py` and is
**instrumentation, never scenario vocabulary**: there is deliberately no
`remove_storage` op, and `VALID_OPS` stays at 8.

**THREE STORAGE WORLDS, NOT TWO — and the middle one carries over half the
bridging.** Twin (no tanks) / tanks with no authorisation / tanks plus the
release. The middle world isolates SPARE TANK CAPACITY from AN AUTHORISED
RELEASE, and the SPR's headroom pre-builds **26.68 of the 50.15 Mt bridged
with no policy decision involved at all**. Both channels erase **exactly
their own volume** (identities to ~1e-14): with the strait at its ceiling,
a tonne of stock made available inside the window is a tonne of demand
served, so storage is 100% efficient at converting stock into supply.

**M25's TIMING RESIDUAL IS RETRIED AND CLEARED.** The reserve drew in
**every one of the four shocked months and none outside** (17.04 / 12.59 /
11.40 / 9.11), against M25's two-month dump. That confirms M25's diagnosis
rather than merely passing: waiting pays only when the month-on-month price
rise covers the carry, and here the event supplies a gradient of 751 against
4.63 where the embargo supplied 0.99 against a 1.83 carry. **Carry ±20%
flips nothing in M26** — the contrast with M25, where carry decided
everything, is the point.

**PERFECT FORESIGHT PRICES THE ANTICIPATION, not only the event.** The
pre-window months are nearly as dear as the shock itself (US crude 745.77
pre, 751.26 in-window, 4.63 reopened) because the whole world is bidding for
tonnes to store. Report PRE, IN and POST separately — one "out of window"
average mixes two opposite things into a meaningless number. The carry
identity holds to **1.80e-14** in every month the store sits strictly
interior, and correctly stops applying at month 6 when it reaches its
authorised floor.

**The window LENGTH is what a bridging claim is most sensitive to** —
halve it and stocks cover the whole event (100%), extend it two months and
they cover a third (36.7%). That is the honest shape of the claim: a
reserve is a fixed quantity against a shock whose duration nobody knows in
advance, which is exactly what this model's perfect foresight assumes away.

## What M27 added (the clock on screen)

**A DRAWN MONTH'S FLOWS ARE ANNUALIZED (× T); A LEVEL NEVER IS.** A
month's tonnage is 1/T of an annual one, so drawing it raw collapses every
arc to minimum width the instant the scrubber moves and reads as the world
shutting down. Multiplying back by T puts each month on the baseline's
scale, so **an arc's width changes only when the rate of shipping did**.
Verified exactly: month 1 annualized reproduces the annual flow set lane
for lane, worst gap 0.00e+00, identical widths. Stock levels, draws and
fills are reported as themselves — tonnes held is not tonnes per year —
and both halves are test-pinned, because this is precisely the
inconsistency a later tidy-up would "fix". **The one deliberate exception
is the timeline table**, which is the CLI's block rendered in a browser
and must match it to the digit.

**`stationary` IS MEASURED, NEVER ASSUMED, and it pays for itself.**
`months_view()` compares every month's flows against month 1 and reports
the largest gap. The undisturbed baseline comes back stationary at a drift
of 3.65e-07 Mt (M24's own figure), so the page ships ONE layer set instead
of twelve and the baseline payload is 241 KB rather than 569; a shocked
world comes back non-stationary and gets all twelve. Nothing asks whether
a scenario exists. The raw drift rides along in the view model, so the
flag can never hide the measurement it came from. **The tolerance is 1e-6
Mt — one tonne a year — not the 1e-9 used for exact identities**, because
M24 had already measured the noise floor there.

**THE RENDERING CHOICE, and why it is architectural.** All twelve layer
sets are rendered per solve: +88 ms (~10% of a solve) and 182 → 907 KB,
buying a scrub with zero latency. The deciding reason is not speed — a
per-scrub-step endpoint cannot re-solve (~800 ms), so it would have to
CACHE the last solve server-side, and `/api/shock` is a pure `plan →
apply → solve → diff` pipe with no state at all. **Keeping it stateless is
what the 88 ms buys.** Reversible if the payload ever matters.

**`app._wire_vm()` is the only place the view model is thinned**, and it
drops three things the browser cannot use: arc `path` strings (the
rendered SVG carries the geometry), `months[].nodes` and
`months[].chokepoints` entirely (render input — panels read `price_strip`,
`stores` and `utilization_by_month` instead), and every month after the
first when the world is stationary. **The object `mapview` returns is
untouched**, so tests still read exactly what the renderer did.

**Per-month delta geometry comes from FLOW records, not change records.**
`period_flow_changes` carries `edge` and `commodity` but no `from`/`to` —
a change is about a lane, not a shipment — so `_lane_geometry()` indexes
the real flows once and all twelve months reuse it.

**Two console bugs that only driving it could find, both about the ops
Phase 5 added.** A period-ranged shock's chip looked identical to a
whole-year one (the exact difference between M26's timed backtest and the
frozen permanent instrument), and `authorize_drawdown` rendered as raw
JSON. Chips now name their months, and the authorisation says
**AUTHORISE, never "draw"** — the op is a permission and the drawing stays
the solver's choice. **When an op is added to the engine, `modLabel` in
`static/map.js` needs a case for it.**

**No month NAMES.** The dataset has no calendar origin, so calling period
3 "March" would be a claim the data does not make. Periods are numbered.
The scrubber appears only when the world HAS a clock, so a single-period
dataset renders exactly the pre-Phase-5 console. **REVERSED at M33,
deliberately, per the Phase 6 kickoff's decision 5: M31's
`calendar_origin` IS the dataset making the calendar claim, so the
months now carry their names — computed in `mapview._month_labels`
(never the JS, which only reveals), and a world without an origin still
gets numbers.** The timeline table stays numeric: it is the CLI's block
and must match it to the digit (the M27 exception, preserved).

**The strongest new test: a panel's annual price must be the MEAN of the
twelve figures in its strip** — M23's conversion rule (quantities sum,
prices average) checked on screen rather than in a docstring.

## What M31 added (the seasons in the data, and what they moved)

**Origin 2026-01, chosen by a collision**: the shipped scenarios' month
ranges were authored against a January origin (spr_2022's months 3–12
REPLAY March–December), so the first cut's December origin silently
shifted every frozen instrument — caught before commit. January also
dates the LNG openings to the day (JODI December 2025 closing stocks).
**Profiles**: US grain production (the circular's own crop shares ×
fcdate10 windows), JODI shapes for japan/korea/china LNG, the EU27
IMPORT shape for Europe (the antiphase measurement is the argument);
india/UK/TR/crude flat with reasons; non-US grain flat because a
profile without a sourced silo behind it starves the baseline — their
harvests are real, their silo data is not, both stay out together.
**The LNG stores close the M24 caveat**: 12 importers at GIIGNL
capacities × 0.42 t/m³ (band bottom, conservative against the phase's
own claim), carry $207.06/t-yr (Elengy regulated tariff × eia_units ×
doe_rglng_uprate × ecb_fxref), japan/korea CYCLE at sourced openings,
the rest empty floor spare capacity. (**The count was corrected at
M61**: it read 13 here and in `DATA_NOTES.md` M31, and the data has
held TWELVE since M31's own commit — `argentina` consumes 0.7495 Mt/yr
of LNG and has no tank. The $207.06 carry is right on all twelve.) **The US grain silo cycles**:
capacity = the observed Dec-1 peak (383.542), opening = the
interpolated Jan-1 level (343.857) — the first cut opened AT the peak
and the horizon's December starved beside a full silo (27 Mt, nine
nodes): the M29 wrap distortion arriving, fixed by curation. **The
periodic baseline holds**: no month short, nothing saturates, drift
0.00e+00, and the grain forward curve steps by exactly carry/12.
**What the seasons moved**: the carrying charge is NO LONGER CONSTANT
across scenarios (the M24 cancellation clause is dead); one lane
reverses with the seasons (canada__united_states grain — per-month
both-ways stays forbidden, annual both-ways is the seasons working);
the 2026 twin's gap tripled (a stormless world starves without silos)
and storage bridges 90% of it, the LNG tanks bridging 57.1% of the LNG
gap; the strait ceiling identity survives EXACTLY (81.3273 Mt, spread
0.00e+00); the 2022 Asian LNG shortage is 28.9 Mt unchanged to the
digit. **M25's lesson now shows in the baseline**: japan/korea tanks
drain first-chance and rebuild last-minute — a riskless model holds
stock only for arbitrage or a bound; reality fears the tail. Stated,
not tuned.

## What M34–M37 added (Phase 7: the surprise — what knowing is worth)

**The mode is a SURPRISE solve, not a myopic one** (the human chose it,
2026-08-27): the CALENDAR is known to everyone — harvests and winters
are what a calendar is — but the SHOCK is not. `shock.solve_surprise(
world, scenario, announced)` stitches two pure LP stages: believe the
baseline, commit months 1..a-1, learn the WHOLE truth at month `a`
(shock, duration, authorisation together), re-plan from the seam. No
hand-written policy rule — the M23 rejection of myopia honoured; pure
month-by-month myopia kills storage by construction and was never
built. **`solve()` is untouched** (its one-argument test survives
verbatim; solve_surprise's own signature is pinned); `VALID_OPS` stays
8 — the announcement is a parameter of the QUESTION.

**The machinery, probed at M34 before built (tools/m34_probe.py):**
`_remaining_world` scales every annual RATE by T'/T (levels never),
slices profiles unrescaled, re-bases period state and authorizations,
compounds loss rates exactly, and `Store.year_opening`
(instrumentation-only, default None ≡ today bit-exact) carries the
YEAR's opening across the seam for BOTH boundary rules — a cycle
store's closing bound and a floor store's floor are year-scale facts,
and a spare tank's transient seam stock must not become its floor.
`Solution.period_costs` (the bill by month, sums to total within tie
drift) and `Solution.announced` ride beside the locked shapes.
**Reductions and theorems, all test-armed**: announced=1 IS perfect
foresight BIT-EXACT; a surprise that never comes changes nothing
(time-consistency); surprise >= foresight ALWAYS (the stitched plan is
feasible for the full LP); earlier news never hurts (monotone in a).
**Prices are STAGE-LOCAL duals**: post-announcement months' duals ARE
the derivative (3e-08 in determinate regimes; the OLD kink kinds
survive the stitch unchanged — store-exactly-empty, and the staircase
corner where pre-build is exactly exhausted); committed months carry
the BELIEVED plan's duals marked `pre_announcement` — the seam term is
real and measured, and its "correction" is exactly as vertex-unstable
as the kinks, so it is labelled, never invented.

**M36 (the backtest; snapshots/foresight_scorecard.json): THE VALUE OF
FORESIGHT IS THE PRE-BUILD, TONNE FOR TONNE.** On the 2026 window,
losing all warning costs 39.2191 Mt unmet and full warning pre-built
39.2191 Mt — residual 0.0: M26's each-channel-erases-its-own-volume
identity on the information axis. Unmet 28.76 / 52.58 / 67.98 at
three / one / zero months' warning. The release channel survives
surprise fully (erases exactly its 23.4652 at every a — the
authorisation arrives WITH the news). **2022 is KNOWLEDGE-INSENSITIVE
to the digit** under its sourced announcement calendar (March 1,
doe_spr_history): a no-scarcity event gives the early months nothing
worth doing — M25's reading confirmed from a new axis. Sensitivity
(SPR carry ±20%, window ±1 month): the value of foresight IDENTICAL to
the fourth decimal — pinned by the warning months' logistics slack and
nothing else. **Like-with-like gains an information axis: a surprise
figure may only be compared against its SAME-WINDOW foresight twin.**
The December spillover (tail honouring the silo's year-end bound) is
recorded, owned by the seasonal dataset.

**M37 (the console)**: "the world learns: [from the start / at month
N]" POSTs `announced` through /api/shock, which STAYS a pure stateless
pipe; the SURPRISE badge follows the SERVER's `vm.announced`, never
the select; the FORESIGHT_EXPLAINER (shared CLI/console, the M15 rule)
now names the mode — and its stale "month 1 is the first shocked
month" claim, wrong since M26's pre-build, is gone. CLI:
`python -m engine.shock <scenario> --announced N`. Driven live:
52,448.8 foresight → 75,478.6 at-onset, the engine's number to the
digit, zero console errors.

## What M32–M33 added (the backtest, and the seasons on screen)

**M32 — the first backtest to score the BASELINE**
(`tools/m32_seasons.py`, `snapshots/seasons_scorecard.json`). The US
grain cycle troughs EXACTLY in the observed month (August) with nothing
fitted to the stocks series; amplitude ratio 1.088 (deeper is
structural: one sourced silo bridges the world's unprofiled harvests);
near-harvest points −2.0%/−2.0%, deep summer −34.1%. Sensitivities
(carry ±20% ×2, harvest amplitude ±20%): ZERO flips. The LNG winter
divergence is recorded, not tuned: reality holds 4.7–4.9 Mt through
Jan–Mar, the model dumps to zero — M25's carry-vs-gradient rule again,
with the footprint pinned so it cannot change silently. **THE WINDOW
SWEEP is the phase's payoff**: the same 4-month Hormuz closure costs
82.7 Mt landed at month 1 vs 37.9 at month 9 — 2.2× from the calendar
alone, decomposing into WARNING TIME (damage saturates at ≥4 foreseen
lead months; three late windows identical to a tonne) and the winter
LNG overlap. Like-with-like for a baseline backtest: compare at the
READING DATES (quarterly closings = periods 2/5/8/11 under the 2026-01
origin), and flag the Mar-1 point (partially constrained by the
opening's interpolation).

**M33 — the seasons on screen.** Months carry their NAMES (the M27
reversal above); the scrubber readout says "Aug · 851 Mt in tanks ·
27.1 Mt drawn"; store rows and authorisation chips name months; the
M27 stationary short-circuit legitimately never fires on the seasonal
baseline, so the page ships twelve layer sets — measured 868 KB
against M27's 241 KB stationary / 907 KB shocked, pinned under a loose
ceiling so growth cannot pass unnoticed. Driven in the live browser:
scrub, panels, zero console errors.

## What M28–M30 added (Phase 6: the seasons — probed, then built)

**M28 (the shapes, sourced).** Staged in `data/m28_staging/`, wired into
nothing yet: harvest calendars (US complete per-state from
`nass_fcdate10`; RUS/IND/ARG/EU sourced verbatim; China half; UKR/BRA-soy/
CAN/AUS carry flagged recollection labels), monthly LNG shapes (Eurostat +
JODI — and the finding that **EU gas consumption peaks January at ratio
2.5 while EU LNG imports peak APRIL at 1.3**, because reality's gas
storage sits between them and this model has none — which shape a node's
demand carries is M31's argued call), the US quarterly grain stocks cycle
(NASS, 105.2 → 473.1 → 321.6 → 188.3 Mt — wheat in ANTIPHASE to corn, so
the grain profile must be the production-weighted blend), **the LNG tank
re-hunt LANDED** (GIIGNL 2026 parsed whole: world 98.6 Mm³ = 41.4–44.4 Mt
at the sourced 420–450 kg/m³ band — about 1.2 months of world trade, less
than the US SPR alone holds of crude), and crude measured flat (±1.9%).

**M29 (the probe; `tools/m29_probe.py`).** Floor-everywhere fails the
harvest world; cycle-everywhere end-dumps the flat one; the per-store
split passes both — the human chose the split 2026-08-26. The annual
price identity re-derived as the demand-share-weighted mean (worst gap
1.7e-8 across five determinate regimes). Two toy-design lessons worth
keeping: a toy without production slack makes the end-dump INFEASIBLE and
so proves nothing, and a single-node toy prices store margins on ties
until it gets an import channel. Two kink kinds catalogued (capacity
vertex wearing a month; exactly-empty-at-zero-shortage wearing a tank);
`verify_prices` remains the referee — it needed NO change, fifth time,
because it perturbs multiplicatively at the base layer and profiles are
multiplicative.

**M30 (the mechanism).** `profile` + `calendar_origin` + per-store
`boundary` in loader/solver/shock; the `*_base_in` accessor split is the
load-bearing detail (scenario books read the base layer, the season
re-multiplies on top — the M23 `_evolve` trap's seasonal twin, closed
before it opened). Proof: pre/post-M30 snapshots of the real dataset
compare with **ZERO differences above 1e-9**; eight new invariant tests;
`VALID_OPS` still 8 (seasonality is data, not a shock).

## How to run

- `run.bat` — one double-click: the map on port **5087** (or `python app.py`).
- `python verify.py` — smoke test; `--restart` replaces a stale server.
- `python -m pytest tests/ -q` — the full suite (invariants + unit tests).

Headless engine CLI (arrives by milestone):

- `python -m engine check` — query the world dataset (M1); also
  `nodes`, `node <id>`, `routes <a> <b>`, `chokepoint <id>`, `sources`.
  (This line read `python -m engine.inspect` until M82; no such module
  has existed since M1 shipped `engine/__main__.py`.)
- `python -m engine.solve` — the baseline world: top flows, chokepoint
  utilizations, prices (M2).
- `python -m engine.shock scenarios/suez_closed.json` — impact report
  ranked by who got hurt (M3).

## What M38–M41 added (Phase 8: the fear — probed, then built)

**The mode is a HEDGE: one shared present, several contemplated
futures.** `shock.solve_hedged(world, branches, branch_month)` —
branches `{"probability": p, "scenario": ... | None}`, probabilities
strictly positive summing to 1 (reject, never renormalise), every
branch's physics starting AT or AFTER the branch month (a branch that
rewrites the shared past is refused). ONE LP: the head block is the
BASELINE world's months `1..b-1`, each branch a tail block from
`_remaining_world(apply(world, scn), b, zero seam)`, and **the seam is
a VARIABLE** — the shared closing stock, chosen knowing every branch
pulls on it (the whole formulation difference from Phase 7's stitch,
where it was a solved constant). Tail objectives and duals are
p-scaled; `_extract(..., dual_scale=p)` divides them back so a branch's
conditional prices obey the M17 identity per branch (probed exact at
M38 in both determinate regimes). The hedged Solution's locked shapes
carry EXPECTED values, stated everywhere; per-branch conditional
Solutions ride in `branch_detail`, realized costs in `branches` —
detail added, never substituted. S=1 DELEGATES literally (bit-exact
both flavours, test-pinned); v1 limit `branch_month >= 3` (at 2 the
shared block is a single period, and M23's no-store-columns rule would
sever the link). `VALID_OPS` stays 8 — fear is a parameter of the
QUESTION, like the announcement. Theorems test-armed on the real
dataset: sum_s p_s x foresight_s <= E[hedged] <= E[fearless], the
fearless event cell being exactly `solve_surprise` (the Phase 7
cross-check rides along for free). **M39 refactored `solver.solve` into
`_build` + `linprog` + `_extract` to make block assembly possible
without duplication — proven bit-exact by a ZERO-differences
snapshot.** CLI: `--contemplate --probability p --branch-month b`.

**M40 (the backtest; snapshots/fear_scorecard.json): THE IMPLIED FEAR
IS ~10%, AND THE FAILED HALF IS A FINDING.** The kickoff's extraction —
what p makes the hedged model hold Japan's observed 4.803 Mt end-Feb
(JODI) — **fails identifiably**: japan's own tanks stay at ZERO for
every p (0.76 Mt at p=0.9), because even FORESIGHT drains japan by
February and parks the pre-build in other nations' spare tanks.
**No p can close what p=1 leaves open.** (The EXPLANATION M40 gave —
"a world planner insures COLLECTIVELY at the cheapest tank; reality's
stocks are NATIONAL", owned by the central-planner design — was
**WITHDRAWN at M61**; see "What M60–M61 added". The observation
stands; the cause does not.) Re-targeted on the world's total LNG
seam stock (conceding the location, keeping the sourced quantity), the
extraction lands **p in [0.10322, 0.10332]**, robust to halving or
doubling the target (0.097/0.131), and explained first-order by
arithmetic: two months' cryo rent over the switchable tranche value,
34.51/303.01 = 0.114, less a freight wedge. **The decomposition is the
depth finding**: across the curve the unmet erased is 39.219 Mt —
M36's value-of-foresight TO THE DIGIT — equal to the all-commodity
seam gain tonne for tonne (M26's identity on the fear axis), splitting
into LNG 12.537 + crude 26.682 (M26's SPR-headroom figure), with the
cheap-carry crude channel pricing in at p ~ 0.005 long before any LNG
tonne is stored: **the fear threshold is per-commodity, ordered by the
rent on the tank.** Insurance at the implied p: premium 327.71 buys
21,048.06; break-even 0.0153 <= implied p is a THEOREM (fearless is
feasible for the hedged programme). Sensitivity: carry ±20% moves the
implied p near one-for-one (0.127/0.079); window ±1 month moves it
NOT AT ALL — the seam prices the event's ONSET, and the pre-build
saturates on two months' logistics before duration matters. The
honesty clause on every output: the implied p is model- and
event-conditional — an implied volatility, NOT a hazard rate — and is
never written into the dataset as fact. **The rolling-fear gap is
recorded, not modelled**: the null branch dumps the moment the branch
resolves quiet; reality rolls its fear forward — rolling-horizon
territory, out of scope.

**M41 (the console)**: "the world fears: [nothing / these shocks, at a
probability]" (default 10.3% — the implied fear) POSTs `contemplate`
through /api/shock, which STAYS a pure stateless pipe; in contemplate
mode the view model draws the BASELINE world (a fear is not a closure
— lanes stay open, the feared ops still chip) with the expected
Solution on it; the HEDGED badge follows the SERVER's
`vm.contemplated` (the Solution's own branch records), never the
inputs; the two knowledge modes refuse to combine in plain English.
Driven live: branch realized costs and the seam fill match the M40
scorecard to the digit. **The checkpoint's japan-strip prediction was
overtaken by M40's finding and recorded as such** — the strips that
hold are southeast_asia/india/europe_nw, exactly where M40 said the
fear sits.

## What M42–M45 added (Phase 9: the visual redesign — the atlas)

**SUPERSEDED AT M83 as a look** (paper, inks, multiply blending, faces,
"the protected spine" item 1). What survives: width is tonnage, red only in
shocked states, ghost lanes, no coastline, the `[hidden]` rule, the
headless-capture trap. Read "What M83 added" and DESIGN.md instead.

**The world is THE STATISTICAL ATLAS** (human's choice 2026-08-29 from
a structured hand; seed baff7a22; PRODUCT.md and DESIGN.md are now the
design authorities — read DESIGN.md before touching anything visual).
The map is a printed plate: aged-paper ground with a REAL grain
material (static/grain.png, seeded, provenance embedded as PNG tEXt,
regenerable by tools/make_grain.py), engraving ink, three spot inks,
hairline rules, and type from LOCALLY-INSTALLED faces probed against
the font registry (the M0 rule applied to typography): Perpetua
Titling MT cartouche, Century Schoolbook annotations (italic = place
names), Franklin Gothic Book marginalia/controls, Cambria tabular
figures, Consolas only for the CLI-matching timeline.

**The protected spine — never soften these:** (1) flow bands carry
`mix-blend-mode: multiply`, so overlapping spot inks print honest
near-black where the world's plumbing converges; (2) width is
tonnage (√volume, unchanged since M4); (3) **the ALARM second ink
(#a02818) prints ONLY in shocked states** — the baseline may never
show it. Deltas print green (grew) / alarm (shrank) / violet
(reversed); SURPRISE and HEDGED are double-rule printed stamps.

**The cartography:** a graticule + double-rule frame, DELIBERATELY not
a coastline — node xy is schematic (canvas + DISPLAY_NUDGE), so real
coasts would put countries off their shores. **Ghost bands (M43):** a
lane the shock empties prints as a hatched ghost along its OLD route
at its OLD width (shared vmax) in the shocked view only —
`mapview._ghost_arcs` → the `ghost_arcs` macro → `#ghost-arcs`; month
layer sets carry no ghost key so the annual ghosts persist under the
scrub. The plate's bottom band carries the imprint line. The console
is the plate's printed apparatus and lives BELOW the map.

**Traps and rules this phase left behind:** `[hidden] { display:none
!important }` exists because flex containers silently defeated the
hidden attribute since M5 — keep it. The column stacks at 1000px ('the
map is the page' — the finish reviewer's ruling); the title steps down
at 420px. Headless Edge CANNOT produce valid captures below ~500px
width (it clamps the layout and crops — proven at M45); mobile claims
need real device emulation. The direction contract is the opening
comment of templates/map.html; the finish review's protocol artifacts
live in .impeccable/. All behavioural pins survived: suite green
throughout, every mode driven live to the digit.
## What M60–M62 added (Phase 13: the nation as chooser — the claim it retired, and what pooling is worth)

**THE LOCATION IS NOT CHOSEN — IT IS A TIE, and that retires an
explanation this project had published twice.** M60 put four candidate
explanations on trial cheapest-first, every expectation committed
before its number was read, and (a) confirmed with both expectations
wrong: forcing japan to hold JODI's observed 4.803 Mt through the seam
costs **EXACTLY 0.0e+00**, the free region bisects to **5.984 Mt**
(observed target 1.181 inside it), the world LNG seam total is
**12.537 Mt under every pin, level and nation tried**, and a 0.01%
carry bump moves china's whole 8.603 Mt holding with that total
unchanged. Row (b): the ten unsourced free tanks REMOVED leaves the
seam total **12.537 against 12.537** — the 23.008 Mt of obligation-free
tankage decides WHICH tank, never HOW MUCH. Row (c): the fungibility
leak is **100.0%**, so the home-discharge rule is inert and its
per-store sourcing hunt closed before it was run. Row (d) not reached,
its motive gone with (a).

**M61 is a RETIREMENT AND A FLAG, not a mechanism** (the human's choice
at M60's stop, 2026-09-13). **M40's and M48's "a cost-minimising WORLD
planner insures COLLECTIVELY at whichever tank is cheapest" is
WITHDRAWN** — the sentence was describing the tie-break. The
OBSERVATION survives (japan's tanks hold 0.0 at the seam at every p; no
p closes what p=1 leaves open) and every QUANTITY finding is unaffected
(M40's implied fear, M36's value of foresight, M26's
each-channel-erases-its-own-volume identity are all HOW MUCH, measured
identical whichever tanks hold it). The retraction is written into the
two GENERATORS so a re-run cannot republish it; the committed
scorecards keep their wording as dated records, because nothing about
their numbers moved. `test_the_location_of_the_precaution_is_indeterminate`
is the armed guard: if pinning japan ever COSTS something, the location
has become determinate and the retired sentence is on trial again —
**read it, do not re-pin the number.**

**The positive deliverable is `shock.verify_locations`** (see the
determinacy-basis invariant above), `tools/m61_locations.py` and
`snapshots/location_determinacy.json`, plus `--verify-locations` on the
shock CLI. **The pin had M60's bug one step further out**: a release
computed from `obligation_level` instead of the COMPOSED floor hands
back more than it took, so a floor store with a positive opening spends
the post-window months below its curated opening — measured on the US
SPR at **−1,068.51**, a restriction making the world a thousand units
cheaper, against **+7.54** for the corrected pin. M60 never hit it
because it only pinned cycle stores and floor stores opening at zero.
The general instrument reproduces M60's hand bisection to **1.4e-04 Mt**
inside its own stated 2.0e-03 resolution.

**A count corrected, not patched**: the LNG stores are **TWELVE**, and
have been since M31's own commit — `argentina` consumes 0.7495 Mt/yr of
LNG and has no tank. M31's notes, this file and M60's probe all said
thirteen. Whether argentina should have a tank is a DATA question for
the next round, at the M50/M56 standard.
**M62 (the backtest; snapshots/national_ownership_scorecard.json): THE
POOLING PREMIUM IS 514.76 — 1.33% OF THE BILL — AND IT IS A SUPPLY
COST, NOT A LOCATION COST.** The twin is **EQUAL MONTHS OF COVER**
(nation *i* holds `S x own LNG demand / world LNG demand`, total held
FIXED, seam-window pin), which is the `days_of_cover` shape M52's
obligations already carry. **The decomposition is FOUR-way and asserts
its own closure** (6.8e-13): shortage **+625.77**, carry **+118.58**,
freight **−39.92**, relay **−189.68** — a two-way carry/rest split
reported one number where three were moving in two directions. So
national ownership is **CHEAPER TO MOVE**: freight and relay fall
229.60, mostly RELAY (transshipment 2,268 → 2,078 Mt), because pooling
concentrates stock in china's spare tanks and relays it out. What it
costs is SUPPLY. **A national obligation is a FLOOR** ("hold at least",
never "hold exactly"), so the world holds **2.0652 Mt more** than the
pool chose — and **EXTRA STOCK HELD == DEMAND NOT SERVED, tonne for
tonne (gap 8.9e-16)**, M26's each-channel-erases-its-own-volume
identity running BACKWARDS on the ownership axis. Those tonnes price at
**303.01/t**, exactly the dataset's `switchable` LNG tranche (`captive
core` is 613.76), so M17 drops the cheapest-to-lose buyers rather than
a flat penalty. **The figure is a LOWER BOUND by construction**:
floors-plus-caps is a subset of floors-only. Sensitivity: carry ±20% →
±25.688 **symmetric** (which is *exactly its own carry component* —
±20% of 118.58 — because the rest is shortage and shortage does not
care what a tank costs); window ±1 month barely moves it (the seam
prices the ONSET, M40's finding on a new quantity). **Honesty clause on
every output: model- and event-conditional, never an estimate of what
pooling would cost in the world.**

**THE FRONTIER, the phase's sharpest sentence: above S\* = 10.1286 Mt
equal national cover is IMPOSSIBLE, not dear** — binding first on
europe_nw, which takes 20.0% of world LNG demand against a 2.029 Mt
tank (M31 could source only Europe's STRATEGIC layer). The implied fear
holds 4.441 Mt → FEASIBLE; foresight holds 12.537 Mt → NOT. **At the
stock a frightened world chooses to hold, every nation can carry its
own share; at the stock a world with FORESIGHT holds, it cannot.**

**JAPAN'S TANK IS THE RIGHT PLACE ON FREIGHT AND THE WRONG PLACE ON
RENT, which gives M40's observation a mechanism at last.** Forcing 1.5
Mt (M60's node-sweep volume, so the axes compare) into japan all year
costs 139.17 against a carry of 148.26 — the move **SAVES 9.09** in
freight and relay; south_korea likewise (−3.71); every other nation is
positive. Beside M60 (the location is a TIE, 0.0e+00) and M61 (ten of
twelve tanks indeterminate): **the model leaves japan empty not because
japan is a poor place to store, and not because a cheaper tank wins,
but because nothing in a riskless model will pay the cryogenic rent.
Fear buys the QUANTITY and never the ADDRESS.**

**Two things the dataset said back.** (1) **The fixed-total twin is
blocked BY THE DATA**: japan and korea are cycle stores closing at
sourced JODI openings of **2.41x** and **3.10x** their equal-cover
shares, so capping them there is infeasible — the two nations whose
levels this project SOURCED already hold far more than equal cover
while the ten unsourced hold nothing, which is M60 row (b)'s curation
asymmetry quantified. (2) **An expectation wrong IN KIND**: the flag
re-read cannot deliver M61's tie/cost verdict at all, because the
hedged path allows only an ALL-YEAR floor (`_head_world` forbids an
authorization on the baseline world) and **carry is 90–100% of every
penalty** — the same swamping M60 measured. The clean flag verdict is
the FORESIGHT one, already committed at M61.

**And the spec's premise was void, which is recorded rather than worked
around.** The kickoff asks M62 to re-run M40's extraction "under the
surviving world"; M61 was outcome (a) and changed NO world, so a
re-run returns M58.6's numbers by construction. M62 does a cheap SPOT
CONFIRMATION instead (world seam 4.4414 vs the committed 4.441, japan
0.0000 vs 0.0) — which turned up **a second stale constant**:
`m60_probe.py` hardcoded `IMPLIED_P = 0.17437` where M58.5/M58.6 had
moved the scorecard to **0.17358**. M60's headline never used it (a
FORESIGHT pin, exactly 0.0e+00); its secondary hedged row ran at a fear
0.0008 too high. **Fixed structurally: read it from the scorecard,
never hardcode it** — the same answer `snapshots/leverage_census.json`
still needs. **`verify_locations` now REFUSES a hedged or surprise
Solution**, whose totals are an expected value and a stitched one; the
documented workaround is an all-year floor with the carry decomposed.

**What Phase 13 did NOT close, stated plainly**: japan's observed 4.803
Mt is still unreproduced at any p, and holding stock where it is owned
needs national ownership as a **CONSTRAINT** rather than a preference —
a different model. The fixed-total premium stays blocked. The
rolling-fear gap is untouched. `argentina` still consumes 0.7495 Mt/yr
of LNG with no tank (a DATA item at the M50/M56 standard).

**M62.5 (the live drive, folded in when M63 was struck): IT PASSED TO
THE DIGIT, AND FOUND A THIRD STALE FIGURE — this one on screen.**
`hormuz_2026_timed` hedged at the implied fear reported **37,091.2**
against the scorecard's **37091.2245**; the HEDGED stamp printed in the
alarm ink (a shocked state, so the M42 spine holds), the authorisation
chip read "authorise 23.5 Mt … Mar+" (M27's AUTHORISE-never-draw rule
and M33's month names both intact), zero console errors. **But the
console's fear input was `value="10.3"`, hardcoded in the markup at
M41** and four re-extractions out of date (M53/M57/M58.5/M58.6 →
0.17358), so the page called 17.4% "10.3%, the implied fear" — a 68%
relative error on a figure it names as a measurement.
`mapview.IMPLIED_FEAR` now **READS the scorecard** and the template
renders `vm.implied_fear_pct`, which is the fix M49's own comment beside
`IMPLIED_HAZARD` had already written down and M41 had not followed.
`IMPLIED_HAZARD` is stale only in the fifth decimal (displays as 5.93%
either way) and is deliberately left alone.

**THE RULE THIS LEAVES, and it is the session's most portable finding: A
FIGURE THAT WAS MEASURED BELONGS TO THE ARTIFACT THAT MEASURED IT, and
every consumer reads it from there.** Three occurrences in one session —
M60's `IMPLIED_P` constant, M41's markup literal, M61's
twelve-vs-thirteen LNG count — are a pattern, not bad luck. Armed by
`test_no_measured_figure_is_hardcoded_where_it_can_go_stale`, which
checks both live copies against the scorecard AND greps the markup so a
literal cannot creep back onto the page (proved to fire by putting
M41's 10.3% back). **The fourth occurrence — `leverage_census.json`
stale against today's bill — is CLOSED at M64, and it was a different
shape from the other three, which is the lesson: it had no hardcoded
copy anywhere. It went stale IN PLACE, in a file that recorded its own
blindness in a field nobody read.** Its shocked world had stopped going
short, so **all 41 tranche leaves ranked at leverage EXACTLY 0.0** —
inert by construction, not by measurement — with `unmet: 0` sitting on
the file's face since M58. So the rule gains a second half: **a figure
that was measured belongs to the artifact that measured it, AND
something has to check that the artifact still means what it says.**
`test_the_leverage_census_still_sees_what_it_claims_to_rank` is that
check and needs no solve at all.
**Two things M64 left that the next data round must not re-learn.**
(1) **The census now measures THREE worlds** — baseline +
`hormuz_2026` + `hormuz_closed` — ranked on the worst across them,
each reported separately, and `python tools/m56_leverage.py --survey`
re-derives the aim rather than restating it. Both shocked worlds are
load-bearing: **25 of the 29 revived tranche leaves are visible ONLY in
`hormuz_closed`**, so a single-shock re-aim would have left the census
blind. (2) **THE REASON, which is the durable finding: a stop-price is
load-bearing only in a shock deep enough to reach its own tranche.**
Crude demand is an `inelastic core` (93%, at the REMEMBERED 1,000/t)
over an `elastic margin` (7%, SOURCED at 760.19); a 167.6 Mt
disruption strands only the margins, and it takes 411.5 Mt to cut into
the core. **Depth, not tonnage, is what exposes a remembered demand
figure** — and `iran_blockaded` is the standing counter-example on the
other side, stranding 10.55 Mt while biting nothing, because the
demand it strands is untranched grain.

## What M65 added (Phase 14: duration surprise — the probe)

**M65 is a probe that STOPPED for the human's choice, ANSWERED
2026-09-20: build the single re-learn, run the console milestone, keep
the same-true-window denominator.** `tools/m65_probe.py`,
`snapshots/duration_probe.json`; expectations git-committed (`2a32a4e`)
BEFORE the first run, scored by the probe from its own run: 7 held, 5
wrong.

**The instrument is `chain()`**: a list of `(from_month, believed
scenario)` stages, each a foresight LP on the remaining horizon via the
shipped `_remaining_world` — `solve_surprise`'s stitch iterated. The
world learns the first month reality contradicts the belief,
`L = min(B, E) + 1`. It reproduces the shipped `solve_surprise` to
1.7e-10 and a hand-checked toy to the digit. **THE HONEST DENOMINATOR
on the duration axis: a wrong-belief figure is compared only against
the foresight solve of the SAME TRUE WINDOW (and the same announcement
month) — never against the foresight solve of the BELIEVED window,
which is a different event** (M26's 100% / 36.7% are that neighbour).

**What it measured on the 2026 event (truth: months 3–6):**

- **ASYMMETRIC 23 TO 1.** One month too short costs 6,869.99 (17.7% of
  the bill); one month too long 299.05.
- **TOO SHORT STRANDS TWO THINGS: the stock not built AND the strait
  berths thrown away.** A believed plan empties its reserve by its
  believed end (SPR drawable on the eve of learning: **0.000** at every
  short belief), and in month 3 it **leaves 8.31 Mt of a THROTTLED
  strait unused**, burning stock to dodge the war-risk premium. The
  identity closes to 1.5e-10 at B = 4, 5 and leaves 1.116 Mt at B = 3.
  **LNG is 32–37% of the stranded tonnes** — the scoping claim that LNG
  "has nothing to say about duration" is true of the PRE-BUILD only.
- **TOO LONG IS RENT ONLY UP TO B\* = 8** (the SPR's sourced 97.408 Mt
  capacity). Beyond it: a self-inflicted LNG shortage in months 4–6
  beside 26–31 Mt of unused SPR. **The strait carries M26's 81.327 Mt
  at every belief ≥ the truth and BELIEF ONLY PICKS THE MIX** (crude
  61.816 → 71.944 against LNG 10.128 → 0, an exact swap) — M26's
  finding on a third instrument.
- **REPEATED DISCOVERY BUYS NOTHING over a single re-learn (≤ 1.5e-10)**,
  because nothing is drawable at a catch-out: all the damage is done by
  the FIRST belief, which sets the pre-build.
- **Duration composes with `announced` MECHANICALLY, not economically,
  and the interaction flips sign**: no warning shrinks the too-short
  penalty to 0.09% of itself and AMPLIFIES the too-long one 4–5.7×.
  **Any duration figure must state the announcement month it was read
  at.**

**Two facts M66 inherits**: `solve_surprise`'s assembler ASSERTS the
committed head never goes short, and a believed head does
(`_assemble_path` tolerates it but returns an empty `shortage_detail`);
and its `announced <= first physical month` guard forbids a tail that
starts inside the window, which duration surprise needs —
`_remaining_world` was checked and handles it. **Not measured, and
labelled so**: why B = 12 steps up again, and revisions arriving BEFORE
the believed end. `duration_probe.json` has no direction test until
M67's scorecard — the M64 lesson, logged rather than forgotten.

## What M66 added (the duration surprise, built as probed)

**`shock.solve_duration_surprise(world, scenario, believed_end=None,
announced=1)`** — the fourth knowledge mode, beside `solve_surprise`,
`solve_hedged` and `solve_rolling`. The world learns of the shock at
`announced`, BELIEVES it ends at `believed_end`, commits to that plan
until **the first month reality contradicts it — `L = min(B, E) + 1`**
(B+1 if it believed too short and the strait is still shut; E+1 if too
long and it reopened), then learns the whole truth and re-plans. Up to
three pure foresight LPs on `_remaining_world` (baseline / believed /
truth); no policy rule; a one-month tail uses M47's `solve_block`. A
SINGLE re-learn, by the human's choice at M65's stop — M65 measured
repeated discovery at <= 1.5e-10 over it. `VALID_OPS` stays 8: the
belief is a parameter of the QUESTION. CLI: `--believed-end B`
(composes with `--announced`; REFUSES `--contemplate` / `--feared` in
plain English — wrong about the length of something merely feared is a
different question).

**The reductions are DELEGATIONS, so they are bit-exact for free**: no
belief, or a belief equal to the truth, IS `solve_surprise(world,
scenario, announced)`. Proved by `python tools/m66_reduction.py` — 0
snapshot differences AND an exact no-tolerance gap of 0.0e+00 on four
pairs. **`believed_end=None` must delegate BEFORE any other rule runs**
(test-pinned): the one-ending check below must never make a scenario
that asked no duration question newly refusable.

**THE HONEST DENOMINATOR, confirmed by the human: a wrong-belief figure
is compared ONLY against its SAME-TRUE-WINDOW, SAME-ANNOUNCEMENT twin**
— the same call without `believed_end`. Never the foresight solve of
the BELIEVED window (a different event; M26's 100% / 36.7% are that
neighbour). The theorem is armed on it: the stitched plan is feasible
for the twin's LP, so a negative regret is the instrument.

**`Solution.period_shortage_detail` is new and ADDITIVE** — {node,
commodity, tranche, month, unmet, bound_dual (the month's RAW upper
marginal)}. It exists because `solve_surprise` takes its tranche story
from the tail's stage-wide aggregate, which is only right because its
head never goes short (it ASSERTS so) — and a believed head DOES. A
stitch that commits only some of a stage's months needs the solver's
own per-month numbers. Pre/post snapshot of the solver change: ZERO
differences. **`snapshot.py diff` is NOT a before/after proof** — it
compares against the frozen Phase 1 fixture; use `compare` on a
before/after pair.

**Prices**: committed months carry the believed plan's duals, MARKED
`pre_announcement` (baseline months) or `believed_duration`
(wrong-belief months); months from L on carry neither and their duals
ARE the derivative (toy: cut-off month exactly 540 = 0.6 x 700 + 0.4 x
300, open month 5, both against perturb-and-resolve). **V1 limit,
refused in plain English: every physical change must share ONE ENDING.
Starts may differ — a PHASED shock (`spr_2022`: sea lanes 3-12,
pipelines 6-12) is one claim about one ending, and a phase that would
start after the believed end is simply not believed in. The first cut
demanded one shared WINDOW and refused 2022 outright; caught by reading
M67's inputs before M66 was committed.**

## What M67 added (the duration backtest, and an exchange rate that is a SHAPE)

`tools/m67_duration.py`, `snapshots/duration_scorecard.json` — both
events, 39 cells, through the engine; armed by
`test_the_duration_backtest_direction_holds` (proved to fire).

**THE VERDICT: being wrong about how long a shock lasts is ASYMMETRIC
23 TO 1.** One month too short costs 6,869.99 (17.7% of the bill, 12.31
Mt unserved); one month too long costs 299.05 (rent). Zero sign flips
under carry ±20% (too-short moves 0.2% — a shortage does not care what
a tank costs; too-long moves 11–12%) and window ±1 (asymmetry 12.9–41.5,
the too-long side climbing as the truth nears B\* = 8). **2022 scores
ZERO** — largest regret 3.85, unmet 0.0000 over 18 cells — the third
instrument (M25, M36, M67) to find that a no-scarcity event gives
ignorance nothing to cost. Its regrets are freight noise; read nothing
off their order.

**THE TWO KINDS OF IGNORANCE DO NOT ADMIT ONE EXCHANGE RATE (spread
3.06×), and the SHAPE is the finding.** Losing ONSET warning is CONVEX
(1,969 then 12,333: the pre-build saturates on two months' logistics);
losing CONTINUATION warning is NEAR-LINEAR (~7,000 a month). So a month
of continuation warning is worth 3.49× a month of onset warning read at
one month and 1.14× at two. **Warning that a shock is coming has
increasing returns that then run out; warning that it will continue pays
the same every month.** `admits_one_number` is a COMPUTED field in the
scorecard. And the rate is conditional on the announcement month: the
continuation curve's first point is 6,870 at announced 1 and 6.47 at
announced 3 — **state the `announced` any duration figure was read at.**

**THE LIKE-WITH-LIKE TRIPWIRE**: at belief 7 the honest twin gives
+299.05 and the foresight solve of the BELIEVED window gives −977.98 —
"being wrong is cheaper than knowing", which the theorem forbids of the
honest one. Two events, not two estimates. The test requires opposite
signs and > 500 between them; **a firing is a STOP-and-report, never a
band to widen.**

**The M62.5 rule, fifth sighting, first one caught before it spread**:
the Phase 14 kickoff quotes M36 as 28.76 / 52.58 / 67.98 Mt; today's
`foresight_scorecard.json` reads 0 / 7.37 / 31.59. M67 reads the
SCORECARD and cross-checks it against its own solves, refusing a stale
one. **A spec's quoted figure is a recollection of an artifact; read the
artifact.**

**Operational, and it will bite again: the full suite takes ~25 minutes
and outlives the tool's 10-minute cap.** Launch it DETACHED (PowerShell
`Start-Process`, output to a file with a completion marker) and never
edit the tree under it.

## What M68 added (the console: the world's guess on screen — PHASE 14 COMPLETE)

**"the world expects this to last: [as long as it does / until month
N]"** POSTs `believed_end` through `/api/shock`, which STAYS a pure
stateless pipe and runs `solve_duration_surprise`; it composes with
"the world learns" (both stamps light) and refuses the two fear modes
in plain English — and in the JS a belief and a fear switch each other
off visibly. **The MISJUDGED stamp follows the SERVER's `vm.believed`**;
a belief equal to the truth returns none, because M66 delegates it to
the ordinary solve. Driven live to the digit against the CLI and
`duration_scorecard.json`.

**A stamp is a CAPTION, not a paragraph** (DESIGN.md "Stamps"; the
siblings run ~60 characters). `vm.believed.stamp` says belief, truth
and direction (pinned at <= 90 characters — the first cut printed 200
in capitals); `vm.believed.detail` is the hover slip and carries the
learned month and the honest denominator. **The console's bill compares
against the BASELINE, as it has since M5**, so under a belief its
change contains the shocks as well as the mistake: at a July belief
+2,654.4, of which the mistake is 299.05. The mistake's cost is against
the no-belief twin, which the console does not solve (offered as a
follow-up, not built).

**`modLabel` has no case for the belief**: M27's rule is for OPS, and a
belief is a parameter of the question (`VALID_OPS` still 8) — knowledge
controls live in their own console rows, never in `state.mods`. **An
emptied shock list must take every knowledge stamp down**, or the alarm
ink prints on the undisturbed baseline: M68's did; **SURPRISE, HEDGED
and ROLLED did not until M68.5** (the human's yes, 2026-09-21), which
also made an emptied list SUPERSEDE a solve still in flight
(`++applySeq`) — without it a slow reply landed after CLEAR ALL and
painted the whole shocked world back over an empty chip list (measured:
a 37,091.3 bill beside zero chips). **A new knowledge stamp needs its
`update<Name>Badge(null)` in `applyMods`' empty-list branch**;
`test_an_emptied_shock_list_takes_every_knowledge_stamp_down` reads the
template's stamps and fails by name if one is missing. **Run everything under `.venv\Scripts\python.exe`** —
bare `python` on this machine is the system interpreter with scipy
1.18.0, not the venv's 1.18.1.

## What M70.5 added (the European openings cycle — and the sentence that explains five wrong expectations)

**A CYCLE STORE IS A DECISION; A FLOOR STORE IS A GIFT.** The human
chose CYCLE for the two ALSI-sourced European LNG openings (2026-10-21,
at M70's stop). Baseline 37,116.54 → 36,942.40 (carry −176.07, freight
+1.93, prices unchanged, nothing short, nothing saturates); the tanks
drain first-chance and rebuild by December as japan's and korea's do.
Expectations committed before the regeneration (`c060bc7`), scored:
ten held, five wrong — and **the five share one cause M70 could not
see: a cycle store OWES its opening back by December, and in a shocked
year that rebuild is DEMAND, tonne for tonne (M62's identity wearing a
cycle store).** Frozen as floors the 2.04 Mt were a pre-build the
dataset had done for free; cycled, foresight has to build it (value of
foresight 37.52 → 39.56, +2.0409 to the fourth decimal), the surprise
world finds the tanks empty and owing, a too-long belief rebuilds them
dear (too-long regret 356 → 477), korea's mandate stops being
gas-local, and the fear buys the whole target again (implied p 0.059
→ 0.152; pre-M70 0.174). **Before writing an opening level into a
store, decide which it is — the baseline bill, the fear extraction and
every surprise instrument read the two rules differently.**

**Two invariances the flip exposed.** The Hormuz twin's
no-authorisation gap is **8.1776 Mt under floors and 8.1776 under
cycles** — M70 blamed the frozen floors; it is the sourced crude
production block via M26's mix rule, erased by the SPR release
VACATING the strait. The foresight LNG seam total is **14.5258
whichever tanks hold it** (china and brazil take up exactly what the
European tanks let go): quantity determinate, location a tie — M60 on
a third instrument.

**REGENERATION ORDER IS PART OF A CROSS-CHECK'S PROVENANCE.** M61 reads
M60's committed free edge, and every driver since M61 ran M61 BEFORE
M60 — so M70's 0.127 Mt "disagreement" compared the new world's
instrument against the old world's trial. In order: **1.6e-04 Mt,
inside resolution.** The tool now writes `trial_predates_world` and
withholds the verdict on a stale trial; the test fails BY NAME on it.
Run `tools/m60_probe.py` before `tools/m61_locations.py`, always.

**The plateau classifier has THREE bounds now** (`tools/m48_rolling.py`):
a store flat at its MANDATE is held by statute (M58), flat at its
CAPACITY by physics (M70.5 — six full-tank months in the fearless
baseline were being counted as dread), and only a flat store strictly
inside both is held by fear. M61's basis vocabulary, applied to the
price identity.

**Korea's mandate is price-GLOBAL on the cycle world**: its 1.128 Mt
floor shifts the world's seasonal LNG build by one month and every LNG
importer's annual price by exactly 7/12 of the monthly cryo rent
(10.0649/t at 8 of 12 importers; no crude or grain price moves). M54's
"local footprint" is overturned and pinned as the uniform shift it is.

**The sensitivity record has a producer at last**
(`tools/m70_tranche_sensitivity.py`; collapsed world; reference solved
in-run; 24/24 hold; the 2022 shed's geography is a DIAGNOSIS column,
never a flip). **And the last hardcoded measured figure is gone**:
`mapview.IMPLIED_HAZARD` reads the rolling scorecard as `IMPLIED_FEAR`
reads the fear file (M62.5 left it; one round later it was 5.93% on
screen against 5.87%), and the guard test covers both.

## What M71 added (the re-run and the sweep — PHASE 15 COMPLETE)

**A BAND IS HONEST ONLY IF THE HEADLINES ARE READ ACROSS IT.**
`tools/m71_sweep.py` → `snapshots/stop_price_sweep.json` re-measures
every headline that rests on the crude `inelastic core` stop-price at
the band's floor (815.5), the carried value (1,096.6) and the ceiling
(1,548.8), with the retired 1,000 as a dated column. **The band is read
from the dataset leaf, never a tool constant; the generators are
IMPORTED from the tools that published each headline; the carried
column is cross-checked against the committed scorecards to the digit**
(worst gap 2e-04) — `test_the_stop_price_sweep_still_brackets_the_
scorecards` is the guard, and a firing is a STOP-and-report, never a
band to widen ("band" is the sourced interval on a value, not a
tolerance on a test). **Eleven headlines are ROBUST — identical at
every value — and one is BRACKETED: `hormuz_closed`'s bill moves by
109.466 Mt per dollar on either side of the carried value, the core
tonnes a permanent closure strands, with its unmet 428.8594 fixed.**
The number prices a fixed shortfall; it does not change it. The
robustness is M64's depth rule measured: the core never binds in a
world that is not short of crude, so M67's regrets, M62's premium and
M40's implied fear cannot move with it. **The implied fear is swept
through its seam and event unmet at the carried p**, identical to the
fourth decimal — the extraction would land on the same p by
construction, stated rather than re-run four times.

**`tools/m71_rerun.py` → `snapshots/hardening_scorecard.json`** is
M58's pattern extended to every instrument Phases 13 and 14 added: 37
rows before / floor world / after with the expectation per row —
**18 held, 19 moved as predicted, 0 unexpected**; the standing
identities re-read from the round's own records (strait 0.0 across the
BINDING storage rows — the IEA-wide release row has sat below the
ceiling since M57 and is listed apart; release residual 0.0; value ==
pre-build 0.0; M62 closure 0.0; clock 0.0; M61/M60 1.6e-04); the census
compared on the same aim (77 → 33 leaves; 44 LEFT because sourced;
nothing inert became load-bearing). **The next hunt list, by rank: the
LNG `switchable` stop-price ×4 (303.01 — M16's fallback iii, never
retrieved; it prices the Phase 4 overshoot, M19's peel, M62's induced
shortage and the top of this census), north_africa and norway LNG
production (GIIGNL's exports table, already in hand), iraq / uae /
kuwait / qatar grain consumption (USDA PSD).**

**Operational, seen three times this phase**: under a shared CPU the
regeneration driver took 1 h 25 min against M70's 40 min and
`verify.py --restart` could not bring the server up inside its 20 s —
the server was started detached and verified after. The M68.6 margin
item stands. Regenerate in dependency order: `m40_fear` before
`m62_ownership` and `m60_probe`; `m60_probe` before `m61_locations`.

## What M72–M75 added (Phase 16: risk aversion and the objective — the theorem, the tilt, and the tie)

**WITH TWO FUTURES, RISK AVERSION IS A RELABELLING OF THE FEAR.** The
CVaR of a two-point distribution is a convex combination of its two
outcomes, so `(1 − λ)E + λ CVaR_α` is a hedge at **`p′ = p + λ(1 − p)`**
(tail inside the event, α ≥ 1 − p; `p(1 + λα/(1 − α))` when it
straddles) — exact: toy 0.0e+00 across 27 cells, real world 2.7e-15.
**M40's implied fear (0.15171) is a RISK-ADJUSTED probability, the
λ = 0 end of a curve**, and its own clause now says so
(`tools/m40_fear.py` writes it; the scorecard regenerated with every
number identical). Generally **CVaR-hedging IS a hedge at endogenous
risk-adjusted weights `w_s = (1 − λ) p_s + μ_s`** — μ_s the LP's own
multiplier on branch s's CVaR row (the multipliers sum to λ; μ_s/λ is
the tail's composition) — reproduced by the plain hedge at w to 1e-14.
What λ adds is the RULE: weight moves off the quiet and SHORT branches
onto the dear tail. Risk aversion has distinct content only with THREE
OR MORE futures.

**THE MECHANISM** (`shock.solve_hedged(world, branches, branch_month,
risk=None)`; `risk = {"measure": "cvar", "alpha": a, "weight": l}`):
Rockafellar–Uryasev's form — one free η, one u_s ≥ 0 per branch,
appended AFTER every block column; one row per branch LAST in A_ub —
so every block's plan and duals are untouched; **tail duals divided by
the EFFECTIVE weight, never p_s**; a zero-weight branch (the minimax
corner's quiet future) marked indeterminate, never NaN; weight 0
DELEGATES before any column exists. `total_cost` is the OBJECTIVE (M38's
convention); `expected_cost`, `cvar`, `eta` ride beside it; branches
carry `effective_weight`, `tail_weight`, `in_tail`. `solve()` keeps one
argument, `VALID_OPS` stays 8, the M39 signature pin was amended with
its reason (`risk=None`, the M66 precedent). The plain hedge is
bit-identical (`tools/m73_reduction.py` against
`snapshots/pre_m73_hedge.json`, four hashes). CLI `--risk-weight` /
`--risk-alpha` with `--contemplate` only.

**THE DREAD BUYS THE FORESIGHT PRE-BUILD.** On the sourced 2026 event
dreaded at three durations (ends 5 / 6 / 7, the event mass p* split
equally), the world's LNG seam goes 5.162 → 11.78 (λ = 0.1) → **14.5258
Mt by λ = 0.25 — M60's foresight figure to the fourth decimal** — for
+162 of expected bill (0.43%) and −1,977 of tail bill (4.7%); the tail
identity (all-commodity seam bought == month-7 unmet erased) holds to
1e-13; E rises and CVaR falls monotonically; 8–11 s per four-branch
solve. **The plateau is carry-sensitive at the top** (+20% cryo rent
holds 12.535, not 14.526) and **a long-heavy split RAISES the dread's
gain** (a heavier tail is more to fear and more to insure) — two of
M74's three wrong sub-expectations, recorded as findings.

**THE IDENTIFICATION CURVE** (`snapshots/risk_scorecard.json`, row d):
against the unchanged JODI target, λ = 0.725 / 0.223 / 0.098 / **0.056**
/ 0.035 / 0.000 at p = 0.02 / 0.05 / 0.08 / 0.10 / 0.12 / 0.15; p =
0.079 / 0.046 / **0.027** / 0.019 at λ = 0.10 / 0.25 / 0.50 / 0.75; p*
is the λ = 0 end by construction (the fear alone already overshoots).
**One stock level never identified fear and risk aversion separately,
and the curve is the honest shape of the extraction.** The same-set
denominator rule: a λ row compares only with the three-duration
risk-neutral row (5.1622 Mt — the two-branch seam to the third decimal:
the seam responds to the event MASS, not its split).

**THE ADDRESS IS A TIE UNDER EVERY RISK WEIGHT — M61 ON A THIRD
INSTRUMENT.** The committed prediction (japan's tanks stay empty) was
wrong in its letter: they hold 3.1–5.5 Mt under the CVaR columns. It was
right in its substance: **capping them at zero costs 0.0 at every λ**
(≤ 1e-10), the plain hedge at the same effective weights holds 0.0, and
the stock moves to korea/Europe/China with the objective unchanged. The
CVaR columns change the column set M3.5's tie-break canonicalises; a
different equally-cheap plan is not a preference. **A cap on a store's
seam closing is the address instrument under a hedge** (verify_locations
refuses hedged solutions): a restriction, so 0.0 is a tie by M61's own
rule — probe-only, in `tools/m72_probe.py`.

**THE CONSOLE** ("and dreads the worst case: at a weight", inside the
fear row; `POST /api/shock` takes `risk` beside `contemplate`, refused
outside the hedge): the RISK-AVERSE line is a second caption INSIDE the
HEDGED stamp — a property of the hedge's question, not a fifth mode,
so M68.5's takedown covers it with no new updater. The default weight
reads the M74 quoted row through `mapview.IMPLIED_RISK_WEIGHT`, the
fourth live copy of a measured figure and the first never written as a
literal (the guard checks it). **On screen a risk weight is always the
two-branch relabelling and the slip says so**; driven live, fear 20% +
dread 50% and fear 60% alone read the same bill to the digit.

**Operational**: the effective-weight convention bit the first probe run
(the CVaR rows' multipliers sum to λ, not 1 — `w = (1 − λ)p + μ`); the
shipped hedge refuses a zero-probability branch, so a two-branch
relabelling ladder stops short of λ = 1; the plain hedge carries no
CVaR (no α) and a backtest must compute it at its own α for the
neutral row. Regenerate `m40_fear` before `m74_risk`.


## What M76–M78 added (Phase 17: the nation as owner — the band, and the address no rule pins — CLOSED AT THE FINDING)

**The phase was scoped as six milestones and closed after three, by the
human's choice (2026-11-01, option (a) at M78's stop).** The first
half — the LNG `switchable` stop-price sourced, banded and swept — is
done and stands. The second half — national ownership as a CONSTRAINT
("drawn stock stays home") — was probed, the probe said the rule has
nothing to offer, and M79–M81 were struck rather than built.

**M76 — THE SWITCHABLE STOP-PRICE HAS A SOURCED BAND: 262.61–315.13
$/t LNG**, the IEA's own gas-to-coal switching convention (a 50% gas
plant against coal at 35–42%, Gas Market Report Q3-2026) at the 2025
Newcastle coal price (IEA Coal 2025), every input fetched, the
arithmetic reproducing the IEA's own EU comparison. The carried 303.01
sits inside it (coal at 36.4%) and the human KEPT it. **The sweep's
headline: M40's implied fear is 0.1517 at EVERY value in the band** —
the "cryo rent over the switchable value" arithmetic M40 and M48 gave
as its explanation is a coincidence, not a mechanism (the value moves
17%, p* moves 0). Bills and the pooling premium move by exactly the
tonnes stranded (67.3 and 2.04 Mt per dollar); the peel moves with the
value; the throttled unmet does not. **A 1% robustness rule
misclassifies a linear 0.9% move** — the reading column says so, the
rule was not moved.

**M77 — the band rides on the leaf** (`band: {floor, ceiling,
floor_src, ceiling_src, note}` on the four `switchable` tranches),
loader-carried and solver-ignored — ZERO snapshot differences — with
the value's own label untouched: `recollection`, bracketed, dated. A
derivation that surrounds a recollection never re-labels it. The panel
shows the band where one exists and nothing where none does, so a bare
number on screen means the record has none. `_tranche_band` in
`mapview.py` reads the leaf; the JS only formats.

**M78 — A RULE ABOUT TANKS CANNOT PIN A LOCATION IN A FUNGIBLE MARKET.**
Nine expectations committed before the run; 7 held, 2 wrong. The
kickoff's rule — one row per node-month at a home node, `transit <=
inflow` — is INERT on the real world: no row binds in the baseline,
under foresight or under the hedge, every bill and seam identical to
the pooled world's, japan's tank 0.000, cap penalty 0.0. The toy said
why before the run: a home nation re-exports its FRESH imports and eats
its own stock, so the supply leaks through the relay anyway. The
stronger form the scoping never named — no relay at all from a home
node — binds UNDISTURBED (41 node-months, the baseline bill +21%),
costs 7,326.83 under foresight of which **shortage is +8,169**, sends
the hedge's quiet branch 6.8 Mt short, **and still leaves japan at
0.000 with a cap penalty of 0.0.** The reversed prediction (a tie under
both) was committed before the run and held. **M61's retirement
extends to the constraint side: not the objective (M60, M72), not a
tank rule (M78).** What WOULD put stock in japan's tank is a FLOOR
(M62's instrument, a supply cost — 514.76 world-wide as equal cover) or
a rule on IMPORTS in the shocked months; neither is a rule about where
drawn stock goes. Decision 4's failure clause said what a surviving tie
means, and it was followed: STOP and report, and the phase closed.

**Three rules this phase leaves.** (1) **A probe measures the spec's
form AND the strongest form the logic admits** — a probe that only
measures what was asked reports "inert" without saying why or what else
was possible; the reversed prediction is committed beside the spec's.
(2) **A failure clause written at scoping is binding at the stop** — the
address prediction was wrong, the clause named the consequence, and an
engine milestone was not built to rescue a prediction. (3) **Count the
suite by script, never by eye**: M77's count was recorded wrong twice
(360/6 from a character count that caught the marker lines, then 355/5
from a miscount) before the progress lines were counted by script at
362/5 — and M78's run reproduced that figure exactly.

**What Phase 17 leaves open, stated plainly**: japan's observed 4.803 Mt
is unreproduced at any p, under any risk weight, and under any tank
rule; the thing that would reproduce it is a national FLOOR with a
known supply cost (M62) or an import-access rule nobody has probed.
`argentina` still consumes LNG with no tank. The rolling hazard's
sensitivity to the switchable value is unmeasured (26 min an
extraction; deferred to a round in which the value moves). The rest of
the M71 hunt list stands: north_africa and norway LNG production
(GIIGNL's exports table, in hand), iraq / uae / kuwait / qatar grain
consumption (USDA PSD).

## What M82 added (the publication pass)

**The repository now has a front door.** `README.md` (what it is, how to
run it, what it has said, what it does not represent), pinned
`requirements.txt` (the versions actually verified here), two plates in
`docs/img/` and the tool that regenerates them, and the phase briefs
moved out of the root into `docs/kickoffs/` with an index. **A new
kickoff is written into `docs/kickoffs/`, not the root.**

**The README's figures obey the M62.5 rule.**
`test_the_readme_quotes_the_scorecards` formats each quoted figure from
the committed scorecard and requires the string on the page, so a data
round that moves a headline fails the suite until the README is
re-read. If it fires, update the sentence from the scorecard; never
edit the scorecard to match the page.

**The plates are captures, never illustrations** (`tools/make_screenshots.py`):
the real app on an OS-chosen free port, one extra route on that
throwaway copy that presses the console's own "load" button, headless
Edge or Chrome. Captured at 1760 px on purpose — at narrower widths the
title block wraps its ink key onto a second line once a shock adds the
change figure, which is a known cosmetic wrap, not fixed here.

**Three things deliberately NOT done at M82, each the human's call**:
no LICENSE file; nothing pushed to any remote; `verify.py --restart`
stays Windows-only and the README says so. **The first two were
answered at M82.1 (2026-11-26): MIT, copyright line in the GitHub
account's name (`gatorryan6-oss`, because the profile carries no
display name — one line in `LICENSE` to change), and the repository
lives at `github.com/gatorryan6-oss/chokepoint`, created PRIVATE.
Making it public is a separate decision the human takes after looking
at the rendered page.** Every commit carries the author email in its
metadata; that becomes public with the repository.

## What M83 added (the hull-paint redesign)

**The human found the atlas "washed out", "hard to read" and "not very
distinctive", and chose the replacement from three captures of the REAL
page**: one option's colours (navy field, white crude, sky LNG, yellow
grain) with another's formatting and lettering (solid blocks, Franklin
Gothic). DESIGN.md was rewritten and is the authority. **Show him pictures
of the real page, not descriptions of styles.**

**Rules that now bind, each armed in `tests/test_app.py`:** lettering and
cargo colours clear the ground at 4.5 to 1; red is never a cargo colour and
never on the undisturbed map (the old crude and alarm inks were almost the
same red-brown); the map fills its canvas (`XY_X`/`XY_Y` in `mapview.py`
are the extents the places occupy, so a NEW NODE outside them needs them
widened); cargoes run side by side through a strait (`LANE_OFFSET` clears
half the widest band, `STRAIT_SIDE` gives each strait one sideways
direction, so a NEW CHOKEPOINT needs an entry).

**Bands are OPAQUE, not multiplied, and casings are an honesty hazard.** The
first draft outlined each band as it was drawn, which sliced the
Hormuz to Malacca crude trunk into thin strips: the world's biggest flow
looked small. All of a cargo's casings now go down before any of its bands.
**A dash always means pipeline or overland lane**, so a selection dims the
other lanes instead of dashing its own.

**The repository is PUBLIC since 2026-12-23** and the human edits it on
GitHub too (he put his own name on the licence there; M82.1's account-name
assumption is retired). So `git fetch` before committing, and a push now
publishes: ask first.

## What M84 added (Phase 18 opens: every LNG exporter from one table)

**Phase 18's brief is `docs/kickoffs/chokepoint_phase18_kickoff.md`**: what
would actually put stock in japan's own tank. M84 is its data step; M85 is
the probe (a national FLOOR and an IMPORT-ACCESS rule, both forms,
expectations committed first) and ends in a STOP.

**All eleven LNG production figures now come from GIIGNL 2026's "Source of
LNG imports in 2025"** (staged verbatim in `data/m84_staging/`). The hunt
was for two (north_africa, norway). Putting those two in alone left the
export side 1.1% under the world total, because the other nine were EIA
figures of mixed years and the two recollections had been covering the
difference: M9's failure mode again. The human chose all eleven. Modelled
398.1 + omitted 29.7 = 427.8 against the table's 427.9, and
**`test_lng_exports_reconcile_to_the_giignl_table` now holds it there. The
0.5% rule had been prose since M9.5; it is a test now.** A new LNG exporter
must come off the staged omitted list in the same commit.

**Still open: the two world totals disagree** (GIIGNL 427.9 Mt, EIA about
422). Exports are checked against GIIGNL, imports still against EIA. One
source for both sides is the next data step.

**What moved, and what did not** (`snapshots/hardening_m84.json`, 13 of 14
predictions held): baseline 36,942.40 → 36,955.34; implied fear 0.1517 →
0.1311; value of foresight 39.56 → 40.00 Mt; duration asymmetry 16.9 →
15.7; pooling premium 509.0 → 501.5; foresight LNG pre-build 14.5258 →
14.4588. Every identity held. **No baseline price moved** (the one wrong
prediction: supply was redistributed, not removed). **The rolling hazard
did not move** and that is real: it is a rent-over-value threshold.

**CORRECTIONS TO THIS FILE, dated 2026-12-26.** (1) The three statements
above that `argentina` "has no tank" are stale: M70 gave it one (0.0525 Mt,
the Escobar FSRU, GIIGNL 2026). **The dataset holds THIRTEEN LNG stores.**
Read the data, not this file, for a count. (2) Figures quoted in the older
sections (asymmetry "23 to 1", premium "514.76", implied fear "0.1517")
are the values at the time each section was written; the scorecards are
the measurement.

**A level read off a tie is not a finding, and a verdict was doing it.**
After the round the plain hedge left 0.175 Mt in japan's tank where it had
left 0.0. Capping the tank costs 3e-11: a tie-break outcome. The risk
scorecard's `f_address` verdict had scored "holds under 0.05 Mt"; it now
scores the CAP, re-measured on the current world. **When checking an
address, score what the restriction costs, never what level the solver
happened to leave.**

**The M62.5 rule, sixth and seventh sightings**: `tools/m74_risk.py` and
its test both carried M60's foresight pre-build as the literal 14.5258.
Both read `snapshots/location_trial.json` now, so **`m60_probe` runs
before `m74_risk`**.

**Operational.** `tools/run_suite.py` runs the whole suite in eight
parallel parts in about three minutes and refuses to report unless the
parts ran exactly as many tests as pytest collects. It replaces the
25-minute detached run. The full regeneration took 46 minutes at four
workers (waves: the independent tools and `m40_fear`; then `m67`, `m60`,
`m74`; then `m61`; then `m62`; then the two sweeps). A data round archives
the scorecards under `snapshots/pre_mNN/` and commits `EXPECTATIONS.md`
there BEFORE regenerating.

## What M85 added (the probe: a floor and a buying limit — STOPPED for the human)

`tools/m85_probe.py`, `snapshots/holder_probe.json`; expectations committed
(a9660d8) before the tool existed; 4 of 8 held.

**JAPAN'S ADDRESS IS A TIE UNDER A BUYING LIMIT TOO, and the reason is
exposure.** In all twelve cells (both forms of the rule, every strength,
foresight and hedge) capping japan's tank costs nothing. **The model's japan
buys no LNG from the Gulf** (australia, russia, canada); GIIGNL's matrix has
the real one taking 7.1 Mt. So a Hormuz event never threatens its supply, and
a rule that holds everyone to their normal lanes protects it. Not the
objective (M60, M72), not a tank rule (M78), not an import rule (M85).
**Before asking why a nation does not insure against an event, check that the
event reaches it in the model.**

**A floor at the observed level is CHEAP: 7.91 a year in expectation, nothing
stranded.** It reproduces the level because it was told the level. The world
then holds exactly the floor plus south_korea's mandate. Compare M62's 501:
that was every nation at foresight's total; this is one nation at the fear's.

**Contracts-only strands nothing.** The lane rule at s = 0 costs 456.73 and
395.51 of it is relay: the world reroutes through third ports. At GIIGNL's
real spot shares the rule costs under 2.

**Two rules.** (1) **The hedge AT the implied fear is a knife edge**: one
more stored tonne pays for itself exactly, so world seam totals there differ
by tie. Quote costs and cap penalties, never those totals. (2) **Score a
prediction on the quantity that can move.** Prediction 5 was written on extra
unmet, which was zero everywhere; it could not pass and is recorded void.

**Phase 18 was CLOSED at this finding (the human, 2026-12-26); its drafted
M86 to M88 were struck. Phase 19 (exposure: contracts as lane minimums from
GIIGNL's trade matrix) is scoped in
`docs/kickoffs/chokepoint_phase19_kickoff.md` and reuses M86 onward.**


## What M86 and M86.5 added (Phase 19 opens: the LNG ledger closed, and a change of regime — STOPPED for the human)

**Both sides of the LNG ledger now read GIIGNL 2026's trade matrix, NETTED
cell by cell** (`tools/m86_matrix.py`, `tools/m86_net.py`,
`data/m86_staging/`). demand = a node's imports minus what it bought from
exporters the model omits; production = what an exporter sold to modelled
importers plus its spare; **the slack is the sourced spare (26.2 Mt) and
nothing else**, and three tests hold that. M86's first cut moved only the
imports and left 26.2 Mt of accidental slack; its record is kept in
`snapshots/pre_m86/`. **Moving one side of a ledger onto a new source is
not a data step. Move both, netted against the same table.**

**The ceiling rule** (one rule, every exporter): the better of 2024 and
2025 exports, or 2025 exports plus the nameplate of trains that STARTED in
2025. **Nameplate alone is not spare capacity** (Algeria 25.3 rated, 9.4
exported; the report blames feedgas). It is the builder's rule; the human
can overrule it. Canada's 12.3 Mt is its largest judgement.

**A REGIME CHANGE, and it is the round's one cause.** With spare supply
sourced and Gulf LNG net of sales the model omits, **a fully foreseen 2026
closure leaves nobody short** (unmet 0.0, with or without the release;
only the tankless twin still goes short). Every identity that was really a
statement about SCARCITY went off trial and was restated, each with its
reason in the test:

- **pre-build == unmet erased + strait berths vacated** (26.72 = 26.25 +
  0.46). M36's "value == pre-build" is the case where the last term is
  zero. Stock now also substitutes for a berth that costs the war-risk
  premium.
- **The ceiling pins the total only in worlds that go short.** One world
  does here; the spread check re-arms when a second does.
- **The pooling premium is 58.7 (0.16% of the bill), rent and freight,
  nobody short.** M62's "a supply cost, 501" belonged to a ledger that was
  not closed. `m62_ownership.py` writes whichever headline the run
  supports.
- **Japan's free region shrank from 5.98 to 3.79 Mt**, so the observed
  4.803 sits outside it and pinning it costs 1.19 (0.003% of the bill, all
  freight and relay). Inside the region it is still exactly a tie. The
  guard now reads the edge from `location_trial.json`.
- **The dread reaches the foresight pre-build at l = 0.75, not 0.25**
  (10.47 of 11.62 Mt at a quarter weight).
- **The rolling hazard is depth-sensitive in one direction** (throttle
  +20%: 0.114 against 0.0596). The base event sits near the edge of
  costing nothing.
- **Korea's mandate footprint is LOCAL again** (0.0115/t); M70.5's
  staircase shift does not occur on this world. Why is not measured.

**What held**: 12 of 14 committed predictions (`snapshots/hardening_m86.json`);
japan's address a tie in all twelve cells; the 2022 shed (13.6 Mt,
predicted 8 to 20); duration asymmetry 17.8; implied fear 0.1636.

**Three rules.** (1) **Before trusting an identity on a new world, check
that the scarcity it describes still exists.** (2) **A test that compares
today's figure with a literal from an old world is the M62.5 rule again**
(korea's mandate 1.1281, Phase 10's hazard 0.05932: both retired to reads
or removed). (3) **`m60_probe` must finish BEFORE `m74_risk` starts**, not
run beside it; the wave list in M84's section above is wrong on that.

**Open, unmeasured**: whether the three-duration neutral seam's 0.69 Mt gap
from M40's is the knife edge or real; the same-world unmandated hazard;
month 5's mandate dual 1.16/t above the rent. A nation's LNG demand is now
its purchases from MODELLED exporters, so days-of-cover figures scale with
it while JODI's observed levels do not.

## What M87 added (the probe: contracts as minimum flows — STOPPED for the human)

`tools/m87_contracts.py` -> `data/m87_staging/contracts.json`;
`tools/m87_probe.py` -> `snapshots/exposure_probe.json`; expectations and a
hand-worked toy committed first (31b8727); 5 of 8 held.

**WITH REAL EXPOSURE, JAPAN'S TANK IS CHOSEN UNDER THE HEDGE, AND ONLY
JUST.** GIIGNL's long-term contracts (received minus spot) forced onto the
lanes as minimum flows make japan take 2.9 Mt through Hormuz. Under the
hedge at the implied fear its tank then holds 1.090 Mt, pinned from both
sides (capping it costs 0.46 a year, flooring it at the observed 4.803
costs 21.19). The first positive cap penalty in the project. **It is a
freight difference of 0.001% of the bill, and 1.09 Mt is 23% of the
observation.** Under foresight, contracts alone are still an exact tie.
Contracts plus no buying above normal pin it under foresight too (30.83),
at exactly the suspended contract cargo.

**Three rules.** (1) **A subtotal named after a region is not an
exposure.** GIIGNL's "Middle East 7.1 Mt" for japan includes 3.0 from Oman,
outside the strait. Read the cells against the lanes' chokepoints. (2)
**When a shock throttles a shared strait, "what the lane can still carry"
has no single reading**: probe both suspend and pro rata. Neither changed a
verdict here. (3) **A tie threshold committed before the run is binding
after it**: at the contracted world's own implied fear (0.0985) the cap
costs 0.026, under the committed 1e-6 of the bill and far above solver
noise. It is reported as both.

**The contracted world's implied fear is 0.0985, not 0.1636.** Any hedge
figure on a contracted world must say which fear it was read at.

**M87.5 measured why the hedge pins the address and foresight does not
(`tools/m87_why.py`, `snapshots/exposure_why.json`): NOT scarcity of stock
(foresight held to 2 Mt still caps the tank for nothing) but THE TWO
FUTURES.** The cap's cost always lands on one future: the event future at
low fear, the quiet future at high fear; it peaks at fear 0.30 (1.42 a
year). **Read a future as the shared months PLUS its branch**: the block
split shuffles cost between them by tie, the path does not. With one future
some other tank always does as well; with two, none is as good in both.
Why japan's tank is the one that serves both is not measured.
**Phase 19 was CLOSED at this finding (the human, 2026-12-27); its drafted
M88 to M90 were struck. Contracts are NOT in the engine or the dataset and
stay a probe.** Exposure plus fear explains that japan holds some stock of
its own (about a quarter of the observed 4.803 Mt), not how much. Phase 20
(grain for the rest of the world, M91 to M94) is scoped in
`docs/kickoffs/chokepoint_phase20_kickoff.md`.

## What M91 added (Phase 20 opens: the grain hunt — STOPPED for the human)

`data/m91_staging/`, `tools/m91_table.py`; wired into nothing. Every
recollected harvest calendar now has a source.

**A stock series is a silo only if every holder is counted.** Eight growers
have a calendar and a within-year stock reading; only canada, south_africa
and caspian (Kazakhstan) count all holders, and only theirs matches the pile
the harvest needs (89% to 115%; the US scores 128% on the same check).
Russia, ukraine, argentina, india and brazil show 49% to 9% of it: the rest
sits on farms nobody counted. **Before giving a node a season, compare the
swing in its stock series with the pile its harvest needs**, inside one
twelve-month stretch. EU, australia and china publish no within-year stock.

## What M92 added (the grain probe — STOPPED for the human)

`tools/m92_probe.py`, `snapshots/grain_probe.json`, expectations first
(fff31d0); 4 of 9 held. Nothing is in the dataset.

**M32's "one silo bridges every harvest" is WITHDRAWN.** Everyone else was
flat, so there was no foreign harvest to bridge. The US silo is drawn 28% too
far because storage costs money and the model carries 124.5 Mt a year of idle
crop to call on later. USDA's world has about none: the omitted countries are
net buyers of about 142 Mt (M86's LNG fault, in grain). Seven counted silos
elsewhere bring the gap to between -17% and -12%; those plus no spare crop, to
between -6% and -3%.

**Three rules.** (1) **An explanation is a prediction until a world built to
satisfy it is solved.** M32's stood for four months in a caveat. (2) **Check
the control**: B's silos with flat crops did better than B, which is what
showed the stock mattered and the seasons did not. (3) **The baseline has had
negative monthly grain prices since M31 and no test looked.** They come with
the spare crop. A health check must read prices, not only shortage and strait
use.

## What M93 added (the grain ledger in the dataset — STOPPED for the human)

**Every grain figure comes from one USDA table (PSD, December 2026, year
2025/26), netted; seven growers have seasons and counted silos.** The builder
reads `data/m93_staging/psd_net.json`; never retype a figure from it. Spare
grain is 59.7 Mt, all of it sourced stock build.

**Zero is the farm price of spare grain**, because growing the crop is not
charged for. A monthly price may fall below it by at most the storage rent
still owed until December (a test). `GRAIN_PRICE_LABEL` in `engine/solve.py`
is the one wording.

**Oil and gas did not move** (`snapshots/hardening_m93.json`, 19 of 20).

**Three rules.** (1) **A price that moves while the bill does not is a range
until measured**: cost one tonne more and one tonne less. Locking in months
(surprise, hedge) turns firm prices into ranges (the screen says so since
M94.5). (2) **"Binding" means 100%.** A 99% threshold let a strait with
room in it onto trial. (3) **Regenerate with `tools/regenerate.py`** (about 80
minutes on a shared machine; `m74_risk` and `m48_rolling` are 45 each), then
the round's own `mNN_rerun.py`, which archives the last round's record.

## What M94 added (the silos scored, and the Black Sea closed in each month; PHASE 20 COMPLETE)

`tools/m94_silos.py` -> `silo_cycles` in `seasons_scorecard.json`;
`tools/m94_window.py` -> `snapshots/grain_window_sweep.json`; expectations
first (cb7c88a), 3 of 8 held.

**Six of the seven silos beat one that never moves; argentina's does not**
(empty by April, the counted one hardly moves; why is not measured).

**A four-month Black Sea grain closure leaves nobody short and costs 0.2% of
the bill at most. Working silos make it cheap, not harvests** (183 with the
silos frozen, 63 with silos and flat crops, 71 with both). **The worst month
is NOT a finding**: June or January, depending on whether silos must hold
their sourced New Year level. Never quote one without the other.

**Three rules.** (1) **To ask what season does, turn the calendar, not the
shock.** Sliding a closure along one year (M32's sweep) also changes its
warning and its recovery time. (2) **Any tool that builds its own world must
check that a scenario which changes nothing costs nothing.** `apply()` dropped
`Store.year_opening` until M94.5, and that once read as a 1,886 winter closure.
(3) **Before crediting a harvest, freeze it and keep the silo** (M92's control
again).

## What M94.5 added (the two known bugs, fixed)

**`engine/ranges.py` says whether each price is one number or a range.**
`mark_price_ranges(solution, world)` adds `low`, `high`, `firm` to every
determinate price; `price_range(record)` reads them. An ordinary year has no
ranges at all (a test). After a surprise, all 30 grain prices are ranges and no
oil or gas price is; the rolling fear's are far wider. The map, the "who got
hurt" list and the CLI show both ends.

**Rules.** (1) **A new view that locks in months must set `pricing_stages`**
(the plans its prices came from), or its ranges cannot be measured. (2) **Never
solve in threads here**: HiGHS under a thread pool crashed Python once, and
was no faster. (3) **An expected price moves in every future at once.** Nudging
one future at a time overstates the range. (4) `apply()` rebuilds each Store
field by field, so **a new Store field must be copied there**.

## What M95 added (Phase 21 opens: the oil hunt — STOPPED for the human)

`data/m95_staging/oil_tables.json`, `tools/m95_oil_tables.py`; wired into
nothing. **M95's headline, "the spare oil is in the wrong
places", was WITHDRAWN at M96**: it compared the wells the solver leaves idle
with the EIA's spare capacity, and those are different things.

**Two rules.** (1) **"Crude" has three definitions.** The EIA's includes
condensate and oil sands; OPEC's production does not (Canada 1.3 against 5.0
million barrels a day); OPEC's refinery throughput adds gas liquids. Never mix
them without saying so. (2) **A reported figure that closes its own identity
exactly was probably computed from it.** JODI's China intake is production
plus net imports, 52 Mt above what refineries ran.

## What M96 added (the oil ledger netted and probed — STOPPED for the human)

`tools/m96_net.py` -> `data/m96_staging/oil_net.json`; `tools/m96_probe.py`
-> `snapshots/oil_probe.json`; expectations first (2b5974c); 6 of 10 held.
Nothing is in the dataset. Spare oil is the EIA's spare capacity plus the oil
stored in 2025: 294.2 Mt.

**The world outside the Gulf needs 754 Mt a year from it, not 672.** A closed
Hormuz strands exactly that need less the 334 to 339 Mt the two bypass
pipelines carry: 420 Mt of crude, not 333. The foreseen 2026 event sits on the
edge of going short (1.5 Mt; 24 if stored oil does not count). 2022 still
strands nobody.

**Two rules.** (1) **Where wells sit idle is the solver's freight choice, not
a fact about the data.** The far wells idle whichever producer holds the spare
capacity. To ask whether capacity is in the right place, add up what one side
of the strait needs from the other. (2) **A stock law counts fuel used at
home; crude demand here is refinery intake.** Never compute days of cover from
the second (it would overfill south_korea's and europe_nw's tanks).

## What M97 added (the oil ledger in the dataset — STOPPED for the human)

**Every crude figure comes from one netted ledger** (`data/m96_staging/
oil_net.json`, read by the builder; never retype one). Demand is refinery
intake; spare is 294.2 Mt, all named. **A legal stock requirement counts fuel
used at home**: give a crude obligation a `home_use`, never derive it from
crude demand.

**Overestimating a shock is cheap only while the US reserve has room.** It now
fills for the true 2026 event, so the 18 to 1 is 1.7 to 1 and both mistakes
strand people. The implied fear is 0.098, and no longer the same across the gas
stop-price band (0.094 to 0.114). `snapshots/hardening_m97.json`: 13 of 16 predictions held.

**Three rules.** (1) **A tool that has only run on worlds where nobody is short
is untested on shortage.** Three were broken there, one with a wrong headline.
A shortage record's column is `volume`; only `shortage_detail` has `unmet`.
(2) **Charge a change only with what it adds.** Subtract the shortage the
comparison world already has before testing any identity. (3) **The CVaR
relabelling has two forms**, and the implied fear (0.0983) now sits below
1 - alpha: use `p(1 + l a/(1 - a))` there. At full weight the dread stores what
foresight of the LONGEST duration would (15.03 Mt).

## What M98 added (what oil now says; PHASE 21 COMPLETE)

**Held**: the strait's ceiling pins the total and storage picks the mix; a
release is worth its own volume; 2022 strands nobody. **Changed**: a foreseen
2026 event leaves 1.5 Mt unmet, a surprise 53.9 Mt more, a closed Hormuz 484;
both duration mistakes strand people (1.7 to 1). The list with reasons is in
`BUILDLOG.md` M98.

**Two rules.** (1) **Every bill loses its OWN world's rent.** `freight_before`
charged the baseline the shocked world's rent from M31 to M98, and its test
made the same mistake, so it passed. (2) **Round once, on the page.** And a
line in the impact report must say WHICH MONTHS a shock covers: `_action_text`
in `mapview.py` needs a case for a new op, as `modLabel` does.

`verify.py` starts and STOPS its own server when none is running. To drive the
page, start one first.

## What M99 added (Phase 22 opens: the pipes hunt — STOPPED for the human)

Phase 22's brief is `docs/kickoffs/chokepoint_phase22_kickoff.md`.
`tools/m99_pipes.py` -> `data/m99_staging/pipes.json`; wired into nothing.

**Three rules.** (1) **A pipe's ceiling is the smallest link on the way to a
ship.** The Saudi line pumps 7 mb/d; Yanbu loads about 4.5. (2) **A sea lane
with no ceiling out of a landlocked oilfield is a missing pipe.** Canada
shipped 122 Mt by sea in the model against 43 Mt of real tanker outlets, and
no test looked, because only straits are checked for being full. (3) **A pipe
running full in the undisturbed world usually means the real route is
missing** (Baku-Tbilisi-Ceyhan stood in for CPC). A staged source is marked
`fetched` or `search_excerpt`; only `fetched` may enter the dataset.

## What M100 added (the pipes probe — STOPPED for the human)

`tools/m100_probe.py`, `snapshots/pipes_probe.json`, expectations first
(127397b); 10 of 12 held. Nothing is in the dataset. The human's choices:
usable beats rated; the Saudi line ends on the Red Sea; CPC, Iraq-Turkey,
Jask, Atyrau-Samara and SUMED go in; Canada's seaborne crude capped at 43.3.

**With all of it, a closed Hormuz strands 399 Mt of crude, not 420, and the
foreseen 2026 event strands nobody.** The lower Yanbu ceiling costs 24.9;
the two extra bypasses give back 41.4. Where the Saudi line ends and
Canada's cap move no shortage at all, only bills.

**Two rules.** (1) **Check a brief's prior against the choices made at the
stop before it.** The brief expected less bypass; the human's choice of
routes made it more, and that was arithmetic before any solve. (2) **Moving
where a lane ends changes the ORDINARY year too.** The Red Sea ending made
an idle pipe carry 158 Mt a year to Europe. After any change to a lane's
ends, read which lanes run in the undisturbed world, not only the shocks.

## What M101 added (the pipes, their endings and the canal tolls in the dataset — STOPPED for the human)

**The Saudi line ends at `saudi_red_sea` (Yanbu), a place that produces and
uses nothing; five pipes were added; Canada's crude reaches a tanker only at
Westridge or from Newfoundland; Suez and Panama charge their published toll
on crude and grain.** Every figure is read by the builder from
`data/m99_staging/pipes.json` and `data/m101_staging/tolls.json`. The dataset
holds 32 nodes, 125 lanes and 7 shared ceilings; `PLACES` in the tests names the node
that is not an economy.

**A canal toll is `World.canal_tolls`, added to a lane's cost by
`solver.lane_toll`.** Anything that prices a lane must add it (`e.cost` alone
is no longer what a tonne pays). LNG's toll is HELD OUT until LNG freight is
sourced; SUMED's charge is an assumption. Both are the human's choices.

**`Chokepoint.kind` is "strait" or "terminal".** The solver treats them
alike. The no-saturation checks and the map's red level look at straits only:
Westridge runs full in the ordinary year (real: 73%), and that is reported in
DATA_NOTES M101 as a gap.

**What moved** (`snapshots/hardening_m101.json`, 22 of 23): a closed Hormuz
strands 399 Mt of crude; the foreseen 2026 event strands nobody and the value
of foresight (48.6 Mt) equals the pre-build again; duration asymmetry 2.8;
Yanbu ships 25 Mt against a real 38. No gas figure moved.

**Three rules.** (1) **A new World field must be copied in every place a
World is built, including the test suite's own `_flattened`.** It dropped the
tolls on the first run and 133 Mt went back through Suez. (2) **A health
check written for straits will fire on any new shared ceiling.** Decide what
kind of thing it is before adding it, and fix tools that take "the fullest
chokepoint" (`m87_probe` did). (3) **Two pipes run full with no shock
applied** (Iraq-Turkey, Atyrau-Samara). No test looks at pipes; M99's rule
says that usually means a real cost or route is missing. Open, for the human.

## What M102 added (what the pipes now say; PHASE 22 COMPLETE)

**Held**: every identity, and every gas figure. **Changed**: a closed Hormuz
strands 399 Mt of crude; the Saudi bypass oil sails east through Bab
el-Mandeb; the foreseen 2026 event strands nobody; duration mistakes are 2.8
to 1; Suez runs at 18% in an ordinary year. The list with reasons is in
`BUILDLOG.md` M102.

**Rule.** The page header counts regions (nodes that produce or use
something) and straits; a place or a terminal is named beside them, never
counted among them. `meta.n_nodes`, `n_chokepoints`, `n_terminals` in
`mapview.py`.

## What M103 added (Phase 23 opens: the freight hunt — STOPPED for the human)

Phase 23's brief is `docs/kickoffs/chokepoint_phase23_kickoff.md`.
`tools/m103_freight.py` -> `data/m103_staging/freight.json`; wired into
nothing. Sourced 2025 sea freight per tonne per 1,000 km: oil 1.4 to 1.8,
grain 1.9 to 3.5, gas 3.0 to 6.3. The model charges 1.0 for all.

**Three rules.** (1) **A quoted freight rate may already contain a canal
toll.** US Gulf to Japan does. Take the staged toll out before dividing by
distance, or the canal is charged twice. (2) **A pipeline TARIFF is not the
cost of pumping one more tonne.** Published tariffs run 22 to 63 per 1,000
km, 15 to 40 times sea freight; they repay the pipe. Say which one a figure
is. (3) **Gas shipping cost has three readings**: the spot rate of the year
(2025 was a record low), the long-run cost of a new ship, and either with or
without boil-off, which is cargo lost and not freight paid. Never quote one
without naming it.

## What M104 added (the freight probe — STOPPED for the human)

`tools/m104_probe.py`, `snapshots/freight_probe.json`, expectations first
(a8c7fc9); 11 of 12 held. Nothing is in the dataset. Rates chosen by the
human: oil 1.59, grain 2.61, gas 3.04 per tonne per 1,000 km of sea;
pipelines stay at 0.6.

**No shortage moves; the ordinary bill rises 12,732; cargoes do not touch
each other's prices (0.0).** Gas leaves Suez under its toll at every
freight rate, by a swap (Qatar sells east, Europe buys Atlantic gas), not
by sailing round Africa. Panama stays empty.

**Three rules.** (1) **Multiplying one cargo's sea freight cannot reorder
its sea routes.** It changes a choice only where freight meets a charge
that did not scale: a toll, a pipe, rail, storage rent, a stop-price.
Predict from that. (2) **A lane that competes through a swap is a knife
edge.** Yanbu ships 159, 25, 115 or 25 Mt as the toll-to-freight ratio
moves; none is a finding about Yanbu. (3) **A round-voyage freight rate
beside a one-way toll is an inconsistent pair.** Say which way each charge
is counted before comparing a route with its real volume.

## What M105 added (freight by cargo in the dataset — STOPPED for the human)

**A lane's cost depends on the cargo: `solver.lane_cost(world, edge,
commodity)`, from `World.lane_costs`.** Never price a lane from `edge.cost`
(a test greps for it). Sea freight is oil 1.59, grain 2.61, gas 3.04 per
tonne per 1,000 km, read by the builder from `data/m103_staging/freight.json`;
pipelines (0.6) and rail (1.0) are unsourced. Canal tolls are charged both
ways and gas pays them. No gas uses Suez; Panama carries nothing.

**What moved** (`snapshots/hardening_m105.json`, 26 of 28): bill 40,813 ->
53,881; implied fear 0.099 -> 0.075 (predicted to rise); no shortage, stock
build or identity moved.

**Three rules.** (1) **Stock a floor forces into tanks == demand not served
+ supply produced earlier.** M62's identity was the case where wells have no
room. (2) **The dread ladder is a staircase in the weight on each event
future, not in the risk weight.** When the implied fear moves, the rungs
slide; compare ladders by effective weight. And three durations store less
than two futures at the same fear: M74's "mass, not split" is off trial.
(3) **A picture's caption is checked against the scenario the picture
loads**, not a similar shock.

## What M106 added (what freight now says; PHASE 23 COMPLETE)

**Held**: every shortage, the value of foresight, every identity.
**Changed**: the bill (53,881), the implied fear (7.5%), the ownership
premium (73.9), the dread ladder; no gas uses Suez or Panama in any saved
shock, where the real Qatar sold 9.0 Mt to Europe. The list with reasons is
in `BUILDLOG.md` M106.

**Rule.** The README's test also holds figures read from the DATASET and
from a staged source table (the freight rates, the registry's size, Qatar's
sales to Europe). A figure quoted on the front page gets a line there.

## What M107 added (Phase 24 opens: why the fear fell — STOPPED for the human)

Phase 24's brief is `docs/kickoffs/chokepoint_phase24_kickoff.md`.
`tools/m107_fear_why.py` -> `snapshots/fear_why.json`; expectations first
(68e41e4). Nothing is in the dataset.

**All of the fall is gas freight.** Gas rate alone: 0.0994 to 0.0662; the
gas toll gives 0.008 back; oil, grain and their tolls move nothing. The
stock rises in steps. The first 3.9 Mt are made in February and cost one
month's rent; their fear ROSE. The tonnes that reach the 4.803 target are
made in January, cost two months' rent and save freight while they wait
(6.2 a tonne before, 15.4 after); their fear FELL. Why a January tonne
saves freight is not confirmed.

**Three rules.** (1) **The fear a stored tonne needs = what it costs if
nothing happens / what the event gains over that, read as differences of
whole bills across the jump.** Never from duals on one side: February's
price is bid up by the fear itself, so N / D there equals the fear you
solved at. (2) **Scan the staircase before explaining one step.** A
prediction about "the stock" can be right for one group of tonnes and
wrong for the group the target sits in. (3) **When a hand-worked toy and
the LP disagree, check the hand first**, and record which was wrong.

## What M107.5 added (the seasons are not the reason)

`tools/m107_5_flat.py` -> `snapshots/fear_flat.json`; predictions first
(29ace94); 1 of 4 held, and the three that failed are the finding.

**A5 is RULED OUT.** With every gas demand season removed the implied fear
still falls with dear freight (0.1051 to 0.0787, against 0.0994 to 0.0745),
and a January tonne still saves freight while it waits (6.2 a tonne before,
14.4 after). The old-freight saving is 6.2412 with or without seasons. Why
the fear fell is located (gas freight, the January tonnes) and NOT
explained. No explanation goes in the README.

**Rule.** **Build the world that would satisfy an explanation before
keeping it.** A5 fitted every row of M107 and was wrong. The rows with one
region's seasons removed are unpredicted; the Europe-only old-freight row
sits on a different step (its event gain is 82 a tonne, not 270) and must
not be compared with the others.

## What M107.6 added (the January saving is the cycle tanks)

`tools/m107_6_january.py` -> `snapshots/fear_january.json`; predictions
first (3fb0384); 5 of 5 held, after a scoring error of mine was corrected
(it had picked the largest January step, not the one the target sits on).

**CONFIRMED by a world built to remove it.** Four gas tanks (japan,
south_korea, europe_nw, europe_med) open the year holding 12.26 Mt and
drain it in January. January then buys less gas than March, so Australia
has room in January and not in March. A tonne made in January and released
in March replaces a tonne from further away: 6.24 a tonne at old freight,
15.44 today. Open the tanks at their lowest level and the saving is 0.0,
the January tonnes come from the United States, and dear freight RAISES
the fear at the target (0.122 to 0.136). The crude pre-build is not
involved. **M105's prediction was right about the mechanism it knew; the
fall came from one it did not.**

**Two rules.** (1) **The implied fear depends on what the cycle tanks
hold at New Year.** Any round that changes a gas tank's opening level or
boundary rule moves it; say so when it does. (2) **A scorer is part of the
prediction.** Write down WHICH step, row or cell a prediction reads before
the run, not "the January step".

South_korea's legal minimum (1.097 Mt) is the whole gas stock at zero fear.

## What M108 added (three durations store less because of the oil)

`tools/m108_split.py` -> `snapshots/split_why.json`; predictions first,
three times (651e39c, 516ae8c, dad806c); 5 of 8, then 2 of 2.

**CONFIRMED by a world built to remove it.** Each duration alone wants the
same gas but a different amount of crude stored ahead (US reserve 76.8,
92.0, 97.4 Mt for closures ending month 5, 6, 7). Feared together, the
crude is sized for the longer ones. In the short future the extra crude
leaves room in the strait, gas sails, and stored gas is worth little
there. With no room to pre-store crude the gap is 0.000. B1 and B2 were
both wrong as worded.

**Three rules.** (1) **Stock is not one quantity.** Gas and crude stock
are substitutes through the strait (M26), so a one-cargo staircase cannot
predict a mix of futures. Two futures that want the same gas can still
disagree about the plan. (2) **If each future alone picks X and the mix
does not, the futures want different shared months.** Compare their whole
January and February plans, every cargo, before anything else. (3) **Put
the predicted NUMBER in a commit before solving the case**, not only the
rule. A grid coarser than a step means a hedge is compared with the
staircase's two neighbouring points, never one.

