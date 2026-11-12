# Chokepoint — Claude Code Kickoff Prompt
### Phase 13: The nation as chooser — whose tank is it?

> **Six decisions, made when this phase was scoped (2026-09-08), all
> easy to change before the build starts.** The human chose NATIONAL
> STOCKPILES from a four-option hand — the item the deferred list has
> carried since Phase 10 as "M40's owned failure, and now the most
> load-bearing gap". The shape below is the recommended way to build
> it. If any decision is wrong, say so and this section gets edited —
> nothing below survives it unchanged.
>
> 1. **THE FAILURE IS NOT THE ONE THE DEFERRED LIST NAMES, and that
>    changes the phase.** M40 recorded that no probability makes the
>    hedged model hold japan's observed 4.803 Mt of end-February LNG,
>    and owned it as the central-planner design. But japan's store
>    opens the horizon at **5.313 Mt** with a capacity of 8.391
>    (measured in `data/world.json`, 2026-09-08) — **the target is
>    BELOW the opening.** Japan does not need to build anything. The
>    failure is that its tank DRAINS to zero by February and the
>    world's precaution is parked in other nations' tanks instead. The
>    phase's question is therefore not "what makes a nation buy
>    insurance" but **"what makes a tonne stay in the tank that owns
>    it"** — a different question, with cheaper candidate answers,
>    three of which are not objective changes at all.
> 2. **THE PROBE DECIDES THE MECHANISM, from a measured table (the M29
>    pattern), and the cheap explanations are eliminated FIRST.** Four
>    candidates, in ascending order of what they cost to fix:
>    **(a) INDETERMINACY.** LNG carry is **207.05/t-yr on all thirteen
>    stores** (measured) — identical. Among equal-rent tanks the
>    planner may be indifferent, and M3.5's squared-index tie-break
>    would then be picking the location. If so, "the planner holds it
>    where tanks are cheapest" was never an economic finding, and the
>    write-up says so.
>    **(b) CURATION ASYMMETRY.** The dataset carries **23.008 Mt of
>    EMPTY LNG tankage** on floor stores opening at zero — free to
>    fill, free to leave empty, no year-end obligation — against
>    **10.217 Mt** held in japan's and korea's CYCLE stores, which must
>    close the year at their opening (all measured). That is more than
>    double the LNG the fear channel ever stores, and it exists because
>    GIIGNL published capacities for everyone (parsed whole at M28,
>    used at M31) while JODI opening levels were sourced only for japan
>    and korea. A world with that much obligation-free swing tankage
>    would park its precaution there whatever its objective. **The
>    project's own stored evidence points this way and the spec did not
>    carry it until the review**: `snapshots/fear_scorecard.json` has
>    the p=1 foresight seam sitting **china 8.603 / india 1.605 /
>    south_korea 1.128 / europe_med 0.825 / brazil 0.375 — and japan
>    0.000**, with japan's own path draining 5.313 → 1.1 in month 1 and
>    to zero by month 2. The **largest unsourced free tank (china's
>    11.835 Mt) takes the largest share.** And **korea's 1.128 is
>    exactly its M54 mandate** — so on today's world the only thing
>    holding LNG in a nation's own tank is LAW, which is M54's "law is
>    a floor, not a level" seen from the location side and is the
>    sharpest statement of what this phase is for.
>    **(c) FUNGIBILITY.** The leak that makes the obvious constraint
>    useless. china's LNG tank is 11.835 Mt against japan's 8.391, and
>    china consumes 5.309 Mt a month (measured) — so a "a store
>    discharges only into its own market" rule binds hard on mexico
>    (0.125 Mt a month of demand under a 0.462 Mt tank) and **not at
>    all on china**, whose tank drains into china, drops china's
>    imports, and sends the freed cargoes to japan anyway. Any
>    home-holding constraint must be measured against this leak BEFORE
>    it is believed.
>    **(d) THE OBJECTIVE.** Nations as choosers proper — reached only
>    if (a), (b) and (c) survive their trials.
> 3. **If the objective is guilty, the v1 form is PRICE-TAKING NATIONAL
>    STORAGE, iterated to a fixed point.** Each nation chooses its own
>    stock against world prices it takes as given; the world LP clears
>    trade given those choices; iterate. Every iterate is an LP, so
>    every dual still means what it meant, and the fixed point is a
>    competitive equilibrium with national reserves rather than a world
>    planner. Deliberately NOT: a full Nash game (more objectives than
>    the data can source), per-nation risk aversion (Phase 8's
>    rejection stands), or bargaining over an IEA allocation (no source
>    gives one — M56 looked and found none). **Convergence is MEASURED,
>    never assumed** — an oscillation is a reportable result about the
>    world, not a bug to damp until it stops.
> 4. **`solve()` still takes one argument and `VALID_OPS` stays 8.**
>    Both have survived every phase since M23; the last ordinal the log
>    actually states is "the fourth phase running" at M47, so do not
>    invent a higher one. Whatever lands lives beside
>    `solve_hedged` and `solve_rolling` in `engine/shock.py`; if the
>    answer turns out to be DATA, it follows M30's per-store `boundary`
>    pattern — a new per-store field whose absence is bit-exact today's
>    world, test-pinned.
> 5. **The target is M40's own, retried, and a negative result is
>    publishable.** japan's observed 4.803 Mt at end-February (JODI,
>    already carried in `snapshots/fear_scorecard.json`). Success is
>    NOT "japan holds 4.803" — it is a stated, measured verdict on
>    which of (a)–(d) explains the location failure, with the implied
>    fear re-extracted under whichever survives, and the concession M40
>    and M48 both carried ("the planner is still a WORLD planner")
>    either withdrawn or narrowed to exactly what is left of it.
> 6. **WHETHER THERE IS A CONSOLE MILESTONE AT ALL IS M60's CALL.**
>    Phase 12 dropped its console — the first since Phase 3 — and
>    folded the live drive into its earlier checkpoints, and whether
>    this phase has anything new to SHOW depends entirely on which
>    candidate survives: a tie-break verdict renders nothing, a new
>    mechanism renders a lot. So M60's checkpoint recommends keep-or-
>    drop along with everything else. If it is kept, it is the minimal
>    control in the M41/M49/M55 pattern: through the still-stateless
>    `/api/shock` pipe, badged from the SERVER's answer and never from
>    the input, with the shared explainer amended (the M15 rule). No
>    restyle either way: Phase 9's plate is the design authority and
>    `DESIGN.md` governs anything visual.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M60.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 13 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm the state it records — M59
committed, the deferred list empty, no open bugs, the overland problem
CLOSED, suite green (323 passed, 5 skipped), `verify.py --restart`
PASS. Lead with anything logged as an open bug. The standing awareness
items are the kink degeneracy (inherent, pinned, `verify_prices` the
referee), the share problem on four overland edges (stated at each
edge, a curation call), and the two housekeeping items in §5.

**The probe-first rule applies with full force, and this phase's probe
is unusually load-bearing** — it does not merely check identities
before a build, it **decides what gets built**. Three of the four
candidate explanations are cheaper than a mechanism change, and one of
them (the tie-break) would retire a published finding rather than
extend it. No engine code before M60's table is on the human's desk.

## 1 — What we're building (and why)

Every phase since M40 has carried the same concession in its caveats:
the planner is a WORLD planner, so the fear it prices is held wherever
tanks are cheapest, and reality's stocks are NATIONAL. Phase 8 owned
it, Phase 10 inherited it intact ("Phase 10 conceded location to keep
quantity"), and Phase 11 answered only the part that law covers — a
mandate is a floor a nation must hold at home, and M54's verdict was
that **law is a floor, not a level**: korea sits at its legal minimum
in every non-December month while reality holds about four times it.
The excess is dread. This phase asks whose dread it is, and why it sits
in the fearful nation's own tank rather than the world's cheapest one.

Success is specific and does not require the mechanism to win: the
location failure is attributed to a named cause from a measured table;
whatever that cause is, it is either fixed (data or mechanism) or
stated as unfixable with the reason; the implied fear is re-extracted
under the surviving world with its sensitivity band; and every standing
reduction stays bit-exact. Priorities unchanged: correct LP > honest
data > structured products > map UI.

## 2 — Locked-in design decisions

- **The trial protocol for M60, in order, each row a measurement with
  its expectation written BEFORE the number is read** (the M58 rule).
  (a) *Is the location determinate at all?* **Do NOT touch the
  tie-break to find out.** M3.5's squared-index weights are load-
  bearing and `CLAUDE.md` protects them by name; a probe that edits
  them is editing the answer. Two non-invasive tests instead, the
  first quantitative: **pin the precaution into japan's tank with a
  temporary floor and measure the cost penalty** — if it is ~0 the
  planner is INDIFFERENT and the location was never an economic
  finding, stated as a number rather than inferred; and epsilon-perturb
  each candidate store's `carry_cost` to see whether the location snaps
  to the cheapest tank or ignores the perturbation. (b) *Does it
  survive the curation asymmetry?* M26's twin pattern, and the
  instrument already exists: `tools/hormuz_2026.py:zero_storage()`
  REMOVES stores rather than zeroing their capacity (M26's arithmetic
  reason: capacity 0 under a positive opening puts the lower bound
  above the upper, and the LP is infeasible). Re-run M40's extraction
  — `tools/m40_fear.py` already carries `extract_implied_p()`,
  `hedge()`, `jp_seam()`, `world_seam()` and `BRANCH_MONTH = 3`, so
  reuse them rather than rebuilding — on a world with the unsourced
  empty LNG tanks removed. If japan then holds its stock, the diagnosis
  was data, not design. (c) *How big is the fungibility leak?* Add the
  home-discharge rule — `retain x S[t-1] - S[t] <=
  node.consumption_in(commodity, period)` per store-period, an
  inequality row and no new columns. **The right-hand side is the
  PERIOD value, not the annual scalar**: `Node.consumption_in` already
  carries the ÷T and the seasonal profile, and using `consumption`
  bare would build a constraint twelve times too loose. Then measure
  what the rule achieves against china's tank specifically. (d) *Only
  then* the objective, on toys first — and a nation's own objective is
  stated before it is coded: its own procurement at the PREVIOUS
  iterate's prices, plus its own carry, plus its own tranche-valued
  shortage, with the fixed point taken on the storage schedule.
- **The home-discharge rule, if it is built, is PER-STORE DATA and
  argued per store** — following `boundary`: a field whose absence
  reproduces today's world bit-exactly, whose presence is defended in
  `DATA_NOTES.md`, and which is never set to make a result come out
  right.
- **AND ITS SOURCE IS A HYPOTHESIS, NOT A KNOWN FIGURE — the review
  caught this draft asserting otherwise.** A terminal's ability to
  reload a cargo is a physical fact that a source may or may not
  publish; **nothing in `DATA_NOTES.md` or `tools/m28_giignl_tanks.py`
  records reload or send-out capability ever being retrieved.** GIIGNL
  was parsed at M28 for TANK CAPACITY, and the only send-out mention in
  the repo is a node-placement rationale. So: if the rule is built, its
  per-store values need their own hunt at the M50/M56 standard —
  fetched directly, tier stated, failed fetches recorded — and **if the
  hunt comes back empty the rule is not written with invented values.**
  It stops and reports, exactly as M58.9's revert established that a
  sourced ceiling still needs its neighbours. Assuming a document
  contains a figure because it plausibly should is the M58.5 error one
  level up, committed in a spec instead of a dataset.
- **Prices survive whatever lands, and the identity is the referee.**
  `price == dual + shortage_bound_dual` under M30's demand-share
  weights holds term for term in every mode this project has built, and
  it must hold here. Under the iterated form the reported price is the
  clearing LP's dual at the fixed point, labelled with its iterate
  count. `verify_prices` is the referee again, and is expected to need
  no change — say so in advance, then record whether it held. (The last
  count the log actually carries is the FIFTH, at M29; do not assert an
  ordinal the log does not support.)
- **The reductions, all test-armed.** Nothing standing may break: a
  world with no national mechanism engaged reproduces `solve_hedged`
  and `solve_rolling` BIT-EXACT; `solve()`'s one-argument signature
  test survives verbatim; `VALID_OPS` is still 8; the M23 T=1 collapse
  is untouched; the M26 strait-ceiling identity (81.3273 Mt, spread
  0.00e+00) is re-measured on the new world and any move is explained
  before it is accepted.
- **The like-with-like rules compound, and this phase adds no new
  axis.** A surprise figure is compared only against its same-window
  foresight twin (M36); a timed shock is scored over its contested
  months (M26); a national result is compared only against the same
  world's world-planner twin. Three axes now — window, information,
  ownership — and a comparison that crosses two of them at once is the
  arithmetic error this project keeps almost making.
- **Solve cost is measured before anything is promised.** A rolled year
  already measures 28.6 s on the CLI (M47). If the answer is an
  iteration, its cost is (iterates × that), which may put the rolling
  mode out of reach for the backtest — so M60 measures the iterate
  count and the per-iterate cost on a toy, and the phase's backtest is
  sized from that measurement rather than from hope. If it does not
  fit, the backtest runs on the hedged mode and says so on its face.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`); Flask on dedicated port 5087, server-rendered SVG,
fully offline; pytest for invariants; no new dependencies. M39's
`_build` / `linprog` / `_extract` split is what makes any new block or
row assembly possible without duplication — extend it, never fork it.

## 4 — Milestones

**M60 — The probe: the location failure on trial. THIS MILESTONE
STOPS.**
`tools/m60_probe.py`, and it ships a TABLE, not a mechanism. (a) The
DETERMINACY of the precaution's location — the cost penalty of pinning
it into japan's tank (≈ 0 means indifference, proved as a number) and
the carry-perturbation snap test, with the tie-break itself left
untouched. (b) The removed-spare-tankage twin, with M40's extraction
re-run on it. (c) The fungibility leak, measured against china's tank
in tonnes. (d) The candidate objective forms on toys, with the iterate
count and the per-iterate cost measured. Each row carries its
expectation, written first.
✅ *Checkpoint: the table committed and readable; every number
reproducible by one command; a plain-English recommendation of which
candidate to build and why; **a recommendation on whether this phase
gets a console milestone at all** (see decision 6); suite green;
`verify.py --restart` PASS.*
**STOP HERE and wait for the human's choice from the table.**

**M61 — The mechanism: whatever M60's table chose.**
Built beside the existing modes, with its reductions bit-exact and its
absence the default. **The four outcomes are four different
milestones, and they are named here so the size of the work is known
before it starts rather than discovered inside it:**
- **(a) INDETERMINACY.** There is nothing to build. M61 becomes a
  RETIREMENT: the M40 and M48 "held where tanks are cheapest" claim is
  withdrawn in `DATA_NOTES.md` with the measurement that killed it, and
  a direction test is armed so it cannot silently return. The phase
  then goes straight to M62 with the honest question changed.
- **(b) CURATION ASYMMETRY.** **This is a SOURCING HUNT, not a loader
  change** — opening levels for the ten empty LNG tanks (JODI national
  stocks at the dataset's own 2026-01 origin), at the M50/M56 standard:
  fetched directly, tier stated, failed fetches recorded. **It carries
  a STOP CLAUSE**: report what was found and what was not before
  writing a single figure, because a partial fill has M58.9's shape —
  sourcing some tanks and leaving the rest free would move the
  precaution to whichever tank is still unsourced. If the hunt lands
  fewer than all ten, the human decides whether a partial set goes in.
- **(c) FUNGIBILITY / the home-discharge rule.** An inequality block
  with the price identity re-probed, plus the per-store hunt the
  provenance bullet in §2 requires, under the same stop clause.
- **(d) THE OBJECTIVE.** The iteration, with convergence MEASURED and
  its failure modes reported rather than damped.
✅ *Checkpoint: the reduction proved bit-exact (snapshot diff, zero
differences) where the outcome has a reduction to prove; the price
identity re-verified live; if the dataset changed, every scorecard
regenerated with the previous set archived under `snapshots/pre_m61/`
(the M59 pattern) — and if it did not change, NOTHING regenerated, so
the archive says what actually moved; suite green; `verify.py
--restart` PASS.*
*(Kit note: this milestone's checkpoint is a proof and a green suite
rather than something on screen. That is a deliberate deviation from
the kit's "no invisible plumbing" rule, confirmed by the human on
2026-09-08, following M47 and M52, which shipped the same way — for a
mechanism, the bit-exactness proof IS the thing worth seeing.)*

**M62 — The backtest: japan's tank, retried.**
`snapshots/national_ownership_scorecard.json`. M40's extraction re-run
under the surviving world, with japan's end-February level on its face
beside the observed 4.803; the sensitivity band (carry ±20%, window ±1
month — the two that moved M40's answer in opposite ways); the
world-planner twin as the honest denominator; and an explicit statement
of what the phase closed and what it did not. A negative result is
written up as a result.
**AND ONE NUMBER THIS PROJECT HAS NEVER HAD, which the twin gives
nearly free: THE POOLING PREMIUM** — what it costs the world to let
every nation hold its own reserve instead of pooling them. It is the
ownership axis's version of M40's insurance premium (327.71 buying
21,048.06), it falls out of the same two solves M62 already runs, and
it is the phase's quotable headline **especially** in the case where
the extraction disappoints. Report it with the honesty clause the
implied fear carries: it is model- and event-conditional, not a
statement about what pooling would cost in the world.
✅ *Checkpoint: scorecard committed; every direction test green; the
verdict quotable in one paragraph; the pooling premium reported with
its twin named; the M40 and M48 concessions either withdrawn or
narrowed in `DATA_NOTES.md`, with the measurement behind the change;
suite green; `verify.py --restart` PASS.*

**M63 — The console: the owner on screen. CONDITIONAL — M60 recommends
it, the human decides at the M60 stop.**
If it runs: the minimal control in the existing style, POSTed through
the still-stateless pipe, badged from the server's answer. Store panels
say what holds the stock there — curation, law (the M55 mandate line,
already shipped) or dread — since that distinction is now the phase's
whole subject. **If it does not run** (the Phase 12 precedent, where
dropping the console was the right call): a live drive folds into M62's
checkpoint instead, so the phase is still driven in a browser before it
closes, and this milestone is struck rather than silently skipped.
✅ *Checkpoint: driven live in the browser; the numbers match the CLI
and the scorecard to the digit; zero console errors; the payload
measured against M33's ceiling; suite green; `verify.py --restart`
PASS.*

**STOP at the end of this phase and wait for my confirmation before
Phase 14.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M60 table with every
  expectation as written, the curation asymmetry stated as a limit of
  the dataset (23.008 Mt of tankage nobody sourced an opening level
  for), whatever per-store field M61 adds argued store by store, and
  the M62 verdict with its band. The honesty clause travels: an implied
  fear is model- and event-conditional — an implied volatility, never a
  hazard rate — and is never written into the dataset as fact.
- **Two standing housekeeping items, neither owned by this phase but
  both recorded so they are not lost.** (1)
  `snapshots/leverage_census.json` is STALE: generated 2026-09-06
  against a baseline bill of 36,296.586, where today's world is
  36,356.260 — three milestones of ceilings later — and M58 separately
  found that its shocked world no longer produces a shortage, so it
  under-ranks every figure that only bites under scarcity. It must be
  regenerated AND re-aimed before any future data round reads it.
  (2) `snapshots/clock_neutrality.json` is M24's record of a property
  the dataset outgrew at Phase 6; it has no direction test and nothing
  would ever have failed. Retire it or arm it.
- **New invariants to encode**: the chosen mechanism's absence is
  bit-exact (snapshot proof, the M30/M39 pattern); `solve()`'s
  one-argument signature; `VALID_OPS` still 8; the price identity under
  the new mode; the strait-ceiling identity re-pinned by value (it is
  already pinned at `tests/test_invariants.py:1511`, 81.3273 ± 1e-3 —
  extend that test, never fork it); and, if a home-discharge rule
  lands, that a store may not discharge more than its own node consumes
  IN THAT PERIOD (`Node.consumption_in`, not the annual scalar). A
  tripwire firing is a STOP-and-report, never a band to widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 14**: duration surprise and discovery lags (the mechanism
  item M26 made most urgent — window length is what a bridging claim is
  most sensitive to), rolling PAST the contemplated event and dreading
  two things at once, risk aversion, floating storage, the per-buyer
  stop-prices, the share problem on the four overland edges, and data
  hardening round 4 (whose hunt list is the production and consumption
  figures the census ranks, once the census is fit to be read).
