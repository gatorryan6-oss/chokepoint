# Chokepoint — Claude Code Kickoff Prompt
### Phase 24: Two numbers nobody can explain

> **Seven decisions, made when this phase was scoped (2027-01-01), all easy
> to change before the build starts.** The human chose the direction
> ("explain the two results") after Phase 23 closed. Every structural call
> below is the builder's recommendation, stated as such. If one is wrong, say
> so and this section gets edited.
>
> 1. **THE TWO QUESTIONS.**
>    - **(A) Why did the implied fear FALL when freight got dearer?** It went
>      from 0.0994 to 0.0745 at M105. The committed prediction was a rise to
>      between 0.10 and 0.16.
>    - **(B) Why do three possible durations store less than two futures at
>      the same fear?** At the implied fear the two-future hedge stores 4.99
>      Mt of gas and the three-duration hedge 1.60. M74 had found the two
>      equal to the third decimal and said "the stock responds to how likely
>      the event is, not to how its length is split". M105 withdrew that.
>    Both sit under sentences on the README's front page.
> 2. **NOTHING IN THE DATASET OR THE ENGINE CHANGES.** This phase measures.
>    Every world it needs is built in memory. If a measurement says a figure
>    in the dataset is wrong, that is reported at a stop and is not fixed
>    here.
> 3. **AN EXPLANATION IS A PREDICTION UNTIL A WORLD BUILT TO SATISFY IT IS
>    SOLVED** (M92's rule). Each candidate below names the world that would
>    confirm it and the number that world must give. A candidate that is only
>    consistent with the figures is reported as "not ruled out", never as the
>    cause.
> 4. **THE CANDIDATES FOR (A), stated so they can be wrong.**
>    - (A1) *The event's gas travels further than an ordinary month's.* Then
>      dearer freight raises what a stored tonne SAVES in the event by more
>      than what it costs to buy and hold, and a lower fear is enough. Test:
>      re-price gas freight alone and read both sides.
>    - (A2) *The canal tolls did it, not the rates.* Tolls both ways and the
>      gas toll changed which gas reaches Europe. Test: the tolls alone.
>    - (A3) *Oil or grain freight did it through the shared strait.* M104
>      measured that no cargo's price moves another's in the ordinary year;
>      it did not measure that inside the event. Test: each alone.
>    - (A4) *The target moved, not the threshold.* The extraction asks what
>      fear holds the world's observed winter gas stock. If the fearless
>      world already holds more of it, less fear is needed. Test: the stock
>      held at zero fear, before and after.
>    The instrument is the one-change-at-a-time ladder M104 already built
>    (gas rate, grain rate, oil rate, tolls both ways, gas toll), with the
>    extraction run on each rung, and the changes must add up to the whole
>    or the interaction is reported as its own row.
> 5. **THE CANDIDATES FOR (B).**
>    - (B1) *The stock is a staircase in the weight on EACH event future*
>      (M105's own rule for the dread ladder). Split the same fear three
>      ways and each future carries a third of the weight, so only the
>      steps that a third can reach are bought. Test: measure the staircase
>      (stock against the weight on one future), then PREDICT the
>      three-duration stock from it before solving that case.
>    - (B2) *The short duration needs no gas stock at all*, so its share of
>      the fear buys nothing. Test: the three durations one at a time, under
>      foresight and as the only feared future.
>    - (B3) *M74's equality was the accident, not today's gap.* On the
>      pre-M105 world the fear was 0.15 and a third of it may still have
>      cleared the first step. Test: the same staircase on the old dataset,
>      loaded from git into memory.
>    Each step of the staircase must be explained from the solver's own
>    duals (rent owed against value saved) or be labelled unexplained.
> 6. **THE KNIFE-EDGE RULE IS BINDING HERE.** A hedge solved AT the implied
>    fear is indifferent about one more stored tonne, so stock totals there
>    differ by tie (M85). Every comparison in this phase is read at fears
>    away from it (0.9, 1.1 and 1.3 times, as M105 did) or as a cost or a
>    cap penalty. A level read off a tie is not a finding.
> 7. **AN HONEST "NOT IDENTIFIED" IS AN ACCEPTABLE RESULT.** If the ladder's
>    rungs do not add up, or two candidates predict the same numbers, the
>    phase says which measurements could not separate them and stops. No
>    explanation is written into the README or `CLAUDE.md` unless decision 3
>    was met.
>    Out of scope: why February's gas price sits below March's under
>    Korea's mandate (noted if the duals show it in passing); pipeline and
>    rail freight; contracts in the engine; the small open data items; a
>    fourth commodity.

## 0 — Working agreement (read this first)

The full agreement is in `~/.claude/CLAUDE.md` and the project's
`CLAUDE.md`; both load automatically. Read `BUILDLOG.md` first. Explain each
significant step in a sentence or two; small runnable increments; STOP at
checkpoints; patch gaps with decimal milestones; never rewrite this brief
mid-build. A milestone is done when `tools/run_suite.py` reports a clean
count and `verify.py` passes. The repository is public: fetch before
committing, ask before pushing.

## 1 — What we're building (and why)

Two measurement tools and the records they write. One takes the fall in the
implied fear apart, one change at a time. The other measures how stored gas
responds to the weight on each feared future, and uses that to predict the
three-duration result before solving it. The aim is a plain sentence for
each of the two numbers, or a plain statement that the model's own
measurements cannot tell the candidates apart. Priority order is the
project's own: a correct formulation, honest sourced data, the structured
results, then the screen.

## 2 — Locked-in design decisions

The seven above, plus the standing ones: three commodities; `solve()` takes
one argument; `VALID_OPS` stays 8; no dataset figure and no engine code
moves; measured figures are read from the artifact that measured them (the
implied fear from `fear_scorecard.json`, the foresight pre-build from
`location_trial.json`); a prediction is committed before the run that tests
it; a tie threshold committed before the run is binding after it; never
solve in threads.

## 3 — Tech stack

Unchanged: Python 3.13 in `.venv`, scipy 1.18.1 (HiGHS), Flask on port
5087. Nothing to install. The pre-M105 dataset is read from git
(`git show cfa4f96^:data/world.json`, checked against
`snapshots/pre_m105/`) into the scratch folder, never into the tree.

## 4 — Milestones

- **M107 — Why the fear fell.** Predictions committed first: for each of
  A1 to A4, the sign and rough size of the fear on its rung.
  `tools/m107_fear_why.py` runs the extraction on the old world, on each
  single change, and on the whole; reads, at each, what a stored tonne
  saves in the event future and what it costs to buy and hold, from the
  duals; and reads the stock held at zero fear. One hand-worked toy first,
  with two lanes of different length, to show the sign each candidate
  predicts.
  ✅ *Checkpoint: one table I can read: each change, the fear it gives, the
  two sides of the threshold, whether the rows add up, and a verdict on each
  candidate (confirmed, ruled out, or not separated).* **STOP.**
- **M108 — Why the split matters.** Predictions committed first, including
  the three-duration stock predicted from the staircase BEFORE that case is
  solved. `tools/m108_split.py` measures the staircase (gas stock against
  the weight on one event future, for each duration alone), explains each
  step from the duals, solves the two-future and three-duration hedges at
  0.9, 1.1 and 1.3 times the implied fear, and repeats the staircase on the
  pre-M105 world to say why M74 saw no gap.
  ✅ *Checkpoint: the staircase as a short table, the predicted and the
  solved three-duration stock side by side, and a verdict on B1 to B3.*
  **STOP.**
- **M109 — What the fear now says.** The two front-page sentences re-read
  against the new records and rewritten only where decision 3 was met; the
  dread paragraph checked against the staircase; the rules this leaves
  written into `CLAUDE.md`; the hedge driven on the live page at one fear
  on each side of a step, to show the stock the records say.
  ✅ *Checkpoint: a short plain-language answer to each question, or a
  plain statement of what could not be told apart, with the page showing
  the same numbers.*

**STOP at the end of this phase and wait for confirmation.**

## 5 — Notes / data products

`snapshots/fear_why.json` (the ladder: each rung's fear, the two sides of
the threshold, the zero-fear stock, the closure of the rows) and
`snapshots/split_why.json` (the staircase per duration, each step's
explanation or its "unexplained" label, predicted against solved, the old
world's staircase). Each gets a test that reads the record and checks it
still describes the world: the whole-change rung must reproduce the
committed implied fear, and the staircase must reproduce the committed
two-future stock away from the knife edge. Both records carry the honesty
clause: the implied fear is model- and event-conditional, an implied
volatility and not a hazard rate.
