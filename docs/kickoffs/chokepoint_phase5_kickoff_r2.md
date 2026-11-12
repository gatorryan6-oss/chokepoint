# Chokepoint — Claude Code Kickoff Prompt
### Phase 5: Dynamics over time — the world gets a clock

> **Four decisions, made when this phase was scoped (2026-08-25), all easy
> to change before the build starts.** They were the recommended options and
> the human confirmed each one; if any is wrong, say so and this section
> gets edited — nothing below survives it unchanged.
>
> 1. **One LP, known duration.** The whole horizon solves as ONE linear
>    programme starting the month the shock hits, and everyone inside the
>    model knows how long it lasts. Prices become a forward curve — one
>    dual per period — storage arbitrages across time honestly, and
>    "prices ARE the duals" plus monotonicity survive intact. Not myopic
>    period-by-period solves (storage draw would need a hand-written
>    policy rule, which is the economics bolted on — the thing this
>    project refuses), and not both-behind-a-toggle (double the surface;
>    a myopic comparison mode can be a later phase if it earns its keep).
>    The known-duration assumption is stated ON SCREEN and in the CLI.
> 2. **Monthly grid, 12 periods, as the dataset default.** Matches the
>    monthly resolution of the 2022 and 2026 narratives; drawdown
>    dynamics are visible. The LP grows ~12×, which is an estimate —
>    the probe MEASURES solve time before the design is committed, and
>    the horizon length is DATA (toy worlds and tests may use T=2 or 3),
>    never a constant baked into the solver.
> 3. **Storage on all three commodities, per-commodity honesty.** Crude:
>    commercial tanks plus strategic reserves, sourced volumes. Grain:
>    carryover stocks — USDA world ending stocks are real, sourced data.
>    LNG: near-nil, with the boil-off reason on its face. The asymmetry
>    IS the story — stocks bridge a crude shock; almost nothing bridges
>    an LNG shock — and it must EMERGE from sourced capacities, never be
>    asserted.
> 4. **Success is scored against TWO events**: the 2022 US strategic
>    reserve release (the largest drawdown in history — does drawing
>    stocks during the spike EMERGE from cost minimization?) and the 2026
>    contested Hormuz re-cast with its real duration (do crude stocks
>    bridge a two-quarter contest while LNG still collapses?). Two
>    independent events scoring one mechanism, the Phase 4 pattern.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine and
loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it; build
in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions; commit
at every milestone; patch gaps with decimal milestones (M23.5), never
regenerate this document mid-build. Project state lives in `BUILDLOG.md`, not
chat history.

**This is a Phase 5 spec for an existing repo. Before doing anything: read
`BUILDLOG.md` end to end, confirm Phase 4 (M16–M21) is committed, lead with
any open bugs logged there (none were open at Phase 4 sign-off — but the log
is the truth, not this sentence).** The project `CLAUDE.md` and
`tests/test_invariants.py` carry the architecture invariants; they all still
apply, except the ONE this phase deliberately amends — the amendment the
architecture rules said would need a kickoff, and this is that kickoff:
**"single-period static: one solve = one snapshot of the world in balance"
becomes "the world carries a clock: T periods with storage linking them,
solved as ONE programme; a world with one period and no storage IS the old
snapshot, bit-exact."** Two things about the amendment's shape. First,
`solve(world)` STILL takes no time, period or step argument — the enforcing
test survives VERBATIM, because time lives in the World and in scenarios,
which is where every other fact about the world already lives. Second, the
old model is not replaced but CONTAINED: the T=1 no-storage reduction must
reproduce the pre-M22 engine byte-for-byte, test-pinned, exactly as M17's
absent-tranches reduction did. Amend the project `CLAUDE.md` and the
affected invariant prose deliberately and log the amendment — never let a
test failure be the first notice.

## 1 — What we're building (and why)

Every shock this model has ever run lasts forever. Close Suez and it is
closed for eternity; the answer is the new permanent equilibrium. Reality's
shocks have durations, and the world's first response to a duration is not
rerouting — it is STOCKS. In 2022 the United States answered a price spike
by draining 180 million barrels of its strategic reserve; in every crude
importer, commercial tanks bridge the gap between a disruption starting and
new supply arriving; grain markets ride out a lost harvest on carryover
stocks the USDA publishes to the tonne. M16 saw this and explicitly parked
it: "SPR behaviour is out of scope, not a tranche — stockpile response
needs storage, which the single-period model deliberately lacks." Phase 5
un-parks it. The world gets a clock — twelve monthly periods solved as one
LP — and storage arcs that let a tonne bought in a cheap month serve a dear
one. A scenario modification gains a start and end month, so the model can
finally be asked the question it was built for in the form reality asks it:
**"Hormuz is contested for six months — who bridges, who runs out, and in
which month?"**

The economics stays load-bearing, and gets richer. One LP over the horizon
means the duals come back per period: a node's price is now twelve numbers
— a FORWARD CURVE — and the model's statement "the crisis month costs
940/t, the month after the reopening costs 12/t" is the solver's own dual
both times. Storage adds its own duals: when a store is actively carrying,
consecutive months' prices can differ by at most the carrying cost, and
the gap IS calendar-spread no-arbitrage, emerging rather than asserted.
The priority order stands: a correct LP formulation > honest, sourced data
> structured data products > the map UI. The framing to preserve: **a
post-solve rule deciding when the reserve releases would make every price
on screen a fiction — the release decision must be the LP's, made by cost
minimization against sourced capacities and authorizations, so the duals
stay the prices.**

Why this is the moment: the mechanism and the demand side are done.
Phase 3 priced fear; Phase 4 priced disappointment; both backtests now
fail-or-pass at the level the data earns. What neither can express is that
the 2026 contest lasted about two quarters and the 2022 crisis a year —
the static model scores an eternal shock against a dated event and the
write-ups have to apologize for it each time. Time is the honest axis both
events actually happened on.

## 2 — Locked-in design decisions

- **One programme, perfect foresight inside the horizon, and the horizon
  starts when the trouble starts.** There is no pre-shock warm-up period
  in which the model could stockpile ahead of a surprise — month 1 is the
  first shocked month, and initial stocks are DATA. What foresight means
  here: once the shock hits, everyone knows its duration and plans
  optimally. That is an assumption, it is sometimes wrong about reality
  (nobody knew in March 2022 how long the war would run), and it goes ON
  SCREEN: a `FORESIGHT_EXPLAINER` in `engine/solve.py` beside the other
  three explainers, printed by the CLI and served in both view models, so
  the browser and the terminal cannot drift.
- **Time lives in the World; `solve()`'s signature is untouched.** The
  World gains `periods` (T, default 1) and per-store schema (below);
  scenarios gain period ranges. The invariants test that forbids a
  time/step argument on `solve()` keeps passing verbatim. **T=1 with no
  storage reproduces the pre-M22 engine bit-exact, test-pinned and proven
  by snapshot** — the M17 pattern: the mechanism lands with zero data
  change, dataset unchanged, solution ZERO differences.
- **A store is data with provenance, shaped like the tranche schedule
  was.** Per (node, commodity), a LIST of stores, each
  `{label, capacity, initial, carry_cost, loss_rate, src}` — so the US
  can carry a `spr` store and a `commercial` store with different rules
  and different provenance, counted by `python -m engine sources` like
  every other quantity. Carrying cost is per tonne-month and **must be
  positive for every store — no free time travel** (a zero carry cost
  makes holding-vs-not a knife-edge tie everywhere and invites exactly
  the degeneracy this project keeps refusing to print). `loss_rate` is a
  per-month fraction lost in carry — near zero for tanks and silos, and
  for LNG it IS the boil-off number, which is why LNG storage is honest
  rather than banned: the physics does the banning. **One trap the loss
  rate sets, named now:** boil-off applies to HELD stock, so a lossy
  store with a positive opening stock bleeds every month, and the
  closing-≥-opening boundary would force the baseline to buy make-up
  cargo — the undisturbed world would stop being stationary. Stores
  model DISCRETIONARY stock, not working inventory, so lossy stores
  open EMPTY by curation, and the loader warns on `initial > 0` with
  `loss_rate > 0` — the stationarity invariant is the backstop, and if
  it fires the data gets reconciled, never the rule bent.
- **The end of the horizon is the central trap, and the boundary rule is:
  a store closes where it opened, unless a sourced authorization says
  otherwise.** A minimum-cost LP sees a stockpile as free supply; with no
  boundary condition it drains every tank on earth by month 12 — in the
  BASELINE. The default `closing stock ≥ opening stock` per store kills
  the end-dump with zero invented numbers, keeps the undisturbed baseline
  stationary, and still allows the honest arbitrage: draw down during
  shocked months, refill in the cheap months after, inside one horizon.
  What it forbids is a NET annual drawdown — which is a real thing
  governments do by explicit decision, so the release decision enters the
  model the way it entered reality: **a new scenario op,
  `authorize_drawdown` {node, commodity, store, volume, from?}, which
  relaxes that store's floor by a SOURCED authorized volume from a start
  month onward.** The semantics are one-sided on purpose: from month
  `from` (default 1) to the END of the horizon, the store may sit up to
  `volume` below its opening level — drawn stock need not return this
  horizon, which is what 2022 actually did; a two-sided window is
  deliberately not offered, because forcing refill after an end month
  is a policy claim no source makes, and the validator refuses unknown
  fields rather than guessing. The op is an authorization, not an
  instruction — whether, when, and how fast the LP actually draws
  remains cost minimization's choice, and that choice is what M25
  scores. `VALID_OPS` grows 7 → 8, and the op needs a
  worked example in `scenarios/` (the house test demands one per op). An
  alternative boundary (crediting terminal stock at a per-tonne value)
  exists and is rejected up front: the credit would be an invented number
  with no provenance, priced on a knife edge against production costs —
  the probe should still MEASURE its behaviour on the toy world so the
  rejection is recorded as measurement, not taste.
- **The price identity must be RE-DERIVED by probe, never assumed —
  fourth time, same rule.** Per (node, commodity, month) the M17 identity
  is expected to hold within the month: IN-row dual plus the
  share-weighted tranche bound duals. But the REPORTED annual price is a
  new question, and the honest answer is the pro-rata one M17 already
  established: one more tonne of ANNUAL demand arrives as 1/T per month,
  so the annual price is the MEAN of the monthly duals — probed against
  the installed scipy on a toy world BEFORE the design is committed, and
  `verify_prices` extended to referee it (it perturbs via `scale_demand`,
  which will scale every month's demand pro-rata — the referee and the
  report ask the same question by construction, again). Storage adds new
  dual terms and new kink territory: a store exactly at capacity, exactly
  empty, or exactly at its closing bound is the M2/M3 kink with new
  clothes. Probe all three, pin what appears, and extend `determinate` if
  needed — an indeterminate dual is still never printed as a price.
- **The forward-spread identity is a test.** Wherever a store carries a
  positive stock from month t to t+1 and is strictly inside its bounds,
  `price(t+1) − price(t)` must equal the carrying cost (plus the loss
  adjustment); wherever storage sits idle, the spread may be anything
  below it. This is calendar-spread no-arbitrage falling out of the LP,
  it is the cleanest evidence the storage duals mean what they claim, and
  it gets a toy-world test beside the price-identity pins.
- **The dataset stays ANNUAL; dividing by T is the SOLVER's job — the
  units trap named before it bites, fifth appearance.** `world.json`
  keeps every figure in Mt/yr with its provenance meaning exactly what
  it says; the solver divides demand, production capacity and chokepoint
  ceilings by T at index time, so the M8 identity
  `capacity == capacity_real × modelled_share` stays the annual check
  the loader already runs, untouched. Two payoffs to state out loud:
  T=1 means the period IS the year, which makes the bit-exact reduction
  automatic rather than engineered; and collapse-to-static (below)
  shrinks to "load the same dataset with T forced to 1" — no conversion
  code to drift. Every report and panel says which basis a number is on
  (an annualized rate or a month's tonnage). Seasonality is
  deliberately FLAT this phase — real monthly shape
  (winter gas, harvest cycles) is a sourcing job logged as deferred, and
  flat months are what make the stationary-baseline invariant checkable.
- **The stationary baseline is the new "baseline feeds itself."** The
  undisturbed T=12 world must be twelve copies of the static baseline:
  every month's flows within tie tolerance of the static solve, total
  cost equal to the static bill, storage FLAT at its opening level (the
  positive carry cost guarantees no idle cycling), no shortage in any
  month, nothing saturating in any month. Armed as an invariant test. If
  it fails, the dataset or the boundary rule is wrong — reconcile,
  never tune (the M9.5 rule, now with a time axis).
- **Aggregated shapes survive; detail is added, never substituted — the
  M17 rule, applied to time.** `solution.flows`, `solution.shortages`,
  `solution.utilizations` keep their locked M0 shapes as ANNUAL sums over
  months; `solution.shortage_detail` (M17's shape) likewise stays annual,
  its tranche rows summed over months; `solution.prices` keeps its shape
  carrying the pro-rata annual price with its per-month duals traceable
  beside it. Per-month detail
  arrives as NEW fields: `solution.period_flows`, `solution.period_prices`,
  `solution.stock_levels` {node, commodity, store, month, opening, closing,
  draw, fill, loss}. `Diff` gains matching period views. Tests pin
  aggregate = sum (or mean, for prices) of detail. **The payoff to state
  out loud: because the locked shapes keep their meaning, `mapview.py`,
  the console, and every existing test keep working unmodified from M23
  until M27 chooses to show time on screen.**
- **Scenario modifications gain an optional `periods: [start, end]`**
  (1-indexed months, inclusive; omitted = the whole horizon). Every
  shipped scenario file therefore keeps its meaning unedited — a
  permanent shock — and on a T=1 world reproduces its current numbers
  exactly. **On the T=12 dataset the prediction is sharper, and it is a
  consistency check, not a hope: a whole-horizon shock leaves no cheap
  months to refill from, so the closing-≥-opening boundary neutralizes
  storage entirely, and ALL TEN shipped scenarios must reproduce their
  static answers within tie tolerance — bills, unmet totals, the M21
  console pins, everything.** Any real deviation (a `freight_delta`
  beyond tie noise) is a bug in the clock, not a finding — STOP and
  diagnose. One scenario's static-vs-T=12 agreement gets armed as a
  cheap standing test; the direction tripwires are expected to hold
  untouched, and **if any fires when the clock lands, that is a
  STOP-and-report moment** — the human decides whether the test or the
  data is right (standing rule 3); never widen a band to quiet it.
- **The static instruments stay static, by collapse — the M18 sweep
  collision, predicted and dodged this time.** `severity_sweep_tranched
  .json` and the sensitivity records are measurements of the static
  engine, and their live-agreement tests re-solve against the current
  world. A T=12 dataset would break them — so they re-point at the collapsed
  world: the same dataset loaded with T forced to 1, which — because
  the dataset stays annual and stores emit no columns when no second
  period exists — IS the pre-M24 static world, bit-exact, with nothing
  converted and nothing to drift. The live-agreement tests keep passing
  against the same stored records, byte-for-byte. Sweep v3-on-the-dynamic-world happens
  only if a milestone needs it, as its own decision.
- **Monotonicity survives; the new op is a relaxation and says so.**
  Restricting the network still can never cheapen the bill — period
  ranges only change WHERE the restriction applies. `authorize_drawdown`
  RELAXES a bound, so `is_restriction()` must return False for it and the
  monotonicity verdict excuses it, exactly as demand changes are excused
  today.
- **The referee's bill goes up, and the policy is set here rather than
  discovered mid-build.** `verify_prices` re-solves once per price; each
  solve is now ~12× dearer. The standing check stays the ANNUAL pro-rata
  one (same number of re-solves, dearer each). Per-month price
  verification is spot-checked: exhaustive on toy worlds, sampled rows on
  the real one. If the full annual check exceeds ~15 minutes on this
  machine, that is a measured fact to log, not a reason to skip it.
- **Solve time is measured before the design is committed, with a bar.**
  The probe scales a synthetic LP to the real dataset's dimensions × 12
  and times the canonical pair (both HiGHS calls, tie-break included —
  the squared-index weights extend over the new columns and the M17
  layout-shift warning applies ×12). **If the canonical pair lands over
  ~3 seconds, STOP and bring options** (coarser default grid, tie-break
  on demand only, HiGHS options) — never silently drop the tie-break,
  and never silently accept a console that takes ten seconds to answer.
- **Both backtests keep the circularity rule, adapted to a new subtlety:
  a policy INPUT is fair data; observed BEHAVIOUR is scorecard only.**
  The 2022 authorization volume (what the government announced it would
  release) is an input reality itself published in advance — using it is
  honest. The observed monthly drawdown CURVE (what actually flowed out,
  when) is the scorecard and may anchor nothing. Same split for 2026:
  the contest's sourced duration is scenario input; monthly transit
  figures are scorecard. State the split in each scenario's notes.
- **Both scenarios say what they stylize, in their own notes — the M20
  pattern.** The baseline is the 2025 world, so these are a 2022-shaped
  and a 2026-shaped shock applied to 2025: opening stocks are 2025's
  sourced levels, not the event year's. Scorecards test direction,
  timing shape, and rough shares — never year-exact tonnages.
- **Failure is a finding, twice.** If the LP, handed sourced storage and
  a sourced authorization, declines to reproduce "draw during the spike"
  — or if stocks fail to bridge the contested strait in any visible way —
  **stop and report with the measured residual**; never nudge a carry
  cost or an initial stock. A mechanism that cannot fail is not a test.
- **The feature reaches the console; nothing gets restyled.** A month
  scrubber, per-month lines in the panels, stock levels as data on
  screen — computed in `mapview.py` where tests read them (the M4 rule).
  The deferred visual redesign stays deferred.
- **`apply()` stays pure, scenarios stay files, the engine never imports
  Flask, prices are duals, shortage is explicit and tranched** — every
  Phase 1–4 invariant holds except the one §0 amends.

## 3 — Tech stack

No new runtime stack. The phase is `engine/solver.py`, `engine/world.py`,
`engine/shock.py`, `tools/build_world.py`, `data/world.json`,
`DATA_NOTES.md`, two scenario files, `tools/snapshot.py` (extended to carry
period detail), the console, and tests.

- **Python + the existing `.venv`** (scipy 1.18.1, numpy 2.5.2, flask
  3.1.3, pytest 9.1.1) — unchanged. The multi-period LP is still one
  `linprog(method="highs")` call (plus the canonical second), just wider.
- **Web retrieval for the sourcing pass happens in-session**, the
  M1/M6/M11/M16 precedent: retrieve, cite, list in `DATA_NOTES.md`;
  nothing uncited, nothing unretrieved cited. PDFs via WebFetch + pypdf.
- **`tools/snapshot.py` generates every before/after diff**;
  `snapshots/current.json` is re-frozen at the end of each milestone that
  changes data or flows. Milestones that regenerate `world.json` need
  `python verify.py --restart` — the stale-refusal is the check working.

## 4 — Milestones

Numbering continues from Phase 4. Build in order. Each milestone ends at a
runnable checkpoint, and a milestone is only done when `python verify.py`
and `python -m pytest tests/test_invariants.py -q` pass on my machine.
Append to `BUILDLOG.md` at the end of every milestone (shipped / deferred /
open bugs / decisions).

- **M22 — Sourcing pass 5: what the world holds in its tanks.** One
  consolidated retrieval session, the M6/M11/M16 pattern. Hunt, in
  priority order: **(a)** the US strategic reserve — total capacity, the
  2025 stock level (the baseline's opening stock), the 2022 release
  authorizations by name and volume, and EIA's monthly SPR stock series
  through 2022 (the scorecard curve); **(b)** commercial crude stocks —
  OECD industry stock levels (EIA publishes them), China's reserves as
  found (expect opacity; a `recollection` label is an honest outcome);
  **(c)** grain carryover — USDA world ending stocks for the model's
  grain aggregate, and where they physically sit (exporter silos vs
  importer stores decides which NODES hold them); **(d)** LNG storage
  honesty — terminal tank capacity order of magnitude and a sourced
  boil-off rate, which becomes the `loss_rate` that lets the physics ban
  LNG hoarding instead of an assertion; **(e)** carrying costs — tank
  storage per barrel-month, silo cost per tonne-month, in any sourced
  form (a wide sourced band beats a precise recollection); **(f)** the
  2026 clock — the contested period's sourced duration (M11(d)'s
  evidence says traffic stayed down through a 2Q26 ceasefire; find the
  months), any 2026 stock-draw or release behaviour by importers, and
  monthly-resolution transit if it exists; **(g)** the 2022 timeline —
  the months the disruption and the release actually spanned. **Restate
  the circularity split in the memo itself: authorizations, durations
  and capacities are inputs; observed drawdown curves and monthly
  transits are scorecard, never anchor.** Findings memo appended to
  `DATA_NOTES.md` accounting for (a)–(g) by name — source id, or "not
  found → falls back to X". A hunt coming up empty is a fine outcome; an
  empty (d) makes LNG storage a zero-capacity honesty note rather than a
  store. **No data changes yet.**
  ✅ *Checkpoint: the memo accounts for all seven targets by name; every
  new sources-table entry names a document actually retrieved and read
  this session; the suite is untouched.*

- **M23 — The mechanism in the engine: the clock, probed before
  designed.** Begin with the probe (hard rule, fifth time): on a
  hand-built toy world against the installed scipy 1.18.1, three periods,
  one store, one shock in the middle period. Read back: the per-month
  price identity in every regime (slack, shortage, store at capacity,
  store empty, store at its closing bound); the pro-rata annual identity
  (mean of monthly duals vs perturb-and-resolve); the forward-spread
  identity while carrying; the boundary rule doing its two jobs (baseline
  flat, end-dump impossible) and the rejected terminal-credit alternative
  measured for the record; draw-during / refill-after emerging when the
  arithmetic favours it; and **solve time at the real dataset's
  dimensions × 12, canonical pair, against the ~3 s bar.** Findings
  written into the project `CLAUDE.md` the way M0's, M3.5's and M17's
  were. Then the engine: `periods` on World (default 1); the store
  schema and loader validation (positive carry, loss in [0,1), capacity
  ≥ initial ≥ 0, labels unique, provenance required); per-month columns
  in `_index` with carry arcs between consecutive months and the
  squared-weight tie-break extended; per-month node balances including
  stock flow, `conservation_residuals` extended to stock accounting;
  scenario ops gain `periods` ranges; `authorize_drawdown` lands with
  loader/plan validation and a worked example; `solution` gains the
  period-detail fields beside untouched locked shapes; `Diff` gains
  period views; `verify_prices` extended per the probe; the CLI reports
  gain a compact per-month block. **T=1 + no storage ≡ pre-M22
  bit-exact, armed as a test and proven by snapshot: dataset unchanged,
  solution ZERO differences.** A toy test pins the headline both ways
  round: a mid-horizon shock with adequate storage is bridged (no
  shortage, stocks V-shaped); the same shock with the store emptied
  goes short in exactly the shocked months.
  ✅ *Checkpoint: the toy pins bridging both ways round; probe findings
  are in `CLAUDE.md`; the solve-time measurement is logged with the bar
  respected (or we stopped); baseline solution byte-identical; full
  suite passes.*

- **M24 — The data: tanks, silos, and twelve months.** Write the stores
  the M22 evidence supports into `tools/build_world.py` with provenance
  — crude richest (a US `spr` store plus commercial stores where
  sourced; other nations' reserves as the evidence allows), grain as
  carryover at the nodes (c) argued, LNG as (d) found it — and set the
  dataset's `periods` to 12. Regenerate `world.json`; the census grows
  and `python -m engine sources` counts every storage quantity. Arm the
  stationary-baseline invariant: twelve months each within tie
  tolerance of the static solve, total cost equal to the static bill,
  storage flat, shortage-free every month, nothing saturating any
  month. Arm the collapse-to-static reduction and re-point the sweep
  and sensitivity live-agreement tests at it — they must keep passing
  against their existing stored records, byte-for-byte. Re-run all
  shipped scenarios and verify the §2 neutrality prediction: every one
  reproduces its static answer within tie tolerance (a whole-horizon
  shock gives storage no cheap months to refill from), the M21 console
  pins included; arm the one-scenario static-agreement spot-check as a
  standing test; document the comparison table in `DATA_NOTES.md`. Any
  real deviation is a STOP-and-diagnose — a bug in the clock, not a
  finding. The M10/M14/M20 direction
  tripwires are EXPECTED to hold; any firing is the §2 STOP-and-report.
  `verify_prices` across the baseline and every shipped scenario, cost
  logged. Extend `tools/snapshot.py` to carry the period detail (M23's
  zero-diff proof was on a T=1 world the old tool already understands),
  then re-freeze `snapshots/current.json`.
  ✅ *Checkpoint: the stationary baseline holds as a test; the
  static-instrument tests pass unmodified against their stored records;
  the scenario neutrality table is in `DATA_NOTES.md`; `verify.py
  --restart` passes; full suite passes.*

- **M25 — The 2022 backtest: the reserve answers the spike.** Build
  `spr_2022.json` from the M22 observables: the 2022-shaped disruption
  on the sourced timeline (period-ranged ops on Russian crude lanes —
  the existing embargo file's ops, given months), plus
  `authorize_drawdown` on the US `spr` store at the sourced authorized
  volume from the sourced start month. Notes state the stylizations out loud
  (a 2022-shaped shock on the 2025 world; 2025 opening stocks; the
  authorization is input, the drawdown curve is scorecard). **The
  question on trial: handed the authorization, does the LP choose to
  draw, draw DURING the disruption months rather than uniformly, and
  send the barrels where the gap is?** Score the model's monthly
  drawdown against EIA's monthly series — shape and timing, not
  year-exact tonnage — and record where the released barrels went. If
  the LP declines the authorization, or draws in a shape nothing in the
  observed record resembles, **report the measured residual and stop
  for discussion before encoding anything.** If it succeeds, encode the
  direction at the level the mechanism earned (drawdown positive,
  concentrated in the disruption window; loose band), observed figures
  as documentation. Sensitivity check, the Phase 4 standing practice:
  carry costs and authorization ±20%, one at a time; which conclusions
  flip, stored queryably beside the Phase 4 records. Write the M25
  section of `DATA_NOTES.md`.
  ✅ *Checkpoint: the scenario runs on the CLI and the report reads
  correctly — including the per-month block; the scorecard table and
  sensitivity records exist; the direction test guards what emerged (or
  the failure is written up and we stopped); full suite passes.*

- **M26 — The 2026 backtest, given its duration.** Build
  `hormuz_2026_timed.json`: the frozen contested backtest's ops — the
  M10 throttle and the severity-1.0 contest, values untouched — applied
  over the M22(f) sourced window, clear months after. The frozen
  `hormuz_2026_contested.json` stays untouched as the permanent-shock
  instrument. Score three things, comparing like with like (the
  contested months against the 2Q26 observations — never the blended
  year against a quarterly snapshot, and the scenario notes say so):
  **(i)** crude bridging — measured against the honest denominator:
  the ZERO-STORAGE TWIN of the same timed scenario (the identical
  world with every store's capacity zeroed — a tool/test-level
  counterfactual, deliberately NOT a scenario op, because a diagnostic
  twin is instrumentation, not scenario vocabulary). How much of the
  twin's unmet demand do stocks erase, which months still go short,
  and does any sourced 2026 stock behaviour from M22(f) corroborate
  the direction — never scored against the permanent-shock 273.3,
  which answers a different question;
  **(ii)** the LNG asymmetry — LNG's within-window collapse should
  look like the static verdict (nothing bridges it), and the honest
  expectation is that time does NOT close the Phase 4 overshoot, only
  dates it — if the overshoot heals in some month, that is a finding to
  diagnose, not a victory to bank; **(iii)** the forward curve — the
  contested months dear, the post-reopening months cheap, spreads
  obeying the carry identity, reported from the duals and written up.
  Direction test at the level earned; failure is a stop-and-report.
  Sensitivity: the window's length ±2 months, carry costs ±20% —
  stored with the rest. Write the M26 section of `DATA_NOTES.md`;
  refresh `BUILDLOG.md` Current state.
  ✅ *Checkpoint: the like-with-like scorecard is in `DATA_NOTES.md`; the
  bridging, asymmetry and forward-curve findings are written up with
  their sensitivity; the direction test guards what emerged (or we
  stopped); full suite passes.*

- **M27 — The console: the clock on screen.** A month scrubber on the
  console bar; the map draws the SELECTED month's flows (server-rendered
  SVG in every state — bring the plain-English choice of rendering all
  twelve layer sets per solve vs rendering per scrub-step on demand,
  with the payload and latency numbers measured, and let the human
  pick). A drawn month's flows are ANNUALIZED (×T) so arc widths share
  the baseline's scale and a width only changes when a volume did. Node
  panels gain a per-month price strip — twelve figures, numbers only,
  no new chart machinery while the redesign stays deferred; the full
  curve stays queryable in `period_prices` — and, where the node holds
  stores, a stock line (opening → closing, draw and fill, by month)
  plus a months-of-cover figure (stock ÷ that month's demand — the
  number policymakers actually quote); the chokepoint panel's
  utilization gains its per-month shape; the impact report gains a
  timeline block — worst month, months in shortage, stocks drawn —
  every number computed in `mapview.py` where tests read it (the M4
  rule). `FORESIGHT_EXPLAINER` appears wherever a
  multi-month result does. The scenario picker serves both new files;
  loading them reproduces M25 and M26 to the digit. Save → clear →
  reload round-trips period-ranged ops and the new op. No restyling —
  the deferred redesign stays deferred.
  ✅ *Checkpoint: driven in the live browser — scrubbing months redraws
  the map and panels with numbers matching the CLI to the digit; both
  scenario files reproduce their milestones from the picker; zero
  console errors; `verify.py --restart` passes; full suite passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 6.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product.** The M22 memo; every store
  argued per node with provenance; the M25 and M26 scorecards with their
  like-with-like framing; and — said out loud, the M8 treatment — what
  this model of time does NOT represent: perfect foresight inside the
  horizon (no surprise, no panic, no hoarding beyond arbitrage), flat
  seasonality, no floating storage, and a boundary rule that forbids
  un-authorized net annual drawdown by construction.
- **The store schedule is a data product**: labels, capacities, opening
  stocks, carry costs, loss rates and provenance in `data/world.json`,
  counted by `python -m engine sources`, never constants in solver code.
- **`solution.stock_levels`, `period_flows` and `period_prices` are data
  products** — returned by the engine API, queryable, never only drawn.
  The locked M0 shapes keep their annual meaning; tests pin aggregate =
  sum (mean, for prices) of detail. The forward curve is readable from
  `period_prices` with its duals attached.
- **The two scenario files are the phase's measurement** —
  `spr_2022.json` and `hormuz_2026_timed.json`, their `DATA_NOTES.md`
  sections carrying the scorecards; `hormuz_2026_contested.json` stays
  frozen as the permanent-shock instrument beside them.
- **The sensitivity records extend the Phase 4 store** — carry costs,
  authorization volumes and window lengths perturbed, conclusions that
  flip recorded queryably. A conclusion that dies inside its own
  numbers' uncertainty is labelled, never quoted bare.
- **New invariants to encode** (declared architecture goes in
  `tests/test_invariants.py`): T=1 + no storage ≡ pre-M22 bit-exact;
  `solve()` takes no time argument (verbatim survivor); the stationary
  baseline (twelve flat months, storage flat, shortage-free, nothing
  saturates); stock conservation inside `conservation_residuals`; store
  bounds and the closing-≥-opening boundary respected, relaxed only by
  a sourced authorization; positive carry cost on every store; the
  pro-rata annual price identity; aggregate = sum of period detail;
  `authorize_drawdown` is a relaxation under `is_restriction()`; the
  collapse-to-static reduction reproduces the static world; the
  whole-horizon neutrality spot-check (one shipped scenario's static
  and T=12 answers agreeing within tie tolerance); and every
  existing invariant — baseline feeds itself, nothing saturates, prices
  are duals, monotonicity, `apply()` purity, the M10/M14/M20 tripwires —
  survives every milestone of this phase. A tripwire firing is a
  STOP-and-report, never a band to widen.
- **Census expectations, stated not gated:** M24 adds storage quantities
  — sourced where the hunts landed (the US SPR and USDA carryover
  should), `derived` where arithmetic produced them, `recollection`
  where a hunt came up empty and the human chose to proceed. What this
  phase deliberately does NOT touch, so the list survives to Phase 6:
  the per-buyer switchable stop-prices, the six recollection pipeline
  capacities, the uncapped overland lanes (fix-list item 9), monthly
  seasonality (new, deferred here), floating storage (decimal-milestone
  territory if a backtest ever demands it), and the visual redesign —
  deferred since M5, untouched on principle.
