# Chokepoint — Claude Code Kickoff Prompt
### Phase 15: Data hardening round 4 — the price of the last tonne, and the figures the census says are load-bearing

> **Nine decisions, made when this phase was scoped (2026-10-20), all
> easy to change before the build starts.** The human chose this phase
> from a four-option hand — over risk aversion and the objective,
> dreading two things at once, and floating storage — with one letter:
> "a". No interview followed, so every structural call below is the
> builder's recommendation, stated as such. If a decision is wrong, say
> so and this section gets edited — nothing below survives it unchanged.
>
> 1. **THE HEADLINE IS THE CRUDE CORE'S STOP-PRICE, and the honest
>    expected outcome is a BAND, not a figure.** The leverage census
>    (`snapshots/leverage_census.json`, re-aimed at M64 at three worlds)
>    ranks 77 recollection leaves, and the top fifteen of twenty are one
>    decision copied 31 times: the crude `inelastic core` tranche value,
>    **1,000/t, recollection**, carried by every crude consumer since
>    M19.5 — leverage 17.5k–18.4k per node, **18,491.23 as a group**,
>    and ONLY in `hormuz_closed` (baseline 0.00, `hormuz_2026` 0.00).
>    That is M64's durable finding — a stop-price is load-bearing only
>    in a shock deep enough to reach its tranche — and it is also this
>    phase's honesty clause: the number prices the severe case and
>    nothing else. DATA_NOTES M19.5 already says the decisive thing:
>    *where the core actually stops has NEVER been observed.* What IS
>    sourced is a FLOOR — the world bought MORE crude at ~$815/t
>    delivered for three straight years (2011–2013, `eia_tie_4550`,
>    `eia_tie_9530`, `eia_brent_annual`) — and a confounded hint of
>    where it bends (−0.6% / −1.7% in 2008–09, with a financial crisis
>    on top of the price, `eia_perf_profiles`). So the deliverable this
>    phase can honestly land is **a sourced band — a floor the record
>    proves and a ceiling the record bounds — and a SWEEP across it of
>    every published figure that rests on the value**, with the carried
>    value either kept at 1,000 (recollection, now bracketed and said
>    so) or moved to a sourced anchor by the human's choice at the M69
>    stop. A ceiling candidate the hunt should try, named here as a
>    candidate and NOT as a fact: the price at which world oil spending
>    would exceed the highest share of world GDP it has ever reached
>    (sourced inputs — EIA consumption, World Bank GDP, the 1980 and 2008
>    peaks — and a DERIVED label on the result). **A core value is
>    carried only from a directly-fetched document; a band is reported
>    as a sweep; nothing in between.** The "per-buyer stop-prices"
>    deferred item folds in here: the core is ONE GLOBAL block because
>    its anchors are world-level, and it stays one unless a source
>    differentiates nations — expected: none, and that is written down.
> 2. **SUSPECTED DATA BUG, found at scoping, verify FIRST.**
>    `united_kingdom.production.crude_oil` and
>    `india.production.crude_oil` carry the IDENTICAL recollection,
>    34.8568 Mt/yr (`data/world.json` lines 2050 and 4016). Two
>    countries with different fields producing the same figure to four
>    decimals is a copied value, not a coincidence — the Phase 12
>    precedent is the OECD Europe double count, which the review found
>    and M56 confirmed. Both rank in the census (6,935.63 and 6,917.04),
>    so whichever one is wrong is load-bearing. M69 settles it from a
>    source before anything else is staged; if neither figure can be
>    sourced, the duplication is recorded on both leaves' faces.
> 3. **THE PRODUCTION BLOCK IS THE SECOND HEADLINE, on the CRUDE-ONLY
>    MEASURE.** `norway.production.crude_oil` (89.6317, recollection) is
>    the highest non-tranche leaf at **17,817.50**, one of 21 leaves
>    that rank in all three worlds (128.45 / 13,607.88 / 17,817.50,
>    monotone in severity — what a load-bearing production figure looks
>    like); then argentina 7,829, the UK 6,936, india 6,917, australia
>    2,988, europe_med 1,990, turkey 992, ukraine 496. M58's hunt list
>    carried this block as item 2 and recorded WHY it is still
>    remembered: STEO Table 3d folds every one of them into "Non-OPEC+
>    excluding United States"; EIA's International Energy Statistics
>    changed its series addressing (M9's ids return empty — re-open it
>    ONLY by capturing a live request from the page with one country
>    selected, as M56 instructed); and the Energy Institute's workbook
>    is crude+NGL, the M1 measure trap, and is NOT used. **This round
>    goes to the governments first**: the producers' own statistical
>    agencies publish crude-only monthly production (Norway's and the
>    UK's regulators, India's petroleum statistics office, Argentina's
>    energy secretariat's open data, Australia's petroleum statistics,
>    Türkiye's regulator) — named here from recollection as PLACES TO
>    LOOK, never as sources. Every figure lands with its measure written
>    down before use: crude oil INCLUDING lease condensate, EXCLUDING
>    NGLs — the dataset's own M1 definition. A figure that lands BELOW
>    today's baseline flow is a RE-BASELINE under the M6/M10 rule, and a
>    shortage appearing in the baseline is an origin–destination error
>    to reconcile, never a figure to raise (M9.5).
> 4. **THE LNG SET rides in the same round, three items, one rule
>    each.** (i) The four `switchable` stop-prices (303.01/t = ~$6/MMBtu
>    × 50.50, recollection — "no gas-to-coal parity document was
>    retrievable", M16) rank 752–1,510 each and **4,059.66 as a group,
>    identical under both shocks** (M64: LNG shortage is 66.99 Mt in
>    both, so severity buys nothing on that channel). Retry the hunt
>    for a sourced gas-to-coal switching price; the fallback is M16's
>    (iii), stated again. (ii) **The ten LNG opening levels.** Twelve
>    LNG stores carry GIIGNL capacities; only japan's and korea's
>    carry sourced JODI openings; the other ten open EMPTY as "spare
>    capacity" — a curation M60 measured changes WHICH tank holds the
>    precaution and never HOW MUCH (12.537 Mt either way), so this buys
>    realism in the dataset, not a different answer, and the spec says
>    so. Hunt at the dataset's December 2025 basis: JODI gas for the
>    nations it covers, and the European terminal-inventory registry
>    industry publishes daily (named from recollection; the hunt
>    decides) for europe_nw, europe_med and the UK. An opening that
>    lands becomes a FLOOR store's opening under M24's rule, which
>    FREEZES that stock — so a sourced opening at a floor store raises
>    the carrying charge by exactly opening × $207.06/t-yr and moves no
>    flow, and M70 measures that prediction. (iii) **Argentina's missing
>    tank**: it consumes 0.7495 Mt/yr of LNG (recollection) and has no
>    store (M61's count correction). If GIIGNL 2026 — parsed whole at
>    M28 — lists Argentine storage, it enters at the same 0.42 t/m³ band
>    bottom as the other twelve; the measure rule in LNG costume: a
>    STORAGE capacity, never a regasification or send-out rate. If it
>    lists none, argentina stays tankless with the reason on its face.
>    The LNG consumption recollections (turkey 11.24, brazil, mexico,
>    argentina) are hunted in passing, and **the balance must still
>    reconcile to `eia_lng_2025`'s world total within 0.5%** —
>    a changed consumption figure moves the identity, and the
>    reconciliation is re-run before the figure is carried, never after.
> 5. **THE OVERLAND SHARE IS A CURATION DECISION, and this round puts
>    the data in front of it.** M59 capped all five overland corridors
>    from sourced throughput and left four at `modelled_share` 1.0 —
>    crude and grain may use the whole corridor, which overstates their
>    access and is written at each edge. M8's `capacity_real ×
>    modelled_share` is the pattern; the share is argued per edge, as
>    M8's were. M69 hunts a COMMODITY SPLIT per corridor (operator or
>    border-crossing statistics by commodity; the Canada–US lane is
>    already commodity-matched and needs nothing) and brings what it
>    finds to the STOP: a sourced split becomes the share with its
>    provenance; an unsourced one is a choice for the human, never
>    narrowed silently; and **the set rule survives — if shares move,
>    they move as a set and re-baseline once** (the M58.9 lesson: a
>    partial constraint is a different error, not a partial fix).
> 6. **THE CENSUS COMES FIRST AND IS RE-CONFIRMED, not re-read.** The
>    world has not changed since M64 generated it, so `python
>    tools/m56_leverage.py --survey` and a fresh census should reproduce
>    it to the digit — cheap, and it is M64's second rule: something has
>    to check that the artifact still means what it says. The census is
>    re-run at M71 on the hardened world and the two rankings compared:
>    a figure that was load-bearing and is now sourced should have LEFT
>    the list, and a figure that became load-bearing is a finding.
> 7. **THE SWEEP IS A NEW DATA PRODUCT, and it is what makes a band
>    honest.** For every published headline that rests on a stop-price —
>    M67's 6,869.99 one-month-short regret and its 23-to-1 asymmetry,
>    M62's 514.76 pooling premium, M40's implied fear (0.17358), the
>    `hormuz_closed` bill and unmet, M64's own census — M71 re-measures
>    at the band's floor and ceiling and reports "this figure is X at the
>    floor and Y at the ceiling" beside its carried value. A headline
>    that does not move across the band is robust and says so; one that
>    moves a lot is bracketed, not falsified. Nothing is re-tuned to land
>    inside a band.
> 8. **NO CONSOLE MILESTONE, NO ENGINE MILESTONE** (the Phase 12
>    precedent). Everything here is data; the panels already reveal
>    stores, lanes and tranches from the view model. The live drive folds
>    into the M70 and M71 checkpoints. Deliberately NOT in scope: the
>    regret-on-screen console item M68 offered (still offered, still
>    deferred); every mechanism item (risk aversion and the objective,
>    dreading two things at once, floating storage, revisions before a
>    believed end); new nodes; and any change to `VALID_OPS` (8) or
>    `solve()`'s one argument.
> 9. **PINS MOVE WITH REASONING IN PLACE, AND TWO TRIPWIRES ARE
>    STOP-AND-REPORT, never bands to widen.** `test_shock.py`'s 983.2133
>    cut-off price is literally 0.93 × 1,000 + 0.07 × 760.19 and moves
>    arithmetically if the core value moves — re-pinned with the sum
>    shown, the M31/M53 pattern. Two guards are different in kind: M67's
>    like-with-like tripwire (honest twin +299.05 against the
>    believed-window −977.98, opposite signs, > 500 apart) and M61's
>    location guard (pinning japan's LNG costs EXACTLY 0.0). If the data
>    makes either fire, the retired sentence is back on trial — STOP and
>    report, do not re-pin the number. The loader's own rule is a third:
>    tranche values must stay strictly DESCENDING, so a core value that
>    lands at or below the 760.19 margin is not carried — it means the
>    margin's derivation is wrong too, and that is reported.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M69.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 15 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 14's state — M64
through M68.5 committed (`bf12658`), the full suite green (346 passed,
5 skipped), `verify.py --restart` PASS — and lead with anything logged
as an open bug. As of this writing there are none; the standing
awareness items are the kink degeneracy (inherent, pinned,
`verify_prices` the referee), the headless-capture floor (~500px, M45),
M24's `freight_before` in the view model (subtracts the shocked world's
carry from the baseline bill; not on screen; logged at M68, untouched),
and the M68 offer of the regret on screen (deferred, not struck).

**Three operational rules this phase inherits, all measured, none
optional.** Run everything under `.venv\Scripts\python.exe` — bare
`python` on this machine is the system interpreter with scipy 1.18.0,
not the venv's 1.18.1. Launch the full suite DETACHED with a completion
marker (it took 5 min 18 s and 10 min 39 s on consecutive runs the same
day; neither figure is "the" duration), never edit the tree under it,
and run `verify.py` AFTER it on an idle machine (M64's thin startup
margin). And the M62.5 rule, both halves: a figure that was measured
belongs to the artifact that measured it, every consumer reads it from
there, and something has to check that the artifact still means what it
says — this phase's census re-confirmation is that check.

**The probe-first rule applies in its DATA form.** Nothing here touches
a formulation, so the danger is not a wrong LP but a wrong MEASURE. The
project has hit the measure trap eight times — crude vs total liquids,
dry gas vs LNG, Suez net tonnage, STEO's "and other liquids",
underground vs terminal storage, crude-equivalent emergency stock, the
ESPO trunk vs its China spur, and RZD's border-crossings-plus-ports —
and every one was caught by writing down what a figure counts BEFORE
using it. This round's own traps are named in decisions 3 and 4: crude
with lease condensate and without NGLs; tank storage and never send-out;
a stop-price that is observed and never one that is inferred.

## 1 — What we're building (and why)

Every shortage cost this project has published since Phase 4 — the
overshoot, the pooling premium, the implied fear, the 23-to-1 asymmetry
of duration ignorance — prices unserved crude at a willingness to pay
that nobody has ever observed, written down at M19.5 as the old uniform
penalty so the relabelling would be visible as exactly that. The
leverage census, re-aimed at M64 precisely so this round could be aimed,
now says that figure is the most load-bearing unsourced number in the
model by a wide margin, and that the second block is remembered crude
production for eight countries, one of them apparently a copy of
another. This phase hardens both, re-reconciles what it touches, re-
freezes the baseline, re-runs every instrument the project has built,
and — because the headline figure may be bounded rather than found —
reports every published headline across the sourced band so that each
scorecard says how much of its number is data and how much is the
remembered placeholder. Success is specific: the census re-confirmed
and, after the data, re-ranked with the sourced figures gone from the
top; the crude core carried from a document or bracketed by one, never
by recollection alone; the production block on the crude-only measure
with its provenance, the duplicate resolved; the LNG stores' openings
sourced where the record allows and the LNG balance still within 0.5%
of `eia_lng_2025`; the overland shares decided by the human off a
table; the baseline still feeding itself, nothing saturating,
stationary; every direction test re-armed; and the sweep committed.
Priorities unchanged: correct LP > honest data > structured products >
map UI.

## 2 — Locked-in design decisions

- **The stop-price rule (decision 1), as data and as a test.** A
  tranche value may carry `src: <document>` only if that document was
  fetched directly and states the figure or the two inputs it is
  derived from (then `derived`, with both inputs cited on the leaf). A
  band lives beside the leaf as `band: {floor, ceiling, floor_src,
  ceiling_src, note}` — a new optional field the loader accepts and
  ignores for solving — so the sweep reads it from the data, not from a
  tool's constant. `test_a_banded_value_sits_inside_its_band` asserts
  every carried value with a band is inside it, and that the floor is
  the sourced 2011–2013 figure already in the registry, not a
  recollection restated. The crude core stays ONE global block unless a
  source differentiates nations.
- **The production rule (decision 3).** A sourced crude-only figure
  replaces the recollection in `tools/build_world.py` with its registry
  entry stating the measure; a figure available only on a
  crude+NGL or total-liquids basis is NOT carried and the refusal is
  recorded with the figure seen, so the next round does not re-fetch
  it. `oil_annual_mt()` keeps an operator's native unit in `original`.
  The duplicate (decision 2) is resolved before any production figure
  is staged, and the resolution is a row in the memo.
- **The LNG rules (decision 4).** An opening level lands only at the
  December 2025 basis (state the month actually used and the gap, as
  M24 did); a floor store with a sourced opening keeps `capacity` from
  GIIGNL and gains an `opening` whose freeze is PREDICTED (+opening ×
  carry on the bill, zero flow moved) and MEASURED at M70. A new store
  needs a storage capacity, never a send-out rate; argentina's tank is
  carried or refused with the reason on its face. **The LNG balance
  test (M9.5) is the gate**: both sides within 0.5% of `eia_lng_2025`
  after every consumption change, or the change is not carried.
- **The overland share rule (decision 5).** `modelled_share` on the
  four corridors changes only (a) to a sourced commodity split with its
  provenance, or (b) to a value the human chose at the M69 stop with the
  argument written at the edge — and if any share moves, all of them
  are revisited and the baseline re-frozen ONCE. `OVERLAND_LANES` (what
  each lane may carry) is untouched; the capacity test already covers
  every lane that has one.
- **THE BASELINE INVARIANTS ARE NOT NEGOTIABLE.** After the data
  lands: no month short, no chokepoint saturating undisturbed, the
  periodic baseline stationary in the M24/M31 sense, LNG reconciled
  within 0.5%, every store's obligation met by its opening (M57's
  test). If sourced data breaks any of them, STOP and report which
  figure and which measure — the remedy is reconciliation, never a
  number softened until the test passes.
- **Two predictions stated before the data lands, measured at M70.**
  (i) A changed crude core VALUE moves NOTHING in the undisturbed
  baseline — bill ±0.0000, flows identical, because the baseline feeds
  itself and no tranche is at its bound — and re-prices only the
  shocked worlds; a baseline that moves on a value change means a
  shortage exists in it, a STOP. (ii) A changed production CAPACITY
  moves flows (production is a ceiling the LP may sit under, so a lower
  sourced figure forces a reroute, a higher one may or may not) — and
  every such move is tabled with its freight delta before the snapshot
  is re-frozen; a reroute into a baseline shortage is the M9.5 STOP.
- **The sweep is a data product (decision 7).** `tools/m71_sweep.py`
  writes `snapshots/stop_price_sweep.json`: for the band's floor,
  carried value and ceiling, every headline named in decision 7
  re-measured through the SAME tool that measured it (`m67_duration.py`,
  `m62_ownership.py`, `m40_fear.py`'s extraction, the census), with the
  carried-value column equal to the committed scorecard to the digit —
  a cross-check that the generators still agree with their records.
- **Snapshots and pins move WITH REASONING IN PLACE** — the M31/M53
  pattern. `snapshots/current.json` is re-frozen; the pre-M70 scorecards
  are archived under `snapshots/pre_m70/`; every app pin and direction-
  test band that moves gets its old value, its new value and the
  sentence that explains the move at the pin. Decision 9's two tripwires
  and the loader's descending-values rule are STOP-and-report.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) under `.venv` — no formulation change, so solve time
should not move; Flask on dedicated port 5087, server-rendered SVG,
fully offline; pytest for invariants; no new dependencies.
`tools/build_world.py` gains the sourced production and LNG paths and
the `band` field; `pypdf` stays a build-time tool for reading source
documents; the in-app browser is the instrument for re-opening EIA's
International Energy Statistics (capture the page's own request — M56's
instruction). Fetches happen at build time in the builder's session,
never at runtime — the app stays offline.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and the FULL suite
(`python -m pytest tests/ -q`, detached — the Phase 14 kit deviation,
kept) pass on my machine, with a `BUILDLOG.md` entry appended and a
commit made.

- **M69 — Sourcing pass 7: the census confirmed, then the hunt.** (a)
  THE CENSUS, re-confirmed: `python tools/m56_leverage.py --survey`,
  then the census regenerated and compared against the committed M64
  file — expected identical to the digit, since the world has not
  changed; any difference is a finding before it is anything else. (b)
  THE DUPLICATE (decision 2): source the UK's and India's crude
  production, say which figure was the copy, stage both. (c) THE CRUDE
  CORE (decision 1): the floor re-fetched from the registry's own
  documents (never restated from memory); the ceiling hunted —
  demand-destruction episodes in directly-fetched series, long-run
  elasticity estimates in documents actually read, and the
  spending-share ceiling as a DERIVED candidate with both inputs
  fetched; a per-nation differentiation looked for and, expected,
  recorded as not found. The result staged as a `band` beside the
  carried value, with the sentence that says what kind of number the
  ceiling is. (d) THE PRODUCTION BLOCK (decision 3): norway, argentina,
  india, the UK, australia, europe_med's producers, turkey, ukraine —
  government statistical sources first, EIA IES re-opened only by a
  captured request, every figure on the crude-only measure or refused.
  (e) THE LNG SET (decision 4): the switching price, the ten openings,
  argentina's tank, the consumption recollections — each landed or
  refused, and the LNG balance re-run on the staged figures. (f) THE
  OVERLAND SPLITS (decision 5): a commodity split per corridor, found
  or failed, with M59's edge notes beside them. All of it staged in
  `data/m69_staging/`, wired into NOTHING, every figure carrying the
  document actually consulted or the word recollection; every failed
  hunt recorded so it is not repeated.
  ✅ *Checkpoint: staging files, the re-confirmed census, the band with
  its two anchors, the production table with measures, the LNG
  reconciliation on staged figures, the overland split table, and a
  findings memo in `DATA_NOTES.md`. **The phase STOPS here for TWO
  choices that are not the builder's**: (1) the crude core — carry a
  sourced anchor, or keep 1,000 inside the band and say so — off the
  memo's own table of what each choice does to the published headlines
  (a cheap preview of M71's sweep at the two ends); and (2) the overland
  shares, off the split table. The stop also REPORTS, without asking:
  which figure was the duplicate, which production figures landed on
  the crude-only measure, which LNG openings landed, whether argentina
  gets a tank, and every failed hunt.*
- **M70 — The data: the figures enter the world.** The M69 haul into
  `data/world.json` via `tools/build_world.py`: the core value as the
  human chose, with its band; the sourced production figures; the LNG
  openings, argentina's tank if it landed, the consumption figures that
  reconciled; the overland shares as decided. Then the invariant sweep,
  which is the milestone's real work: the baseline still feeds itself,
  nothing saturates, stationary, LNG reconciled, obligations met; the
  two predictions MEASURED (a value change moves nothing in the
  baseline; every production-driven reroute tabled with its freight
  delta; each sourced LNG opening raises the bill by exactly opening ×
  $207.06/t-yr); `snapshots/current.json` re-frozen; `python -m engine
  sources` re-run and the recollection count's fall recorded (77 leaves
  today); the 983.2133 pin and every app pin re-pinned with the
  arithmetic shown; the descending-values rule and the two tripwires
  checked and reported.
  ✅ *Checkpoint: full suite green including the baseline invariants;
  the before/after table in `DATA_NOTES.md` (production, stores, lanes,
  bill, carrying charge, recollection count); driven live — a crude
  panel showing a sourced production figure where a recalled one stood,
  the store panel at a European LNG node showing a sourced opening if
  one landed; zero console errors.*
- **M71 — The re-run and the sweep: what the data moved, and how much
  of each headline is data.** `tools/m71_rerun.py` (M58's pattern,
  extended to the instruments Phases 13 and 14 added) +
  `snapshots/hardening_scorecard.json`, and `tools/m71_sweep.py` +
  `snapshots/stop_price_sweep.json`. (a) EVERY INSTRUMENT regenerated
  whose direction test demands stored == live — 2022, 2026, seasons,
  foresight, fear, national, rolling (one re-run, minutes not seconds),
  location determinacy (M61), the duration scorecard (M67), the clock
  decomposition (M64) — with **the expectation per row written before
  the number is read** (the M58 rule) and the archive under
  `snapshots/pre_m70/`. (b) THE HEADLINE TABLE: each instrument's
  quotable figure before and after with the sentence that explains any
  move; the explicit expectation that the no-scarcity rows (2022's
  zeros, three instruments deep) do not move at all, that the 2026
  duration asymmetry moves only through its LNG and crude-margin
  pricing unless the core value moved, and that `hormuz_closed`'s bill
  moves with the core value by arithmetic the memo can predict. (c) THE
  SWEEP (decision 7): the decision-7 headlines at floor / carried /
  ceiling, the carried column cross-checked against the committed
  scorecards to the digit, and the plain-English reading per headline:
  robust across the band, or bracketed by it. (d) THE CENSUS re-run on
  the hardened world and compared: what left the top, what is still
  load-bearing and unsourced, and the next round's hunt list written
  from that. (e) Direction tests re-armed against the new scorecards;
  the sweep gets its own guard —
  `test_the_stop_price_sweep_still_brackets_the_scorecards` — so a
  future data move cannot leave the band describing a world that is
  gone (M64's lesson, applied before it is needed).
  ✅ *Checkpoint: both snapshots committed; every direction test green
  against the hardened world; the headline table and the sweep quotable
  row by row; `verify.py --restart` PASS after the suite; driven live —
  `hormuz_2026_timed` loaded under a one-month-short belief, the bill
  matching the regenerated duration scorecard to the digit; zero
  console errors.*

**STOP at the end of this phase and wait for my confirmation before
Phase 16.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M69 findings memo (the
  census re-confirmation, the duplicate's resolution, the band with
  what kind of number each anchor is, every production figure with its
  measure, the LNG reconciliation, the overland split table, every
  failed hunt), the M70 before/after with the two predictions measured,
  and the M71 headline table and sweep — plus, in the M8 treatment,
  what a banded stop-price does NOT represent: an observation of demand
  stopping, a forecast, or a per-nation preference.
- **The band is DATA** (`band` on a tranche-value leaf, loader-accepted,
  solver-ignored), so the sweep and its guard read the same record the
  dataset carries; nothing about the band lives in a tool's constant.
- **The sweep is a DATA PRODUCT with a stable shape**
  (`snapshots/stop_price_sweep.json`: one record per headline — the
  generator that measured it, the three values, the committed-scorecard
  cross-check, the reading), regenerable by one command and diffed
  across rounds; the next data phase reads it beside the census.
- **New invariants to encode**: a banded value sits inside its band and
  the band's floor is the registry's sourced figure; the sweep still
  brackets the committed scorecards; a value change leaves the
  undisturbed baseline bit-identical (toy: change a tranche value on a
  world with no shortage and assert the primal is unchanged); tranche
  values strictly descending (existing loader rule, now non-vacuous on
  a sourced core); the LNG world-total reconciliation; every carried
  obligation met by its opening; the baseline invariants surviving the
  data; `VALID_OPS` still 8; `solve()`'s one-argument signature. A
  tripwire firing is a STOP-and-report, never a band to widen — and
  "band" in this phase means the sourced interval on a value, never a
  tolerance on a test.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 16**: risk aversion and the objective (the wall M40, M48 and
  M62 all ended at — reproducing japan's observed stock needs national
  ownership as a constraint, a different model); dreading two things at
  once (`solve_hedged` already takes S branches; the console, a two-
  event backtest and its like-with-like rules are what is missing);
  floating storage; revisions arriving before a believed end and why
  M65's belief-12 row steps up; the fixed-total pooling premium
  (blocked by japan's and korea's sourced cycle openings); the regret
  on screen (M68's offer); M24's `freight_before`; and whatever the
  M71 census leaves on the recollection tier.
