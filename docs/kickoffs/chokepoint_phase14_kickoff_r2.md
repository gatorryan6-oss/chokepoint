# Chokepoint — Claude Code Kickoff Prompt
### Phase 14: How long is this going to last? — duration surprise and discovery lags

> **REVIEWED, r2 (2026-09-13).** Four unconditional fixes applied (an
> M26 like-with-like slip the spec itself was about to commit; the
> census re-aim named from measured candidates instead of left to a
> hunt; which machinery repeated discovery extends, handed to the probe
> rather than guessed; the entry point's expected shape). Three choices
> put to the human and answered: M64 stays FIRST, the exchange rate
> between the two kinds of ignorance is IN, and the full-suite
> checkpoint gate is a deliberate deviation from the kit's line. See the
> change log beside this file.
>
> **Four decisions, made when this phase was scoped (2026-09-13), all
> easy to change before the build starts.** The human chose DURATION
> SURPRISE from a four-option hand — the item M26 named "the mechanism
> item most urgent" and the Phase 13 spec carried at the top of its
> list. The shape below is the recommended way to build it. If any
> decision is wrong, say so and this section gets edited — nothing
> below survives it unchanged.
>
> 1. **THE SCOPING MEASUREMENT RESHAPES THE PHASE BEFORE IT STARTS, and
>    it is the reason this spec is not about LNG.** Read off the real
>    dataset this session by re-windowing the frozen 2026 scenario and
>    solving each belief under foresight (truth is months 3–6):
>
>    | believed end | total cost | LNG seam | all-commodity seam | unmet | SPR at month 2 |
>    |---|---|---|---|---|---|
>    | month 4 | 36,894.728 | **12.537** | 1,204.636 | 0.0000 | 68.165 |
>    | month 5 | 37,856.733 | **12.537** | 1,206.660 | 0.0000 | 70.188 |
>    | **month 6 (TRUTH)** | 38,711.618 | **12.537** | 1,210.653 | 0.0000 | 74.182 |
>    | month 7 | 39,988.647 | **12.537** | 1,226.142 | 0.0000 | 89.670 |
>    | month 8 | 42,258.621 | **12.537** | 1,233.879 | **7.7508** | **97.408** |
>
>    **THE LNG SEAM IS 12.537 Mt AT EVERY BELIEVED DURATION, TO THE
>    DIGIT.** The channel Phases 8, 10 and 13 have been mining has
>    *nothing whatever* to say about duration: it saturates on two
>    months' logistics and stops, exactly as M40 measured on the window
>    ±1 axis ("the pre-build saturates on logistics before duration
>    matters") and M36 measured on the warning axis ("the value of
>    foresight IDENTICAL to the fourth decimal"). Those were read as
>    sensitivity footnotes. They are the same fact, and this phase must
>    be built on the other side of it.
>
>    **THE CRUDE CHANNEL IS WHERE DURATION LIVES.** The all-commodity
>    seam moves −6.017 / −3.994 / +15.488 / +23.226 Mt across the
>    beliefs, and the US SPR's month-2 level tracks it 68.165 → 74.182 →
>    97.408. So: **M40's "the fear threshold is per-commodity, ordered
>    by the rent on the tank" has a duration twin.** The 9×-cheaper
>    crude tank tracks duration all the way; the cryogenic one does not
>    move at all.
>
>    **AND THERE IS A CEILING TO RUN INTO.** At a believed end of month
>    8 the SPR sits at **97.408 — its exact capacity** — and the world
>    goes **7.7508 Mt short anyway, under FORESIGHT**. Beyond some
>    believed duration, believing harder buys nothing, which is M62's
>    frontier wearing a calendar. Finding that duration is part of the
>    answer, not an obstacle to it.
> 2. **THE PROBE DECIDES THE MECHANISM AND THIS MILESTONE STOPS** (the
>    M29/M60 pattern, which has now twice saved a phase from building
>    something inert — M60 retired the home-discharge rule *before it
>    was ever built*). Two candidate shapes, named here so the size of
>    the work is known before it starts rather than discovered inside
>    it:
>    **(a) A SINGLE RE-LEARN.** The world believes the shock ends at
>    month B, plans for that, and at B learns it runs to B′ — one more
>    stitch on `shock.solve_surprise`'s shipped machinery, which already
>    commits months `1..a-1` and re-plans from a seam. Strictly an
>    extension; the objective is untouched.
>    **(b) REPEATED DISCOVERY.** It believes again, is caught out again,
>    and again — a rolling re-stitch that touches Phase 10's mode. "Lags"
>    is plural in the deferred list for a reason, and reality's 2022 was
>    a sequence of revisions, not one. Larger, and it interacts with both
>    the rolling mode and the hedge's seam.
>    The probe measures whether (b) buys anything over (a) before either
>    is built.
> 3. **THE BELIEF IS A PARAMETER OF THE QUESTION, NEVER SCENARIO
>    VOCABULARY.** `VALID_OPS` has stayed at **8** through Phases 7, 8,
>    10 and 13, because an announcement, a fear and a hedge are all
>    things one *asks about* a frozen scenario rather than things the
>    scenario says. A believed duration is the same kind of thing. The
>    truth stays the shipped file; the belief rides beside `announced`
>    in the signature. **`VALID_OPS` stays 8**, and `solve()` still takes
>    no argument but the world.
> 4. **THE BACKTEST SCORES BOTH EVENTS ON ONE SCORECARD** (M36's
>    precedent, where the 2026/2022 contrast *was* the finding). They are
>    complementary here in a new way, and the asymmetry is measured
>    rather than assumed: **2026's window ends inside the horizon**
>    (months 3–6) so belief can be wrong in both directions, while
>    **2022's runs to the year's end** (3–12) so it can only ever be
>    believed too *short* — which is the real story, since "nobody knew
>    in March 2022 how long the war would run" is already quoted in this
>    project's own `FORESIGHT_EXPLAINER`. **The honest caveat, carried
>    from M25 and M36:** 2022 produces no scarcity, and a no-scarcity
>    event gives the early months nothing worth doing, so 2022 may well
>    score zero again. If it does, that is the third instrument to say
>    so and it is written up as a result.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` and loads
automatically — follow it. **Read `BUILDLOG.md` before doing anything**;
it is the single source of truth for project state, not this document and
not the chat. Confirm the scaffolding is intact and lead with any open
bugs logged there (at the time of writing: **none**, with two
housekeeping items that M64 below finally owns).

The load-bearing points: explain each significant step in one or two
plain-English sentences before doing it; build in small runnable
increments; **STOP at the milestones that say STOP** and wait for
confirmation; offer plain-English choices before structural decisions;
commit at every milestone; patch gaps with decimal milestones (M65.5),
never regenerate this document mid-build.

`CLAUDE.md` in this repo carries the architecture invariants. They are
enforced in `tests/test_invariants.py` and **a test that blocks you is
right until the human says otherwise.**

## 1 — What we're building (and why)

This model knows *whether* a shock comes (Phase 7's surprise) and *how
likely* it is (Phase 8's fear). It does not know that a shock has a
**length nobody knows in advance** — it solves every window as if its
last month were on the calendar from the start. CLAUDE.md says so in its
own words, at M26: *"a reserve is a fixed quantity against a shock whose
duration nobody knows in advance, which is exactly what this model's
perfect foresight assumes away."*

That is the most load-bearing remaining assumption in the storage story,
because M26 also measured what rides on it: **halve the window and stocks
cover the whole event (100%); extend it two months and they cover a third
(36.7%).** Every bridging claim this project has published sits somewhere
on that curve, at a point chosen by a duration the model was simply told.

Phase 14 prices being wrong about it. The priority order is unchanged: a
correct LP formulation first, then honest sourced data, then the
structured data products, then the map.

## 2 — Locked-in design decisions

- **The mode is DURATION SURPRISE: the shock's existence may be known
  while its END is not.** Orthogonal to `announced`, which is about
  onset. The two compose, and the spec expects the probe to check that
  they do.
- **The belief is a parameter of the question**, like `announced` and
  `contemplate`. `VALID_OPS` stays **8**; `solve()` keeps its
  one-argument signature and its enforcing test survives verbatim.
  **The entry point follows the shipped convention**: a `shock.solve_*`
  function beside `solve_surprise`, `solve_hedged` and `solve_rolling`,
  with its own signature pinned by a test — not a new keyword bolted
  onto `solve_surprise`, unless M65 argues for that and says why.
- **Built on `solve_surprise`'s shipped machinery** — `_remaining_world`,
  the seam, `Store.year_opening`, `Solution.period_costs` — extended,
  never rebuilt. M23's containment pattern: **the absent parameter must
  reduce to today's behaviour BIT-EXACT**, proved by a zero-difference
  snapshot, not asserted.
- **The probe names two mechanism shapes (single re-learn / repeated
  discovery), measures both, and STOPS for the human's choice.**
- **The backtest scores 2026 and 2022 on one scorecard**, with 2022's
  one-directional limit and its no-scarcity caveat on its face.
- **Locked shapes are added to, never substituted.** Whatever detail the
  mode produces rides *beside* `flows`, `prices`, `shortages`,
  `stock_levels` and the `period_*` records, which keep their meanings.
- **THE LIKE-WITH-LIKE RULE GAINS A DURATION AXIS.** M26 established it
  for windows and M36 for information: a figure may only be compared
  against its same-window twin. Now a duration-surprise figure may only
  be compared against **its own believed-duration twin**. Expect this to
  be the phase's easiest arithmetic error, and arm a test against it the
  way `test_the_2026_timed_backtest_direction_holds` does.
- **Prices stay the duals.** Committed months carry the believed plan's
  duals marked as such (M35's rule, already shipped); nothing invents a
  "corrected" price. A seam term that is vertex-unstable gets labelled,
  never smoothed.

## 3 — Tech stack

Unchanged, and nothing new is added. Python 3.13, scipy 1.18.1 (HiGHS via
`linprog`), Flask on port **5087**, server-generated SVG, pytest. The
phase is engine work plus one tool and one scorecard; it needs no new
dependency, and adding one would need an argument.

## 4 — Milestones

Build in order. A milestone is only done when `python verify.py` and
`python -m pytest tests/ -q` both pass on this machine, and when
`BUILDLOG.md` has its entry.

*(Kit note, confirmed at the review: the checkpoint gate here is the
**FULL** suite, where the standing kit line is
`tests/test_invariants.py -q`. Deliberate and stricter — this repo's own
"How to run" lists the full suite, it is what every milestone has
actually run, and `test_app`, `test_shock` and `test_snapshot` catch
console and snapshot regressions the invariants file alone would miss.)*

**M63 was struck at Phase 13's stop and is not reused.** This phase
begins at M64.

**M64 — The housekeeping, finally owned.**
Two items the build log has carried unowned across several phases, and
one of them blocks any future data round.
- **`snapshots/leverage_census.json` regenerated AND re-aimed.** It was
  built 2026-09-06 against a baseline bill of 36,296.586 where today's
  world is 36,356.260, and M58 separately found its shocked world no
  longer produces a shortage — so it under-ranks every figure that only
  bites under scarcity. Regenerating alone is not enough: **re-aim it at
  a shock that still produces scarcity**, and say in the file which shock
  and why.
  **The candidates are measured, not left to a hunt** (unmet Mt under
  foresight on today's world, this session): `hormuz_closed` **411.539**,
  `hormuz_2026` and `hormuz_2026_contested` **167.557**,
  `europe_2022_gas` **28.917**, `iran_blockaded` **10.550**,
  `spr_release_example` **6.659**. Every other shipped scenario —
  including **`hormuz_2026_timed` and `spr_2022`, both 0.0000** — feeds
  itself completely, which is exactly why the census went blind. Pick
  from the measured list and argue the pick; do not author a new
  scenario to make the census work.
- **`snapshots/clock_neutrality.json` retired or armed.** It is M24's
  record of a property the dataset outgrew at Phase 6, with no direction
  test behind it — nothing would ever have failed. Either delete it with
  the reason recorded, or give it a test. Not both, and not neither.
✅ *Checkpoint: the census regenerated against today's bill with its new
aim stated on its face; the clock-neutrality item closed one way or the
other; suite green; `verify.py --restart` PASS.*

**M65 — The probe: has duration belief anything to move? THIS MILESTONE
STOPS.**
`tools/m65_probe.py`, and it ships a TABLE, not a mechanism. **Every row
carries its expectation, written and committed BEFORE the number is
read** (the M58 rule).
- **(a) THE CHANNEL ASYMMETRY, confirmed and extended.** The scoping
  table above says the LNG seam is 12.537 Mt at every believed duration
  and the crude channel carries all of it. Re-measure it properly, per
  commodity and per store, and find **the believed duration beyond which
  believing harder buys nothing** — the SPR hit its 97.408 capacity at
  belief 8 with 7.75 Mt still unmet under foresight.
- **(b) THE COST OF BEING WRONG, both directions.** Believing too short
  (caught out) against believing too long (rent paid for nothing). M35's
  theorem gives the bracket for free — a surprise can never be cheaper
  than its foresight twin — so a figure outside it is the instrument.
- **(c) SINGLE RE-LEARN vs REPEATED DISCOVERY, on toys**, with the
  iterate count and the per-iterate cost measured, and an honest answer
  to whether (b) buys anything over (a).
- **(d) DOES IT COMPOSE WITH `announced`?** Onset-surprise and
  duration-surprise are meant to be orthogonal. Measure it rather than
  assuming it; a collision found here is cheap and found at M66 is not.
✅ *Checkpoint: the table committed and readable; every number
reproducible by one command; a plain-English recommendation of which
shape to build and why; **a recommendation on whether this phase gets a
console milestone at all**; suite green; `verify.py --restart` PASS.*
**STOP HERE and wait for the human's choice from the table.**

**M66 — The mechanism: whatever M65's table chose.**
Built beside the existing modes, with its reduction bit-exact and its
absence the default. The two outcomes are two different milestones:
- **(a) SINGLE RE-LEARN.** One more stitch: believe an end month, commit
  to it, learn the truth there, re-plan from the seam. The reduction to
  prove: **an unspecified belief, or a belief equal to the truth, is
  today's solve BIT-EXACT.**
- **(b) REPEATED DISCOVERY.** The rolling re-stitch, with **convergence
  and iterate count MEASURED and its failure modes reported rather than
  damped**.
  **WHICH MACHINERY IT EXTENDS IS M65's TO ANSWER, and the spec does not
  guess.** Two shipped things already roll: `solve_surprise` stitches at
  a seam and `solve_rolling` re-plans every month. (b) could be built on
  either, and the wrong choice is expensive to unwind — so the probe
  must say which, with the reason, and must say how the result relates
  to Phase 10's mode, since both roll and they must not become two
  answers to one question.
✅ *Checkpoint: the reduction proved bit-exact (snapshot diff, zero
differences); the price identity re-verified live; `VALID_OPS` still 8;
`solve()`'s signature unchanged; suite green; `verify.py --restart` PASS.*
*(Kit note: this milestone's checkpoint is a proof and a green suite
rather than something on screen — the deliberate deviation from the "no
invisible plumbing" rule that M47, M52 and M61 all shipped under. For a
mechanism, the bit-exactness proof IS the thing worth seeing.)*

**M67 — The backtest: what a wrong duration costs.**
`snapshots/duration_scorecard.json`, scoring **both** events.
- **2026**, where belief can be wrong in both directions.
  **CAREFUL WITH M26's NUMBERS HERE, because the spec nearly made this
  error itself.** M26's 100%-at-half-the-window and 36.7%-at-+2-months
  measure a shock whose window really *was* that long, with the model
  told so from month 1. That is a different experiment from believing a
  wrong duration, and the two may not be scored against each other — it
  is the like-with-like rule applying to this phase's own headline.
  Quote them as the neighbouring measurement they are, never as a prior
  this phase is tested against.
- **2022**, where only under-belief is expressible, **with its
  no-scarcity caveat on its face** — if it scores zero again that is the
  third instrument to say so, and it is written up as a result.
- **THE EXCHANGE RATE BETWEEN THE TWO KINDS OF IGNORANCE, which is what
  makes this phase's answer rankable instead of merely new.** M36 already
  priced not knowing a shock will BEGIN: unmet **28.76 / 52.58 / 67.98**
  Mt at three / one / zero months' warning, with the value of foresight
  equal to the pre-build tonne for tonne (**39.2191**). This phase prices
  not knowing when it will END. Report the two in the same currency:
  **how many months of warning that a shock will CONTINUE are worth the
  same as one month of warning that it will BEGIN.** It falls out of the
  solves M67 already runs, and it gives the phase a quotable headline
  even if the raw duration effect is small.
  **The honest guard on it**: if the two axes turn out to have different
  SHAPES — one saturating where the other is linear — a single ratio
  flatters whichever is steeper at the point it is read. Report the
  curves, state the point the ratio is read at, and say so if they do
  not admit one number.
- The sensitivity band on whatever the phase's headline turns out to be,
  on the two axes this project always uses: **carry ±20% and window ±1
  month.**
- **The honest denominator, named**: a duration-surprise figure compared
  only against its own believed-duration twin.
✅ *Checkpoint: scorecard committed; every direction test green; the
verdict quotable in one paragraph; suite green; `verify.py --restart`
PASS.*

**M68 — The console: the world's guess on screen. CONDITIONAL — M65
recommends, the human decides at the M65 stop.**
If it runs: the minimal control in the existing style ("the world expects
this to last: [as long as it does / until month N]"), POSTed through the
**still-stateless** `/api/shock` pipe, badged from the **server's**
answer and never from the input — the M37/M41 rule. `modLabel` in
`static/map.js` needs its case. **If it does not run** (the Phase 12 and
Phase 13 precedent): a live drive folds into M67's checkpoint instead, so
the phase is still driven in a browser before it closes, and this
milestone is struck rather than silently skipped.
✅ *Checkpoint: driven live; the numbers match the CLI and the scorecard
to the digit; zero console errors; the payload measured against M33's
ceiling; suite green; `verify.py --restart` PASS.*

**STOP at the end of this phase and wait for my confirmation before
Phase 15.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M65 table with every
  expectation as written, the channel asymmetry stated as a property of
  the *carrying costs* rather than of LNG, the believed-duration ceiling
  with the capacity that causes it, the exchange rate between the two
  kinds of ignorance (with the curves it was read off, never the ratio
  alone), and the M67 verdict with its band.
  The honesty clause travels: a duration figure is model- and
  event-conditional, and is never written into the dataset as fact.
- **THE RULE M62.5 LEFT, and this phase must not break it: a figure that
  was MEASURED belongs to the artifact that measured it, and every
  consumer reads it from there.** Three stale hardcoded copies were
  caught in one session (`m60_probe`'s `IMPLIED_P`, the console's 10.3%,
  M31's LNG count). `test_no_measured_figure_is_hardcoded_where_it_can_go_stale`
  arms it — extend that test, never fork it, if this phase publishes a
  figure anything else reads.
- **New invariants to encode**: the mechanism's absence is bit-exact
  (snapshot proof, the M30/M39/M61 pattern); `solve()`'s one-argument
  signature; `VALID_OPS` still 8; the price identity under the new mode;
  the surprise-never-cheaper-than-foresight theorem extended to the
  duration axis; and the like-with-like guard — a duration figure and its
  blended twin must stay far apart, the way
  `test_the_2026_timed_backtest_direction_holds` keeps M26's two figures
  from quietly merging. **A tripwire firing is a STOP-and-report, never a
  band to widen.**
- **What this phase deliberately does NOT touch, so the list survives to
  Phase 15**: risk aversion and the objective (the wall M40, M48 and M62
  all ended at — reproducing japan's observed stock needs national
  ownership as a *constraint*, which is a different model); dreading two
  things at once; floating storage; the per-buyer stop-prices; the share
  problem on the four overland edges; the fixed-total pooling premium
  (blocked by japan's and korea's sourced cycle openings); **argentina's
  missing LNG tank and the ten unsourced LNG opening levels**; and data
  hardening round 4, whose hunt list is the production and consumption
  figures the census ranks — **unblocked by M64, and the first thing
  Phase 15 should consider.**
