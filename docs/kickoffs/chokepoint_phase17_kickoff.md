# Chokepoint — Claude Code Kickoff Prompt
### Phase 17: The nation as owner — stock that stays home, and the price every LNG finding rests on

> **Ten decisions, made when this phase was scoped (2026-10-28), all easy
> to change before the build starts.** The human chose this phase from a
> six-option hand — national ownership as a CONSTRAINT, with data
> hardening round 5's switchable stop-price folded in as its first
> milestone — with "do that recommendation", and answered the three
> scoping questions with "write it", so every structural call below is
> the builder's recommendation, stated as such. If a decision is wrong,
> say so and this section gets edited — nothing below survives it
> unchanged.
>
> 1. **THE RULE IS "DRAWN STOCK STAYS HOME", AND IT IS ONE LINEAR ROW
>    PER NODE-MONTH.** Three phases ended at the same wall: japan's
>    observed 4.803 Mt of end-February LNG is unreproduced at any fear
>    (M40), any renewing fear (M48) or any risk weight (M72/M74),
>    because WHERE the world's precaution sits is a tie — pinning japan
>    costs 0.0 under foresight (M60), capping japan costs 0.0 under
>    every risk weight (M72). The objective side of the question is
>    closed: no preference chooses the address. The other side is a
>    CONSTRAINT. In the M2 split a tank hangs off its node's IN row, and
>    the only way a tonne drawn from it leaves the nation is the transit
>    arc IN → OUT and then an outflow. So the rule is
>    `transit[n,t] <= inflow[n,t]` for every month at a node whose tanks
>    discharge at home: the relay may carry what arrived from abroad and
>    nothing drawn from the tank. One row per node-month, no new column,
>    the M23 "a store adds no rows" economy kept for every tank that is
>    NOT home. (M60's row (c) tested the OPPOSITE direction — can each
>    holder drink its own tank locally — and found a 100% fungibility
>    leak, because home discharge frees imports to go elsewhere. That
>    leak is exactly why the rule has to bind the OUTBOUND arc, and the
>    probe measures M60's leak again under it.)
> 2. **THE RULE IS PER-STORE DATA, `discharge: "home" | "any"`, DEFAULT
>    "any" — bit-exact for every store written before this phase.** A
>    strategic reserve is national; a commercial terminal tank need not
>    be; which is which is curation, argued per store in DATA_NOTES with
>    the M8 treatment (what a "home" tank represents and does not), the
>    way `boundary` has been since M30. The loader validates the value,
>    `collapsed()` carries it, every store-construction site (apply,
>    `_remaining_world`, `_head_world`, the roll's rebase, the test
>    flattener) carries it — M52's five-site rule, extended by a generic
>    survival test so the NEXT field is caught without anyone coming
>    back. `VALID_OPS` stays 8: a rule about tanks is a fact about the
>    world, not a shock. A scenario-op form was considered and refused
>    for that reason.
> 3. **WHICH TANKS ARE HOME IS THE HUMAN'S CHOICE AT THE PROBE'S STOP,
>    measured first.** The probe runs the rule in three curations — every
>    LNG tank home; only the sourced-opening tanks home (japan, korea,
>    europe_nw, europe_med); none — and reports for each what the seam
>    holds by node, what the rule costs against the pooled twin, and
>    whether japan's address is now CHOSEN (a positive cap penalty, M72's
>    instrument) or still a tie. Crude and grain tanks are NOT ruled in
>    this phase: the SPR's barrels are exported in practice (2022's
>    releases were), and the phase's question is the LNG precaution.
> 4. **THE PREDICTION, committed before the probe's first number: under
>    the rule the address becomes DETERMINATE.** A nation's feared
>    shortfall in the event branch can then be covered only by its own
>    tank or by imports the event itself throttles, so the hedge's
>    pre-build for japan's shortfall must sit in japan — and capping
>    japan's tank at zero costs MORE than zero for the first time in this
>    project. If it is still a tie after the rule, pooling was never the
>    reason either, and that is the finding (STOP and report; M61's
>    retirement would then extend to the constraint side).
> 5. **THE SWITCHABLE STOP-PRICE IS SOURCED FIRST, because every LNG
>    finding rests on it.** 303.01/t (~$6/MMBtu × 50.50 MMBtu/t) is M16's
>    fallback (iii) — "the recalled middle of the pre-2021 band", never
>    retrieved — carried by four nodes, the top of the M71 census
>    (4,078.5 as a group), and the number that prices the Phase 4
>    overshoot, M19's peel, M62's induced shortage (303.01/t to the
>    digit), M40's arithmetic (two months' cryo rent OVER it) and so M74's
>    curve. M76 hunts a gas-to-coal switching range in directly-fetched
>    documents (the honest expected shape is a BAND, as the crude core's
>    was: a switching RANGE between the two plant efficiencies, with
>    coal and carbon prices as fetched inputs and a DERIVED label on the
>    result), writes `band` on the four leaves, and sweeps every headline
>    that rests on the value across it BEFORE the constraint is built —
>    so the constraint's numbers are read against a sourced interval,
>    not a recollection. The carried value is the human's choice at the
>    M76 stop (the M69 precedent); the rule from Phase 15 holds: a value
>    is carried only from a fetched document, a band is reported as a
>    sweep, nothing in between. The sweep includes M40's implied fear
>    RE-EXTRACTED at the band's ends (the arithmetic predicts it moves
>    inversely with the value, near one-for-one), M74's two quoted rows,
>    M62's premium and the 2026 unmet.
> 6. **THE PREMIUM OF OWNERSHIP IS MEASURED AS A CONSTRAINT TWIN, with
>    M62's four-way decomposition.** The ruled world against the SAME
>    question without the rule (same p, same branches, same risk weight)
>    — shortage, carry, freight, relay, closing to the total — so the
>    cost of making stock stay home is taken apart the way the cost of
>    making it national was at M62, and the two premiums (floor vs rule)
>    are read side by side. Like-with-like gains an ownership axis: a
>    ruled figure compares only with its own pooled twin.
> 7. **THE IMPLIED FEAR IS RE-EXTRACTED UNDER THE RULE, and japan's own
>    tank is a legitimate target again.** M40 conceded the location
>    because it was a tie; under a rule that makes it determinate, "what
>    p makes the hedge hold 4.803 Mt in JAPAN'S OWN TANKS" is the original
>    question, retried. M79 extracts both (the world total, as M40; japan's
>    own, as the kickoff first asked) and quotes them beside 0.152 with
>    the honesty clause. If japan's own tank still cannot reach 4.803 at
>    any p, that is reported as M40 reported it — and the reason now has
>    nowhere to hide.
> 8. **M61'S GUARD IS RE-AIMED, NOT SILENCED.** `test_the_location_of_the_
>    precaution_is_indeterminate` asserts that pinning japan under
>    FORESIGHT costs 0.0 — a statement about the OBJECTIVE, true on the
>    pooled world. If the human's curation makes japan's tank home, the
>    dataset's world is the ruled one and the guard would fire BY DESIGN.
>    The spec's answer: the guard keeps measuring the pooled world (the
>    rule stripped — one helper, the M64 "flattened" precedent) so M61's
>    retirement stays armed exactly as written, and a NEW guard asserts
>    the ruled world's pin costs MORE than zero — the address chosen by
>    the rule and by nothing else. Both read the same dataset; neither
>    re-pins the other's number.
> 9. **THE BASELINE INVARIANTS ARE NOT NEGOTIABLE, and the rule is
>    measured on the undisturbed world first.** No month short, nothing
>    saturating, LNG reconciled within 0.5%, every obligation met, the
>    periodic baseline stationary in the M24/M31 sense — and the M64
>    clock decomposition re-run, because a tank that may not export may
>    change the flat world's freight (a fourth named term if it does,
>    beside the cycle stores and the seasons; zero if the rule never
>    binds undisturbed, which is the prediction).
> 10. **TRIPWIRES, STOP-AND-REPORT.** M67's like-with-like duration
>     tripwire (its scenarios are untouched); the 81.327 strait identity
>     (physics, untouched by a rule about tanks); M72's two-branch
>     relabelling (a rule changes the feasible set, not the objective, so
>     CVaR at p must still equal the plain hedge at p′ ON THE RULED WORLD
>     — predicted exact, and a failure means the assembly broke); the
>     loader's descending-values rule on a sourced switchable value (it
>     must stay strictly below the 613.76 captive core, or the core's
>     derivation is wrong too, and that is reported).

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M77.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 17 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 16's state — M72
through M75 committed (`62bc5e4`), the full suite green (352 passed, 5
skipped), `verify.py --restart` PASS — and lead with anything logged as
an open bug. As of this writing there are none; the standing awareness
items are the kink degeneracy (inherent, pinned, `verify_prices` the
referee), the headless-capture floor (~500px, M45), M24's
`freight_before` in the view model (not on screen), the M68 offer of the
regret on screen (deferred, not struck), the `verify.py` startup margin
(M68.6 still offered), and the study queue at 42 against its ~35 cap
with seven prunes proposed and unanswered — raise the prunes at the
first checkpoint, with the three Phase 15 and three Phase 16 candidates
beside them, and add nothing until the human has chosen.

**Four operational rules this phase inherits, all measured, none
optional.** Run everything under `.venv\Scripts\python.exe`. Launch the
full suite DETACHED with a completion marker (5 to 15 minutes on an idle
machine), never edit the tree under it, and run `verify.py --restart`
AFTER it. The M62.5 rule, both halves: a figure that was measured
belongs to the artifact that measured it, every consumer reads it from
there, and something has to check that the artifact still means what it
says. And regeneration order is part of a cross-check's provenance:
`m40_fear` before `m62_ownership`, `m60_probe`, `m74_risk`; `m60_probe`
before `m61_locations`; and this phase's `m80_ownership` after both
`m40_fear` and `m74_risk`, whose figures it reads.

**THE PROBE-FIRST RULE APPLIES IN BOTH FORMS.** The rule is a
formulation change — a new ROW kind — so the LP form is probed on a toy
and on the real world before the engine is touched, with expectations
committed before the first number (M38, M65, M72). And the stop-price is
a data change, so its MEASURE is written down before it is used: a
switching price is a range between two plants' efficiencies, in $/MMBtu
at a stated coal price and a stated carbon price, converted at the
registry's 50.50 MMBtu/t — crude-with-condensate's lesson (M69) applied
to gas. The project's own precedents for what a probe finds: M29, M34,
M38, M65, M72. The expected surprise here is decision 4's failure — a
tie that survives the rule — and the probe is built to make that
unmissable.

## 1 — What we're building (and why)

Every instrument this project has pointed at japan's winter stock has
reproduced the quantity the world holds and not the address, and Phase
16 proved why on the objective side: fear and dread buy tonnes, the
tie-break picks tanks, and nothing a cost-minimising world planner
prefers can make stock sit where it is owned. Reality's stocks ARE
national; a reserve that can only be drawn at home is a constraint, not
a taste. This phase builds that constraint as a property of a tank —
drawn stock stays home — and asks what it does: whether the hedge's
precaution now lands in japan's own tanks, what that costs against the
pooled world, whether japan's observed 4.803 Mt becomes reproducible at
some fear, and how the pooling frontier moves when ownership is a rule
rather than a floor. And because every one of those numbers is priced at
a recalled $6/MMBtu, the phase sources that figure first and reads
everything that rests on it across the interval the record supports.
Success is specific: the switchable stop-price carried from a document or
bracketed by one, with the sweep committed; the rule as per-store data
with its reductions bit-exact and its premium decomposed; the probe's
three curations measured and the human's choice recorded; the two
extractions under the rule quoted beside M40's; M61's guard re-aimed and
a new one armed; the console showing which tanks stay home and the live
drive showing japan's tank filled where Phase 8 showed 0.0 — or the
honest contrary, said plainly. Priorities unchanged: correct LP > honest
data > structured products > map UI.

## 2 — Locked-in design decisions

- **The rule, as code (decision 1).** In `solver._build`, for every
  (node, month) where the node has at least one store with
  `discharge == "home"` for that commodity, one A_ub row:
  `transit[n,c,t] − sum(inflow[n,c,t]) <= 0`. No new column. The row's
  dual is the rent on being national, reported on the Solution as
  `home_discharge_duals` (added, never substituted) the way store floor
  duals are. The hedge's blocks inherit it through `_build(as_block=True)`
  with nothing else to do.
- **The field (decision 2).** `Store.discharge: str = "any"`; the loader
  accepts only "home" / "any"; `collapsed()`, `apply()`,
  `_remaining_world`, `_head_world`, the roll's rebase and the test
  flattener carry it; a generic survival test compares every Store field
  across all five sites so the next field is caught by name. The
  dataset's curation is `tools/build_world.py`'s, with the argument per
  store, chosen at M78's stop.
- **The stop-price rule (decision 5), as data and as a test.** A
  switchable value carries `src: <document>` only if fetched directly
  and stating the figure or both derivation inputs; a band lives beside
  the leaf as `band: {floor, ceiling, floor_src, ceiling_src, note}`;
  `test_a_banded_value_sits_inside_its_band` already covers any banded
  leaf; the loader's descending-values rule is non-vacuous on it. The
  four nodes stay ONE block unless a source differentiates them
  (expected: none, written down).
- **The sweep is a data product (decision 5).** `tools/m76_sweep.py`
  (M71's machinery pointed at the switchable leaf) writes
  `snapshots/switchable_sweep.json`: floor / carried / ceiling columns,
  the generators imported from the tools that published each headline,
  the carried column cross-checked against the committed scorecards;
  guarded by `test_the_switchable_sweep_still_brackets_the_scorecards`
  (the M71 guard's twin).
- **The premium instrument (decision 6).** `tools/m80_ownership.py`
  reuses M62's `decompose()` and seam helpers on (ruled world, pooled
  twin) pairs — the same questions, the rule stripped for the twin —
  and asserts closure to 1e-9. The address instrument is M72's cap,
  lifted into `shock` as `cap_store(world, node, commodity, label,
  level, through)`, instrumentation-only (no op), so the probe, the
  backtest and the guard share one.
- **The two guards (decision 8).** `test_the_location_of_the_precaution_
  is_indeterminate` reads the dataset with the rule STRIPPED (one helper,
  `_pooled(world)`), so it keeps asserting what M61 asserted;
  `test_the_rule_chooses_the_address` asserts that on the dataset AS
  CURATED, if any LNG tank is home, pinning japan under foresight costs
  more than zero. If the human curates no tank home, the second guard
  skips by name and says why.
- **THE BASELINE INVARIANTS ARE NOT NEGOTIABLE (decision 9).** After the
  rule and after the data: no month short, nothing saturating
  undisturbed, stationary, LNG reconciled within 0.5%, obligations met.
  If either breaks one, STOP and report which store or which figure —
  reconciliation, never a number softened.
- **Snapshots and pins move WITH REASONING IN PLACE** — the M31/M53
  pattern. Every scorecard an expectation names is archived under
  `snapshots/pre_m77/` (the stop-price) and `snapshots/pre_m79/` (the
  rule) with `EXPECTATIONS.md` committed BEFORE regeneration; every pin
  that moves carries its old value, its new value and the sentence.
  Decision 10's tripwires are STOP-and-report.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) under `.venv` — one new inequality row kind in
`_build`, so solve time should not move measurably; Flask on dedicated
port 5087, server-rendered SVG, fully offline; pytest for invariants; no
new dependencies. `tools/build_world.py` gains the `discharge` field and
the switchable band; the in-app browser is the instrument for fetching
the switching-range documents; fetches happen at build time, never at
runtime.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and the FULL suite
(`python -m pytest tests/ -q`, detached) pass on my machine, with a
`BUILDLOG.md` entry appended and a commit made.

- **M76 — Sourcing pass 8: the switchable stop-price, and the sweep
  across its band.** (a) THE HUNT: gas-to-coal switching ranges in
  directly-fetched documents — IEA's gas market reports (the published
  "coal-to-gas switching range" for Europe and Asia), ACER/EU ETS
  carbon prices, EIA's coal and Henry Hub series, a plant-efficiency
  source for both ends of the range — each input fetched, the measure
  written down before use (decision 5), the conversion at the registry's
  50.50 MMBtu/t. A per-region differentiation looked for and, expected,
  recorded as not found. (b) THE BAND staged in `data/m76_staging/`
  beside the four leaves, with the sentence that says what kind of
  number each anchor is. (c) THE SWEEP, on today's world with the four
  values set to floor / carried (303.01, recollection) / ceiling:
  `hormuz_2026_contested`'s unmet and strait mix; M19's peel severity
  (the ladder's step is AT the value by construction — measured, not
  assumed); M40's implied fear RE-EXTRACTED at floor and ceiling (two
  detached extractions; the arithmetic predicts ~inverse); M74's two
  quoted rows (bisections); M62's premium and its induced price; the
  census top group's leverage. Written to `snapshots/switchable_sweep.json`
  with the carried column cross-checked, guarded.
  ✅ *Checkpoint: the staging file, the band with its anchors, the sweep
  table quotable row by row, the memo in `DATA_NOTES.md`. **The phase
  STOPS here for ONE choice that is not the builder's**: the carried
  switchable value — keep 303.01 inside the band and say so, or move to
  a sourced anchor — off the sweep's own table of what each choice does
  to the published headlines.*
- **M77 — The data: the switchable value enters the world (if the human
  moved it), and the regeneration.** The chosen value and its band via
  `tools/build_world.py`; the invariant sweep (baseline feeds itself,
  nothing saturates, stationary, LNG reconciled, obligations met);
  `snapshots/current.json` re-frozen; `pre_m77/EXPECTATIONS.md` committed
  BEFORE every scorecard that reads the value is regenerated in
  dependency order (M19's sensitivity, M40, M48, M54, M60/M61, M62, M64,
  M67, M71's census and sweep, M74); the table scored; every pin
  re-pinned with the arithmetic shown. If the human kept 303.01, this
  milestone is the band on the leaf, the guard, and a one-line entry —
  nothing regenerates, and that is said.
  ✅ *Checkpoint: suite green; the before/after table; driven live — the
  panel's tranche row showing the sourced value or the band's note.*
- **M78 — The probe: drawn stock stays home, measured before it is
  built.** `tools/m78_probe.py`, `snapshots/ownership_probe.json`;
  expectations git-committed BEFORE the first run, scored by the run.
  (a) THE TOY: two importers and one exporter, one tank each importer,
  one feared closure; the rule as a hand row; the reduction (no home
  tank → bit-exact); the rule binding only when a tank's draw would have
  been relayed; the row's dual as the rent on being national, checked
  against perturb-and-resolve. (b) THE REAL WORLD, three curations
  (decision 3), each under foresight and under the hedge at today's
  implied fear: the seam by node; japan's own tank; M72's cap penalty on
  japan (the address verdict, decision 4); the premium against the
  pooled twin with M62's decomposition; M60's row (c) leak re-measured
  under the rule; the undisturbed baseline (does the rule bind at all
  with nothing shocked — predicted no); the M64 clock decomposition
  (predicted: no fourth term); the two-branch relabelling on the ruled
  world (predicted exact); solve time. (c) THE FRONTIER: with the rule
  on, the largest stock at which every nation can still hold its share
  (M62's S* re-asked for a rule rather than a floor).
  ✅ *Checkpoint: the probe record and its scored expectations; the
  three-curation table; the address verdict per curation; the premium
  decompositions; the toy's dual table. **The phase STOPS here for the
  human's choice**: which tanks are home in the dataset (every LNG tank
  / the four sourced-opening tanks / none — or a curation of the human's
  own, argued per store), off the table. The stop also REPORTS, without
  asking: whether decision 4's prediction held in any curation.*
- **M79 — The mechanism and the data: `discharge` on the store, the
  row in `_build`, the curation chosen.** `Store.discharge`, the loader,
  the five construction sites and the generic survival test; the row in
  `_build` with its duals on the Solution; `cap_store` lifted into
  `shock`; `_pooled(world)` as a test helper; the dataset curated as
  chosen with the argument per store; `pre_m79/EXPECTATIONS.md`
  committed BEFORE the regeneration of every scorecard the rule can
  touch (M40, M48, M60/M61, M62, M64, M74 in order); the two guards
  (decision 8); the invariant sweep; `current.json` re-frozen; every pin
  re-pinned with reasons. Pre/post snapshot with no home tank: ZERO
  differences (the M39/M66 standard) — proved by `tools/m79_reduction.py`
  on the pooled world.
  ✅ *Checkpoint: suite green including both guards; the reduction proof
  committed; the CLI's hedged report naming the rent on being national
  where it binds; the regeneration scored against its expectations.*
- **M80 — The backtest: what ownership costs, and whether japan's tank
  can be filled.** `tools/m80_ownership.py`, `snapshots/ownership_
  scorecard.json`, expectations committed pre-run. (a) THE PREMIUM OF
  THE RULE at today's implied fear and under foresight, four-way, beside
  M62's premium of the floor — two prices of the same sentence
  ("stock must be where it is owned"), one as a floor and one as a
  rule. (b) THE TWO EXTRACTIONS under the rule (decision 7): the world
  LNG seam total against 4.803, and japan's OWN tank against 4.803 — the
  original M40 question retried — each quoted beside 0.152 with the
  honesty clause; if japan's own tank cannot reach the target at any p,
  the reason reported with the by-node table. (c) THE FRONTIER under the
  rule beside M62's S*. (d) THE ADDRESS at every row: the cap penalty,
  now expected positive. (e) SENSITIVITY: LNG carry ±20%, the switchable
  value at its band's ends (read from the M76 sweep, not re-solved where
  the sweep already measured it), window ±1 month.
  `test_the_ownership_scorecard_direction_holds` pins the earned parts.
  ✅ *Checkpoint: the scorecard committed and scored; the direction test
  proved to fire; the memo with the two premiums side by side and the
  two extractions beside M40's.*
- **M81 — The console: where stock stays home, on screen — PHASE 17
  COMPLETE.** The rule is DATA, so there is no new knowledge row: the
  node panel's store rows say "discharges at home" where the store does
  (computed in `mapview`, never the JS), the CLI/console STORE_EXPLAINER
  names the rule (the M15 shared-text rule), and the hedged report's
  rent-on-being-national appears on the panel where it binds. Driven
  live: `hormuz_2026_timed` hedged at the implied fear — japan's store
  strip showing the pre-build in its own tank where Phase 8 showed 0.0
  (or not, and the panel says what the probe said); the bill to the
  digit against the scorecard; zero console errors.
  ✅ *Checkpoint: suite green; `verify.py --restart` PASS after the
  suite; `BUILDLOG.md`, `DATA_NOTES.md` and `CLAUDE.md` ("What M76–M81
  added") appended; commit.*

**STOP at the end of this phase and wait for my confirmation before
Phase 18.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M76 findings memo (the
  switching-range documents, the measure, the band with what kind of
  number each anchor is, the sweep), the M77 before/after if the value
  moved, the M78 probe memo (the three curations, the address verdict,
  the premiums, M60's leak re-measured), the M80 backtest memo (the two
  premiums side by side, the two extractions beside M40's, the frontier)
  — plus, in the M8 treatment, what a "home" tank does NOT represent: a
  legal export ban, a measured behaviour, or a claim about any nation's
  policy. It is the constraint form of "stock is national", chosen so
  its price can be read beside the floor form's.
- **The band is DATA and the sweep is a data product** (`band` on the
  four switchable leaves; `snapshots/switchable_sweep.json` with the
  M71 shape); **the rule is DATA** (`discharge` per store); the probe and
  the backtest are data products with stable shapes, each carrying its
  own `expectations` block scored from its own run; the premium
  instrument reuses M62's decomposition so the two premiums are the same
  arithmetic.
- **New invariants to encode**: the rule's reduction (no home tank →
  bit-exact); the rule is a restriction (ruled cost ≥ pooled, per
  question); the premium's four-way closure; the two guards (decision
  8); the generic Store-field survival test across five sites; the
  two-branch relabelling exact on the ruled world; the switchable band
  on its leaf and the switchable sweep bracketing the scorecards; the
  descending-values rule non-vacuous on the switchable value; the LNG
  world-total reconciliation; `VALID_OPS` still 8; `solve()`'s one
  argument; `solve_hedged`'s four. A tripwire firing is a
  STOP-and-report, never a band to widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 18**: crude and grain tanks under the rule (the SPR exports
  in practice; a crude rule is a different argument); a second feared
  event and a console branch-set editor; rolling fear under a risk
  weight; floating storage; the rest of the M71 hunt list (two GIIGNL
  LNG production figures, four Gulf grain consumptions); the regret on
  screen; M24's `freight_before`; the `verify.py` startup margin;
  per-nation risk preferences (a game, not an LP).
