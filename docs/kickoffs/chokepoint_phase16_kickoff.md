# Chokepoint — Claude Code Kickoff Prompt
### Phase 16: Risk aversion and the objective — what a frightened planner minimises, and whether it changes anything a riskless one would not

> **Nine decisions, made when this phase was scoped (2026-10-26), all
> easy to change before the build starts.** The human chose this phase
> from a five-option hand — over data hardening round 5, dreading two
> things at once, floating storage, and the small probes — with one
> letter: "b", and answered the three scoping questions with "write
> it", so every structural call below is the builder's recommendation,
> stated as such. If a decision is wrong, say so and this section gets
> edited — nothing below survives it unchanged.
>
> 1. **THE OBJECTIVE IS CONDITIONAL VALUE AT RISK, as a PARAMETER OF
>    THE QUESTION.** Today's hedge (`shock.solve_hedged`, M38) minimises
>    the probability-weighted bill over S contemplated futures. This
>    phase lets it minimise `(1 − λ) × E[bill] + λ × CVaR_α[bill]` —
>    the expected bill blended with the expected bill in the worst
>    (1 − α) tail of futures — through Rockafellar–Uryasev's linear
>    form: ONE free column η (the tail's threshold) and ONE non-negative
>    column u_s per branch, with one row per branch `tail_cost_s − η ≤
>    u_s`, so CVaR_α = η + Σ_s p_s u_s / (1 − α). It stays ONE HiGHS
>    call; `solve()` keeps its one argument; `VALID_OPS` stays 8 — risk
>    aversion is a parameter of the question exactly as the announcement
>    (M34), the fear (M38) and the belief (M66) are. Chosen over minimax
>    (which discards the probabilities, so the implied-fear instrument
>    has nothing to extract — but it IS the λ = 1, α → 1 corner of this
>    form, and the probe measures that corner) and over a mean-plus-
>    worst-excess penalty (CVaR with two branches anyway).
> 2. **A THEOREM, STATED BEFORE IT IS MEASURED, AND IT IS THE PHASE'S
>    FIRST FINDING: with TWO branches, risk aversion is a relabelling of
>    the fear.** The CVaR of a two-point distribution is a convex
>    combination of its two outcomes, so `(1 − λ) E + λ CVaR_α` is a
>    convex combination too — a risk-neutral hedge at a DIFFERENT
>    probability. For α ≥ 1 − p the tail is exactly the event and the
>    equivalence is closed-form: **`p′ = p + λ(1 − p)`**; for α < 1 − p
>    the tail straddles both branches and p′ is a different affine
>    function of p and λ, still a single number. The shared head block
>    is common to every branch, so CVaR over total realised cost equals
>    the head's cost plus CVaR over the tails — nothing in the head
>    changes. The consequence is the honest one: **M40's implied fear
>    (0.15171 today) has always been an implied RISK-ADJUSTED
>    probability, never a hazard rate** — its honesty clause said so in
>    words ("an implied volatility"); M72 gives it the theorem, and
>    M74's scorecard says it in the row where the number lives. One
>    observed stock level cannot identify p and λ separately; a curve of
>    (p, λ) pairs holds the same stock, and that curve is a data product
>    (decision 4), not an embarrassment.
> 3. **RISK AVERSION HAS DISTINCT CONTENT ONLY WITH THREE OR MORE
>    BRANCHES, so the backtest's question is the sourced 2026 event
>    DREADED AT THREE DURATIONS.** Branches: quiet; the strait shut
>    months 3–5; months 3–6 (the truth, M26/M67); months 3–7 — the
>    believed-end windows M66 already builds for the duration surprise,
>    so the scenarios exist, the like-with-like rules exist (M67), and
>    the event stays ONE sourced event. Chosen over two different events
>    (option c of the hand — Hormuz plus a second shock), which this
>    phase does NOT build: a second event brings a second announcement
>    calendar, a second like-with-like rule and a console question of
>    its own, and would mix two findings. The three-duration set is
>    where a CVaR planner can do something a reweighted two-branch one
>    cannot: insure against the LONG tail specifically — pre-build for
>    month 7 at the expense of the expected bill. Branch probabilities
>    for the backtest: the event mass p split EQUALLY across the three
>    durations (a choice, stated on every output; sensitivity at M74
>    moves the split toward the long and the short end). The announcement
>    is the branch month (3), as in M40.
> 4. **THE EXTRACTION MAPS THE IDENTIFICATION CURVE and quotes two rows
>    on it.** Target unchanged from M40/M58.6: the WORLD's LNG seam
>    stock at end-February against JODI's japan reading (4.803 Mt), the
>    location conceded for the reason M60/M61 measured. M74 bisects λ
>    at a ladder of event masses p (including today's 0.15171) and p at
>    a ladder of λ (including 0.5 and the minimax corner), writes the
>    curve, and quotes: **λ at p = 0.15171** ("how much a planner who
>    already fears 15% must hate the worst case to hold what japan
>    held") and **p at λ = 0.5**. Both are model- and event-conditional
>    and the honesty clause rides on every output. Chosen over fixing p
>    at 0.15171 and extracting λ alone, which would quietly promote M40's
>    reading to a fact.
> 5. **THE ADDRESS IS PREDICTED NOT TO MOVE, test-armed, and national
>    ownership stays M62's floors instrument.** M60 measured that the
>    location of the world's precaution is a TIE (pinning japan costs
>    0.0e+00), M62 that fear buys the quantity and never the address.
>    Prediction, committed before M72's first number: risk aversion
>    RAISES the seam quantity at fixed p and changes the by-node table
>    only through the tie-break — japan's own tanks still 0.0 at the
>    seam. If japan's tanks fill under CVaR, that is the phase's
>    headline and a STOP, because it would mean the objective (not a
>    constraint) can put stock where it is owned, and M61's retirement
>    is on trial. `verify_locations` REFUSES hedged solutions (M62), so
>    the prediction is read off the by-node table and, where a pin is
>    needed, by M62's all-year floor with the carry decomposed — the
>    documented workaround, not a new instrument. An "each nation draws
>    only its own tanks" constraint is Phase 17's question if the
>    prediction holds, and nothing here builds toward it.
> 6. **THE DUALS UNDER CVaR ARE PROBED BEFORE THEY ARE SHIPPED.** M38
>    divides each tail's duals by its probability so a branch's
>    conditional prices obey M17's identity per branch. Under CVaR the
>    multiplier on branch s's cost is its EFFECTIVE weight `w_s = (1 −
>    λ) p_s + λ μ_s`, where μ_s is HiGHS's own dual on that branch's
>    CVaR row (μ_s ∈ [0, p_s/(1 − α)], Σ μ_s = 1) — a branch in the tail
>    carries more than its probability, a branch outside it exactly
>    `(1 − λ) p_s`. The prediction: `price_s = dual_s / w_s` reproduces
>    perturb-and-resolve per branch in every determinate regime, and
>    reduces to M38's `dual_s / p_s` at λ = 0. `effective_weight`,
>    `cvar`, `eta` and `in_tail` ride on `Solution.branches` beside the
>    realised costs; the locked shapes keep carrying EXPECTED values
>    (stated everywhere, as M38 does). A degenerate tail (a branch whose
>    cost sits exactly at η) is a kink of the old kind — μ_s is a range —
>    and `verify_prices` stays the referee; the probe catalogues it.
> 7. **THREE REDUCTIONS AND THREE THEOREMS, ALL TEST-ARMED.**
>    Reductions: `risk=None` or λ = 0 DELEGATES to today's
>    `solve_hedged` literally (bit-exact, the S = 1 precedent) — the CVaR
>    columns are never emitted at λ = 0, because a free η with no cost
>    would hand the tie-break an unbounded second LP; λ = 1 with α → 1
>    is minimax (toy: equals min over plans of the worst branch's cost);
>    two branches at any (λ, α) equal the plain hedge at p′ (decision 2)
>    with ZERO snapshot differences. Theorems: E[risk-averse plan] ≥
>    E[risk-neutral plan] (the risk-neutral plan is feasible for the
>    risk-averse programme and optimal for E) and CVaR[risk-averse] ≤
>    CVaR[risk-neutral], both monotone in λ; the fearless plan is
>    feasible for every risk-averse programme, so an insurance table's
>    break-even still sits below the implied p at every λ; and the
>    quantity bought by λ at fixed p erases unmet in the tail branch
>    tonne for tonne (M26's identity, on the risk axis — PREDICTED, and
>    the first identity this project has stated for a tail rather than
>    an expectation, so its failure is a finding).
> 8. **LIKE-WITH-LIKE GAINS A RISK AXIS.** A risk-averse figure is
>    compared ONLY against the risk-neutral hedge of the SAME branch
>    set, same branch month, same probabilities — never against M40's
>    two-branch hedge, which is a different question (decision 2 says
>    exactly how different: a relabelling). The three-duration
>    risk-neutral hedge is therefore M74's FIRST row, measured before any
>    λ, and every λ row is a delta from it. The surprise and belief
>    modes do not compose with a risk weight (a frightened world that is
>    also certain of the duration is a contradiction the console refuses
>    in plain English, as it refuses fear-plus-belief since M68).
> 9. **PINS MOVE WITH REASONING IN PLACE, AND THREE TRIPWIRES ARE
>    STOP-AND-REPORT.** The M61 location guard (pinning japan under
>    FORESIGHT costs exactly 0.0 — untouched by this phase, and it must
>    stay so); M67's like-with-like duration tripwire (opposite signs,
>    > 500 apart — the three-duration branch set reuses those scenarios,
>    so a change here is a change there); and decision 5's address
>    prediction. The fear scorecard's implied p is NOT re-extracted
>    (nothing about the two-branch question changes — decision 2 says
>    why) and its number does not move; what changes is one sentence of
>    its honesty clause, written by the generator.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M72.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 16 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 15's state — M69
through M71 committed (`1717c5d`), the full suite green (349 passed, 5
skipped), `verify.py --restart` PASS — and lead with anything logged as
an open bug. As of this writing there are none; the standing awareness
items are the kink degeneracy (inherent, pinned, `verify_prices` the
referee), the headless-capture floor (~500px, M45), M24's
`freight_before` in the view model (not on screen; logged at M68,
untouched), the M68 offer of the regret on screen (deferred, not
struck), the `verify.py` startup margin (seen three times in Phase 15
under a shared CPU; the M68.6 fix still offered), and the study queue
at 42 against its ~35 cap with seven prunes proposed and unanswered.

**Four operational rules this phase inherits, all measured, none
optional.** Run everything under `.venv\Scripts\python.exe` — bare
`python` on this machine is the system interpreter with scipy 1.18.0,
not the venv's 1.18.1. Launch the full suite DETACHED with a completion
marker (8 to 14 minutes on an idle machine, far longer on a shared one),
never edit the tree under it, and run `verify.py` AFTER it. The M62.5
rule, both halves: a figure that was measured belongs to the artifact
that measured it, every consumer reads it from there, and something has
to check that the artifact still means what it says — so the M74
scorecard reads the fear scorecard's implied p rather than restating
it, and its direction test checks the scorecard against a live solve.
And the M70.5 rule: regenerate in dependency order (`m40_fear` before
`m62_ownership` and `m60_probe`; `m60_probe` before `m61_locations`;
the new `m74_risk` after `m40_fear`, whose implied p it reads).

**THE PROBE-FIRST RULE APPLIES IN ITS FORMULATION FORM, and this phase
is the most formulation-heavy since Phase 8.** The project has touched
the objective exactly once since M2 — M38's probability scaling — and
probed it before building (tools/m38_probe.py). CVaR touches the
objective, adds columns AFTER every existing block (so the tie-break's
squared-index weights over the old columns are unchanged — the M17
layout rule, applied deliberately), and changes what a branch's duals
mean. Every one of those is probed on a toy AND on the real
three-duration question at M72, with expectations committed before the
first number, and nothing is built until the human has read the probe.
The project's own precedents for what a probe finds: M29 (neither
boundary rule can be universal), M34 (year_opening across the seam), M38
(the seam must be a variable), M65 (repeated discovery buys nothing). The
expected surprise here is decision 2 — that the two-branch case has no
content — and the probe's job is to make that exact.

## 1 — What we're building (and why)

Three phases have ended at the same wall. M40 found that no disruption
probability makes the model hold what japan held; M48 found the same on
the rolling axis; M62 explained why — fear buys the quantity and never
the address, and nothing in a riskless model pays the cryogenic rent —
and wrote down that holding stock where it is owned needs either a
constraint or a different objective. Every one of those instruments
minimises an EXPECTED bill. Real planners do not: a strategic reserve is
bought against the tail, not the mean, and the implied fear this project
publishes has always carried an honesty clause saying it is "an implied
volatility, not a hazard rate" without saying what that meant. This
phase gives the planner a risk preference — the expected bill blended
with the expected bill in the worst tail of futures, in the one form that
stays a single linear programme — and asks three honest questions of it.
Does it change anything with the two futures the project has always
contemplated? (Decision 2 predicts: no, it relabels the fear, and the
probe will say so to the digit.) Where it does have content — a sourced
event dreaded at three durations — how much more does a frightened
planner hold, at what cost to the expected bill, and does the extra
stock go where it is owned? (Decision 5 predicts: more, dearer, and no.)
And what curve of (fear, risk aversion) pairs holds what japan held —
since one stock level was never going to identify both? Success is
specific: the two-branch equivalence proved bit-exact; the mechanism
shipped as a parameter of the question with every reduction and theorem
test-armed; the dual identity re-derived under effective weights and
checked against perturb-and-resolve; the three-duration backtest and its
identification curve committed with a direction test; the address
prediction measured; the console able to ask the question; every
existing pin untouched except one sentence of the fear scorecard's
honesty clause. Priorities unchanged: correct LP > honest data >
structured products > map UI.

## 2 — Locked-in design decisions

- **The CVaR form (decision 1), as code.** `solve_hedged(world,
  branches, branch_month, risk=None)`; `risk = {"measure": "cvar",
  "alpha": a, "weight": l}` with `0 < a < 1` and `0 <= l <= 1`, rejected
  otherwise in plain English (no renormalising, no clamping — the M38
  precedent for probabilities). The joint LP gains, AFTER the last block
  column, one free column η and one non-negative column u_s per branch;
  one inequality row per branch `c_s·x_s − u_s − η ≤ 0` where `c_s` is
  the tail's own (unscaled) objective; the objective becomes head cost
  + Σ_s (1 − l) p_s c_s·x_s + l (η + Σ_s p_s u_s / (1 − a)). The
  tie-break's squared-index weights extend over the new columns in
  order. `l = 0` or `risk=None` delegates before any of this runs
  (test-pinned, the `believed_end=None` precedent).
- **What the Solution carries (decision 6).** `Solution.risk` (the
  parameters as given, or None); on each `branches[s]`: `effective_weight`
  (w_s), `in_tail` (u_s > 0 or μ_s > 0 — stated which), `realized_cost`
  as today; `Solution.cvar` and `Solution.eta`; per-branch conditional
  Solutions in `branch_detail` with duals divided by w_s, never by p_s,
  when a risk weight is set. The locked shapes carry EXPECTED values,
  and every print/CLI/console surface says so (M38's rule). Detail
  added, never substituted.
- **The branch set for the backtest (decision 3).** Built by a helper
  in `tools/m74_risk.py` from `scenarios/hormuz_2026_timed.json` and
  M66's window rewriting — ends 5 / 6 / 7, each a full scenario (the
  throttle, the contest, the authorisation window moved with the end),
  probabilities `p/3` each and `1 − p` quiet; `branch_month` 3. The
  helper is instrumentation, not scenario vocabulary — no new scenario
  files, no new op.
- **Like-with-like (decision 8), as a test.** The M74 direction test
  asserts every λ row is reported as a delta from the SAME-SET
  risk-neutral row, and that the two-branch equivalence row (decision 2)
  reads zero against M40's hedge at p′ — proof that the comparison the
  honesty clause makes is the right one.
- **The address (decision 5), as a test.** `test_risk_aversion_buys_
  quantity_not_address`: at the implied λ on the three-duration question,
  japan's LNG seam stock < 0.05 Mt and the world's seam total ABOVE the
  risk-neutral total; the first clause failing is a STOP-and-report
  with M61's retirement named in the message.
- **Snapshots and pins move WITH REASONING IN PLACE** — the M31/M53
  pattern. No committed scorecard's NUMBER moves in this phase (nothing
  about the world or the two-branch question changes); the fear
  scorecard's honesty clause gains one sentence, written by
  `tools/m40_fear.py` so a re-run reproduces it, and the guard test that
  greps the markup is extended to the new console row.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) under `.venv` — the CVaR columns and rows go through
the same `_build` / `block_diag` / `linprog` / `_extract` path M39
refactored for exactly this kind of assembly; Flask on dedicated port
5087, server-rendered SVG, fully offline; pytest for invariants; no new
dependencies. Solve-time bar: a three-tail CVaR hedge on the real world
is roughly three M38 hedges in one matrix — the probe MEASURES it and
the spec's working bar is 30 s per solve (an extraction is ~15 solves
per point; a 10-point curve must fit in an hour, detached).

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and the FULL suite
(`python -m pytest tests/ -q`, detached — the Phase 14 kit deviation,
kept) pass on my machine, with a `BUILDLOG.md` entry appended and a
commit made.

- **M72 — The probe: what risk aversion does to a hedge, measured
  before anything is built.** `tools/m72_probe.py`,
  `snapshots/risk_probe.json`; expectations git-committed BEFORE the
  first run and scored by the probe from its own run (the M65 pattern).
  (a) THE TOY (the M38 toy, two branches, then a third): CVaR assembled
  by hand beside the shipped hedge; at every (λ, α) on a grid the
  two-branch plan equals the plain hedge at the predicted p′ to ZERO
  snapshot differences, and the closed form for p′ is checked in both
  regimes (α above and below the quiet mass); λ = 0 bit-exact; the
  minimax corner equals the hand-computed worst-branch optimum. (b) THE
  DUALS: `price_s = dual_s / w_s` against perturb-and-resolve per branch,
  in the tail and out of it, with the degenerate at-threshold case
  reproduced and catalogued. (c) THE REAL QUESTION: the three-duration
  branch set on the real world at the event mass 0.15171 — risk-neutral
  first, then a λ ladder (0.1 … 1.0 at α = 0.9 and at the minimax
  corner): the seam quantity, the expected bill, the CVaR, each branch's
  realised cost and unmet, the by-node seam table (the address
  prediction read off it), the theorems checked (E rises, CVaR falls,
  both monotone; the tail identity's residual). (d) SOLVE TIME at the
  real dimensions, against the 30 s bar. (e) THE TWO-BRANCH ROW ON THE
  REAL WORLD: M40's shipped question under CVaR at (0.15171, λ, 0.9)
  against the plain hedge at p′ — zero differences expected, and this
  is the number the fear scorecard's new sentence will cite.
  ✅ *Checkpoint: the probe record and its scored expectations; the
  reduction and theorem table; the duals table; the three-duration
  ladder with the address prediction's verdict; the solve-time figure.
  **The phase STOPS here for the human's choice**: build the CVaR
  parameter as probed (decision 1), or re-scope — the two live
  alternatives being minimax only (if the ladder shows CVaR's α adds
  nothing a λ did not), and "stop at the theorem" (if the three-duration
  question also turns out to be a reweighting in disguise, which the
  probe can measure: a λ ladder that traces exactly the risk-neutral
  curve over p is that verdict). The stop also REPORTS, without asking:
  whether japan's tanks moved under any λ.*
- **M73 — The mechanism: `risk` on the hedge, as probed.** The
  `risk` parameter in `solve_hedged` per §2; `_build`/`_extract`
  extended only where the probe showed the seam (columns appended last;
  duals divided by effective weights; `in_tail` read from HiGHS's own
  row dual, never inferred from costs); `Solution.risk`, `cvar`, `eta`,
  `effective_weight`; the CLI `--risk-weight l --risk-alpha a` composing
  with `--contemplate` and refusing `--announced`/`--believed-end` in
  plain English; eight invariant tests (delegation at λ = 0; the
  two-branch equivalence bit-exact on the toy AND by snapshot on the real
  question; minimax corner; the two monotone theorems; the fearless
  feasibility corollary; the dual identity in three regimes;
  `VALID_OPS` still 8 and `solve()`'s one argument). Pre/post snapshot
  of the solver change on every existing path: ZERO differences — the
  M39/M66 standard.
  ✅ *Checkpoint: suite green; `python tools/m66_reduction.py`-style
  reduction proof for the new parameter committed; the CLI prints a
  three-duration risk-averse hedge with its CVaR and per-branch
  effective weights beside the realised costs, and says "expected
  value" wherever the locked shapes appear.*
- **M74 — The backtest: the identification curve, and what the tail
  buys.** `tools/m74_risk.py`, `snapshots/risk_scorecard.json`,
  expectations in the generator committed before the run (the M40/M62
  pattern). Rows: (a) THE RELABELLING — M40's two-branch question under
  CVaR at the implied p and a λ ladder, each row against the plain hedge
  at p′: zero to the digit, and the fear scorecard's honesty clause
  gains its sentence; (b) THE SAME-SET RISK-NEUTRAL ROW — the
  three-duration hedge at p = 0.15171, the denominator for everything
  below; (c) THE LADDER — λ at 0.1 … 1.0 (α = 0.9): seam quantity,
  expected bill, CVaR, per-branch unmet, the tail identity's residual,
  the by-node table; (d) THE IDENTIFICATION CURVE — λ bisected at a
  ladder of p (0.05 … 0.5, including 0.15171) and p bisected at a ladder
  of λ (0.25, 0.5, 0.75, the minimax corner) against the JODI target,
  written as a curve with the two quoted rows (decision 4); (e) THE
  INSURANCE TABLE at the quoted (p, λ): premium in quiet years, loss
  avoided in each loud branch, the CVaR bought, break-even against the
  tail; (f) THE ADDRESS — japan's seam at every row, the by-node table,
  the verdict on decision 5; (g) SENSITIVITY — LNG carry ±20%, the
  duration split moved to (0.5, 0.25, 0.25) and (0.25, 0.25, 0.5), α at
  0.8 and 0.95. `test_the_risk_scorecard_direction_holds` pins the
  earned parts (the relabelling zero; monotone theorems; the address
  verdict; the same-set denominator; the two quoted rows bracketed, not
  valued) and states what it does not pin.
  ✅ *Checkpoint: the scorecard committed with its expectations scored;
  the direction test proved to fire; the curve and the two quoted rows
  in `DATA_NOTES.md` with the honesty clause; the M62.5 check — the
  scorecard reads the fear file's implied p, never restates it.*
- **M75 — The console: the worst case on screen — PHASE 16 COMPLETE.**
  A console row beside "the world fears": **"and dreads the worst case:
  [not at all / at weight λ]"** (λ as a number input defaulting to the
  M74 quoted row, READ from the scorecard via `mapview`, never a
  literal — the M62.5 rule, guard test extended), with α fixed at the
  scorecard's 0.9 and said so on the slip; POSTs `risk` through
  `/api/shock`, which STAYS a pure stateless pipe; the HEDGED stamp
  gains a second line when a risk weight is set ("RISK-AVERSE — the
  worst 10% of futures weighted λ") within DESIGN.md's caption length;
  refuses the surprise and belief modes in plain English; the empty-list
  branch takes the stamp down (M68.5's rule and its test); the node
  panel's store rows and the price strip read the EXPECTED solution as
  today. Driven live: the three-duration question needs a branch set the
  console cannot author, so the console's risk row applies to the
  two-branch fear it already has — and the live drive proves decision 2
  on screen: the bill at (p, λ) equals the bill at p′ with λ = 0, to the
  digit, zero console errors. The three-duration question stays a CLI
  and scorecard instrument; a console branch-set editor is Phase 17's
  if it is anyone's.
  ✅ *Checkpoint: suite green; `verify.py --restart` PASS after the
  suite; the live drive's equality to the digit; `BUILDLOG.md`,
  `DATA_NOTES.md` and `CLAUDE.md` ("What M72–M75 added") appended;
  commit.*

**STOP at the end of this phase and wait for my confirmation before
Phase 17.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M72 probe memo (the
  equivalence theorem with its two regimes, the duals table, the
  three-duration ladder, the solve time, the address verdict), the M74
  backtest memo with the identification curve and the two quoted rows —
  plus, in the M8 treatment, what a risk weight does NOT represent: a
  measured preference of any planner, a hazard rate, or a national
  objective (the planner is still the world).
- **The probe and the scorecard are data products with stable
  shapes** (`snapshots/risk_probe.json`, `snapshots/risk_scorecard.json`),
  regenerable by one command each, the scorecard reading the fear
  scorecard's implied p from the file (never restated) and carrying its
  own `expectations` block scored from its own run.
- **New invariants to encode**: delegation at λ = 0 (bit-exact); the
  two-branch equivalence (toy exact; real question by snapshot);
  minimax corner; E monotone up and CVaR monotone down in λ; the
  fearless plan feasible for every risk-averse programme (break-even
  below the implied p at every λ); the dual identity under effective
  weights in three regimes; the tail identity (quantity bought erases
  tail unmet tonne for tonne) as a PREDICTION whose failure is a
  finding; the address prediction; `VALID_OPS` still 8; `solve()`'s one
  argument; the new console row reads the scorecard (markup grep
  extended); an emptied shock list takes the new stamp line down.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 17**: a second feared EVENT (option c of the hand — the
  three-duration set is one event); national ownership as a constraint
  ("draw only your own tanks" — Phase 17's question if decision 5's
  prediction holds); per-nation risk preferences (a game, not an LP);
  the rolling-fear mode under CVaR (M48's stitch would need the risk
  weight at every branch point — stated, not built); floating storage;
  revisions before a believed end and M65's belief-12 step; the
  fixed-total pooling premium; the regret on screen; M24's
  `freight_before`; the `verify.py` startup margin; data hardening
  round 5 (the M71 hunt list, led by the LNG switchable stop-price,
  which this phase's quantities also rest on — said on every output).
