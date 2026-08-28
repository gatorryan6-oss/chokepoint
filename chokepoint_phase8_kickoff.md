# Chokepoint — Claude Code Kickoff Prompt
### Phase 8: The fear — what the tail is worth

> **Five decisions, made when this phase was scoped (2026-08-27), all
> easy to change before the build starts.** The human said "go" on the
> deferred list's headline candidate — stochastic risk, the only thing
> that can make the winter tanks hold for fear; the shape below is the
> recommended way to build it. If any decision is wrong, say so and
> this section gets edited — nothing below survives it unchanged.
>
> 1. **The mechanism is a ONE-BRANCH-POINT stochastic LP, minimising
>    EXPECTED cost.** At a stated month `b`, reality picks one of S
>    futures (each a probability plus an ordinary scenario, or the null
>    scenario "nothing happens"); months before `b` are decided ONCE,
>    shared across every future (non-anticipativity); months from `b`
>    on get their own recourse per branch, stores linking the shared
>    months to each branch exactly as they link month to month today.
>    This is Phase 7's stitch INVERTED — the surprise commits believing
>    one future and then learns; the hedge commits knowing the
>    distribution and then reality chooses — and it is ONE LP, so the
>    duals still mean things. Deliberately NOT: risk aversion (CVaR and
>    friends — more knobs than the data can source; expectation alone
>    already buys precautionary storage, because a small probability of
>    shortage at tranche values dwarfs a carrying cost); multistage
>    trees (the LP explodes and v1's questions don't need them);
>    chance constraints (a reliability target is a policy claim no
>    source makes).
> 2. **Probabilities are INPUTS of the question — and the backtest
>    MEASURES the one the world reveals.** No source publishes P(the
>    strait closes), and this dataset will not pretend one does. A
>    hedge solve takes its branch list the way solve_surprise takes its
>    announcement month: as a parameter, stated on every output. The
>    honesty engine of the phase is the IMPLIED-FEAR backtest: the M32
>    divergence records that real Japan holds 4.7–4.9 Mt through
>    January–March while the riskless model holds zero — so find the
>    disruption probability at which the hedged model holds the
>    OBSERVED winter stock. That number is extracted, not sourced —
>    implied fear, the same epistemic object as implied volatility —
>    and it is reported with its event definition on its face, with a
>    sensitivity band, never as a fact about the world.
> 3. **It lives beside solve_surprise, and nothing standing moves.**
>    `shock.solve_hedged(world, branches, branch_month)` in
>    engine/shock.py; `solve()` keeps its one argument (test verbatim);
>    `VALID_OPS` stays 8 (a branch is a probability wrapped around an
>    ORDINARY scenario — the vocabulary already exists); the
>    single-branch reduction (S=1, p=1) must reproduce `solve(apply())`
>    BIT-EXACT, and zero-probability branches must change nothing.
>    Whether scenario FILES may carry a `risk` block is DEFERRED until
>    the backtest shows it earns one.
> 4. **The target is the recorded divergence, and success is stated in
>    advance.** M32 pinned the mechanism footprint (japan's tanks empty
>    by end-February at the sourced carry) precisely so it could not
>    change silently — this phase is the write-up that pin demanded.
>    Success: the hedged baseline holds winter stock at a stated,
>    implied fear level; the insurance table (hedged/unhedged ×
>    event/no-event, the 2×2 Phase 7's machinery completes) prices what
>    fear costs in the quiet years and what it buys in the loud one;
>    and the M32 divergence is re-scored with the implied p on its
>    face. What this phase does NOT claim: that the implied p is the
>    true hazard rate — it is what the observed stocks are CONSISTENT
>    with, under this model's costs, and the write-up says so.
> 5. **The console gets the minimal control, M41.** A "contemplated
>    risk" row in the existing style: a saved scenario, a probability,
>    a branch month — POSTed through the still-stateless pipe; a HEDGED
>    badge following the server's answer; the explainer amended (the
>    M15 rule). No restyle — the visual redesign stays deferred, ninth
>    phase running, and is hereby named the leading candidate for
>    Phase 9.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M39.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 8 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 7's state — M34 through
M37 committed, the full suite green, `verify.py` PASS — and lead with
anything logged as an open bug. As of this writing there are none; the
standing awareness items are the kink degeneracy (inherent, pinned,
`verify_prices` the referee) and the M32 winter divergence (this
phase's target, mechanism-pinned).

**The probe-first rule applies with full force, and this phase's LP is
the largest formulation change since M23.** The branched matrix — a
shared block feeding S recourse blocks through the stores — is exactly
where a plausible-but-wrong build would pass a glance: probability-
scaled duals, seam variables (not constants this time — the branch
opening is the shared closing, a COLUMN), and the year-end cycle bound
per branch. No engine code before the probe's identities hold on toys.

## 1 — What we're building (and why)

Every phase since M23 has confessed the same thing in its caveats: this
model has no risk, so it cannot explain why anyone holds stock —
Phase 5 said it outright, Phase 6 measured the consequence (the winter
tanks dump where reality holds), Phase 7 priced knowledge after the
fact but could not price fear before it. This phase builds the fear:
a world that plans against a distribution of futures holds stock
because something MIGHT happen, and the amount it holds is a price
signal — which means the observed stocks reality carries become a
measurement of the fear reality prices. Success is specific: the
single-branch reduction is bit-exact; precautionary storage EMERGES at
the probability the arithmetic demands (the indifference point
p* = carry / avoided-loss is a theorem the probe pins); the implied
fear behind Japan's observed winter stocks is extracted with its
sensitivity band; and the insurance table prices the hedge in both
states of the world. Priorities unchanged: correct LP > honest data >
structured products > map UI.

## 2 — Locked-in design decisions

- **The branch spec.** `branches` is a list of `{"probability": p,
  "scenario": <ordinary scenario dict> | None}`, probabilities strictly
  positive and summing to 1 (reject, never renormalise — the M30 rule);
  `None` is the null future ("nothing happens"), and at most the usual
  scenario vocabulary applies per branch (`VALID_OPS` untouched). Every
  branch's physical changes must start AT or AFTER the branch month —
  a branch that rewrites the shared past is refused in plain English
  (the Phase 7 rule, per branch).
- **The formulation.** One LP. Shared columns for months `1..b-1`
  (flows, production, tranche shortages, transit/domestic, stores) —
  the pre-branch world is the BASELINE world (all branches share its
  physics before `b`, enforced by the rejection above). Per branch
  `s`: its own columns for months `b..T` built from `apply(world,
  scenario_s)`, objective scaled by `p_s`. The stores link the blocks:
  branch `s`'s month-`b` balance reads `retain × S_shared[b-1]` — a
  VARIABLE, which is the whole difference from Phase 7's stitch (there
  the seam was a solved constant; here the LP chooses it knowing every
  branch pulls on it). Every branch carries the year-end obligations:
  cycle stores close at the YEAR's opening in every branch
  (`year_opening` does this job already), floor stores keep their
  floors, authorizations bind only in branches whose scenario grants
  them.
- **Prices come back PROBABILITY-SCALED and are reported
  CONDITIONALLY.** The dual on branch `s`'s month-`t` balance row is
  `p_s × (marginal cost within that future)` — the LP prices an
  expected tonne. The reported per-branch price is dual `/ p_s`
  (labelled with its branch), the shared months' duals are already
  unconditional (every future needs that tonne), and the identity
  `price == dual + shortage_bound_dual` must survive per branch, term
  for term, with the same demand-share weights as M30. The probe
  re-derives all of this against perturb-and-resolve before the engine
  is touched; the referee for branch prices perturbs THAT BRANCH's
  demand.
- **The reductions and theorems, all test-armed.** (i) S=1, p=1 with
  scenario `None` ≡ `solve(world)` BIT-EXACT; with a scenario ≡
  `solve(apply(world, scenario))` BIT-EXACT (the branched builder must
  collapse to the ordinary matrix column-for-column at S=1 — the M23
  layout discipline). (ii) A zero-probability branch is refused (a
  future that cannot happen is not a future; allowing p=0 would let
  degenerate branches change tie-breaking silently). (iii) THE HEDGE
  PREMIUM IS NON-NEGATIVE: expected cost under the hedge >= the
  probability-weighted sum of the branches' perfect-foresight costs
  (knowing which future comes is worth something), and <= the cost of
  any committed plan including the fearless one — both directions are
  feasibility arguments, both are theorems, both get tests. (iv) THE
  INDIFFERENCE POINT: on a toy, precautionary stock appears exactly
  where p × avoided-loss crosses the carry — the probe measures the
  threshold and pins it as the mechanism's signature.
- **The insurance table is the 2×2 Phase 7 completes.** Realized costs
  under {hedged, fearless} × {event, no event}: the hedged plan's
  realized cost in branch `s` is readable off the hedge LP itself
  (shared cost + branch `s` cost, unscaled); the fearless plan's
  realized cost under the event IS `solve_surprise` with the event
  announced at `b`. Nothing new to build for the fourth cell — the
  phases compose, and the table says what the premium buys.
- **The implied-fear extraction is a bisection over hedge solves.**
  Target: japan's observed Jan–Mar stock levels (JODI, scorecard side,
  already in `snapshots/seasons_scorecard.json`). Contemplated event:
  a winter LNG supply disruption built from the FROZEN Hormuz
  instrument's vocabulary (severity and ops untouched where reusable),
  branch month stated. Output: the p at which the hedged baseline's
  Jan–Mar holdings match the observed, with the p → holdings curve
  stored queryably (the number is only as meaningful as its
  neighbourhood is steep — the curve says whether the extraction is
  sharp or mushy, and the write-up quotes it either way). Labelled
  IMPLIED throughout; never written into the dataset.
- **Solve cost: the LP grows to roughly `(b-1 + S×(T-b+1))/T` of
  today's columns** — at S=2, b=11 for a winter event, ~1.2×; at S=2,
  b=3, ~1.8×. The 3.0 s bar applies to `solve()` and is not moved;
  the probe measures the branched solve at real dimensions before
  anything is promised, and the backtest's bisection budget (~10-15
  hedge solves) is sized from that measurement.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) — one call per hedge solve, however many branches;
Flask on dedicated port 5087, server-rendered SVG, fully offline;
pytest for invariants; no new dependencies. The branched matrix builder
lives beside the existing one and shares its column conventions.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine, with
a `BUILDLOG.md` entry appended and a commit made.

- **M38 — The probe: the branch on trial, BEFORE the engine.** Hand-
  built branched LPs (the M34 toolkit extended: a shared block, S
  recourse blocks, store columns crossing the seam as VARIABLES).
  Measure: the S=1 collapse against the toolkit's plain LP (bit-exact);
  precautionary storage emerging, with the indifference threshold
  p* = carry/avoided-loss measured against the arithmetic; the
  probability-scaled duals and the conditional price identity against
  perturb-and-resolve, per branch, in determinate regimes (the M29/M34
  vertex discipline — kinks are exhibits, not tests); both hedge-
  premium inequalities across a probability sweep; the 2×2 insurance
  table on the toy, its fourth cell cross-checked against the M34
  stitch machinery; the year-end cycle bound biting in EVERY branch;
  sizing at real dimensions (columns and milliseconds, S=2 and S=3).
  ✅ *Checkpoint: probe script in `tools/m38_probe.py`, findings in
  `BUILDLOG.md` and `DATA_NOTES.md`; any identity that fails stops the
  phase for discussion before M39.*
- **M39 — The mechanism.** `solve_hedged(world, branches,
  branch_month)` in engine/shock.py with the branched matrix builder
  (shared + recourse blocks, the solver's column conventions, one
  HiGHS call, the M3.5 canonical tie-break extended over the branched
  columns); a stitched-shape Solution: annual aggregates as EXPECTED
  values (stated on the record), per-branch detail beside them
  (`branch` on period records, conditional prices labelled), the 2×2
  accessors; plain-English rejections (probabilities not summing to 1,
  p <= 0, a branch rewriting the shared past, T < 2); CLI
  `--contemplate scenario.json --probability p --branch-month b`.
  Invariants land in the same commit: both bit-exact reductions, the
  premium inequalities on a shipped scenario, the signature pins,
  `VALID_OPS` still 8.
  ✅ *Checkpoint: full suite green; the probe's toy table reproduced
  through the new API to the digit.*
- **M40 — The backtest: the implied fear.** The instrument
  (`tools/m40_fear.py`, scorecard `snapshots/fear_scorecard.json`):
  (a) the implied-fear extraction — the winter-disruption event
  defined from frozen vocabulary, the bisection, the p → winter-
  holdings curve, the implied p with its steepness and a sensitivity
  band (carry ±20%, event severity ±20%, branch month ±1); (b) the
  M32 divergence RE-SCORED with the hedge at the implied p (does the
  hedged baseline's January hold what JODI observed? — that is the
  claim, measured); (c) the INSURANCE TABLE on the 2026 Hormuz event
  at a stated p: the premium paid in quiet years, the loss avoided in
  the loud one, the break-even p — and the Phase 7 cross-check (the
  fearless-surprised cell equals `solve_surprise` to the digit);
  (d) what the fear does NOT fix, stated: the implied p is model-
  conditional, one event-shape among many consistent with the same
  stocks. Direction test pinning the earned parts.
  ✅ *Checkpoint: scorecard + curve committed; direction test green;
  the implied fear quotable in one sentence with its band.*
- **M41 — The console: the fear on screen.** One "contemplated risk"
  row in the existing style (saved scenario + probability + branch
  month), POSTed through `/api/shock` (stateless as ever); a HEDGED
  badge following the server's answer; stock strips showing the
  precautionary holdings (no new chart machinery); the explainer
  amended in `engine/solve.py` (the M15 rule). No restyle.
  ✅ *Checkpoint: driven in the live browser — contemplating the
  winter event at the implied p visibly holds winter stock in japan's
  strip and the bill shows the premium; zero console errors;
  `verify.py --restart` passes; full suite passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 9.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M38 probe table, the
  M40 scorecard with the implied-fear curve and its band, the
  insurance table with the Phase 7 cross-check, and — the M8
  treatment — what this model of fear does NOT represent: risk
  aversion (expectation only), multistage learning, event-shape
  uncertainty (ONE contemplated event per solve), correlated fears
  across chokepoints, and any claim that the implied p is the true
  hazard rate.
- **The hedged Solution is a data product** with the locked shapes:
  annual aggregates carry EXPECTED values and say so; per-branch
  detail rides beside them; the p → holdings curve is stored
  queryably, because a number extracted by bisection is only as
  honest as the curve it came off.
- **New invariants to encode**: both S=1 bit-exact reductions;
  probability validation (sum to 1, strictly positive); the branch-
  rewrites-the-past rejection; both hedge-premium inequalities; the
  conditional price identity per branch; `solve()`'s signature and
  `solve_hedged`'s pinned; `VALID_OPS` still 8; every existing
  invariant survives every milestone. A tripwire firing is a
  STOP-and-report, never a band to widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 9**: THE VISUAL REDESIGN (deferred since M5, named the
  leading Phase 9 candidate), multistage/rolling fear, risk aversion,
  duration surprise and discovery lags (Phase 7's spares), floating
  storage, the per-buyer stop-prices, the six recollection pipeline
  capacities, and the uncapped overland lanes.
