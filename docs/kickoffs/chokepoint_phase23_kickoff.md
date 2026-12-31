# Chokepoint — Claude Code Kickoff Prompt
### Phase 23: Freight by cargo

> **Eight decisions, made when this phase was scoped (2026-12-31), all easy
> to change before the build starts.** The human chose the direction
> ("freight by cargo") after Phase 22 closed. Every structural call below is
> the builder's recommendation, stated as such. If one is wrong, say so and
> this section gets edited.
>
> 1. **THE QUESTION, in one sentence: when a tonne of oil, a tonne of gas
>    and a tonne of grain each pay their own sourced freight rate, which
>    results survive?** Since M1 every lane has charged every cargo the same
>    1.0 per tonne per 1,000 km, and a pipeline 0.6 of that. Neither figure
>    has a source. Every other cost in the model is now in sourced dollars a
>    tonne: storage rent, war-risk premiums, stop-prices, canal tolls.
>    Freight is the last one that is not.
> 2. **WHAT IS TRUE TODAY, measured at Phase 22.**
>    - **The gas toll had to be held out.** At the published Suez toll
>      (11.67 a tonne) all 12.4 Mt of Qatari gas left the canal, because
>      11,000 km round Africa costs gas only 11 in the model.
>    - **Panama carries nothing** in an ordinary year, with or without its
>      toll. The real canal carries US gas and grain to Asia.
>    - **Pipes run fuller or emptier than real.** Iraq-Turkey 26.5 Mt
>      against 2.7, Atyrau-Samara 17.5 against 11.1, the Georgian corridor
>      19.0 against about 0; CPC 38.6 against 64.8, Baku-Ceyhan 11.2 against
>      28.2. A pipe's 0.6 discount against sea freight decides all of these.
>    - **Yanbu ships 25 Mt against a real 38**, and Westridge runs full
>      against a real 73%.
>    These are the scorecard for the phase. None of them may be tuned to.
> 3. **ONE RATE PER CARGO, PER TONNE-KILOMETRE, FROM A FETCHED SOURCE.** The
>    builder's proposal: for each cargo a 2025 average freight rate in
>    dollars a tonne on at least two named benchmark routes of different
>    lengths, read from a published assessment (UNCTAD's Review of Maritime
>    Transport, the Baltic Exchange's published indices, the IEA or EIA for
>    LNG shipping), divided by the route's distance as `searoute` measures
>    it. Two routes, so that a fixed cost per voyage (loading, port time)
>    can be told from the cost per kilometre. If the two routes disagree by
>    more than a third on a per-kilometre basis, the rate has a fixed part
>    and the human chooses at M103's stop whether the model carries one.
>    For pipelines and rail: a published tariff where one exists; where none
>    does, the 0.6 stays, labelled `recollection`, and is swept.
>    The builder's memory says gas costs several times what oil does per
>    tonne-kilometre and grain sits between. That is a recollection and a
>    prior, not a figure.
> 4. **THIS IS AN ENGINE CHANGE, AND A SMALL ONE.** A lane has one `cost`
>    today. The proposal: the dataset carries a `freight` block (cargo ->
>    dollars per tonne per 1,000 km, by mode), the builder writes each
>    lane's cost PER CARGO from it, and the solver reads a lane's cost for
>    the cargo it is pricing, through one function, as `lane_toll` already
>    does for tolls. A world with no per-cargo cost is the old world,
>    BIT-EXACT, proved by a zero-difference snapshot before any data moves.
>    `solve()` keeps one argument; `VALID_OPS` stays 8.
> 5. **EVERYTHING THAT PRICES A LANE MUST CHANGE TOGETHER.** `cheapest_route`,
>    the hand check, `tools/m62_ownership.py`, the flow records' `cost`, and
>    any tool that reads `e.cost`. M101 found the test suite's own flattener
>    had dropped the tolls; the same audit is repeated here, with a test
>    that every place a World is built carries the new field.
> 6. **PROBE BEFORE WRITING THE DATA, predictions first.** The sourced rates
>    are applied in memory. The prior, stated so it can be wrong: gas gets
>    dearer to move, so (a) the gas toll can be charged and Qatari gas stays
>    in Suez; (b) Panama starts carrying US gas to Asia; (c) every gas price
>    spreads further apart by distance and the implied fear MOVES, because
>    it is a rent-against-value threshold and delivered value changes;
>    (d) the oil results (399 Mt stranded, the bypass at its ceilings) do
>    not move, because they are set by ceilings and not by cost; (e) the
>    pipes' gaps against 2025 narrow only if a pipeline tariff is found.
> 7. **THE GAS TOLL GOES IN WITH THE GAS RATE, OR NOT AT ALL.** If the probe
>    shows gas staying in the canal at its published toll, the toll is
>    charged in the same data round and its hold-out note is removed. If
>    gas still leaves, the toll stays out, and the reason is reported. The
>    empty return leg (not charged since M101) is asked again here, because
>    a freight rate for a round voyage already contains it.
> 8. **THE STOP RULES.** If the re-priced baseline goes short, fills a
>    strait, or shows a negative oil or gas price, STOP and report. Any lane
>    that runs full in the undisturbed world is reported by name. A standing
>    finding that goes off trial is restated with its reason in the test.
>    This round re-prices every lane, so MORE pinned figures will move than
>    in any round since M97: each is read before it is re-pinned.
>    Out of scope: pipe and terminal ceilings (Phase 22's, unless a tariff
>    hunt shows one is wrong), the three unhunted pipes and rail lanes, the
>    straits' own ceilings, the transshipment charge (noted if a source for
>    it turns up, not hunted), Japan's stock, a fourth commodity.

## 0 — Working agreement (read this first)

The full agreement is in `~/.claude/CLAUDE.md` and the project's
`CLAUDE.md`; both load automatically. Read `BUILDLOG.md` first. Explain each
significant step in a sentence or two; small runnable increments; STOP at
checkpoints; patch gaps with decimal milestones; never rewrite this brief
mid-build. A milestone is done when `tools/run_suite.py` reports a clean
count and `verify.py` passes. The repository is public: fetch before
committing, ask before pushing.

## 1 — What we're building (and why)

A sourced freight rate for each cargo and each mode, in the same dollars a
tonne as every other cost in the model, and the small engine change that
lets a lane charge each cargo its own. Then every scorecard regenerated, to
see which results rested on gas, oil and grain all sailing at one invented
price. Priority order is the project's own: a correct formulation, honest
sourced data, the structured results, then the screen.

## 2 — Locked-in design decisions

The eight above, plus the standing ones: three commodities; pipelines carry
crude only; `solve()` takes one argument; `VALID_OPS` stays 8; the baseline
stays fed with no strait full; a source label names only what was fetched
this phase, and only a `fetched` source may enter the dataset; measured
figures are read from the artifact that measured them; the oil, gas and
grain ledgers and every ceiling do not move (their tests must pass
untouched); a prediction is committed before the run that tests it.

## 3 — Tech stack

Unchanged: Python 3.13 in `.venv`, scipy 1.18.1 (HiGHS), Flask on port
5087. Nothing new to install is expected. Downloaded files go in their own
folder under the phase's staging directory and are read with `python -I`.

## 4 — Milestones

- **M103 — The hunt.** For crude tankers, LNG carriers and dry bulk
  carriers: 2025 average freight in dollars a tonne on at least two
  benchmark routes each, with the route, the ship size and the source's own
  unit kept visible (Worldscale, dollars a day, dollars per million Btu are
  all traps, and each conversion is written out). For pipelines and rail:
  any published tariff. Staged verbatim in `data/m103_staging/`, wired into
  nothing.
  ✅ *Checkpoint: one table I can read: for each cargo, the routes, the
  sourced dollars a tonne, the distance, the rate per 1,000 km it implies
  beside today's 1.0, whether the two routes agree, and a list of what was
  looked for and not found.*
  **STOP for the human: the rate rule (one rate, or a fixed part plus a
  rate), which year, and what pipelines pay where no tariff was found.**
- **M104 — The probe.** `tools/m104_probe.py` re-prices every lane in
  memory. Predictions committed first. Baseline health; the Phase 22
  scorecard (Yanbu, Panama, each pipe, Westridge against 2025); gas through
  Suez with its toll charged; both Hormuz closures, the 2026 event, the
  Suez and Black Sea closures and 2022, before and after; each change
  scored separately (gas rate alone, grain alone, oil alone, pipes alone,
  the gas toll alone).
  ✅ *Checkpoint: a before-and-after table by cause, and a plain verdict on
  decision 6's prior.* **STOP for the human: whether the rates go in, and
  whether the gas toll goes in with them.**
- **M105 — The engine step and the data round.** Per-cargo lane cost in the
  loader and solver behind one function, proved bit-exact on the old
  dataset first; the decision 5 audit, with its test. Then the rates
  written through the builder from the staged file, scorecards archived,
  expectations committed, everything regenerated with `tools/regenerate.py`
  (about 80 minutes), what moved scored in `tools/m105_rerun.py`. A test
  holds each rate to its staged source.
  ✅ *Checkpoint: `python -m engine check` prints the freight table with
  its sources, and the round's record shows what moved.* **STOP.**
- **M106 — What freight now says.** The findings that moved, restated; the
  README's figures re-read from the scorecards; the gas lanes through Suez
  and Panama driven live on the page.
  ✅ *Checkpoint: a short plain-language list of which results held, which
  changed and why, with the map showing the same numbers.*

**STOP at the end of this phase and wait for confirmation.**

## 5 — Notes / data products

`data/m103_staging/` (every fetched rate with its address, date, unit and
conversion, and the looked-for-and-not-found list);
`snapshots/freight_probe.json`; `snapshots/hardening_m105.json`. Each gets a
test that reads the record and checks it still describes the world. The
freight table is dataset state with a clean accessor, as `canal_tolls` is;
the view model shows a lane's cost per cargo wherever it shows a lane's
cost today.
