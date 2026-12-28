# Chokepoint — Claude Code Kickoff Prompt
### Phase 21: The oil ledger

> **Eight decisions, made when this phase was scoped (2026-12-27), all easy
> to change before the build starts.** The human chose the direction ("close
> the oil ledger") after Phase 20 closed. Every structural call below is the
> builder's recommendation, stated as such. If one is wrong, say so and this
> section gets edited.
>
> 1. **THE QUESTION, in one sentence: when oil's supply, demand and spare
>    capacity all come from fetched tables that agree with each other, which
>    of the project's oil results survive?** Gas got this treatment at M86
>    and grain at M93. Both times the headline results moved, because spare
>    supply that no source accounted for had been quietly doing work. Oil is
>    the biggest cargo, sits under most of the headline results, and has
>    never been checked.
> 2. **WHAT IS WRONG TODAY, measured at scoping.** Every oil consumption
>    figure in the dataset is labelled `derived`. Each one is a country's
>    use of ALL petroleum liquids multiplied by one world ratio (0.7587,
>    world crude output over world liquids use). So no country's crude
>    demand is its own measured number. Production capacity adds to 3,752 Mt
>    a year against 3,503 Mt consumed: 249 Mt of spare oil, 7% of demand,
>    that no source accounts for. It sits wherever the old production
>    figures happen to exceed scaled demand.
> 3. **CRUDE DEMAND IS WHAT REFINERIES TAKE IN.** The model ships crude, and
>    crude goes to refineries, so a country's crude demand is its refinery
>    intake of crude, not its use of petrol and diesel. A country that
>    imports its fuel ready-made has small crude demand however much fuel it
>    burns. This replaces the one-ratio scaling, and it is the phase's one
>    change of definition. The model still carries no refined products, and
>    the notes will say so.
> 4. **ONE YEAR, ONE FAMILY OF TABLES, NETTED TO THE MODELLED WORLD.** The
>    method is M86's and M93's: production, refinery intake and trade from
>    tables that reconcile with each other, with the countries the model
>    omits taken out of both sides, so that modelled demand is what modelled
>    producers can actually serve. Both sides move together in one commit.
>    Moving one side alone is what broke gas twice.
> 5. **SPARE CAPACITY IS A SOURCED NUMBER WITH A RULE, as gas's is.** After
>    netting, the only oil that may exceed demand is spare production
>    capacity that a source names (mostly the Gulf producers), plus sourced
>    stock build if the year had one. One rule for every producer, written
>    down before the figures are read. If no source for spare capacity can
>    be fetched, that is a STOP for the human, not a guess.
> 6. **WHERE TO LOOK: leads, NOT sources, until fetched.** JODI Oil
>    (country-level production, refinery intake, imports, exports and stocks
>    by month); EIA international data (already the source of the production
>    figures); the Energy Institute Statistical Review (trade between
>    regions); EIA and IEA statements of OPEC spare capacity. Whichever is
>    fetched and read is cited; anything recalled is labelled recollection.
> 7. **PROBE BEFORE WRITING THE DATA, predictions first.** The netted world
>    is built in memory and checked before anything is saved: every month
>    fed, no strait full, no negative price, and what each oil headline
>    does. The prior, stated so it can be wrong: spare oil shrinks from 249
>    Mt to well under half of that; the Hormuz closures get WORSE (more
>    unmet demand, less spare oil to fall back on); the 2022 embargo may
>    stop being a pure reroute and strand some demand, which would change
>    what three backtests have said about it.
> 8. **THE STOP RULES.** If the netted baseline goes short, fills a strait or
>    shows a negative price, STOP and report: the fix is a curation question
>    for the human, never a figure nudged until the symptom stops. If a
>    standing identity or finding goes off trial on the new world, it is
>    restated with its reason in the test, as at M86, never silently
>    loosened. Out of scope: the overland rail ceilings (the Georgia lane
>    that carries more crude than the whole railway), Argentina's silo, and
>    Japan's unexplained stock. Each is logged and waits.

## 0 — Working agreement (read this first)

The full agreement is in `~/.claude/CLAUDE.md` and the project's
`CLAUDE.md`; both load automatically. Read `BUILDLOG.md` first. Explain each
significant step in a sentence or two; small runnable increments; STOP at
checkpoints; patch gaps with decimal milestones; never rewrite this brief
mid-build. A milestone is done when `tools/run_suite.py` reports a clean
count and `verify.py` passes. The repository is public: fetch before
committing, ask before pushing.

## 1 — What we're building (and why)

A closed, sourced ledger for crude oil: every production, demand and spare
capacity figure from fetched tables that agree with each other, netted to
the countries the model has. Then every scorecard regenerated on it, to see
which oil results were real and which were leaning on spare oil nobody
sourced. Priority order is the project's own: a correct formulation, honest
sourced data, the structured results, then the screen.

## 2 — Locked-in design decisions

The eight above, plus the standing ones: three commodities; `solve()` takes
one argument; `VALID_OPS` stays 8; the engine is not touched (this is a data
phase); the baseline must stay fed, unsaturated and free of negative oil
prices; a source label names only what was fetched this phase; measured
figures are read from the artifact that measured them; tranche shares and
stop-prices keep their values and labels (only the tonnes under them move).

## 3 — Tech stack

Unchanged: Python 3.13 in `.venv`, scipy 1.18.1 (HiGHS), Flask on port
5087. Nothing new to install is expected. Downloaded files go in their own
folder under the phase's staging directory and are read with `python -I`.

## 4 — Milestones

- **M95 — The hunt.** Fetch, for every modelled country and for the world:
  crude production, refinery intake, crude imports and exports, and any
  statement of spare production capacity. Stage everything verbatim in
  `data/m95_staging/`, wired into nothing. Check that the tables agree with
  each other before trusting any of them.
  ✅ *Checkpoint: one table I can read: each node's crude production,
  intake and net trade from the source, beside what the dataset carries
  today, and how far the source's own world totals are from balancing.*
  **STOP for the human: which source, which year, and the spare-capacity
  rule.**
- **M96 — The netting and the probe.** `tools/m96_net.py` nets the ledger
  to the modelled world; `tools/m96_probe.py` builds that world in memory.
  Predictions committed first. Baseline health month by month; what the
  bill, the prices and each oil headline do (the two Hormuz closures, the
  2026 backtest, the 2022 embargo and release).
  ✅ *Checkpoint: a before-and-after table of the oil headlines, and a plain
  verdict on decision 7's prior.* **STOP.**
- **M97 — The data round.** The netted figures written into the dataset
  through the builder, reading the staged file. Scorecards archived,
  expectations committed, everything regenerated with
  `tools/regenerate.py` (about 80 minutes), what moved scored in
  `tools/m97_rerun.py`. A test holds the oil ledger closed, as the gas and
  grain tests do.
  ✅ *Checkpoint: `python -m engine check` shows the oil ledger balancing to
  its sourced spare, and the round's record shows what moved and what did
  not.* **STOP.**
- **M98 — What oil now says.** The findings that moved, restated: each
  identity that went off trial gets its reason in its test; the README's
  quoted figures are re-read from the scorecards; the two Hormuz scenarios
  and the 2022 backtest are driven live on the map.
  ✅ *Checkpoint: a short plain-language list of which oil results held,
  which changed and why, with the map showing the same numbers.*

**STOP at the end of this phase and wait for confirmation.**

## 5 — Notes / data products

`data/m95_staging/` (every fetched table with its address and the date
fetched, and a list of what was looked for and not found);
`data/m96_staging/` (the netted ledger the builder reads, never retyped);
`snapshots/oil_probe.json`; `snapshots/hardening_m97.json`. Each gets a test
that reads the record and checks it still describes the world.
