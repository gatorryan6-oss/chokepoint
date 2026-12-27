# Chokepoint — Claude Code Kickoff Prompt
### Phase 20: Grain for the rest of the world

> **Eight decisions, made when this phase was scoped (2026-12-27), all easy
> to change before the build starts.** The human chose the direction
> ("grain for the rest of the world") after Phase 19 closed. Every
> structural call below is the builder's recommendation, stated as such. If
> one is wrong, say so and this section gets edited.
>
> 1. **THE QUESTION, in one sentence: when every big grain grower has its
>    own harvest and its own silo, does the US silo stop doing the whole
>    world's job?** Today only the US has a harvest season and a silo that
>    fills and empties. Every other grower produces the same amount every
>    month. M32 scored the US cycle against observed stocks: the low point
>    lands in the right month, but the model's silo empties 34% too deep in
>    summer, and M32 said why: one silo is bridging everyone's harvest. That
>    explanation has never been tested. This phase tests it.
> 2. **A NODE GETS A SEASON ONLY WITH BOTH HALVES SOURCED.** A harvest shape
>    without a silo starves the baseline (M31 measured it), and a silo
>    without a harvest shape has nothing to do. So a grower gets a season
>    only when this phase fetches (i) its harvest calendar and (ii) at least
>    one stock reading inside the year, not just the year-end figure. A
>    grower with only one half stays flat, and the notes say which half was
>    missing.
> 3. **THE CANDIDATES, by size, and what is already in hand.** China 448 Mt,
>    EU 185, India 173, Brazil 139, Russia 106, Argentina 76, Ukraine 57,
>    Canada 52, Australia 28, and the smaller ones after. M28 staged harvest
>    calendars for all ten big growers; four of them (Ukraine, Brazil,
>    Canada, Australia) are flagged as recollection and must be fetched
>    before use. No within-year stock series is in hand for anyone but the
>    US. Where to look is a list of leads, NOT sources, until fetched:
>    national statistics offices' quarterly or monthly grain stocks, and the
>    USDA and AMIS crop calendars.
> 4. **WHEAT AND CORN ARE BLENDED, as the US already is.** The model has one
>    commodity called grain. Wheat and corn are harvested months apart, so a
>    node's shape is the two calendars weighted by that node's own sourced
>    wheat and corn tonnes. M28 found this the hard way for the US.
> 5. **EVERY NEW SILO IS A CYCLE STORE, opening at a sourced or interpolated
>    1 January level, capped at the observed peak.** That is exactly how
>    M31 built the US silo, including its lesson: open at the peak and
>    December starves beside a full silo. Where the 1 January level must be
>    interpolated between two readings, the note says so. The carrying cost
>    stays the one sourced figure the dataset has ($18.90 a tonne-year, a US
>    figure); using it abroad is an assumption and is written down as one.
> 6. **PROBE BEFORE WRITING THE DATA, predictions first.** M92 builds the
>    seasonal world in memory (profiles and stores are data, so the engine
>    is untouched) and checks it before anything is saved: is every month
>    still fed, does any strait fill, does any price go negative, and what
>    happens to the US silo's score. Predictions are committed before the
>    tool exists.
> 7. **THE PRIOR, stated so it can be wrong: the US summer gap shrinks, but
>    not to zero.** The southern growers (Brazil, Argentina, Australia,
>    South Africa) harvest in the northern off-season, which is the tonnage
>    the US silo is covering now. But China, the EU and India harvest in the
>    same half-year as the US, and China publishes no stock series at all,
>    so the biggest grower may have to stay flat. A smaller gap is the
>    phase's success. A gap that stays or grows is its finding, and nothing
>    is tuned to close it.
> 8. **THE SMALL FIGURES RIDE ALONG, AND THE STOP RULES.** Eight grain
>    consumption figures are still recollections (Iraq, the UAE, Kuwait,
>    Qatar, Oman, Venezuela, the Caspian node, Australia: 22.8 Mt together).
>    M91 fetches them from the same USDA table the rest came from. If the
>    seasonal baseline goes short, saturates a strait or shows a negative
>    price, STOP and report: the fix is a curation question for the human,
>    never a figure nudged until the symptom stops.

## 0 — Working agreement (read this first)

The full agreement is in `~/.claude/CLAUDE.md` and the project's
`CLAUDE.md`; both load automatically. Read `BUILDLOG.md` first. Explain each
significant step in a sentence or two; small runnable increments; STOP at
checkpoints; patch gaps with decimal milestones; never rewrite this brief
mid-build. A milestone is done when `tools/run_suite.py` reports a clean
count and `verify.py` passes. The repository is public: fetch before
committing, ask before pushing.

## 1 — What we're building (and why)

Harvest seasons and working silos for the world's grain growers outside the
US, each from a fetched source, and one experiment on top: does the model's
US grain cycle get closer to the observed one when the rest of the world
carries its own harvests? Grain is a third of the model and has had no
attention since Phase 6. Priority order is the project's own: a correct
formulation, honest sourced data, the structured results, then the screen.

## 2 — Locked-in design decisions

The eight above, plus the standing ones: three commodities; `solve()` takes
one argument; `VALID_OPS` stays 8 (a season is data, not a shock); a
profile's mean is exactly 1 and the loader rejects anything else; the annual
figures keep their meaning; the baseline must stay fed, unsaturated and
periodic; a source label names only what was fetched this phase; measured
figures are read from the artifact that measured them.

## 3 — Tech stack

Unchanged: Python 3.13 in `.venv`, scipy 1.18.1 (HiGHS), Flask on port
5087. Nothing new to install is expected. Downloaded files go in their own
folder under the phase's staging directory and are read with `python -I`.

## 4 — Milestones

- **M91 — The hunt.** Fetch, per candidate grower: the harvest calendar
  (replacing the four recollections), and any stock reading inside the
  year. Fetch the eight small consumption figures. Stage everything
  verbatim in `data/m91_staging/`, wired into nothing.
  ✅ *Checkpoint: one table I can read: each grower, harvest shape found or
  not, stock readings found or not, so which growers qualify.*
  **STOP for the human: which growers get a season.**
- **M92 — The probe.** `tools/m92_probe.py`, `snapshots/grain_probe.json`.
  Predictions committed first. The seasonal world built in memory for the
  chosen growers. Baseline health month by month; the US silo's score
  against M32's; each new silo's path; what the bill and prices do.
  ✅ *Checkpoint: a before-and-after table of the US silo against observed
  stocks, and a plain verdict on decision 1.* **STOP.**
- **M93 — The data round.** Profiles, silos and the eight small figures
  written into the dataset. Scorecards archived, expectations committed,
  everything regenerated (about 46 minutes), what moved scored.
  ✅ *Checkpoint: `python -m engine.solve` shows the new silos cycling, and
  the round's record shows what moved and what did not.* **STOP.**
- **M94 — The backtest, and the calendar's payoff for grain.** Every new
  silo scored against its own observed readings, the way M32 scored the US.
  Then one sweep: the same Black Sea closure landed in each month of the
  year, to see how much the harvest calendar changes what it costs.
  ✅ *Checkpoint: a scorecard per silo, the sweep as a twelve-row table, and
  the seasons visible on the map's scrubber, driven live.*

**STOP at the end of this phase and wait for confirmation.**

## 5 — Notes / data products

`data/m91_staging/` (every fetched calendar and stock reading, with its
address and the date fetched, and a list of what was looked for and not
found); `snapshots/grain_probe.json`; the extended
`snapshots/seasons_scorecard.json` (one block per silo, added beside the US
block, never replacing it); `snapshots/grain_window_sweep.json`. Each gets a
test that reads the record and checks it still describes the world.
