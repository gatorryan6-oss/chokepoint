# Chokepoint — Claude Code Kickoff Prompt
### Phase 10: Rolling fear — a dread that renews

> **Five decisions, made when this phase was scoped (2026-08-29), all
> easy to change before the build starts.** The human chose rolling
> fear from a four-option hand (over duration surprise, national
> stockpiles, and data hardening round 3) and confirmed both structural
> recommendations: the rolling one-branch-hedge mechanism, and the
> winter-hold implied-hazard backtest. If any decision is wrong, say so
> and this section gets edited — nothing below survives it unchanged.
>
> 1. **The mechanism is ROLLING ONE-BRANCH HEDGES, stitched.** Each
>    month `t` the world solves ONE hedged LP on the remaining horizon
>    — "the feared event begins soon, at hazard `h` / it stays quiet"
>    — commits ONLY month `t`, rolls forward one month, and fears
>    again. The renewal of fear comes from the ROLL, not from inside
>    any single LP: each roll's quiet branch believes "quiet forever,"
>    which is wrong in exactly the way Phase 7's "believe the baseline"
>    was wrong, and is stated the same way — an honest, labelled
>    approximation, never hidden. When the event truly arrives, the
>    world learns EVERYTHING at once (Phase 7's surprise semantics:
>    shock, duration, authorisation together) and re-plans from the
>    seam with foresight. Deliberately NOT: a full scenario tree
>    (exponential blowup; ~2^12 leaves for monthly branching — v1's
>    questions don't need consistent beliefs at every stage, they need
>    a fear that survives a quiet month); a hand-written holding rule
>    ("keep X months of cover" — the invented policy rule this project
>    has refused twice, at M23 and at Phase 7; the hold must EMERGE);
>    risk aversion (expectation only, still — the Phase 8 reasoning
>    stands); re-fearing AFTER the contemplated event resolves or a
>    second contemplated event (one feared event per question, the M40
>    rule — rolling PAST the event is deferred, stated).
> 2. **The hazard is an INPUT of the question, and the backtest
>    MEASURES the one the world reveals.** `h` is the per-month
>    probability that the feared event begins next month given it has
>    not yet — constant across rolls in v1, a parameter like
>    `probability` and `announced`, stated on every output, NEVER
>    written into the dataset. The honesty engine is the IMPLIED-HAZARD
>    extraction: M40's one-shot fear could price the tanks at the
>    branch month but the hold DUMPS the moment the branch resolves
>    quiet ([0,0,0,0] — the recorded rolling-fear gap), while reality
>    holds 4.7–4.9 Mt through January–March. Find the constant monthly
>    hazard at which the ROLLED quiet-year baseline holds the world's
>    winter LNG stock at the observed level — scored on LEVEL and
>    SHAPE (a sustained hold through the reading months, not a spike).
>    The first-order arithmetic is stated in advance so the extraction
>    has a prediction to beat: the per-roll indifference hazard is one
>    month's cryo rent over the switchable tranche value,
>    (207.06/12)/303.01 ≈ 0.057, against M40's two-month 0.114 — the
>    probe pins the toy version of this before the engine is touched.
> 3. **It lives beside the other two knowledge modes, and nothing
>    standing moves.** `shock.solve_rolling(...)` in engine/shock.py;
>    `solve()` keeps its one argument (test verbatim);
>    `solve_surprise` and `solve_hedged` untouched; `VALID_OPS` stays
>    8 (the feared event is an ORDINARY scenario; fear is a parameter
>    of the question). The reductions are the phase's spine: h=0 must
>    reproduce the baseline BIT-EXACT (M35's no-op time-consistency
>    composed T times), and the roll in which the event actually
>    arrives must hand off to exactly the Phase 7 stitch (same seam
>    state, same re-plan). One KNOWN LANDMINE, named now: M39's
>    `branch_month >= 3` limit exists because a one-period head severs
>    the stock link (the M23 no-store-columns rule), and rolling wants
>    exactly a one-period head — commit one month, branch at the next.
>    The probe must settle this FIRST. The recommended reading: the
>    M23 rule is about one-period WORLDS (where storage cannot change
>    the answer); a one-period HEAD of a hedge has a seam where
>    storage is the whole point, so the head's closing stock becomes a
>    seam variable even at T_head=1. If the probe shows that reading
>    wrong, the fallback is a two-month-out fear (branch at t+2,
>    commit month t) — semantics stated, decided at M46, and if the
>    choice is ambiguous, STOP for the human.
> 4. **The target is the recorded divergence's SHAPE, and success is
>    stated in advance.** The world-total LNG stock path is the
>    target, NOT japan's tanks — M40 proved identifiably that the
>    collective planner parks precaution wherever tanks are cheapest
>    and no p can close what p=1 leaves open; that failure is OWNED,
>    not retried (national stockpiles remain on the deferred list).
>    Success: the rolled baseline holds winter LNG stock at a stated
>    implied hazard, THROUGH the reading months rather than at one of
>    them; the h → holdings-path curve is stored queryably with its
>    steepness; the rolled insurance accounting prices what renewing
>    fear costs in a quiet year and what it buys when the event comes;
>    the fear becomes visible in the PRICES — the M23 carry identity
>    fails by exactly the fear term where stock is held for dread, so
>    the identity's violation IS the measured winter risk premium;
>    and the M32/M40 divergence is re-scored with the implied h on its
>    face. What this phase does NOT claim: that the implied h is a
>    hazard rate about the world — it is model- and event-conditional,
>    the same epistemic object as M40's implied p, and every output
>    says so.
> 5. **The console gets the minimal control, M49 — and its solve cost
>    is measured before it is promised.** A rolled year is ~T hedge
>    solves of shrinking size; M39 measured one full hedge at 2.2 s,
>    so a rolled year is plausibly 10–25 s — fine for a backtest tool,
>    marginal for a POST. The M46 probe measures it at real
>    dimensions; if a rolled year clears a stated budget (~30 s), the
>    console ships the mode live through the still-stateless pipe with
>    the wait stated on screen; if not, the console ships the stored
>    h → holdings curve plus a single chosen-h rolled view, and says
>    why. No restyle — the plate is the design authority (DESIGN.md);
>    new controls join the marginalia in its grammar.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M47.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 10 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 9's state — M42 through
M45 committed, the full suite green, `verify.py` PASS — and lead with
anything logged as an open bug. As of this writing there are none; the
standing awareness items are the kink degeneracy (inherent, pinned,
`verify_prices` the referee), the headless-capture floor (~500px, an
M45 tooling caveat), and the rolling-fear gap itself (M40's deferral,
this phase's subject).

**The probe-first rule applies with full force.** Rolling is a LOOP of
stitches over hedges — three pieces of proven machinery composed in a
new way — and composition is exactly where a plausible-but-wrong build
passes a glance: seam state carried T times instead of once
(`year_opening` semantics per roll), the one-period-head question, what
the committed months' duals MEAN when every month came from a different
believed future. No engine code before the probe's identities hold on
toys.

## 1 — What we're building (and why)

Phase 8 gave the world fear, and M40 measured its shape: a one-shot
fear prices the tanks — and then the branch resolves quiet and the
model dumps every precautionary tonne, where reality rolls its fear
forward month after month and holds 4.7–4.9 Mt through the winter. The
deferral was recorded in as many words: "the observed MARCH level needs
next month's fear." This phase builds the renewal: a world that
re-decides every month under a hazard that does not go away holds stock
CONTINUOUSLY, because the fear that justified the hold last month is
still there this month. The amount it holds, and the months it holds it
through, become a measurement: the implied monthly hazard behind
reality's observed winter stock path. Success is specific: the h=0
reduction is bit-exact; the event-arrival roll hands off to the Phase 7
stitch exactly; the per-roll indifference hazard lands where the
arithmetic says; the implied h is extracted with its curve and band,
scored on the hold's level AND shape; and the rolled insurance
accounting prices the renewal. Priorities unchanged: correct LP >
honest data > structured products > map UI.

## 2 — Locked-in design decisions

- **The call.** `shock.solve_rolling(world, feared, hazard,
  truth=None, announced=None)` (final names at M47, pinned by test
  then): `feared` an ORDINARY scenario dict (the event the world
  dreads), `hazard` the constant per-month onset probability in
  [0, 1], `truth` what actually happens — `None` for the quiet year
  (the backtest's object) or a scenario — and `announced` the month
  the world LEARNS the truth, reusing Phase 7's vocabulary because it
  IS Phase 7's parameter: onset and learning are separate things
  (M26's pre-build lives in the gap between them), and `announced`
  defaults to the truth scenario's first shocked month. `hazard`
  outside [0, 1] is refused in plain English. h=0 is allowed and IS
  the reduction.
- **The roll.** At month `t` (from 1): build the remaining world
  `t..T` (the M35 `_remaining_world` machinery — T'/T rate scaling,
  sliced profiles, re-based period state and authorisations,
  compounding-exact loss rates, `year_opening` carrying the YEAR's
  bounds), solve ONE hedged LP with two branches — quiet at `1-h`,
  and at `h` the feared event re-based to begin at the branch month,
  the branch seeing the WHOLE event conditional on onset (duration
  and authorisation together — the Phase 8 branch semantics) —
  commit month `t`, carry the seam state, roll. The feared event
  slides with the roll (the world always fears it beginning SOON);
  where its window would cross the horizon it truncates at T, stated
  (fear beyond the horizon is invisible to a T-period programme — an
  honest v1 limit, recorded).
- **The one-period head, settled by the probe.** The recommended
  formulation makes the head's closing stock a seam VARIABLE at
  T_head=1 (the M23 no-store-columns rule read as being about worlds,
  not hedge blocks); the fallback is branch-at-t+2. M46 measures both
  against hand-built LPs; whichever survives, the M39
  `branch_month >= 3` limit on `solve_hedged`'s PUBLIC api stands
  unchanged — rolling reaches the formulation through its own path,
  and public behaviour never loosens as a side effect.
- **Truth arrival is the Phase 7 stitch, verbatim in semantics.**
  With `truth=S` learned at month `a`, rolls 1..a-1 fear and commit;
  at `a` the world learns shock + duration + authorisation together
  and re-plans the remaining horizon with foresight (one ordinary
  solve on the shocked remaining world, seam state carried). The
  identity to pin: `solve_rolling(world, feared, h=0, truth=S,
  announced=a)` equals `solve_surprise(world, S, announced=a)`
  BIT-EXACT for EVERY a — a fearless roll IS the surprise, parameter
  for parameter. After the event is learned there is
  no further fear in v1 (one feared event per question); rolling past
  the event is deferred, stated.
- **The Solution is stitched, and detail is added, never
  substituted.** The locked shapes carry the REALIZED path (what the
  rolled world actually did, month by month, summed/averaged by the
  M23 conversion rule); `Solution.hazard`, `Solution.feared` (the
  event's description) and per-roll detail ride beside them — each
  roll's committed month, its believed hedge's headline numbers, and
  the seam stock path. The committed months' prices are the duals of
  the roll that committed them, MARKED as rolled beliefs (the M35
  `pre_announcement` precedent): each month's price answers "what did
  a tonne cost the world that committed this month," and the probe
  measures what perturbation that dual actually answers before the
  label is written — measured and labelled, never invented.
- **The reductions and theorems, all test-armed.** (i) h=0,
  truth=None ≡ `solve(world)` BIT-EXACT (time-consistency composed T
  times). (ii) h=0, truth=S learned at a ≡ `solve_surprise(world, S,
  announced=a)` BIT-EXACT for every a. (iii) At any h the rolled bill
  >= the foresight bill for the same truth — a genuine feasibility
  theorem (the rolled committed plan is feasible for the
  full-information LP), test-armed. The quiet-year bill being
  MONOTONE in h is expected but is NOT a theorem (each roll at a
  higher h optimises a different objective, and the realized
  quiet-year cost is not that objective, so no feasibility argument
  delivers it) — it is MEASURED, on the probe's toy and on the
  extraction curve, and a violation is a STOP-and-report finding,
  never a test band to widen. (iv) The per-roll indifference: on a toy, held stock appears
  where h × avoided-loss crosses ONE month's carry — the rolling twin
  of M38's staircase, and the signature that distinguishes renewal
  from one-shot fear. (v) THE HOLD PERSISTS: on a toy with a
  multi-month feared season, the one-shot hedge's stock path dumps
  after its branch month while the rolled path HOLDS through the
  season — the phase's reason to exist, measured on the probe's toy
  before it is claimed on the world. The comparison rule is DEFINED
  by the probe and stated on its face (matched per-month fear, with
  the one-shot's cumulative onset probability quoted beside it),
  because "the same fear" is not a given across the two mechanisms
  and an undefined comparison could be gamed either way.
- **The extraction is a bisection over rolled quiet years.** Target:
  the world-total LNG stock path scored against the JAPAN-OBSERVED
  JODI series at its reading months (the
  `snapshots/seasons_scorecard.json` side) — M40's retarget,
  inherited WITH ITS CONCESSION ON THE SCORECARD'S FACE: the observed
  quantity is Japan's (no sourced world-total series exists), the
  location is conceded because the collective planner parks
  precaution wherever tanks are cheapest, and japan-targeting is
  owned as failed, not retried.
  Feared event: the frozen Hormuz instrument's vocabulary, re-based
  per roll, severity and ops untouched where reusable. Output: the
  implied h with the h → holdings-path curve stored queryably (level
  at each reading month AND a shape verdict — held vs dumped), its
  steepness quoted (a bisection number is only as honest as its
  neighbourhood), and a sensitivity band: cryo carry ±20% (M40 moved
  near one-for-one — the rolled twin should too, and the arithmetic
  says by how much), feared severity ±20%, feared window ±1 month
  (M40 measured ZERO sensitivity — the seam prices the onset; does
  rolling agree?). Labelled IMPLIED throughout; never in the dataset.
- **Solve cost is measured, then promised.** A rolled year is ~T
  hedge solves of shrinking horizon (M39: one full hedge 2.2 s). The
  probe measures the rolled year at real dimensions; the bisection
  budget (~10–15 rolled years) is sized from that number; the 3.0 s
  bar applies to `solve()` and is NOT moved. The console decision
  (live mode vs stored-curve view) is made at M49 FROM the M46
  measurement, per header decision 5.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) — one HiGHS call per hedge, ~T of them per rolled
year; Flask on dedicated port 5087, server-rendered SVG, fully
offline; pytest for invariants; no new dependencies. Rolling composes
`_remaining_world`, the hedged block builder and the M3.5 tie-break —
new loop, no new solver machinery.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine, with
a `BUILDLOG.md` entry appended and a commit made.

- **M46 — The probe: the roll on trial, BEFORE the engine.**
  Hand-built rolling on the M34/M38 toys (imported, so every
  cross-check is apples to apples). FIRST: the one-period-head
  question — both formulations built by hand, measured, one chosen
  (STOP for the human if ambiguous). Then measure: the h=0 ≡
  foresight collapse (bit-exact); the h=0-with-truth ≡ surprise
  collapse; the per-roll indifference threshold against the
  arithmetic h* = monthly-carry/avoided-loss; THE HOLD-PERSISTENCE
  signature (rolled path holds through the feared season where the
  one-shot path dumps — the phase's own fingerprint, on the toy);
  the quiet-year bill's response to h (expected monotone — MEASURED,
  not assumed; see §2); what the committed
  months' duals answer, by perturb-and-resolve, in determinate
  regimes (the M29/M34 vertex discipline — kinks are exhibits, not
  tests); the truth-arrival handoff against the M34 stitch; sizing at
  real dimensions (a full rolled year in milliseconds, and the
  bisection budget it implies).
  ✅ *Checkpoint: probe script in `tools/m46_probe.py`, findings in
  `BUILDLOG.md` and `DATA_NOTES.md`; any identity that fails stops
  the phase for discussion before M47.*
- **M47 — The mechanism.** `solve_rolling` in engine/shock.py: the
  roll loop over the hedged builder with the probe's chosen head
  formulation, seam state carried per roll, truth arrival handing off
  to the stitch; a stitched Solution (realized path in the locked
  shapes; hazard, feared, per-roll detail and the seam stock path
  beside them; rolled-belief price marking per the probe's finding);
  plain-English rejections (hazard outside [0,1], a feared scenario
  that rewrites the past, truth onset or `announced` outside 1..T —
  and `announced` inherits whatever relation to the truth's shocked
  months `solve_surprise` already enforces, by delegation, never a
  second implementation); CLI
  `python -m engine.shock <truth?> --feared scenario.json --hazard H`.
  Invariants land in the same commit: both bit-exact reductions, the
  feasibility theorem on a shipped scenario, the
  hold-persistence signature on the probe's toy through the new API,
  signature pins for all three knowledge-mode functions, `VALID_OPS`
  still 8.
  ✅ *Checkpoint: full suite green; the probe's toy table reproduced
  through the new API to the digit.*
- **M48 — The backtest: the implied hazard.** The instrument
  (`tools/m48_rolling.py`, scorecard
  `snapshots/rolling_scorecard.json`): (a) the extraction — the
  bisection over rolled quiet years, the h → holdings-path curve, the
  implied h with steepness and the sensitivity band (carry ±20%,
  severity ±20%, window ±1); (b) the M32/M40 divergence RE-SCORED:
  does the rolled baseline at the implied h hold the world's LNG
  through ALL the winter reading months, level and shape, where M40's
  one-shot fear dumped? — that is the claim, measured, with the
  arithmetic prediction (≈0.057 vs M40's 0.114) checked against what
  comes out; (c) the ROLLED INSURANCE ACCOUNTING: what renewing the
  fear all year costs in the quiet year (the premium path, roll by
  roll) and what it buys when the truth arrives (the 2026 event under
  rolling fear at the implied h, as a CROSS-CHECK against the
  foresight/surprise/hedged cells — not the headline); (d) THE FEAR
  IN THE PRICES: where the rolled baseline holds stock for dread,
  M23's carry identity (`price(t+1) = (price(t) + carry)/retain`
  while a store sits strictly interior) must FAIL by exactly the fear
  term — so the identity's measured violation IS the winter risk
  premium, the convenience-yield analogue, read off the monthly LNG
  duals the solves already compute (no new solves; the riskless
  baseline's curve printed beside it); (e) what
  rolling does NOT fix, stated: the implied h is model- and
  event-conditional; the quiet branch still believes quiet-forever
  inside each roll; one feared event per question; no fear past the
  horizon. Direction test pinning the earned parts.
  ✅ *Checkpoint: scorecard + curve committed; direction test green;
  the implied hazard quotable in one sentence with its band.*
- **M49 — The console: the rolling fear on screen.** The third
  knowledge mode in the existing marginalia grammar ("the world's
  fear renews: hazard H, dreading <scenario>"), POSTed through
  `/api/shock` (stateless as ever) IF the M46 cost measurement
  cleared the budget — otherwise the stored-curve view with a single
  chosen-h rolled world, and the page says which it got and why; a
  ROLLED badge following the SERVER's answer (the M37/M41 rule: one
  source of truth, the solve that ran); the three knowledge modes
  refuse to combine in plain English; the explainer amended in
  `engine/solve.py` (the M15 rule). No restyle; the plate's grammar
  (DESIGN.md) governs; the alarm ink still prints only in shocked
  states — a rolled QUIET year is not a shocked state, and its held
  stock prints in the plate's own inks.
  ✅ *Checkpoint: driven in the live browser — the rolled mode's
  numbers match the CLI to the digit, the badge follows the server,
  zero console errors; `verify.py --restart` passes; full suite
  passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 11.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M46 probe table (both
  head formulations, the chosen one and why), the M48 scorecard with
  the h-curve and its band, the rolled insurance accounting, the
  fear-premium reading (the carry-identity gap, month by month,
  beside the riskless curve), and —
  the M8 treatment — what this model of renewing fear does NOT
  represent: risk aversion (expectation only), quiet branches that
  themselves fear (the roll renews, the LP inside a roll does not),
  multiple or repeated feared events, fear across the horizon
  boundary, national planners (owned at M40, still deferred), and any
  claim that the implied h is a hazard rate about the world.
- **The rolled Solution is a data product** with the locked shapes:
  realized-path aggregates in the standard records, per-roll detail
  and the seam stock path beside them, `hazard` and `feared` on the
  record, rolled-belief prices marked. The h → holdings-path curve is
  stored queryably, because a number extracted by bisection is only
  as honest as the curve it came off.
- **New invariants to encode**: both bit-exact reductions (h=0 quiet
  ≡ solve; h=0 with truth ≡ solve_surprise); hazard validation; the
  feared-scenario and truth-onset rejections; rolled >= foresight
  feasibility (monotonicity in h is MEASURED, not pinned — §2); the
  hold-persistence signature on the probe's toy; signature pins for
  `solve`, `solve_surprise`, `solve_hedged`, `solve_rolling`;
  `VALID_OPS` still 8; every existing invariant survives every
  milestone. A tripwire firing is a STOP-and-report, never a band to
  widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 11**: risk aversion, duration surprise and discovery lags,
  NATIONAL STOCKPILES (M40's owned failure, a named candidate this
  scoping passed over), floating storage, the per-buyer stop-prices,
  the six recollection pipeline capacities, the uncapped overland
  lanes, and rolling PAST the contemplated event (this phase's own
  stated limit — the first entry the phase itself adds to the list).
