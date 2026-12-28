# Chokepoint — Claude Code Kickoff Prompt
### Phase 22: The pipes and the rails

> **Eight decisions, made when this phase was scoped (2026-12-28), all easy
> to change before the build starts.** The human chose the direction
> ("source the pipes and rails") after Phase 21 closed. Every structural
> call below is the builder's recommendation, stated as such. If one is
> wrong, say so and this section gets edited.
>
> 1. **THE QUESTION, in one sentence: when every pipeline and overland
>    ceiling is a fetched figure for the right pipe, ending in the right
>    place, which results survive?** Phase 21 made one subtraction the
>    project's biggest number: a closed Hormuz strands the 754 Mt the world
>    needs from the Gulf, less what the two bypass pipelines carry. The
>    ledger side of that subtraction was sourced at M97. The pipeline side
>    has not been looked at since M70.
> 2. **WHAT IS TRUE TODAY, measured at scoping.** The model has 8 pipelines
>    and 5 overland lanes. All 8 pipelines carry a source label, so this is
>    NOT a hunt for missing labels. What the measurement shows instead:
>    - **The two Hormuz bypasses run completely full when the strait
>      shuts** (249.0 of 249.0 and 89.6 of 89.6 Mt). Together they are
>      338.6 Mt, and every tonne of error in them is a tonne of error in
>      the 484 Mt headline. Both figures are NAMEPLATE capacities from one
>      EIA page. M86's rule for gas was that nameplate alone is not usable
>      capacity; the same question has never been asked of these pipes.
>    - **Both bypasses are drawn ending at `oman`.** The real Saudi
>      East-West line ends at Yanbu on the Red Sea, so its oil reaches Asia
>      only through Bab-el-Mandeb and reaches Europe through Suez. The
>      model lets it leave from outside every strait.
>    - **All four Caspian lanes run full in the UNDISTURBED world**, and
>      the Caspian to China pipeline too (17.5 of 17.5). A full lane sets
>      prices. Three of those four ceilings are a sourced total times a
>      share that is `derived` (0.04, 0.38, 0.517).
>    - **Pipes that exist and are not in the model at all**: Iraq to Turkey
>      (Kirkuk to Ceyhan), Iran's line to Jask outside the strait, SUMED
>      across Egypt beside Suez, the Caspian Pipeline Consortium line to
>      the Black Sea, and Trans Mountain to Canada's Pacific coast. These
>      are recollections that such pipes exist; nothing about them is
>      sourced yet.
> 3. **ONE CEILING RULE FOR EVERY PIPE, written before the figures are
>    read.** The builder's proposal: a pipe's ceiling is what an operator or
>    agency says it CAN move in a sustained year. Where only a nameplate
>    is published, the ceiling is the nameplate and the record says so, with
>    the best observed year beside it. Where a source gives usable capacity
>    below nameplate, usable wins. The human can overrule the rule at M99's
>    stop; nobody may bend it for one pipe.
> 4. **A PIPE ENDS WHERE IT ENDS.** If a pipeline's real terminal sits
>    behind a strait the model has, the lane must pass that strait or end at
>    a node that does. This is a change to the lane list, not to the engine.
>    If the right ending needs a NEW NODE (a Red Sea port, say), that is a
>    STOP for the human with the options laid out, because nodes are
>    curation.
> 5. **A MISSING PIPE GOES IN ONLY WITH A SOURCE AND A REASON.** Each of the
>    five in decision 2 is hunted. It is added if a fetched source gives its
>    capacity AND it connects two nodes the model has AND it bypasses or
>    relieves something the model represents. Otherwise it is logged as
>    looked for and left out, with why.
> 6. **OVERLAND LANES: A SHARE IS ARGUED OR REPLACED.** Rail carries far
>    more than oil and grain, so a railway's total needs a share, as a
>    strait's does (M8). Where a source gives the oil or grain tonnage a
>    corridor actually moved, that figure replaces total times share (the
>    Canada lane already works this way). Where none can be found the share
>    stays, labelled `derived`, with its argument. Known disagreement to
>    settle: one Georgia rail figure read 20.6 Mt where the dataset has
>    13.3.
> 7. **PROBE BEFORE WRITING THE DATA, predictions first.** The corrected
>    lanes are built in memory and checked before anything is saved. The
>    prior, stated so it can be wrong: usable bypass capacity is BELOW
>    338.6 Mt, and moving the Saudi line's end to the Red Sea makes it
>    worth less to Asia, so both Hormuz closures strand MORE than today;
>    the 2026 event, which sits on the edge at 1.5 Mt unmet, tips clearly
>    short; the Caspian fixes move Caspian and Chinese prices and no
>    headline; 2022 still strands nobody.
> 8. **THE STOP RULES.** If the corrected baseline goes short, fills a
>    strait or shows a negative oil or gas price, STOP and report. A lane
>    that runs full in the undisturbed world is reported by name every
>    round; whether a full pipe in the baseline is acceptable (a strait is
>    not, by standing rule) is the human's call at M100's stop. A standing
>    finding that goes off trial is restated with its reason in the test.
>    Out of scope: the six straits' own ceilings (four are still
>    `observed_peak`; that is its own phase), sea-lane capacities, gas
>    pipelines (the model ships LNG only), Argentina's silo, Japan's
>    stock.

## 0 — Working agreement (read this first)

The full agreement is in `~/.claude/CLAUDE.md` and the project's
`CLAUDE.md`; both load automatically. Read `BUILDLOG.md` first. Explain each
significant step in a sentence or two; small runnable increments; STOP at
checkpoints; patch gaps with decimal milestones; never rewrite this brief
mid-build. A milestone is done when `tools/run_suite.py` reports a clean
count and `verify.py` passes. The repository is public: fetch before
committing, ask before pushing.

## 1 — What we're building (and why)

A sourced, correctly placed set of pipelines and overland lanes: every
ceiling a fetched figure under one rule, every pipe ending where the real
one does, and the real bypasses that are missing either added or logged as
left out. Then every scorecard regenerated, to see how much of the Hormuz
results rested on 338.6 Mt of bypass that was nameplate and misplaced.
Priority order is the project's own: a correct formulation, honest sourced
data, the structured results, then the screen.

## 2 — Locked-in design decisions

The eight above, plus the standing ones: three commodities; pipelines carry
crude only; `solve()` takes one argument; `VALID_OPS` stays 8; the engine is
not touched (this is a data phase); the baseline stays fed with no strait
full; a source label names only what was fetched this phase; measured
figures are read from the artifact that measured them; the oil, gas and
grain ledgers do not move (their closure tests must pass untouched).

## 3 — Tech stack

Unchanged: Python 3.13 in `.venv`, scipy 1.18.1 (HiGHS), Flask on port
5087. Nothing new to install is expected. Downloaded files go in their own
folder under the phase's staging directory and are read with `python -I`.

## 4 — Milestones

- **M99 — The hunt.** For each of the 8 pipelines, the 5 overland lanes
  and the 5 missing pipes: nameplate, usable capacity if published, the
  best recent year's actual throughput, and where the line physically ends.
  Staged verbatim in `data/m99_staging/`, wired into nothing.
  ✅ *Checkpoint: one table I can read: each lane's ceiling today beside
  what the sources say, where it ends in the model beside where it ends on
  the ground, and a list of what was looked for and not found.*
  **STOP for the human: the ceiling rule, which missing pipes go in, and
  where the Saudi line ends.**
- **M100 — The probe.** `tools/m100_probe.py` builds the corrected lanes
  in memory. Predictions committed first. Baseline health; which lanes run
  full undisturbed; the two Hormuz closures, the 2026 event and 2022,
  before and after; each change scored separately (ceilings alone, endings
  alone, new pipes alone) so no effect hides behind another.
  ✅ *Checkpoint: a before-and-after table of the headlines by cause, and a
  plain verdict on decision 7's prior.* **STOP.**
- **M101 — The data round.** The lanes written into the dataset through
  the builder, reading the staged file. Scorecards archived, expectations
  committed, everything regenerated with `tools/regenerate.py` (about 80
  minutes), what moved scored in `tools/m101_rerun.py`. A test holds each
  bypass ceiling to its staged source and each pipe to its real ending.
  ✅ *Checkpoint: `python -m engine check` lists every pipe with its source
  and its ending, and the round's record shows what moved.* **STOP.**
- **M102 — What the pipes now say.** The findings that moved, restated; the
  README's figures re-read from the scorecards; both Hormuz scenarios
  driven live, with the bypass lanes drawn where they really run.
  ✅ *Checkpoint: a short plain-language list of which results held, which
  changed and why, with the map showing the same numbers.*

**STOP at the end of this phase and wait for confirmation.**

## 5 — Notes / data products

`data/m99_staging/` (every fetched figure with its address and date, and
the looked-for-and-not-found list); `snapshots/pipes_probe.json`;
`snapshots/hardening_m101.json`. Each gets a test that reads the record and
checks it still describes the world. If a new node is added, `XY_X`/`XY_Y`
in `mapview.py` may need widening and the place needs a label position
(the M83 rule).
