# Chokepoint — Claude Code Kickoff Prompt
### Phase 6: The seasons — why anyone holds stock

> **Five decisions, made when this phase was scoped (2026-08-26), all easy
> to change before the build starts.** This spec was drafted without the
> usual scoping interview — the human said "go ahead with Phase 6" and the
> Phase 5 deferral list said what Phase 6 had to choose from — so unlike
> Phases 4 and 5 these are RECOMMENDED options the human has NOT yet
> confirmed. Read them first; if any is wrong, say so and this section gets
> edited — nothing below survives it unchanged.
>
> 1. **Scope is MONTHLY SEASONALITY** — the newest deferral, logged at
>    Phase 5 as "a sourcing job, deferred." The clock exists; every month
>    is identical. Real months are not: harvests arrive in two or three of
>    them, heating demand peaks in winter, and the silo exists because
>    September's corn is eaten in June. This is the last mechanism on the
>    deferred list, and it answers the confession M23 wrote into
>    `CLAUDE.md`: "this model has no risk and no surprise, so it cannot
>    explain why anyone holds stock; the reason lives outside it."
>    Seasonality brings the first reason INSIDE the model. What Phase 6 is
>    NOT, each with its reason: not the visual redesign (deferred since M5
>    on principle; it is a presentation job and the model still has an
>    honesty gap to close first); not floating storage (decimal-milestone
>    territory only if a backtest demands it — none has); not the
>    per-buyer switchable stop-prices (Phase 4 territory, no backtest is
>    currently blocked on them); not the six recollection pipeline
>    capacities or the uncapped overland lanes (data hunts with no
>    mechanism attached — the standing rule is no hunts beyond what the
>    mechanism itself needs).
> 2. **The mechanism is a PROFILE: twelve multiplicative weights, mean
>    exactly 1, attached to a (node, commodity) demand or production
>    figure.** The dataset stays ANNUAL — the sourced Mt/yr figure keeps
>    meaning exactly what its provenance says — and the profile only
>    distributes it across the year: month t receives `value × w_t / T`.
>    An absent profile means flat (all ones), and **absent ≡ flat must be
>    BIT-EXACT** — the containment pattern of M17 (absent tranches) and
>    M23 (T=1), third appearance, proved the same way: a zero-diff
>    snapshot on the real dataset. Not additive monthly overrides (two
>    numbers claiming one truth), and not a per-month dataset (which
>    would break every annual provenance chain built since M1).
> 3. **The boundary rule goes back on trial, and it becomes PER-STORE
>    DATA.** M23's rule — a store's opening level is a floor in every
>    period — was chosen on measurement because a FLAT world drains every
>    free tank in month 1 and refills it in month 12. A seasonal world is
>    exactly where that reasoning stops applying: the harvest gradient is
>    a real reason to hold stock that can pay the carry, and a grain silo
>    that may never dip below its January level cannot do its one job.
>    Recommended shape: each store carries a curated `boundary` field —
>    `floor` (today's rule, the DEFAULT, so the untouched dataset is
>    bit-exact by construction) or `cycle` (closing ≥ opening, the
>    original Phase 5 spec rule, honest only where a seasonal gradient
>    exists to defeat the end-dump). `authorize_drawdown` keeps its exact
>    meaning on `floor` stores and is REJECTED by `plan()` on `cycle`
>    stores with a plain-English error — a seasonal store needs no
>    permission to do its seasonal job, and the curation stays what says
>    "spare capacity" versus "somebody's reserve." **This is probed
>    before it is designed (M29), and the phase STOPS mid-build for the
>    human to pick the rule off the measured table — the M23 precedent,
>    on the same question.**
> 4. **The backtest scores the BASELINE — the first time the undisturbed
>    world has a shape to get right.** Every backtest so far scored a
>    shock. This one asks whether the annual stock cycle that EMERGES
>    from sourced harvest calendars, demand shapes and carrying costs
>    alone matches the cycle reality measures: peak month, trough month,
>    amplitude, shape correlation — the like-with-like discipline M26
>    built, pointed at the baseline itself. The candidate yardstick is
>    the USDA quarterly grain stocks series (a real, published series;
>    named here as a HUNT TARGET, not a citation — M28 must actually
>    retrieve it before anything is scored against it).
> 5. **Months may earn NAMES — only if a calendar origin lands as
>    sourced data.** M27 refused month names because the dataset made no
>    calendar claim. A harvest profile IS a calendar claim, and M24's
>    store openings already carry dated readings (the SPR figure is
>    "December 2025 ending stocks"). If M28's hunts pin the profiles and
>    the openings to the same origin month, `calendar_origin` enters the
>    dataset with provenance and the console may finally say "March" —
>    reversing M27's decision deliberately, because the data now makes
>    the claim. If the origins cannot be reconciled, periods stay
>    numbered and the spec's console milestone ships without names.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine
and loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it;
build in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions;
commit at every milestone; patch gaps with decimal milestones (M29.5),
never regenerate this document mid-build. Project state lives in
`BUILDLOG.md`, not chat history — **append an entry (shipped / deferred /
open bugs / decisions) at the end of every milestone below.**

**This is a Phase 6 spec, so there is no M0.** Before anything else: read
`BUILDLOG.md` end to end and confirm Phase 5's state — M22 through M27
committed, the full suite green, `verify.py` PASS — and lead with anything
logged as an open bug. As of this writing the standing items are
awareness, not action: the kink degeneracy (a dual at exactly-exhausted
supply is a range, not a number) is inherent, zero occurrences on the real
dataset, pinned on a toy, and `verify_prices` remains the referee — note
that a seasonal world can put a SINGLE MONTH at exact exhaustion (M23
already saw one in a probe), so run `--verify-prices` on anything new
before believing it. The visual redesign stays deferred and nothing gets
restyled in this phase.

**This phase deliberately AMENDS architecture invariants, and the
amendments are listed in §2.** The M23 precedent applies: the enforcing
tests change at the milestone that lands each amendment, `CLAUDE.md`'s
invariant section is amended in the same commit, and the old behaviour is
CONTAINED as the flat/default case, bit-exact, never merely replaced. If a
test blocks something this spec did not explicitly amend, the test is
right — stop and say so.

## 1 — What we're building (and why)

Phase 5 gave the world a clock and proved stocks bridge a shock — but only
when a scenario explicitly authorizes the draw, because in a flat world
with a positive carrying cost no rational plan holds stock at all. That is
a confessed hole in the model's honesty: real reserves exist for reasons,
and the most measurable reason is the calendar. This phase writes the
calendar in: sourced monthly shapes on the figures that genuinely have
them (harvests on grain production, winter on LNG demand — crude stays
flat and the flatness is argued, the Phase 4 evidence-led asymmetry
again), a boundary rule that lets working stock cycle while strategic
reserves keep their floors, and a backtest that scores the baseline's
emergent cycle against reality's measured one. Success is specific: the
undisturbed world develops an honest annual heartbeat from data and
carrying costs alone — nothing hand-drawn — and every Phase 5 result
survives as the flat special case, bit for bit. Priorities unchanged:
correct LP > honest data > structured products > map UI.

## 2 — Locked-in design decisions

- **The profile schema.** A (node, commodity) entry under `consumption`
  or `production` may carry `profile`: twelve non-negative weights whose
  mean the loader REQUIRES to be 1 within a stated tolerance (reject,
  don't renormalize silently — a wrong sum is a data bug, and quiet
  fixing is how it survives). Each profile carries provenance like every
  other figure: `src`, `note`, tiered sourced / derived / recollection.
  Chokepoint ceilings and edge capacities do NOT take profiles — a
  ceiling is physics, not appetite; a seasonal capacity event (a Panama
  drought) is a SCENARIO, and the period-ranged ops from Phase 5 already
  express it.
- **Tranches ride pro-rata and need no change — verify, don't trust.**
  Tranches are shares of demand, so a profiled month's tranche bounds
  scale with that month's demand automatically. The M29 probe confirms
  this on a toy before the mechanism is committed; if it finds
  otherwise, stop and bring it to the human.
- **The annual price identity gains a WEIGHT, and the probe must
  re-derive it before the engine is touched.** Today the annual price is
  the plain mean of the twelve monthly duals, because one more annual
  tonne arrives 1/T per month. Under a profiled demand one more annual
  tonne arrives `w_t/T` in month t, so the expected identity is the
  PROFILE-WEIGHTED mean of the monthly duals — reducing to the plain
  mean wherever the profile is flat. `verify_prices` is expected to need
  NO change for the fourth time, and for the same structural reason:
  it perturbs via `scale_demand`, which scales the profiled demand
  pro-rata — the referee and the report ask the same question by
  construction. The probe must confirm both statements against
  perturb-and-resolve before M30 writes a line of engine code; a
  disagreement is a STOP, not a judgement call.
- **The boundary rule is per-store data** (decision 3 above): `boundary:
  "floor" | "cycle"`, default `floor`, curated and argued per store in
  `DATA_NOTES.md`. `cycle` means closing ≥ opening — the periodic
  boundary condition standing in for the wrap-around a one-year horizon
  cannot have — and the probe must measure the edge distortion that
  surrogate causes (why hold anything in month 12 beyond the constraint?
  Measure it, state it on the record).
- **Grain store capacities must rise above their openings, from
  sources.** M24 set capacity = opening wherever no tank size was
  published — deliberately conservative for a bridging claim, and
  structurally fatal for a seasonal one: floor == ceiling == opening
  admits no harvest bulge. M28 hunts the PEAK-vs-trough stock readings
  (the USDA quarterly series is the natural place for them to land) so
  `cycle` stores get a sourced ceiling. No sourced peak, no `cycle`
  re-curation for that store — it stays `floor` and the gap is stated,
  never estimated into existence.
- **The alignment trap, named before it bites: the profile's month 1 and
  the store's opening reading must describe the same calendar month.**
  M24's openings are dated readings (December 2025 for the SPR). A
  harvest profile phased to a January origin against an opening measured
  in August starts the cycle half a phase wrong and no test would catch
  it — the numbers are all individually right. `calendar_origin` is one
  dataset-level field, every profile is phased to it, and M31 checks
  each store's opening date against it as part of curation.
- **Invariant amendments, enumerated — nothing else changes:**
  1. *The stationary baseline becomes the PERIODIC baseline.* The
     undisturbed world must feed itself in every month, saturate nothing
     in any month, and end every store within tolerance of its opening
     (no secular drift). With every profile flat and every store `floor`
     it must reduce BIT-EXACT to the M24 stationary baseline — that
     invariant survives as the contained case, and the reduction is
     test-pinned.
  2. *The annual price becomes the profile-weighted mean of the monthly
     duals* (plain mean when flat). `price == dual +
     shortage_bound_dual` survives term for term; aggregate == weighted
     mean of detail replaces aggregate == mean of detail.
  3. *The clock's whole-horizon NEUTRALITY becomes conditional on
     flatness.* M24 measured T=12 ≡ static on every shipped scenario;
     once real profiles land, a seasonal world's annual answer may
     legitimately differ from the static one — that difference is the
     phase's content, not a bug. The neutrality test keeps its full
     force on flat worlds; `World.collapsed()` stays the static
     instrument and the Phase 4 sweeps keep replaying against it.
  4. *The boundary rule reads per-store data* per M29's decision.
  The carrying charge is no longer constant across scenarios once stock
  cycles — `Solution.carrying_charge` keeps the total separable, and
  diffs stay honest because both sides compute it identically; the
  "cancels out of every delta" clause in `CLAUDE.md` gets amended to say
  when it still holds (flat worlds) and when it does not.
- **Solve cost is expected UNCHANGED and the 3.0 s bar stands.**
  Profiles change right-hand sides and bounds, not the column count; the
  M29 probe confirms on the real dataset's dimensions before M30
  commits.
- **The dataset stays annual; dividing by T stays the solver's job**
  (sixth appearance of the units trap). `w_t` multiplies INSIDE the
  solver at index time; nothing in `world.json` is ever stored
  per-month.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) for the LP — the duals ARE the prices; Flask on
dedicated port 5087, server-rendered SVG, fully offline; pytest for
invariants; no new runtime dependencies expected. If an M28 hunt needs a
parsing tool, it goes in `tools/` as a build-time dependency like
`searoute` and `pypdf` — never into `engine/` or `requirements.txt`.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine, with a
`BUILDLOG.md` entry appended and a commit made.

- **M28 — Sourcing pass 6: the shapes.** The hunts, census expectations
  stated not gated: (a) harvest calendars for the modelled grain
  exporters — which months the crop arrives, per node, the USDA/FAS crop
  calendar being the natural landing place; (b) the monthly shape of LNG
  demand for the big seasonal importers (Europe, Japan, Korea — monthly
  import or gas-consumption series; Eurostat/JODI/METI are candidate
  homes); (c) the peak-vs-trough grain stock readings that give `cycle`
  stores a sourced ceiling and the backtest its yardstick (USDA
  quarterly stocks); (d) the RE-HUNT of LNG tank capacity — the standing
  weakest link, and `test_the_dataset_holds_no_lng_and_says_why` fires
  by design if a store ever appears without this hunt being revisited;
  (e) crude's flatness ARGUED with whatever the hunts surface, not
  assumed silently. Every retrieval tiered sourced / derived /
  recollection; every empty hunt recorded so nobody repeats it. Profiles
  land as staged tables with provenance, NOT yet wired into
  `world.json`. Deliverable: the M28 memo in `DATA_NOTES.md`.
  ✅ *Checkpoint: memo written, staged tables committed, sources
  registered so `python -m engine sources` counts them, full suite still
  green (nothing consumed the tables yet).*
- **M29 — The probe: the boundary rule on trial, BEFORE the mechanism is
  designed.** The M23 method, same question, new world. On toy worlds
  with a harvest profile, a carry cost and each candidate rule (`floor`
  everywhere; `cycle` everywhere; the recommended per-store split),
  MEASURE: does an honest cycle emerge; does the end-dump reappear
  anywhere (especially: a `cycle` store in a FLAT world — the known
  pathology, which is why `cycle` is curation, not default); what edge
  distortion the closing-≥-opening surrogate causes near months 1 and
  12; does `authorize_drawdown` still bite on `floor` stores mid-cycle;
  the annual price identity re-derived against perturb-and-resolve in
  every regime (profiled demand, profiled production, cycling store at
  neither bound, store at its floor, tranche at bound); the forward
  spread identity inside a cycling year; solve time at the real
  dataset's dimensions. **Then STOP — bring the measured table to the
  human and let him pick the rule, exactly as M23's boundary decision
  was made.** No engine code before the decision.
  ✅ *Checkpoint: probe script in `tools/`, findings and the decision
  recorded in `BUILDLOG.md` and `DATA_NOTES.md`.*
- **M30 — The mechanism.** `profile` and `calendar_origin` in the
  loader with full validation; the solver distributes annual figures by
  weight; the chosen boundary rule; `plan()` rejecting
  `authorize_drawdown` aimed at a `cycle` store in plain English;
  `apply()` reading per-period values as M23 requires (and scale ops
  scaling the year pro-rata, profile untouched — tranches' exact
  semantics). The amended invariants land HERE, in
  `tests/test_invariants.py` and `CLAUDE.md`, same commit. Proof
  obligations: zero-diff snapshot of the real (still profile-free)
  dataset against the M27 engine — absent ≡ flat, bit-exact; toy-world
  pins for the weighted price identity and the periodic baseline;
  `VALID_OPS` unchanged at 8 (seasonality is data, not a shock — no new
  op).
  ✅ *Checkpoint: full suite green including the new pins;
  `tools/snapshot.py diff` reports ZERO differences on the real
  dataset.*
- **M31 — The data.** M28's staged tables enter `world.json`: profiles
  on grain production and LNG demand where sourced (crude flat, argued);
  `calendar_origin` set and every store's opening date checked against
  it; grain stores re-curated to `cycle` ONLY where a sourced peak gave
  them a ceiling; every choice argued per node in `DATA_NOTES.md`. Then
  the reconciliation, M9.5's rule with a time axis: the periodic
  baseline must feed itself in EVERY month, saturate nothing in any
  month, and drift nowhere year-over-year. If a month goes short or a
  chokepoint saturates, the data is inconsistent — reconcile the
  figures, never tune a share or a profile until it stops.
  ✅ *Checkpoint: `python -m engine.solve` shows the cycle (stocks
  filling at harvest, drawing through the lean months); baseline
  invariants green; `--verify-prices` clean on the seasonal baseline.*
- **M32 — The backtest: does the model breathe on reality's calendar?**
  Score the baseline's EMERGENT stock cycle against the sourced
  observed one, like-with-like: peak month, trough month, amplitude,
  shape correlation — per M26's discipline, never a blended annual
  figure against a quarterly reading. Sensitivity per the Phase 4
  store: carry ±20%, profile amplitude ±20%, which conclusions flip
  recorded queryably; a conclusion that dies inside its own numbers'
  uncertainty is labelled, never quoted bare. Also re-run ONE shipped
  shock (the timed Hormuz instrument) on the seasonal world and report
  what the calendar changes — a shock landing at the stock trough
  should hurt more than one landing at the peak; whether it does, and
  by how much, is a finding either way. Scorecard in `DATA_NOTES.md`.
  ✅ *Checkpoint: scorecard and sensitivity records committed; the
  direction test pinning the earned parts (and saying what it does NOT
  pin) is green.*
- **M33 — The console: the seasons on screen.** Months get their names
  wherever `calendar_origin` earned them (numbered otherwise); the
  baseline scrub now shows the cycle — stock strips rise and fall,
  months-of-cover moves through the year — which means the M27
  stationary short-circuit legitimately stops firing on a seasonal
  baseline: MEASURE the payload and note it, don't rediscover it as a
  bug. Panels keep the M27 annualization rule (flows × T, levels as
  themselves). The scenario picker still reproduces M25 and M26 to the
  digit on the collapsed/flat instruments they were scored on. No
  restyle — the redesign stays deferred.
  ✅ *Checkpoint: driven in the live browser — the baseline visibly
  breathes month to month, numbers match the CLI to the digit, zero
  console errors; `verify.py --restart` passes; full suite passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 7.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M28 memo, every profile
  and every `boundary` re-curation argued per node with provenance, the
  M29 probe table and the human's rule decision, the M32 scorecard with
  its like-with-like framing, and — the M8 treatment, said out loud —
  what this model of seasons does NOT represent: perfect foresight
  still (a foreseen harvest, never a failed one), no weather, no
  intra-month shape, and any commodity left flat because the hunt came
  back empty rather than because the world is.
- **Profiles are data products**: staged tables at M28, dataset entries
  at M31, queryable via the existing inspect tooling, never constants
  in solver code.
- **The scorecard and sensitivity records extend the Phase 4/5 store**
  — same shapes, same flip-labelling discipline.
- **New invariants to encode** (declared architecture goes in
  `tests/test_invariants.py`): absent-profile ≡ flat bit-exact; the
  periodic baseline (fed every month, saturating nowhere, no
  year-over-year drift, reducing bit-exact to M24's stationary baseline
  when flat); the weighted annual price identity with its flat
  reduction; the per-store boundary rule per M29's decision, with
  `authorize_drawdown` rejected on `cycle` stores; loader rejection of
  a profile whose mean is not 1; `calendar_origin` required whenever
  any profile is present; and every existing invariant — baseline feeds
  itself, prices are duals, monotonicity, `apply()` purity, `solve()`
  takes no time argument, the M10/M14/M20 tripwires — survives every
  milestone. A tripwire firing is a STOP-and-report, never a band to
  widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 7**: the visual redesign (deferred since M5, untouched on
  principle), floating storage (decimal-milestone territory if a
  backtest demands it), the per-buyer switchable stop-prices, the six
  recollection pipeline capacities, the uncapped overland lanes
  (fix-list item 9), and a myopic no-foresight comparison mode (named
  at Phase 5 scoping as a later phase if it earns its keep — a seasonal
  world with surprise is exactly where it would).
