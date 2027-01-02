# Build log — Chokepoint

Single source of truth for project state. Newest entry at the top of the
Milestones section. Claude Code: read this whole file at session start; append
an entry at the end of every milestone. Never delete or rewrite old entries.

Entry format:

```
## YYYY-MM-DD — M[n]: [milestone name]
- Shipped: [what now works, one or two lines]
- Deferred: [anything pushed to later, with the milestone it moved to]
- Open bugs: [anything known-broken, even if minor]
- Decisions: [any design/architecture choice made mid-milestone]
```

---

## Current state

- **M108 IS DONE (2027-01-02): three feared durations store less gas than
  two futures because of the CRUDE stored ahead. CONFIRMED by a built
  world. STOPPED for the human.** Question (B) of Phase 24 is answered.
  Next by the brief: M109 (what the fear now says), on the human's go.
- **M107.6 IS DONE (2027-01-02): the January saving is the four cycle gas
  tanks draining in January. CONFIRMED by a built world. STOPPED for the
  human.** Question (A) of Phase 24 is answered. Next by the brief: M108
  (why the split matters), on the human's go.
- **M107.5 IS DONE (2027-01-02): A5 (gas seasons) RULED OUT. STOPPED for
  the human.** With flat gas demand the fall and the January freight saving
  are both still there. The fall is located and not explained. Next by the
  brief: M108 (why the split matters), on the human's go.
- **M107 IS DONE (2027-01-02): why the fear fell. STOPPED for the human.**
  All of the fall is gas freight (gas rate 0.0994 -> 0.0662, the gas toll
  gives 0.008 back; oil, grain and their tolls move nothing). The fear a
  stored tonne needs = what it costs if nothing happens / what the event
  gains over that, read from bills across the jump, exact to 2e-5. The
  bottom line fell (284 -> 256), which alone raises the fear; the top line
  fell further (28.3 -> 19.1) because the target's tonnes are made in
  January and save freight while they wait (6.2 -> 15.4 a tonne). WHY a
  January tonne saves freight is NOT confirmed. `snapshots/fear_why.json`.
  Phase 24 brief: `docs/kickoffs/chokepoint_phase24_kickoff.md`; M108 next.
- **M106 IS DONE (2027-01-01): what freight now says. PHASE 23 COMPLETE.
  STOPPED for the human.** The page was driven against the engine and
  agrees to the digit; no gas uses Suez or Panama in the ordinary year or
  in any saved shock (real: Qatar sold 9.0 Mt to Europe in 2025). README
  re-read in full. No dataset or engine change. Next phase not scoped.
- **M105 IS DONE (2027-01-01): freight by cargo is in the dataset. STOPPED
  for the human.** Sea freight is oil 1.59, grain 2.61, gas 3.04 per tonne
  per 1,000 km (from 1.0 for all); canal tolls are charged both ways and gas
  pays them. Ordinary bill 40,813 -> 53,881, nobody short, no strait full,
  no negative oil or gas price. 26 of 28 checks held
  (`snapshots/hardening_m105.json`); wrong: the implied fear FELL (0.099 ->
  0.075) and two exporters' grain prices fell. No shortage, stock build or
  identity moved. Three findings restated (below). M106 (what freight now
  says, the README re-read, the page driven) waits for the go-ahead.
- **M104 IS DONE (2027-01-01): the freight probe. STOPPED for the human.**
  11 of 12 predictions held. No shortage moves in any shock; the ordinary
  bill rises 12,732. With the toll charged one way Yanbu ships 115 Mt
  (real 38); charged both ways, 25. Gas leaves Suez under its toll at
  either freight rate. Panama stays empty. Nothing is in the dataset. The
  human decides: rates in or not, tolls one way or both, the gas toll.
  M103 is pushed (2fcd932); M104's two commits are not.
- **M103 IS DONE (2027-01-01): the freight hunt. STOPPED for the human.**
  Staged in `data/m103_staging/freight.json`, wired into nothing. Sourced
  2025 sea freight per tonne per 1,000 km: oil 1.4 to 1.8, grain 1.9 to
  3.5, gas 3.0 to 3.7 at 2025's record-low spot rates and about 6 at
  long-run cost; today's model charges 1.0 for all three. Published
  pipeline tariffs are 22 to 63, against the model's 0.6. The human
  chooses the rate rule before M104. Phase 23's scoping commit is pushed
  (e14c409); M103 is not.
- **PHASE 23 IS SCOPED (2026-12-31): freight by cargo, M103 to M106.** The
  human chose it. Brief: `docs/kickoffs/chokepoint_phase23_kickoff.md`.
  Nothing is built. M102 is pushed (f04b337).
- **M102 IS DONE (2026-12-31): PHASE 22 COMPLETE. STOPPED for the human.**
  Both Hormuz scenarios driven on the live page to the digit; the list of
  what held and what changed is in the M102 entry. M101 is pushed
  (24160f5); M102 is committed locally and not pushed.
- **M101 IS DONE (2026-12-31): the pipes, their real endings and the canal
  tolls are in the dataset. STOPPED for the human.** After "1. a 2. a 3. a"
  (SUMED pays the canal's crude toll as an assumption; the LNG toll held
  out; loaded ship only). Yanbu ships 25.2 Mt in the ordinary year (real
  37.8; it was 159 with no toll). A closed Hormuz strands 399.3 Mt of crude
  (463.7 in all, from 484.4); the foreseen 2026 event strands nobody and
  the value of foresight is 48.6 Mt, equal to the pre-build again.
  22 of 23 predictions held. Next is M102 (restate, drive the page live).
  Nothing since b786a65 is pushed.
- **M100.5 AND THE M101 TOLL PROBE ARE DONE (2026-12-31). STOPPED for the
  human.** After "a a, a" (SUMED shuts with Suez; Westridge a seventh
  ceiling; hunt Yanbu first) the hunt found Yanbu shipped 37.8 Mt in 2025
  against the model's 159. The model charges no canal toll. The human chose
  to charge the published tolls at both canals. Staged
  (`data/m101_staging/tolls.json`) and probed in memory
  (`snapshots/tolls_probe.json`); 9 of 11 predictions held. Nothing is in
  the dataset or the engine. Three choices are the human's: see the entry.
- **M100 IS DONE (2026-12-29): the pipes probe. STOPPED for the human.**
  The human chose (a a a a): usable beats rated; the Saudi line ends at a
  Red Sea place; CPC, Iraq-Turkey, Jask, Atyrau-Samara and SUMED go in;
  Canada's seaborne crude is capped at 43.3 Mt. `tools/m100_probe.py` built
  each change alone and all together IN MEMORY; `snapshots/pipes_probe.json`;
  10 of 12 predictions held. Nothing is in the dataset. Three things are the
  human's before M101: see the M100 entry's Decisions.
- **M99 IS DONE (2026-12-28): the pipes hunt. STOPPED for the human.**
  `data/m99_staging/pipes.json`, `tools/m99_pipes.py`; wired into nothing.
  Four choices wait: the ceiling rule, which missing routes go in, where the
  Saudi line ends, and whether Canada's tanker exports get a ceiling.

- **PHASE 22 IS SCOPED (2026-12-28) and awaits the human's go.** The human
  chose "source the pipes and rails". The brief is
  `docs/kickoffs/chokepoint_phase22_kickoff.md` (M99 to M102). Measured at
  scoping: all 8 pipelines already carry a source, but the two Hormuz
  bypasses (338.6 Mt, nameplate, both drawn ending at `oman`) run completely
  full when the strait shuts, and all four Caspian lanes run full in the
  undisturbed world.

- **M98 IS DONE (2026-12-28); PHASE 21 IS COMPLETE AND IS A STOP FOR THE
  HUMAN.** The oil findings are restated and driven live. `freight_before` is
  fixed. No open bugs, no phase scoped; the next milestone is M99. Study items
  for Phases 17 to 21 are owed (the queue is full).

- **M97 IS DONE (2026-12-28): the oil ledger is in the dataset and every
  scorecard is regenerated. STOPPED for the human** before M98. 13 of 16
  predictions held. Open bug: `freight_before` in `mapview.py` (see the entry).

- **M96 IS DONE (2026-12-27): the oil probe. STOPPED for the human** before
  the data round (M97). `snapshots/oil_probe.json`; nothing in the dataset.
  M97 must settle how a legal stock obligation is computed once crude demand
  means refinery intake.

- **M95 IS DONE (2026-12-27): the oil hunt.** The human chose: count the
  stored oil as spare.

- **PHASE 21 IS SCOPED (2026-12-27); the human said go.** The human chose "close
  the oil ledger". The brief is `docs/kickoffs/chokepoint_phase21_kickoff.md`
  (M95 to M98) and awaits the human's go. Measured at scoping: every oil
  consumption figure is `derived`, and capacity exceeds demand by 249 Mt
  that no source accounts for.

- **M94.5 IS DONE (2026-12-27): THE TWO KNOWN BUGS ARE FIXED.** `apply()`
  keeps `Store.year_opening`; a price that is really a range is measured
  (`engine/ranges.py`) and shown as two figures on the map and in the
  terminal. No open bugs. No phase is scoped; the next milestone is M95.
  Study items for Phases 17 to 20 are owed.

- **M94 IS DONE (2026-12-27); PHASE 20 IS COMPLETE AND IS A STOP FOR THE
  HUMAN.** Each new silo is scored against its own readings (`silo_cycles` in
  `snapshots/seasons_scorecard.json`): six of seven beat a silo that never
  moves, argentina's fails badly. A four-month Black Sea grain closure is
  landed in each month (`tools/m94_window.py`,
  `snapshots/grain_window_sweep.json`): nobody goes short, working silos cut
  its cost by more than half, and WHICH MONTH IS WORST IS NOT A FINDING.
  3 of 8 predictions held. No phase is scoped; the next milestone is M95.
  **OPEN BUGS: `apply()` drops `Store.year_opening`; surprise-view prices can
  be one end of a range.** Study items for Phases 17 to 20 are owed.

- **M93 IS DONE (2026-12-27) AND IS A STOP FOR THE HUMAN.** The netted USDA
  grain ledger and seven counted silos are in the dataset, every scorecard is
  regenerated and scored (`tools/m93_rerun.py`, `snapshots/hardening_m93.json`,
  19 of 20 checks). Grain prices read "above or below the farm price" on the
  map and in the terminal, with a test bounding them by storage rent. Next is
  M94 (score each silo; land a Black Sea closure in each month). **OPEN BUG:
  prices in the SURPRISE view can be one end of a range without saying so.**

- **M93 STEP 1 IS DONE (2026-12-27) AND IS A STOP FOR THE HUMAN.** The human
  chose to count the missing countries too. The closed grain ledger is
  STAGED (`tools/m93_net.py`, `data/m93_staging/psd_net.json`), NOT in
  `data/world.json`. The check before saving (`tools/m93_check.py`) still
  finds negative grain prices, -5.00 at worst, so the brief's stop rule
  fired. Everything else is healthy. M92 is pushed; this commit is local.

- **M92 IS DONE (2026-12-27) AND IS A STOP FOR THE HUMAN.** The grain probe
  (`tools/m92_probe.py`, `snapshots/grain_probe.json`; 4 of 9 predictions
  held). Seven growers with silos shrink the US summer gap from -28% to
  between -17% and -12%; most of the rest is SPARE CROP. The model carries
  124.5 Mt a year more grain than it uses; USDA's world has about none.
  **M32's explanation (one silo bridges every harvest) is WITHDRAWN.**
  **OPEN BUG: the undisturbed map has had negative grain prices in January
  to May since M31.** The human chooses whether M93 also closes the grain
  ledger. M91 is pushed; M92's commits are local, NOT pushed.

- **M91 IS DONE (2026-12-27) AND IS A STOP FOR THE HUMAN.** The grain hunt
  (`data/m91_staging/`, `tools/m91_table.py`), wired into nothing. **Eight
  growers have both halves; only THREE have every holder counted**
  (canada, south_africa, caspian: 84.0 Mt). Russia, ukraine, argentina,
  india and brazil publish stock series that cover 49% to 9% of the pile
  their harvest needs. EU, australia and china have no within-year stock
  and stay flat. The human chooses which growers get a season, and how the
  eight small consumption figures move. Phase 20's brief is pushed; M91's
  commit is local, NOT pushed.
- **M87.5 IS DONE (2026-12-27) AND IS A STOP FOR THE HUMAN.** Why fear
  pins japan's tank and foresight does not (`tools/m87_why.py`,
  `snapshots/exposure_why.json`, 3 of 4 predictions): **NOT scarcity of
  stock** (the builder's guess, wrong: foresight held to 2 Mt still caps
  the tank for nothing) **but the two futures**. The cap's cost always
  lands on one future: the event future at low fear (4.97 at 0.0985), the
  quiet future at high fear (4.99 at 0.90). M87 pushed (bd91382); M87.5's
  commits are local, NOT pushed. The human's choice is still open: build
  contracts into the engine (M88) or close the phase here.
- **M87 IS DONE (2026-12-27) AND IS A STOP FOR THE HUMAN.** The contracts
  probe ran (`tools/m87_probe.py`, `snapshots/exposure_probe.json`, 3 min;
  5 of 8 committed predictions held). **With GIIGNL's long-term contracts
  forced onto the lanes, japan's tank is NOT A TIE under the hedge: the
  first positive cap penalty in the project.** It holds 1.090 Mt, pinned
  from both sides. **It is WEAK**: capping it costs 0.46 a year on a
  37,070 bill, a freight difference, and 1.09 Mt is 23% of the observed
  4.803. Under foresight it is still an exact tie. The brief's failure
  clause (decision 8) does not fire and its success clause barely does, so
  the choice is the human's: build the mechanism (M88), close here, or
  measure why the hedge pins it and foresight does not. M86, M86.5 pushed
  (6290a14); M87's two commits are local, NOT pushed. The human KEPT the
  ceiling rule (2026-12-27). Study items for Phases 17 and 18 still owed.
- **PHASE 20 (grain for the rest of the world) IS SCOPED, not started
  (2026-12-27)**: `docs/kickoffs/chokepoint_phase20_kickoff.md`, M91 to
  M94. Awaiting the human's review and "go". The brief is committed
  locally, NOT pushed.
- **PHASE 19 IS CLOSED AT THE FINDING (the human, 2026-12-27, at M87.5's
  stop).** M88 to M90 as drafted in the Phase 19 brief are STRUCK, unbuilt:
  contracts stay a probe (`tools/m87_contracts.py`, `tools/m87_probe.py`,
  `tools/m87_why.py`) and are NOT in the engine or the dataset. The
  finding: real exposure plus fear gives japan a reason to hold some stock
  of its own (1.1 to 1.6 Mt, about a quarter of the observed 4.803), worth
  at most 1.42 a year; it explains the address, not the level. M86 to
  M87.5 are pushed. No phase is scoped. The next milestone number is M91
  (a struck number is not reused). Study items for Phases 17, 18 and 19
  are owed; the queue is at its cap and needs his prunes.
- **M86 AND M86.5 ARE DONE (2026-12-27) AND ARE A STOP FOR THE HUMAN.**
  Phase 19 is open. Both sides of the LNG ledger read GIIGNL's trade
  matrix, netted cell by cell; the slack is 26.2 Mt of SOURCED spare.
  12 of 14 committed predictions held. **The round changed regime: a
  fully foreseen 2026 closure now leaves nobody short**, and seven
  published readings were restated for that one cause (the entry below
  lists them). Committed locally, NOT pushed (0cf4aa1, ee428ab and this
  milestone's commit; the repository is public: ask first). Awaiting the
  human: the ceiling rule (he can overrule it, Canada's 12.3 Mt most of
  all), and whether to go on to M87, the contracts probe. Study items for
  Phases 17 and 18 still owed.
- **PHASE 18 IS CLOSED AT THE FINDING (the human, 2026-12-26, at M85's
  stop).** M86 to M88 as drafted in the Phase 18 brief are STRUCK. M84 and
  M85 are pushed. **Phase 19 (exposure) is SCOPED, not started**:
  `docs/kickoffs/chokepoint_phase19_kickoff.md`. Its milestones reuse the
  numbers M86 to M90. Awaiting the human's "go". Study items for Phases 17
  and 18 are still owed; the queue is at its cap and needs his prunes.
- **M85 IS DONE (2026-12-26) AND IS A STOP FOR THE HUMAN.** The probe
  ran (`tools/m85_probe.py`, `snapshots/holder_probe.json`, 47 s): **neither
  a buying limit nor a floor EXPLAINS japan's tank.** japan's address is a
  tie in all twelve cells. A floor at the observed level costs 7.91 a year
  in expectation and strands nothing, but it reproduces the level because
  it was told the level. Decision 8's failure clause is in play. Awaiting
  the human's choice: close at the finding, build the floor as data, or
  scope the exposure question (the model's japan buys no Gulf LNG; the real
  one bought 7.1 Mt).
- **M84 IS DONE (2026-12-26): PHASE 18 IS OPEN AND ITS DATA STEP HAS
  LANDED.** All eleven LNG exporters come from GIIGNL 2026's exports
  table; the export side of the LNG identity closes by construction and
  is a test for the first time. 13 of 14 committed predictions held.
  Committed locally, NOT pushed (the repository is public: ask first).
  **Next: M85, the probe** (a national floor and an import-access rule
  for japan's tank), which ends in a STOP for the human's choice. Brief:
  `docs/kickoffs/chokepoint_phase18_kickoff.md`.
- **Correction to the M83 bullet below: M83 WAS pushed** (2026-12-26, on
  the human's "yes, upload it to github"). New commits from this machine
  carry GitHub's noreply address, by his choice (b); older ones do not.
- **M83 IS DONE (2026-12-23): THE HULL-PAINT REDESIGN**, chosen by the
  human from three captures of the real page. Committed locally, NOT
  pushed: he looks first. **The repository is PUBLIC and the licence
  carries his own name** (both done by him on GitHub, found 2026-12-23).
  Modelling state unchanged.
- **M82.1 IS DONE (2026-11-26): MIT LICENSE ADDED; THE REPOSITORY IS
  ON GITHUB AND PRIVATE** (`gatorryan6-oss/chokepoint`). Waiting on the
  human: whether and when to make it public (the commits carry his
  email). Modelling state unchanged from the Phase 17 close.
- **M82 IS DONE (2026-11-11): THE REPOSITORY IS READY TO PUBLISH AND
  NOTHING HAS BEEN PUBLISHED.** README with two captured plates, pinned
  requirements, the briefs in `docs/kickoffs/`, and a test that makes
  the README read its figures from the scorecards. Two decisions wait
  for the human: a LICENSE, and the push (no remote exists yet). The
  modelling state is unchanged from the Phase 17 close below.
- **PHASE 17 IS CLOSED AT THE FINDING (2026-11-01, the human's choice
  at M78's stop): M76/M77 stand (the switchable band, the value kept);
  M79–M81 are STRUCK. Next: the human confirms, then a new phase is
  scoped — the hand on the table is national FLOORS (M62's instrument),
  an import-access rule (needs a probe), or the M71 hunt list.**
- **M78 IS DONE AND THE BUILD IS STOPPED AT DECISION 4'S FAILURE CLAUSE
  (2026-11-01), waiting for the human's RE-SCOPING choice.** "Drawn
  stock stays home" as `transit <= inflow` is INERT on the real world
  (no row ever binds; every figure identical to the pooled world); the
  stronger no-relay form costs 21% of the baseline bill in shortage and
  STILL leaves japan's tank at 0.000 with a cap penalty of 0.0. A rule
  about tanks cannot pin a location in a fungible market — M61's
  retirement extends to the constraint side. M79–M81 as specified would
  build an inert field; M76/M77 (the switchable band) stand.
- **M77 IS DONE (2026-11-01): the human kept 303.01; the switchable band
  262.61–315.13 is on the four leaves (zero snapshot differences, eight
  registry entries, the panel shows it). Next: M78, the probe — drawn
  stock stays home — with its expectations committed before the first
  number, then a STOP for the curation choice.**
- **M76 IS DONE AND THE BUILD IS STOPPED AT ITS STOP CLAUSE
  (2026-10-28), waiting for ONE choice: the carried switchable
  stop-price inside its sourced band 262.61–315.13 $/t** (keep 303.01,
  the midpoint 288.87, the ceiling, the floor). The band is the IEA's
  switching convention at the 2025 Newcastle coal price, every input
  fetched; the sweep found the implied fear ROBUST to the whole band
  (0.1517 at every value — the "rent over the switchable value"
  arithmetic was a coincidence), the bills and the pooling premium
  moving by exactly the tonnes stranded. Next: M77 after the answer.
- **PHASE 17 IS SCOPED (2026-10-28): the nation as owner — "drawn
  stock stays home" as per-store data (`discharge`), probed first (M78,
  STOP), after the switchable stop-price is sourced and swept (M76,
  STOP; M77 the data); then the mechanism and the curation (M79), the
  backtest with two extractions under the rule (M80), the console
  (M81).** `chokepoint_phase17_kickoff.md` is drafted and awaits
  review; nothing builds until confirmed. The prediction: under the
  rule the address becomes determinate (capping japan costs more than
  zero for the first time).
- **PHASE 16 IS COMPLETE (2026-10-27): risk aversion and the objective
  — M72 the probe, M73 the mechanism, M74 the backtest, M75 the console
  — STOPPED for the human's confirmation before Phase 17.** The
  theorem: with two futures a CVaR hedge is the plain hedge at
  p' = p + λ(1 − p), exact to the digit, so M40's implied fear is a
  risk-adjusted probability (its own clause says so now). With three
  durations the dread holds the foresight pre-build (14.5258 Mt) by
  λ = 0.25 for +0.43% of expected bill and −4.7% of tail bill; the
  (p, λ) identification curve is committed (λ = 0.056 at p = 0.10;
  p = 0.027 at λ = 0.5); the address is a TIE under every weight
  (japan's tanks fill, capping them costs 0.0), M61 confirmed on a third
  instrument. `solve_hedged(..., risk=None)`; the plain hedge
  bit-identical; the console's risk row proves the theorem on screen.
  Suite green, `verify.py` PASS. **Next: the human's choice of Phase
  17** — national ownership as a CONSTRAINT leads the hand.
- **M74 IS DONE (2026-10-27): the identification curve is committed**
  (`snapshots/risk_scorecard.json`, 6 of 7 expectations held): λ =
  0.056 at p = 0.10, p = 0.027 at λ = 0.5, p* the λ = 0 end; the
  relabelling exact through the engine; the dread holds the foresight
  pre-build by λ = 0.25; the address a tie. Next: M75 (the console row
  and the live drive), then the Phase 16 STOP.
- **M73 IS DONE (2026-10-27): the `risk` parameter on the hedge, as
  probed** — the human chose "a" at M72's stop. The plain hedge is
  bit-identical after the refactor; the two-branch theorem holds by
  snapshot; eight tests. Next: M74 (the three-duration backtest and the
  (p, l) identification curve), then M75 (the console row).
- **M72 IS DONE AND THE BUILD IS STOPPED AT ITS STOP CLAUSE
  (2026-10-26), waiting for ONE choice: build the `risk` parameter as
  probed, minimax only, or stop at the theorem.** The probe scored 12 of
  13 expectations: with two branches CVaR is the plain hedge at p′ =
  p + λ(1 − p) to the digit (M40's fear is a risk-adjusted probability);
  with three durations the dread buys the full foresight pre-build
  (14.5258 Mt LNG at the seam by λ = 0.25); and the ADDRESS prediction
  was wrong in its letter — japan's tanks hold 3.1–5.5 Mt — but capping
  them at zero costs 0.0 at every λ: a tie, M61 confirmed on a third
  instrument. Builder's recommendation: build (M73–M75).
- **PHASE 16 IS SCOPED (2026-10-26): risk aversion and the objective
  — CVaR as a parameter of the hedge, probe first (M72, STOP), then the
  mechanism (M73), the three-duration backtest with its (p, l)
  identification curve (M74) and the console row (M75).**
  `chokepoint_phase16_kickoff.md` is drafted and awaits review; nothing
  builds until confirmed. The scoping theorem: with two branches risk
  aversion only relabels the fear, so M40's 0.15171 is a risk-adjusted
  probability — the probe proves it to the digit before anything is
  built.
- **PHASE 15 IS COMPLETE (2026-10-21): M70 the data, M70.5 the cycle
  choice, M71 the re-run and the sweep — STOPPED for the human's
  confirmation before Phase 16.** Recollection leaves 77 → 33; baseline
  36,942.40, no shortage, nothing saturates, prices unchanged by the
  cycle flip. Every scorecard regenerated behind committed expectations
  (M70: 9 held / 4 wrong; M70.5: 10 held / 5 wrong on ONE cause — a
  cycle store owes its opening back and the rebuild is demand); the
  headline table 18 held / 19 moved as predicted / 0 unexpected; the
  sweep across the crude core's band 815.5–1,548.8: eleven headlines
  robust, `hormuz_closed`'s bill bracketed at 109.466 Mt per dollar with
  its unmet fixed. Two claims overturned and pinned as measured (korea's
  mandate is price-global on the cycle world; the plateau classifier
  gained a capacity-held class); one tripwire explained (M61 before M60
  is a driver-ordering artifact); the sensitivity record has its
  producer; the last hardcoded measured figure (the console's hazard)
  reads its scorecard. Suite green, `verify.py` PASS, driven live.
  **Next: the human's choice of Phase 16** — the hunt list leads with
  the LNG `switchable` stop-price (303.01 ×4) and two GIIGNL LNG
  production figures already in hand.
- **M70 HAS LANDED THE DATA AND IS STOPPED AT FOUR TRIPWIRES
  (2026-10-21), waiting for ONE choice: FLOOR or CYCLE for the two
  European LNG openings.** The human's M69 choices are in the world
  (core 1,096.6 with its band; the four overland shares as a set), with
  the nine production figures, four LNG consumption figures,
  argentina's tank and the ALSI openings; recollection leaves 77 → 33.
  Baseline 36,356.26 → 37,116.54, no shortage, nothing saturates, both
  spec predictions measured exactly; Caspian crude now goes by BTC to
  Ceyhan and on by tanker to Mediterranean Europe. Every scorecard
  regenerated after `pre_m70/EXPECTATIONS.md` was committed: 9
  expectations held, 4 wrong — all on the LNG channel, all from the
  openings being FROZEN floors (counted as precaution by the fear
  extraction: implied p 0.17358 → 0.05945; value of foresight 31.6 →
  37.5 Mt). Four direction tests fired and are left RED as the
  stop-and-report; a fifth, `tranche_sensitivity.json`, has no producer
  in the tree and is an open item. Suite otherwise green; `verify.py`
  PASS. **Next: the human's answer → M70.5 (re-pin against the chosen
  world; write the sensitivity tool) → M71.**
- **M69 IS DONE (2026-10-21) AND THE BUILD IS STOPPED AT ITS STOP
  CLAUSE, waiting for the human's two choices.** The census is confirmed
  to the digit (worst gap 0.0 over 77 leaves). The duplicate was a stale
  figure in BOTH places (UK 28.83 Mt from its own statistics; india 28.93
  from EIA). The crude core lands as a BAND — floor **815.5 $/t**
  (observed: 2011's $111.26 with demand +1.2%), ceiling **1,548.8**
  (derived: the 1980 world oil burden, 6.80% of GDP, at 2025 income),
  anchor 1,096.6 — and the stop table shows it moves ONLY
  `hormuz_closed`'s bill (328k–396k; unmet 411.539 at every value) and
  nothing in the baseline, `hormuz_2026` or the timed event. The whole
  production block landed on the crude-only measure from EIA's
  International Energy Statistics (the route M56 logged as changed,
  re-opened in the browser), Norway's regulator agreeing to 0.1%.
  Argentina's 125,000 m³ Escobar FSRU landed (the M28 parser had missed
  it); two European LNG openings landed from GIE ALSI (europe_nw 0.7257
  Mt, europe_med 1.3152); the Kazakhstan–China corridor carries 3–4%
  crude and grain where the model routes 28 Mt of them. **Choices:** (1)
  the core's carried value — keep 1,000 inside the band, or 815.5, or
  1,096.6; (2) the overland shares — leave 1.0 or narrow as a set.
  Staged in `data/m69_staging/` (`tools/m69_stage.py`); memo in
  DATA_NOTES M69. Next: M70 after the answers.
- **PHASE 15 IS SCOPED (2026-10-20): data hardening round 4, chosen by
  the human from a four-option hand.** `chokepoint_phase15_kickoff.md`
  drafted, NOT yet reviewed; M69–M71. The headline is the crude
  `inelastic core` stop-price (1,000/t recalled, copied to 31 nodes,
  the census's top by a wide margin, load-bearing only under
  `hormuz_closed`) — expected to land as a sourced BAND plus a SWEEP of
  every published headline, not a figure. Found at scoping: the UK and
  india carry the IDENTICAL recalled crude production (34.8568), to be
  verified first at M69. Next: review the spec, ship r2, then M69.
- **M68.5 IS DONE (2026-09-21), on the human's yes: every knowledge
  stamp comes down when the shock list empties** — SURPRISE, MISJUDGED,
  HEDGED and ROLLED — and an emptied list now SUPERSEDES a solve still
  in flight. That second door was worse than the stamps: measured on the
  unfixed code, CLEAR ALL during a hedged solve let the late reply paint
  a 37,091.3 bill and a shocked map back over an EMPTY chip list. Pinned
  by a test written first and proved to fire twice; driven live across
  all four stamps and both races, zero console messages. **Phase 14
  stays complete; STOPPED for the human's confirmation before Phase
  15.**
- **M68 IS DONE (2026-09-21) AND PHASE 14 IS COMPLETE — STOPPED for the
  human's confirmation before Phase 15.** The console asks "the world
  expects this to last: [as long as it does / until month N]", runs
  `solve_duration_surprise` through the still-stateless `/api/shock`,
  and prints a MISJUDGED stamp from the server's answer. Driven live to
  the digit against the CLI and `duration_scorecard.json` (May 45,581.6
  / July 39,010.7 / July with the news at month 2 42,372.7 / twin
  38,711.6); payload 940–957 KB against M33's 1.4 MB ceiling; zero
  console errors on a clean load. The first cut was found uncommitted
  from an interrupted session and audited before being built on.
  **One OPEN BUG, pre-existing, waiting for the human: the SURPRISE /
  HEDGED / ROLLED stamps stay printed in the alarm ink after CLEAR ALL**
  (DESIGN.md's reserved ink on the baseline) — M68 fixed only its own
  stamp (rule 3). **CLOSED at M68.5, on the human's yes.** Also logged: M24's `freight_before` subtracts the
  shocked world's carry (not on screen). Offered, not built: the regret
  against the no-belief twin on screen.
- **M67 IS DONE (2026-09-20): being wrong about how long a shock lasts
  is ASYMMETRIC 23 TO 1** — one month too short 6,869.99 (17.7% of the
  bill, 12.31 Mt unserved), one month too long 299.05 (rent); zero sign
  flips under carry +/-20% and window +/-1. **2022 scores ZERO** (largest
  regret 3.85, unmet 0.0000 over 18 cells) — the third instrument to say
  a no-scarcity event gives ignorance nothing to cost. **The two kinds
  of ignorance do NOT admit one exchange rate (spread 3.06x): losing
  ONSET warning is convex, losing CONTINUATION warning is near-linear**
  — 3.49x read at one month, 1.14x at two, and conditional on the
  announcement month. M36's figures were read from ITS SCORECARD, not
  the kickoff, whose quoted numbers were stale. The like-with-like
  tripwire is armed (honest twin +299.05 vs believed-window -977.98).
  `snapshots/duration_scorecard.json`, armed and proved to fire. Next:
  **M68, the console.** *Operational: the suite takes ~25 min — launch
  it DETACHED and never edit the tree under it.*
- **M66 IS DONE (2026-09-20): `shock.solve_duration_surprise(world,
  scenario, believed_end=None, announced=1)` is the fourth knowledge
  mode** — M65's `chain()` moved into the engine, reproducing the probe
  to 0.0e+00. The world believes the shock ends at B, commits until the
  first month reality contradicts it (`L = min(B, E) + 1`), then learns
  everything and re-plans. **The reduction is BIT-EXACT, proved two
  ways** (`tools/m66_reduction.py`: 0 snapshot differences AND an exact
  no-tolerance gap of 0.0e+00 on four pairs) because no belief, or a
  belief equal to the truth, DELEGATES to `solve_surprise`. One additive
  solver field (`period_shortage_detail`; pre/post snapshot ZERO
  differences). `VALID_OPS` still 8, `solve()` still one argument. **The
  v1 limit is ONE ENDING, not one window** — the first cut refused
  `spr_2022`'s phased embargo, caught by reading M67's inputs before the
  commit. CLI: `--believed-end B`. Next: **M67, the backtest.**
- **M65 IS DONE (2026-09-20) AND THE BUILD IS STOPPED AT ITS STOP
  CLAUSE, waiting for the human's choice.** The probe
  (`tools/m65_probe.py`, `snapshots/duration_probe.json`; expectations
  git-committed at `2a32a4e` BEFORE the first run; 7 held, 5 wrong)
  measured: being wrong about duration is **asymmetric 23 to 1** (one
  month too short 6,869.99 = 17.7% of the bill; one month too long
  299.05); a too-short belief strands **stock not built + strait berths
  thrown away** (identity closes to 1.5e-10 — the believed-short plan
  leaves 8.31 Mt of a THROTTLED strait unused in month 3); too long
  beyond B\* = 8 is a **self-inflicted LNG shortage beside 26-31 Mt of
  unused SPR**, the strait total pinned at M26's 81.327 while **belief
  picks the mix**; **repeated discovery buys NOTHING over a single
  re-learn (<= 1.5e-10)** because nothing is drawable at a catch-out;
  and duration composes with `announced` mechanically (1.7e-10) but
  NOT economically — onset ignorance shrinks the too-short penalty to
  0.09% and AMPLIFIES the too-long one 4-5.7x. **Recommendation: build
  (a) single re-learn; M68 console YES, minimal.** **ANSWERED
  2026-09-20: all three recommendations accepted — M66 builds (a), M68
  runs, the same-true-window denominator stands.** Two open reading
  questions are flagged in the M65 entry: the honest-denominator
  reading, and the unmeasured B = 12 step.
- **M64 IS DONE (2026-09-19): the two unowned housekeeping items are
  closed, one each way, and PHASE 14 IS UNDER WAY.** The leverage census
  is **regenerated and RE-AIMED** at three worlds (baseline +
  `hormuz_2026` + `hormuz_closed`): it had been blind since M58, with
  **all 41 tranche leaves ranking at EXACTLY 0.0** because its shocked
  world had stopped going short — now **29 of 41** rank, inert falls
  **51 → 19**, and **25 of those 29 are visible only in the second
  shocked world**, so a single-shock re-aim would have left the census
  blind. The mechanism is quotable: a shock must cut into the
  **inelastic core** (93% of crude demand, at the remembered 1,000/t)
  before a remembered stop-price prices anything, and 167.6 Mt strands
  only the sourced elastic margins. **Clock neutrality was MIS-STATED,
  not expired**, so it is armed rather than retired: restore M24's own
  precondition on both sides and the clock changes nothing (9.8e-11 on
  12,127, relative 8e-15), the 182.3 residue decomposing into cycle
  stores **+249.81** and seasons **−69.28**, opposite in sign. Both
  records now carry direction tests, both proved to fire. **Data
  hardening round 4 is unblocked.** Next: **M65, the probe — and it
  STOPS for the human's choice.**
- **PHASE 14 IS SCOPED (2026-09-13): duration surprise and discovery
  lags, M64–M68** (`chokepoint_phase14_kickoff_r2.md`; M63 was struck at
  Phase 13's stop and is not reused). **The scoping measurement reshaped
  it before it started: the LNG seam is 12.537 Mt at EVERY believed
  duration, to the digit** — that channel saturates on two months'
  logistics and has nothing to say about duration, so the phase is built
  on the CRUDE channel, where the SPR's month-2 level tracks belief
  68.165 → 74.182 → 97.408 and hits its exact capacity at a believed end
  of month 8 with **7.7508 Mt still short under FORESIGHT**. M64 finally
  owns the two unowned housekeeping items (census regenerate + re-aim,
  clock-neutrality retire-or-arm); M65 is a probe that STOPS; the
  backtest scores 2026 and 2022 on one scorecard and reports **the
  exchange rate between the two kinds of ignorance** in M36's currency.
- **M62.5 (2026-09-13): the live drive PASSED to the digit — and found
  a third stale figure, this one on screen.** The drive M60's stop
  folded into M62's checkpoint: `hormuz_2026_timed` hedged at the
  implied fear reported **37,091.2** against the scorecard's
  **37091.2245**, the HEDGED stamp printed in the alarm ink, the
  authorisation chip read "authorise 23.5 Mt … Mar+" (M27's rule and
  M33's month names intact), zero console errors. **But the fear input
  was `value="10.3"` hardcoded in the markup at M41**, four
  re-extractions out of date — the page called 17.4% "10.3%, the
  implied fear", a 68% relative error on a number it names as a
  measurement. `mapview.IMPLIED_FEAR` now **reads the scorecard** and
  the template renders `vm.implied_fear_pct` (the fix M49's own comment
  beside `IMPLIED_HAZARD` had already written down). Driven again: the
  input shows **17.36%** and reproduces the engine's bill.
  `IMPLIED_HAZARD` is stale only in the fifth decimal, displays as 5.93%
  either way, and is left alone deliberately.
- **THE STALENESS CLASS IS ARMED, which matters more than the number.**
  `test_no_measured_figure_is_hardcoded_where_it_can_go_stale` checks
  both live copies against the scorecard and greps the markup, so a
  literal cannot creep back onto the page; proved it fires by putting
  M41's 10.3% back. **THE RULE: a figure that was MEASURED belongs to
  the artifact that measured it, and every consumer reads it from
  there.** Three occurrences in one session — M60's probe constant,
  M41's markup literal, M61's twelve-vs-thirteen LNG count — are a
  pattern. The fourth is logged and open: `leverage_census.json`.
- **M62 (2026-09-13): THE POOLING PREMIUM IS 514.76 — 1.33% OF THE
  BILL — AND IT IS A SUPPLY COST, NOT A LOCATION COST. PHASE 13
  CLOSES.** The twin is EQUAL MONTHS OF COVER (share = S x own LNG
  demand / world LNG demand, total held fixed, seam-window pin), which
  is the `days_of_cover` shape M52's obligations already have. The
  four-way decomposition closes to **6.8e-13** with the closure
  asserted: **shortage +625.77, carry +118.58, freight −39.92, relay
  −189.68.** So national ownership is **CHEAPER TO MOVE** — freight and
  relay fall 229.60, mostly RELAY (transshipment 2,268 → 2,078 Mt),
  because pooling concentrates stock in china and relays it out. What it
  costs is SUPPLY: a national obligation is a FLOOR, so the world holds
  **2.0652 Mt more** than the pool chose, and **EXTRA STOCK HELD ==
  DEMAND NOT SERVED tonne for tonne (gap 8.9e-16)** — M26's identity
  running backwards on the ownership axis. Those tonnes price at
  **303.01/t**, exactly the `switchable` LNG tranche, so M17 drops the
  cheapest-to-lose buyers. A **LOWER BOUND** by construction
  (floors+caps ⊂ floors).
- **THE FRONTIER: above S\* = 10.1286 Mt, equal national cover is
  IMPOSSIBLE rather than dear**, binding first on europe_nw (20.0% of
  world LNG demand against a 2.029 Mt tank — M31 sourced only Europe's
  strategic layer). The implied fear holds 4.441 → FEASIBLE; foresight
  holds 12.537 → NOT. **At the stock a frightened world chooses to
  hold, every nation can carry its own share; at the stock foresight
  holds, it cannot.**
- **JAPAN'S TANK IS THE RIGHT PLACE ON FREIGHT AND THE WRONG PLACE ON
  RENT** — forcing 1.5 Mt in all year costs 139.17 against a carry of
  148.26, so the move SAVES 9.09 in freight and relay (korea likewise,
  −3.71; every other nation positive). With M60 (location is a TIE,
  0.0e+00) and M61 (ten of twelve tanks indeterminate), **M40's
  observation finally has a mechanism: the model leaves japan empty
  because nothing riskless will pay the cryogenic rent. Fear buys the
  QUANTITY and never the ADDRESS.**
- **The fixed-total twin is blocked BY THE DATASET**: japan and korea
  are cycle stores closing at sourced JODI openings of **2.41x** and
  **3.10x** their equal-cover shares. The two nations whose levels were
  SOURCED already hold far more than equal cover; the ten unsourced
  hold nothing — M60 row (b)'s curation asymmetry, quantified.
- **A second stale constant caught**, same class as M61's count:
  `m60_probe.py` hardcoded `IMPLIED_P = 0.17437` where M58.5/M58.6 had
  moved the scorecard to 0.17358. M60's headline never used it (a
  FORESIGHT pin, exactly 0.0e+00); its secondary hedged row ran at a
  fear 0.0008 too high. Fixed structurally — read it from the
  scorecard. `snapshots/leverage_census.json` needs the same answer.
- **`verify_locations` now REFUSES a hedged or surprise Solution** —
  their totals are an expected value and a stitched one, so
  differencing either against a plain foresight re-solve asks two
  questions at once. M62 needed the hedged path and this was the hole;
  the documented workaround is an all-year floor with the carry
  decomposed.
- **M61 (2026-09-13): THE CLAIM IS WITHDRAWN AND THE FLAG IS ARMED —
  the M2 determinacy discipline now covers stock LOCATION.** M40's and
  M48's "a cost-minimising WORLD planner insures COLLECTIVELY at
  whichever tank is cheapest to fill" is **retired**, with M60's
  measurement written beside it in `DATA_NOTES.md` (in place at both
  sections, not only in a new one) and the retraction pushed into the
  three GENERATORS that produced the sentence — `m40_fear.py`,
  `m48_rolling.py`, `m54_national.py` — so a re-run cannot republish
  it. **The committed scorecards keep their wording** as dated records;
  nothing about their numbers moved, so `snapshots/pre_m61/` does not
  exist and the archive still says what actually changed.
  `test_the_location_of_the_precaution_is_indeterminate` is the armed
  guard: if pinning japan to 4.803 ever COSTS something, the location
  has become determinate and the retired sentence is live again —
  **read it, do not re-pin the number.**
- **THE FLAG: `shock.verify_locations`**, beside `verify_prices` and
  built the same way — expensive, measured, a check you run rather than
  something `solve()` does. Each store gets a `basis` the way a
  chokepoint gets a `capacity_basis`: **`physics`** (no room to hold
  more), **`cost`** (there is room and using it costs money — quotable
  as a finding), **`tie`** (there is room and using it is FREE — the
  tie-break chose it, quotable as nothing). `determinate` is
  `basis != "tie"`. One solve per store WITH HEADROOM and none for the
  rest: **35 stores in 14 s.** `bisect=` adds each flat region's width,
  on the ties only. `--verify-locations` on the shock CLI;
  `tools/m61_locations.py` → `snapshots/location_determinacy.json`.
- **THE TABLE, and a finding nobody asked for: THE UNDISTURBED
  BASELINE HAS NO TIES AT ALL.** Baseline month 1: **20 physics / 15
  cost / 0 TIE.** The 2026 shock at the seam: **20 / 5 / 10**, with
  **17.008 Mt across ten tanks free to sit anywhere in its range**, all
  of it LNG. The reason the baseline is clean is M23's: in a flat world
  with a positive carrying cost, holding a tonne costs money, so every
  level is pinned from above. **Indeterminacy is a property of SHOCKED
  worlds — which is exactly where the retired claim was made.** The
  five genuinely cost-pinned rows at the seam are the US SPR, US grain,
  brazil LNG, india crude and china LNG, so M25's reserve behaviour and
  M26's SPR-headroom pre-build are `cost`-basis results and stand.
- **TWENTY OF THIRTY-FIVE STORES NEVER HAD A CHOICE**, and that is the
  honest denominator for every stock claim in this project: capacity
  equals the opening level on twenty stores because M24 declined to
  invent tank sizes. The fifteen with room are exactly the ones a later
  milestone sourced a capacity for — the SPR, the US grain silo,
  india's crude reserve and all twelve LNG tanks.
- **THE PIN HAD M60's BUG ONE STEP FURTHER OUT, and monotonicity caught
  it again.** M60's pin releases `level - obligation_level`, correct for
  a CYCLE store (whose floor IS its obligation) and wrong for a FLOOR
  store with a positive opening, because `floor_in` composes opening and
  obligation BY MAX: the release hands back more than it took and the
  store spends the post-window months BELOW its curated opening.
  Measured on the US SPR: **−1,068.51**, a restriction making the world
  a thousand units cheaper, against **+7.54** for the corrected pin.
  M60 never hit it because it only pinned cycle stores and floor stores
  opening at zero; a sweep over all 35 hits it on the first row.
  `verify_locations` now RAISES on a negative penalty rather than
  reporting it, and
  `test_a_location_pin_restores_the_stores_composed_floor` checks the
  floor month by month so it says WHY.
- **The reduction proof**: the general instrument reads japan's free
  edge at **5.98377** against M60's hand bisection's **5.98391** — a gap
  of **1.4e-04 Mt inside its own stated 2.0e-03 resolution.**
- **A COUNT CORRECTED, NOT PATCHED: the LNG stores are TWELVE**, and
  have been since M31's own commit (checked against
  `8e3aa7d:data/world.json`). M31's notes, `CLAUDE.md` and M60's probe
  all said thirteen. **`argentina` consumes 0.7495 Mt/yr of LNG and has
  no tank** — 13 LNG consumers, 12 LNG stores. Nothing in the model is
  wrong; a published count was. Corrected and dated in `DATA_NOTES.md`
  and `CLAUDE.md` (both live), left standing in M60's probe and this log
  (both dated records). The $207.05/t-yr carry is identical on all
  twelve, as claimed. **Whether argentina should have a tank is a DATA
  question for the next round**, at the M50/M56 standard — logged, not
  decided.
- Suite **329 passed, 5 skipped** (M60's 323 + the six new tests);
  `verify.py --restart` PASS.
- **M60 (2026-09-13): THE LOCATION IS A TIE, AND M40's DIAGNOSIS IS
  WRONG. PHASE 13 BEGINS AND STOPS AT ITS STOP CLAUSE.** Forcing japan
  to hold JODI's observed 4.803 Mt through the seam costs **EXACTLY
  0.0e+00**; the free region runs to **5.984 Mt**, so the observed
  target sits **1.181 Mt inside it**; the world LNG seam total is
  **12.537 under every pin, level and nation**; and a 0.01% carry bump
  moves china's whole 8.603 Mt to zero without touching that total.
  Japan holds the pinned stock through both seam months and draws it in
  the event's FIRST shocked month — **it behaves exactly like a reserve,
  for nothing, and the model never chooses to.** So "a world planner
  insures collectively at whichever tank is cheapest" describes a choice
  that is not made: the sentence was describing M3.5's tie-break. Row
  (b): removing the ten unsourced free tanks leaves the seam total
  **identical** (12.537) with japan holding 7.185 — the asymmetry
  decides WHICH tank, never HOW MUCH. Row (c): the fungibility leak is
  **100.0%**, so the home-discharge rule is inert and its sourcing hunt
  is retired before it was run. Row (d) not reached, by the protocol's
  own rule. **Recommendation at the stop: M61 is a RETIREMENT AND A
  FLAG, not a mechanism** — the M2 determinacy discipline applied to
  stock location. A probe bug worth keeping: korea first read a NEGATIVE
  −21.64 penalty, and a restriction cannot make the world cheaper, so it
  could only be the instrument (the pin was overwriting korea's M54
  mandate and releasing it for ten months).
- **PHASE 13 IS SCOPED (2026-09-08).** The human chose
  NATIONAL STOCKPILES from a four-option hand (over duration surprise,
  data hardening round 4, and housekeeping-first) — M40's owned
  failure, on the deferred list since Phase 10 as "the most
  load-bearing gap". Spec drafted: `chokepoint_phase13_kickoff.md`
  (M60–M63); **adversarial review pass applied nine unconditional
  fixes and four answered questions into
  `chokepoint_phase13_kickoff_r2.md` — BUILD FROM THE r2** (the Phase
  10 and Phase 12 pattern). **The scoping
  session's measurement reshapes the phase**: japan's LNG store OPENS
  at **5.313 Mt** (capacity 8.391) against M40's unreachable **4.803
  Mt** target — the observed level is BELOW the opening, so japan needs
  to build nothing and the real failure is that its tank DRAINS. Three
  candidate causes are cheaper than an objective change and get
  eliminated first: a TIE-BREAK (LNG carry is 207.05/t-yr on all
  thirteen stores, identical, so the planner may be indifferent about
  location and M3.5's weights would be choosing it), the CURATION
  ASYMMETRY (**23.008 Mt of empty, obligation-free tankage** on floor
  stores opening at zero against **10.217 Mt** in japan's and korea's
  sourced cycle stores), and FUNGIBILITY (china's 11.835 Mt tank
  against 5.309 Mt/month of its own demand makes a home-discharge rule
  inert exactly where it would need to bite).
- **M59 (2026-09-08): ALL FIVE OVERLAND LANES CAPPED AS A SET, every
  figure fetched directly — the milestone the M58.9 revert asked for.**
  caspian__china 28.0, caspian__turkey 5.0, caspian__europe_med 37.3,
  russia__china 43.9, canada__united_states 98.65 Mt/yr; three of the
  five at GOVERNMENT tier. **Twelve ceilings, zero recollections** now
  bound the overland network. The flows are the SAME as M58.9's — 20.6
  Mt of Caspian crude still goes west through Georgia — but the claim
  is different: that flow now sits at 55% of a sourced 37.3 Mt with
  every neighbour bounded, where at M58.9 it sat on an infinite lane.
  **The system is bounded.** RZD's 174 Mt 'on connections with China'
  was refused as the port trap in a rail costume (it counts rail to
  Kozmino that then sails); the CER's crude-rail figure, refused at
  M58.9 for the wrong commodity, is now the crude half of a
  commodity-matched Canada-US ceiling. Share 1.0 on four edges, stated.
  The M58.9 open problem is CLOSED.
- **M58.9 WAS REVERTED on 2026-09-08 at the human's instruction, and
  the call was right.** A ceiling is not a fact standing on its own —
  it is a constraint whose effect is decided by what sits beside it.
  With four neighbours uncapped the sourced 28 Mt ceiling did not
  bound the system, it RELOCATED 20.5 Mt of crude onto the Middle
  Corridor (a route moving ~5 Mt of everything), so the dataset
  asserted a flow no source supports in its own baseline. **A partial
  cap is not a partial fix; it is a different error.** The world is
  byte-identical to M58.8 again. What survives: the sourced figure
  (held in the builder's comment, wired into nothing), the
  measurement that the lane is physically impossible, the failed
  hunts, and **the structural finding — the overland lanes must be
  capped as a SET.** Sourcing a ceiling is necessary and NOT
  sufficient; it also needs its neighbours.
- **M58.9 (2026-09-07): ONE OVERLAND LANE OF FIVE IS CAPPED, and the
  lesson is bigger than the cap.** `caspian__china` ceilinged at **28.0
  Mt/yr** (`timesca_kz_rail_2026`, direct fetch) — the first overland
  ceiling in the dataset. It binds instantly: the lane was carrying
  **48.5 Mt of crude and grain against a corridor that moves 28 Mt of
  EVERYTHING**. But every displaced tonne went straight onto
  `caspian__europe_med`, which is uncapped (0.000 → **20.498**), so
  **the implausibility moved rather than reduced**. M56 one level up:
  the overland lanes must be capped as a SET or the uncapped ones
  absorb the overflow. Only one could be sourced at acceptable tier —
  notably NOT canada__united_states, where the CER's directly-fetched
  1.2 MMb/d is crude-rail loading capacity and that lane carries GRAIN.
  **OPEN PROBLEM LOGGED: the overland system is not bounded**, and no
  overland result should be relied on until the other four are sourced.
- **M58.8 (2026-09-07): THE PIPELINE LEDGER IS CLOSED — zero
  recollection pipeline ceilings remain.** `canada__united_states__pipe`
  4.0 → **4.121 million b/d** from the Canada Energy Regulator's own
  pipeline profiles (Enbridge Mainline ex-Gretna 3.220 + Keystone 0.591
  + Express 0.310). **The endpoint test paid off a third time by saying
  what to LEAVE OUT**: Canada's 5.22 MMb/d total takeaway would have
  repeated the port error, because Trans Mountain's 890 Mb/d runs to the
  BC coast. Trans Mountain's Puget Sound spur (~240 Mb/d, crosses the
  border) is excluded because the CER does not publish it and the figure
  is search-summary tier — the ceiling is conservative by ~6%, stated.
  Solve bit-identical; census recollection 78 → 77 (83 at M56).
  **Base rate across the four hunts: two badly wrong, both the SAME
  port error; two sound.** The reusable rule is to check whether the
  pipe's terminal port sits in the DESTINATION country or the ORIGIN's.
- **M58.7 (2026-09-07): THE RECOLLECTION WAS RIGHT.** BTC's ceiling
  moved from `recollection` to `azmoe_btc_2026` — Azerbaijan's Ministry
  of Energy, a GOVERNMENT PRIMARY SOURCE fetched directly — **with its
  value unchanged at 1.2 million b/d**. Total cost 36,335.4518 →
  36,335.4518; the snapshot diff reports "no change" in every category;
  only the census moved (recollection 79 → 78). **Six of seven pipeline
  ceilings are now sourced**, the lone holdout being the Canada-US
  aggregate at 35.6%, binding nothing. **The base rate across the three
  hunts: ESPO badly wrong (2.7x), Druzhba/Baltic badly wrong (1.5x),
  BTC right to the digit** — and both wrong ones failed the SAME way, a
  pipeline-to-port read as a pipeline-to-destination. The reusable test
  is whether the port sits in the DESTINATION country or the ORIGIN's;
  BTC's is in Türkiye, so it never had the flaw.
- **M58.6 (2026-09-07) closed the successor M58.5 created, and there is
  no successor to it.** "Residual Druzhba/BALTIC crude capacity" had
  folded the Baltic Pipeline System into a pipeline-to-Europe ceiling,
  but BPS ends at the TANKER TERMINALS at Primorsk and Ust-Luga —
  **exactly the ESPO/Kozmino error of M58.5, twice in two independent
  recollections, both found by the same diagnostic.** Druzhba's sourced
  branches (`gem_druzhba_2026`): northern **49.8** mtpa, southern
  **16.7**, summing inside the 1.2-1.4 Mb/d the same page gives the
  system. Bill 36,327.3832 -> **36,335.4518**, +8.07 all freight, carry
  unmoved; 17.914 Mt of Russian crude sails to Japan instead of piping
  west. **EVERY BINDING PIPELINE IN THE MODEL IS NOW SOURCED** — three
  ceilings bind and all three are published figures; the two remaining
  recollection ceilings run at 61% and 36% and bind nothing.
  **A STORED FINDING WAS ALSO RETIRED**: M25's zero-carry drawdown
  timing turns out to have been a TIE-BREAK (the price path is flat at
  5.5500 with every step 0.0000), so its month-6 agreement with reality
  was an artifact; M25's primary carry-vs-gradient diagnosis is
  untouched.
- **M58.5 (2026-09-07) closed M58's top hunt item**, at the human's
  "fix russia__china__pipe next". **The recollection was the WRONG
  PIPE**: 79.67 Mt/yr is the ESPO TRUNK's 80 mtpa, which feeds both the
  China spur and the Pacific port at Kozmino — the pipe that actually
  crosses the border is the Skovorodino-Mohe spur at **30 mtpa**
  (`gem_espo_2026`, a consulted database citing energybase.ru and S&P
  Global; tier stated). Kazakhstan transit refused for a graph reason,
  written at the entry: 30 + 17.5 matches reality, 40 + 17.5 would
  invent capacity. Bill 36,296.5862 -> **36,327.3832**, +30.80 ALL
  FREIGHT, carry moved 0.0000; 49.673 Mt of Russian crude goes west
  instead of east and the cargoes it displaces sail to China. **Both
  binding pipelines are now SOURCED and no recollection ceiling binds
  the baseline** — the new top of the hunt is `russia__europe_nw__pipe`,
  which this reroute pushed from 24% to **90.7%** of its recollection
  ceiling. No direction test failed.
- **PHASE 12 IS COMPLETE (M56-M58 all committed, 2026-09-06; M58.5
  2026-09-07), and it STOPS HERE for the human's confirmation before
  Phase 13.** The
  re-run's verdict: **12 rows held, 9 moved as predicted, 0
  unexplained**, with the expectation written per row BEFORE the number
  was read. Two rows caught the expectation out and both are recorded:
  crude-through-the-strait moved because it is a percentage of a
  baseline that Europe moves (M26's like-with-like rule in a new
  costume), and the mandate's cost did NOT move — **89.8595 before and
  after, exactly 0.00e+00** — which measures M54's "perfectly local"
  across two worlds rather than within one. The IEA-wide split, named
  in advance as the row that should move, confirms M26 from the other
  side: Europe's draw more than doubles and the strait EMPTIES rather
  than re-mixing (total 81.3273 -> 55.6581, slackest month 1.0000 ->
  0.1460). **Clock neutrality was found EXPIRED** — M24's precondition
  was "no store may move" and Phase 6 added three cycle stores; nothing
  had been checking it. The census re-run says almost every remembered
  figure got LESS load-bearing, and the naive reading is wrong:
  shortage was what priced those perturbations, and this pair of worlds
  has stopped exposing them.
- **M56 and M57 (see below).** The human chose mapping (iii),
  crude oil equivalent, and "proceed as scoped" on 2026-09-06.
  **M57's headline: the frozen-store prediction held to 5.4e-10** —
  Europe's real tanks (5.5x the stock) moved ZERO flow and cost
  exactly their rent, 3,038.9059 predicted against 3,038.9059
  measured — which is what made the three changes separable. **And
  removing 105.8 Mt/yr of phantom European demand closed the shortage
  the 2026 scenario used to produce** (unmet 28.76 -> 0.0000), with
  four consequences: storage now erases 100% of the twin's gap (was
  90.0%); the LNG asymmetry closed without the tanks growing, because
  crude vacated the strait (total unmoved at 81.3273 Mt, spread
  0.00e+00, now pinned by value); the ceiling identity's PRECONDITION
  bit for the first time under the IEA-wide release; and **M40's
  window-insensitivity is OVERTURNED** (implied fear 0.10229 ->
  0.17437; window -1 0.23628, +1 0.13169). One warning left standing:
  `russia__china__pipe` now runs SATURATED at a recollection ceiling
  M56 measured as 2.7x too high, not carried because that figure is
  search-summary tier.
- **M56 stopped at its stop clause** (2026-09-06): the sourcing pass landed the Europe
  re-curation's evidence and reordered its own hunt. **THE DOUBLE
  COUNT IS CONFIRMED** — europe_nw + europe_med carry 100% of STEO's
  OECD Europe while united_kingdom, turkey and norway are separate
  nodes inside that same aggregate, overstating European crude demand
  by 105.8 Mt/yr; two independent EIA documents say so, and the
  corrected 2009/119 obligation (89.20 Mt) lands 4.6% from the EU's
  own published minimum (93.5 Mt) where the uncorrected one was 1.23x
  it. Eurostat is fetched DIRECTLY at the dataset's own December 2025
  baseline (emergency 107.7 Mt, crude component 43.7, total 154.2,
  cover 1.15x), the measure trap is resolved by the Directive's own
  Annex III factor of 1.065, and of four candidate mappings only two
  reproduce a compliant Europe — **(iii) crude oil equivalent, 111.9
  Mt, is recommended**. **The leverage census overturned the phase's
  own prediction**: the six remembered pipeline ceilings rank 25, 26,
  27, 78, 80 and 83 of 83 (worth 0.04% of the bill) while remembered
  PRODUCTION figures dominate (norway alone 20% of the bill), and the
  five uncapped overland lanes — invisible to the census, since an
  absent ceiling has no leaf to perturb — are worth 3.5x the pipelines
  under their own probe. **Awaiting the human on the mapping, and on
  whether to re-scope toward production.** Spec:
  `chokepoint_phase12_kickoff_r2.md` (build from the r2).
- **PHASE 11 IS COMPLETE (M50–M55 all committed, 2026-09-01), and the
  human confirmed it on 2026-09-06 by launching Phase 12.**
- **THE PHASE 11 RESULT, in one paragraph.** The model now carries
  NATIONAL LAW as data: a store may hold a sourced days-of-cover
  obligation, computed to a level by the loader, composed into its
  floor by max, released by `authorize_drawdown` exactly as a curated
  floor is (a real release IS a suspended mandate). The M50 hunt
  landed three statutory, subject-matched, feasible obligations — and
  one sourced ABSENCE that fired the circularity guard exactly as
  designed: japan has NO tank-level LNG mandate (METI's own deck), so
  the retrial moved to korea at the human's M50.5 re-scope. **The
  verdict: LAW IS A FLOOR, NOT A LEVEL.** Korea's mandated 1.1281 Mt
  held in all twelve months, the model sitting AT the legal minimum in
  every non-December month, while reality holds ~four times that — so
  the observed excess is dread and working stock, the things Phase 10
  priced; the japan finding (no law; all fear) and the korea finding
  (law; the excess still needs fear) are the same sentence. **The
  mandate's shadow price is on screen and refereed**: deep-empty
  months price at the full cryo rent 17.2542/t (the M48 convenience
  yield from a second instrument), December's column dual belongs to
  the year-end closing bound with the mandate at zero (the M51
  attribution rule — whose wrong version the probe's own assertion
  refused), and d(bill)/d(level) equals the attributed duals' sum to
  1.5e-08. **The knowledge instruments moved by the mandate's own
  size**: the value of foresight fell 39.2191 → 38.0910 (korea's
  floor to the digit — a mandate is warning that never expires) and
  the rolling implied hazard 0.05932 → 0.05732 — the law absorbed
  only ~3.4% of the dread while covering 23.5% of the level, because
  fear buys a logistics pre-build, not a level: **a mandate insures
  the first tonne, and is almost no substitute for dread about the
  rest.** Cost of the mandate: 89.86, +0.26%, footprint perfectly
  local. `VALID_OPS` is still 8; `solve()` still takes one argument.
- **THE CAVEATS PHASE 11 CARRIES OUT**: the planner is still ONE
  objective — an obligation is a constraint on a collective plan, not
  a nation choosing, so the mandate explains the level it names and
  never the motive; the korea crude mandate conflates the refiners'
  and KNOC layers in one store (said on its face); two sources are
  search-summary tier (`korea_papsa_40d`, `isprl_2026`) and say so;
  and the EUROPE RE-CURATION IS THE NAMED PHASE 12 DATA-HARDENING
  HEADLINE — the sourced 2009/119 obligation (90d NI / 61d
  consumption, verbatim) against Eurostat's observed 108.6 Mt (May
  2025) vs the model's 20.2 strategic-layer-only stores, deferred at
  the M50.5 stop because it moves the baseline by tens of Mt and
  crosses the crude-vs-products measure trap.
- Phase 11's spec: `chokepoint_phase11_kickoff_r2.md` (reviewed; the
  draft kept for the record). The M50 haul: japan crude 90d of imports
  (Oil Stockpiling Act 1975, METI FY2024-28 target verbatim); korea
  gas 9d of demand (KOGAS, heel excluded — the retrial's subject);
  korea crude 40d of sales (cut to 20d on 2026-05-29 for the 2026
  event); ISPRL capacity 5.33 MMT; the EU gas rule subject-MISMATCHED
  by definition (2022/1032: underground storage; LNG terminals
  excluded), so M52.5's fill_fraction shape was never needed.
- **PHASE 10 IS COMPLETE (M46–M49 all committed, 2026-08-30)** — its
  confirmation was given by launching Phase 11.
- **THE PHASE 10 RESULT, in one paragraph.** The world's dread now
  RENEWS: every month it solves one hedged LP over the months it has
  left, executes that month, and rolls forward to fear again — and
  nothing carries the fear between rolls but the calendar. Both
  reductions are bit-exact (a fearless roll IS `solve`; a fearless roll
  that learns a truth IS `solve_surprise`, parameter for parameter), so
  the new mode contains the two before it rather than replacing them.
  **The divergence this project has carried since M25 is closed**:
  asked what renewing fear holds the world's LNG at JODI's observed
  winter level, the answer is **5.93% a month** — and at that hazard
  the model holds 5.55 / 4.17 / 4.58 Mt through January, February and
  March where the fearless baseline holds NOTHING in any of them. M40's
  one-shot fear could not produce that shape at any probability. The
  arithmetic predicts it first-order (one month's cryo rent over the
  switchable tranche value, 0.05695 against 0.05932 — 4.2%), the rent
  moves it near one-for-one while the event's depth and duration move
  it not at all, and the premium's own shape is evidence: front-loaded
  on the winter it insures, negative in the final month as the
  year-end unwind returns what fear no longer needs. **And the fear is
  visible in the PRICES**: where dread holds a store flat, M23's carry
  identity stops applying and the forward curve goes FLAT (median step
  +0.001/t, 34 of 40 within 1/t) — the store pays its full
  17.255/t-month cryo rent and the price never rises to repay it, so
  the whole carry IS the insurance. A convenience yield, read off the
  solver's own duals rather than asserted.
- Phase 10 was **chosen by the human from a four-option hand: ROLLING
  FEAR** — over duration surprise, national stockpiles and data
  hardening round 3. Both structural
  recommendations confirmed: the mechanism is ROLLING ONE-BRANCH
  HEDGES (each month one hedged LP over the remaining horizon — "the
  feared closure begins NEXT month at hazard h / it stays quiet" —
  commit one month, roll, fear again; the renewal is the ROLL, not
  anything inside a single LP), and the backtest is the WINTER-HOLD
  IMPLIED-HAZARD extraction, closing M40's recorded rolling-fear gap.
  The spec is `chokepoint_phase10_kickoff_r2.md` (M46–M49) — **build
  from the r2**, which survived an adversarial review pass
  (kickoff-spec-reviewer, 2026-08-30; 5 unconditional fixes, the
  biggest three: onset and LEARNING are separate parameters so the
  h=0-with-truth reduction is exactly M35's signature; monotonicity of
  the quiet-year bill in h is MEASURED, never pinned, because no
  feasibility argument delivers it; the extraction target carries
  M40's location concession on its face — plus two approved additions,
  the FEAR-IN-THE-PRICES subsection and the roll-by-roll premium
  path). The plain `chokepoint_phase10_kickoff.md` is the pre-review
  draft, kept for the record. M46 (the probe), M47 (the mechanism),
  M48 (the backtest) and M49 (the console) are all COMMITTED.
  `shock.solve_rolling(world, feared, hazard, truth=None,
  announced=None)`; a rolled year measures **28.6 s** on the CLI and
  20–24 s in the warm server (the M46 estimate of 15–16 s was wrong and
  is corrected in `DATA_NOTES.md` in place). **`VALID_OPS` is still 8**
  — a renewing fear is a parameter of the QUESTION, like the
  announcement and the branch, never new scenario vocabulary — and
  `solve()` still takes exactly one argument, the M23 test surviving
  verbatim for the fourth phase running.
- **THE THREE CAVEATS PHASE 10 CARRIES OUT**, all on the scorecard's
  face: the implied hazard is **model- and event-conditional — an
  implied volatility, NOT a hazard rate** about the Strait of Hormuz,
  and is never written into the dataset; **inside any single roll the
  quiet branch still believes quiet FOREVER** (the renewal comes from
  the roll, not the LP — the honest twin of M35's "believe the
  baseline"); and **the planner is still a WORLD planner**, so the
  fear is held wherever tanks are cheapest — europe_nw, india, mexico,
  southeast_asia, turkey — and NOT in japan, whose observed stocks
  supplied the target. M40's owned failure, inherited intact.
- **The Phase 11 deferred list**, unchanged by this phase except for
  the item it added: NATIONAL STOCKPILES (M40's owned failure, and now
  the most load-bearing gap — Phase 10 conceded location to keep
  quantity), rolling PAST the contemplated event and dreading two
  things at once (this phase's own stated limits), risk aversion,
  duration surprise and discovery lags, floating storage, the
  per-buyer stop-prices, the six recollection pipeline capacities, and
  the uncapped overland lanes.
- **NOTE ON THIS FILE'S ORDER, recorded rather than fixed:** the header
  says newest-at-top, and M0–M41 obey it, but M42 onward were appended
  at the BOTTOM. M46 follows that recent practice so Phase 9 and Phase
  10 stay contiguous. Old entries are never rewritten, so the wart
  stands; read the tail for the newest work.
- **Committed:** M0 (repo scaffolding), M1 (the world, headless), M2 (the
  equilibrium solver, headless), M3 (shocks and deltas, headless), M3.5
  (both of M3's open bugs fixed), M4 (the map — Flask on port 5087,
  server-rendered schematic SVG, baseline view), M5 (the shock console —
  build/apply/stack scenarios in the browser, comparison views, impact
  report, save/load scenario files).
  **PHASE 1 IS COMPLETE, and the human confirmed it on 2026-08-24.**
- **PHASE 9 IS COMPLETE (M42–45 all committed, 2026-08-29), and it
  STOPS HERE for the human's confirmation before Phase 10.** The
  visual redesign: spec `chokepoint_phase9_kickoff.md`; the world THE
  STATISTICAL ATLAS (Minard's flow maps — width IS quantity, the
  grammar this model has spoken since M4), chosen by the human from a
  structured hand over the ECDIS watchstation and the category
  standard. M42 (the materials — probed local faces: Perpetua Titling
  cartouche, Century Schoolbook annotations, Franklin Gothic
  marginalia, Cambria figures; paper/ink/spot-ink tokens, headline
  figures as a printed sentence, the console in the plate's bottom
  margin, multiply-blended inks, the since-M5 [hidden]-vs-flex bug
  fixed), M43 (the cartography — graticule + double-rule frame,
  deliberately NOT a coastline because node xy is schematic; engraved
  marks, italic place names vs gothic straits, and the GHOST BANDS:
  emptied lanes print hatched at their old width, M3's intent reaching
  the lanes; 37 labels, zero collisions measured), M44 (every mode
  driven live to the digit — second-ink deltas, HEDGED/SURPRISE
  stamps), M45 (the finish — fresh reviewer: FIX with six findings,
  all applied — grain material with embedded provenance, engraved
  scrubber, marginalia selects, 1000px stack, imprint line — then
  SHIP; DESIGN.md written from the built world; the protected spine:
  overprint blending, tonnage widths, the alarm ink only for shocked
  states). PRODUCT.md and DESIGN.md now anchor future visual work.
- **PHASE 8 IS COMPLETE (M38–M41 all committed, 2026-08-27), and it
  STOPS HERE for the human's confirmation before Phase 9.** The fear:
  spec `chokepoint_phase8_kickoff.md`, subject chosen by the human
  ("go" on the deferred list's headline), both structural
  recommendations confirmed (one-branch expected-cost LP;
  probabilities as inputs plus the implied-fear backtest). M38 (the
  probe — hand-built branched LPs on the M34 toy; precautionary
  storage emerges as a staircase at the arithmetic indifference point;
  the conditional price identity exact in both determinate regimes),
  M39 (the mechanism — `solve_hedged` through the `_build`/`_extract`
  refactor, ordinary solves bit-exact by snapshot; the seam is a
  VARIABLE; S=1 delegates literally; knowing <= hedging <= fearless
  test-armed), M40 (the backtest — the implied fear p in
  [0.10322, 0.10332]: a ~10% chance of the four-month Hormuz closure
  prices the world's tanks at Japan's observed 4.803 Mt; the
  japan-target extraction FAILS IDENTIFIABLY — a world planner insures
  collectively, reality's stocks are national — and the unmet erased
  across the curve is M36's 39.219 tonne for tonne, splitting LNG
  12.537 + crude 26.68: the fear threshold is per-commodity, ordered
  by the rent on the tank; carry moves the implied p near
  one-for-one, window length not at all), M41 (the console — "the
  world fears:", the HEDGED badge, the amended explainer, driven live
  to the digit).
- **PHASE 7 IS COMPLETE (M34–M37 all committed, 2026-08-27), and it
  STOPS HERE for the human's confirmation before Phase 8.** The
  surprise: spec `chokepoint_phase7_kickoff.md`, subject chosen by the
  human, both structural recommendations confirmed. M34 (the probe —
  the stitch validated on hand LPs, every identity measured), M35 (the
  mechanism — `solve_surprise`, the reductions and both theorems
  test-armed, ordinary solves bit-exact by snapshot), M36 (the
  backtest — THE VALUE OF FORESIGHT IS THE PRE-BUILD, tonne for tonne:
  39.2191 Mt both, residual 0.0; the release channel survives surprise
  fully; 2022 knowledge-insensitive to the digit under its sourced
  announcement calendar; sensitivity rigid at the fourth decimal), M37
  (the console — "the world learns:", the SURPRISE badge, the amended
  explainer, driven live to the digit).
- **PHASE 6 IS COMPLETE (M28–M33 all committed, 2026-08-27).** The
  seasons: spec `chokepoint_phase6_kickoff.md`, confirmed 2026-08-26.
  M28 (sourcing pass — the shapes, and the LNG tank number LANDED),
  M29 (the probe; the human chose the per-store boundary rule off its
  measured table), M30 (the mechanism — profiles, the split rule, the
  demand-weighted price; bit-exact by zero-diff snapshot), M31 (the
  data — a January-origin calendar, sourced profiles, the LNG stores
  that CLOSE the M24 caveat, the US grain silo cycling
  343.9 → 63.6 → 383.5 → 343.9 with zero drift, no month short,
  nothing saturating), M32 (the backtest — the trough lands on the
  observed month with nothing fitted; the window sweep: the same
  Hormuz closure costs 2.2× more with no warning than with four
  months of it), M33 (the console — months carry their NAMES, the M27
  reversal the origin earned).
- **THE PHASE 6 RESULT, in one paragraph.** The world breathes.
  Harvests arrive in their sourced months, winters bid for LNG, one
  lane reverses with the seasons (US grain feeding Canada until the
  Canadian harvest comes south), the grain forward curve steps by
  exactly the silo's carry/12 — the theory of storage emerging, not
  asserted — and the undisturbed baseline scores against reality's own
  stock cycle: trough month EXACT, amplitude within 9%, robust to ±20%
  on every knob. The M24 LNG caveat is CLOSED with sourced physics
  (all the LNG tankage on earth ≈ 1.2 months of trade; it bridges
  57.1% of the 2026 LNG gap where the flat world said "nothing"), the
  strait ceiling identity survives the seasons to the last bit
  (81.3273 Mt, spread 0.00e+00), and WHEN now matters: 82.7 vs 37.9 Mt
  for the same closure landed at month 1 vs month 9, decomposing into
  warning time (saturates at 4 foreseen months) and the winter
  overlap. One honest divergence, recorded with its mechanism pinned:
  a riskless model dumps its winter tanks at the first chance where
  reality holds them for fear — M25's lesson, now visible in the
  baseline itself.
- **PHASE 5 IS COMPLETE (M22–M27 all committed), and it STOPS HERE for
  the human's confirmation before Phase 6** — the spec says so in as many
  words. Dynamics over time: the world got a clock. M22 (sourcing pass
  5), M23 (the mechanism), M24 (the data — tanks, silos and twelve
  months), M25 (the 2022 backtest), M26 (the 2026 backtest, given its
  duration) and M27 (the console — the clock on screen).
- **THE PHASE 5 RESULT, in one paragraph.** The world carries twelve
  months solved as ONE programme, and a world with one period and no
  storage is the old snapshot BIT-EXACT. 857.9 Mt sits in 21 sourced
  stores. Handed a sourced authorisation, the reserve **draws** — 100% of
  it, both times — and against a strait that actually destroys capacity it
  **bridges 55% of the gap and 73% of the crude gap**, through two
  channels that each erase exactly their own volume. The prices ARE the
  duals, per month: the contested months run 751/t against 4.63 after
  reopening, and the **carry identity holds to 1.80e-14** wherever a store
  sits strictly inside its bounds — calendar-spread no-arbitrage emerging
  from the LP rather than asserted. Two findings nobody predicted: **the
  ceiling pins the total through a strait and storage only picks the mix**
  (M14's premium finding restated with a new instrument), and **only stock
  held BEHIND a constraint frees capacity inside it**. One honest failure,
  diagnosed and accepted by the human: in an event with no scarcity the
  reserve empties as early as it is allowed, because waiting only pays
  when the month-on-month price rise covers the carry. And the whole thing
  is on screen — scrub a month and Hormuz reads 66 / 100 / 62%.
- **THE THREE CAVEATS PHASE 5 CARRIES OUT**, all stated in
  `DATA_NOTES.md`: there is **NO LNG STORE** (the capacity hunt came back
  empty, so "nothing bridges LNG" follows from an unretrieved number, not
  from sourced physics); **Europe holds only its strategic layer**; and
  the model has **perfect foresight inside the horizon** — no surprise, no
  panic, no hoarding beyond arbitrage — which is why tanks fill in month 1
  and the draw stops dead the month a shock ends.
- **THE M26 RESULT, in one paragraph: stocks bridge, and M25's one
  failure did not repeat.** Against the zero-storage twin of the same
  timed scenario, storage erases **50.15 of 91.11 Mt of unmet demand
  (55.0%), and 72.9% of the CRUDE gap**, through two channels that each
  erase EXACTLY their own volume (to ~1e-14): the SPR's headroom
  pre-building 26.68 Mt in months 1–2 with **no authorisation needed at
  all**, and the sourced 23.4652 Mt release. **LNG is untouched — 22.3296
  Mt short in all three worlds, identical to the tonne** — so the Phase 4
  overshoot (−100.0% in-window against an observed −93.2%) **survives the
  clock and is merely dated**, carrying M24's caveat that this follows
  from there being NO LNG STORE, an unretrieved number rather than
  sourced physics. The forward curve reads off the duals (crude 751/t in
  the window against 4.63 after — 162x at the US) and **the carry
  identity holds to 1.80e-14** in all five months the SPR sits strictly
  interior. **The reserve drew in every one of the four shocked months
  and none other** — M25's retrial, passed, confirming its diagnosis
  rather than merely clearing it.
- **M26'S UNPREDICTED FINDING: the ceiling pins the total, storage picks
  the mix.** Across four amounts of storage the total through the
  contested strait is **81.327 Mt every time — spread 1.42e-14 — at
  utilisation 1.0000**; only the composition moves (under an IEA-wide
  release crude 71.94 → 59.48 buys LNG 0.00 → 12.47, an exact swap).
  **This is M14's finding restated with a new instrument**, and it means
  the LNG "healing" in two sensitivity cases is crude vacating the strait,
  NOT the model learning to keep LNG sailing. **The geography is sharp:
  only stock held BEHIND the constraint frees capacity inside it** — the
  US SPR draws the identical 50.15 Mt either way and moves the mix not at
  all; japan (15.70) and south_korea (4.72) are what move it.
- **THE LIKE-WITH-LIKE TRAP, measured so it cannot reopen:** crude
  through Hormuz is **−74.3% in the contested months** (observed −77.3%)
  but only **−23.3% blended across the year**, because months 7–12 run
  clear and months 1–2 run ABOVE baseline while the world fills its
  tanks. Never score a blended year against a quarterly observation; the
  direction test asserts the two stay far apart.
- **RESOLVED (2026-08-26, by the human's instruction): the solve-speed
  test's bar was raised from 1.0 s to 3.0 s.** It was intermittent — one
  full-suite failure at 1.226 s, then 5/5 passes in isolation — because
  it still carried M2's bar, written when a solve was 14–38 ms, for a
  world M23 made twelve times wider, while `CLAUDE.md` recorded the
  human-approved bar for the timed world as ~3 s. Two bars for one solve;
  now one. The T=12 baseline measures **818–1121 ms, median 940** here,
  so 3.0 s is ~3x the median and a genuine slowdown still fires it. The
  reasoning lives in the test's own docstring, which tells the next
  person to find it red to measure the solve before touching the
  number. M25 stopped for discussion and THE HUMAN ANSWERED IT on
  2026-08-26: accept the timing residual as a documented structural
  finding (the M14 precedent) and proceed to M26, over three alternatives
  — an M25.5 that removes barrels instead of rerouting them, a probe of
  perfect foresight, and re-opening M24's carry curation. The reasoning
  that carried it: **M26's Hormuz 2026 is itself a capacity shock that
  creates real scarcity, so it is ALREADY the test of whether the reserve
  times its draw**, and M24's Hormuz worked example — draw spread 13.1 /
  11.4 / 9.1 / 6.2 / 5.7 / 5.7 across all six shocked months, with a
  pre-build ahead of them — says it probably will. **M26 therefore
  inherits an explicit obligation: report the drawdown SHAPE, not just the
  bridging volume, because it is the retrial of M25's one failure.**
- **THE M25 RESULT, in one paragraph, and it ends in a question.** Handed
  a sourced authorisation, the LP **draws — 100.0% of the 24.5566 Mt, and
  still 100% at ±20% on both the authorisation and the carry.** The draw
  is **gated right** (all of it inside the disruption window, none before)
  and **timed wrong**: peak month 3 against reality's 6, centre of mass
  3.35 against 6.96, shape correlation **−0.211**. The third question —
  does it send the barrels where the gap is — has **no answer, because
  this embargo makes no gap**: unmet demand is 0.0000 Mt with and without
  the release, so the tonnes displace PRODUCTION one-for-one instead
  (identity exact to 1.07e-14 Mt), hitting Iraq hardest. **The cause is
  one comparison**: waiting a month costs the carry (1.8325/t-month) and
  the biggest monthly price step this event produces is 0.9941/t, so
  waiting never pays. **Bisected: timing only appears below 8.1902/t-yr
  carry — 37.2% of the sourced figure — and at ZERO carry the peak moves
  to month 6, the month reality peaked.** The mechanism is alive and
  swamped, not absent. From the cost side: **79.5% of the release's value
  is carrying cost saved**, not scarcity relieved. **THE OPEN QUESTION FOR
  THE HUMAN:** (1) the disruption is too mild — real 2022 removed barrels
  where this scenario only moves them; (2) perfect foresight — a reserve
  that knows when the trouble ends holds nothing back; (3) the carry
  band's upper end does NOT help, since the bisection wants carry lower.
  Nothing was tuned toward any of them. Full record: `DATA_NOTES.md` M25
  and `snapshots/spr_2022_scorecard.json`. M24's headline:
  the dataset now holds **857.9 Mt of crude and grain across 21 stores**,
  `periods` is 12, and the stationary baseline holds exactly — storage
  flat to 0.00e+00, twelve identical months, and a bill that is the
  static bill plus the carrying charge to 6.9e-11. **The clock is neutral
  on all eleven shipped scenarios** (worst freight-bill gap 1.4e-09).
  Two caveats M25/M26 inherit and must state: there is **NO LNG STORE**
  (the capacity hunt came up empty, so the LNG asymmetry follows from an
  unretrieved number rather than sourced physics), and **Europe holds only
  its strategic layer** (0.5 months of cover vs the real EU's far deeper
  industry stocks). Also new: the carrying charge is **57% of the bill**,
  constant unless a scenario authorises a release, and
  `Solution.carrying_charge` exists so the total can be taken apart. M23's headline in one
  line: the world carries a clock, the T=1 no-storage reduction is
  BIT-EXACT (zero-diff snapshot on the real dataset), and the boundary
  rule is NOT the one the spec asked for — the probe showed
  `closing >= opening` drains every tank in month 1 and refills it in
  month 12 in the BASELINE, so a store's opening level is a floor in
  EVERY period, lowered only by the new `authorize_drawdown` op. The
  consequence M24–M26 must carry: **no store bridges anything unless a
  scenario authorises it**, and M22 already sourced the 2026
  authorisation that M26 needs. Solve time at T=12 on the real world:
  701 ms, against a ~3 s bar. **M24 owes `scenarios/` an
  `authorize_drawdown` worked example** — the house test re-arms itself
  the moment the dataset can carry one. The
  human confirmed Phase 4 by launching Phase 5 scoping and
  chose **dynamics over time** over three alternatives (the visual
  redesign, data hardening round 3, a crisis/classroom layer). Four
  scoping decisions, all confirmed: ONE LP with known duration (perfect
  foresight inside the horizon, stated on screen), a monthly 12-period
  grid, storage on all three commodities with per-commodity honesty
  (crude tanks + SPR sourced, USDA grain carryover, LNG near-nil via
  boil-off), scored against BOTH the 2022 US SPR release and Hormuz
  2026 re-cast with its real duration. The spec is
  `chokepoint_phase5_kickoff_r2.md` (M22–M27) — **build from the r2**,
  which survived an adversarial review pass (kickoff-spec-reviewer,
  2026-08-25; 13 fixes, the biggest three: the dataset stays ANNUAL and
  dividing by T is the solver's job; lossy stores open empty or the
  stationary baseline dies of forced make-up purchases; whole-horizon
  shocks must reproduce their static answers exactly because the
  closing-≥-opening boundary neutralizes storage — all ten shipped
  scenarios become a consistency check, not a drift hunt). The plain
  `chokepoint_phase5_kickoff.md` is the pre-review draft, kept for the
  record.
- **PHASE 2 IS COMPLETE (M6–M10 committed), and the human confirmed it on
  2026-08-25.** The human chose **data hardening** over the three
  alternatives (dynamics over time, the visual redesign, a crisis/classroom
  layer). The spec was `chokepoint_phase2_kickoff.md`. In one line: replace
  the dataset's weakest numbers with sourced or measured ones, then re-run
  the 2026 Hormuz backtest that scores them — and M10 did, with the results
  two bullets down.
- **PHASE 4 IS UNDERWAY (2026-08-25, confirmed by the human): tranched
  demand — fix M14's bang-bang rationing overshoot.** The spec is
  `chokepoint_phase4_kickoff_r2.md` (M16–M21) — **build from the r2**,
  which survived an adversarial review pass (kickoff-spec-reviewer,
  2026-08-25); the plain `chokepoint_phase4_kickoff.md` is the pre-review
  draft, kept for the record. In one line: split demand into tranches
  with sourced willingness-to-pay values so the LP can say "some paid,
  most did not" — scored against BOTH contested-Hormuz 2026 and the 2022
  Europe-outbids-Asia crisis, with tranche values anchored independently
  of both events, never tuned. **PHASE 4 IS COMPLETE (M16, M17, M18, M19,
  M19.5, M20, M21 all committed), stopped on 2026-08-25 for the human's
  confirmation before Phase 5.** At the M19 stop the human chose to
  source a crude willingness-to-pay (M19.5) before continuing.
- **THE PHASE 4 RESULT, in one paragraph.** The model can now say "some
  paid, most did not": demand carries sourced willingness-to-pay
  tranches (LNG cores at oil parity over switchable slices; a global
  crude core over a 7% elastic margin), the LP drops the
  cheapest-to-lose buyers first, and the console names who went without.
  Scored against two events: the 2022 Europe-outbids-Asia backtest
  emerges at the mechanism level (Europe served, every captive core
  held, 100% of the 28.9 Mt shed on price-sensitive tranches — geography
  half-wrong because one global recollection stop-price leaves freight
  to pick the shedders, and ±20% on that one number reproduces the
  observed geography); the contested-Hormuz overshoot STANDS at −100%
  vs observed −93.2%, values-vs-values, robust to 24/24 sensitivity
  perturbations — insurance cannot push Gulf LNG past crude and grain
  at any severity, so reality's 6 Mt lived in a WTP tail above oil
  parity that two tranches cannot see. Unplanned wins: M14's
  known-wrong grain row fixed itself (grain keeps flowing through the
  contested strait, as reality did), crude through Hormuz landed at
  −74.3% vs observed −77.3% (closest ever), and the bills stopped
  pricing every disappointed buyer as a captive Japanese power plant.
  Full record: `DATA_NOTES.md` M16 through M20.
- **THE M19 RESULT, in one paragraph.** The mechanism works where the
  data allows it — captive cores fed while switchable slices absorb the
  deficit, a fear-peel ladder stepping exactly at the switchable
  stop-price, bills that price shortage at what buyers would have paid —
  but **the contested-Hormuz overshoot did NOT close: LNG through Hormuz
  is −100.0% vs observed −93.2%, byte-identical to M14's allocation,
  robust to ±20% on every tranche value (20/20 hold).** Diagnosis:
  under a binding ceiling the LP compares a SOURCED LNG value (cores
  613.76/t) against the UNSOURCED crude penalty (1,000/t), and the
  penalty wins — LNG's flip sits below severity 0 in sweep v2. The
  waiting decision: (a) accept as structural-with-diagnosis and proceed
  to M20/M21, (b) insert M19.5 to source a crude willingness-to-pay,
  or (c) both in order. Full write-up: `DATA_NOTES.md` M19.
- **PHASE 3 IS COMPLETE (M11–M15 committed), stopped on 2026-08-25 for
  the human's confirmation before Phase 4 — and the human confirmed it
  the same day by launching Phase 4.** It was contested-strait
  rationing (DATA_NOTES fix #6), chosen by the human on 2026-08-25. The
  spec is `chokepoint_phase3_kickoff.md` — M11 through M15,
  committed after an adversarial review pass (kickoff-spec-reviewer,
  2026-08-25); read it before touching the engine. In one line: price a
  contested strait's war-risk per tonne from sourced components
  (rate × hull value ÷ cargo per transit) and measure whether reality's
  LNG-first collapse EMERGES from the price — never tune the premium to
  the answer; if it fails to reproduce 2026, stop and report.
  **M14 ANSWERED IT: the collapse emerges, and it OVERSHOOTS (model
  −100.0% vs observed −93.2%) — but M13 got four fifths of the way there
  first, which corrects M10's inference. See the next two bullets.**
- **THE PHASE 3 RESULT (M14), in three numbers.** LNG through a contested
  Hormuz falls **−100.0%** against crude's **−70.9%** — the LNG-first
  ordering reality had and the model never produced before, emerging from
  a premium derived from hull values and cargo sizes with nothing
  calibrated to the outcome. **The model's LNG stops sailing once war-risk
  insurance costs $9.98/t (severity 0.0958); 2Q26 charged $104/t, 10.4x
  that** (`snapshots/severity_sweep.json`, 30 solves, flips bisected).
  Two honest caveats, both written up in `DATA_NOTES.md` M14: the model
  OVERSHOOTS (reality kept 6 Mt/yr sailing; a linear programme with a
  uniform shortage penalty rations bang-bang and cannot say "some paid,
  most did not"), and ~37% of Qatar's LNG capacity was physically offline
  after Ras Laffan, which this scenario deliberately does not impose.
  **Under a BINDING throttle the premium does not change how much crosses
  — the ceiling does — it changes WHICH cargo crosses: unmet demand is
  273.3 Mt/yr either way, only its composition moves.** Hand-check, exact
  to 5e-15: the Hormuz congestion rent falls 989.1682 -> 978.1732 under
  the contest, a fall of exactly the 10.995 crude premium, because crude
  is the marginal cargo. Rent and premium are separable, which is what
  M15 must show on the panel.
- **M10's "it is a model question, not a data one" was too broad, and M14
  corrected it.** Byte-identical under two throttle factors rules out the
  FACTOR, not the dataset. M13's overland-lane fix moved LNG through
  Hormuz from −31.6% to **−82.6%** against the observed −93.2% — four
  fifths of the gap — because the location of the world's spare LNG
  capacity is what makes Gulf LNG substitutable, and a Canadian rail
  fiction had put that margin on Qatar instead of the US. Independent
  check nobody fitted: model baseline LNG through Hormuz went from 19.4%
  below the sourced observed 87.7 Mt/yr to **2.7% below**.
- **The 2026 backtest is re-run on hardened data, and hardening moved the
  model toward reality (M10).** The throttle factor was re-derived honestly
  — 0.227 was the transit ratio 4.9/21.6 applied to a ceiling that is NOT
  21.6 M b/d, letting 351 Mt/yr through when reality observed 244; it is
  now `0.1578 = 244.0 / 1546.1`. Result: the ordering of who gets hurt is
  right for the first time (Saudi −16.7% via the sourced East-West bypass,
  Iraq −78.7%, Kuwait −87.8%, vs observed −26.6/−55.3/−61.8 — M3 had
  Kuwait at 0.0% and Iran worst), crude through Hormuz lands at −78.6% vs
  observed −77.3%, and the LNG structural miss is unchanged (−31.6% vs
  observed −93.2%) — fix #6's problem, now the dominant backtest error.
  The full before/after table is the M10 section of `DATA_NOTES.md`, and
  `test_the_2026_backtest_direction_holds` now fires if the mechanism dies.
- **The world LNG balance is reconciled against a sourced global total
  (M9.5), and that check is new.** Every tonne of LNG imported was exported,
  so both sides of the model must tie out to `eia_lng_2025`'s 56.3 Bcf/d once
  the countries this 31-node model omits are added back — and they do, within
  0.5% on each side. The baseline is shortage-free, LNG prices are meaningful
  again, and `test_no_shortage_in_the_baseline` guards it. **Before M9.5 the
  LNG balance held only because omitted exporters roughly cancelled omitted
  importers — luck, which is why one sourced correction at M9 tipped it.**
- **The Phase 1 baseline is frozen** at `snapshots/phase1_baseline.json`
  (M6): total cost 12,185.0430, 78 flows, 93 prices, 427 quantities, world
  sha 9478568136c0. `python tools/snapshot.py` diffs the current world
  against it and is how every M7-M10 "document the diff" step is produced.
  A non-zero diff during Phase 2 is not a bug — it is the milestone's own
  documentation.
- **TWO snapshot fixtures, doing two jobs.** `snapshots/phase1_baseline.json`
  is frozen forever and answers "what has Phase 2 done so far" (this is the
  diff each milestone documents). `snapshots/current.json` is re-frozen at
  the end of every milestone and answers "has anything moved since sign-off"
  — that is what `tests/test_snapshot.py` guards. Re-freeze with
  `python tools/snapshot.py --fixture snapshots/current.json freeze --force`.
- **M7 measured the sea lanes, and the biggest thing it found was a Phase 1
  pricing error.** The lanes annotated "around the Cape of Good Hope" were
  priced at roughly their SUEZ distance — `saudi_arabia__europe_nw` was
  11,500 km against a true Cape distance of 20,954. The Cape was ~75% too
  cheap, so **every Suez result before M7 understated the damage.** Total
  cost 12,185.04 → 12,773.88. It also settled M2's short-hop relaying
  deferral (the SE-Asia crude relay went to zero) and corrected three wrong
  chokepoint assignments. ~~Watch `canada__united_states`: it keeps an
  overland estimate while sea lanes grew, and now implausibly carries 111 Mt
  of LNG.~~ **That watch item was the M13 wart, and M13 removed it**: the
  lane is `mode: overland` and carries crude and grain only. It keeps its
  overland distance estimate, which is still the honest outcome.
- **M6's sourcing pass came back three-of-six.** Panama has a real authority
  capacity figure; Suez has sourced 2023 cargo tonnage plus a ship-type
  split that gives `modelled_share` a starting point; both conversion
  constants are sourced. Not found: navigational-capacity studies for
  Hormuz, Bab-el-Mandeb and Bosphorus (they stay derived), NGA Pub. 151,
  country LNG imports, and UAE/Canada/Brazil crude-only production. The
  full memo is in `DATA_NOTES.md`. *(The Pub. 151 gap was resolved at M7 by
  the memo's own documented fallback: a third-party transcription, read and
  used only to spot-check searoute, with nothing from it entering the
  dataset. It is not a Pub. 151 check in the strict sense and M7 says so.)*
  Three things from that spec that are easy to get wrong and expensive to
  get wrong late:
  * **A chokepoint ceiling is `capacity_real × modelled_share`,** not a raw
    published figure. A published capacity covers all cargo; this model
    carries three commodities. Substituting one for the other would lift
    Suez's ceiling far above anything the model can route, and Suez would
    never saturate again — deleting "which chokepoint saturates next". A
    better-sourced number that makes the model answer a worse question is a
    regression, not progress.
  * **If a hardened ceiling binds in the BASELINE, stop and report it.** The
    baseline is the undisturbed reference everything is compared against;
    saturation with no shock applied means the ceiling or the share is
    wrong. Never quietly tune the share until it stops happening.
  * **`data/*.json` is in `verify.py`'s `SERVED_SOURCES`,** so regenerating
    `world.json` makes a running server stale and verify refuses rather than
    return a false green. Use `python verify.py --restart`. That refusal is
    the check working.
- **The console reaches the contest (M15), and the chokepoint panel
  decomposes the cost of passage.** A `contest:` control (chokepoint +
  severity) pushes `contest_chokepoint` onto the same modification list
  every other shock uses; the panel of a contested chokepoint shows
  `rent / scarcity · a dual` beside `war risk / fear · data` and their
  total, per commodity, because they are different KINDS of number and one
  merged figure would be untraceable. Driven live: fear-only bill 25,610.7
  and the contested backtest 286,624.5, both matching the CLI to the digit;
  the panel shows crude 978.17 + 11.00 = 989.17, LNG 978.17 + 104.17 =
  1,082.34. Every number is computed in `mapview.py` (`_contest_panel`),
  where tests read it. `PREMIUM_EXPLAINER` lives in `engine/solve.py`
  beside `RENT_EXPLAINER` so CLI and console cannot drift.
- **The app:** `app.py` (the only file that imports Flask) loads the world
  and solves the baseline once at startup, then serves the map page plus
  `/api/solution`, `/api/map`, `POST /api/shock` (plan -> apply -> solve ->
  diff per request, returns the shocked view model, impact report and
  freshly server-rendered SVG layers), and `/api/scenarios` (list/load/save
  scenario files, read per request by design). `mapview.py` (repo root,
  Flask-free) is the (world, solution) -> drawing-geometry translator, and
  `shock_view_model()` is its before/after counterpart; both are in
  verify.py's SERVED_SOURCES. Launch: `run.bat` or `python app.py`.
- **DEFERRED, by the human's decision (2026-08-24): the whole visual
  design.** Reviewing the shipped M5 page, his verdict was that the UI is a
  mess — "that generic AI look", cluttered panels, a non-distinct colour
  scheme, and a right-hand panel too small to read. He explicitly chose NOT
  to patch it now: it needs a serious design pass, possibly with outside
  tools, rather than a bandaid. **Do not restyle piecemeal.** Nothing
  depends on this — it is entirely cosmetic, every number is correct and
  reachable, and Phase 1's checkpoints are met. The diagnosis, recorded so
  it does not have to be re-derived:
  * *Typography is the biggest tell.* Default system sans for every single
    element, no hierarchy, and proportional figures — so before/after
    columns of numbers do not line up. A tabular/monospace face for data
    would fix both at once.
  * *Uniform geometry.* The same ~6px radius and the same padding on every
    button, chip, stat and panel, so nothing reads as more important than
    anything else.
  * *No contrast steps.* Navy chrome on navy background on navy panels;
    the commodity colours are the only saturated things on screen.
  * *Chrome crowds the content.* Four stacked rows (title, stats, filters,
    two console rows) sit above the map, and the report is squeezed into a
    360px sidebar that starts below all of it.
  * **Constraint any redesign inherits:** the offline invariant forbids web
    fonts and external assets (`tests/test_invariants.py` greps templates/
    and static/ for URLs). Character has to come from locally-installed
    stacks, layout and colour.
- **The shock engine:** `engine/shock.py`. `load_scenario`, `plan`,
  `apply`, `diff`, `cheapest_route`, and the CLI. Two solves in ~25 ms.
  TEN scenarios in `scenarios/`, one worked example per operation — plus
  `russia_oil_embargo.json` for M13's optional `commodity` on `close_edge`,
  which is a new meaning for an old op and so needs its own example (a test
  demands it).
  `python -m engine.shock --list` names them.
- **The solver:** `engine/solver.py`. One joint multi-commodity min-cost
  flow through scipy/HiGHS, solving in 14–38 ms. `engine/solve.py` is the
  report. Baseline total system cost **13,008.5** after M13 (12,802.3 after
  M9.5; 17,049.9 at M9, when the baseline was in LNG shortage; 12,773.9 at
  M8; 12,185.0 through Phase 1). **No unmet demand.**
  Busiest chokepoint Hormuz at 61.7%, then Malacca 56.5% and Suez 48.9%.
  No chokepoint binds in the baseline, so every congestion rent is
  legitimately zero — they arrive with the shocks. M13 moved all three:
  Qatari LNG now serves China through Hormuz and Malacca directly instead
  of being displaced by fictional Canadian cargo, and sends less to the
  Mediterranean, which is why Suez fell.
- **Dataset:** `data/world.json` — 31 nodes, 109 edges, 6 chokepoints, three
  commodities, baseline year 2025, everything in Mt/yr. Regenerate with
  `python tools/build_world.py`. Provenance is attached to every one of its
  525 quantities (M18 added 16 tranche quantities): **87 sourced, 230
  derived, 156 computed:searoute@1.6.0, 52 unverified recollection** —
  the +10 recollection are the tranche splits and the switchable value,
  each labelled on its face; the switchable 303.01/t is now the weakest
  number in the dataset after the six pipeline capacities.
  *(Superseded figures for the record: 509 quantities / 42 recollection
  from M12 through M17.)* `python -m engine sources` prints the census
  from the data itself. The recollection trajectory: 149 → 53 at M7, held
  at M8, 47 at M9, 42 at M9.5 (the `eia_faq_709:total_liquids` tier is
  empty and the loader runs warning-free), then **up to 52 at M18 by
  honest labelling**. What recollection holds: 23 node figures and 19
  edge quantities — 8 pipeline distances and 5 overland lanes (both
  deliberate, see M7) plus **6 pipeline capacities** that no hunt has
  reached — and now the 6 tranche splits and the switchable stop-price
  from M18.
  *(The count was corrected at M6 — this line still read 400/72/193/135, the
  M1 figures, after M2 added 13 lanes. `DATA_NOTES.md`'s stale counts and
  its three born-at-M1 caveats were brought up to date at M10.)*
- **Solves are two HiGHS calls, not one** (M3.5). The second picks a
  canonical plan among the equally cheap ones so a diff shows cargo that
  moved rather than cargo the solver was indifferent about. ~45 ms for the
  pair. `Solution.tie_broken` says whether it worked.
- **A price is `dual + shortage_bound_dual`** (M3.5), because demand sets
  both the IN row's right-hand side and the ceiling on that node's shortage.
  The second term is zero except at a region receiving nothing.
- **`shock.verify_prices(world)`** measures every price by adding a tonne of
  demand and re-solving — the complete check, ~2 s. `--verify-prices` on the
  shock CLI. Run it before believing a new scenario's prices.
- **Read the freight change, not the tonnage,** in any reroute figure. Not
  because of tie noise any more (M3.5 fixed that), but because it is the
  honest measure: `Diff.freight_delta`.
- **The weakest number, now HALF fixed and fully labelled (M8):** a
  chokepoint ceiling is `capacity_real x modelled_share`, and a
  `capacity_basis` field names what kind of ceiling it is. **Panama** has the
  canal authority's own maximum-sustainable capacity (`authority`);
  **Malacca** a study figure (`study`); **Suez** the SCA's record-year cargo
  tonnage, which is observed traffic rather than an engineering ceiling
  (`observed_peak`). **Hormuz, Bab el-Mandeb and the Bosphorus have no
  published capacity at all** — they keep M1's derived number, relabelled,
  with `modelled_share = 1.0` because that number is already a
  three-commodity ceiling. Still top of the fix list, but the weakness is now
  on screen instead of buried. Every share is argued in `DATA_NOTES.md`.
- **No chokepoint saturates in the baseline, and that is now a TEST**
  (`test_no_chokepoint_saturates_in_the_baseline`). If a future data change
  makes one bind with no shock applied, that is a finding about the ceiling
  or the share — never something to tune away by nudging the share down.
- **Port:** 5087. Surveyed every `verify.py` on this machine at M0: 5055,
  5077–5086, 8501, 8503 and 8504 are taken by other projects; 5000 is Flask's
  default and belongs to nobody. The registry lives in
  `tests/test_invariants.py` (`FORBIDDEN_PORTS`).
- **Identity marker:** `Chokepoint · world trade network` (must appear on
  every page; `MUST_CONTAIN[0]` in verify.py).
- **Environment:** `.venv` with scipy 1.18.1, numpy 2.5.2, flask 3.1.3,
  pytest 9.1.1 on Python 3.13.15.
- **Model pin:** `claude-opus-5` in `.claude/settings.json`. The kickoff said
  Sonnet; the human raised it to Opus on 2026-08-24.
- **Engine API contract (kickoff §5):** `load(path) -> World`,
  `solve(world) -> Solution`, `apply(world, scenario) -> World`,
  `diff(before, after) -> Diff`. The invariants tests already encode the
  shapes each must return — see "Shapes locked at M0" below.

### Shapes locked at M0 (cheap to change now, expensive later)

`tests/test_invariants.py` had to commit to what the engine returns in order
to check §2's rules at all. Everything is a **list of JSON-friendly records**,
so it serialises straight to the browser and diffs cleanly in git:

- `solution.total_cost` — float
- `solution.flows` — `{"edge", "commodity", "volume"}`
- `solution.shortages` — `{"node", "commodity", "volume"}`
- `solution.prices` — `{"node", "commodity", "price"}`
- `solution.duals` — `{"node", "commodity", "value"}` (the raw solver output
  the prices are derived from, kept so the screen number is traceable)
- `solution.utilizations` — `{"chokepoint", "used", "capacity", "utilization"}`
- `engine.solver.SHORTAGE_PENALTY` — a named, inspectable module constant
- `engine.solver.conservation_residuals(world, solution)` — returns
  `{"node", "commodity", "residual"}` so the conservation test can check the
  model's own arithmetic rather than re-implementing it
- scenario = `{"modifications": [{"op": "close_edge", "edge": <id>}, ...]}`

The tests read these through a `_get()` helper that accepts either an object
or a dict, so dataclass-vs-dict is still an open choice at M1.

---

## Milestones

## 2026-08-27 — M41: The console — the fear on screen (PHASE 8 COMPLETE)

- Shipped: the "the world fears:" row in the console's existing style —
  the modification list becomes a FEARED future at a probability
  (default 10.3%, M40's implied fear), revealed at a branch month;
  POSTed through /api/shock, which STAYS a pure stateless pipe
  (solve_hedged is deterministic given its inputs, like the other two
  modes); `vm.contemplated` server-computed in mapview from the
  SOLUTION's own branch records, with the HEDGED badge following the
  SERVER's answer, never the inputs; the two knowledge modes refuse to
  combine (plain-English 400; the client switches the other off
  visibly); the FORESIGHT_EXPLAINER (shared CLI/console, the M15 rule)
  now names the hedge mode. Two app tests (the pipe's numbers checked
  against a direct solve_hedged call, refusals as 400s; the control
  and explainer shipped). Driven in the live browser:
  hormuz_2026_timed contemplated at 10.3% / month 3 — expected bill
  36,497.1 against the 34,110.1 baseline (the premium on screen),
  branch realized costs 34,437.83 / 54,430.54 and event unmet 36.859
  matching the M40 scorecard TO THE DIGIT, southeast_asia's stock
  strip filling 1.348 Mt at the seam (M40's rescore figure for that
  node), badge swap on mode change with the surprise bill 75,478.6
  reproduced, zero console errors. Full suite green;
  `verify.py --restart` PASS.
- Deferred: nothing new. The Phase 9 leading candidate remains THE
  VISUAL REDESIGN (named by the Phase 8 kickoff).
- Open bugs: none.
- Decisions:
  * **The checkpoint's japan-strip prediction was OVERTAKEN by M40's
    finding, and is recorded as such rather than reinterpreted**: the
    kickoff (written before M40 ran) expected the contemplated winter
    event to hold stock in JAPAN's strip; M40 measured that the world
    planner holds its fear in southeast_asia/india/europe_nw and
    japan's own tanks stay empty at any p. The checkpoint's substance
    — precautionary holdings visible in the strips, the premium in
    the bill — is verified on the nodes that DO hold.
  * **In contemplate mode the view model draws the BASELINE world**:
    nothing physical changed today, so lanes render open and Hormuz is
    not greyed — the feared ops still appear as chips, and the
    only thing that moves is the expected plan. A fear is not a
    closure.

**PHASE 8 IS COMPLETE (M38–M41 all committed, 2026-08-27), and it
STOPS HERE for the human's confirmation before Phase 9.**

## 2026-08-27 — M40: The backtest — the implied fear, extracted

- Shipped: `tools/m40_fear.py` + `snapshots/fear_scorecard.json` — the
  extraction the kickoff promised, run against the frozen
  `hormuz_2026_timed` (WITH its release — the feared future includes
  the known policy response), revealed at month 3; and the direction
  test (`test_the_implied_fear_extraction_direction_holds`). TWO
  findings, not one:
  * **The japan-target extraction FAILS IDENTIFIABLY** — flat at zero
    through p = 0.2, and the diagnosis is measured: even FORESIGHT
    drains japan by February (path 1.10 → 0.00, unmet 3.051) and parks
    the pre-build in china/india/europe_med's spare tanks. A world
    planner insures COLLECTIVELY at the cheapest tank; reality's
    stocks are NATIONAL. No p can close what p = 1 leaves open — owned
    by the central-planner design, never tuned.
  * **Re-targeted on the world's seam stock, the fear prices the
    tanks**: implied p ∈ [0.10322, 0.10332] — a ~10% chance of the
    four-month closure holds the world's LNG at Japan's observed
    4.803 Mt. Robust to the target (halved → 0.097, doubled → 0.131),
    and explained first-order by arithmetic: p* = two months' cryo
    rent / switchable tranche value = 34.51/303.01 = 0.114, less a
    freight wedge.
- The decomposition is the depth finding: across the curve the unmet
  erased is **39.219 Mt — M36's value-of-foresight to the digit** —
  equal to the all-commodity seam gain tonne for tonne (M26's identity
  on the fear axis), splitting into LNG 12.537 + crude 26.68 (M26's
  SPR-headroom figure), and the crude channel prices in at p ≈ 0.005:
  **the fear threshold is per-commodity, ordered by the rent on the
  tank**. Insurance table at the implied p: premium 327.71 buys
  21,048.06; break-even 0.0153 ≤ implied p is a THEOREM (fearless is
  feasible for the hedged programme; its event cell IS solve_surprise,
  75,478.60 to the digit — the Phase 7 cross-check). Sensitivity:
  carry ±20% → 0.127/0.079 (near one-for-one with the rent); window
  ±1 month → IDENTICAL to the digit (the seam prices the ONSET;
  logistics saturate before duration matters).
- Deferred: the ROLLING-FEAR GAP, stated not modelled — the null
  branch dumps the moment the branch resolves quiet ([0,0,0,0]);
  reality rolls its fear forward month after month, so the observed
  MARCH level needs next month's fear. Rolling-horizon territory.
- Open bugs: none.
- Decisions:
  * **The failed extraction is reported AS a failure**, with its
    measured cause, and the salvage (the world-total target) is
    labelled a re-targeting, never a fix. The scorecard carries both.
  * **The honesty clause on every output**: the implied p is model-
    and event-conditional — an implied volatility, not a hazard rate —
    and is never written into the dataset as fact.

## 2026-08-27 — M39: The mechanism — solve_hedged, one builder, no duplication

- Shipped: the M39 refactor first — `solver.solve()` split into
  `_build` (the matrices) / `_extract` (the read-out, with a
  `dual_scale` divisor) with `solve()` their composition, ZERO
  snapshot differences — then `shock.solve_hedged(world, branches,
  branch_month)`: the one-branch-point stochastic LP assembled
  BLOCK-WISE through the same builder (a `_head_world` front-slice +
  S `_remaining_world` tails, the seam stock a VARIABLE with +retain
  coefficients into every branch's first month, objective p-scaled,
  ONE HiGHS call, the M3.5 canonical tie-break over the joint
  columns). Cycle stores' closing bounds bite per branch
  (`year_opening` does the head-suppression trick: 0.0 turns the
  head's closing bound off). Hedged Solutions carry EXPECTED values in
  the locked shapes (stated) with per-branch conditional Solutions in
  `branch_detail` beside them and the 2x2's realized cells in
  `branches`. S=1 delegates literally (bit-exact both flavours). CLI:
  `--contemplate --probability P --branch-month B`. Four invariants:
  the delegation reductions; knowing <= hedging <= fearless on the
  shipped scenario (the fearless event cell IS solve_surprise — the
  Phase 7 cross-check free); the rejections (sum != 1, p <= 0, branch
  rewriting the shared past, branch month < 3, signature pins,
  VALID_OPS 8); expected-shape consistency. Full suite green; verify
  PASS. Real numbers: at p=0.2 the event branch's unmet equals the
  PERFECT-FORESIGHT figure (28.764 — fear buys complete
  pre-positioning), premium 605 in the quiet branch; joint solve 2.2 s.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **branch_month >= 3 is a stated v1 limit**: at 2 the shared block
    is a single-period world and the M23 no-store-columns rule severs
    the stock link. The rejection says so in plain English and points
    at solve_surprise for at-onset questions.
  * **The S=1 reduction is the delegation, not the assembly** (the M35
    a=1 pattern): a block matrix cannot be column-identical to the
    monolith, so certainty returns the ordinary solve literally.

## 2026-08-27 — M38: The probe — the branch on trial (PHASE 8 BEGINS)

- Shipped: the Phase 8 kickoff (the human said "go" on the deferred
  list's headline — stochastic risk — and confirmed both structural
  recommendations: the one-branch-point expected-cost LP, and
  probabilities as inputs with the implied-fear backtest) and
  `tools/m38_probe.py` — hand-built branched LPs on the SAME toy M34
  used (imported, so the stitch cross-checks are apples to apples).
  Every kickoff identity measured: the S=1 collapses exact
  (0.00e+00); PRECAUTIONARY STORAGE EMERGES as a staircase (0/10/30
  tonnes held as p crosses 0.002/0.005/0.01) with the first step
  landing on the arithmetic indifference point p* = carry/avoided-loss
  ≈ 0.002; the conditional price identity exact in both determinate
  regimes — (dual+ub)/p == PENALTY at fully-cut months (the M3.5
  two-dual identity wearing a probability) and dual/p == PENALTY at
  interior shortage; knowing <= hedging <= fearless at every p; the
  insurance table (premium 160 buys 29,600, break-even ~0.0054); the
  year-end cycle bound biting in EVERY branch; sizing ×1.17–1.83.
- Deferred: engine work to M39, per the spec.
- Open bugs: none.
- Decisions:
  * **The seam is a VARIABLE now** — the LP chooses the shared closing
    stock knowing every branch pulls on it; that one change is the
    whole formulation difference from Phase 7's stitch.
  * **The hedge's echo recorded**: the null branch's first month
    prices NEGATIVE — insurance gluts the quiet state (M29's surplus
    relief as the price of fear where nothing happens). Real
    economics, emerging unasked; the M40 write-up owns it.

## 2026-08-27 — M37: The console — the surprise on screen (PHASE 7 COMPLETE)

- Shipped: the "the world learns:" control (from the start / at month
  N) in the console's existing style, POSTing `announced` through
  /api/shock — which STAYS a pure stateless pipe (solve_surprise is
  deterministic given its inputs); `vm.announced` server-computed in
  mapview (the M4 rule) with the SURPRISE badge following the SERVER's
  answer, never the select; plain-English refusals arrive as 400s the
  status line shows; the FORESIGHT_EXPLAINER (shared CLI/console, the
  M15 rule) now names the surprise mode and DROPS its stale "month 1 is
  the first shocked month" claim, wrong since M26 measured pre-build.
  Two app tests (the pipe's numbers checked against a direct
  solve_surprise call; the control and explainer shipped). Driven in
  the live browser: hormuz_2026_timed loaded from the picker at
  52,448.8, "at month 3" selected — 75,478.6, the engine's number to
  the digit, badge shown, ZERO console errors. verify --restart PASS;
  full suite green. No restyle.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **The badge follows vm.announced, never the select** — one source
    of truth, the solve that actually ran.

**PHASE 7 IS COMPLETE (M34–M37 all committed), and it STOPS HERE for
the human's confirmation before Phase 8 — the spec says so in as many
words.**

## 2026-08-27 — M36: The backtest — what knowing was worth

- Shipped: `tools/m36_foresight.py` and
  `snapshots/foresight_scorecard.json`. (a) The 2026 strait told when:
  unmet 28.76 / 52.58 / 67.98 Mt at three / one / zero months'
  warning — and THE VALUE OF FORESIGHT IS THE PRE-BUILD, TONNE FOR
  TONNE (39.2191 both, residual 0.0): M26's channel identity
  reappearing on the information axis. The release channel survives
  surprise fully (erases exactly its own 23.4652 at every announcement
  month — the authorisation arrives with the news). The M32 separation
  delivered: same window, shock alone, foreseen 52.23 vs surprise
  91.45 — a pure knowledge term of 39.22, season removed. (b) 2022
  under its SOURCED announcement calendar (March 1, doe_spr_history):
  KNOWLEDGE-INSENSITIVE to the digit — the stated-in-advance
  expectation (the early-dump is carry-driven) held, and more: a
  no-scarcity event gives the early months nothing worth doing, so
  knowing early was worth exactly nothing. (c) Sensitivity: carry
  ±20%, window ±1 month — the value of foresight identical to the
  fourth decimal, pinned by the warning months' logistics slack and
  nothing else; zero sign flips. Direction test added; full suite
  green.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **The like-with-like rule gains its information axis**: a surprise
    figure may only be compared against its SAME-WINDOW foresight
    twin. The direction test pins the identities, not the raw bands.
  * **The December spillover is recorded, not pinned**: the tail
    honours the silo's year-end bound — a property of the seasonal
    dataset the surprise inherits, owned there.

## 2026-08-27 — M35: The mechanism — solve_surprise, built as probed

- Shipped: `shock.solve_surprise(world, scenario, announced)` — the
  stitch, exactly as M34 validated it: stage 1 believes the baseline
  and commits months 1..a-1; stage 2 re-solves the remaining horizon on
  the shocked world via `_remaining_world` (T'/T rate scaling, sliced
  profiles, re-based period state and authorizations, compounding-exact
  loss rates, a shifted calendar_origin). `Store.year_opening`
  (instrumentation-only, default None ≡ today bit-exact — snapshot:
  ZERO differences) carries the YEAR's opening across the seam for BOTH
  boundary rules — generalised from the kickoff's `closing_floor` when
  the build found floor stores need it too (a spare-capacity tank's
  transient seam stock must not become its floor).
  `Solution.period_costs` (the bill by month, the solver's own numbers,
  sum == total within tie drift) and `Solution.announced` added beside
  the locked shapes. Committed months' prices are the BELIEVED duals,
  marked `pre_announcement` per the M34 decision. CLI: `--announced N`
  with a SURPRISE header. Six new invariants: the a=1 bit-exact
  reduction, no-op time-consistency, both theorems on the shipped
  backtest, the bill decomposition, plain-English rejections +
  signature pins, the pre_announcement marking. Full suite green;
  verify PASS.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **First real numbers, ahead of M36**: on hormuz_2026_timed,
    foresight leaves 28.8 Mt unmet; one month's warning 52.6; surprise
    at onset 68.0 — and the surprise's shortage months include
    DECEMBER, the tail scrambling to honour the silo's year-end bound
    with fewer planning months. M36 decomposes all of it.
  * **The believed stage is the baseline, and the periodic-baseline
    invariant is what makes the tranche bookkeeping exact**: no month
    short before the announcement means every stitched shortage lives
    in the tail (asserted in code, not assumed).

## 2026-08-27 — M34: The probe — the surprise stitch on trial (PHASE 7 BEGINS)

- Shipped: the Phase 7 kickoff (the human chose the subject and
  confirmed both structural recommendations: the SURPRISE STITCH over
  pure myopia, and minimal console exposure at M37) and
  `tools/m34_probe.py` — hand-built LPs, the M29 method, no engine code
  touched. Every kickoff identity measured: a=1 ≡ foresight 0.00e+00;
  no-shock time-consistency 0.00e+00; the seam exact with the cycle
  store's year-end bound biting at the ORIGINAL opening (the
  `closing_floor` design validated); both theorems (surprise >=
  foresight; earlier news never hurts) across the whole announcement
  range; the value-of-warning STAIRCASE (unmet 0/0/0/0/20/30 as
  warning shrinks, saturating at the import channel's spare capacity);
  an authorisation re-based across the seam correctly; stage-2 prices
  = duals to 3e-08 in determinate regimes; the engine T'/T
  representation identity exact.
- Deferred: engine work to M35, per the spec.
- Open bugs: none.
- Decisions:
  * **Toy-design lesson, the M29 genre**: the first toy's silo covered
    the whole lean season, so the "strait closure" closed an idle lane
    and foresight measured worth exactly NOTHING — a null instrument.
    The M36 backtest must check its shock actually binds on the
    believed path.
  * **The old kinks survive the stitch unchanged, and nothing new
    breaks**: store-exactly-empty (gap = one carry step) and the
    staircase corner (dual 12 vs measured 996 — the M3 kink wearing
    the stitch, kept as a labelled exhibit). verify_prices-style
    perturbation stays the referee.
  * **Committed months report BELIEVED duals, labelled, not
    "corrected"**: the seam term is real (+2 to +4 on the toy,
    measured) and its correction is exactly as vertex-unstable as the
    exhibit — M35 marks pre-announcement months rather than inventing
    a number.

## 2026-08-27 — M33: The console — the seasons on screen (PHASE 6 COMPLETE)

- Shipped: month NAMES, because the dataset earned them — M27's "no
  month names" decision REVERSED deliberately per the kickoff's decision
  5: `mapview._month_labels` computes Jan–Dec from `calendar_origin`
  (the JS only reveals; a world with no origin still gets numbers, and a
  toy test pins that), the scrubber readout says "Aug · 0.0 Mt unmet ·
  851 Mt in tanks · 27.1 Mt drawn", store rows and authorisation chips
  name their months, and the timeline table stays NUMERIC on purpose
  (the CLI-match exception, preserved). The baseline ships twelve layer
  sets — the M27 stationary short-circuit legitimately never fires on a
  world that breathes — and the page measures 868 KB (vs M27's 241
  stationary / 907 shocked), pinned under a loose ceiling test so
  payload growth cannot pass unnoticed. Driven in the live browser:
  scrubbed to August, opened the US panel (silo line "343.9 Mt opening,
  383.5 capacity, Aug 90.7 → 63.6, drew 27.07, 2.1 months of cover",
  stock strip cycling 300→64→376→344, cover 9.9→2.1→11.4), ZERO console
  errors; `verify.py --restart` PASS; full suite green.
- Deferred: the visual redesign, still, on principle — nothing was
  restyled.
- Open bugs: none.
- Decisions:
  * **Labels are server-computed, JS-revealed** (the M4 rule): the
    month names exist in the view model first, and `month_layers`
    carries them to the scrubber.
  * **The payload ceiling is a measurement with teeth** (1.4 MB against
    the measured 868 KB): if it fires, re-measure and either accept the
    new number out loud or revisit M27's render-all-twelve choice —
    never just raise the number.

**PHASE 6 IS COMPLETE (M28–M33 all committed), and it STOPS HERE for
the human's confirmation before Phase 7 — the spec says so in as many
words.**

## 2026-08-27 — M32: The backtest — does the model breathe on reality's calendar?

- Shipped: `tools/m32_seasons.py` and `snapshots/seasons_scorecard.json`
  — the first backtest to score the BASELINE. (a) The US grain cycle:
  trough lands EXACTLY on the observed month (August), amplitude ratio
  1.088, near-harvest points −2.0%/−2.0%, deep summer −34.1% (the
  one-silo-serves-the-world structure, stated); nothing was fitted to
  the stocks series. (b) Sensitivity: carry ±20% (grain and LNG) and
  harvest amplitude ±20% flip NOTHING. (c) The LNG winter divergence
  recorded: reality holds 4.7–4.9 Mt through Jan–Mar, the model dumps
  to zero — M25's carry-vs-gradient rule measured again; the mechanism
  footprint is pinned so it cannot change silently. (d) THE WINDOW
  SWEEP: the same 4-month Hormuz closure costs 82.7 Mt landed at month
  1 vs 37.9 at month 9 — a 2.2× swing from nothing but the calendar,
  decomposing into warning time (damage SATURATES at ≥4 months of
  foreseen lead — three late windows identical to a tonne) and the
  winter LNG overlap. Direction test added; full suite green.
- Deferred: nothing new.
- Open bugs: none. One transcription error caught in-milestone: the
  Jun-1 observed figure briefly used the soybean bushels (1.06 Gbu)
  instead of wheat's 0.920 — fixed before commit, error −13.5% → −11.4%.
- Decisions:
  * **The like-with-like discipline for a BASELINE backtest**: compare
    at the reading dates (quarterly closings), never model-months
    against interpolations; the partially-constrained Mar-1 point is
    flagged in the scorecard itself.
  * **The window sweep is the phase's payoff finding**: before M31
    every window was the same window (M24's neutrality measurement);
    the calendar now prices WHEN, and the foresight caveat (M23) is
    pointed at the table where it bites.

## 2026-08-27 — M31: The data — the seasons enter the dataset

- Shipped: `calendar_origin` 2026-01 (a COLLISION chose it: every
  shipped scenario's month ranges were authored against a January
  origin, so the first cut's 2025-12 silently shifted every frozen
  instrument's calendar — caught before commit, and January also dates
  the JODI openings to the day); seasonal profiles where sourced (US
  grain production blended from the circular's own crop shares x
  fcdate10 windows; JODI import shapes for japan/south_korea/china LNG;
  the EU27 IMPORT shape for both Europe nodes, with the antiphase
  measurement as the argument; india/UK/TR/crude/grain-consumption
  flat, each with its reason); THE LNG STORES — the M24 caveat closed:
  13 importer nodes at GIIGNL capacities x 0.42 t/m3 (band bottom,
  conservative against the phase's own claim), carry $207.06/t-yr via
  the Elengy-regulated four-link chain, japan/korea CYCLE stores at
  sourced Dec-2025 JODI stock levels, everyone else empty floor spare
  capacity; the US grain store re-curated to `cycle` (capacity = the
  observed Dec-1 peak 383.542, opening = the interpolated Jan-1
  343.857). Periodic baseline: NO month short, NOTHING saturating,
  drift 0.00e+00. Both scorecards regenerated; current.json re-frozen;
  full suite green; verify PASS.
- Deferred: the full seasonal scorecards (shape correlation, amplitude,
  sensitivities) to M32, which now scores a baseline that actually has
  a shape.
- Open bugs: none.
- Decisions:
  * **The reconcile rule caught its first live failure**: the US store
    curated to open at the Dec-1 PEAK starved the horizon's December
    beside a full silo (27.0 Mt short, nine nodes) — the M29
    wrap-around distortion arriving on schedule. Fixed by curation
    (the interpolated opening), never a band.
  * **The carrying charge is no longer constant across scenarios**
    (20,911.9 baseline / 20,903.5 Suez / 20,611.9 2022-gas) — the M24
    "cancels out of every delta" clause is dead and CLAUDE.md says so.
  * **Re-measured findings worth their own line**: the strait ceiling
    identity survives the seasons EXACTLY (81.3273 Mt, spread
    0.00e+00, all three storage worlds); the LNG tanks bridge 57.1% of
    the 2026 LNG gap where the flat dataset said "nothing bridges
    LNG"; the 2022 Asian LNG shortage is 28.9 Mt UNCHANGED TO THE
    DIGIT while japan's composition improves (switchable unmet 12.8 →
    8.55); one lane reverses with the seasons (canada__united_states
    grain) and the both-ways invariant now says per-month what "at
    once" always meant; the grain forward curve steps by exactly
    carry/12 — the theory of storage emerging on the real dataset.
  * **M25's lesson appears in the BASELINE**: japan/korea tanks drain
    at the first chance and rebuild at the last, because a riskless
    model holds stock only for arbitrage or a bound. Reality holds
    through winter because reality fears the tail. Stated in
    DATA_NOTES, not tuned away.

## 2026-08-26 — M30: The mechanism — profiles, the split boundary rule, the weighted price

- Shipped: the seasons in the engine, built exactly as probed. `profile`
  (T weights, mean exactly 1, loader REJECTS a wrong mean rather than
  renormalising) on demand and production; `calendar_origin` ("YYYY-MM",
  required by any profile or cycle store); per-store `boundary:
  floor|cycle` (the human's M29 decision — floor default, every
  pre-Phase-6 store bit-exact; cycle's one obligation is closing >=
  opening, applied as month T's lower bound); `authorize_drawdown`
  rejected on cycle stores in plain English; the annual price generalised
  to the DEMAND-SHARE-WEIGHTED mean of the monthly duals (plain mean
  survives on its old code path wherever months are uniform); profiles
  ride through `apply()` with the new `*_base_in` accessor split so
  shocks compose with the season instead of flattening it;
  `World.collapsed()` strips profiles (exact, mean-1 guarantee). Proof:
  pre/post-M30 snapshots of the real dataset compare ZERO differences
  above 1e-9, total cost identical to the last digit; 8 new invariant
  tests (containment bit-exact, the silo/floor table, the rejection, the
  weighted identity with verify_prices agreeing, apply composition,
  collapse stripping, loader standards, VALID_OPS still 8); full suite
  green; verify PASS. CLAUDE.md invariants amended in the same commit,
  per the spec.
- Deferred: the real dataset stays profile-free until M31 — nothing on
  screen changes yet, by design.
- Open bugs: none.
- Decisions:
  * **The `*_base_in` accessor split is the load-bearing detail.**
    Scenario books (`_evolve`) read the base layer under the profile, so
    a shock that halves month 3 halves month 3's SEASONAL quantity when
    the solver re-multiplies. Without the split, every shocked world
    would silently lose its calendar — the M23 trap's seasonal twin,
    closed before it opened, and test-pinned.
  * **verify_prices needed NO change, for the FIFTH time** — it perturbs
    multiplicatively at the base layer and profiles are multiplicative,
    so its annual and monthly questions still match the report by
    construction. Its docstring now states the general (demand-share)
    phrasing.
  * **The old plain-mean test survives as the reduction's pin**, its
    docstring amended to say so; the weighted case has its own test. The
    latent inconsistency it hid (a month-varying demand world's annual
    price answering a different question than the referee asks) is now
    closed.

## 2026-08-26 — M29: The probe — the boundary rule on trial (MID-PHASE STOP)

- Shipped: `tools/m29_probe.py` — hand-built 12-month LPs against the
  installed scipy, no engine code touched. The rule trial, measured:
  **floor everywhere fails the harvest world** (80 of 120 short while
  80 sits behind an untouchable floor); **cycle everywhere fails the
  flat world** (the end-dump: bill 780 vs 1320, pocketing 540 of
  avoided carry in an undisturbed baseline); **the per-store split
  passes both** (cycle store cycles honestly, closing−opening exactly
  0; strategic floor flat; authorization unlocks at exactly its month
  and unmet 20→0). The annual price identity re-derived:
  **profile-WEIGHTED mean of the monthly duals**, confirmed by
  perturb-and-resolve to 1.67e-8 in five determinate regimes; the
  plain mean measurably wrong under profiled demand. Forward spread
  exact (0.00e+00) with and without boil-off. Alignment trap measured
  in BOTH directions: opening low → phantom shortage (70 of the 80
  misaligned tonnes); opening high → NEGATIVE baseline price (−0.5,
  confirmed both sides — M25's shed-forced negative price appearing
  in a baseline). Engine solve 415–1242 ms, profiles add zero
  columns. Findings in `DATA_NOTES.md` M29.
- Deferred: all engine work to M30, awaiting the human's rule decision.
- Open bugs: none.
- Decisions:
  * **Toy-design lesson worth keeping**: with production capacity equal
    to demand the end-dump is INFEASIBLE and cycle-in-flat looks
    spuriously honest; slack is what makes the pathology expressible.
    Likewise a single-node toy prices store margins on ties until it
    gets an import channel — the degeneracies were the toy's, not the
    mechanism's.
  * **Two kink kinds catalogued** (old kinds, new clothes): the
    capacity vertex wearing a month, and exactly-empty-at-zero-shortage
    wearing a tank. verify_prices remains the referee; zero occurrences
    expected on the surplus-production real dataset.
  * **STOPPED at the kickoff's mandated mid-phase checkpoint**: the
    boundary rule is the human's call, made off the measured table.
    Probe recommendation = the kickoff's decision 3 (per-store
    `boundary: floor|cycle`, default floor, authorization rejected on
    cycle stores).

## 2026-08-26 — M28: Sourcing pass 6 — the shapes (PHASE 6 BEGINS)

- Shipped: the Phase 6 kickoff (committed after the human's go-ahead;
  its five decisions header stands as drafted) and the phase's sourcing
  pass. Five targets, all accounted for: harvest calendars (US complete
  per-state from `nass_fcdate10`; Russia/India/Argentina/EU sourced
  verbatim via GIEWS and JRC MARS; China half-sourced; Ukraine, Brazil-
  soy, Canada, Australia carry flagged recollection labels), LNG demand
  shapes (Eurostat consumption AND imports, JODI for Japan/Korea/China/
  India through 2026-06), the US quarterly grain stocks cycle (all four
  NASS reports read whole: 105.2 → 473.1 → 321.6 → 188.3 Mt,
  peak/trough 4.5×), THE LNG TANK RE-HUNT — LANDED (GIIGNL 2026 parsed
  whole: 202 terminals, 34 markets, world 98.6 Mm³ = 41.4–44.4 Mt at
  the sourced 420–450 kg/m³ band; 3 unparsed lines, all zero-volume),
  and crude's flatness MEASURED (±1.9% monthly amplitude, STEO 3a).
  Staged in `data/m28_staging/` (raw retrievals under `raw/`), scripts
  `tools/m28_giignl_tanks.py` + `tools/m28_stage_shapes.py`, 11 new
  sources registered (39 → 50), M28 memo in `DATA_NOTES.md`. No dataset
  figure changed; suite green; verify PASS.
- Deferred: everything the staging feeds — profiles, calendar_origin,
  the boundary-rule decision, store re-curation — to M29–M31 by design.
- Open bugs: none.
- Decisions:
  * **The two European shapes DISAGREE and the choice is now a
    measurement, not a guess**: EU gas consumption peaks January (ratio
    2.53) but EU LNG imports peak April (ratio 1.29), because reality's
    underground gas storage sits between them and this model has none.
    Which shape europe_nw/med LNG demand carries is M31's argued call.
  * **The Dec-1 stocks peak straddles the circularity split** and is
    flagged where it lives: input for store-capacity curation (observed
    level standing in for an unpublished tank size), while the cycle's
    SHAPE stays scorecard-only for M32.
  * **Wheat is in antiphase to corn** in the US series (wheat peaks
    Sep 1 exactly when corn troughs), so the aggregated grain profile
    must be the production-weighted blend, never one crop's calendar.
  * **The M24 LNG caveat can close at M31**: world LNG tankage ≈ 1.2
    months of world trade, and the US SPR alone exceeds all of it —
    "almost nothing bridges an LNG shock" becomes sourced physics.
    `test_the_dataset_holds_no_lng_and_says_why` fires when the store
    is written; the M28 memo is the revisit it demands.

## 2026-08-26 — M27: The console — the clock on screen (PHASE 5 COMPLETE)

- Shipped: the month scrubber and everything behind it. `mapview.py` gains
  `months_view()`, `month_arcs()`, `month_nodes()`, `month_chokepoints()`,
  `month_delta_arcs()`, `_lane_geometry()`, `_price_strip()`,
  `_stock_lines()` and `_timeline()`, plus `utilization_by_month` on the
  chokepoint panel and `price_strip`/`stores` on every node panel;
  `app.py` gains `_month_layers()` (twelve server-rendered layer sets) and
  `_wire_vm()` (what the browser actually needs); `templates/map.html`
  gains the scrubber row; `static/map.js` gains the scrub, the per-month
  panels and the timeline block; `static/style.css` gains new elements
  only, on existing tokens. Twelve new tests in `tests/test_app.py`.
  **Checkpoint met, driven in the live browser:** scrubbing redraws the
  map and the panels; numbers match the CLI to the digit; both new
  scenario files reproduce their milestones from the picker; save → clear
  → reload round-trips period-ranged ops AND `authorize_drawdown`; **zero
  console errors**; `verify.py --restart` PASS; full suite **274 passed,
  5 skipped** (279 collected), exit 0.

- **THE RESULT, in one paragraph.** The clock is on screen and it shows
  the phase's findings without anyone having to read a table. Scrubbing
  the M26 backtest, **Hormuz reads 66% in month 1, 100% in months 3-6 and
  62% in month 7** — the sourced window, visible; the tanks build ahead of
  it (871 Mt in month 1) and draw through it (12.6 Mt in month 4); and the
  "changes only" view shows **43 changed lanes in month 4 and ZERO in
  month 10**, because after the strait reopens there is nothing left to
  draw. A node panel at month 4 reads `66.1 → 53.5 Mt · drew 12.59 Mt ·
  0.8 months of cover` beside a twelve-figure price strip with month 4 at
  750. M25's scenario reproduces its front-loaded dump (16.0 and 8.5 in
  months 3 and 4, no month short) from the same picker.

- **THE RULE THAT MAKES A SCRUBBER READABLE: a drawn month's flows are
  ANNUALIZED (x T), and a LEVEL NEVER IS.** A raw month would collapse
  every arc to minimum width the moment the scrubber moved and read as the
  world shutting down; x T puts each month on the baseline's scale so a
  width changes only when the rate of shipping did. Verified exactly:
  month 1 annualized reproduces the annual flow set lane for lane, worst
  gap **0.00e+00 Mt**, identical widths. Stock levels, draws and fills are
  reported as themselves — scaling tonnes-held by twelve would be nonsense
  — and both halves are test-pinned, because this is the kind of
  inconsistency a later tidy-up would "fix" into consistency. The ONE
  deliberate exception is the timeline table, which is the CLI's block in
  a browser and must match it to the digit; it does (month 3 reads
  `233.7 | 5.7 | 867.5 | 17.0` in both).

- Deferred: nothing new. The visual redesign stays deferred, as it has
  since M4.

- Open bugs: none.

- Decisions:
  * **The rendering choice was MEASURED before it was made**, as the spec
    required: one layer set is 29.9 KB and 7 ms; rendering all twelve up
    front costs **+88 ms per solve (~10%) and takes the response from 182
    to 907 KB**, and buys a scrub with ZERO latency; rendering one per
    scrub step costs ~7 ms plus a round trip and nothing per solve.
    **Chosen: all twelve — on architecture, not speed.** A per-step
    endpoint cannot re-solve (~800 ms), so it would have to CACHE the last
    solve server-side, and `/api/shock` is a pure `plan -> apply -> solve
    -> diff` pipe with no state at all. Keeping it stateless costs 88 ms
    and half a megabyte on localhost. The human was asked and did not
    pick; the recommendation was taken and is recorded as reversible.
  * **`stationary` is MEASURED, never assumed**, and it pays for itself.
    `months_view` compares every month's flows against month 1: the
    undisturbed baseline comes back stationary at a drift of **3.65e-07
    Mt** (M24's own figure), so the page ships ONE layer set and the
    baseline payload is **241 KB rather than 569**; a shocked world comes
    back non-stationary (drift 2.07e+01) and gets twelve. Nothing asks
    whether a scenario exists. The raw drift rides along in the view model
    so the flag can never hide the measurement behind it.
  * **The stationarity tolerance is 1e-6 Mt — one tonne a year — not the
    1e-9 used for exact identities**, and that is a measurement rather
    than a preference: M24 measured the undisturbed world's month-to-month
    spread at 3.65e-07 and found a lane straddling EPS at 1.05e-06.
  * **Three things are dropped on the wire, in `_wire_vm` and only
    there**: arc `path` strings, `months[].nodes` and
    `months[].chokepoints` entirely (render input the browser never reads
    — panels get their figures from `price_strip`, `stores` and
    `utilization_by_month`), and every month after the first when the
    world is stationary. The object `mapview` returns is untouched, so the
    tests still read exactly what the renderer did.
  * **Per-month delta geometry is built from FLOW records, not change
    records.** `period_flow_changes` carries `edge` and `commodity` but no
    `from`/`to` — a change is about a lane, not a shipment — so
    `_lane_geometry()` indexes the real flows once and all twelve months
    reuse it. A lane's shape is a fact about the dataset, not the calendar.
  * **`view_model(..., with_months=False)` exists so a shock pays for its
    months once.** The per-month delta layer needs the diff, which only
    `shock_view_model` has, and building the months twice would double the
    cost of every shock for nothing.
  * **TWO CONSOLE BUGS FOUND BY DRIVING IT, both about the ops Phase 5
    added.** (1) A period-ranged shock's chip looked exactly like a
    whole-year one — `Hormuz capacity x0.1578` whether it ran four months
    or twelve, which is precisely the difference between M26's timed
    backtest and the frozen permanent instrument it is deliberately not.
    Chips now say `(months 3-6)`. (2) `authorize_drawdown` rendered as raw
    JSON, because `modLabel` had no case for it; it now reads
    `authorise 23.5 Mt from United States "spr", month 3+` — and says
    AUTHORISE, never "draw", because the op is a permission and the
    drawing stays the solver's choice.
  * **No month NAMES.** The dataset has no calendar origin, so calling
    period 3 "March" would be a claim the data does not make. Periods are
    numbered.
  * **The scrubber appears only when the world HAS a clock**, so a
    single-period dataset renders exactly the console this project had
    before Phase 5.
  * **`FORESIGHT_EXPLAINER` and `STORE_EXPLAINER` are imported from
    `engine/solve.py`**, not restated, so the console and the CLI cannot
    drift — the discipline `RENT_EXPLAINER` and `PREMIUM_EXPLAINER` got at
    M15. They appear on every node panel, every chokepoint panel and the
    timeline whenever the result spans months.
  * **The strongest new test: the annual price on a panel must be the MEAN
    of the twelve figures in its strip** — M23's conversion rule
    (quantities sum, prices average) checked on screen rather than in a
    docstring. It holds for every determinate price on the real world.
  * **`.claude/launch.json` gained a command** so the app can be launched
    rather than only attached to; it was `url`-only, which meant nothing
    started the server.
  * **Screenshots were unavailable this session** (the browser pane was
    not compositing), so every claim above was read out of the live DOM
    instead — which for this milestone is the stronger evidence anyway,
    since the checkpoint is about numbers matching the CLI.

## 2026-08-26 — M26: The 2026 backtest, given its duration

- Shipped: `scenarios/hormuz_2026_timed.json` (the frozen contested ops,
  values untouched, over the sourced March–June window, plus the US
  172 Mbbl release), `tools/hormuz_2026.py` (the scorer, carrying the
  ZERO-STORAGE TWIN instrument, the ceiling identity, the forward curve
  and the drawdown shape), `snapshots/hormuz_2026_scorecard.json`, the
  M26 section of `DATA_NOTES.md`, and two tests:
  `test_the_2026_timed_backtest_direction_holds` (invariants) and
  `test_the_2026_timed_scorecard_exists_and_replays_live` (snapshot).
  **Checkpoint met:** the like-with-like scorecard is in `DATA_NOTES.md`;
  bridging, asymmetry and forward curve are written up with their
  sensitivity; the direction test guards what emerged. `verify.py
  --restart` PASS; full suite **262 passed, 5 skipped** (267 collected),
  exit 0; `tools/snapshot.py diff` reports **ZERO differences** — M26
  moved no data and no engine behaviour. The frozen
  `hormuz_2026_contested.json` was not touched.

- **THE RESULT, in one paragraph. Stocks bridge, and M25's one failure
  did not repeat.** Against the honest denominator — the zero-storage
  twin of the same timed scenario — storage erases **50.15 of 91.11 Mt
  of unmet demand (55.0%), and 72.9% of the CRUDE gap**, through two
  channels that each erase **exactly their own volume** (identities to
  3.2e-14 and 4.3e-14): the SPR's headroom pre-building 26.68 Mt in
  months 1–2 with no authorisation needed at all, and the sourced
  23.4652 Mt release. **LNG is untouched — 22.3296 Mt short in all three
  worlds, identical to the tonne** — and LNG through the strait is
  −100.0% in the contested months against an observed −93.2%, so the
  Phase 4 overshoot **survives the clock and is merely dated**, exactly
  the honest expectation. The forward curve prices the event from the
  duals (crude 751/t in the window against 4.63 after, 162x at the US)
  and the **carry identity holds to 1.80e-14** in all five months the
  SPR sits strictly interior. And **the reserve drew in every one of the
  four shocked months and in none other** — M25's retrial, passed.

- **THE FINDING NOBODY PREDICTED: the ceiling pins the total, storage
  picks the mix.** Across four different amounts of storage the total
  through the contested strait is **81.327 Mt every time — spread
  1.42e-14 Mt — at utilisation 1.0000**. Only the composition moves:
  under an IEA-wide release, crude 71.94 → 59.48 buys LNG 0.00 → 12.47,
  an exact swap. **This is M14's finding restated with a new
  instrument** (the premium does not change how much crosses, it changes
  which cargo crosses — and neither does storage), and it means the LNG
  "healing" in two sensitivity cases is **crude vacating the strait, not
  the model learning to keep LNG sailing**. The spec called this
  outcome in advance: a finding to diagnose, not a victory to bank.
  **The geography is sharp**: the US SPR draws the identical 50.15 Mt in
  both cases and moves the mix NOT AT ALL; what moves it is japan
  (15.70 Mt) and south_korea (4.72) drawing their own stocks. **Only
  stock held BEHIND the constraint frees capacity inside it.**

- **THE LIKE-WITH-LIKE TRAP, measured so it cannot reopen.** Crude
  through Hormuz falls **74.3% in the contested months** (observed 77.3%)
  but only **23.3% blended across the year**, because months 7–12 run
  clear and months 1–2 run ABOVE baseline while the world fills its
  tanks. Scoring the blended figure against a quarterly observation
  would have read as catastrophic model failure and been an arithmetic
  error. The in-window figure reproduces the static contested backtest's
  −74.3% exactly — the clock changed nothing it should not have. The
  direction test asserts the two stay far apart.

- Deferred: nothing new.

- **OPEN BUG (pre-existing, NOT introduced here):
  `test_real_world_solves_fast_enough_to_explore` is INTERMITTENT.** It
  failed once during a full-suite run at **1.226 s** against its 1.0 s
  bar, then passed 5/5 in isolation and on the next full run. Measured
  directly: the T=12 baseline solve is **818–1121 ms, median 940 ms** on
  this machine — straddling the threshold. The cause is that the test
  still carries M2's 1.0 s bar, written when a solve was 14–38 ms, for a
  world M23 made TWELVE TIMES WIDER; meanwhile `CLAUDE.md` records the
  bar the human approved for the timed world as **~3 s** (M23 measured
  the canonical pair at 998 ms against it). So the repo currently holds
  two different bars for the same solve. **Left for the human**, because
  "if a test blocks something, the test is right until the human says
  otherwise" and retuning a threshold to make a red test quiet is
  exactly what this project forbids. Recommendation: align the test with
  the ~3 s bar already agreed at M23, as a deliberate decision with its
  reasoning recorded — not as a silent tune.

- Decisions:
  * **Probed before designed, for the fourth phase running.** Before any
    file was written, the timed shock was run in three storage worlds to
    see whether it creates a gap at all (M25's embargo did not). It does:
    91.11 Mt in the twin, and 22.78 Mt/month — which is exactly the
    permanent shock's per-month rate, confirming the clock reproduces
    the static answer inside the window before anything else is read.
  * **The zero-storage twin REMOVES the store rather than zeroing its
    capacity**, and the reason is arithmetic, not preference: a store's
    opening level is a floor in every period, so capacity 0 with a
    positive opening level puts the lower bound above the upper bound.
    "No storage" means the store is not there. The M23 probe already
    established the other half — emptying a store does not remove
    storage, since an empty tank with capacity intact simply fills
    beforehand and bridges anyway.
  * **The twin also drops the authorisation**, because a world with no
    tanks has nothing to authorise the release of — `apply()` rightly
    refuses it.
  * **The twin is instrumentation, NOT scenario vocabulary.** It lives in
    `tools/hormuz_2026.py` and there is deliberately no `remove_storage`
    op: a diagnostic counterfactual is a thing a tool does to a world,
    not a thing a scenario says about one. `VALID_OPS` stays at 8.
  * **Three storage worlds, not two.** The spec asked for the twin; the
    middle world (tanks, no authorisation) was added because it separates
    SPARE TANK CAPACITY from AN AUTHORISED RELEASE — and it turned out to
    carry 26.68 of the 50.15 Mt bridged, over half of it, with no policy
    decision involved at all.
  * **The IEA's 400 Mbbl is sourced but its country split is NOT**, so
    only the US 172 Mbbl enters the scenario. The IEA-wide pro-rata is a
    clearly-labelled DERIVED sensitivity case — and it became the most
    informative case in the milestone, because it is what revealed the
    ceiling identity and the behind-the-constraint geography.
  * **PRE, IN and POST window prices are reported separately**, after the
    first cut averaged months 1–2 (dear, the world stockpiling) with
    months 7–12 (cheap, reopened) into a meaningless 190. Keeping them
    apart is what surfaced the finding that **perfect foresight prices
    the ANTICIPATION, not only the event** — the pre-window months are
    nearly as dear as the shock itself.
  * **Carry ±20% flips nothing here, and that is the M25 contrast worth
    keeping.** In M25 the carry decided the entire timing because the
    embargo supplied no price gradient; here the event supplies 751
    against 4.63, so the carry is irrelevant. The window LENGTH is what
    the answer is sensitive to: halve it and stocks cover everything,
    extend it two months and they cover a third.
  * **A minor wart, logged not fixed:** `FORESIGHT_EXPLAINER` in
    `engine/solve.py` illustrates perfect foresight with "nobody knew in
    March 2022 how long the war would run", which now prints under a 2026
    scenario. It reads as an example rather than a claim about the
    scenario, and it is M23's shipped text, so it was left alone rather
    than quietly rewritten. Worth a look at M27 when the console shows
    the clock.

## 2026-08-26 — M25: The 2022 backtest — the reserve answers the spike

- Shipped: `scenarios/spr_2022.json` (the 2022-shaped disruption on its
  sourced timeline plus the sourced 180 Mbbl authorisation),
  `tools/spr_2022.py` (the scorer — shape statistics, the forward-spread
  diagnosis, the carry bisection, the ±20% sensitivity),
  `snapshots/spr_2022_scorecard.json` (the records), the M25 section of
  `DATA_NOTES.md`, and two tests:
  `test_the_2022_reserve_release_direction_holds` (invariants) and
  `test_the_2022_reserve_scorecard_exists_and_replays_live` (snapshot).
  **Checkpoint met:** the scenario runs on the CLI and the report reads
  correctly including the per-month block; the scorecard and sensitivity
  records exist; the direction test guards what emerged and the residual
  is written up. `python verify.py --restart` PASS; full suite **259
  passed, 4 skipped** (263 collected), exit 0; `tools/snapshot.py diff`
  reports **ZERO differences** — M25 moved no data and no engine
  behaviour. **THE MILESTONE STOPS HERE FOR DISCUSSION, per the
  Phase 5 spec's stop clause** — see "the open question" below.

- **THE RESULT, in one paragraph.** Three questions were on trial and they
  came back **PASS, PARTIAL, NULL**. The LP **draws when merely permitted
  — 100.0% of the 24.5566 Mt authorisation, and still 100% at ±20% on both
  the authorisation and the carrying cost.** The draw is **gated correctly**
  (100% inside the disruption window, not one tonne before it — the M23
  boundary rule biting as designed) but **timed wrong**: peak month 3
  against reality's 6, centre of mass 3.35 against 6.96, two months drawn
  against twelve, shape correlation **−0.211**. And the third question has
  no answer, because **this embargo produces no gap at all**: unmet demand
  is 0.0000 Mt with and without the release. The released tonnes displace
  PRODUCTION one-for-one instead — **the displacement identity ties out to
  1.07e-14 Mt** — and displace Iraq hardest, whom the embargo had just made
  Europe's swing barrel.

- **THE DIAGNOSIS, and it is one comparison.** M23's forward-spread
  identity says a reserve waits only if the month-on-month price rise
  covers the carry. Carry is **1.8325/t-month** (the sourced $21.99/t-yr);
  the **largest** monthly step this event produces anywhere in the US crude
  price path is **0.9941/t**. No step covers it, so waiting never pays and
  the reserve empties as early as it is allowed. **Bisected: the draw only
  begins timing itself below a carry of 8.1902/t-yr — 37.2% of the sourced
  figure — and at zero carry the peak moves to month 6, the month reality
  peaked.** The timing MECHANISM is therefore alive and merely swamped,
  which is why pinning the current timing would pin the swamping.
  Corroborating it from the cost side: of the release's 546.21 benefit,
  **434.35 (79.5%) is carrying cost saved** and only 111.86 is freight —
  four fifths of what a reserve is worth here is the rent on the tank.

- **THE OPEN QUESTION (the milestone's stopping point).** The model draws
  3.6 months early. Three readings, and the choice is a judgement about
  what the model is for, not something the data settles: (1) the carry is
  right and **the disruption is too mild** — real 2022 removed barrels
  where this scenario only moves them, so the fix would be a scenario that
  cuts production rather than reroutes it; (2) the carry is right and
  **perfect foresight is the problem** — a reserve that knows exactly when
  the trouble ends has no reason to hold anything back; (3) **the carry
  band's other end does not help** — M24 took the normal-times $0.25/bbl-
  month of a $0.25–0.50 band, and the bisection wants carry LOWER, so the
  upper end moves the answer further away. Stated in the log so nobody
  proposes (3) as the obvious fix. Nothing was tuned toward any of them.

- **ANSWERED, same day (2026-08-26).** The human chose **accept the
  residual and proceed to M26**, over an M25.5 that removes barrels rather
  than rerouting them, a perfect-foresight probe, and re-opening the carry
  curation. The residual stands as a documented structural finding on the
  M14 precedent. **What M26 inherits from that choice:** its Hormuz 2026
  is a CAPACITY shock and therefore creates the scarcity this embargo
  never did, which makes it the retrial of M25's one failure — so **M26
  must report the drawdown SHAPE (peak month, centre of mass, months
  drawn) and not only the bridging volume.** The prior is that it works:
  M24's Hormuz worked example already drew 13.1 / 11.4 / 9.1 / 6.2 / 5.7 /
  5.7 across all six shocked months, with a pre-build ahead of them.

- Deferred: nothing new. The three unchosen readings above are recorded as
  live alternatives if M26's shape also disappoints — not as deferrals.

- Open bugs: none.

- Decisions:
  * **Probed before designed, for the third phase running.** Before any
    file was written, the shipped `spr_release_example.json` was run to see
    what an authorisation does under a CAPACITY shock (it drew 24.6 Mt
    spread across all six shocked months, and pre-built stock in months 1–2
    on perfect foresight), and then the bare embargo was run to see whether
    it creates a gap at all. It does not. That ordering is why the milestone
    could tell a mechanism failure from a scenario that never posed the
    question.
  * **The honest denominator is the TWIN, not the baseline** — the same
    disruption with the `authorize_drawdown` removed, so every difference
    is the release's own doing. Built here first; **M26 needs exactly this
    instrument for its zero-storage twin.**
  * **The ops are `russia_oil_embargo.json`'s four, verbatim, given
    months.** The spec prescribed them and this milestone did not
    re-litigate which lanes an embargo closes — including Druzhba's real
    exemption for Hungary/Slovakia/Czechia, which stays unrepresented and
    is now NAMED in the scenario notes rather than quietly fixed.
  * **The months come from two sourced dates, the volume from a third, and
    the start month from an announcement — never from the curve.** Seaborne
    and Japan from month 3 (March self-sanctioning); pipelines from month 6
    (the sixth package, Jun 3 2022); 180.0 Mbbl ÷ 7.33 bbl/t = 24.5566 Mt
    from month 3 (announced Mar 31 / Apr 7). The observed monthly SPR series
    lives in `tools/spr_2022.py` where only the scoring functions read it —
    **the input/scorecard split is enforced by layout**, not by good
    intentions.
  * **`close_edge` is binary, so a nine-month ramp became a two-step
    function**, and the scenario's notes say so. Four other stylizations are
    stated out loud there too, the sharpest being that **the model answers
    2022 with the 2025 reserve — 56.4 Mt against the real Dec-2021 SPR's
    81.0 Mt, about 30% smaller.**
  * **The direction test encodes the earned parts ONLY**, and its docstring
    carries the residual in full so the failure travels with the test rather
    than living only in `DATA_NOTES.md`. It deliberately asserts nothing
    about WHEN inside the window.
  * **One control that passed is VACUOUS and the notes say so.** Reality's
    2022 draw came out of the SPR while commercial stocks barely moved, and
    the model agrees — but M24 curated `commercial` with capacity equal to
    its opening level, so it has zero headroom and cannot move. It agrees
    **by construction**; quoting it as a match would be the plausible-but-
    empty number this project keeps almost shipping.
  * **The +20% authorisation case brackets the real programmed total.** 180
    Mbbl × 1.2 = 216, against 2022's actual 219.8 Mbbl once FY2022 mandated
    sales and the Keystone exchange are added — so the sensitivity band
    happens to cover the fuller reading of the authorisation.
  * **`spr_2022.json` is correctly excused by the monotonicity tripwire**
    (an authorisation can only make the world cheaper), which is the fourth
    scenario to skip that test for the documented reason.

## 2026-08-26 — M24: The data — tanks, silos, and twelve months

- Shipped: **the world's stocks, curated, and the clock set to twelve.**
  21 stores across 15 nodes — 397.6 Mt of crude and 460.3 Mt of grain,
  857.9 Mt in all — written into `tools/build_world.py` with provenance on
  every quantity, and `periods: 12` in the dataset. **Not one flow figure
  was touched**: the dataset stays annual and dividing by twelve is the
  solver's job, which is the whole reason a clock could land without
  disturbing a curated number. Census 623 → **733 quantities**; new
  sourced tiers `eia_tie_67504` (13), `usda_grain` (+6), `eia_spr_monthly`,
  `eia_crude_stocks_monthly`, `doe_spr_ceser`. Also shipped:
  `Solution.carrying_charge` (so the bill can be taken apart),
  `World.collapsed()` (the static world, for instruments that measure it),
  `scenarios/spr_release_example.json` (the `authorize_drawdown` and
  `periods`-range worked example M23 owed), `tools/snapshot.py` extended
  with period detail, and `snapshots/clock_neutrality.json` +
  `snapshots/verify_prices_m24.json` as data products.
  **The sanity check nobody fitted:** months of cover land where reality's
  do — US crude **1.7 months**, Japan **3.7**, China crude **3.6**, China
  grain **7.6** — from figures curated one at a time without ever looking
  at the ratio.
  **Checkpoint met:** the stationary baseline holds as a test; the
  static-instrument tests pass unmodified against their stored records;
  the neutrality table is in `DATA_NOTES.md`; `verify.py --restart` PASS;
  full suite **256 passed, 3 skipped** (was 249/2 at M23 — seven new
  tests, and the extra skip is the monotonicity check correctly
  excusing the new worked example, which authorises a drawdown and
  so is not a pure restriction).

- Deferred:
  * **No LNG store, and it is the phase's weakest link — logged, not
    buried.** The M22 capacity hunt came back empty (GIIGNL 404), so
    "nothing bridges an LNG shock" in this model follows from an
    unretrieved number rather than sourced physics. **M26's asymmetry
    finding must carry that caveat on its face.**
    `test_the_dataset_holds_no_lng_and_says_why` fires if a store ever
    appears without the caveat being revisited.
  * **Europe holds only its STRATEGIC layer.** EIA published both
    strategic and commercial inventories for the US and China and only
    the strategic layer for everyone else, so europe_nw shows **0.5
    months of cover** where the real EU — counting the industry stocks
    that satisfy most of its 90-day IEA obligation — holds far more.
    Europe will look less resilient than it is; **M26 inherits this.**
  * Grain shrink in a silo is real, unsourced and unmodelled, which
    flatters grain storage slightly. Seasonality still flat. No floating
    storage. (All as the Phase 5 kickoff said.)
  * The full annual `verify_prices` sweep costs ~100 s PER WORLD at
    T=12 — a measured fact the spec asked to be logged rather than a
    reason to skip it.

- Open bugs: none.

- Decisions:
  * **THE SPEC'S STATIONARY-BASELINE CLAIM WAS WRONG ABOUT THE BILL, and
    M23 predicted exactly how.** The Phase 5 spec said the twelve-month
    bill would EQUAL the static bill. It cannot: the boundary rule freezes
    every tank at its opening level and holding a tonne costs money, so
    13,008.4968 (freight) + 17,440.4514 (rent on 857.9 Mt of frozen stock)
    = 30,448.9482, and the solve agrees to **6.9e-11**. The invariant is
    armed in that corrected form — an exact decomposition, not a band.
    Everything else the spec asked for holds as written: storage flat
    (worst drift **0.00e+00** over 252 rows), twelve identical months
    (spread 3.65e-07 Mt), no month short, busiest chokepoint 61.65%.
  * **The carrying charge is 57.3% of the bill**, so `total_cost` is now
    mostly rent. It is a real cost the model previously ignored, it is
    CONSTANT unless a scenario authorises a release, and it therefore
    cancels out of every delta the report prints — but it DOES dilute
    every percentage, and the console prints one. So the decomposition
    goes everywhere the bill does: `Solution.carrying_charge` in the
    engine, `carrying_charge` / `freight_before` / `freight_after` /
    `freight_pct` in `mapview.py`'s report view (the M4 rule — a new
    on-screen number starts life there, where `tests/test_app.py` reads
    it), and both halves asserted in the M21 console pin. Measured on
    suez_closed: the screen's `pct` is **1.62%** where the honest
    freight-only figure is **3.80%**. **M27 owes the DISPLAY** — the
    numbers exist now, but the console still shows only the diluted one,
    and putting the clock on screen is that milestone's job.
  * **`Diff.net_drawdown()` beside `stocks_drawn()`**, because the worked
    example showed the two are not the same number: with perfect
    foresight the world BUILDS stock in the cheap months before a shock
    it already knows about, so the months' draws summed to 51.2 Mt while
    the tanks actually ended 24.6 Mt down — exactly the authorised
    volume. A release figure is a statement about the NET, and M25 is
    scored against a stock LEVEL series, so the report now prints both.
  * **Capacity equals the opening level wherever no tank size was
    published.** Only the SPR has a sourced capacity (714 Mbbl), so only
    the SPR can build stock ahead of a shock. Conservative on purpose:
    this phase claims stocks bridge, and inventing tank sizes would put a
    thumb on that scale.
  * **Carrying costs take the NORMAL-TIMES end of each sourced band** —
    crude $21.99/t-yr (25c/bbl-month, the pre-squeeze reading of
    `okenergy_cushing`), grain $18.90/t-yr (`farmdoc_2024`). The squeeze
    figure would have priced every tank on earth at a crisis rate in the
    undisturbed baseline. The 56-lb bushel is a RECALLED constant and is
    labelled as one.
  * **THE CLOCK IS NEUTRAL ON EVERY SHIPPED SCENARIO**, measured across
    all eleven: worst freight-bill gap **1.40e-09**, prices 1.14e-13,
    unmet demand 2.27e-13, chokepoint use 6.77e-10, carrying-charge drift
    **0.00e+00**. The only lane-LIST differences are one `uae__india`
    lane carrying **1.05e-06 Mt — one tonne a year**, straddling the EPS
    reporting threshold M7 set to exactly that value, and a 3.1e-06 Mt
    shuffle in `europe_2022_gas` at a freight change of 2.0e-06. That is
    the M18 layout-shift warning arriving as predicted (store columns
    move the tie-break's indices) with the signature it predicted: a
    freight delta of zero. **Not a STOP** — diagnosed to the tonne.
  * **The severity sweeps and the sensitivity records now replay against
    `World.collapsed()`.** They are measurements OF THE STATIC ENGINE;
    replaying them against the twelve-month world would quietly change
    the question they ask. They keep passing against their existing
    stored records byte for byte, with nothing regenerated, and
    `tools/severity_sweep.py` collapses too so a regeneration cannot
    re-point them by accident.
  * **M3.5's south_africa dual split moved, and the diagnosis is the
    keeper.** The invariant — price = IN-row dual + share-weighted
    tranche bound duals, equal at a cut-off tranched node to the
    demand-weighted average of what its buyers would have paid — is
    untouched and asserted first. The SPLIT went 1000.6784 → 1000.6219,
    and reading the months apart says why: eleven months report
    1000.6784 and one reports 1000.0004, each month's bound dual moving
    the opposite way so that **every month's price is the same
    983.2133**. The annual figure is the mean. So the split is not merely
    data-dependent (M7, M19.5) but genuinely **non-unique month to
    month** — the M3.5 tie-break canonicalises the primal, not the dual.
    Pin the price; document the decomposition.
  * **The `authorize_drawdown` worked example is a FORMAT EXAMPLE and says
    so** — `spr_release_example.json`, a six-month Hormuz throttle plus
    the real 180 Mbbl 2022 authorisation, deliberately NOT a backtest so
    it cannot pre-empt M25. Running it shows the machinery working end to
    end: the world builds stock in months 1–2 (only the SPR has headroom),
    draws 13.1 → 5.7 Mt across the shocked months 3–8, and closes exactly
    24.56 Mt below its opening level — the full authorisation, not a
    tonne more. **The build-ahead is perfect foresight doing what
    `FORESIGHT_EXPLAINER` warns it does**, and M25/M26 should expect it.
  * **The referee agrees with the duals everywhere on the twelve-month
    world**: `verify_prices` across the baseline and all twelve shipped
    scenarios measured **949 prices, 0 disagreements, 0 kinks, worst gap
    6.445e-08**, in **25.3 minutes** (97–137 s per world). That is above
    the ~15 minutes the Phase 5 spec flagged — logged as a measured fact,
    which is what the spec asks for, rather than treated as a reason to
    skip the check. The annual check needed NO change when the clock
    arrived, for the second time in this project: `scale_demand` with no
    month range scales every month alike, so the tonne it adds arrives
    1/T per month — exactly the pro-rata tonne the reported annual price
    answers. Per-month prices are spot-checked instead of swept, as the
    spec prescribes: sampled rows under the timed worked example agree to
    **2e-09** (japan crude month 5, shocked: 761.3371 reported and
    measured; europe_nw crude month 11, clear: 8.8920) — which is also
    the forward curve M26 will report, arriving early.

## 2026-08-25 — M23: The mechanism in the engine — the clock, probed before designed

- Shipped: **the world carries a clock, and the old model is contained
  inside it bit-for-bit.** `World.periods` is T; per (node, commodity,
  PERIOD) balances; stores as level columns that add NO rows (-1 in their
  own month's IN row, +retain in the next); scenario modifications gain an
  optional `periods: [start, end]`; `authorize_drawdown` is op #8. The
  dataset stays ANNUAL and the solver divides by T — including
  `carry_cost` (per tonne-year) and `loss_rate` (per year, COMPOUNDING:
  `retain = (1-loss)**(1/T)`). `solve()` still takes no time argument and
  the enforcing test survives verbatim, with a companion pinning its
  parameters to exactly `{"world"}`. Solution gains `period_flows`,
  `period_prices`, `period_shortages`, `period_utilizations`,
  `period_production` and `stock_levels` beside untouched locked shapes,
  plus `price_curve()`, `stock_curve()` and `shortage_in()`; `Diff` gains
  `period_flow_changes`, `period_price_changes`,
  `period_shortage_changes`, `stock_changes` and the timeline accessors
  `worst_month()`, `months_in_shortage()`, `stocks_drawn()`.
  `conservation_residuals` now carries the tanks and reports per-month
  rows beside the annual ones. `verify_prices` gained `months=`; the CLI
  gained `--verify-months`, a per-month block in both reports, and
  `FORESIGHT_EXPLAINER` + `STORE_EXPLAINER` beside the other three.
  **THE REDUCTION IS EXACT, measured not asserted:** `tools/snapshot.py
  diff` reports **ZERO differences** on the real dataset and total cost is
  identical to the last bit (13,008.496798179996). At T=12 with no stores
  the real world returns the same bill to 1e-11, the same annual lanes to
  4e-8, the same prices to 1.8e-15, and twelve identical months
  (209.2588 Mt each) in **701 ms**.
  **Checkpoint met:** the toy pins bridging both ways round; probe
  findings are in `CLAUDE.md`; the solve-time measurement is logged and
  the bar respected; baseline solution byte-identical; suite **249
  passed, 2 skipped** (was 235/2 — 14 new); `verify.py` PASS (no
  `--restart` — M23 changed no served source, and `data/world.json` is
  untouched by design).

- Deferred:
  * **The `authorize_drawdown` worked example moves to M24**, because it
    cannot be VALID until the dataset has both a clock and a tank, and
    M23 must leave `data/world.json` untouched (an unchanged dataset is
    what proves the reduction is bit-exact). The human chose, on
    2026-08-25, to teach the house test the precondition rather than move
    the op: `test_every_op_in_the_format_is_exercised_by_a_shipped_scenario`
    now demands an example for every op **the dataset can express**, and
    re-arms itself automatically the moment M24 sets `periods` and writes
    the first store — it also fails if an example appears while the
    dataset still cannot carry it. **M24 owes `scenarios/` that file.**
  * The stationary-baseline invariant in its full form (storage flat,
    shortage-free every month, nothing saturating) stays M24's, as the
    spec has it. M23 arms the half that does not need data:
    `test_the_clock_preserves_the_annual_answer`, which skips itself once
    the dataset holds stores.
  * `tools/snapshot.py` still carries no period detail (M24, per the
    spec). It needed none here: M23's zero-diff proof is on a T=1 world
    the old tool already understands.
  * Per-month `verify_prices` on the REAL world is unexercised — there is
    no timed scenario to run it against yet (M25/M26). Exhaustive on toys
    today, and the CLI flag is in place.

- Open bugs: none. One behaviour worth knowing rather than fixing: a
  store authorised to release but with no useful month left to do it in
  can push a node's monthly price NEGATIVE (measured: −2.00, exactly the
  per-period carry). That is the honest dual — a tank that must shed
  stock is grateful for an extra tonne of demand — and it is a property
  of the scenario, not of the formulation.

- Decisions:
  * **THE BOUNDARY RULE IS NOT WHAT THE SPEC SAID, and the probe is why.**
    The spec asked for `closing >= opening`. Measured on a toy: that rule
    drains the tank in month 1 and refills it in month 3 (`[0, 0, 10]`
    against an opening level of 10) — in the BASELINE. The cause is
    structural: in a flat, perfectly-foreseen world with a positive
    carrying cost, freely-drawable stock is worth draining at the first
    opportunity and rebuying at the last. The short proof: the
    forward-spread identity requires `price(t+1) = price(t) + carry`
    while a store carries strictly inside its bounds, but a stationary
    baseline has flat prices — so a store sitting flat at a positive
    level MUST be at a bound, and only a floor at its opening level can
    hold it there. **The human chose the per-period floor on 2026-08-25**,
    over the spec-literal rule and over a third option the probe measured
    (charging the carry rate on DEVIATION from the opening level, which
    uniquely gives a baseline bill exactly equal to the static one but
    charges a sourced $/bbl-month for being BELOW normal, which no source
    covers).
  * **The consequence, stated rather than buried: no store bridges
    anything unless a scenario authorises it.** That is honest — this
    model has no risk and no surprise, so it cannot explain why anyone
    holds stock; the reason lives outside it and drawing on it takes an
    explicit decision. **M26's contested-Hormuz scenario therefore NEEDS
    an `authorize_drawdown`, and M22 already found a sourced one** (US
    172 Mbbl / IEA 400 Mbbl authorised 11 Mar 2026), so the phase's
    "both scored events carry their own sourced authorisation volume"
    still holds. A store curated to open EMPTY has a floor of zero and IS
    freely usable — the dataset's curation is what distinguishes "spare
    capacity" from "somebody's reserve".
  * **Quantities SUM over the months; prices and rents AVERAGE over
    them.** Not a convention: one more tonne of ANNUAL demand arrives as
    1/T per month, so what it costs is the mean of what a tonne costs in
    each month. Probed to 4e-11, and it is what let `price == dual +
    shortage_bound_dual` survive verbatim.
  * **The period index is INNERMOST in every column group**, and stores
    emit no column at T=1 — that pair is what makes the reduction
    bit-exact for free rather than engineered, exactly as M17's
    absent-tranches reduction was.
  * **Stores hang off the IN row, not the OUT row.** Importing into a
    tank should not pay the transshipment relay charge; drawing a tank in
    order to EXPORT should. The IN attachment gets both.
  * **A whole-horizon change writes the SCALAR and no schedule**; a
    change naming months writes only the schedule and leaves the scalar
    telling the truth about the rest of the year. That is what keeps all
    ten shipped scenarios and every consumer of `edge.capacity` untouched
    bit for bit.
  * **`authorize_drawdown` takes `from`, not `periods`** — the permission
    is one-sided on purpose, because forcing a reserve to be refilled by
    a given month is a policy claim no source makes. The validator
    refuses `periods` on it rather than guessing.
  * The two traps this milestone hit, both now pinned by tests:
    **`_evolve` must read the PER-PERIOD value, not the scalar** (reading
    the scalar silently reset a timed shock whenever a second scenario
    was stacked on it — which is what `verify_prices` does on every
    price, and it showed up as measured prices in the hundreds of
    thousands); and **emptying a store does not remove storage from the
    world** (an empty tank with capacity intact fills in the cheap month
    and draws in the shocked one, bridging anyway — the honest twin
    zeroes the CAPACITY, which is also the instrument M26 needs).

## 2026-08-25 — M22: Sourcing pass 5 — what the world holds in its tanks

- Shipped: the M22 findings memo in `DATA_NOTES.md`, accounting for all
  seven hunt targets (a)–(g) by name, with **15 new sources actually
  retrieved and read** plus three re-reads (`eia_steo_3a`,
  `eia_steo_chokepoints`, and `usda_grain` — the Aug 2026 circular
  pulled fresh and its ending-stocks tables extracted with pypdf, the
  M1 pattern, **with the column-order trap caught running BOTH
  directions in one document** and every figure anchor-checked before
  being read off). **(a) FOUND end to end**: the SPR's monthly 2022
  drawdown curve retrieved whole (593.7 → 372.0 Mbbl; net −221.7 Mbbl
  ≈ 30.2 Mt), capacity 714 Mbbl ≈ 97.4 Mt, the Dec 2025 opening stock
  413.5 Mbbl ≈ 56.4 Mt, and the authorization ledger — 180
  (IEA-coordinated program) + 38 (FY22 mandated) + 1.8 (exchange) =
  219.8 vs 221.7 drawn, **tying out within 0.9% before the engine
  exists**. **(b) FOUND**: world strategic inventories as of Dec 2025 —
  the baseline year — in one EIA document (China ~1.4 Gbbl as EIA's
  labelled estimate, Japan 263 Mbbl, OECD Europe 179, Korea 79, Gulf
  on-land stocks); the US commercial crude monthly series (Dec 2025
  411 Mbbl); and the scorecard fact that **2022's commercial stocks
  ended the year FLAT (+8.9 Mbbl) — the SPR did the work**. The
  measure trap named a sixth time: STEO's OECD inventory rows are
  crude AND OTHER LIQUIDS, trajectory-shape only. **(c) FOUND**:
  2025/26 world carryover — wheat 280.2 Mt, coarse grains 330.5 Mt,
  **~half of it Chinese** (122.2 + 178.1). **(d) LABELLED**: the
  boil-off rate refused retrieval three ways → `recollection`
  0.03–0.05%/day, the label is the finding (the coal-parity pattern);
  the European underground-storage counterexample (≈74 Mt
  LNG-equivalent, 95% full entering winter 2022, filled partly by
  record LNG imports) sourced and recorded WITHOUT relitigating the
  locked near-nil decision — adding that store is kickoff-amendment
  territory, says the memo. **(e) FOUND as bands**: crude
  ~$0.25–0.50/bbl-month (the 2020 Cushing squeeze, trade-press tier
  labelled), grain 4¢/bu-month ≈ $1.6/t-month (Univ. of Illinois) —
  carry is thin against commodity values, so bridging is affordable
  and the draw decision genuinely the LP's. **(f) FOUND, with a
  sourced stock response**: the 2026 clock — AIS marker end-Feb, **US
  172 Mbbl / IEA 400 Mbbl authorized Mar 11, 2026 (~120 days)**, Brent
  $118 Apr 29 → MOU Jun 17 → $72 Jun 26, global draws 4.2 → 3.8 M b/d
  easing, recovery "early 2027" — the acute window reads March–June,
  and 2Q26's draws alone are ~52 Mt from storage: reality bridged this
  event at exactly the scale the model's new stores carry. **(g)
  FOUND**: the 2022 ramp (sixth package adopted Jun 3, seaborne ban
  effective Dec 5, pipeline exempt) and the response calendar (Mar 1 /
  Mar 31–Apr 7 / Oct 18 / December). The pass's clean surprise: **both
  scored events carry their own sourced authorization volume, so
  `authorize_drawdown` is exercised twice with zero invented
  numbers.** No data changed.
  **Checkpoint met:** the memo accounts for (a)–(g) by name; every new
  sources-table entry names a document actually retrieved and read
  this session (search snippets recorded as leads, never citations —
  the failed fetches are in the memo's not-obtained ledger); suite
  untouched at **235 passed, 2 skipped**; `verify.py` PASS (no
  `--restart` — M22 changed no served source).

- Deferred:
  * **The boil-off rate and global LNG tank capacity** — MDPI 403,
    DOAJ 403, CME timeout ×2, GIIGNL mirror 404, Iowa State AgDM
    A2-33/C2-24 403; all recorded so the hunts are not repeated. M24
    labels both `recollection`.
  * (M23: the mechanism in the engine, probed before designed.)

- Open bugs: none.

- Decisions:
  * **The input/scorecard split got its working form**: authorizations,
    durations and capacities are inputs — reality published them in
    advance of the behaviour; drawdown curves and transit volumes are
    scorecard and may anchor nothing. Every number in the memo is
    labelled which side it sits on.
  * **China's strategic figure enters as EIA's third-party estimate
    and keeps that label** — China does not report; 191 Mt with the
    provenance on its face beats omitting the largest store on earth.
  * **Coarse-grain country stocks stand in for corn**, overstatement
    (barley/sorghum/oats) stated — the circular publishes no corn-only
    country stocks table.
  * **The 2022 commercial-flat fact is a scorecard row M25 must not
    forget**: a model that bridges 2022 by draining commercial tanks
    instead of the authorized SPR has reproduced the volume and missed
    the mechanism.

## 2026-08-25 — M21: The console — shortage with a face (PHASE 4 COMPLETE)

- Shipped: **who goes without, on screen.** The node panel's shortage row
  decomposes by tranche — "captive core (worth 614/t): served in full
  (51 Mt); switchable (worth 303/t): unmet 12.8 of 12.8" — and the impact
  report's unmet-demand table carries the same composition per row, every
  number computed in `mapview.py` (`_node_panel` tranche block, `_report`
  gaining `shocked_sol`) where four new tests read it — the M4 rule,
  unchanged. `TRANCHE_EXPLAINER` is new in `engine/solve.py` beside the
  other two, printed by the shock CLI's unmet section and served in both
  view models so the CLI and console cannot drift: a tranche value is
  DATA, not a dual, and a node that goes short prices at its marginal
  unserved buyer. The cut-off pill stopped claiming "paying the shortage
  penalty" (no longer always true) and states the condition instead. One
  CSS rule (`.tranche-row`, existing tokens); nothing else restyled — the
  deferred redesign stays deferred. `.claude/launch.json` added so the
  browser pane can attach to the running server.
  **Checkpoint met, driven in the live browser** (zero console errors):
  loading `europe_2022_gas.json` from the picker reproduces M20 to the
  digit — bill **21,849.3 (+68.0%)**, unmet **28.9 Mt/yr** — and japan's
  panel shows the core fed / switchable unserved split with the price
  landing on 303.28 (the marginal unserved buyer, as the explainer under
  it says); loading `hormuz_2026_contested.json` reproduces M19.5 — bill
  **191,553.1**, unmet **273.3**, crude's inelastic cores served in full
  while elastic margins absorb (US 54.5, China 43.9, Europe NW 21.3);
  `verify.py --restart` PASS; **235 passed, 2 skipped**.

- Deferred: nothing new. **PHASE 4 IS COMPLETE (M16–M21 plus the decimal
  M19.5). Stopped for the human's confirmation before Phase 5, per the
  spec.** Standing items for a future phase, all logged where they arose:
  per-buyer switchable stop-prices (the coal-parity hunt, twice failed —
  the one number that would fix the 2022 geography); the six recollection
  pipeline capacities; the uncapped overland lanes (fix-list item 9);
  the visual redesign (deferred since M5, untouched on principle).

- Open bugs: none.

- Decisions:
  * **The pill wording change is the honest minimum**: "cut off — paying
    the shortage penalty" was a true statement about the uniform-penalty
    model and a false one about a tranched node, whose price is the
    share-weighted average of what ITS buyers would have paid. The pill
    now states the condition ("nothing arrives") and the price line plus
    the tranche rows say what it costs, traceably.
  * **Tranche rows render only where there is shortage** (panel) or in
    the unmet table (report) — a fully-fed tranched node's panel stays
    as quiet as it always was. The composition is the story of the pain,
    not furniture.

## 2026-08-25 — M20: The 2022 backtest — Europe outbids Asia

- Shipped: **the phase's second scored event, and the pure one** — no
  chokepoint, no premium, a desperate buyer enters the market.
  `scenarios/europe_2022_gas.json`: European LNG demand +47.2 Mt/yr (the
  observed ABSOLUTE EU+UK surge of +6.3 Bcf/d, `eia_tie_57000`, at the
  sourced 48.7 Bcf/Mt), factor 1.3728 per European node — argued from
  the absolute surge because the 2025 baseline already ate the relative
  one (the M16 double-count trap, dodged in the scenario's own notes).
  **Three of the four scorecard rows EMERGE: Europe is served in full,
  every captive core holds, and 100% of the shed lands on
  price-sensitive tranches — 28.92 Mt/yr, exactly the surge minus the
  world's 18.3 Mt of slack. The fourth row misses: the model sheds
  japan/korea's switchable slices where reality shed China and South
  Asia.** Diagnosed to ONE number: all switchable slices share the
  global 303.01/t recollection value, so freight picks the shedders —
  and the sensitivity records prove it (india's value −20% moves the
  shed onto india; china's onto china; a 20% asymmetry inside the
  number's own uncertainty reproduces the observed geography).
  Direction encoded at the level the mechanism earned
  (`test_the_2022_backtest_direction_holds`: Europe served, cores fed,
  shed price-sensitive-only, size in a loose band; geography
  deliberately NOT asserted, docstring says why); the sensitivity file
  now scores BOTH backtests under all 24 perturbations — 24/24 hold on
  both. **Checkpoint met:** the scenario runs on the CLI and the report
  reads correctly; the scorecard table is in `DATA_NOTES.md` M20; the
  direction test guards what emerged; 231 passed, 2 skipped (the second
  skip is the monotonicity test correctly excusing a demand-changing
  scenario); `verify.py` PASS (scenario files are read per request — no
  restart needed, by M5's design).

- Deferred:
  * **Per-buyer switchable stop-prices** — the geography residual's fix,
    and the same gap as the twice-failed coal-parity hunt. What would
    close it: independent evidence that South-Asian spot buyers stop
    lower than Northeast-Asian industrial flex (fuel-substitution
    economics per country). Logged as the successor to the M18
    "weakest number" flag.
  * (M21: the console — the last milestone of the phase.)

- Open bugs: none.

- Decisions:
  * **Two observed drivers deliberately not imposed, per the sourced
    record**: part of China's −20% was zero-COVID contraction, not price
    (`eia_tie_56680` states it), and 2022's supply pool was tight where
    the model's 2025 baseline carries slack. The scenario tests the
    price mechanism in isolation; the write-up says what that excludes.
  * **The geography was NOT encoded and NOT tuned** — pinning
    japan/korea as the shedders would enshrine an artefact of a uniform
    recollection value; nudging india's value down to pass the backtest
    is what the circularity rule exists to forbid. The residual is
    recorded with its one-number diagnosis instead.

## 2026-08-25 — M19.5: Crude demand gets a value structure (the human's choice at the M19 stop)

- Shipped: **the cross-commodity comparison is values-vs-values, and the
  verdict firmed up.** One GLOBAL crude structure on all 31 consumers
  (world-level anchors): an **elastic margin, share 0.07 `derived`** from
  the sourced short-run elasticity, **value 760.19/t `derived`** (1.5 ×
  the 2025 delivered tonne); an **inelastic core, share 0.93, value
  1,000.0 `recollection`** — never observed stopping, bounded below by
  the sourced revealed floor (~$815/t: 2011 demand +1.2% at $111.26/bbl,
  three years above $108, and the only declines since 1983 took a
  financial crisis on top of $97 — `eia_tie_4550`, `eia_tie_9530`,
  `eia_perf_profiles`, `eia_brent_annual`), deliberately equal to the old
  penalty so the relabelling is visible. Census **525 → 649**. Baseline
  unmoved AGAIN (±0.0000, same three e-08 tied flows). Sweep v2 and the
  sensitivity records regenerated (their live-agreement guards fired as
  designed and now pass against the new world).
  **The re-score:** crude through contested Hormuz **−74.3%** (observed
  −77.3 — the closest yet); Saudi −15.5% (toward the observed −26.6);
  **grain through the contested strait 0.0% — M14's known-wrong −100%
  grain row FIXED by nobody tuning anything** (crude's 760 margin loses
  slots to untranched grain at 1,000, and reality's Gulf grain indeed
  never stopped; the grain knife-edge flip is gone from sweep v2
  entirely); **LNG −100.0% — the overshoot STANDS, values-vs-values,
  24/24 sensitivity perturbations holding** (now including crude core
  and margin ±20%). At severity 1.0 the fear differentials (11/16/104
  per tonne) are an order below the value gaps, so contested ≡
  throttle-only physically and fear only re-prices the crossing.
  **Checkpoint met:** 229 passed, 1 skipped; `verify.py --restart` PASS;
  `snapshots/current.json` re-frozen (649 quantities); DATA_NOTES M19.5
  written; three behavioral pins amended in the open (see decisions).

- Deferred: nothing new. (M20 and M21 proceed per the human's M19
  decision — "re-score and continue".)

- Open bugs: none.

- Decisions:
  * **The phase's answer on the overshoot, final form:** at
    historically-evidenced demand values on every side, war-risk
    insurance at any severity cannot push Gulf LNG through a throttled
    Hormuz past crude and grain. Reality's surviving 6 Mt/yr belonged to
    buyers above oil parity — a tail a two-tranche structure cannot see,
    entangled with M11(d)'s vetting-and-flags evidence. Not tuned, not
    asserted away; no non-zero-LNG test armed.
  * **The crude core equals the old penalty ON PURPOSE.** Any number
    picked for an unobserved stop-price is recollection; picking 1,000
    makes the relabelling visible as exactly that and keeps
    untranched-vs-core comparisons regime-neutral. The honest content is
    the bound (≥ ~815 sourced) and the label, not the digits.
  * **Three test amendments, each keeping the proven relationship and
    updating the pinned value** (kickoff r2's escape hatch, exercised in
    the open, full detail in DATA_NOTES M19.5): the M3.5 cut-off pin now
    expects the share-weighted tranche average (983.2133, the M17
    identity); the M14 composition assertion — true only of the
    uniform-penalty engine — became "fear is not free" (contested bill >
    throttled bill); the M15 picker pin now expects grain lanes beside
    crude and asserts no-LNG, which is the claim that survives.
  * **Grain's fix is the milestone's best evidence the values are
    pointed the right way**: a row the model had wrong for two phases
    corrected itself the moment crude demand stopped being uniformly
    infinite-ish — with the observed behaviour reproduced and the
    knife-edge dissolved.

## 2026-08-25 — M19: The overshoot, re-scored — and it did not close. STOPPED for the human.

- Shipped: **the phase's measurement, ending in the spec's own stop
  clause.** The scoring table (five columns: throttle-only and contested,
  uniform vs tranched, vs observed) in `DATA_NOTES.md` M19; **sweep v2**
  (`snapshots/severity_sweep_tranched.json`, 30 solves, the M14 grid on
  the tranched engine) with its live-agreement and severity-0 guards
  re-armed in `tests/test_snapshot.py` and the tool now REFUSING to
  overwrite the frozen v1; **the sensitivity check** (scoping decision 4:
  20 perturbations of the tranche values, ±20% singly and together,
  `snapshots/tranche_sensitivity.json`, with a live-replay test); and
  **the fear-only peel ladder** stored beside it. 5 new tests; 230
  passed, 1 skipped; `verify.py` PASS (no `--restart` — M19 changed no
  served source).
  **THE RESULT: contested LNG through Hormuz is −100.0% against the
  observed −93.2% — the overshoot did NOT close, the physical allocation
  is byte-identical to M14's, and 20 of 20 sensitivity perturbations
  hold every conclusion.** Diagnosis, measured three ways: the tranched
  LNG cores (613.76/t) lose the throttled ceiling to UNTRANCHED crude
  demand still worth the arbitrary 1,000/t penalty — LNG's flip sits
  below severity 0 (sweep v2); ±20% on every value moves nothing; and
  the captive cores ARE fed in full, but from OUTSIDE the strait, which
  is a different mechanism from reality's "6 Mt paid the premium and
  sailed through". One sentence: **under a binding ceiling the LP
  compares a sourced LNG value against an unsourced crude penalty, and
  the penalty wins.**
  **Checkpoint met on the failure branch:** the residual is measured and
  written up; NO direction test armed, NO value touched; the options are
  laid out in `DATA_NOTES.md` M19 and the build is STOPPED for the
  human's decision.

- Deferred: **M20 (the 2022 backtest) and M21 (the console) — pending
  the human's choice** between (a) accept the overshoot as
  structural-with-diagnosis and continue, (b) insert M19.5 to source a
  crude willingness-to-pay so the comparison is values-vs-values, or
  (c) both in order. Recorded in `DATA_NOTES.md` M19.

- Open bugs: none.

- Decisions and findings:
  * **What DID emerge is the phase's mechanism working where the data
    allows it**: the fear-only ladder steps exactly at the switchable
    stop-price (all four switchable slices quit between severity 2.5 and
    3.0, premium $260→$313 vs value 303.01 — 67.1 Mt/yr at once, at
    three times the observed 2Q26 fear level); within-LNG rationing is
    right at every severity (cores fed, switchable absorbs); and the
    bills stopped pricing every disappointed buyer as a captive Japanese
    power plant (contested bill 286,624.5 → 239,964.7 on identical
    flows).
  * **Grain's flip is 0.8993 on BOTH engines, to four decimals** —
    grain is untranched, so v1 and v2 agree exactly where they should
    and nowhere else. An unplanned consistency check of the whole M17
    engine change, passed.
  * **The sensitivity result is the strongest evidence the residual is
    structural**: even all cores at ×1.2 (737/t) lose to crude's 1,000.
    Closing the gap honestly requires a crude demand-side VALUE, not a
    bigger LNG number — which is why option (b) is on the table rather
    than any tune.
  * **`tools/severity_sweep.py` now defaults to the v2 path and refuses
    the v1 path outright** — a bare run can no longer destroy the
    phase's before-record.
  * **Saudi through-put note**: tranching moved the throttle-only Saudi
    row from −16.0% to −12.8% (observed −26.6%) — with LNG and grain
    cheaper to strand, crude inherits more ceiling, the M14 trade again.
    The M10 tripwire's loose bands still hold; nothing was widened.

## 2026-08-25 — M18: The demand side, curated

- Shipped: **the M16 evidence became data — four LNG buyers gained a
  two-tranche value structure; everything else deliberately kept the
  cliff.** One shape for all four (a captive/contracted core at OIL PARITY
  above a switchable slice at the alternative-fuel stop-price), one split
  argued per node: japan 0.8 core (`derived` from the sourced 82%
  power+industry share), south_korea 0.6, china 0.6, india 0.3 (all three
  `recollection`, each saying why). The two values: **core 613.76/t**,
  `derived` end to end (Brent 2025 $69.14/bbl retrieved from EIA's own
  annual series ÷ 5.689 MMBtu/bbl × 50.50 MMBtu/t); **switchable
  303.01/t, `recollection` on its face** — the coal-parity hunt failed
  again, so the label is the finding. Crude and grain untranched, argued
  from the M16 elasticity and FAO evidence. Census **509 → 525** (+6
  derived, +10 recollection); 9 new source registry entries. The
  revealed-preference floor test armed
  (`test_every_tranche_value_clears_the_baseline_price`); the two M14
  sweep live-agreement tests fired exactly as the spec predicted and were
  **deliberately retired** — `snapshots/severity_sweep.json` is now a
  frozen historical document of the uniform-penalty engine under a
  schema-only check, and M19 re-arms the pattern on sweep v2.
  **Checkpoint met:** baseline cost 13,008.4968 → 13,008.4968 (+0.0000),
  prices unchanged, shortage-free, nothing saturates; the only flow
  movement is ±1.8e-08 Mt (eighteen grams a year) on the tied Gulf-crude
  triangle at freight −3.4e-08 — the predicted layout tie-reshuffle,
  pure ties as the r2 kickoff allowed; re-scored scenario table in
  `DATA_NOTES.md` M18; `verify_prices` on the baseline and ALL TEN
  scenarios: **803 prices, zero disagreements, zero kinks** (54 s);
  `snapshots/current.json` re-frozen (79 flows, 93 prices, 525
  quantities); `verify.py --restart` PASS; **225 passed, 1 skipped**.

- Deferred:
  * **The switchable value (303.01/t) is the weakest number in the new
    data** — `recollection`, hunted twice without a retrievable
    coal-parity document. What would close it: any independent gas-to-coal
    switching parity in $/MMBtu for Asian power.
  * (M19: score the contested backtest on the tranched world — and the
    M18 measurement already says the overshoot did NOT close by itself,
    so M19 ends in a stop-for-discussion; the flags are written up in
    `DATA_NOTES.md` M18.)

- Open bugs: none.

- Decisions and findings:
  * **Seven of ten scenarios are numerically identical, including the
    fear-only contest** — at severity 1.0 the premium plus freight
    (~115/t) is still below the switchable stop-price (303/t), so fear
    alone prices out nobody; tranches bite only where a CEILING binds.
    The severity at which fear alone starts pricing out switchable
    buyers is ~2 — M19's sweep will find it exactly.
  * **The composition is the mechanism working**: in every
    shortage-bearing world the captive cores are FED (japan's 34.0 Mt
    core served; its unmet is exactly its 12.8 Mt switchable slice) and
    untranched turkey outbids the tranched switchable slices. Unmet
    totals stay pinned by the ceiling (273.3 — the M14 identity holds);
    tranches move who, inside a nation, goes without.
  * **The bills fell ~16%** on the throttled scenarios because an
    unserved tonne now costs its tranche's value instead of 1,000 — the
    model stopped pricing every disappointed buyer as a captive Japanese
    power plant (the M16 diagnosis, now retired).
  * **Two flags raised and NOT tuned away** (full write-up in DATA_NOTES
    M18): LNG through a throttled Hormuz is now 0.0 with no contest —
    untranched crude at the arbitrary 1,000 penalty outbids the sourced
    LNG cores at 613.76 for ceiling slots — and the contested backtest's
    LNG row is unchanged at −100%. Whether the throttle-only move
    (−82.6% → −100% vs observed −93.2%) is honesty or a
    sourced-value-vs-penalty distortion is M19's cross-commodity
    question, brought to the human with these measurements.
  * **M15's console needed nothing**: the panel reads `mapview.py`, which
    reads the engine API, and every number it shows was already carried
    through. The tranche breakdown reaches the browser at M21.

## 2026-08-25 — M17: The mechanism in the engine — shortage with a value structure

- Shipped: **tranched demand, probed before designed.** The probe (scipy
  1.18.1, scratchpad, before any engine code) re-derived the M3.5 price
  identity for the tranched case in all five regimes — slack, interior,
  at-bound, cut-off, exactly-at-a-boundary — and every one agreed with
  perturb-and-resolve to 1e-6: **price = IN-row dual + Σ share_k ×
  tranche-bound dual_k**, reducing exactly to M3.5 for one tranche. Then
  the engine: `tranches` on `Node` (shares of demand + per-tonne values,
  loader-validated: shares sum to 1, values positive and strictly
  descending, labels unique, no tranching zero demand); one shortage
  column per tranche in `_index` (untranched demand emits the pre-M17
  column in the pre-M17 position — **bit-exact, test-pinned**);
  `solution.shortages` unchanged as the aggregate with
  `solution.shortage_detail` new beside it (served rows included for
  tranched demand); `Diff.shortage_detail_changes`; tranche lines in both
  CLI reports. `scale_demand` and `verify_prices` needed **zero changes**
  — tranches are shares, so both already do the pro-rata thing the
  identity prices. 16 new tests (8 toy-world tranche tests, 6 loader
  refusals, 2 architecture pins in the invariants suite).
  **Checkpoint met:** the toy pins partial rationing both ways round AND
  the headline ("a premium prices out the switchable tranche but not the
  core" — fear rations by willingness to pay through a wide-open strait);
  probe findings written into `CLAUDE.md` the way M0's and M3.5's were;
  baseline byte-identical (`tools/snapshot.py --fixture
  snapshots/current.json`: **ZERO differences above 1e-09**, dataset
  untouched, no re-freeze needed); **226 passed, 1 skipped**;
  `verify.py --restart` PASS.

- Deferred: nothing new. (M18: the curated tranches into `world.json`;
  the revealed-preference floor test arms there; the M14 sweep's two
  live-agreement tests get deliberately retired there, per the spec.)

- Open bugs: none.

- Decisions:
  * **The reported price answers the PRO-RATA question, and that is now
    written down.** "One more tonne of demand" raises every tranche's
    bound by its share, so the price is the share-weighted marginal cost —
    at a cut-off tranched node, the demand-weighted average of its tranche
    values, not a flat penalty. This is also exactly what `verify_prices`
    measures (it perturbs via `scale_demand`), so the referee and the
    report ask the same question by construction.
  * **`shortage_bound_dual` keeps its name and shape** — it becomes the
    weighted SUM of the tranche bound duals, so every M3.5 consumer
    (tests, mapview, the price-identity check) is untouched; the
    per-tranche split lives in `shortage_detail` where it can be taken
    apart.
  * **The probe's kink surprise:** the engineered tranche-boundary case is
    NOT a kink for the pro-rata question, because the bounds move WITH
    demand. The old kink kinds are unchanged; `verify_prices` stays the
    referee, and the toy contest world measures clean.
  * **Values are canonically DESCENDING and the loader refuses any other
    order** — the layout must be deterministic or two datasets stating the
    same structure would produce different canonical plans.
  * **Layout warning recorded for M18** (in `CLAUDE.md`): adding tranches
    shifts column indices, so the M3.5 squared-index tie-break may
    re-break exact ties into a different equally-cheap plan. Expected,
    freight_delta 0; a flow change with a REAL freight delta means a
    value or the floor is wrong.

## 2026-08-25 — M16: Sourcing pass 4 — what a tonne is worth

- Shipped: the M16 findings memo in `DATA_NOTES.md`, accounting for all
  five hunt targets by name, with **14 new sources actually retrieved and
  read** (two of them PDFs — the 49-page EIA elasticities working paper
  and the 11-page FAO food-crisis panel paper — pulled by WebFetch and
  extracted with pypdf, the M1/M6/M11 pattern). **(a) FOUND:** Japan's
  LNG demand is structurally captive — 98% arrives as LNG, power +
  industry take 82% of gas (2022), and the demonstrated substitute is
  OIL-fired generation (2012: +105,000 b/d of crude and fuel oil burned
  for power) — with a revealed price floor: **Japan paid $16.62/MMBtu
  average through 2012 while raising volumes 11%**; Korea has documented
  coal/nuclear switching room (gas burn −20% in early 2015 on price).
  **(b) PARTLY FOUND:** the unit chain is fully sourced (48.7 Bcf/Mt ×
  1,037 Btu/cf → **50.5 MMBtu/t LNG**; 5.689 MMBtu/bbl for oil parity),
  giving derived previews — captive floor ~839/t, oil-parity backstop
  ~620/t at $70 crude, glut floor ~90/t — but **no retrievable document
  stated a gas-to-coal switching parity**; three fallbacks recorded for
  M18. **(c) FOUND:** short-run crude-price elasticity of demand averages
  **−0.07** (China −0.01; EIA working paper) — supports at most a thin
  crude tranche. **(d) FOUND:** grain's cliff is already honest (2007/08:
  prices doubled-tripled, food consumption barely moved); the only
  evidence-backed split is FEED-vs-food, M18's call per node. **(e)
  FOUND, five sourced numbers:** EU+UK LNG +73% (+6.3 Bcf/d) in 2022;
  China −20%; India+Pakistan+Bangladesh −18%; Japan retook the #1 rank
  and Korea held at +2% on a record bill — the captive/spot split exactly
  where the mechanism needs it. No data changed; census untouched.
  **Checkpoint met:** memo accounts for (a)–(e) by name; every new
  sources-table entry was retrieved and read this session; suite
  untouched at 210 passed, 1 skipped; `verify.py` PASS.

- Deferred:
  * **The gas-to-coal switching parity** — not found in any retrievable
    independent document. M18 falls back to the pre-2021 spot band the
    documents DO support (glut floor ~$2/MMBtu to oil-parity ceiling),
    hunts coal-parity arithmetic again, or labels `recollection`.
  * **IEA's *Gas Market Lessons from the 2022–2023 Energy Crisis*
    refused automated fetch (403)** — would have been the single best
    (e) document; recorded so the hunt is not repeated.
  * **Japan's exact 2022 import change ("−3%") is NOT citable** — it
    appeared only in a search snippet, never in a retrieved page. Japan's
    2022 hold rests on `eia_tie_57000` (rank) and Korea's `mees_korea_2022`.

- Open bugs: none.

- Decisions:
  * **October-2021 price records corroborate but must not anchor.** The
    2021 run-up is the 2022 crisis's own onset (Russian flows already
    falling), so hanging a tranche value on it would leak the scored
    event into the anchors. Fukushima 2012 is the primary independent
    anchor; the memo flags the entanglement rather than smoothing it.
  * **The uniform `SHORTAGE_PENALTY` of 1,000/t turns out to be almost
    exactly a captive buyer's oil-parity ceiling at 2012 crude prices** —
    the cliff was accidentally calibrated to the one buyer who never
    jumps, which is precisely why it rations everyone as if they were
    Japan. Recorded as the cleanest one-sentence diagnosis of the
    bang-bang overshoot yet.
  * **The captive story is internally consistent and the memo shows it:**
    Japan paid $16.62 when its own oil parity was ~$19.7 — it paid UP TO
    the cost of burning oil instead, and burned some oil at the margin.
    The captive core's value is oil parity, not infinity.
  * **M20's double-count trap, caught two milestones early:** the 2025
    baseline already contains post-2022 elevated European LNG demand, so
    scaling by the observed +73% would apply the surge twice. The
    scenario must argue from the absolute +6.3 Bcf/d (≈ +37% on the
    model's European total); options go in the scenario's notes.
  * **Pakistan and Bangladesh are not nodes**, so their 2022 dropout has
    no exact counterpart; `india` maps directly and `southeast_asia` is
    the nearest price-sensitive proxy. The scorecard tests direction and
    rough shares, never node-exact tonnages — written into the memo.
  * **SPR behaviour is out of scope, not a tranche** — stockpile response
    needs storage, which the single-period model deliberately lacks
    (kickoff §2). Recorded so nobody models a reserve as demand.

## 2026-08-25 — M15: The console — rent beside fear (PHASE 3 COMPLETE)

- Shipped: **the contest reaches the browser, and the chokepoint panel
  decomposes what a tonne pays to cross.** A `contest:` control in the
  console bar (chokepoint select + severity, default 1.0, step 0.25) that
  pushes `contest_chokepoint` onto the same modification list every other
  shock uses and POSTs the whole list to `/api/shock` — the console stays a
  client of the engine, never a second implementation. Chip label reads
  "contest Hormuz @ 1", never "close". **The panel's new block is the
  point of the milestone:** a `cost of passage, per tonne` table with
  `rent / scarcity · a dual` beside `war risk / fear · data` and their
  total, one row per commodity, plus `PREMIUM_EXPLAINER` (new, in
  `engine/solve.py` so the CLI and console cannot drift) and a sentence
  naming the mechanism. Every number is computed in `mapview.py`
  (`_contest_panel`), where six new tests read it — the M4 rule, unchanged.
  7 new tests; 210 passed, 1 skipped.
  **Checkpoint met, driven in the live browser:** one click contests
  Hormuz, re-solve in 38 ms, bill **25,610.7** — the CLI's figure to the
  digit; loading `hormuz_2026_contested.json` from the picker reproduces
  M14 exactly (**286,624.5, +2,103.4%**, unmet 273.3 Mt, Hormuz 244 of 244
  at 100%) and the panel shows **crude 978.17 + 11.00 = 989.17, grain
  978.17 + 16.15 = 994.33, LNG 978.17 + 104.17 = 1,082.34**; save → clear →
  reload from the picker round-trips the new op and returns the same bill;
  zero console errors; `verify.py --restart` PASS.

- Deferred: nothing new. **The visual redesign stays deferred** — M15 added
  one CSS rule (`.verdict.warn`, using the existing `--amber` token) and
  one selector to an existing flex rule. Nothing was restyled.

- Open bugs: none. **PHASE 3 IS COMPLETE (M11–M15). Stopped for the
  human's confirmation before Phase 4, per the spec.**

- Decisions:
  * **Contest is NOT a cp-toggle beside "close a chokepoint".** Closing and
    contesting are different physical claims — one narrows the water, the
    other prices it — and sharing a control would invite reading a contest
    as a closure. It takes a severity for the same reason `scale` takes a
    factor, and it sits in its own `.contest-form` group.
  * **The console appends contests; it does not merge them.** Severities
    stack by ADDITION in the engine (M12), so two chips on the same strait
    are an escalation and the engine's own arithmetic decides. The console
    merging them would be a second implementation of that rule.
  * **The panel shows rent and premium as two columns, never one number.**
    They are different KINDS of number: the rent is an OUTPUT, the dual on
    the ceiling, discovered by solving, and identical for every commodity
    because the ceiling is one queue they all stand in; the premium is an
    INPUT, curated data with provenance, differing by commodity because
    hull values and cargoes differ. Merging them would produce an
    untraceable figure — precisely what this project keeps refusing to do.
    The column headers say `scarcity · a dual` and `fear · data`.
  * **A fear-only contest is the honest demonstration of the split.**
    Contesting Hormuz without throttling it leaves the rent at 0.00 and the
    war-risk column carrying the whole cost of passage — nobody is queuing,
    and every unit of cost is fear. Under the contested backtest both
    columns are non-zero. The same table tells both stories.
  * **`PREMIUM_EXPLAINER` lives in `engine/solve.py`, beside
    `RENT_EXPLAINER`.** The wording that distinguishes a dual from data is
    load-bearing, and two copies would drift.
  * **Contested is amber, not red.** `.verdict.warn` uses the existing
    `--amber` token: a red badge says the strait is shut, and the whole
    point of the op is that it is open and expensive.
  * **The panel's contest note says the ceiling above came from a different
    modification.** The contested backtest throttles AND contests, so a
    reader seeing a changed ceiling on a contested panel must not conclude
    that contesting narrowed it.
  * **M14's hand-check is now on screen.** Crude's total cost of passage
    under the contested backtest is 989.17/t, which is exactly the
    throttle-only congestion rent — the contest moved 10.995 of it out of
    the rent column and into the war-risk column, because crude is the
    marginal cargo. The panel makes that visible without anyone computing
    it in JS.


## 2026-08-25 — M14: The backtest, contested — and M13 got there first

- Shipped: **the phase's measurement.**
  `scenarios/hormuz_2026_contested.json` (the M10 throttle at factor
  0.1578, unchanged, plus `contest_chokepoint` at severity 1.0 = the
  sourced 2Q26 rate), the M14 section of `DATA_NOTES.md` with the
  three-column table, and **the severity sweep as a stored data product**:
  `tools/severity_sweep.py` → `snapshots/severity_sweep.json`, 30 solves,
  with each cargo's flip point BISECTED rather than read off the grid.
  **THE MECHANISM WORKS: LNG through Hormuz −100.0% against crude −70.9%,
  the LNG-first ordering reality had and the model never produced before,
  emerging from a premium built from hull values and cargo sizes with
  nothing calibrated to the outcome.** The tipping point is the more
  useful number: **the model's LNG stops sailing at a war-risk premium of
  $9.98/t (severity 0.0958) and 2Q26 charged $104/t — 10.4× past it.**
  Grain flips at $14.53/t (severity 0.8993); crude never flips, taking the
  whole 244.0 Mt/yr ceiling. `verify_prices` on the baseline and all TEN
  shipped scenarios: **803 prices measured, zero kinks, zero
  disagreements** (47 s). 5 new tests.
  **Checkpoint met:** both tables are in `DATA_NOTES.md`; the direction is
  guarded by `test_the_contested_backtest_cuts_lng_deeper_than_crude`
  alongside M10's untouched throttle-only tripwire; the sweep records exist
  as queryable JSON and a test re-solves two rows so a stale file cannot
  pass as measurement; 203 passed, 1 skipped; `verify.py` PASS (no
  `--restart` — M14 changed no served source).

- Deferred: nothing new. (M15: the console control and the rent-vs-fear
  panel decomposition — which M14 just handed a worked example, see the
  rent hand-check below.)

- Open bugs: none. The kink degeneracy stayed absent through what should
  have been its best chance yet: the premium changes cost coefficients,
  which is exactly the opening, and 803 measured prices found none.

- Decisions and findings:
  * **M10's conclusion needed a correction, and it is the biggest thing
    this milestone found.** M10 wrote that the LNG miss was "byte-identical
    under either throttle factor — proof it is a model question, not a data
    one." The measurement was right; the inference was too broad. Two
    factors rule out the FACTOR, not the dataset. **M13 — five overland
    lanes, no connection to Hormuz — moved LNG through Hormuz from −31.6%
    to −82.6%, roughly four-fifths of the gap to the observed −93.2%,
    before the contest was applied at all.** Re-measured on the M12 world
    to be sure: −31.6%, reproducing M10's published figure to the digit,
    which is how the harness was checked before anything was concluded.
  * **Why a lane in Canada moved a number in the Persian Gulf.** The
    location of the world's SPARE LNG capacity decides whether Gulf LNG is
    substitutable. Pre-M13 a rail fiction made all US LNG sell, so the idle
    margin sat on Qatar — spare capacity *inside* the strait, useless when
    the strait shuts, so the LP had to keep pushing Gulf LNG through. M13
    moved the margin onto the US, where the real swing supply is, and now
    American cargoes fill the gap instead.
  * **An independent check nobody fitted.** Observed LNG through Hormuz in
    2025 was 11.7 Bcf/d = 87.7 Mt/yr at the sourced 48.7 Bcf/Mt. Model
    baseline: 70.7 pre-M13 (19.4% low) → **85.3 post-M13 (2.7% low)**. M13
    was argued purely on physical mode and landed within 3% of a sourced
    figure.
  * **Under a BINDING throttle the premium does not change how much gets
    through — it changes WHICH cargo gets through.** Unmet demand is
    273.3 Mt/yr with the contest and 273.3 without it, to the decimal:
    the ceiling pins total delivered tonnage, so it pins the deficit. Only
    the composition moves (China crude 189.1 → 158.7; India LNG 0 → 14.9;
    Gulf grain 12.7 → 17.6). That is precisely what fix #6 asked for, and
    it is now a test, because otherwise someone reads the contested
    backtest as "the contest made the shortage worse".
  * **A hand-check that validates the mechanism inside the duals, exact to
    5e-15.** Hormuz's congestion rent is 989.168200/t under the throttle
    alone and 978.173200/t with the contest. The fall is **10.995000 — the
    crude premium at severity 1.0, to fifteen digits.** Crude is the
    marginal cargo, so one more tonne of capacity is worth exactly the
    premium less. **The rent (scarcity, the dual) and the premium (fear,
    the data) are separable, which is the decomposition M15 has to put on
    the panel — M14 just proved the arithmetic works.**
  * **It OVERSHOOTS, and the overshoot is structural, not a tuning
    problem.** Observed −93.2%, model −100%. Reality kept 6.0 Mt/yr sailing
    at a premium the model says is 10× too high for any of it to move.
    Cause: **a linear programme with a uniform shortage penalty rations
    bang-bang.** Every unmet tonne costs the same penalty regardless of
    commodity, so the LP passes the cheapest-to-deliver tonne and any
    premium asymmetry bigger than the freight differences decides the whole
    allocation. Tested against M10's alternative ceiling (250.0 Mt, which
    adds exactly the LNG that really did cross): the extra 6 Mt goes to
    **crude**. The model has no way to say "some LNG paid and most did
    not". **Reported, not tuned away** — the spec forbade calibrating the
    premium to the answer and that has not been done.
  * **The grain result has no counterpart in reality and the sweep says
    why to distrust it.** Gulf grain imports did not stop in 2026; the
    model stops them entirely at severity 1.0 — but the flip is at 0.8993,
    so it is a knife-edge, 10% of a severity point away from not happening.
    Grain's premium (16.15/t) sits close to crude's (10.995/t), which is
    exactly where bang-bang rationing is least trustworthy.
  * **Part of the observed −93.2% is not the model's to explain**, per
    M11's finding (d): ~37% of Qatar's LNG capacity was physically offline
    after the Ras Laffan strikes, and this scenario imposes no shut-in.
    Another reason the honest verdict is "overshoots", not "nearly exact".
  * **The crude rows moved slightly AWAY from observed, and that is the
    trade.** Saudi −16.0% → −9.5% (observed −26.6%), crude through Hormuz
    −74.6% → −70.9% (observed −77.3%): with LNG and grain priced out, crude
    inherits the whole ceiling. In absolute terms it is the closest the
    backtest has come — crude through Hormuz is 244.0 Mt/yr, which IS the
    observed 2Q26 oil transit; the percentage differs because the model's
    2025 baseline through the strait (839.8 Mt/yr) is 22% below the
    observed 1,075.6, a 31-node model carrying three commodities.
  * **The sweep grid is dense where the flip is and the flip is bisected.**
    LNG goes from flowing to zero between two adjacent hundredths of a
    severity point, so a uniform grid coarse enough to reach 2.0 would step
    straight over it. A tipping point quoted from a grid is a statement
    about the grid.
  * **The sweep file lives beside the snapshots, not in `data/`** — the M6
    reasoning: `data/` is served input and writing there makes a running
    server stale. And a test re-solves two of its rows on every run,
    because a stored data product that has drifted from the engine is worse
    than none: it reads as measurement and is memory.
  * **The real verdict, stated plainly.** Insurance alone is MORE than
    sufficient to explain a Gulf LNG collapse — the model needs only a
    tenth of the observed premium to stop LNG entirely. So the interesting
    question is no longer why LNG stopped; it is why 6 Mt of it kept going.


## 2026-08-25 — M13: The model warts

- Shipped: two deferred model bugs, both settled by making the dataset say
  what it means. **(1) The five overland lanes stopped pretending to be sea
  routes.** They get `mode: "overland"` — a third transport mode the loader
  now knows and *validates* (`TRANSPORT_MODES`, so a typo cannot quietly
  become a fourth kind of transport) — and a commodity list argued lane by
  lane in `DATA_NOTES.md`. **The wart, measured before removing it: a
  1,500 km rail-and-pipeline lane was moving 109.4 Mt/yr of LNG from the
  United States into Canada, and Canada — which produces 2.2 Mt of LNG and
  consumes none — then shipped 111.7 Mt back out to Europe and Japan. The
  US LNG export business was happening from Canada, by rail.** LNG is now
  barred from all five (overland gas is *pipeline gas*, a product this
  model does not carry); crude and grain survive per lane, and
  `caspian__turkey` is crude-only because the dataset's own note calls it a
  pipeline corridor. **(2) `close_edge` gained an optional `commodity`** —
  omitted still means the whole lane, so every earlier scenario keeps its
  meaning to the digit; named, it removes that commodity from the lane's
  list, which is exactly what `build_columns` reads, so the ban costs the
  LP its columns rather than pricing them out. No new schema, no new
  variables. Worked example `scenarios/russia_oil_embargo.json`; the
  console got the action line and the map got dashed overland arcs.
  Baseline total cost **12,802.2729 → 13,008.4968 (+1.611%)**; census
  unchanged at 509. 13 new tests.
  **Checkpoint met:** `canada__united_states` LNG is **0.0** (test-pinned);
  the snapshot diff is written up in `DATA_NOTES.md` with every line
  explained; the per-commodity scenario runs on the CLI *and* through
  `/api/shock` (driven live: "Russia – Japan: CLOSED to crude oil, open to
  the rest", bill +4.62% vs +5.62% for the blunt version, monotonicity
  holds, zero console errors); `verify.py --restart` PASS; 196 passed,
  1 skipped; `snapshots/current.json` re-frozen.

- Deferred:
  * **Overland lanes are still UNCAPPED** — new, and logged as item 9 in
    `DATA_NOTES.md`'s fix list. They inherited sea-lane semantics, where
    the ocean is not the constraint so a lane needs no ceiling. That is
    right for an ocean and wrong for a railway: `russia__china` moves
    31.4 Mt/yr of grain and `caspian__china` 34.2 Mt/yr of crude on
    corridors whose real throughput is a fraction of that. M13's scope was
    what these lanes may CARRY; how much is a sourcing job.
  * (M14: the contested backtest and the severity sweep; M15: the console
    control and the rent-vs-fear panel decomposition.)

- Open bugs: none.

- Decisions:
  * **A third transport mode, not a reuse of `pipeline`.** These five lanes
    are priced at sea-freight rates, not the pipeline discount, so calling
    them pipelines would have made the map draw a pipe over a cost basis
    that is not one. `overland` is the honest word for rail, road and pipe
    across a land border, and it is defined by the set the dataset already
    had — `NOT_SEA` in `tools/build_world.py`, the same five lanes M7
    excluded from measurement for the same reason.
  * **The commodity restriction is the fix; the mode is the reason for
    it.** A cost fudge (making the lane dearer until LNG left) was
    available and was rejected: it would have been a number tuned to an
    answer, which is what M8 forbade at chokepoints and M9 at shortages.
  * **LNG is the commodity that cannot make the trip, and that is one
    argument covering all five.** An LNG cargo in this model is a cryogenic
    ship's cargo; the world's overland gas trade is pipeline gas, a
    different product in a different physical state that this model does
    not carry. Crude and grain are argued per lane, because whether rail
    grain exists on a given corridor is a per-corridor fact.
  * **`caspian__turkey` is crude-only, and that cost nothing.** It carried
    no flow either way — the change stops it being available for cargo it
    cannot hold under a *future* shock. A rail corridor exists along
    roughly that ground in reality, but this lane is not it, and inventing
    a grain option would be adding a lane the dataset never claimed.
  * **The kickoff's data-entanglement warning did not materialise.** It
    flagged that if removing this lane's LNG broke the M9.5 reconciliation,
    the thread to pull would be whether Canada's LNG production was
    standing in for pipeline exports. It did not: Canada's 2.2 Mt is a
    sourced figure with a real note, the 109 Mt was never Canadian gas, and
    the whole thing was a routing artefact. The M9/M9.5 dry-gas-vs-LNG trap
    stayed shut.
  * **Both M9.5 invariants survived, and the new trade map is the more
    honest one.** No baseline shortage; nothing saturates (Hormuz busiest
    at 61.7%). US LNG now goes to Europe (67.4) and the Med (23.7), Qatar
    serves China (56.2, up from 17.9), Australia serves Japan and Korea —
    the actual shape of the world LNG business, and it EMERGED from
    deleting a fiction rather than from adding a correction. **Panama
    stayed at 0%**: the US sold into the Atlantic rather than pushing
    through the canal, which is right and was not put there by hand.
  * **The 18.3 Mt of newly idle US LNG is the world's surplus, not a
    shortage.** Production exceeds consumption by 18.3 Mt (+4.8%), so some
    producer is always idle; the margin moved off Qatar and West Africa
    onto the US, which — once it cannot rail cargo to the Pacific — really
    is the producer furthest from the marginal buyer.
  * **This makes M14 a fairer test.** There is now MORE LNG through Hormuz
    than before (Qatar's Asian trade goes through the strait instead of
    being displaced by fictional Canadian cargo), and the contested
    backtest is scored on how much of it stops sailing.
  * **A per-commodity closure is an error when the lane does not carry the
    commodity**, rather than a silent non-event. Banning grain from a crude
    pipeline would change nothing while reading like a sanction that bit;
    the message names what the lane does carry. Same reasoning as
    `scale_capacity` refusing an uncapped sea lane.
  * **`russia_sanctioned.json` keeps its modifications and loses its
    apology.** Its notes claimed the op set had no way to name one cargo,
    which is now false. The file still closes whole lanes — that is what it
    means — and its notes now point at the new file and carry the
    measurement: +9.84% on the world bill for the blunt version against
    +8.52% for crude alone, plus the Sakhalin LNG that in reality never
    stopped. **Japan barred Russian crude in 2022 and deliberately kept
    buying Sakhalin gas; until M13 this model could not say so.**
  * **The map tells the truth using styling it already had.** Overland
    arcs get the existing dashed `.pipe` class (`mode != 'sea'`) and the
    hover text says "overland" instead of "direct" — which is the word that
    let a railway read as a clear sail. No restyling; the deferred visual
    redesign stays deferred.


## 2026-08-25 — M12: The mechanism in the engine — the model can be afraid

- Shipped: **`contest_chokepoint`, the seventh scenario op.** A contested
  strait stays open and charges fear: every (edge, commodity) column whose
  edge transits it pays `war_risk_premium[commodity] × severity` in the
  LP's objective — the same cost vector the M3.5 tie-break reuses, so both
  HiGHS calls see identical economics (probed against scipy 1.18.1 first,
  per the hard rule). The premium schedule is DATA in `world.json`
  (`war_risk` block: rate 3% of hull per transit at severity 1.0, hulls,
  cargos, premiums — crude **10.995/t**, grain **16.1538/t**, LNG
  **104.1667/t**, all with provenance; the loader refuses a dataset
  without it and re-checks the product like M8's capacity identity).
  Severities stack by ADDITION; severity 0 is a bit-exact no-op
  (test-pinned); the baseline is never contested, and the snapshot proves
  it: dataset CHANGED (+10 quantities), solution ZERO differences.
  `cheapest_route()` pays the premium in its hand-walk;
  `Diff.freight_delta` sees it through the flow records; the monotonicity
  verdict now reads "restricts or taxes" (CLI + console); the console
  needed only an action-text line — `/api/shock` takes the op through the
  existing pipe (driven live: bill +98.2% matches the CLI, action chip
  shows the premiums, console errors zero). Worked example:
  `scenarios/hormuz_contested.json`. Census 499 → **509** (87 sourced /
  224 derived / 156 computed / 42 recollection). 15 new tests.
  **Checkpoint met:** the CLI runs a contest scenario from a file and the
  report's "what the scenario did" block shows the premium; the toy-world
  test pins the allocation flip both ways round; 183 passed, 1 skipped;
  `verify.py --restart` PASS; `snapshots/current.json` re-frozen.

- Deferred: nothing new. (M13: the model warts; M14: the contested
  backtest and the severity sweep; M15: the console control and the
  rent-vs-fear panel decomposition.)

- Open bugs: none.

- Decisions (the four the human made 2026-08-25, plus two structural):
  * **Severity 1.0 = 3% of hull value per transit, hull cover only.**
    Midpoint of 2Q26's 1–5%, top of Howden's March 2–3%, bottom of July's
    3–10%. Cargo cover would roughly double it — which is severity 2.0 on
    the dial, so the sensitivity costs nothing to explore.
  * **The contest lives on the chokepoint** (`contested_severity`,
    scenario state, M8's throttle pattern) **and solve() prices it** while
    building the LP. The alternative — per-commodity edge costs — would
    have grown the schema of all 109 edges for one feature.
  * **One model cost unit is read as one US dollar per tonne**, argued
    from measurement: freight is 1.0/t per 1,000 km in-model vs $1.0–1.5
    real — honest to ~50%, inside the rate band's own spread.
  * **The monotonicity claim extends to contests by a second argument** —
    raising a cost coefficient cannot lower a minimisation's optimum —
    and the wording on screen now names both ("restricts or taxes").
  * **Contest severities ADD when stacked** (escalations compound, like
    capacity halvings), which is also what keeps every stacked contest
    cost-monotone against any starting world under `is_restriction()`.
  * **A world with no premium schedule refuses to be contested**, loudly:
    a silent no-op would look exactly like a finding ("fear changes
    nothing") while being a missing number. Toy worlds must set
    `World.war_risk_premium` before they can be afraid.
  * **First measurement, and the mechanism is right on arrival** (fear
    alone, no throttle): total cost +98.2% with ZERO shortage; Hormuz
    transit −45% through a fully open strait; the Saudi East-West bypass
    opens at 249 Mt/yr on price alone; Iraq (no bypass) strands 86.6 Mt;
    Qatari LNG loses only 6% because its buyers are captive and pay the
    104.17/t. The hand-check validates the premium inside the duals:
    China's crude dual 11.17 → 22.17/t against the walk's identical
    number. Full write-up in `DATA_NOTES.md` M12.

## 2026-08-25 — M11: Sourcing pass 3 — the price of a contested strait

- Shipped: the M11 findings memo in `DATA_NOTES.md`, accounting for all
  four hunt targets by name, with **11 new sources actually retrieved and
  read** (two of them PDFs — the 19-page Howden Re Hormuz report and the
  US Grains Council vessel sheet — pulled by WebFetch and extracted with
  pypdf, the M1/M6 pattern). **(a) FOUND:** the war-risk premium is an
  AWRP, % of hull value **per transit** — a full trajectory from calm-2025
  ~0.10–0.125% through 4Q25's 0.5%, pre-war 0.25%, March 2–3%, a ~5% peak
  (Lloyd's CEO, Mar 19), a 2Q26 indicative band of 1–5% (worked example
  2%), to July's 3–10%. **(b) FOUND:** VLCC ~$100M (triangulated across
  three documents), LNG carrier $200–300M avg ~$250M (Howden), Kamsarmax
  bulker $35–45M. **(c) FOUND:** VLCC 1.9–2.2 M bbl ≈ 273 kt (EIA), LNG
  ~72 kt per 170k m³ (Riviera), Panamax grain 60–69 kt (USGC).
  **(d) FOUND, and it bounds M14:** Iran ran a permission-and-vetting
  regime (no premium models a veto); P&I cover vanished for a period then
  reinstated at price; traffic stayed ~95% down THROUGH a ceasefire
  (2Q26); and **~37% of Qatar's LNG capacity was physically offline after
  the Ras Laffan strikes — so the observed −93.2% LNG collapse partly IS
  supply destruction the backtest deliberately does not impose, and M14
  must not chase the full figure.** Implied asymmetry preview at 2%:
  crude ~$7.3/t, grain ~$10.8/t, LNG ~$69/t — the kickoff's
  order-of-magnitude recollection survives sourcing at ~9×. No data
  changed. **Checkpoint met:** memo accounts for (a)–(d) by name; every
  new sources-table entry was retrieved and read this session; suite
  untouched at 168 passed, 1 skipped; `verify.py` PASS.

- Deferred:
  * **Five documents refused automated fetch (403)** — both S&P/Marsh
    articles, Strauss Center, PropertyCasualty360, CNBC's Frontline
    interview — recorded in the memo so the hunt is not repeated.
    Lloyd's List Intelligence's weekly Hormuz transit briefs are a lead
    for extending (d), 3Q26 scope.
  * **Three argued choices deliberately left for M12**, listed at the end
    of the memo: the severity-1.0 rate (band 1–5%, candidate central
    2–3%), hull-only vs hull+cargo premium, and the stylized-cost-unit
    mapping ($/t vs model freight units — the asymmetry is unaffected
    either way, the absolute bite is not).

- Open bugs: none.

- Decisions:
  * **Conflicting pre-war baselines are recorded, not smoothed.** Howden's
    own table says ~0.10–0.125% while its prose (and three other sources)
    say 0.25% — likely calm-2025 vs eve-of-war bases. Both are in the
    trajectory table; M12 argues from the table, not from a tidied number.
  * **Source credibility is labelled in the table itself.** Fairway ETA
    and Martool are commercial reference pages and say so; the 2Q26 rate
    anchor happens to come from the weakest tier, which is exactly the
    kind of thing the label exists to surface.
  * **The (d) evidence reshapes M14's success criterion** — direction plus
    a substantial share of magnitude, never the full −93.2%, because Ras
    Laffan burning is inside that number. Written into the memo as the
    milestone's most consequential finding.
  * **Iran's own per-transit fee (~$2M/vessel, some paid in yuan) is
    recorded as supporting the cost-adder shape** — roughly $7/t on a
    VLCC cargo, the same order as the implied crude insurance premium.

## 2026-08-25 — M10: Re-baseline and re-run the backtest (Phase 2 complete)

- Shipped: the payoff. **The Hormuz 2026 throttle factor is re-derived
  honestly** — `0.1578 = 244.0 Mt/yr ÷ 1,546.1` (observed 2Q26 oil transit
  at the sourced 7.33 bbl/tonne, over the actual three-commodity ceiling) —
  replacing 0.227, which was the transit *ratio* 4.9/21.6 applied to a
  ceiling that is not 21.6 M b/d and so let 351 Mt/yr through when reality
  observed 244. **The backtest re-ran on hardened data and moved toward
  2026 reality**: who-gets-hurt ordering right for the first time (Saudi
  −16.7% held up by the sourced East-West bypass pipeline, Iraq −78.7%,
  Kuwait −87.8%, against observed −26.6/−55.3/−61.8; M3 had Kuwait 0.0%
  and Iran worst), crude through Hormuz −78.6% vs observed −77.3%, LNG
  miss unchanged by design of the world (−31.6% vs −93.2%, fix #6). Full
  table + attribution columns in `DATA_NOTES.md`'s M10 section. **The
  backtest is now a test**: `test_the_2026_backtest_direction_holds` —
  Hormuz binds, Saudi and Iraqi crude sold fall (rough bands), LNG through
  Hormuz falls, ≥100 Mt/yr of Gulf production stranded. `verify_prices()`
  on the baseline and all seven scenarios: **584 prices measured, zero
  kinks, zero disagreements**. All seven scenarios re-ran non-degenerate
  (canonical ties, monotone restrictions). Stale bookkeeping fixed:
  `DATA_NOTES.md`'s census (400 → the measured 499: 82/219/156/42), its
  three M1 caveats, its units table (constants sourced at M9, LNG factor
  ×7.49), and `BUILDLOG.md` Current state.
  **Checkpoint met:** backtest before/after table in `DATA_NOTES.md` and
  readable; the suite now fails if the mechanism breaks; `verify_prices`
  clean; `verify.py` PASS (no `--restart` needed — M10 changed no served
  source, scenario files being read per request by M5's design); the live
  app driven end to end (`/api/scenarios` serves factor 0.1578 and `POST
  /api/shock` on it reproduces the backtest — bill +2,115%, Hormuz 244.0
  Mt/yr at 100% with basis `observed_peak` on the panel, 35 ms); 168
  passed, 1 skipped; Current state tells the truth again. **PHASE 2
  COMPLETE — stopped for the human's confirmation before Phase 3, per the
  spec.**

- Deferred:
  * **Fix #6 (contested-chokepoint rationing) to Phase 3**, per the spec —
    and M10 measured the strongest evidence yet that it is a model question:
    LNG through Hormuz is byte-identical under either throttle factor, so
    no data edit can move it. With the crude rows closing, it is now the
    dominant remaining error in the backtest.
  * **6 pipeline capacities remain `recollection`** (unchanged from M9.5) —
    still the most load-bearing recalled numbers in the dataset, and Saudi's
    bypass pipeline being *sourced* is exactly what made the backtest's
    ordering come out right, which shows what the recalled six could distort.

- Open bugs: none. The kink degeneracy stayed absent through its best
  chance yet — 584 measured prices across eight worlds on fully hardened
  supply and cost numbers.

- Decisions:
  * **The old factor was wrong twice over, and saying so matters more than
    the fix.** 0.227 was honest arithmetic on dishonest units: a ratio of
    observed transits applied to a ceiling that also carries a 1.25 non-oil
    factor and 1.15 headroom. Part of M3's "magnitudes too small" verdict
    was this — the throttle was 44% looser than reality.
  * **The target is oil-only (the spec's formula), and the alternative is
    recorded, run, and immaterial.** Adding observed 2Q26 LNG transit (0.8
    Bcf/d = 6.0 Mt/yr) gives factor 0.1617; every table row is identical to
    one decimal except total cost. Written into the scenario file's notes
    so nobody re-litigates it.
  * **Per-producer splits inside a binding strait are soft, and the M10
    section says why.** Every averted shortage tonne saves the same
    ~1,000/t penalty, so which flag rides the surviving capacity is decided
    by freight differences of a few per mille (plus the canonical
    tie-break) — Iran keeping its full 96.5 Mt export while Iraq loses all
    exports is that arithmetic, not a geopolitical claim. The robust
    outputs are the aggregate stranded volume and the bypass/no-bypass
    distinction; the test asserts those.
  * **The tripwire's LNG assertion has NO floor, on purpose.** Asserting
    the model KEEPS LNG flowing through a contested Hormuz would enshrine
    the fix #6 miss as correct behavior. If fix #6 lands in Phase 3 and
    LNG through Hormuz collapses, `test_the_2026_backtest_direction_holds`
    must keep passing — only the *fall* is asserted.
  * **Bands are loose by design** — the test catches the mechanism dying
    (bypass gone, strait not binding, Gulf unstranded), never a data edit
    moving Saudi from −17% to −12%. That is a diff to read, not a failure.
  * **No re-freeze of `snapshots/current.json`.** M10 changed a scenario
    file, a test, and documentation — zero dataset quantities — and the
    snapshot diff against the M9.5 sign-off confirms zero differences. A
    re-freeze would have rewritten the fixture's metadata to say M10
    changed something when nothing did.

## 2026-08-25 — M9.5: The LNG balance, reconciled

- Shipped: the baseline feeds itself again. **LNG balance −1.1% → +4.8%,
  both shortages closed, total cost 17,049.90 → 12,802.27**, and LNG prices
  are meaningful again (India 1.97/t to Argentina 14.22/t, tracking distance
  from supply, instead of thirteen numbers pinned at ~1,000). Europe's LNG
  demand is now a share of a sourced total; `southeast_asia` LNG counts
  Indonesia and Brunei as well as Malaysia on both sides; west_africa, oman
  and uae are measured. **Both sides of the world LNG balance now reconcile
  to the sourced global total of 56.3 Bcf/d within 0.5%.** New invariant:
  `test_no_shortage_in_the_baseline`. Recollection 47 → **42**, sourced 78 →
  **82**. `verify_prices()` clean.
  **Checkpoint met:** no baseline shortage, no chokepoint saturation,
  `verify.py --restart` PASS, 167 passed 1 skipped.

- Deferred:
  * **6 pipeline capacities remain `recollection`** — Russia–China,
    Russia–Europe, Russia–Ukraine, Canada–US and two Caspian lines. These are
    now the most load-bearing recalled numbers in the dataset: pipeline
    capacity is exactly what decides how much crude escapes a closed strait.
  * **Adding Trinidad, PNG and Mozambique as nodes is NO LONGER NEEDED for
    arithmetic** — M9.5 showed the omitted nodes were never the problem. If
    it happens later it should be for a modelling reason.

- Open bugs: none. The kink degeneracy stayed absent again under
  `verify_prices()`.

- Decisions:
  * **The M9.5 diagnosis was wrong twice, and both corrections matter more
    than the fix.** M9 pointed at the five recalled producers (51 Mt, 14% of
    LNG supply). Measured against EIA IES dry gas exports they were roughly
    RIGHT — west_africa 2.20 vs 2.24, oman 1.40 vs 1.55, uae 0.80 vs 0.78 —
    and sourcing all three moves the world balance by less than 0.2 Bcf/d.
    Hardening the flagged numbers would have hardened the right numbers and
    not fixed the problem.
  * **The actual error was European demand.** `eia_lng_2025` reports European
    LNG imports +29% (3.8 Bcf/d) in 2025, which pins the total at 16.9
    Bcf/d. The dataset carried **20.0** across europe_nw, europe_med and the
    UK — 18% high. M1's own note *mentions* the +29% but never anchored the
    total to it, so three separately-plausible figures summed to something
    the source contradicts. The total is now sourced; the 60/30/10 split
    stays derived. Türkiye excluded, because `eia_lng_2024` says "Europe
    (including Türkiye)" when it means to include it.
  * **`southeast_asia` LNG counted Malaysia alone**, while the node stands
    for the whole region everywhere else in the dataset. Production 3.70 →
    6.40 (adding Indonesia 2.00 and Brunei 0.62).
  * **AND ITS CONSUMPTION WAS WRONG IN THE SAME DIRECTION** — 1.00 → 3.98 —
    so the node's NET position barely moved (+2.70 → +2.42). **Fixing only
    the production side would have manufactured 2.7 Bcf/d of LNG that does
    not exist: M9's error exactly, one edit away from being repeated.** For a
    net exporter only the net reaches the world, since its own demand is met
    across the free domestic arc.
  * **The global identity is now the check, and it is the real product of
    this milestone.** Every tonne of LNG imported was exported, so both sides
    must reconcile to the sourced world total once the countries a 31-node
    model omits are added back. They do, within 0.5% — exports 53.17 + 3.32
    omitted = 56.49, imports 50.73 + 5.87 omitted = 56.60, against 56.3.
    **The pre-M9 balance held at +1.2% only because omitted exporters roughly
    cancelled omitted importers. That was luck, and luck is why one sourced
    correction was enough to tip it.**
  * **EIA IES is a DRY GAS series and stands in for LNG only where pipeline
    trade is small next to LNG.** Used for Japan/Korea/India, Nigeria/Angola,
    Indonesia/Brunei/Malaysia, Oman/UAE. **Refused** for China (17.3 Bcf/d of
    imports vs ~10 of LNG), Norway (12.19 of exports, nearly all piped) and
    Algeria (4.73, Medgaz and Transmed). Norway and north_africa therefore
    keep `recollection` **by measurement rather than by neglect**, and their
    notes now carry the measurement that disqualified the series.
  * **southeast_asia consumption is taken GROSS on purpose.** Some of the
    3.98 is Myanmar pipeline gas into Thailand and some is intra-regional
    piping to Singapore, so it slightly overstates LNG demand — the
    conservative direction, needing no split this project cannot source, and
    it is what makes the reconciliation tie out.
  * **New invariant: `test_no_shortage_in_the_baseline`.** Shortage is a
    deliberate output of this model, but it belongs to *shocked* worlds. M9
    put the undisturbed baseline into deficit, every LNG price became
    fiction, **and nothing failed** — the suite went green. That is the gap
    this closes. Its failure message says to reconcile the dataset, never to
    raise a figure until the shortage disappears.

## 2026-08-25 — M9: The residual figures

- Shipped: all three M9 targets. **The two conversion constants are sourced**
  — crude confirmed at 7.33 bbl/tonne (`jodi_conversion`, value unchanged,
  label only), LNG moved 48.0 → **48.7** Bcf per million tonnes
  (`doe_rglng_uprate`). **Crude-only production for the UAE, Canada and
  Brazil** replaces the 2023 total-liquids placeholders, so **the loader now
  runs warning-free** and the `:total_liquids` tier is empty.
  **LNG imports** for Japan, South Korea and India are sourced; China is
  derived from `eia_lng_2025`. `test_total_liquids_mismatch_is_warned_not_hidden`
  flipped to `test_total_liquids_mismatch_is_retired`, and it also injects a
  synthetic tag to prove the detector still bites. Recollection 53 → **47**,
  sourced 73 → **78**. `shock.verify_prices()` clean.
  **Checkpoint met with one caveat, logged below:** loader warning-free ✓,
  census down ✓, suite passes ✓ — but the baseline now carries an LNG
  shortage.

- Deferred:
  * **M9.5 — THE LNG SUPPLY SIDE. The human chose this explicitly
    (2026-08-25) over three alternatives.** M9 sourced LNG *demand* and left
    *supply* on recollection, which broke a global identity. World LNG is now
    377 Mt supply against 381 Mt demand, so the undisturbed baseline carries
    a 4.1 Mt shortage (turkey 3.36, argentina 0.75) and **every LNG price
    sits at ~1,000/t, the shortage penalty, carrying no information about
    relative scarcity.** Crude and grain are unaffected and strictly better.
    What M9.5 has to weigh, all measured rather than guessed:
      - model LNG supply is **11% below** the sourced global total (377 vs
        422 Mt, `eia_lng_2025` 56.3 Bcf/d);
      - **14% of supply (51 Mt) is still `recollection`** — west_africa 16.5,
        north_africa 13.5, oman 10.5, uae 6.0, norway 4.5;
      - the node set omits LNG **exporters** (Trinidad, PNG, Mozambique, Peru
        ≈ 25 Mt) *and* **importers** (Taiwan ≈ 21 Mt, Thailand, Pakistan,
        Bangladesh). Adding exporter nodes is a graph change, not an input
        change, so it needs a kickoff amendment rather than a Phase 2 commit.
    **Until M9.5 lands, treat every LNG price in this dataset as unusable.**
  * **Six pipeline capacities remain `recollection`** and are load-bearing:
    Russia–China, Russia–Europe, Russia–Ukraine, Canada–US and two Caspian
    lines. Pipeline capacity is what decides how much crude escapes a closed
    strait, so these matter in exactly the scenarios this project runs.

- Open bugs: none new. The **kink degeneracy got its first real chance** —
  M9 is the milestone that changed supply numbers, and LNG supply is now
  exactly exhausted — and `verify_prices()` came back clean anyway. Still
  inherent, still unobserved on real data.

- Decisions:
  * **M6's blocked route was opened with a real browser.** EIA's
    International Energy Statistics is JavaScript-driven, which is why M6's
    plain fetch failed. The page loads from its own unauthenticated JSON API
    (`/international/api/series_data/data`), and the product/activity codes
    were read from the API's own dictionaries rather than recalled: product
    **57** = crude oil including lease condensate, **26** = dry natural gas,
    activity **1** = production, **3** = imports.
  * **The new series was validated before use, and the validation found
    something.** US 2025 crude reads 13,586 kb/d against STEO 3d's 13.59 —
    an exact match — while Saudi (+0.23), Iraq (+0.06) and especially Russia
    (+0.77) do not. The pattern fits STEO reporting OPEC+ countries on the
    quota basis (crude excluding condensate) while IES includes lease
    condensate. **Inference from the pattern, not a claim either document
    makes**, and recorded as such. Residual effect: exactly one node (the
    UAE) now sits on a marginally broader crude measure than its OPEC
    neighbours — far smaller than the crude-vs-total-liquids gap it replaced.
  * **48.7 not 51.75, and that is a measure decision.** `doe_rglng_uprate`
    states both: 48.7 Bcf per million tonnes "of natural gas" (applied to
    LNG) and 51.75 "of dry natural gas" (DOE's standard). A tonne of LNG
    carries heavier hydrocarbons than a tonne of dry gas, so it regasifies to
    less volume. Every LNG figure here comes from EIA reporting LNG *trade*,
    so 48.7 matches. **The document is itself an application asking DOE to
    apply 51.75 to LNG** — a request, not settled practice; adopting it would
    move every LNG figure by +6.3%. Written down so nobody "corrects" it.
  * **China was deliberately EXCLUDED from the sourced LNG series**, and the
    data says why rather than the reasoning asserting it: China's 2024 dry
    gas imports were 17.3 Bcf/d against LNG near 10 — the balance is Central
    Asian and Russian pipeline gas. EIA IES publishes *dry natural gas*
    imports, so the series is only usable where a country has no import
    pipeline. Japan, South Korea and India qualify; China does not, and using
    it would have nearly doubled Chinese LNG demand.
  * **The LNG balance was diagnosed by reconstruction, not guesswork.**
    Rebuilding the pre-M9 world from the new one reproduces M1's documented
    +1.2% exactly, which pins the cause: the conversion change scales both
    sides equally and cannot move the balance, so the entire swing is the
    +8.6 Mt/yr the corrected Japan and Korea figures added to demand, against
    a pre-existing surplus of only 4.6 Mt.
  * **The pre-M9 LNG balance was luck, and that is the lesson worth keeping.**
    Global LNG trade is an identity — every tonne imported was exported — but
    a 31-node model omits countries on both sides, and here the omissions
    roughly cancelled. Sourcing three importers upward was enough to tip it.
    A balance that holds by cancellation is not a balance.
  * **The gap was NOT closed by inflating the five recalled producers.**
    Tuning numbers until a shortage disappears is the same move M8 forbade at
    chokepoints, and the rule does not stop at chokepoints. Reported and
    deferred instead.
  * **The flipped test keeps its teeth.** Asserting only that a warning is
    absent would pass just as happily if someone deleted the check, so
    `test_total_liquids_mismatch_is_retired` also injects a synthetic
    `:total_liquids` tag and requires the warning to come back.

## 2026-08-25 — M8: Chokepoint ceilings

- Shipped: a chokepoint ceiling is no longer one number. It is
  `capacity_real x modelled_share` with a `capacity_basis` naming what kind
  of ceiling it is (`authority` / `study` / `observed_peak`), carried through
  `tools/build_world.py`, the loader's schema, the view model and the panel.
  Panama gets the canal authority's own maximum-sustainable capacity; Malacca
  a study figure; Suez the SCA's record-year CARGO tonnage; Hormuz, Bab
  el-Mandeb and the Bosphorus keep M1's derived number, relabelled rather
  than upgraded. Every `modelled_share` is argued per chokepoint in
  `DATA_NOTES.md`. Two invariants armed, plus two more written alongside
  them: an allowed `capacity_basis` that reaches the view model, the
  product identity `capacity == capacity_real x modelled_share`, every share
  carrying its reasoning, and **no chokepoint saturating in the baseline** —
  the §2 tripwire, now a test rather than something waiting to be noticed.
  **Checkpoint met:** clicking each of the six chokepoints shows its
  capacity, names the kind of ceiling, and shows the share it was multiplied
  by (verified in the live DOM, all six, console clean); nothing saturates in
  the baseline; `python verify.py --restart` PASS; 166 passed, 1 skipped.

- Deferred:
  * **Navigational-capacity studies for Hormuz, Bab el-Mandeb and the
    Bosphorus.** M6 hunted and found none, so the project's weakest number
    stays weak at its three most geopolitically loaded passages. It is now
    *labelled* weak on screen instead of hidden behind a blanket caveat.
    Still fix #1 in `DATA_NOTES.md`.
  * **Panama's `modelled_share` is the least anchored of the six** — no
    ship-type or commodity split was found for it, unlike Suez. Recorded in
    the M8 section rather than smoothed over.

- Open bugs: none. (The kink degeneracy remains inherent and unobserved; M8
  changed no supply or cost numbers, so it got no new chance to appear —
  M9 and M10 are where that gets tested.)

- Decisions:
  * **`capacity_basis` and `src` are different claims, and both are kept.**
    `src` says how a number was MADE; `capacity_basis` says what it IS.
    Panama's `capacity_real` is `derived` (arithmetic across three documents)
    on an `authority` basis (the ceiling that arithmetic converts is the
    ACP's own statement). Conflating them would have been the easy mistake.
  * **The three unsourced straits get `modelled_share = 1.0`, and that is a
    statement about the shape of the number, not about the water.** For them
    `capacity_real` is already a three-commodity ceiling (peak oil × non-oil
    factor × headroom), so the share's job was done inside it. The
    alternative — inventing an all-cargo figure so the share could be < 1 —
    would have manufactured provenance to make six rows look uniform.
  * **Suez's ceiling is the 2023 CARGO tonnage, not net tonnage and not
    2025.** Net tonnage is a ship's earning VOLUME (1,568,257 vs 1,322,733
    for 2023) and using it as a mass would have been this project's fourth
    measure trap. 2025 is a Red Sea crisis year — cargo fell to 464 Mt — and
    a crisis year as a *ceiling* would bake the collapse into the baseline.
  * **Suez stays `observed_peak` rather than taking the textbook capacity.**
    `pemp_passages`' ~100 transits/day is a real capacity claim, but it would
    have needed a tonnes-per-transit assumption; the SCA's cargo tonnage
    arrives already in the model's units. Kept as a cross-check instead: the
    chosen ceiling is ~72% of the textbook maximum, i.e. conservative.
  * **`pemp_passages`' global-trade shares (Malacca 30% / Suez 15% / Panama
    5%) are read as TONNAGE**, which the source does not state. That reading
    is what makes Malacca and Panama expressible in Mt/yr, and it survives
    its own sanity check (~34.5 and ~34.8 kt per transit against Suez's
    measured 50.0). Logged as an assumption in `DATA_NOTES.md`.
  * **Every ceiling that moved got TIGHTER** — Suez 540.6 → 337.3, Malacca
    1,924.9 → 1,058.2, Panama 320.7 → 103.5. That is the right direction for
    a project about saturation. Suez's share was deliberately left where the
    arithmetic put it (0.255) rather than nudged up for the known
    net-vs-cargo tonnage bias, because erring toward "this could bind" is the
    safe error here.
  * **M8 changed no solution anywhere, and this was verified rather than
    argued.** A ceiling only changes the answer if it binds, and none of
    these did. All seven shipped scenarios were re-solved against both the
    old and the new ceilings: bit-identical total cost, zero flows differing.
    Hormuz is the only chokepoint that saturates in any scenario and its
    ceiling did not move, so **the 2026 backtest is untouched by M8**.
  * **What the restructure actually bought is an honest reading of remaining
    room.** Baseline Suez 36.3% → 58.2%, Malacca 27.2% → 49.4%; with Suez
    closed, Malacca reads 66.9% where the old ceiling would have shown 36.8%.
    Malacca was effectively invisible as a constraint before this milestone.
  * **The loader's product check found rounding on its first run, and the
    tolerance is 1e-3 Mt/yr** — a thousand tonnes a year against ceilings of
    hundreds of millions. That is room for the dataset's own 4-decimal
    rounding, not slack for a wrong number.
  * **`Chokepoint`'s new fields default, and the default basis is the WEAKEST
    tier.** Hand-built worlds in tests state one ceiling; `__post_init__`
    makes it its own `capacity_real` so the product identity holds by
    construction. Defaulting to `observed_peak` means a toy chokepoint can
    never accidentally claim authority backing. `load()` still requires all
    three fields of a real dataset and refuses a file without them.
  * **`apply()` carries the two halves through untouched while `capacity`
    is throttled.** A blockade does not change how wide a strait is or what
    cargo mix uses it — it changes how much of the ceiling is usable. So the
    product identity deliberately breaks under a scenario, the loader's check
    runs on the DATASET rather than on a shocked world, and the panel says
    "ceiling before this scenario" when the two disagree.

## 2026-08-25 — M7: Measured distances

- Shipped: `PORTS`/`LANE_PORTS`/`NOT_SEA` and `sea_distance_km()` in
  `tools/build_world.py`, a regenerated `data/world.json` with **96 of 101
  sea lanes measured by searoute 1.6.0**, each node's representative port
  stored as data, two new invariants in `tests/test_invariants.py`, a second
  snapshot fixture (`snapshots/current.json`), and the M7 section of
  `DATA_NOTES.md` with the 22-pair spot-check table.
  **Checkpoint met:** `python -m engine sources` shows recollection **149 →
  53**; the spot-check table is in `DATA_NOTES.md`; the snapshot diff shows a
  world that still looks like the real one (nothing saturates, no new
  shortages); tests **162 passed, 1 skipped**; `verify.py --restart` PASS.
  Total system cost 12,185.04 → **12,773.88 (+4.83%)**.

- Deferred:
  * **`canada__united_states` is now a distortion.** It keeps its 1,500 km
    estimate because it is overland, while every sea lane around it grew, so
    it became relatively cheaper and LNG on it rose 21.3 → 111.0 Mt. A
    1,500 km rail lane moving 111 Mt of LNG a year is not physical. Root
    cause is older than M7 — M1 gave that overland edge `mode: sea` and all
    three commodities — but M7 made it more attractive. Not patched here;
    it is a modelling question, not a distance one.
  * **Some overland trade is modelled as shipping.** Two of the five lanes
    excluded from measurement are described as overland *by M1's own notes*
    while carrying `mode: sea`. Same class of issue as above.

- Open bugs: none. (The kink degeneracy remains inherent and still occurs
  zero times on the real dataset.)

- **Scope note — three chokepoint assignments were corrected, which is a
  topology change, not a distance change.** searoute reports which passages
  a route traverses, so the hand-assigned lists could be checked against
  measurement for the first time: **93 of 96 agreed exactly**. The three
  that did not were all dataset errors and all three are fixed:
  * `russia__india` **gained bosphorus** — Novorossiysk is in the Black Sea,
    so the lane must transit the Bosphorus before Suez. M1 missed it.
  * `russia__north_africa` **lost suez** — Novorossiysk → Alexandria is
    Black Sea to Mediterranean; Suez leads the other way, to the Red Sea.
  * `australia__india` **lost malacca** — Dampier → Sikka crosses the open
    Indian Ocean. This one mattered: it overstated Malacca's utilization and
    would have wrongly stranded the lane in a Malacca closure.
  Leaving them would have shipped a dataset whose distances and chokepoint
  lists contradicted each other, which is worse than either alone.

- Decisions:
  * **CANALS ARE A CHOICE; STRAITS ARE GEOGRAPHY — the rule that saved the
    Cape routes.** Left to itself the router sent the Cape lanes through
    Suez, because Suez is shorter. That would have collapsed them onto the
    canal routes and **deleted the Cape alternative from the model** — the
    worst thing this milestone could have done. So a lane is computed with
    any canal its chokepoint list omits *restricted*; straits never are,
    because you cannot leave the Gulf without passing Hormuz.
  * **This exposed a real Phase 1 error: the Cape lanes were priced at
    roughly their Suez distance.** `saudi_arabia__europe_nw` was 11,500 km;
    measured round the Cape it is 20,954, while via Suez it is ~12,065. The
    Cape was about 75% too cheap, so **every Suez result before M7
    understated the damage.**
  * **Ports are chosen by hand, positioned by the tool.** Which port
    represents a region is judgement and is documented; the coordinates come
    from searoute's 3,955-port database and are tagged
    `computed:searoute@1.6.0`, not recalled. Stored on the node as `port`.
    `xy` remains schematic map position and must not be confused with it.
  * **UAE is Das Island and Qatar is Ras Laffan — both INSIDE the Gulf.**
    Fujairah is the obvious pick for the UAE and would have routed Emirati
    crude *around* Hormuz, quietly deleting the project's central story.
    Oman is Sohar, outside Hormuz, which is why the bypass pipelines end
    there. Do not "tidy" these.
  * **Three countries get per-lane ports** because they have more than one
    coast: Russia (Novorossiysk / Primorsk for the Baltic lane / Nakhodka
    for the Pacific lane) and Canada (Vancouver / Halifax for the Atlantic).
    The dataset's own edge notes decide which.
  * **Five "sea" lanes keep their estimates and stay `recollection`** — the
    three landlocked Caspian lanes plus the two M1 itself calls overland.
    The M7 invariant excludes them **by name**, with the written reason in
    `DATA_NOTES.md`, rather than by a blanket exemption.
  * **`searoute` is a build-time tool, not a runtime dependency** — out of
    `requirements.txt`, exactly like `pypdf`. `engine/` never imports it.
  * **The probe earned its keep on the first call.** The property holding
    traversed passages is `traversed_passages`, not `passages`; guessing the
    latter returns `None` silently rather than raising. Verified against the
    installed version before any code was written against it.
  * **`solver.EPS` raised 1e-9 → 1e-6, by the human's decision.** M7's
    distances made the LP return a `uae__india` crude flow of 5.97e-08 Mt —
    60 kg a year — which reached `solution.flows` and drew a map arc whose
    volume rounded to 0.0. This is a REPORTING threshold, not the LP:
    re-solving after the change moved total cost by 0.0000 and no price or
    production at all; it only dropped that one residue flow. 1e-6 Mt is one
    tonne, still 100x finer than the 4-decimal precision the dataset stores.
    Raised only after asking, because it is M2's code.
  * **A second snapshot fixture, `snapshots/current.json`.** M6 shipped one
    fixture doing two jobs, so its regression test was guaranteed to fail
    the moment M7 legitimately changed data. Now `phase1_baseline.json` is
    never rewritten and answers "what has the whole phase done", while
    `current.json` is re-frozen each milestone and answers "has anything
    moved since sign-off".
  * **The M3.5 price test now asserts the relationship first.** It pinned
    dual 1003.50 / bound −3.50, both of which are freight and legitimately
    moved with the distances (now 1001.3055 / −1.3055). The claim M3.5
    actually proved — that the two sum to exactly `SHORTAGE_PENALTY` at a
    cut-off node — is asserted first and holds unchanged; the split is still
    pinned, but labelled as data-dependent.

- **M2's short-hop relaying deferral is settled, and it settled itself.**
  M2 logged that `southeast_asia → china` and `japan → south_korea` carried
  crude the destination could import directly, and predicted measured
  distances would decide it. They did: `southeast_asia__china` crude went
  **278.5 Mt → 0** and `saudi_arabia__southeast_asia` **275.1 → 0**,
  replaced by `saudi_arabia__china` 0 → 128.7 and `uae__china` 0 → 161.8.
  With real distances the relay stopped being cheaper than sailing direct.

- **Spot-check honesty.** NGA Pub. 151 itself could not be obtained (403 to
  automated fetch, both official and mirror), so the 22 comparison pairs come
  from a **third-party transcription** read on 2026-08-25, used only to check
  searoute — no figure from it enters `world.json`. This is the M6 memo's
  documented fallback, and it is not a Pub. 151 check in the strict sense.
  Result: median 4.4% out, max 8.9%, mean bias **+4.4%**, 7 of 22 over 5%.
  The bias is systematic (a discrete maritime graph walks slightly longer
  than an optimal track) and largely harmless to an LP that compares routes
  against each other — a near-uniform scaling changes no routing decision.
  For contrast, the error it replaced on the Cape lanes was ~75%.

## 2026-08-24 — M6: Sourcing pass 2, and freeze the baseline

- Shipped: `tools/snapshot.py` (freeze a solved world, diff any two freezes),
  `snapshots/phase1_baseline.json` (the Phase 1 world frozen before any
  number moves — total cost 12,185.0430, 78 flows, 93 prices, 427
  quantities, world sha 9478568136c0), `tests/test_snapshot.py` (19 cases),
  and the **M6 findings memo** appended to `DATA_NOTES.md` with six new
  sources. **Checkpoint met:** `python tools/snapshot.py` writes the fixture
  and re-running against the unchanged world reports **ZERO differences**;
  the memo accounts for all six hunt targets by name; every new sources-table
  entry names a document actually retrieved and read; the suite is untouched
  at **159 passed, 1 skipped** (up from 140 — all 19 new are the snapshot
  tool's). `verify.py` PASS. No data changed: the census is still
  72 sourced / 206 derived / 149 recollection.

- Deferred:
  * **Fix #4 (LNG imports by country) and fix #5 (UAE/Canada/Brazil
    crude-only) stay open.** Both sources were identified but neither was
    obtained — see the memo. They were M9's inputs, so **M9 shrinks to the
    conversion constants** unless someone retrieves them first.
  * **Hormuz, Bab-el-Mandeb and Bosphorus keep derived ceilings.** No
    navigational-capacity study was found for any of the three. M8 relabels
    them `observed_peak` rather than upgrading them.

- Open bugs: none new. (The kink degeneracy is unchanged and still
  occurs zero times on the real dataset.)

- Decisions:
  * **Snapshots live at repo root, not `data/`.** `verify.py` globs
    `data/**/*.json` because the dataset is input the server loads at
    startup; a snapshot is an OUTPUT the app never reads, so filing it there
    would mark the server stale on every freeze and cost a restart for
    nothing. Same reasoning M0 used to keep `scenarios/` out of that list.
  * **Snapshot tolerance is 1e-9, and both sides of the line are tested.**
    M3.5's canonical second solve drifts 1e-12 to 1e-10; reporting that as
    change would bury real signal. 1e-11 is silence, 1e-8 is a difference.
  * **Indeterminate prices are excluded from diffs and counted out loud** —
    20 of the 93. A dual at a node with no demand is an arbitrary point in a
    range, so a "change" in one is meaningless.
  * **The census is reported but does not count as a solution change.**
    Relabelling provenance is what Phase 2 *does*; if it counted, every
    milestone would read as a regression.
  * **The instrument was checked in both directions before being trusted.**
    Halving Ukraine's grain moves the north_africa lane by exactly the 28.6
    Mt lost, Brazil and Russia backfill, every grain price rises 0.20/t, the
    Bosphorus empties as Suez picks up, and cost rises. Encoded as a test
    beside its opposite.
  * **`cryptography` added to the venv as a BUILD-TIME tool**, not to
    `requirements.txt` — pypdf needs it for AES-encrypted PDFs, and every
    source this pass retrieved was one. Same status M1 gave pypdf.

- **The measure trap, caught a third time.** Suez Canal "net tonnage" is
  SCNT, a volumetric measure of a ship's earning capacity — NOT tonnes of
  cargo. The SCA publishes both, as separate tables, and they differ:
  2025 was 522.1 M net tons but 464.4 Mt of cargo. Building a ceiling from
  the headline "522 million tons" would have used a volume as a mass, on
  top of M1's crude-vs-total-liquids trap. **Only the cargo column is in
  this model's units.**

- **And the year matters as much as the measure.** Suez cargo was 1,322.7 Mt
  in 2023 and 464.4 Mt in 2025 — the Red Sea disruption. Using a 2025 figure
  as *capacity* would bake that collapse into the baseline, exactly the
  mistake M1 avoided by picking 2025 over 2026 for production. **M8 must use
  the 2023 column.**

- **The review's M8 finding is now confirmed with a real number.** The
  current derived Suez ceiling is 540.58 Mt/yr; actual 2023 cargo was
  1,322.7 Mt — about 2.4x. Swapping one for the other unmodified would have
  meant Suez could never saturate again.

- **`modelled_share` has a sourced starting point.** The SCA's ship-type
  breakdown gives tankers 26.6% + LNG 5.9% + bulk carriers 18.8% =
  **51.2%** of 2023 net tonnage for the three types this model carries.
  That is an UPPER bound, not the answer — tankers carry refined products
  too, bulk carriers carry ore and coal — and M8 must argue it down and
  write the reasoning. Sanity check: 1,322.7 x 0.512 = ~677 Mt/yr against
  today's 540.58, so the restructure is a correction, not an explosion.

- **Panama gave the only true authority capacity figure of the pass**, in
  the ACP's own words: normal capacity 34-36 vessels/day (Panamax) and
  9-11 (Neopanamax), "maximum sustainable capacity ... approximately 36-38
  vessels per day". That is `capacity_basis: authority`. Suez, by contrast,
  publishes what passed, not what could — so it is `observed_peak` on a
  sourced number.

- **Both conversion constants found, both with a nuance that could move
  numbers silently.** Crude: JODI's standard 7.33 barrels/tonne, with a real
  ±2% grade spread (Brent 7.52, Dubai 7.20 — Gulf crude sits nearer Dubai).
  LNG: the DOE filing states 48.7 Bcf per million tonnes of LNG *and* DOE's
  current standard of 51.75 Bcf per million tonnes of *dry natural gas*, and
  the document is an application to switch between them. They measure
  different things and are not interchangeable; picking wrong moves every
  LNG figure by 6%. **M9 must record which it used and why.**

- **M7's spot-check standard is not in hand.** NGA Pub. 151 is the right
  reference, but the official download and its mirror both return 403 to an
  automated fetch, so it was not read. A third-party JSON transcription
  exists with no licence and unapplied corrections — a convenience, not a
  source. **M7 needs a decision before it starts:** obtain Pub. 151 some
  other way, or spot-check against a handful of independently published
  distances and stop calling it a Pub. 151 check.

- **Nothing from a search summary was recorded as sourced.** A MIMA study on
  Malacca's carrying capacity and the IGU's country LNG import volumes both
  appeared in search results and are deliberately absent from the sources
  table, because a summary is not a consulted document. They are named in
  the memo as leads, not citations.

## 2026-08-24 — M5: The shock console (Phase 1 complete)

- Shipped: the console bar on the map page (chokepoint toggles, a
  production/demand scaling form, an active-shocks chip list, scenario
  load/stack/save), `POST /api/shock` and the `/api/scenarios` endpoints in
  `app.py`, `mapview.shock_view_model()` (delta arcs, before/after panel
  enrichment, the impact report as data), `templates/_layers.html` (the SVG
  layers as Jinja macros, shared by the initial page and every re-render),
  and 11 new test cases. **Checkpoint met, driven in the live browser:**
  one click closes Hormuz — re-solved in 28 ms, the bill jumps +3,802%,
  467 Mt/yr goes short, the badge crosses out, and the report ranks the
  damage; "changes only" swaps to 67 delta arcs (green grew, red died);
  stacking Ukraine's halved harvest on top updates everything; India's
  panel reads crude 2.60 → 995.00/t; clear-all restores the baseline
  bit-for-bit. Load/stack/save of scenario files all work, and a saved file
  is valid input for the M3 CLI. Tests: **140 passed, 1 skipped**;
  `verify.py` PASS.

- Deferred: nothing new. (Per-commodity edge closure and the chokepoint
  rationing question remain from M3, unchanged.)

- Open bugs: none known.

- Decisions:
  * **The console re-solves from the baseline every time**, sending the full
    modification list to `POST /api/shock`. Stacking is list concatenation —
    exactly the M3 CLI's semantics — so the browser and the CLI can never
    disagree about what a stack means.
  * **Every apply returns freshly server-rendered SVG layers**, produced by
    the same `_layers.html` macros the initial page used (called directly
    via Jinja's template-module API). The JS swaps whole layers and computes
    nothing, so "the map is server-generated SVG" stays true in every state
    of the app, not just at first paint.
  * **The "changes only" view draws the Diff, not the world:** one arc per
    changed lane/commodity, width from |delta|, green for grew/opened, red
    for shrank/closed, purple for reversed — routed through the same
    chokepoint waypoints as normal arcs, so a reroute around the Cape is
    visibly a reroute around the Cape.
  * **Shocked arc widths share one scale with the baseline** (vmax across
    both solves), so an arc's width only changes if its volume did.
  * **The report shows the monotonicity verdict on screen** whenever the
    scenario is a pure restriction, and the who-got-hurt table carries the
    M3 caveat (marginal × demand does not sum to the bill) verbatim.
  * **Saving validates first**: a scenario is run through `plan()` before
    the file is written, so `scenarios/` can never accumulate a file the
    engine would refuse. Overwriting an existing file needs an explicit
    flag; filenames are restricted to a plain stem so a request cannot
    reach outside `scenarios/`.
  * **A closed chokepoint's panel shows the reopen saving** — the dual on
    its now-zero capacity — labelled as the same arithmetic as a congestion
    rent.

## 2026-08-24 — M4: The map

- Shipped: `app.py` (Flask, port 5087 — the only file on the Flask side of
  the boundary), `mapview.py` (Flask-free: World + Solution in, drawing
  geometry out), `templates/map.html` (the SVG is rendered server-side by
  Jinja), `static/style.css` + `static/map.js` (hover tooltips, commodity
  filters, click-through panels — formats only, computes nothing), and
  `tests/test_app.py` (15 cases). **Checkpoint met:** the world's plumbing
  at a glance — 78 flow arcs routed *through* their chokepoints, width
  scaling with volume, color by commodity, pipelines dashed; chokepoint
  badges are utilization rings (Hormuz 59.2%, matching the M2 report);
  clicking a region opens its balance sheet (production used vs capacity,
  consumption, shortage, imports/exports by route, price proxy shown with
  both of its duals); clicking a chokepoint itemises what squeezes through,
  its congestion rent, and the derived-capacity caveat. Tests: **129
  passed, 1 skipped** — every one of M0's 16 invariants is now armed,
  including the offline-map check. `verify.py` PASS, now also smoke-testing
  `/api/solution` and `/api/map`.

- Deferred: nothing new. The map is baseline-only by design; shocks arrive
  on it at M5.

- Open bugs: none known.

- Decisions:
  * **Arc width grows with the square root of volume, not linearly.** The
    kickoff says "proportional", but volumes span 0.1–184 Mt/yr and linear
    widths make nine-tenths of the plumbing invisible. The legend on the
    page says so out loud.
  * **Display-only nudges for the Persian Gulf cluster.** Seven nodes plus
    the Hormuz badge sit inside ~6 map units and were unreadable at true
    positions. `mapview.DISPLAY_NUDGE` shifts them slightly — applied to
    node dots and arc endpoints ALIKE (a test pins this), so lanes still
    land exactly on their ports. The dataset's `xy` is untouched.
  * **Short labels on the map, full names everywhere else.** "West Africa
    (Nigeria, Angola, Gabon)" is a panel name, not a map label.
  * **Every number the panel shows is computed in `mapview.py`**, where a
    test can read it; the JS only formats. Panel prices carry `determinate`,
    `dual` and `shortage_bound_dual`, so the screen never prints an
    indeterminate dual and any price can be taken apart (tests pin both).
  * **`mapview.py` lives at repo root, not in `engine/`.** It is
    presentation (geometry, labels, nudges), so it does not belong in the
    model — but it imports no Flask, so it stays testable headless. Added
    to `SERVED_SOURCES` in verify.py so editing it makes a live server
    count as stale.
  * **An idle chokepoint explains itself.** Panama at 0% carries a note
    that its real traffic is cargo this model does not carry (the M2
    deferral, now on screen where it was needed).
  * **Trap for the next person: CSS beats SVG presentation attributes.**
    `text-anchor="end"` on the element silently lost to `text-anchor:
    middle` in the stylesheet; per-label anchors had to move to inline
    styles. Found by measuring, not by looking.
  * **Label layout was verified by measuring the rendered DOM** (bounding
    boxes of every label, dot and ring, checked for pairwise overlap in the
    live browser): 14 collisions at first render, 0 after the nudges. The
    screenshot path was unavailable, and the measurement turned out to be
    the better instrument anyway.

## 2026-08-24 — M3.5: Both of M3's open bugs, fixed

- Shipped: two corrections in `engine/solver.py`, `shock.verify_prices()`
  and its `--verify-prices` CLI flag, and the regression tests for both.
  Tests: **112 passed, 2 skipped** (up from 107/2). `verify.py` PASS.
  Baseline optimum unchanged at 12,185.0430 and Suez-closed unchanged at
  12,836.2990 — neither fix moves an answer, which is the point.

- **Bug 1 — a price is the sum of TWO duals.** Demand appears twice in the
  LP: the IN row's right-hand side, and the upper bound on that node's
  shortage variable (you cannot fail to deliver more than was wanted). M2
  read only the first. The second is zero unless the shortage sits at that
  bound — the region receives nothing — and then the two sum to exactly
  SHORTAGE_PENALTY. south_africa with Hormuz shut: IN-row dual 1,003.50,
  bound dual −3.50, true marginal cost 1,000.00 exactly. Both terms are the
  solver's own output, so kickoff §2's "prices are the duals, never an
  invented calculation" is unbroken — the calculation was just unfinished.
  Price records now carry `dual` and `shortage_bound_dual`.

- **Bug 2 — ties are now broken canonically.** Solve twice: the first finds
  the cheapest cost, the second re-solves with that cost as a hard ceiling
  and a fixed weighted-sum objective, so the same plan is chosen among
  equally cheap ones every time. The null-shock probe — close every lane
  that carries nothing — went from **73.7 Mt of spurious movement to
  7.8e-11 Mt**. The Suez reroute list dropped from 32 lanes / 784.8 Mt to
  28 lanes / 690.2 Mt, and what is left is explainable (Caspian crude
  switches from China to the Mediterranean because the closure repriced it).

- Open bugs:
  * **A dual is a genuine KINK where supply is exactly exhausted with zero
    shortage** — one more tonne costs the penalty, one fewer saves only the
    freight, so the price is a range rather than a number and the solver
    returns an arbitrary end. INHERENT, not a coding error. Measured across
    the baseline and all seven scenarios: **zero occurrences**, because the
    world has surplus production; reproduced only in a hand-built toy world,
    where a test pins it. `verify_prices()` detects it if it ever arises.

- Decisions:
  * **The tie-break weights are SQUARES of the column index.** Plain index
    weights do not work: swapping an outer pair of columns a < d for an
    inner pair b < c leaves the sum unchanged whenever a + d == b + c, and
    that still left 2 of 52 probes shuffling 57.8 Mt on the australia/canada
    LNG quartet. Squares need a + d == b + c AND a² + d² == b² + c² at once,
    which forces {a,d} == {b,c}. Seeded-random weights also worked; squares
    won for being deterministic with no dependency on a RNG's version.
  * **The cost ceiling is the first plan's own computed cost**, not
    `res.fun`, so the first plan is feasible for the second solve by
    construction and the second can never return anything dearer. With a
    tolerance instead, the second solve spent the whole slack (1.3e-5) and
    could have false-fired the monotonicity tripwire.
  * **`total_cost` and the duals still come from the FIRST solve.** For a
    given LP any optimal primal pairs correctly with any optimal dual, so
    the canonical plan and the first solve's duals are consistent — and
    nothing about the reported cost changes.
  * **A failed tie-break degrades rather than raises**, returning the first
    plan with `tie_broken=False`, so a solve never dies over a cosmetic
    stage. But a plan costing more than the optimum DOES raise: that would
    look canonical while being wrong.
  * **The invariants test now checks the SUM of the two duals**, not the
    first term. Checking only the first would keep passing on the baseline
    while missing every cut-off region — which is exactly how M2 shipped it.

## 2026-08-24 — M3: Shocks and deltas, headless

- Shipped: `engine/shock.py` (scenario format, `plan`, `apply`, `diff`,
  `cheapest_route`, the CLI), seven scenario files in `scenarios/`, and
  `tests/test_shock.py` (58 cases). **Checkpoint met:** closing Suez empties
  the canal AND Bab el-Mandeb (every BAM lane in the dataset also passes
  Suez), strands the 184.3 Mt Iraq->europe_med crude lane, and reroutes the
  Mediterranean onto Atlantic crude via North Africa (+144.0 Mt) and Caspian
  crude via the Bosphorus (+32.9 Mt). europe_med crude goes 6.10 -> 11.12 a
  tonne (+82%) and tops the who-got-hurt ranking at 980.4. Reopening the
  canal for one tonne would save 7.20 — the dual on its now-zero capacity.
  Two solves in ~25 ms. Tests: **106 passed, 2 skipped** (up from 48/2); the
  `apply()`-purity invariant armed and passes, and only the M4 map skip
  remains.

- Deferred:
  * **Per-commodity edge closure.** `close_edge` shuts a lane for every
    commodity on it, so `russia_sanctioned.json` also stops Russian grain
    and LNG on those lanes. Noted in that scenario's own `notes` field.
  * **Deterministic tie-breaking in the solver.** See the open bug below;
    this is M2's code, so it needs a decision rather than a quiet commit.
  * **How a contested chokepoint rations capacity** (DATA_NOTES fix #6),
    raised by the backtest.

- Open bugs (BOTH FIXED at M3.5 — see the entry above):
  * **The `determinate` price flag is incomplete.** It asks "does this node
    have demand?", not "is this dual unique?". Two degenerate cases slip
    through: supply exactly exhausted with zero shortage (dual is the range
    between freight and the penalty; HiGHS returned the bottom), and a node
    cut off completely, where shortage sits at its UPPER bound and the dual
    is pinned to a range above the penalty. Measured against the true
    marginal cost by perturbing demand: **0 of 73 baseline prices affected,
    0 with Suez shut, 1 with Hormuz shut** — south_africa crude reports
    1,003.50 where the truth is 1,000.00 (0.35%). Latent, not active. Both
    cases are pinned by tests that assert the RANGE, so fixing the flag
    makes them pass rather than fail. The fix lives in `engine/solver.py`,
    which is M2's, so it is logged rather than done.
  * **Exact cost ties make diffs noisy.** Closing an unused lane moves 73.7
    Mt of unrelated cargo at zero cost. Mitigated by reporting
    `freight_delta`, not fixed.

- Decisions:
  * **Six ops, four from kickoff §2 plus two shorthands.** `close_edge`,
    `scale_capacity`, `scale_production`, `scale_demand` are the kickoff's;
    `close_chokepoint` (= scale to zero) and `close_node` (= close every
    lane touching it, a blockade rather than a shut-in) are shorthand for
    what a human actually wants to write. Human chose this over the bare
    four. A test asserts every op has a worked example in `scenarios/`,
    because the scenario files ARE the documentation for the format.
  * **Closing sets capacity to 0, it does not delete.** The map at M4 needs
    to draw a closed Suez, and the diff needs the row to say "184 Mt to
    nothing" rather than lose it.
  * **`apply()` deliberately does NOT re-run the loader's integrity
    checks.** They ask whether every consumer is reachable, and a blockade
    is supposed to make the answer no.
  * **"Who got hurt" is ranked by extra cost** = demand x the rise in
    marginal delivered cost (human's choice; shortage volume and price rise
    are still shown as columns). It does NOT sum to the change in the total
    bill — marginal vs total — and the report says so, because otherwise
    someone adds it up and files a bug.
  * **The Diff gained `production_changes`.** A producer is hurt by being
    unable to SELL, which no price or shortage figure captures. It is also
    the number the backtest is scored on.
  * **`cheapest_route()` takes the solution.** Without it the destination
    counts as its own source and it answered "the cheapest route to
    europe_med is europe_med, 0.00/t" — true, useless, and it reads as a
    claim that Mediterranean crude is free.
  * **The strongest test in the project now perturbs demand and reads the
    bill.** For every determinate price on the real world, adding one more
    tonne of that demand really does raise total cost by that amount. That
    is the "prices ARE the duals" claim checked without going near a dual.
  * **The 2026 backtest was run and written up** in `DATA_NOTES.md`. Verdict:
    mechanism right, magnitudes light, and one honest structural miss —
    the model keeps LNG moving through a throttled Hormuz while reality cut
    LNG first, because the LP rations scarce capacity by cargo value and
    reality rationed it by war-risk insurance.

## 2026-08-24 — M2: The equilibrium solver, headless

- Shipped: `engine/solver.py` (the LP), `engine/solve.py` (the report),
  `tests/test_solver.py` (17 hand-worked cases).
  **Checkpoint met:** baseline solves in **14–38 ms**, well under the
  one-second bar. Oil flows look like the real world — Saudi and UAE crude
  to India and Southeast Asia through Hormuz, Iran to Asia through Hormuz
  *and* Malacca, Iraq to the Mediterranean through Hormuz/Bab-el-Mandeb/
  Suez, Ukrainian grain to North Africa through the Bosphorus. Conservation,
  capacity and **monotonicity are all live**: closing each of the 109 lanes
  in turn never reduces total system cost. Tests: 48 passed, 2 skipped (the
  remaining two arm at M3 and M4).

- Deferred:
  * **Residual short-hop relaying.** `southeast_asia -> china` and
    `japan -> south_korea` still carry crude the destination could import
    directly. Real transshipment does work this way (Singapore is a genuine
    hub), and the handling charge keeps it bounded, but measured distances
    (DATA_NOTES fix #2) would settle it properly.
  * Panama sits at 0% in the baseline. Its real traffic is containers and
    grain that this model does not carry, so this is expected rather than
    wrong — worth a note on the map at M4 so it does not read as a bug.

- Open bugs: none.

- Decisions:
  * **One joint multi-commodity LP, not three per-commodity solves.** The
    kickoff's wording says "per commodity", but a chokepoint is one ceiling
    shared by oil, LNG and grain. Independent solves would each need a
    guessed private slice of Hormuz, and the guess would decide the answer.
    Recorded as an interpretation of §2, not an amendment to it.
  * **TRANSSHIPMENT_COST = 1.0.** Without a handling charge a min-cost flow
    treats every port as a free relay: the first solve had India "exporting"
    536 Mt of crude, because Gulf→India→SE Asia→China summed to slightly
    fewer km than the direct lane. Hand-estimated distances do not satisfy
    the triangle inequality, so near-ties are everywhere.
  * **The `domestic` arc — the worst bug of the milestone.** Splitting nodes
    to charge for transit put production at OUT and consumption at IN with
    no path between them, so a country could not consume its own output. The
    solver's optimal answer was for the US to export 468 Mt of crude to
    Canada and re-import 461 Mt. Every total was self-consistent and the
    conservation residual was 1e-13; only reading the lane list caught it.
    Fixing it dropped total cost from 22,890 to 12,185.
  * **Prices carry a `determinate` flag.** At a node with no demand for a
    commodity the dual is pinned only to a range; HiGHS returned −1.0 for
    one such node. Only determinate prices are reported. This is the third
    time this project has nearly shipped a plausible-but-meaningless number
    from a degenerate dual.
  * **Shortage is bounded above by demand** — meaningful in itself, and it
    stops a demandless node laundering shortage into exportable supply.
  * **Pipelines carry crude only, and are separate edges** (`__pipe` ids)
    from any sea lane between the same pair. Given every commodity plus
    their cost discount, the solver shipped 96 Mt of LNG up the Canadian
    crude pipeline to reach Europe.
  * **Monotonicity arms at M2, not M3.** It is a property of the solver, so
    the test restricts the world directly rather than waiting for the
    scenario format.
  * **Data gap found by the solver:** no direct Gulf→Southeast Asia lanes
    existed, forcing all SE Asian crude demand to relay through India. Seven
    lanes added.

## 2026-08-24 — M1: The world, headless

- Shipped: the dataset and everything needed to interrogate it.
  `tools/build_world.py` (the figures, each welded to its provenance, which
  emits the JSON), `data/world.json` (31 nodes, 96 edges, 6 chokepoints),
  `DATA_NOTES.md`, `engine/world.py` (schema, loader, integrity checks), and
  `engine/__main__.py` (the CLI).
  **Checkpoint met** — all three questions the kickoff asked for:
  `python -m engine producers crude_oil` ranks the US, Saudi, Russia, Canada,
  Iraq, China...; `python -m engine routes saudi_arabia japan --commodity
  crude_oil` returns the Gulf→Asia lanes with `hormuz, malacca` named on
  each; `python -m engine chokepoint malacca` gives capacity, its basis, and
  the 18 lanes that squeeze through it. Integrity checks pass on the full
  dataset. Tests: 23 passed, 10 skipped.

- Deferred:
  * **Real chokepoint engineering capacities** — currently derived from peak
    observed transit. Documented as fix #1 in `DATA_NOTES.md`.
  * **Measured sea distances** for the 96 lanes (currently map estimates).
  * **Country-level LNG import volumes** for the big Asian buyers.

- Open bugs: none.

- Decisions:
  * **Sourcing pass done first, at the human's instruction.** Eight documents
    retrieved on 2026-08-24 (EIA STEO tables 3a/3d, EIA chokepoint transit
    article, EIA Hormuz brief, two EIA LNG articles, USDA FAS grain
    circular, EIA FAQ). All listed in `DATA_NOTES.md`; nothing else is cited.
  * **Provenance is a data field, not a document.** Every quantity carries a
    `src` tag of either a source id, `derived`, or `recollection`. This makes
    the working agreement's no-fabricated-provenance rule mechanical rather
    than aspirational, and it means the census can be computed from the data.
  * **Baseline year is 2025, not 2026.** The sources themselves show a severe
    Persian Gulf disruption during 2026 (Saudi crude 9.17→6.73 M b/d between
    1Q26 and 2Q26; OPEC unplanned outages 10.57 M b/d; Hormuz transit
    21.6→4.9). Building the baseline from that would bake a shock into the
    reference world. **This turns into an asset at M3:** shocking the 2025
    baseline at Hormuz can be checked against what the 2026 data says
    actually happened — a real backtest, not a toy.
  * **Everything in Mt/yr.** A chokepoint is one ceiling shared by oil, LNG
    and grain, so the three could not stay in native units. Conversion
    constants are tagged `recollection` — standard industry figures, but not
    retrieved this session.
  * **The measure trap, caught twice.** EIA STEO 3d reports crude only; the
    EIA FAQ reports total petroleum liquids. Mixing them silently would have
    (a) made Canada/Brazil/UAE incomparable with everyone else — now tagged
    and warned about by the loader — and (b) produced a permanent ~24% world
    crude shortage, since production was crude-only and consumption was total
    liquids. Fixed with a documented `crude_demand_basis` of 0.7587 derived
    from the two sourced world totals. World now balances at +6.8% crude,
    +1.2% LNG, +7.2% grain.
  * **Edges are undirected lanes; sea lanes are uncapped.** The ocean is not
    the constraint — the chokepoint is, which is the project's whole thesis.
    Only pipelines carry an edge capacity, and the two that matter most (the
    Saudi East-West line at 5.0 M b/d and the UAE Fujairah line at 1.8) are
    sourced. They are exactly the edges that decide how bad a Hormuz closure
    gets.
  * **USDA PDF column order was verified before use.** The extracted text
    runs newest-first; this was checked against Egypt's known wheat imports
    before any figure was taken. Reading the wrong column would have been
    silent and total.
  * **pypdf is a build-time tool, not a runtime dependency** — used to read
    the source PDFs, deliberately kept out of `requirements.txt`.

## 2026-08-24 — M0: Repo scaffolding

- Shipped: the standing kit, configured for this project. `git init`; `.venv`
  with scipy/flask/pytest; `verify.py` (port 5087, identity marker set);
  `run.bat` (same port, and a useful message for the pre-M4 period when
  there's no app to launch yet); `tests/test_invariants.py` with 16
  invariants; `CLAUDE.md`; `.claude/settings.json` (Opus 5 pin + blocking
  Stop hook); `pytest.ini`, `.gitignore`, `requirements.txt`; and
  `engine/__init__.py` documenting the API boundary.
  **Checkpoint met:** `python verify.py` → PASS (vacuous — app.py arrives at
  M4); `python -m pytest tests/test_invariants.py -q` → 4 passed, 12 skipped.
  The 12 skips are by design: each arms itself when its milestone lands.

- Deferred: nothing yet.

- Open bugs: none.

- Decisions:
  * **Port 5087**, chosen by surveying the machine rather than by asking —
    every other project's `verify.py` was read directly, which is better
    evidence than memory. Noted in passing: **`Desktop/Sharp` and
    `Desktop/projects/Cooking app` both claim 5081.** Not this project's
    problem, but it will bite whoever runs both at once.
  * **Identity marker is `Chokepoint · world trade network`**, not bare
    "Chokepoint" — the kickoff suggested the bare word, but it is common
    enough in English prose to false-positive against another project's page.
  * **`data/*.json` IS in `verify.py`'s `SERVED_SOURCES`**, unlike the kit
    template. Here the world dataset is read-only input loaded at startup, so
    editing it genuinely does make a running server stale. `scenarios/*.json`
    is deliberately excluded — those are read per request, so authoring one
    must not force a restart.
  * **The LP formulation was probed against the installed scipy before
    designing M2** — and it caught a real trap. See "The LP formulation" in
    `CLAUDE.md`: with production fixed equal to consumption, the node-balance
    constraints are linearly dependent and the dual *levels* are arbitrary
    (HiGHS returned a price of 0 at the consuming node). Explicit shortage
    variables plus production-as-capacity fix it, and both were already
    required by kickoff §2. The probes live in the session scratchpad;
    the conclusion is recorded in `CLAUDE.md` because that is what survives.
  * **Model pin raised from Sonnet to Opus 5** at the human's instruction.
## 2026-08-29 — M42: The plate's materials (Phase 9 — tokens, type, chrome)

- Shipped: the atlas world's foundation. The machine's installed faces
  PROBED against the Windows font registry (the M0 rule applied to
  typography) and the plate's cases chosen from what is actually
  there: Perpetua Titling MT for the cartouche, Century Schoolbook
  for annotations, Franklin Gothic Book for marginalia, Cambria for
  figures, Consolas for the timeline's CLI block. Full token
  replacement (aged paper / engraving ink / vermilion-Prussian-ochre
  spot inks / one ALARM second ink only shocked states print); the
  header rebuilt as a letterpress title block with the figures set as
  a printed sentence at headline scale (NOT stat tiles — the KPI-tile
  rut refused deliberately); every console control restyled as
  printed marginalia (square corners, gothic caps, ink-fill active
  states, double-rule stamps for SURPRISE/HEDGED); the console moved
  below the map — the apparatus prints in the plate's bottom margin
  per the direction contract, whose full text now opens
  templates/map.html; flow arcs get mix-blend-mode: multiply so
  overlapping spot inks darken like real ink; browser surfaces themed
  (selection, focus rings, scrollbars, caret). Driven live: baseline
  and a Hormuz closure — the second-ink register already reads (the
  bill's delta and unmet demand print in alarm at headline scale),
  zero console errors. Suite green; verify PASS.
- Deferred: the cartography itself (M43); panels/report deep pass (M44).
- Open bugs: none.
- Decisions:
  * **A global `[hidden] { display:none !important }` rule** — several
    containers carry display:flex, which had silently defeated the
    `hidden` attribute since M5 (the impact-report tabs and the
    active-shocks row rendered at baseline). Longstanding, exposed by
    the redesign, fixed for the whole class of conflict.
  * The design detector ran in degraded (regex) mode — its only
    finding is the advisory em-dash count, which is the project's
    established prose voice; recorded, not changed.
## 2026-08-29 — M43: The cartography (Phase 9 — the plate itself)

- Shipped: the plate's ground and marks. A GRATICULE and double-rule
  frame, display-only, drawn once in the template — deliberately NOT a
  coastline, and the reason is honesty rather than effort: node
  positions are schematic (canvas xy + DISPLAY_NUDGE), so real coasts
  would put countries off their shores. Flow bands get butt caps (an
  atlas band ends flat); place marks become engraved points (ink dot
  in a hairline ring, new `node-ring` circle in the macro); place
  names set in the atlas's italic serif while straits keep gothic
  caps — the same voice split real atlases use for cities vs
  subjects; strait gauges engraved (hairline ring, ink-weight
  utilization arc). THE GHOST BANDS land (the seven-segment raise,
  and M3's 'Suez greyed out rather than vanish' intent finally
  reaching the lanes): a lane emptied by the shock prints as a
  hatched ghost band along its OLD route at its OLD width (shared
  vmax), in the shocked view only — `mapview._ghost_arcs` →
  `ghost_arcs` macro → `<g id="ghost-arcs">` → `_svg_layers` →
  `applyLayers`, with month sets carrying no ghost key so the annual
  ghosts persist under the scrub (verified live: 12 ghosts through a
  Suez closure, still 12 at month 3). Label-collision measurement
  rerun in the live DOM (the M4 discipline): 37 labels, ZERO
  collisions. Suite green; verify PASS; zero console errors.
- Deferred: panels/report deep pass (M44); finish review (M45).
- Open bugs: none.
- Decisions: ghosts are decoration (no pointer events, no tooltip) —
  the delta view and the report carry the numbers; a baseline has
  nothing to ghost so `view_model` ships an empty layer.
## 2026-08-29 — M44: The annotations (Phase 9 — report, panels, timeline, modes)

- Shipped: the annotation pass, and the honest finding is that M42's
  grammar already carried most of it — the milestone's work was the
  DRIVE. Every mode driven live in the plate: node balance sheet
  (Titling heading, hairline section rules, Cambria strips), the
  shocked details panel (tranche rows, the dual-sum price line
  9.27 → 381.79 with its +372.52 in alarm), the impact report (bill
  block, monotonicity verdict in its double-rule box, the Consolas
  timeline matching the CLI's block), the delta view (second-ink
  register: growth green / shrinkage alarm, multiply-blended), the
  HEDGED stamp (expected bill 36,497.1, +7.0%, unmet 3.8 = p x 36.86
  exactly), and the SURPRISE stamp (75,478.6 — the M36 at-onset
  figure to the digit). One cleanup: the report's lone inline style
  became a `.bill-delta` class. Zero console errors in every mode;
  suite green.
- Deferred: the finish review (M45).
- Open bugs: none.
- Decisions: none — the drive found nothing left in the old look.
## 2026-08-29 — M45: The finish (Phase 9 — review, verdict, DESIGN.md) — PHASE 9 COMPLETE

- Shipped: the finish per the impeccable skill's protocol. Screenshots
  captured at 1440/800/375 (headless Edge into .impeccable/review/); a
  FRESH finish reviewer (general-purpose agent running the skill's
  degraded reviewer role — the shipped reviewer type is not registered
  in this harness; substitution disclosed) returned disposition FIX
  with six ranked findings; all six applied in one batch: (1) the
  column breakpoint raised 760→1000px so the analyst's own 800px width
  gets the plate at full page width — the reviewer overturning my own
  earlier judgment with the contract's words ('the map is the page');
  (2) the month scrubber authored as an engraved rule with a square
  ink thumb; (3) the paper became a MATERIAL — a seeded procedural
  ink-speckle tile (static/grain.png, tools/make_grain.py, seed 1861,
  provenance embedded as PNG tEXt and verified by the skill's scan);
  (4) selects joined the marginalia (appearance:none, gradient-drawn
  ink caret, zero assets); (5) a 420px title step-down; (6) the
  frame's slack band now carries the plate's imprint line. The
  verdict pass scored five resolved and VACATED the sixth: the 375px
  headless capture is a CROP of a wider layout (both headless modes
  clamp below ~500px — proven by the reviewer's own internally
  contradictory round-one measurements), while live mobile emulation
  measured the fix working (matchMedia true, 21px, zero overflow).
  Final disposition: SHIP, scoped to the fix batch; the protected
  spine (multiply-blend overprint, tonnage-width grammar, alarm-ink
  reservation) held throughout. DESIGN.md + .impeccable/design.json
  written from the BUILT world by the documenter role. Full suite
  green; verify PASS.
- Deferred: nothing. The deferred list (multistage/rolling fear, risk
  aversion, duration surprise, floating storage, per-buyer
  stop-prices, recollection pipeline capacities, uncapped overland
  lanes) survives intact to Phase 10.
- Open bugs: none. One tooling caveat recorded: headless Edge cannot
  produce valid captures below ~500px width — any future mobile claim
  needs real device emulation with exportable capture.
- Decisions: the mobile.png in .impeccable/review/ is flagged
  known-invalid at 375 (capture-tool artifact, not build truth); the
  375 floor stands inspected by measurement.

**PHASE 9 IS COMPLETE (M42–M45 all committed, 2026-08-29), and it
STOPS HERE for the human's confirmation before Phase 10.**


## 2026-08-30 — M46: The probe — the roll on trial (PHASE 10 BEGINS)

- Shipped: the Phase 10 kickoff (the human chose ROLLING FEAR from a
  four-option hand — over duration surprise, national stockpiles and
  data hardening round 3 — and confirmed both structural
  recommendations: rolling one-branch hedges, and the winter-hold
  implied-hazard backtest; spec `chokepoint_phase10_kickoff_r2.md`,
  which survived an adversarial review pass, 5 unconditional fixes and
  2 approved additions — **build from the r2**) and
  `tools/m46_probe.py`: hand-built rolling LPs on the SAME toy M34 and
  M38 used, imported so every cross-check is apples to apples.
  **THE ONE-PERIOD-HEAD QUESTION SETTLED WITHOUT A STOP**: A1 (a
  one-month head whose closing stock IS the seam variable) is well
  posed, its seam carries stock (+40.0 of lift), and it is the only
  formulation that can fear the month it is about to enter; A2 (the
  two-month fallback) fears 10 months where A1 fears 11. Both
  reductions EXACT at 0.00e+00 (h=0 quiet == foresight; h=0 with a
  truth learned at a == the M34 stitch, every a in 2..6). The per-roll
  indifference hazard BISECTED to [0.002016, 0.002016] against the
  arithmetic's 0.002020 — 0.202%. **THE HOLD PERSISTS**: at matched
  per-month fear the one-shot hedge's silo is spent once its branch
  resolves quiet while the rolled silo stays up — 9.00x the mean stock
  over the post-branch pre-harvest window. Quiet-year bill monotone in
  h (measured, not pinned). Rolled year at real dimensions **~15-16 s**
  measured through the shipped engine, so a 12-step bisection is ~3.0
  min and M49's console mode is inside its ~30 s budget. Suite green
  (308 passed, 5 skipped); invariants 81 passed; `verify.py --restart`
  PASS.
- Deferred: engine work to M47, per the spec.
- **OPEN BUG (pre-existing, in shipped M39 code, NOT introduced here):
  `engine/shock.py:2108` raises `SolverError`, a name not bound in
  `shock.py`** (it lives in `solver`), so a failed hedge LP raises
  `NameError` and the real HiGHS message is lost. Found because the
  probe's tail rolls genuinely fail. Flagged loudly rather than quietly
  patched during a probe milestone, per standing rule 3; **M47 fixes it
  with disclosure** (one token: `solver.SolverError`).
- Decisions:
  * **THE M23 NO-STORE-COLUMNS RULE IS ABOUT STANDALONE WORLDS, AND IT
    BITES AT BOTH ENDS OF A BLOCK PROGRAMME.** Measured on the real
    dataset: `_head_world` and `_remaining_world` both emit 0 store
    columns at T=1 and 66 at T=2. That is RIGHT for a world (a tonne
    carried to nowhere cannot change the answer) and WRONG for a BLOCK,
    where the seam feeds it and the year-end bound can bind on it. M39
    met this at the HEAD and fenced it off with `branch_month >= 3`;
    rolling meets it again at the TAIL, where the failure is not a
    wrong answer but an INFEASIBLE one — the seam pours the head's
    whole closing stock into a month with no column to hold it, and
    rolls 10-12 cannot be built through the shipped `solve_hedged` at
    all. **M47's builder must emit store columns for any block of a
    joint programme whatever its own period count — one rule, both
    ends**, and `solve_hedged`'s public `branch_month >= 3` limit
    stands unchanged regardless (rolling reaches the formulation
    through its own path; public behaviour never loosens as a side
    effect).
  * **THE HEAD DUAL IS THE LEFT DERIVATIVE, always** — 7.53e-10 over
    all 24 rolls, and it is the identity M47 relies on. Measured with
    BOTH one-sided derivatives, because a gap against the right
    derivative alone cannot tell a KINK from a MISREAD: this section's
    first cut called a systematic offset a "draw-now/import-now tie"
    and the two-sided measurement refuted it. The kinks are ONE-SIDED
    (12 of 24), the right derivative is the next physical tonne's cost,
    the left is the store's shadow value, and the solver reports the
    left end. Widths are regime-dependent and REPORTED, not formula'd —
    two successive cuts each claimed a width law and each was refused
    by its own assertion.
  * **THE CARRY LADDER HOLDS INSIDE A ROLL (0.00e+00), AND WHERE IT
    DOES NOT IS M48's INSTRUMENT.** Along a strictly interior drain,
    consecutive duals differ by exactly the carry — M23's forward
    spread, alive inside a roll. Leaving a plateau the FEAR held flat
    the store was at a BOUND, the identity does not apply, and its
    residual is the fear term itself (-13.000 at month 5 in the h=0.02
    toy). The M48 fear-premium subsection the review pass added is
    therefore previewed and working before the engine exists.
  * **TOY-DESIGN LESSON, the M29/M34 genre, and M48 inherits it**: the
    hold-persistence signature is 9.00x at branch month 3 and 1.00x at
    branch month 6, because the later window runs into the harvest and
    the year-end cycle bound refills every silo whatever anyone fears.
    The same toy, measured two ways, and the second way would have
    lied. Both the comparison rule (matched per-month fear, cumulative
    onset quoted beside it) and the window (post-branch, pre-harvest)
    are stated on the probe's face for that reason.
  * **Above the threshold this toy's insurance is COMPLETE**: at
    h >= 0.01 the world enters the shocked month holding exactly what
    the closure needs and the event costs it nothing at all (1340.0
    either way, unmet 0.000), because the pre-build is drawn exactly as
    it would have been drawn anyway. Recorded as a toy result, not a
    claim about the world.

## 2026-08-30 — M47: The mechanism — solve_rolling, built as probed

- Shipped: `shock.solve_rolling(world, feared, hazard, truth=None,
  announced=None)` — the roll loop exactly as M46 validated it. Every
  month the world solves ONE hedged LP over the months it has left
  ("the feared event begins NEXT month at `hazard`, or it stays
  quiet"), EXECUTES that month, and rolls; the fear renews because the
  next roll asks again. Formulation A1 (one-month head, branch at t+1,
  the head's closing stock the seam VARIABLE). `truth` + `announced`
  hand off to Phase 7's stitch at the month the world learns
  everything. **Both reductions BIT-EXACT on the real dataset**
  (0.000e+00): hazard 0 quiet IS `solve(world)`, hazard 0 with a truth
  learned at a IS `solve_surprise(world, truth, a)` — delegations, so
  exact for free (the M35/M39 pattern). Realized-path Solution in the
  locked shapes with `hazard`, `feared_name`, `rolls`, `learned_at`
  and the seam stock path beside them; committed months' prices marked
  `rolled_belief`. CLI: `python -m engine.shock --feared F --hazard H
  [truth.json --announced N]`, with a ROLLED header. Five invariants.
  Full suite green; `verify.py --restart` PASS.
- **THE FINGERPRINT IS ON THE REAL DATASET, not just the toy.** Under a
  5% renewing fear of `hormuz_2026_timed`, the world holds LNG through
  the winter months the fearless baseline leaves EMPTY: months 1–5 go
  0.00 → 3.94 / 2.25 / 2.24 / 2.24 / 2.24 Mt, at a quiet-year premium
  of 1,259.1 (+3.7%) and zero unmet. That is M40's recorded
  rolling-fear gap closing — a one-shot fear dumps when its branch
  resolves; this one does not, because next month is still coming.
- Deferred: the extraction and its scorecard to M48, per the spec.
- Open bugs: none. The M46-logged `SolverError` NameError at
  `engine/shock.py:2108` is FIXED here, disclosed: the name lives in
  `solver` and was never bound in `shock`, so a failed hedge raised
  `NameError` and lost its HiGHS message. One token.
- Decisions:
  * **`as_block` is the M46 finding in one keyword.** `solver._index`
    and `_build` take `as_block=False`; when True a block emits its
    store columns even at T=1. `solver.solve_block()` is the same for a
    whole one-period block, and `solve()` now delegates to a private
    `_solve_world` so **its one-argument signature is untouched** (the
    M23 test survives verbatim). Default False everywhere, so every
    standalone solve is bit-exact — **snapshot guard green, and the
    M23 single-period reduction is pinned by a new test asserting a
    standalone one-period world STILL emits zero store columns.**
  * **`_hedge_blocks` / `_merge_hedge` lifted out of `solve_hedged`**
    so the roll reaches the SAME formulation instead of a second copy
    — the M39 `_build`/`_extract` discipline one level up. Proved
    bit-exact by reproducing M41's live hedge TO THE DIGIT (expected
    36,497.0823; branch realized 34,437.8332 / 54,430.5423; event
    unmet 36.859). **`solve_hedged`'s public `branch_month >= 3` limit
    is unchanged**: the roll calls the private assembler with b=2, and
    the refusal is a v1 contract rather than a property of the matrix,
    so it does not loosen as a side effect (the spec's own words).
  * **THE CHECKPOINT AS WORDED COULD NOT BE MET, and the substitute is
    stronger.** The spec asked for "the probe's toy table reproduced
    through the new API to the digit", which assumed the M46 toy could
    be expressed as a World; it cannot — it is hand-built LPs with four
    columns a month. What was verified instead: both reductions exact
    to 0.000e+00 on the REAL dataset, the hold-persistence signature
    present on the REAL dataset, and M41's hedge numbers reproduced to
    the digit through the refactor. Recorded rather than quietly
    reinterpreted.
  * **The monotonicity verdict is SUPPRESSED for a rolled world**, and
    that is a correctness fix, not cosmetics. A quiet rolled year
    changes nothing physical, so `is_restriction()` is trivially true
    and the report printed "cost cannot fall — OK" over a bill that
    rose from DREAD. It now says the difference is the FEAR PREMIUM and
    that the verdict does not apply. A check that passes vacuously
    while reading as though something was checked is exactly the
    plausible-but-wrong output this project keeps almost shipping.
  * **Monotonicity in the hazard is NOT pinned**, per the spec's §2:
    expected, measured at M46, but no feasibility argument delivers it,
    so a fall is a STOP-and-report finding rather than a band to widen.
    The test says so in its own docstring.
  * **THE M46 SIZING ESTIMATE WAS WRONG AND IS CORRECTED IN PLACE.**
    The probe reported ~15–16 s for a rolled year from an A2 proxy and
    claimed "A1's blocks are strictly smaller". They are LARGER:
    A1 is `1 + 2(T'-1)` month-blocks per roll against A2's `2(T'-1)`,
    because shortening the head by a month lengthens BOTH tails by a
    month — and the proxy also skipped the three tail rolls it could
    not build. Measured end to end now that the thing exists: **28.6 s**
    (5,816 / 4,627 / 4,411 / 3,482 / 2,796 / 2,122 / 1,828 / 1,384 /
    1,074 / 632 / 362 / 93 ms). A 12-step bisection is **~5.7 min**,
    not ~3.0. **M49's conclusion survives — 28.6 s is inside the stated
    ~30 s POST budget — but with almost nothing to spare**, which is a
    different fact about the console decision than the probe reported.
    `DATA_NOTES.md` M46 carries the correction inline.

## 2026-08-30 — M48: The backtest — the implied hazard

- Shipped: `tools/m48_rolling.py` + `snapshots/rolling_scorecard.json`
  — the extraction the kickoff promised, run against the frozen
  `hormuz_2026_timed` re-based by the roll, plus the direction test
  (`test_the_implied_hazard_extraction_direction_holds`).
  **THE IMPLIED HAZARD IS 5.93% A MONTH** (interval [0.059297,
  0.059336] — an interval because the curve is a CLIFF: the winter
  holding goes 0.000 → 2.812 → 6.349 → 11.489 between hazards 0.02 and
  0.07, then plateaus at 11.985, which is the logistics-feasible
  maximum, M40's plateau on the rolling axis). **The arithmetic
  explains it first-order**: one month's cryo rent over the switchable
  tranche value is (207.06/12)/303.01 = 0.05695 against the measured
  0.05932 — **ratio 1.042**, a closer fit than M40's two-month twin
  managed (0.114 predicted, 0.103 measured).
- **THE DIVERGENCE IS CLOSED, ON LEVEL AND ON SHAPE — the phase's
  payoff.** Against JODI's observed 4.694 / 4.803 / 4.894 Mt for
  Jan/Feb/Mar, the rolled world holds **5.550 / 4.165 / 4.576** where
  the fearless baseline holds **0.000 in every one of them**. M40's
  one-shot fear could not produce that shape at ANY probability — it
  dumped the moment its branch resolved quiet. Nothing was fitted to
  the stocks series but the single scalar being extracted.
- **What the dread cost and bought**: quiet-year premium **1,532.6
  (+4.49%)**, and its SHAPE is evidence — 260 / 223 / 263 / 167 / 157 /
  121 / 83 / 60 / 75 / 75 / 76 / **−27**, front-loaded on the winter it
  insures and NEGATIVE in the final month as the year-end unwind
  returns stock the fear no longer needs. When the truth arrives at its
  onset: fearless 75,478.6 with 67.983 Mt unmet against rolled 54,550.0
  with 37.136 — **the dread bought 30.847 Mt of demand served**. The
  fearless cell reproduces M36/M37's at-onset 75,478.6 and M35's 68.0
  TO THE DIGIT: the Phase 7 cross-check free, and independent proof the
  hazard-0 delegation is what it claims.
- **THE FEAR IS IN THE PRICES, measured with M23's own identity.** The
  fearless baseline: 0 fear-held plateaus, worst interior-drain
  residual 0.00e+00. The rolled world: 48 plateau store-months whose
  residuals, read as a forward curve (residual + carry IS the price
  step), give a **median step of +0.001/t with 34 of 40 within 1.0/t of
  FLAT**. So **a store held by fear earns nothing in the curve: it pays
  the full 17.255/t-month cryo rent and the price does not rise to
  repay it, so the whole carry IS the insurance** — the convenience
  yield, read off duals rather than asserted. The plateaus sit in
  europe_nw / india / mexico / north_africa / southeast_asia / turkey,
  NOT japan — M40's collective-planner finding again, and exactly the
  strips M41 named.
- **Sensitivity: the rent moves it, the event does not.** LNG carry
  ±20% → 0.07246 / 0.04805 (×1.221 / ×0.810, near one-for-one, which is
  what h* = rent/value demands); event throttle ±20% and window ±1
  month → **unchanged**. M40's reading extended: the fear prices the
  ONSET and the rent, not the disaster's depth or duration.
- Deferred: the console to M49, per the spec.
- Open bugs: none.
- Decisions:
  * **The extraction's framing was CORRECTED after the run, and the
    correction is the interesting part.** The tool first compared the
    arithmetic against the HOLDING THRESHOLD (where the first tonne is
    held, bisected to [0.02866, 0.02871], about half). That is the
    wrong twin: M40's arithmetic explained its IMPLIED p, so the
    rolling arithmetic explains the IMPLIED HAZARD. Two questions, two
    numbers, and only the second has the prediction. The scorecard's
    interpretation fields were patched in place; not one measured
    number moved.
  * **"Unchanged" is qualified on the scorecard's face**: each
    sensitivity variant is bracketed on four band points and bisected
    four times, so identical means "lands in the same bracket", not
    "equal to machine precision".
  * **The honesty clause, inherited verbatim from M40**: the implied
    hazard is model- and event-conditional — an implied volatility, NOT
    a hazard rate about the Strait of Hormuz — and is never written
    into the dataset as fact.

## 2026-08-30 — M49: The console — the renewing fear on screen (PHASE 10 COMPLETE)

- Shipped: the third knowledge mode in the plate's marginalia — "the
  world's fear renews: yes — dreading these shocks monthly · at N % a
  month · ~½ min to solve" — POSTing `rolling` through `/api/shock`,
  which STAYS a pure stateless pipe (solve_rolling is deterministic
  given its inputs, like the other two modes). The ROLLED badge follows
  the SERVER's `vm.rolled` (read off the Solution's own hazard), never
  the select; the three knowledge modes refuse to combine, in plain
  English server-side and visibly client-side; the FORESIGHT_EXPLAINER
  (shared CLI/console, the M15 rule) now names the rolling mode and
  says what it does NOT do — inside any one roll the quiet future is
  still believed quiet forever. **Driven in the live browser**: the
  frozen `hormuz_2026_timed` loaded from the picker as the dreaded
  event, rolled at the default 5.93% — bill **35,642.8, +1,532.6
  (+4.5%)**, matching M48's scorecard premium and a direct engine POST
  TO THE DIGIT; unmet demand "none"; the mode-exclusion drive confirmed
  each select clearing the others; **zero console errors**. Full suite
  green; `verify.py --restart` PASS. No restyle.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **The mode ships LIVE, per the spec's own decision rule**, because
    M47 measured a rolled year at 28.6 s against the stated ~30 s POST
    budget. It clears with almost nothing to spare, so the console says
    the wait BEFORE it starts — the status line reads "rolling the year
    — twelve solves, about half a minute…" rather than a bare
    "solving…", or a half-minute pause reads as a hung page. Measured
    in the warm Flask process: 20.4-23.9 s.
  * **The hazard input carries TWO decimals and steps by 0.01, and
    that is not cosmetic.** The first cut used one decimal, which
    rounded the implied 5.932% to 5.9% — and on a cliff that moved the
    bill by 65 units (35,578.2 against 35,642.8). Caught by driving it
    and reading the headline against the scorecard. A control whose
    precision cannot express the measurement it defaults to is a
    control that quietly reports a different number.
  * **The default lives in `mapview.IMPLIED_HAZARD`, not the markup.**
    It is a MEASUREMENT (M48's extraction), and every on-screen number
    starts life in mapview (the M4 rule); M41 hardcoded its 10.3% in
    the template, which is the older habit.
  * **The monotonicity verdict is suppressed for a rolled world** (see
    M47) and the report names the FEAR PREMIUM instead. In the console
    the same rule shows as an unshocked map: a quiet rolled year
    changes nothing physical, so lanes stay open, no delta arcs print,
    and the alarm ink appears only on the bill's delta and the mode
    stamp — a fear is not a closure (the M41 rule, inherited).

**PHASE 10 IS COMPLETE (M46–M49 all committed, 2026-08-30), and it
STOPS HERE for the human's confirmation before Phase 11.**

## 2026-08-30 — M50: The sourcing pass — the obligations (PHASE 11 BEGINS, AND STOPS HERE)

- Shipped: the Phase 11 kickoff (the human said "go" on the deferred
  list's headline — NATIONAL STOCKPILES, M40's owned failure — and
  confirmed all three structural recommendations: sourced obligations
  as data, the japan retrial with a hazard rider, a sourcing pass
  first; spec `chokepoint_phase11_kickoff_r2.md`, which survived an
  adversarial review — 5 unconditional fixes, the biggest: the FOUR
  Store-construction sites named as the likeliest silent bug, the
  subject-match rule, and the circularity guard — plus 3 approved
  choices: days_of_cover only in v1, the shadow price promoted, and
  the M50 stop clause. **Build from the r2.**) Then the pass itself:
  `data/m50_staging/obligations.json` (sourced obligations, sourced
  absences, capacities, failed hunts — wired into nothing) and
  `tools/m50_screen.py` (the feasibility screen). Retrieved and read
  directly: METI's own Apr-2025 stockpiling deck (whole, via pypdf),
  Directive 2009/119 Art. 3(1) verbatim, Regulation 2022/1032's
  underground-storage definition verbatim, and Argus on the KOGAS
  mandate. iea.org and meti.go.jp 403'd every fetch (the M11 genre;
  recorded). Suite green; verify PASS.
- **THE HAUL: three statutory, subject-matched, FEASIBLE obligations**
  — japan crude 90 days of imports (Oil Stockpiling Act 1975,
  FY2024-28 target verbatim; 28.60 needed vs 35.88 Mt modelled), korea
  gas 9 days of demand (KOGAS, heel excluded; 1.13 vs 6.27 — the only
  sourced, feasible, subject-matched GAS mandate this model can carry,
  and korea is one of the two first-chance-draining cycle stores),
  korea crude 40 days of sales (10.56 vs 10.78 — feasible by 2%,
  refiners-vs-strategic subject caveat; CUT to 20 days on 2026-05-29
  as part of the IEA action for the 2026 event this model backtests).
  Plus one sourced capacity: India's ISPRL 5.33 MMT. Europe's crude
  obligation is real and verbatim but INFEASIBLE at current curation
  (5.6x tankage needed at europe_nw) — CURATORIAL, and now quantified:
  the real EU held 108.6 Mt of emergency stocks in May 2025.
- **THE STOP CLAUSE FIRED, exactly as designed: JAPAN HAS NO STATUTORY
  TANK-LEVEL LNG OBLIGATION.** METI's own deck says LNG "is difficult
  to stockpile in a tank for a long time like oil"; what Japan built —
  the Strategic Buffer LNG, JERA approved 2023-11-24 — is a
  PROCUREMENT commitment of ~one 70 kt cargo/month over Dec-Feb, two
  orders of magnitude below the observed 4.7-4.9 Mt. The observed
  winter level is commercial working stock plus prudence, NOT law. The
  M54 japan-LNG retrial cannot run non-circularly (the circularity
  guard's exact scenario), so **the phase stops here for the human's
  re-scope decision** rather than building toward an unrunnable
  headline.
- Deferred: M51-M55 pending the human's answer at the stop.
- Open bugs: none.
- Decisions:
  * **The subject-match rule earned its keep on its first outing**: the
    EU 90%-by-November gas rule governs UNDERGROUND storage by
    definition (2022/1032, verbatim: "excluding above-ground spherical
    or linepack storage"; LNG terminals allowed only as partial offset
    under Art. 6a(5)), so NO obligation lands on the model's terminal
    tanks and the M52.5 `fill_fraction` shape is NOT needed on this
    haul — the overengineering cut at review was correct.
  * **The schema needs `basis: "consumption"` beside `"net_imports"`**,
    and the sourced texts are the argument: japan's government target
    is against imports, but korea's gas mandate is against demand,
    korea's refiner mandate against sales, japan's private obligation
    against domestic demand. Both bases are annual figures; both
    obligations stay days-of-cover shaped. A spec amendment in the
    patch-don't-regenerate sense, recorded here.
  * **Sourcing tiers kept honest**: four documents retrieved directly;
    the IEA definition, korea oil, ISPRL and Eurostat figures are from
    search-result summaries over 403'd or unfetched pages, labelled
    `derived:search_summary` in the staging file — one tier below
    retrieval, and the Eurostat page must be fetched directly before
    any M53 re-curation leans on it.

## 2026-08-30 — M50.5: The stop's answer (the human's re-scope, recorded)

- The human answered the M50 stop clause the same day, three decisions:
  * **THE RETRIAL MOVES TO KOREA.** M54(a) becomes: does the sourced
    9-day KOGAS mandate hold korea's tanks at its floor, scored against
    observed KOGAS levels — non-circular, subject-matched, feasible.
    **Japan's absence becomes the headline finding, not a failure**:
    its winter hold is FEAR (Phase 10's 5.93%/month implied hazard),
    korea's floor is LAW — the two phases partition the observed
    winter holds between dread and statute. The hazard rider survives
    intact.
  * **Korea crude (40 days of sales) is CARRIED, caveat on its face**:
    one korea store stands for both the refiners' and the KNOC layers,
    the same one-store conflation M24 accepted for Europe.
  * **The Europe re-curation is DEFERRED to Phase 12** and recorded as
    the next data-hardening headline: the sourced 2009/119 obligation
    plus Eurostat's observed 108.6 Mt (May 2025) against the model's
    20.2 — real, quantified, and too big to move mid-phase on a
    search-summary figure.
- M51 (the probe) proceeds on this re-scope.

## 2026-08-30 — M51: The probe — the obligation on trial

- Shipped: `tools/m51_probe.py` — hand LPs on the M34 toy (constants
  imported; the one extension, lower-bound duals on store columns,
  cross-checked against M34's solver at 0.00e+00 before anything leans
  on it). Every kickoff identity measured: THE MECHANISM (an
  unobligated cycle silo drains first-chance `[30,20,10,0,...]`; an
  obligation floor of 15 holds it all year — mandate cost 265.0 on the
  toy); all FOUR reductions exact at 0.00e+00; an authorisation lowers
  an obligation floor with its `from` month biting exactly ([7,8,9,10]
  and no earlier); the M17 price identity survives (1.02e-09, interior
  regimes); the max composition measured both ways round at the cycle
  store's last month. Invariants green; verify PASS.
- Deferred: engine work to M52, per the spec.
- Open bugs: none.
- Decisions:
  * **THE ATTRIBUTION RULE is the probe's real finding, and its first
    cut got it wrong** — refused by its own assertion, the M46 genre.
    A store column's floor is max(obligation, curated floor, year-end
    closing bound), and the LP's lower-bound dual prices WHICHEVER
    TERM GOVERNS: December's column dual of 9.000 belongs to the
    closing bound (40 > the obligation's 15), and the mandate's shadow
    price there is ZERO — relaxing the obligation moves the bill by
    exactly 0.0000. Attributed correctly, the mandate's dual agrees
    with perturb-and-resolve to 2.60e-10 across all twelve months.
    **M52 must store WHICH bound governs each month beside the dual,
    and M54(e)/M55 must quote the ATTRIBUTED number, never the raw
    column dual** — the raw dual would price the mandate at 9.000/t in
    a month where the mandate costs nothing.
  * **Tooling note, recorded so it is not rediscovered**: Git Bash
    heredocs on this machine mangle backslash escapes inside Python
    source (a `\\n` in a heredoc-fed script arrived as a newline), so
    exact-match edit scripts are written to the scratchpad with the
    Write tool and run by path — the pattern that worked all session.

## 2026-09-01 — M52: The mechanism — the obligation as data

- Shipped: `obligation` through the store schema, loader and floor
  logic, built exactly as M51 probed it. The design's one load-bearing
  choice: **the mandate composes entirely inside `Store.floor_in`**
  (curated floor and obligation by max, the allowance releasing the
  composed value; a cycle store's floor is now its obligation floor,
  0.0 when unobligated — bit-exact), **so the solver needed ZERO
  changes** and the cycle closing bound's max-composition arises
  naturally where the solver already applies it. The loader parses ONE
  shape (`days_of_cover`, per the review's cut), computes the LEVEL in
  Mt from the node's annual figures (net imports floored at zero, or
  consumption), stores it on the store (`obligation_level`) so every
  bound and every screen reads one traceable number, and REJECTS in
  plain English: unknown kinds (so M52.5 cannot arrive by accident),
  unknown bases, non-positive days, missing src, and — the M50 rule —
  **an obligation the tank cannot hold** (never shrunk to fit).
  `authorize_drawdown` releases an obligation floor with its `from`
  month biting, the M30 cycle rejection's SCOPE amended (a mandated
  cycle store has a floor to release; an unmandated one is still
  refused verbatim in substance), and the volume cap becomes
  max(opening, mandated level). Seven new invariants; the dataset
  untouched ON PURPOSE (the M23/M30 pattern) with a tripwire test
  forcing M53 to retire it deliberately. Snapshot guard: ZERO
  differences. Full suite green; verify PASS.
- Deferred: the data to M53, per the spec.
- Open bugs: none.
- Decisions:
  * **THE NAMED SILENT BUG HAPPENED, IN THIS BUILD, AND ITS OWN TEST
    CAUGHT IT ON THE FIRST RUN.** The review had named the four
    Store-construction sites as the phase's likeliest silent bug and
    mandated one test per site. The M52 edit script asserted midway
    and never wrote its first three edits — so apply(),
    `_remaining_world` and `_head_world` really did drop every
    obligation, exactly as predicted, and
    `test_the_obligation_survives_every_store_construction_site`
    failed with `obligation=None` on its first run. Without that test
    the phase would have shipped a mechanism whose backtest measured
    an unobligated world while reporting an obligated one. The
    adversarial review pass has now paid for itself twice.
  * **The obligation level is a LEVEL in Mt** (year-scale, like
    `initial` and the floors), so `_remaining_world` and `_head_world`
    carry it UNSCALED, and the head's cycle stores keep their mandate
    binding in every head month even with their closing bound
    disabled (`year_opening=0.0`) — asserted in the site test.
  * **The loader computes the level ONCE and stores it** — never
    re-derived at solve time in two places (the spec's rule), which is
    also what makes the M54/M55 attribution rule implementable: the
    governing term of max(curated, obligation) is decidable from the
    store's own fields.

## 2026-09-01 — M53: The data — the obligations enter the world

- Shipped: the M50 haul into `data/world.json` (three obligations, the
  ISPRL capacity, four registry entries with their tiers on their
  faces); the M52 tripwire RETIRED deliberately and replaced by the two
  curation tests it existed to force (the exact obligation set with
  loader-computed levels, and the mandated-baseline sweep);
  `snapshots/current.json` re-frozen at 34,199.9825. **The cost of the
  mandate: 89.86, +0.26%** — almost entirely korea's gas floor, the one
  LP-visible obligation: japan's 90-day and korea's 40-day crude
  mandates both compute BELOW their stores' curated floors and sit idle
  (M51 reduction ii in production data — the crude stores already obey
  their laws, a small validation of M24's curation). **Korea's tank now
  holds the legal minimum and nothing more** (1.128 x 11 months, then
  the year-end 4.903) where it used to drain to zero — law explains the
  floor, and the M54 retrial's shape is already visible. Baseline
  feeds itself; nothing saturates; loader warning-free. Full suite
  green (323 passed); `verify.py --restart` PASS.
- **THE MANDATE MOVED THE KNOWLEDGE INSTRUMENTS BY ITS OWN SIZE.** The
  value of foresight fell 39.2191 → 38.0910 — **down 1.1281, korea's
  floor to the digit** (a mandate is warning that never expires; M26's
  identity on the policy axis). M40's implied one-shot fear eased
  0.10327 → 0.10229. Both scorecards regenerated (their direction
  tests demand stored == live); 2022 stays knowledge-insensitive;
  the japan-target extraction still fails identifiably. The ROLLING
  scorecard is deliberately NOT regenerated — it is Phase 10's record
  of the unmandated world, and M54's hazard rider produces the
  mandated twin as its own deliverable.
- Deferred: the backtest to M54, per the spec and the M50.5 re-scope.
- Open bugs: none.
- Decisions:
  * **Two app pins and one direction-test band re-pinned WITH
    REASONING IN PLACE** (the M31 pattern): suez freight 13,206.6 →
    13,199.2, the 2022 bill 42,675.4 → 42,777.9 (the shock pays the
    mandate's price too; its 28.9 Mt shortage cargo unchanged), and
    the fear test's japan-unmet bar 2.0 → 1.5 against a measured
    3.05 → 1.98 (flows redistributed by korea's floor; the diagnosis
    the bar guards — japan short while its tanks sit empty — intact).
    None of these is a band widened to silence a tripwire: each is a
    data milestone moving a measured world, with the move explained at
    the pin.

## 2026-09-01 — M54: The backtest — whose tank held?

- Shipped: `tools/m54_national.py` + `snapshots/national_scorecard.json`
  + the additive extraction `Solution.store_floor_duals` (lower-bound
  duals attributed by the M51 rule; empty where lower marginals are not
  passed) + the direction test. **THE RETRIAL, on korea per the M50.5
  re-scope: LAW IS A FLOOR, NOT A LEVEL.** The mandated 1.1281 Mt held
  in all twelve months and the model sat AT the legal minimum in all
  eleven non-December months; reality holds "well above" nine days
  (sourced, qualitative), so the observed excess is working stock and
  dread — the japan finding (no law; the hold is fear, priced at
  5.93%/month by Phase 10) and the korea finding (law present; the
  excess still needs fear) are THE SAME SENTENCE. M40's
  collective-planner failure answered the only honest way: carry the
  national LAW as data and measure what it does and does not explain.
- **The control**: against the unmandated twin, the mandate's footprint
  is perfectly LOCAL (largest determinate price move away from korea:
  0.0000; cost +89.8595, matching M53 from an independent instrument;
  japan's idle mandate invisible). **The shadow price, refereed**:
  months 2–5 price at 17.2542/t — the FULL monthly cryo rent to the
  digit (M48's convenience yield from a second instrument); December's
  133.82 belongs to the closing bound with mandate zero (the M51
  attribution case on production data); d(bill)/d(level) = sum of
  attributed duals to 1.51e-08. **The rider**: the implied hazard falls
  0.05932 → [0.057305, 0.057344] — the law absorbed only ~3.4% of the
  dread despite covering 23.5% of the level, because the fear buys a
  logistics PRE-BUILD, not a level: **a mandate is cheap insurance
  against the first tonne and almost no substitute for dread about the
  rest.** Sensitivity: the rider stays RENT-priced (carry ±20% near
  one-for-one; the obligation's own size barely moves it).
- Deferred: the console to M55, per the spec.
- Open bugs: none. One tool bug caught by the direction test on its
  first run, fixed with disclosure: the retrial compared a rounded path
  to the unrounded floor at 1e-6 and read all eleven at-floor months as
  misses; tolerance corrected, the two retrial fields recomputed in
  place from a fresh solve, nothing else touched.
- Decisions:
  * **The floor-dual extraction rides on the ordinary solve only** and
    says so where the hedged block extraction declines to pass lower
    marginals — a rolled or hedged Solution carries an empty list
    rather than an invented one.

## 2026-09-01 — M55: The console — the mandate on screen (PHASE 11 COMPLETE)

- Shipped: the mandate on the store panel, server-computed in
  `mapview._stock_lines` where the tests read it (the M4 rule) — the
  obligation's days, basis, source, computed level, per-month BINDS
  state, and, where it binds, the ATTRIBUTED shadow price (the M51
  rule applied server-side; a solve that did not extract floor duals
  shows the mandate without prices rather than inventing them); the
  JS reveals, computing nothing; `STORE_EXPLAINER` gains the mandate's
  sentence (the M15 rule, shared CLI/console). One app test reading
  the panel where mapview computes it. **Driven in the live browser**:
  korea's LNG strip at February — "9 days of consumption = 1.13 Mt ·
  argus_kogas_2021 · data · BINDS this month · shadow price 17.25/t
  (dual)", the scorecard's 17.2542 to the rendered digit; December —
  "slack this month" (the closing bound governs; the attribution rule
  on screen); korea's crude strip shows its idle 40-day mandate with
  no binds claim; japan's crude mandate present, binding nowhere.
  Zero console errors; no restyle; the alarm ink untouched at
  baseline. Full suite green; `verify.py --restart` PASS.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **The panel says `· data` after the source**, in the rent/premium
    register M15 set: a mandate is an INPUT with provenance, and its
    shadow price is a DUAL — two kinds of number, labelled apart on
    one line.

**PHASE 11 IS COMPLETE (M50–M55 all committed, 2026-09-01), and it
STOPS HERE for the human's confirmation before Phase 12.**

## 2026-09-01 — M23 reduction proof, re-run against today's engine (no milestone)

- Asked for by the human after Phase 11: does M23's containment claim
  still hold, eight milestones and one unrecognisable dataset later?
  **Both halves hold; the numbers are below.** No milestone — a
  measurement plus one latent-trap fix.
- **HALF 1, THE T=1 LAYOUT — exact, and provable in one line.** The
  flattened world at T=1 emits **1,003 columns and ZERO store columns**;
  at T=12, **12,432 columns and 396 store columns** (33 stores x 12
  months). And `1003 x 12 + 396 == 12432` EXACTLY — so the period index
  is still innermost everywhere and stores still add nothing but their
  own columns, which is the whole M23 layout discipline, intact through
  profiles, three knowledge modes, `_build`/`_extract`, `as_block` and
  obligations. M52's exception behaves: the same T=1 world built with
  `as_block=True` emits 33 store columns.
- **HALF 2, THE ANNUAL ANSWER — holds, and reproduces M23's own
  figures.** Static bill **13,008.496798180**, timed freight half
  **13,008.496798180** — M23's 2026-08-25 number to the digit;
  |gap| 1.20e-10 (relative 9.2e-15) against M23's 1e-11. Lane sets
  identical (79 both sides), worst annual lane gap **3.650e-07 Mt** —
  which is not drift but M24/M27's measured stationarity noise floor to
  three figures, and sits under the 1e-6 tolerance M27 established for
  exactly this comparison. Worst determinate price gap **1.776e-15**
  against M23's 1.8e-15, over 73 prices. Twelve months at
  **209.2588 Mt each**, spread 3.646e-07 — M23's figure to the digit.
  Solve times: static 59 ms, timed **622 ms** against M23's 701 ms, on a
  world that has since gained seasons, tranches, 33 stores and three
  mandates.
- **THE FIFTH STORE-CONSTRUCTION SITE, found and closed.** M52's review
  named the four sites in `engine/` and demanded a survival test each;
  the test instrument `_flattened` is a fifth, missed precisely because
  it is not in engine/, and it had been dropping `obligation` and
  `year_opening` since M52. **Measured before fixing: ZERO effect on
  any current result** — the flattener forces every store to
  `boundary="floor"`, and all three mandates compute below their
  stores' openings (japan 28.60 < 35.88, korea crude 10.56 < 10.78,
  korea lng 1.13 < 4.90), so `max(opening, mandate)` picks the opening
  whether the mandate is carried or not. Inert **by coincidence, not by
  design**: an obligation above its store's opening would have made
  three flat-world invariants quietly stop measuring what they claim.
  Fixed, and pinned GENERICALLY by
  `test_the_flattener_carries_every_store_field`, which compares the
  instrument's output against its input field by field (exempting only
  `boundary`, which is what flattening IS) so the NEXT field added to
  Store is caught without anyone remembering to come back.
- Suite green (326 passed, 5 skipped — one more test than Phase 11
  closed with). Open bugs: none.

## 2026-09-06 — Phase 12 scoped: data hardening round 3 (no milestone; spec drafted, awaiting the human's answers)

- The human chose Phase 12 from a four-option hand (over duration
  surprise, nations as choosers, and Phase 10's stated limits): **data
  hardening round 3 — the Europe re-curation (the M50.5 deferral), the
  six recollection pipeline capacities, and the five uncapped overland
  lanes.** Draft `chokepoint_phase12_kickoff.md`; adversarial review
  pass applied six unconditional fixes into
  `chokepoint_phase12_kickoff_r2.md`; **build from the r2.** The human
  answered the three scoping questions and the kit deviation the same
  day, all as recommended: (i) if the double count below is CONFIRMED,
  M57 re-curates the demand figures rather than deferring them; (ii)
  the leverage census stays as M56's opener; (iii) Europe gets two
  store layers where the hunt lands both; (iv) NO console milestone
  this phase — the first since Phase 3 — with the live drive folded
  into the M57 and M58 checkpoints. The M56 stop therefore asks ONE
  question (the mapping) and reports the rest.
- **SUSPECTED DATA BUG, unverified, found by the review — verify at
  M56 before computing any European obligation.** europe_nw +
  europe_med consume 100% of STEO's OECD Europe (13.43 Mb/d, 507.4 Mt
  crude-basis) while united_kingdom, turkey and norway are separate
  nodes consuming another 105.8 Mt. If EIA's OECD Europe aggregate
  includes those three (recollection says yes; check EIA's definition,
  not memory), European crude demand is double counted by ~a fifth.
  The arithmetic fits: the model's 2009/119 obligation for nw + med
  computes to 115.3 Mt, ABOVE Eurostat's 108.6 Mt observed for the
  whole EU-27; subtract the three and it falls to ~89 Mt, under it.
- Measured this session, for the record: `caspian__china__pipe` sits AT
  its recollection ceiling in the baseline (19.92 of 19.92) with 34.16
  Mt/yr of crude on the uncapped overland twin; `russia__europe_nw__pipe`
  at 97.5%. Bill 34,199.98, carry 21,009.20; 83 recollection entries;
  suite green.
- Open bugs: none confirmed; the suspected double count above.


## 2026-09-06 — M56: The sourcing pass — the census, then the hunt (PHASE 12 BEGINS, AND STOPS HERE)

- Shipped: `tools/m56_leverage.py` (+ `snapshots/leverage_census.json`),
  `tools/m56_stage.py` (+ `data/m56_staging/europe.json`),
  `tools/m56_reconcile.py` (+ `data/m56_staging/reconciliation.json`),
  an `--m56` re-screen appended to `tools/m50_screen.py` (M50's own
  screen left byte-identical — it is the record of what M50 saw), and
  the M56 findings memo in `DATA_NOTES.md`. **The dataset is
  untouched**; that is M57's job. Suite green (320 passed, 5 skipped);
  `verify.py --restart` PASS.
- **THE DOUBLE COUNT IS CONFIRMED, and it was the real cause of M50's
  INFEASIBLE verdict.** Two independent EIA documents say so —
  `eia_ieo_appm` (Region 4 OECD Europe's membership, read via pypdf)
  and STEO Table 3a's own footnote (d), **the very table the dataset's
  13.43 Mb/d came from** — both listing Norway, Türkiye and the United
  Kingdom as OECD members. The dataset gives europe_nw + europe_med
  100% of OECD Europe and then gives those three their own consumption
  on top: **European crude demand overstated by 105.8 Mt/yr.** The
  law's arithmetic confirms it a third time: the model's 2009/119
  obligation falls 115.29 → **89.20 Mt** once corrected, against the
  EU's own published minimum of **93.5 Mt** (Eurostat `STK_MIN_CAL`,
  summed over 27 member states) — **4.6% apart from wholly independent
  data**, where the uncorrected figure is 1.23x the real obligation.
  A bug invisible since M1, made legible by asking a sourced law of it.
- **EUROSTAT FETCHED DIRECTLY, closing M50's own failed hunt**, at
  **December 2025 — the dataset's baseline month**, not May 2025:
  emergency stock 107.7 Mt all-oil (crude component 43.7, 40.6%), total
  stock 154.2, the EU's own minimum 93.5, cover ratio **1.15x**. Sweden
  does not report that month and is carried from November, stated.
- **THE MEASURE TRAP, SEVENTH APPEARANCE, resolved by the Directive
  itself.** Annex III(a) verbatim: product stocks enter crude oil
  equivalent at **1.065** (method (b): a narrower list at 1.2); Annex I
  nets imports less **4% naphtha yield**. Four mappings scored against
  the corrected obligation: (i) all-oil 1:1 = 107.7 COMPLIANT; (ii)
  crude only = 43.7 **NON-COMPLIANT**; (iii) **crude oil equivalent =
  111.9 COMPLIANT — RECOMMENDED**; (iv) x0.7587 = 81.7
  **NON-COMPLIANT**. Since the real EU IS compliant, (ii) and (iv) are
  WRONG MAPPINGS rather than findings about Europe — decision 2's rule
  doing exactly the work it was written for. Under (iii): europe_nw
  **67.2**, europe_med **44.7** (60/40, M24's own share), against 12.1
  and 8.1 today — Europe's crude stock **x5.5**, the M24
  strategic-layer-only gap quantified and closed, with a 46.5 Mt
  `commercial` second layer beside it.
- **THE CENSUS OVERTURNED THIS PHASE'S OWN PREDICTION, which is what
  it was built to do.** Every one of the 83 recollection figures
  perturbed ±20% and re-solved **in two worlds** (baseline + the frozen
  2026 Hormuz scenario — the second is not optional, since no tranche
  sits at its bound when nobody is short). **The six remembered
  pipeline ceilings rank 25, 26, 27, 78, 80 and 83 of 83**, worth at
  most 14.93 on a 34,200 bill (0.04%). What is load-bearing is
  remembered **PRODUCTION**: norway **6,829 — 20% of the bill** — then
  argentina 2,955, united_kingdom 2,661, india 2,625, qatar 1,592,
  australia 1,148, then the LNG switchable stop-price at 614 as a
  group. **47 of 83 leaves move the bill by less than 1e-6 in both
  worlds** and are recorded as inert so they are never hunted again —
  including the crude core stop-price (1,000/t, copied to 31 nodes),
  which never binds even as a group. **6 leaves are UNPERTURBABLE**
  (LNG tranche shares must sum to 1) and are rows carrying the loader's
  own message, never a crash.
- **THE CENSUS'S BLIND SPOT, MEASURED WITH ITS OWN PROBE: an absent
  ceiling has no leaf to perturb.** The five overland lanes have
  carried no capacity since M13, so the census cannot see them. Given a
  ceiling at half what they carry: canada__united_states +49.63,
  russia__china +24.67, caspian__china +23.25, and two carrying nothing
  at all. **~97.5 between them, about 3.5x the ~28 the six PIPELINE
  ceilings are worth** — the blind spot is bigger than what the census
  could see. It also explains the paradox in the ranking: **you cannot
  make a pipeline ceiling bite while its overland twin has none.**
  `caspian__china__pipe` is SATURATED in the baseline (19.92 of 19.92)
  yet ±20% on it moves the bill only ±7.17, because the cargo rides the
  uncapped rail beside it.
- **The lanes: one primary source landed.** `caspian__china__pipe`
  **17.5 Mt/yr** from KazTransOil's own press release (fetched
  directly) — BELOW the model's 19.92 and below what the baseline
  pushes through it, so a **re-baseline** under decision 6, not a free
  swap. `russia__china__pipe` **30 Mt/yr** for the Skovorodino–Mohe
  branch against the model's 79.67 (2.7x too high) — but
  SEARCH-SUMMARY tier, so not carried. No overland throughput figure
  was retrieved for any of the five corridors.
- Deferred: the data to M57 and the re-run to M58, per the spec — plus
  the census's own top finding (see the stop below).
- Open bugs: none. **One BUILDLOG discrepancy recorded rather than
  fixed**: the M23 re-run entry (2026-09-01) logs "326 passed, 5
  skipped", but the suite collects **325 tests total** today and the
  test files are BYTE-IDENTICAL at that commit (`test_invariants.py` 97
  defs, `test_shock.py` 57, both at HEAD and 7e94266). 320 + 5 = 325
  accounts for every collected test, so nothing vanished; that entry's
  figure simply does not reproduce. Old entries are never rewritten, so
  the wart stands with its correction here.
- Decisions:
  * **The census measures TWO worlds, not one.** A baseline-only census
    would have ranked every demand stop-price at exactly zero and aimed
    the hunt away from the numbers a shock makes load-bearing. Ranked
    on the larger of the two moves, both reported.
  * **A leaf the loader refuses is a ROW, not a crash** — the mutant
    world comes back with the loader's plain-English message attached.
  * **Groups are measured beside leaves, never mixed into them.** 31
    nodes carrying the same remembered stop-price is ONE decision
    copied 31 times, and its leverage is what happens when it all
    moves.
  * **The Energy Institute Statistical Review was REJECTED as a
    source** even though it would close every missing producer in one
    workbook: its oil-production series is crude+NGL, the M1 measure
    trap exactly. A wrong-measure figure is worse than a remembered
    one.
  * **The UK and Türkiye obligations are NOT carried.** Both rules were
    found (the UK left the Directive at Brexit and sits under the IEA's
    90-day rule discounted 25% for North Sea production; Türkiye holds
    90 days of net imports under Petroleum Market Law No. 5015 Art. 16)
    but only at search-summary tier, because iea.org returned 403 for
    the third phase running. A mandate is not carried without a sourced
    subject.

**M56 STOPS HERE, per the spec's stop clause. The human's ONE question
is the MAPPING** — (iii) crude oil equivalent recommended, (i) all-oil
1:1 the live alternative; (ii) and (iv) are ruled out by the compliance
rule, not by preference. **And one question the spec did not
anticipate**: the census says the phase's second headline (the lanes)
is worth ~125 of bill in total while remembered PRODUCTION figures are
worth thousands — but the one known route to crude-only production by
country (EIA IES) has changed shape and is now a recorded failed hunt.
So the choice is whether M57 proceeds as scoped (Europe + the one
sourced lane) or the phase re-scopes to chase production first.


## 2026-09-06 — M57: The data — Europe's tanks and the lanes enter the world

- Shipped: the M56 haul into `data/world.json` (the demand correction,
  Europe's two sourced store layers, the two 2009/119 obligations, the
  sourced pipeline ceiling, three new source registry entries);
  `tools/m57_decompose.py` + `snapshots/m57_decomposition.json`; three
  new invariant tests; five scorecards regenerated with the pre-M57 set
  archived under `snapshots/pre_m57/` so M58 can measure before against
  after; `snapshots/current.json` re-frozen at **36,296.5862**. Suite
  **323 passed, 5 skipped**; `verify.py --restart` PASS.
- **THE FROZEN-STORE PREDICTION HOLDS TO 5.4e-10.** The spec predicted
  before the data landed that Europe's real tanks would move no flow
  and cost exactly their rent. Measured: 138.1949 Mt added ×
  21.99/t-yr = **3,038.9059 predicted, 3,038.9059 measured**, freight
  delta 0.0000, lanes moved **0**. Multiplying Europe's crude stock by
  5.5 changed nothing about how the world ships oil, and the entire
  cost of the world's real tanks in this model is the rent on them.
  That is also what makes the decomposition trustworthy: with the store
  step provably inert, every flow that moved belongs to the demand
  correction or the pipe.
- **THE DECOMPOSITION, because the three changes push opposite ways**:
  demand correction −946.65 freight (8 lanes); Europe's stores
  +3,038.91 ALL carry (0 lanes); pipeline ceiling +4.35 (2 lanes). Net
  +2,096.60.
- **THE REROUTE, and it demonstrates the M56 finding rather than
  arguing it**: the sourced 17.5 Mt/yr ceiling is below what the
  baseline pushed, so 2.418 Mt moves off `caspian__china__pipe` (19.918
  → 17.500) onto its UNCAPPED overland twin `caspian__china` (34.163 →
  36.581) at a freight cost of +4.35. You cannot make a pipeline
  ceiling bite while its overland twin has none.
- **A REMEMBERED CEILING BECAME LOAD-BEARING — the warning this
  milestone leaves.** The demand correction sends Russian crude east
  that used to go to Europe, and `russia__china__pipe` now runs
  **saturated at 79.673 of 79.673** (was 24.857). That ceiling is a
  RECOLLECTION and M56 measured the sourced ESPO branch at **30 Mt/yr,
  2.7x lower** — so the model pushes crude through a pipe reality could
  not fill. NOT carried, because M56 reached that figure only at
  search-summary tier and a ceiling is not changed on a search summary.
  No invariant fires (only chokepoint saturation is forbidden, not edge
  saturation), so this note is the tripwire. First item on the next
  hunt.
- **WHAT THE DATA MOVED — four consequences, one root cause.** Removing
  105.8 Mt/yr of phantom European crude demand closes the shortage the
  2026 scenario used to produce: crude stops competing for Hormuz and
  LNG takes the freed berth space. (1) The 2026 backtest's residual is
  GONE — unmet 28.76 → **0.0000**, storage erasing 100% of the twin's
  gap against M31's 90.0%, and measured apart the demand correction did
  ALL of it. (2) The LNG asymmetry closed in this scenario WITHOUT the
  tanks growing: crude through the contested months −75.0%, LNG keeping
  10.128 of 28.431 Mt where it kept almost nothing, and **the strait
  total unmoved at 81.3273 Mt, spread 0.00e+00** — now pinned by value,
  a figure that has survived the flat world, the seasons and this
  re-curation. (3) **The ceiling identity's PRECONDITION bit for the
  first time**: under the IEA-wide release Europe's larger stocks give
  it so big an Atlantic-basin draw that it stops pulling cargo through
  Hormuz, the strait falls to 14.6% used in its slackest month and the
  total drops below the ceiling — the condition failing, not the
  identity, and M26's geography finding from the other side.
  `strait_mix` now takes its spread over BINDING cases and names the
  rest. (4) **M40's window-INsensitivity is OVERTURNED**: base 0.17437,
  window −1 month **0.23628**, window +1 month **0.13169**, where M40
  measured no movement at all. Direction coherent (a shorter event does
  less damage, so it takes more fear to justify the same stock); cause
  is that the pre-build is no longer logistics-capped against a gap,
  because there is no gap. Carry sensitivity unchanged in direction.
  The implied fear itself moved **0.10229 → 0.17437**, and the value of
  foresight 38.0910 → **31.5939**.
- Deferred: the re-run and its headline table to M58, per the spec.
- Open bugs: none. The saturated recollection ceiling above is a
  recorded warning, not a bug.
- Decisions:
  * **Two identities GENERALISED, not weakened.** M26's and M36's
    "each channel erases exactly its own volume" were measured where
    the gap always exceeded the authorisation. With the gap now 0.2393
    against a 23.4652 authorisation a release cannot spend itself in
    full — it cannot erase demand already served. The content is that a
    released tonne is neither wasted nor double-counted, which is what
    `min(authorised, gap)` says, and it reduces to the original form
    exactly whenever the gap binds.
  * **One TEST BUG fixed rather than re-pinned**: the fear direction
    test compared the LNG-ONLY seam gain against the ALL-COMMODITY
    unmet erased, which matched only while crude contributed nothing
    over the sampled p range. M40's identity is all-commodity on both
    sides — its own words — and measured that way it is exact:
    **15.4024 against 15.4024, residual 6.0e-14.**
  * **The fear extraction's search GRID was extended** (top 0.2 → 0.5).
    Two of four sensitivity cases had come back `null` — not a finding
    but a bracket too short to contain the answer once the implied p
    rose. A search range that cannot reach the answer reports "no
    answer" and reads like a result.
  * **united_kingdom, turkey and norway FROZEN at their M24 store
    values** rather than re-allocated: they shared the 179 Mbbl OECD
    Europe pool the EU nodes have just left, so recomputing the split
    would hand them a bigger share of a pool whose EU portion is now
    sourced separately — a silent move with no source. They stay on the
    government-agency subject while the EU nodes move to the
    emergency-layer subject, stated rather than hidden.
  * **Switzerland, Iceland and Israel stay INSIDE the EU nodes'
    demand.** OECD Europe covers them and this model has no node for
    them; removing their demand would delete it from the world rather
    than relocate it. Stated on the figure.
  * **`searoute` 1.6.0 was installed to rebuild, and reproduced M7's
    distances EXACTLY** — zero distance leaves changed across the whole
    rebuild, which independently confirms the `computed:searoute@1.6.0`
    provenance label. The builder rightly refuses to run without it
    rather than falling back to estimates.
  * **`oil_annual_mt()` added** so a source that publishes annual
    tonnage (pipeline operators do) keeps its own unit in `original`
    instead of being converted to barrels a day and back. The name
    avoids a pre-existing local `oil_mtyr` inside `build()` that
    shadowed the first attempt — caught immediately by a TypeError.


## 2026-09-06 — M58: The re-run — what the data moved (PHASE 12 COMPLETE)

- Shipped: `tools/m58_rerun.py` + `snapshots/hardening_scorecard.json`
  — every instrument re-run on the hardened world against its pre-M57
  archive, with **the expectation written per row before the number was
  read**; the remaining five scorecards regenerated (seasons, national,
  rolling, and the two already done at M57); the leverage census re-run
  and compared; two standing identities re-verified live; the console
  driven. Suite green; `verify.py --restart` PASS.
- **THE HEADLINE TABLE: 12 rows held, 9 moved as predicted, 0
  unexplained.** Held are the rows a European re-curation must not
  touch and did not — the 2022 release still draws 100% and peaks in
  month 3, the reserve still draws in exactly 4 months, **the US grain
  cycle still troughs in month 8 at an amplitude ratio of 1.0878**,
  2022 is still knowledge-insensitive at exactly 0.0, korea's mandate
  is still 1.1281 Mt binding in 11 months, and the rolling hazard's
  arithmetic prediction is still 0.056945.
- **TWO ROWS CAUGHT THE EXPECTATION OUT, which is the design working.**
  (1) *Crude through the strait* moved where I predicted it would not,
  and the lesson is about the figure: it is a PERCENTAGE OF BASELINE
  and both ends move — the baseline fell 279.944 → 247.593 (Europe buys
  less Gulf crude) and the shocked level 71.944 → 61.816 (the ceiling
  is fixed and LNG took the berth space; 61.816 + 10.128 + 9.383 =
  81.327 exactly). M26's like-with-like rule in a new costume. (2) *The
  cost of the mandate* did NOT move where I predicted it would:
  **89.8595 before and after, difference exactly 0.00e+00**. M54
  measured the mandate's footprint as "perfectly local" WITHIN one
  world; this measures it ACROSS two, and a re-curation that moved a
  fifth of European crude demand left korea's gas mandate costing the
  same to the tenth decimal.
- **THE ROW THE SPEC NAMED IN ADVANCE — the IEA-wide split — moved, and
  it confirms M26 from the other side.** Europe's share of the alliance
  release more than doubles (12.96 → 27.45) with its re-curated stock,
  and **the strait then EMPTIES rather than re-mixing**: total 81.3273
  → 55.6581, slackest month's utilisation 1.0000 → **0.1460**.
  Atlantic-basin stock serves its own region, so enough of it removes
  Europe's pull through Hormuz altogether. The split STAYS DERIVED — no
  source gives the alliance's country allocation and M56 found none.
- **A STORED IDENTITY FOUND EXPIRED, and nothing was checking it.** The
  price referee holds on the hardened world (worst gap **1.406e-09**
  over 73 prices, 0 disagreeing, 0 kinks). **Clock neutrality has
  EXPIRED, not regressed**: M24's precondition was stated as "no store
  may move", and Phase 6 added three CYCLE stores whose purpose is to
  move stock across months, while `collapsed()` strips the seasons too.
  Freight gap 182.3; with seasons removed from both sides still 249.8
  (the cycle stores); the seasons' own contribution −67.5.
  `snapshots/clock_neutrality.json` is M24's record of a property the
  dataset outgrew at Phase 6, it has no direction test, and nothing
  would ever have failed.
- **THE CENSUS RE-RUN, and the naive reading is wrong.** Almost every
  recollection figure got LESS load-bearing — norway's crude production
  6,829 → **213**, a factor of 32 — and that is NOT the data improving.
  The census ranks on the larger effect across two worlds and the 2026
  shock no longer goes short; **shortage was what priced these
  perturbations**. With the gap gone a wrong production figure moves
  freight rather than penalty-priced unserved tonnes. The four LNG
  switchable stop-prices went fully inert for the same reason. Inert
  leaves 47 → 51; **nothing became load-bearing**.
- **THE NEXT HUNT, aimed**: (1) `russia__china__pipe`, saturated in the
  baseline at a recollection ceiling M56 measured 2.7x too high — the
  most urgent unsourced number, promoted by M57's own correction; (2)
  crude production by country on a crude-only measure, whose one known
  route (EIA's international series) changed shape and is a recorded
  failed hunt; (3) **the census's own shocked world**, which must be a
  scenario that still produces a gap or the instrument will keep
  under-ranking everything that only bites under scarcity.
- **Driven live**: europe_nw's panel shows TWO store layers where it
  showed one — `emergency` 67.1 Mt carrying "mandate 90 days of net
  imports = 52.05 Mt · eurlex_2009_119 · data" (the M55 format on a
  European store for the first time) and `commercial` 27.9 Mt beside
  it — with **months of cover reading 3.3 where M24 measured 0.5**, the
  strategic-layer caveat closed on screen. The 2026 timed scenario
  through `/api/shock`: bill 36,296.6 → 38,648.9, shortage after 0.
  Zero console errors.
- Deferred: nothing. The deferred list carried to Phase 13 below.
- Open bugs: none.
- Decisions:
  * **The plateau classifier now separates LAW from DREAD.** Written at
    M48, before obligations existed, it counted any flat store-month as
    a fear-held plateau — so korea's mandated floor put ten of them in
    the FEARLESS baseline, a contradiction in terms, caught by the test
    that says so. A store flat AT its obligation level is now counted
    apart. It is the M51 attribution rule (whose bound owns which dual)
    applied to the plateau classifier.
  * **The rolling scorecard's fearless baseline is no longer EMPTY**,
    and that is a milestone boundary rather than a regression: M53
    deliberately left this instrument on Phase 10's unmandated numbers
    and the Phase 12 spec asked M58 to re-run it, so it is seeing
    korea's mandate for the first time. The fearless world now holds
    exactly the legal minimum, 1.1281 Mt — M54's "law is a floor, not a
    level", arriving in the rolling instrument.
  * **`snapshots/pre_m57/` is kept, not cleaned up.** It is the phase's
    before-measurement and the only thing that makes the headline table
    checkable later.

**PHASE 12 IS COMPLETE (M56–M58 all committed, 2026-09-06), and it
STOPS HERE for the human's confirmation before Phase 13.**


## 2026-09-07 — M58.5: The ESPO ceiling — the recollection was the wrong pipe

- Shipped: `russia__china__pipe` re-ceilinged **79.6726 → 30.0 Mt/yr**
  from `gem_espo_2026`, retrieved and read this session; a source
  registry entry stating its tier on its face; four pins re-pinned with
  reasoning; `snapshots/current.json` re-frozen at **36,327.3832**;
  every scorecard regenerated. Suite green; `verify.py --restart` PASS.
  A decimal milestone after a completed phase, at the human's "fix
  russia__china__pipe next" — the first item on M58's own hunt list.
- **THE REMEMBERED NUMBER WAS A DIFFERENT PIPE, which is why it was 2.7x
  out.** 79.67 Mt/yr is almost exactly **80 mtpa, the ESPO TRUNK's
  phase-I capacity** (Tayshet–Skovorodino, inside Russia) — and that
  trunk feeds BOTH the China spur AND the Pacific port at Kozmino, from
  which crude leaves BY SEA. The recollection took the trunk's
  throughput and called it "ESPO-scale overland crude capacity", so the
  model let the whole ESPO system reach China overland. The pipe that
  actually crosses the border is the **Skovorodino–Mohe spur: 30 mtpa,
  63 km, Transneft, operated by Transneft-Vostok, Operating**. The
  companion page corroborates the structure: trunk 80 mtpa phase I / 50
  phase II, and the two Chinese-side lines 15 mtpa (2011) + 15 (2018),
  summing to the same 30.
- **THE TIER IS STATED, not dressed up.** Global Energy Monitor is a
  documented secondary database, fetched and read directly, citing
  energybase.ru and S&P Global Commodity Insights. Transneft's own
  pages were not retrieved. Materially better than the search-summary
  tier that kept this figure out at M56 — a named entry with named
  citations, consulted — and labelled as exactly that.
- **WHY 30 AND NOT 40, a graph argument rather than a geological one.**
  Russia also pipes ~10 Mt/yr to China in TRANSIT THROUGH KAZAKHSTAN,
  real Russia-to-China pipeline flow. Not carried: that crude rides the
  Atasu–Alashankou line, capped separately at 17.5 since M57, and there
  is no `russia → caspian` edge to carry it. **30 + 17.5 = 47.5 matches
  reality's direct-plus-shared total; 40 + 17.5 would invent ten
  million tonnes a year of capacity the ground does not have.** Out of
  scope, said on the entry.
- **WHAT IT MOVED: bill 36,296.5862 → 36,327.3832** (+30.7970,
  +0.085%), **all freight — the carrying charge moved by 0.0000**, no
  store having been touched. Eight lanes moved and every quantity in
  the chain is 49.673 or its partner: the crude that can no longer
  reach China overland goes WEST (`russia__europe_nw__pipe` 18.042 →
  67.714, +49.673 exactly), and the West African and Qatari cargoes it
  displaces in Europe sail east to China (`qatar__china` 7.390 →
  53.400, `west_africa__europe_nw` 50.093 → 0.420). The whole cost of
  that re-sorting is 30.80, which is why a ceiling this wrong survived
  so long: the alternatives existed and were barely dearer.
- **M58'S WARNING IS DISCHARGED — both binding pipelines are now
  SOURCED.** `caspian__china__pipe` 17.500/17.500 (`kaztransoil_2026`)
  and `russia__china__pipe` 30.000/30.000 (`gem_espo_2026`) are the two
  saturated lanes, and no recollection ceiling binds the baseline any
  more. **The new top of the hunt is `russia__europe_nw__pipe`**, which
  this very reroute pushed from 24% to **90.7%** of its recollection
  ceiling (the residual Druzhba/Baltic figure). Fixing one wrong pipe
  moved the load onto the next unsourced one, which is what a hunt list
  is for.
- **NO DIRECTION TEST FAILED.** Every backtest's finding survived: the
  strait ceiling identity, the grain cycle, the mandate's cost and
  floor, the value of foresight, the implied fear, the rolling hazard.
  Four pins moved and all four are the same arithmetic — the freight
  half rose by 30.80 and the documentary dual split moved with it, the
  invariant sum landing on **983.2133 for the sixth dataset running**.
  Baseline feeds itself; no chokepoint saturates.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **A capacity correction is carried at the tier that is actually
    available, with the tier named** — the M56 rule ("a ceiling is not
    changed on a search summary") is satisfied by a consulted database
    with citations, not only by an operator page. What the rule forbids
    is an unlabelled figure, not a secondary one.
  * **The Kazakhstan transit is refused for a modelling reason, not a
    sourcing one**, and the distinction is written at the entry so the
    next person does not "complete" the figure to 40.


## 2026-09-07 — M58.6: The Druzhba ceilings — the same trap, a second time

- Shipped: `russia__europe_nw__pipe` **74.693 → 49.8** and
  `russia__ukraine__pipe` **14.9386 → 16.7**, both from
  `gem_druzhba_2026`, fetched and read this session; the registry entry
  states its tier; four pins re-pinned; `snapshots/current.json`
  re-frozen at **36,335.4518**; every scorecard regenerated. Suite
  green; `verify.py --restart` PASS.
- **THE BALTIC SYSTEM RUNS TO TANKER TERMINALS, NOT INTO EUROPE — and
  the old note confessed it.** "Residual Druzhba/BALTIC crude capacity"
  folded the Baltic Pipeline System into a pipeline-to-Europe ceiling,
  but BPS terminates at the maritime terminals at Primorsk (BPS-1) and
  Ust-Luga (BPS-2), where crude is loaded onto ships. **That is exactly
  the ESPO/Kozmino error of M58.5, wearing different geography**: a
  pipeline-to-PORT counted as a pipeline-to-DESTINATION. Both times the
  model let crude reach a customer overland that reality sends by sea,
  and both times an uncapped SEA lane to that same customer was sitting
  right beside the inflated pipe. **Two independent recollections, the
  same mistake, both found by the same diagnostic — a remembered
  ceiling that saturates under a corrected baseline.** That is a
  pattern, and it is the argument for keeping the leverage census as a
  standing instrument.
- **What actually pipes west**: Druzhba's NORTHERN branch (Belarus →
  Poland → Germany) at **49.8 mtpa** and its SOUTHERN branch (Belarus →
  Ukraine → Hungary, Slovakia, Czechia) at **16.7**, against 1.2–1.4
  million b/d for the system as a whole — 49.8 + 16.7 = 66.5 sits
  inside that band, which is the internal check. **Both branches taken
  from one sourced sentence**: the human asked for the Europe pipe, and
  sourcing one branch of a pipeline while leaving the other remembered
  would make the system inconsistent for no reason. The Ukraine change
  is a RELAXATION and binds nothing.
- **WHAT IT MOVED: bill 36,327.3832 → 36,335.4518** (+8.0686,
  +0.022%), **all freight; carrying charge −0.0000**, no store touched.
  Nine lanes, 17.914 Mt: the Russian crude that can no longer pipe west
  **sails east to Japan** (russia__japan 212.323 → 230.237) and West
  African cargo returns to northwest Europe (0.420 → 18.334) — the
  reverse of M58.5's swap, because the two corrections push in opposite
  directions on the same customer.
- **EVERY BINDING PIPELINE IN THE MODEL IS NOW SOURCED.** Three
  ceilings bind the baseline — `caspian__china__pipe` 17.500/17.500
  (`kaztransoil_2026`), `russia__china__pipe` 30.000/30.000
  (`gem_espo_2026`), `russia__europe_nw__pipe` 49.800/49.800
  (`gem_druzhba_2026`) — and all three are published figures. The two
  remaining recollection ceilings run at 61.2% and 35.6% and bind
  nothing. **M58's warning is fully discharged and has no successor:
  this is the first time since the model gained pipelines that no
  unsourced ceiling constrains the undisturbed world.**
- **THE HONEST LIMITS, both recorded rather than implied.** (1) The
  five UNCAPPED OVERLAND lanes are untouched and still matter more —
  M56 measured them at ~3.5x the six pipeline ceilings, and no
  throughput figure has been retrieved for any. What changed here is
  which numbers BIND, not which are MISSING. (2) A ceiling at its own
  capacity is not a forecast of trade: Druzhba north runs full because
  this baseline is an UNSANCTIONED world (the 2022 embargo is a
  scenario, not the base case), so the model pipes far more Russian
  crude west than reality has since 2022. That was true before and
  remains true; the ceiling is now the right ceiling, which is a
  different claim.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **Both branches of one pipeline were taken together**, slightly
    beyond the literal request, because they come from the same sourced
    sentence and splitting them would leave the Druzhba system
    half-remembered. Flagged rather than done quietly.
  * **The pipeline-to-port confusion is now a NAMED failure mode** —
    twice seen, both times in a recollection whose note mentioned the
    port system by name. The next capacity hunt should check the
    endpoint before the number: a pipeline that ends at a berth belongs
    on a sea lane.
  * **A STORED FINDING WAS RETIRED, not just a pin moved.** The 2022
    scorecard's carry bisection stopped bracketing, and chasing it
    showed the bisection had been bisecting a TIE: at zero carry the US
    crude dual is 5.5500 in all twelve months, every step exactly
    +0.0000, in the pre-M58.5 world and this one alike. With no carry
    and a flat price path every drawdown schedule is equally cheap, so
    M25's "at zero carry the peak lands on month 6, the month reality
    peaked" was the TIE-BREAK speaking — the M18 layout-shift warning
    arriving inside a stored finding rather than a flow list. M25's
    PRIMARY diagnosis is untouched (no month-on-month rise covers the
    1.8325/t-month carry; the verdict string is identical before and
    after). `carry_bisection()` now measures the degeneracy and refuses
    to read a flip off a tie; the test asserts the degeneracy, so a
    zero-carry path that ever stops being flat is itself a finding.


## 2026-09-07 — M58.7: The BTC ceiling — this recollection was right

- Shipped: `caspian__turkey__pipe` moved from `recollection` to
  `azmoe_btc_2026` **with its value unchanged at 1.2 million b/d
  (59.7544 Mt/yr)**; a registry entry; `snapshots/current.json`
  re-frozen. Suite green (323 passed, 5 skipped); `verify.py --restart`
  PASS. **No scorecard needed regenerating** — see below.
- **THE RECOLLECTION WAS RIGHT, and saying so is the point.**
  Azerbaijan's Ministry of Energy gives Baku-Tbilisi-Ceyhan at **1.2
  million barrels per day**, 1,768 km through three countries, in
  operation since 13 July 2006 — the figure the recollection carried.
  **TIER: a government primary source, fetched and read directly**, the
  best of the M58.5-M58.7 sequence (bp operates two of the three
  sections and its own BTC page returned HTTP 403; the ministry
  answered).
- **IT DOES NOT REPEAT THE PORT ERROR, and the distinction is the
  reusable part.** BTC ends at the Ceyhan MARINE TERMINAL, so after two
  pipeline-to-port mistakes the worry was obvious. But ESPO and the
  Baltic system were wrong because those pipes ran to ports **in the
  EXPORTING country** — Kozmino and Primorsk are Russian, and crude
  leaving them sails to a customer the model was letting it reach
  overland. BTC genuinely CROSSES INTO Türkiye: the destination node IS
  the country the pipe arrives in, and crude carrying on from Ceyhan
  leaves over Türkiye's own sea lanes. **The next capacity hunt's test
  is not "does it end at a port" but "is the port in the DESTINATION
  country or the ORIGIN's".**
- **WHAT IT MOVED: NOTHING, and that is the measurement.** Total system
  cost 36,335.4518 → 36,335.4518 (+0.0000); the snapshot diff reports
  **"no change"** for flows, flows by month, unmet, stock, determinate
  prices, shortages, production used, capacities and utilizations. Only
  the provenance census moved: recollection **79 → 78**,
  `azmoe_btc_2026` 0 → 1. The dataset hash changed because a source
  label and a note did; not one number did.
- **THE PIPELINE LEDGER IS CLOSED: six of seven ceilings are now
  sourced.** Three bind the baseline and all three are published
  figures (`gem_espo_2026`, `kaztransoil_2026`, `gem_druzhba_2026`);
  BTC at 61.2% and the Druzhba south branch at 30.3% are sourced and
  slack; `uae__oman__pipe` was already `eia_hormuz`. The single
  remaining recollection is `canada__united_states__pipe`, an aggregate
  cross-border figure running at 35.6% and binding nothing.
- **THE BASE RATE, which is the useful part.** Three remembered
  ceilings examined in sequence, each promoted by the same diagnostic:
  **ESPO badly wrong (2.7x), Druzhba/Baltic badly wrong (1.5x), BTC
  right to the digit.** Two of three wrong and **both wrong ones failed
  the same way**. That is not a reason to distrust every remembered
  figure equally — it is a reason to check ENDPOINTS first, and a
  reason to record when a figure checks out, which is what keeps the
  recollection tier meaningful rather than merely pejorative.
- Deferred: nothing.
- Open bugs: none.
- Decisions:
  * **The GRADE CAVEAT is stated and deliberately not acted on.** BTC
    carries Azeri Light and Shah Deniz condensate, both lighter than
    the 7.33 bbl/t global factor, so 59.7544 Mt/yr is ~3% high as a
    tonnage. Left on the standard factor: the conversion note already
    documents the grade spread (Brent 7.52, Dubai 7.20), a bespoke
    factor for one lane would break the comparability of every other
    figure, and the lane binds nothing so the 3% changes no answer.
  * **A tier-only change still gets the full ritual** — rebuild,
    snapshot diff, re-freeze, full suite — because the claim being made
    is precisely that nothing moved, and that claim has to be measured
    rather than asserted.


## 2026-09-07 — M58.8: The Canada-US ceiling, and the pipeline ledger closes

- Shipped: `canada__united_states__pipe` **4.0 → 4.121 million b/d**
  (199.1814 → 205.2067 Mt/yr) from `cer_pipelines_2026`, the Canada
  Energy Regulator's own pipeline profiles fetched one page per line;
  a registry entry; `snapshots/current.json` re-frozen. Suite green
  (323 passed, 5 skipped); `verify.py --restart` PASS. No scorecard
  regeneration needed — the solve is bit-identical.
- **THE ENDPOINT TEST PAID OFF A THIRD TIME, this time by saying what
  to LEAVE OUT.** Canada's total takeaway from the WCSB is ~5.22
  million b/d, and reaching for that would have repeated M58.5/M58.6's
  error in its purest form: **Trans Mountain's 890 Mb/d runs to the BC
  coast** — the Westridge MARINE TERMINAL and the Burnaby refinery — so
  most of it never crosses into the US. A pipeline-to-port in the
  ORIGIN country, exactly as Kozmino and Primorsk were. The ceiling is
  instead the CER's nameplate figures for the lines that DO cross:
  **Enbridge Mainline ex-Gretna 3.220 + Keystone 0.591 + Express 0.310
  = 4.121 MMb/d.**
- **DELIBERATELY EXCLUDED**: Trans Mountain's Puget Sound spur to the
  Washington refineries, which does cross the border and is worth ~240
  Mb/d — but the CER does not publish its capacity in text and the
  figure reached only search-summary tier, so the M56 rule holds. The
  omission makes the ceiling **conservative by ~6%** on a lane running
  at 35%, changing no answer.
- **The recollection was roughly right AND its endpoints were right**:
  4.0 against a sourced 4.121, 3% low, and well below the 5.22 the port
  error would have produced.
- **WHAT IT MOVED: NOTHING.** Total cost 36,335.4518 → 36,335.4518
  (+0.0000); the snapshot diff reports "no change" for flows, monthly
  flows, unmet, stock, determinate prices, shortages, production used
  and utilizations. Raising a ceiling on a slack lane cannot move
  anything. Census: recollection **78 → 77**.
- **THE PIPELINE LEDGER IS CLOSED: ZERO recollection pipeline ceilings
  remain.** All seven are published figures, and the three that bind
  the baseline are sourced. Recollection leaves across the dataset:
  **83 at M56 → 77**.
- **THE SEQUENCE'S BASE RATE** (four ceilings, each promoted by the
  same diagnostic): ESPO **badly wrong** (2.7x, the trunk not the
  branch); Druzhba/Baltic **badly wrong** (1.5x, a tanker terminal
  folded in); BTC **right**; Canada-US **roughly right** (3% low). Two
  of four badly wrong, **both failing the same way**. The reusable rule
  is not "remembered figures are wrong" but **check the endpoint before
  the number** — specifically, *is the port at the end of this pipe in
  the DESTINATION country or the ORIGIN's?* Kozmino and Primorsk are
  Russian and both ceilings including them were inflated; Ceyhan is
  Turkish and BTC was fine; Westridge is Canadian and the recollection
  that left it out was fine too.
- Deferred: nothing. **The five UNCAPPED OVERLAND lanes are untouched
  and remain the larger gap** — M56 measured them at ~3.5x the pipeline
  ceilings' worth and no throughput figure has been retrieved for any.
  This sequence changed which ceilings are SOURCED, not which are
  MISSING.
- Open bugs: none.
- Decisions:
  * **AN INSTRUMENT LIMITATION RECORDED, not fixed mid-sequence**: the
    snapshot diff's `capacities` map is built from the utilizations
    record, which covers CHOKEPOINTS only — so an EDGE ceiling change
    is invisible to it by construction, showing up only in the dataset
    hash and the provenance census. Pre-existing scope, not introduced
    here, and it hid nothing across M58.5-M58.8 because those ceilings'
    FLOW consequences were tracked in full. Recorded because three of
    those four milestones changed an edge ceiling and a reader of
    "capacities: no change" should know what it covers.
  * **The Puget Sound spur is left out rather than estimated.** A
    ceiling conservative by a known, stated 6% is worth more than one
    completed from a search summary.


## 2026-09-07 — M58.9: The overland lanes — one capped of five, and what that taught

- Shipped: `caspian__china` capped at **28.0 Mt/yr** from
  `timesca_kz_rail_2026` (fetched directly) — the FIRST overland lane in
  the dataset to carry a ceiling; `OVERLAND_CAPACITY` in the builder;
  four pins re-pinned; `snapshots/current.json` re-frozen at
  **36,356.1384**. Suite green (323 passed, 5 skipped); `verify.py
  --restart` PASS. **The solve moved, so this is a re-baseline.**
- **THE CAP BINDS IMMEDIATELY, AND THE LANE IT CAPS WAS PHYSICALLY
  IMPOSSIBLE.** `caspian__china` was carrying **48.5 Mt of crude and
  grain alone** against a corridor whose entire rail freight of ALL
  commodities is 28 Mt — the model moved more of two commodities over
  Kazakhstan-China rail than the corridor moves of everything.
- **AND THE CARGO WENT STRAIGHT ONTO THE NEXT UNCAPPED LANE.** Every
  tonne squeezed off reappeared on `caspian__europe_med` (0.000 →
  **20.498**), which has no ceiling. Bill +20.69, all freight. **So the
  implausibility MOVED rather than reduced**: 20.5 Mt of crude now sits
  on the Middle Corridor, which moved ~5 Mt of all cargo in 2025 and
  1.7 Mt of oil. The model is not more accurate overall — it is wrong in
  a different place, with a sourced ceiling where there was none and the
  next problem visible instead of latent.
- **THIS IS M56 ONE LEVEL UP.** M56: you cannot make a pipeline ceiling
  bite while its overland twin has none. M58.9: the same holds among the
  overland lanes themselves — **they must be capped as a SET, or the
  uncapped ones absorb the overflow.**
- **WHY ONLY ONE — the rule held.** Corridor figures were found for all
  five; only Kazakhstan-China's survived a DIRECT fetch, and a ceiling
  is not set from a search summary (the rule applied four times running
  in M58.5-M58.8). The interesting refusal is `canada__united_states`:
  the CER's 1.2 MMb/d is a government primary source fetched directly,
  but it is the capacity to load CRUDE onto rail and that lane's traffic
  is **GRAIN** (28.0 Mt of it). A perfectly sourced number for the wrong
  commodity is not a ceiling. Failed fetches recorded: railfreight.com
  (403, twice), portseurope.com (403), Kazakhstan Temir Zholy (403).
- **THE SHARE PROBLEM, stated and not solved.** A rail corridor's
  capacity covers ALL freight and this model carries three commodities —
  exactly what M8 met at the chokepoints and answered with
  `capacity_real x modelled_share`. **No sourced commodity split was
  found for any corridor**, so the share is **1.0**: crude and grain may
  use the whole corridor, which OVERSTATES their access (reality moves
  Kazakh crude to China by pipeline, not rail) and is written at the
  edge rather than hidden. Narrowing it is a curation decision for the
  human, as M8's shares were.
- Deferred: nothing.
- **OPEN PROBLEM (logged the moment it appeared, not deferred): the
  overland system is NOT BOUNDED.** Four of five lanes remain uncapped
  and `caspian__europe_med` now carries 20.498 Mt of crude on a corridor
  moving ~5 Mt of everything — a flow M58.9 itself created by capping
  its neighbour. **The single ceiling achieves less than it appears
  to**, and no overland result should be relied on until the set is
  complete. What would close it: a directly-fetched capacity for the
  Middle Corridor, the Russia-China rail crossings, and Canada-US
  grain-by-rail.
- Decisions:
  * **A partial cap was SHIPPED rather than reverted.** The 28 Mt
    ceiling is sourced and correct; removing correct information because
    other information is missing would be worse, and the displacement it
    exposed is information rather than damage. But it is logged as an
    open problem, not presented as a fix.
  * **`OVERLAND_CAPACITY` is a table keyed by edge id**, so each
    remaining lane is one sourced figure away from a ceiling — no
    further builder or engine work is needed.


## 2026-09-08 — M58.9 REVERTED: a partial cap is a different error, not a partial fix

- Shipped: the M58.9 overland ceiling is **out of the dataset**.
  `caspian__china` is uncapped again; `data/world.json` is
  **byte-identical to its M58.8 state** (zero numeric leaves differing,
  hash back to 95f97041731a); the four pins are back to their M58.8
  values; `snapshots/current.json` re-frozen at **36,335.4518**. Suite
  green (323 passed, 5 skipped); `verify.py --restart` PASS. **No
  scorecard regeneration needed** — the world is the one they were all
  generated against.
- **THE HUMAN CALLED IT, AND THE CALL WAS RIGHT.** M58.9 shipped the
  partial cap arguing that the 28 Mt figure is sourced and correct, so
  removing correct information because other information is missing
  would be worse. **That argument was wrong.** A ceiling is not a fact
  standing on its own — **it is a constraint whose effect is decided by
  what sits beside it.** With four neighbours uncapped, the sourced
  ceiling did not bound the system; it relocated 20.5 Mt of crude onto
  the Middle Corridor, a route moving ~5 Mt of everything. The dataset
  then asserted a flow no source supports, **in its own undisturbed
  baseline**, and every backtest would have measured against it.
  **A partial cap is not a partial fix — it is a different error**, and
  one the project would have carried through every scenario until the
  set was completed.
- **WHAT SURVIVES THE REVERT**, all of it still true: the sourced figure
  (Dostyk-Alashankou 20 Mt/yr; with Khorgos-Altynkol 28 Mt/yr combined)
  held in `OVERLAND_CAPACITY`'s comment, wired into nothing and ready;
  the measurement that made the case (`caspian__china` carries **48.5 Mt
  of crude and grain against a corridor moving 28 Mt of everything** —
  the lane is physically impossible and remains so); **the structural
  finding, which is the real deliverable and is unaffected — the
  overland lanes must be capped as a SET, because an uncapped neighbour
  absorbs whatever a capped one sheds** (M56's pipeline-vs-overland-twin
  result, one level up); the share problem and M8's
  `capacity_real x modelled_share` as its answer; and the failed hunts
  (railfreight.com 403 twice, portseurope.com 403, Kazakhstan Temir
  Zholy 403) plus the near-miss worth remembering — the CER's
  directly-fetched 1.2 MMb/d is CRUDE rail loading capacity and
  `canada__united_states` carries GRAIN, so a perfectly sourced number
  can still be the wrong number.
- Deferred: **capping the overland lanes, as ONE milestone that sources
  all five and re-baselines once.** Not five milestones that each move
  the problem along by a lane.
- **Open problem, restored to its M56 statement**: five uncapped
  overland lanes, measured at ~3.5x the pipeline ceilings' worth, the
  largest known gap in the dataset. The M58.9-created flow is gone with
  the revert.
- Open bugs: none.
- Decisions:
  * **A sourced figure is not automatically shippable.** M58.5-M58.8
    established that a ceiling needs a source; M58.9 and this revert add
    the other half — **a ceiling also needs its neighbours.** Sourcing
    is necessary and not sufficient.
  * **The revert kept the DOCUMENTATION and dropped only the DATA.**
    The M58.9 memo stands in `DATA_NOTES.md` with a revert section
    appended, because the findings cost real work and none of them
    depended on the cap being live.
  * **The orphaned source registry entry was removed** along with the
    figure it backed, so the provenance census cannot count a source
    nothing uses. The figure itself lives in the builder's comment,
    which is the M50/M56 "staged, wired into nothing" pattern.


## 2026-09-08 — M59: The overland lanes, capped as a set

- Shipped: ceilings on **all five overland lanes** — caspian__china
  28.0, caspian__turkey 5.0, caspian__europe_med 37.3, russia__china
  43.9, canada__united_states 98.6544 Mt/yr — every figure fetched and
  read directly, eight source registry entries stating their tiers,
  `OVERLAND_CAPACITY` wired in; `snapshots/current.json` re-frozen at
  **36,356.2599**; every scorecard regenerated with the pre-M59 set
  archived under `snapshots/pre_m59/`. Suite green (323 passed, 5 skipped); `verify.py
  --restart` PASS. **This is the milestone the M58.9 revert asked for:
  one pass that sources all five and re-baselines once.**
- **TWELVE CEILINGS, ZERO RECOLLECTIONS.** Seven pipelines (M58.5–M58.8)
  and five overland corridors (this) now bound the model's overland
  network, and not one is remembered. Three of the five new ones are at
  GOVERNMENT tier (Azerbaijan's transport council for BTK; Georgia's
  investment agency plus Azerbaijan's energy ministry for the Georgian
  corridor; Canada's regulator plus its statistical agency for the
  Canada–US lane); the other two are named publications consulted
  directly. The rule that kept four lanes uncapped at M58.9 — no ceiling
  from a search summary — held; the hunt went further.
- **THE SAME FLOWS AS M58.9, AND A DIFFERENT CLAIM.** Bill +20.81 (all
  but 0.78 freight), nine lanes, 41.3 Mt rerouted — and the overflow
  lands where it landed at M58.9: 20.6 Mt of Caspian crude leaves the
  Kazakhstan–China rail corridor and goes west through Georgia. What
  changed is what the dataset ASSERTS about that flow. At M58.9 it sat
  on an infinite lane, which the revert rightly called a different
  error. Now it sits at **55% of a sourced 37.3 Mt** and every lane it
  could spill onto is bounded too. **The system is bounded.** Whether
  20.6 Mt of Caspian crude WOULD transit Georgia is economics the LP
  answers by cost; whether it COULD is physics the dataset now answers
  with a source.
- **THE LANE THAT BINDS IS THE ONE THAT WAS PHYSICALLY IMPOSSIBLE.**
  caspian__china wanted 48.5 Mt of crude and grain through a corridor
  that moves 28 Mt of everything; it now carries 16.0 + 12.0 exactly at
  its ceiling, and the pipe beside it (17.5) is saturated too — the
  Kazakhstan–China border binds in both modes, both sourced.
- **THE PORT TRAP, IN A RAIL COSTUME.** RZD's 174 Mt "on connections
  with China" (Interfax, fetched directly, the operator's own figure)
  was REFUSED: RZD's own Q1 release counts traffic "through our railway
  border crossings AND PORTS", so it includes crude and coal railed to
  Kozmino and Vostochny that then SAIL to China — M58.5's ESPO-trunk
  error in a railway uniform. Carried instead: 43.9 Mt through the
  border crossings (2023), a quarter of it. **The endpoint test has now
  fired three times across M58.5–M59 and been avoided twice; it is a
  rule.**
- **THE SUBJECT TRAP, RESOLVED.** M58.9 refused the CER's 1.2 MMb/d
  crude rail loading capacity because canada__united_states carries
  GRAIN. M59 uses it correctly, as the crude half of a COMMODITY-MATCHED
  ceiling paired with Statistics Canada's 2025 grain rail loadings
  (31.1 wheat + 7.8 other cereals = 38.9). The one lane where the share
  problem does not arise.
- **THE SHARE PROBLEM, stated on four edges.** No sourced commodity
  split exists for any corridor, so four ceilings carry share 1.0 —
  crude and grain may use the whole corridor — which OVERSTATES their
  access and is written at each edge. M8's `capacity_real x
  modelled_share` is the pattern that would narrow it; that is a
  curation decision for the human, as M8's shares were.
- **THE HONEST LIMITS, all on the edges**: caspian__china is likely
  STALE LOW (28 fetched; ~32 observed 2025 and a +40% Dostyk upgrade
  reported, neither reachable) and over-constrains that lane by up to a
  quarter; russia__china is CONSERVATIVE the other way (2023 observed,
  with the Amur bridge designed for 20 Mt/yr and moving 3); Georgian
  Railway's "around 30" is approximate; Baku–Supsa was commercially idle
  in the baseline year and is carried as physical capacity; Canada's
  grain figure is loadings to ALL destinations and bounds the US-bound
  share very generously.
- **A CLEAN FINDING MOVED, and the probe says why.** M36's "2022 is
  knowledge-insensitive TO THE DIGIT" — 0.0000 at every milestone since
  — reads **0.0578** after the ceilings, far above tie-break noise, so it
  was chased. Before M59 no overland lane was at its ceiling in any
  month and the foresight and announced-at-onset plans were IDENTICAL
  cell for cell; after, **33 lane-months bind** (caspian__china every
  month, canada__united_states in month 1 as a seasonal grain spike hits
  98.65) and the plans differ in exactly THREE grain cells — 2.97 Mt
  annualised swapped between two near-tied grain routes, which the
  announcement date resolves differently. **The substance of M36
  survives and the test now asserts it directly**: unmet is zero under
  both calendars and the reserve draws the identical volume on the
  identical schedule. A no-scarcity event still gives foresight nothing
  to do WITH THE RESERVE; a binding rail ceiling puts a tiny price on
  grain TIMING. The direction test is re-pinned to the measured 0.0578
  with a write-up and gains three reserve-behaviour assertions.
- **Pins re-pinned with reasoning in place** (the M31/M53 pattern), all
  the same arithmetic: Suez freight 12,295.7 → 12,308.1 and the 2022
  bill 44,913.4 → 44,934.2 (the ceilings' +20.8), the M3.5 documentary
  dual split (sum still **983.2133, the seventh dataset running**), the
  foresight direction test (above), and **the 2022 release's marginal
  producer, kuwait → iraq**: with 20.6 Mt of Caspian crude arriving in
  europe_med through Georgia, the Gulf suppliers re-sort at Europe's
  margin — iraq −1.527 → −8.325, kuwait −15.487 → out of the top four,
  **russia enters at −6.300** — and the release stands in for Iraq's
  barrel once more, as at M25. Displaced equals drawn exactly, 24.5566,
  on both worlds.
- Deferred: nothing.
- Open bugs: none. The M58.9 open problem ("the overland system is not
  bounded") is CLOSED.
- Decisions:
  * **The revert's condition was the right one, and it was met before
    a single ceiling went back in.** All five landed at direct-fetch
    tier or none would have.
  * **Observed throughput is an acceptable ceiling basis for a rail
    corridor** — `observed_peak`, the same label the chokepoints carry —
    when no nameplate exists, stated as such and made conservative by
    the design capacity of any link known to be under-used.
  * **A sum of commodity-specific maxima is a valid single-number
    ceiling** for a lane carrying those commodities, and is preferred
    to a corridor total wherever both halves can be sourced.


## 2026-09-08 — Phase 13 scoped: the nation as chooser (no milestone; spec drafted, awaiting the human's answers)

- The human chose Phase 13 from a four-option hand (over duration
  surprise and discovery lags, data hardening round 4, and a
  housekeeping-first pause): **NATIONAL STOCKPILES — M40's owned
  failure, carried on the deferred list since Phase 10 as "the most
  load-bearing gap", where Phase 10 "conceded location to keep
  quantity".** Draft: `chokepoint_phase13_kickoff.md` (M60 probe / M61
  mechanism / M62 backtest / M63 console). **Adversarial review pass
  applied NINE unconditional fixes and four answered questions into
  `chokepoint_phase13_kickoff_r2.md`; build from the r2** (the Phase 10
  and Phase 12 pattern). The plain `chokepoint_phase13_kickoff.md` is
  the pre-review draft, kept for the record.
- **THE REVIEW'S MOST SERIOUS CATCH WAS A PROVENANCE FABRICATION IN THE
  SPEC ITSELF.** The draft told the builder that a terminal's reload
  capability "is a physical fact with a published answer (GIIGNL,
  already parsed whole at M31)". **Nothing in `DATA_NOTES.md` or
  `tools/m28_giignl_tanks.py` records reload or send-out capability
  ever being retrieved** — GIIGNL was parsed at M28 for TANK CAPACITY,
  and the repo's only send-out mention is a node-placement rationale.
  That is M58.5's error committed in a spec instead of a dataset:
  assuming a document contains a figure because it plausibly should.
  The r2 states it as a hypothesis with its own hunt and a stop clause,
  and says the rule is not written with invented values if the hunt
  comes back empty. **A second instance of the same class — asserting
  ordinals the log does not support ("the referee for the sixth time",
  "fifth phase running", where the log's last recorded counts are the
  FIFTH at M29 and "the fourth phase running" at M47) — was caught in
  the draft and then caught AGAIN in the mandatory self-verification
  pass, having been missed on the first sweep.** Worth keeping: finding
  the class is not the same as fixing every instance of it.
- **The other seven unconditional fixes**: the determinacy probe as
  drafted would have edited M3.5's squared-index tie-break weights,
  which `CLAUDE.md` protects by name — replaced with two non-invasive
  tests, the better one quantitative (pin the precaution into japan's
  tank with a temporary floor and measure the cost penalty; ~0 proves
  indifference as a number); the reusable instruments are now named
  (`tools/m40_fear.py`'s `extract_implied_p()` / `hedge()` /
  `jp_seam()` / `world_seam()` / `BRANCH_MONTH = 3`, and
  `tools/hormuz_2026.py:zero_storage()`, which REMOVES stores per M26's
  arithmetic) so the agent neither rebuilds them nor repeats the
  zero-vs-remove trap; the home-discharge inequality's right-hand side
  is pinned to `Node.consumption_in` (the PERIOD value — the annual
  scalar would build a constraint twelve times too loose); M62 and M63
  gained the `verify.py` + suite gate that standing rule 1 requires;
  scorecard regeneration is tied to whether the dataset actually
  changed, with `snapshots/pre_m61/` on the M59 pattern; and the
  spec now carries the project's own best evidence, which the draft
  had left out (see below).
- **THE EVIDENCE THE DRAFT OMITTED, read out of
  `snapshots/fear_scorecard.json`**: at p=1 the foresight seam sits
  **china 8.603 / india 1.605 / south_korea 1.128 / europe_med 0.825 /
  brazil 0.375 — and japan 0.000**, japan's own path draining 5.313 →
  1.1 in month 1 and to zero by month 2. The **largest unsourced free
  tank (china's 11.835 Mt) takes the largest share**, and **korea's
  1.128 is exactly its M54 mandate**. So on today's world the only
  thing holding LNG in a nation's own tank is LAW — M54's "law is a
  floor, not a level" seen from the location side, and the sharpest
  available statement of what Phase 13 is for.
- **Four questions answered by the human, all as recommended
  (2026-09-08)**: (i) M61 branches EXPLICITLY by outcome, and the
  curation-asymmetry branch is a SOURCING HUNT with a stop clause, not
  a loader change — a partial fill has M58.9's shape, since sourcing
  some tanks and leaving the rest free just moves the precaution to
  whichever tank is still unsourced; (ii) whether the phase gets a
  console milestone at all is M60's call (Phase 12's precedent), so
  M63 is CONDITIONAL and struck rather than silently skipped if
  dropped; (iii) M62 carries **the POOLING PREMIUM** — what it costs
  the world to let every nation hold its own reserve instead of pooling
  them, which the world-planner twin gives nearly free and which is the
  phase's quotable headline especially if the extraction disappoints;
  (iv) M61's engine-only checkpoint stands, following M47 and M52,
  against the kit's "no invisible plumbing" rule — noted in the r2 as a
  deliberate, human-confirmed deviation.
- **THE SCOPING MEASUREMENT THAT RESHAPED THE PHASE, read off
  `data/world.json` this session.** M40's failure is recorded as "no p
  makes the hedged model hold japan's observed 4.803 Mt end-February
  LNG", diagnosed as the central-planner design. But **japan's store
  opens the horizon at 5.313 Mt with a capacity of 8.391** — the target
  is BELOW the opening. Japan does not need to build a precautionary
  stock at all; the failure is that its tank DRAINS to zero by
  February (exactly the behaviour M31 recorded and declined to tune)
  while the world's precaution is parked elsewhere. The phase's
  question is therefore **"what makes a tonne stay in the tank that
  owns it"**, not "what makes a nation buy insurance" — and three
  candidate answers are cheaper than changing the objective.
- **The three cheap candidates, all measured this session.**
  (1) **INDETERMINACY**: LNG `carry_cost` is **207.05/t-yr on all
  thirteen LNG stores**, identical, so among equal-rent tanks the
  planner may be indifferent and M3.5's squared-index tie-break would
  be choosing the location — which would retire "the planner holds it
  where tanks are cheapest" as a finding rather than extend it.
  (2) **CURATION ASYMMETRY**: **23.008 Mt of empty LNG tankage** sits
  on floor stores opening at zero (free to fill, free to leave empty,
  no year-end obligation) against **10.217 Mt** held in japan's and
  korea's CYCLE stores, which must close the year at their opening.
  GIIGNL published capacities for everyone; JODI opening levels were
  sourced only for japan and korea (M31) — so the asymmetry is an
  artifact of what could be sourced, and a world with that much
  obligation-free swing tankage would park precaution there whatever
  its objective. (3) **FUNGIBILITY**: china's LNG tank is 11.835 Mt
  against japan's 8.391, and china consumes 5.309 Mt a month — so the
  obvious home-discharge rule (`draw <= own consumption`) binds hard on
  mexico (0.125 Mt a month under a 0.462 Mt tank) and **not at all on
  china**, whose tank drains into china, drops china's imports, and
  frees those cargoes for japan regardless. **A physical constraint
  cannot capture ownership while cargo is fungible**, which is the
  argument that would send the phase to the objective — and it is
  measured before it is believed.
- Also measured, for the record: the store table entire (35 stores; the
  only positive-headroom stores are us_spr 41.001, us grain 39.685,
  india crude 2.410, japan lng 3.078, south_korea lng 1.363, plus the
  ten empty LNG tanks); 23 recollection production/consumption leaves
  remain, four of them round-number duplicates across nodes (0.7 MMb/d
  for BOTH united_kingdom and india crude, 0.2 Bcf/d for BOTH mexico
  and brazil LNG, 1000 kt and 2000 kt grain pairs) — the shape of what
  the recollection tier still holds.
- **Two standing housekeeping items, logged so they are not lost**, and
  neither is owned by Phase 13. (1) `snapshots/leverage_census.json` is
  **stale**: generated 2026-09-06 against a baseline bill of
  36,296.586 where today's world is 36,356.260 — three milestones of
  ceilings later — and M58 separately found its shocked world no longer
  produces a shortage, so it under-ranks everything that only bites
  under scarcity. It must be regenerated AND re-aimed before any data
  round reads it. (2) `snapshots/clock_neutrality.json` is M24's record
  of a property the dataset outgrew at Phase 6, with no direction test
  behind it — retire it or arm it.
- Open bugs: none. Nothing in the repo changed this session but this
  file and the new spec.


## 2026-09-13 — M60: The probe — the location failure on trial (PHASE 13 BEGINS, AND STOPS HERE)

- Shipped: `tools/m60_probe.py` + `snapshots/location_trial.json` — the
  four candidate explanations tried in ascending order of what they cost
  to fix, **every expectation written and committed before its number
  was read** (the M58 rule). No engine change, no dataset change, no new
  op: instrumentation only. Suite green (**323 passed, 5 skipped** — M59's
  count exactly); `verify.py --restart` PASS.
- **THE HEADLINE: CANDIDATE (a) IS CONFIRMED AND BOTH EXPECTATIONS WERE
  WRONG. THE LOCATION IS NOT CHOSEN — IT IS A TIE.** Forcing japan to
  hold JODI's observed 4.803 Mt through the seam costs **EXACTLY
  0.0e+00**. The free region runs to **5.984 Mt** (bisected; costs from
  5.986), so **the observed target sits 1.181 Mt INSIDE it**. The world
  LNG seam total is **12.537 Mt under every pin, every level and every
  nation tried** — japan, china, south_korea and india all price at
  0.0e+00 for 1.5 Mt, europe_nw at 0.0197. And a **0.01% carry bump
  moves china's entire 8.603 Mt holding to zero** with that total
  unchanged, which is the signature of an exact tie rather than a
  preference. Under the 4.803 pin japan's path is [4.803, 4.803, 1.612,
  0, ...]: it holds through both seam months and draws the stock down in
  month 3, the event's FIRST shocked month. **It behaves exactly like a
  reserve, for nothing, and the model simply never chooses to.**
- **SO M40's AND M48's DIAGNOSIS IS WRONG, and it is wrong in a way that
  makes the phase cheaper.** "A world planner insures COLLECTIVELY at
  whichever tank is cheapest to fill" describes a choice the planner
  does not make: measured, it is indifferent across the whole range that
  matters. The sentence was describing M3.5's squared-index tie-break.
  M40's "no p can close what p=1 leaves open — owned by the central-
  planner design" survives as an observation and dies as an explanation.
- **ROW (b) — the curation asymmetry is REAL BUT NOT BINDING, which is
  (a) again from the data side.** With the ten unsourced free LNG tanks
  REMOVED (removed, not zeroed — M26's arithmetic, via the same rule
  `zero_storage` follows), leaving only the two stores the dataset
  sourced an opening LEVEL for, the seam total is **12.537 against
  12.537 — identical** — japan holds **7.185** of it and korea 5.352,
  for a penalty of **20.78 on a 38,711 bill (0.05%)**. The 23.008 Mt of
  free tankage decides WHICH tank, never HOW MUCH.
- **ROW (c) — the fungibility leak is 100.0%, so the home-discharge rule
  is INERT and must not be built.** Every holder can discharge its
  entire holding into its own market inside the four-month contested
  window: china 2.5x over, india 5.5x, south_korea 13.5x, europe_med
  15.4x, brazil 1.3x. Measured as arithmetic on figures already in the
  dataset, which is why it could be answered at M60 instead of after a
  build — and it retires the per-store sourcing hunt the r2 attached to
  that rule before the hunt was ever run.
- **ROW (d) — NOT REACHED, by the protocol's own rule**, and its motive
  is gone with (a): a competitive equilibrium would be machinery built
  to move stock that already moves for nothing.
- **THE INSTRUMENT BUG, AND THE RULE THAT CAUGHT IT.** The node sweep
  first reported south_korea at **−21.64** — a NEGATIVE penalty. A pin
  is a restriction and a restriction cannot make the world cheaper (the
  monotonicity invariant, stated in `CLAUDE.md` as "if that test fires,
  the model is broken, full stop"), so a negative number could only be
  the instrument. It was: `pin_into` OVERWROTE `obligation_level`, which
  on korea's store replaced its M54 mandate of 1.1281 and then released
  it from month 3 — **suspending national law for ten months and
  selling the saving back as a finding.** Fixed by composing with max
  and releasing only the ADDED part; korea now reads 0.0e+00 like the
  rest. **A monotonicity violation inside a probe is the probe.**
- **TWO THINGS THE ENGINE AND THE PHYSICS SAID BACK.** (1)
  `shock._head_world` asserts the baseline world carries no
  authorizations, because the hedge's shared block must be scenario-
  free — a right guard, left alone, so the hedged reading uses a cruder
  ALL-YEAR floor and decomposes the penalty with
  `Solution.carrying_charge`: **498.43 = 459.84 carry + 38.59 rest**,
  i.e. nearly all of it is the cost of DURATION (holding the stock for
  months the free plan would not) rather than of LOCATION. (2) Pinning
  8.391 Mt — japan's full capacity — is **INFEASIBLE**: the flat region
  ends in physics as well as in cost, because japan opens at 5.313 and
  cannot import that fast at any price.
- Deferred: nothing.
- Open bugs: none.
- **THE RECOMMENDATION, for the human's choice at this stop: M61 IS A
  RETIREMENT AND A FLAG, NOT A MECHANISM.** Withdraw the M40/M48 claim
  with the measurement that killed it and arm a direction test so it
  cannot silently return — the r2's outcome (a) branch, exactly as
  written. The positive deliverable is **the M2 DISCIPLINE APPLIED TO
  LOCATION**: a stock location gets a `determinate` flag the way a price
  does, measured by the pin penalty, so an indeterminate location is
  never again reported as a finding. M2 established the rule for duals —
  "printing an indeterminate dual as a price is exactly the plausible-
  but-wrong number this project keeps almost producing" — and this phase
  found the same error one level up, in a published finding rather than
  in a number on screen.
- **On decision 6 (whether this phase gets a console milestone at
  all): RECOMMEND FOLDING IT INTO M62.** A flag is worth showing and
  the store panels are the place, but it is one line of state, not a
  new mode — Phase 12's precedent fits better than Phase 11's.
- Decisions:
  * **The probe measured DETERMINACY by pinning, not by touching the
    tie-break.** The r2 forbade editing M3.5's squared-index weights and
    the ban paid: the pin penalty is a quantity (0.0e+00, with a
    measured edge at 5.984 Mt) where a permuted tie-break would only
    have produced a different arbitrary answer.
  * **The pin is built from shipped mechanisms** — M52's
    `obligation_level` as a floor plus an `authorize_drawdown` entry to
    release it from month 3 — so it measures this model rather than a
    new one. `plan()` still rejects authorisations on cycle stores; the
    probe writes the dataclass directly, which is the
    instrumentation-not-vocabulary rule M26 set.

**PHASE 13 STOPS HERE for the human's choice from the table.**


## 2026-09-13 — M60's stop answered (the human's choice, recorded; no milestone)

- **The human answered M60's stop the same day, both as recommended.**
  (i) **M61 is a RETIREMENT AND A FLAG**: withdraw the M40/M48 "held
  where tanks are cheapest" claim in `DATA_NOTES.md` with the
  measurement that killed it and arm a direction test so it cannot
  silently return, then apply **the M2 determinacy discipline to
  LOCATION** — a stock location carries a `determinate` flag the way a
  price does, measured by the pin penalty, so an indeterminate location
  is never reported as a finding again. (ii) **No M63**: the console
  milestone is STRUCK and its live drive folds into M62's checkpoint,
  following Phase 12's precedent — a flag is one line of state, not a
  new mode. The r2's decision 6 left this to M60 and M60 recommended
  the fold.
- The r2's outcome-(b) branch (source the ten unsourced opening levels
  so the DATASET decides where stock sits, rather than the tie-break)
  was offered and NOT taken: row (b) measured that it changes only
  which tank, never how much, so it buys realism in the dataset rather
  than a better answer. **It stays available as a data item**, not as
  Phase 13's mechanism.
- The r2's outcome-(c) branch is retired outright by row (c)'s 100.0%
  leak — including the per-store reload/send-out sourcing hunt the
  review pass attached to it, which is now closed **before it was ever
  run**. That is the review's provenance catch paying off twice: it
  stopped the spec asserting a source contained the figure, and the
  probe then showed the figure was not needed.


## 2026-09-13 — M61: the retirement and the flag (the M2 discipline applied to LOCATION)

- Shipped: `shock.verify_locations` + `shock._pin_store` +
  `shock._composed_floor` in the engine; `--verify-locations` on the
  shock CLI; `tools/m61_locations.py` →
  `snapshots/location_determinacy.json`; six new invariant tests. The
  M40/M48/M54 claim withdrawn in `DATA_NOTES.md` (in place at both
  sections plus a dated M61 section, and the M60 table written up —
  M60 shipped its snapshot without a `DATA_NOTES.md` section) and in
  all three generators. **No dataset change, no new op (`VALID_OPS`
  stays 8), no scorecard regenerated.** Suite **329 passed, 5
  skipped**; `verify.py --restart` PASS.
- **THE WITHDRAWAL, and what survives it.** "A cost-minimising WORLD
  planner insures COLLECTIVELY at whichever tank is cheapest to fill"
  is retired: M60 measured the pin penalty at **EXACTLY 0.0e+00** for
  japan at the observed 4.803 Mt, at zero for four separate nations,
  with the world's seam total **12.537 Mt under every pin**. The
  sentence was describing M3.5's squared-index tie-break. **The
  OBSERVATION survives** (japan's tanks hold 0.0 at the seam at every
  p; no p closes what p=1 leaves open) and **every QUANTITY finding is
  unaffected** — M40's implied fear, M36's value of foresight and
  M26's each-channel-erases-its-own-volume identity are all HOW MUCH,
  which M60 row (b) measured as identical whichever tanks hold it.
  "Owned by the central-planner design" is NARROWED, not withdrawn:
  the design is still why nothing forces stock to stay home, but it is
  not what put the stock where it is.
- **THE FLAG, and it is MEASURED rather than structural.** A price's
  `determinate` asks a cheap structural question ("does this node have
  demand?"); a location's is the pin penalty, because you cannot
  measure a pin inside the solve being pinned. Each store gets a
  `basis`, the `capacity_basis` idiom: `physics` (no room to hold
  more), `cost` (room, and using it costs money — quotable), `tie`
  (room, and using it is FREE — quotable as nothing).
  **`verify_locations` RAISES on a negative penalty** instead of
  reporting it, which is the monotonicity invariant used as an
  instrument check — the rule that caught M60's bug and this one's.
  Cost: one solve per store WITH HEADROOM, none for the rest — 35
  stores in 14 s, cheap enough to run before believing a scenario's
  stock table.
- **THE MEASUREMENT THAT WAS NOT ASKED FOR: THE UNDISTURBED BASELINE
  HAS NO INDETERMINATE LOCATION AT ALL.** Baseline month 1 is 20
  physics / 15 cost / **0 tie**; the 2026 shock at the seam is 20 / 5 /
  **10**, with **17.008 Mt across ten tanks** free to sit anywhere in
  its range, all LNG. The cause is M23's boundary rule doing its job:
  in a flat world with a positive carry, holding a tonne costs money,
  so every level is pinned from above. **Indeterminacy is a property
  of SHOCKED worlds**, which is where the retired claim was made and
  is the sharpest thing this milestone can say about it. The five
  cost-pinned rows at the seam — US SPR, US grain, brazil LNG, india
  crude, china LNG — mean M25's reserve behaviour and M26's
  SPR-headroom pre-build are `cost`-basis results and stand as
  findings.
- **TWENTY OF THIRTY-FIVE STORES WERE NEVER A CHOICE**, which is the
  honest denominator for every stock claim this project has published:
  capacity equals the opening level on twenty stores because M24
  declined to invent tank sizes where none was published. The fifteen
  with headroom are exactly the ones later milestones sourced a
  capacity for (SPR, US grain silo, india crude, twelve LNG tanks).
- **THE PIN'S OWN BUG — M60's, one step out.** M60 releases
  `level - obligation_level`, which is right for a cycle store (floor
  IS the obligation) and wrong for a floor store with a positive
  opening, because `Store.floor_in` composes opening and obligation BY
  MAX: the release hands back more than it took, so the store spends
  months `through`+1..T below its curated opening — a relaxation
  wearing a pin's name. Measured on the US SPR at **−1,068.51**
  against **+7.54** for the corrected pin, which computes the release
  from the COMPOSED floor. M60 never saw it because it only ever
  pinned cycle stores and floor stores opening at zero; sweeping all
  35 hits it on the first row.
  `test_a_location_pin_restores_the_stores_composed_floor` checks the
  floor month by month rather than the cost, so a future regression
  says WHY and not merely that something is wrong.
- **The reduction proved**: the general instrument reads japan's free
  edge at **5.98377** against M60's hand bisection's **5.98391** — gap
  **1.4e-04 Mt**, inside its own stated resolution of 2.0e-03. A
  general instrument built out of a one-off probe has to reproduce the
  probe, and this is that check, committed in the snapshot and pinned
  by a test.
- **THE ARMING WAS PROVED, NOT ASSUMED** — an armed test that cannot
  fail guards nothing. Multiplying japan's LNG carry by **1.5** makes
  the same pin cost **84.19** and the guard FIRE (x3.0: **332.80**), so
  the 0.0e+00 is a measured property of today's world rather than an
  artifact of the tolerance. Recorded in the test's own docstring.
- **A COUNT CORRECTED, and it is a provenance error rather than a model
  one: THE LNG STORES ARE TWELVE, NOT THIRTEEN.** Sweeping every store
  meant counting them. The dataset has held 12 LNG stores since M31's
  own commit (checked against `8e3aa7d:data/world.json`), while M31's
  `DATA_NOTES.md` section, `CLAUDE.md` and M60's probe all say
  thirteen. **The missing importer is `argentina`** — 0.7495 Mt/yr of
  LNG consumption, no tank at all: 13 LNG consumers, 12 LNG stores.
  Nothing in the model is wrong (argentina simply cannot store LNG,
  exactly as north_africa could not before M31); a published count
  was. Corrected in the two LIVE documents with the correction dated
  and explained, left standing in M60's probe and in this log, which
  are dated records. The $207.05/t-yr carry really is identical across
  all twelve, as those sentences also claimed.
- Deferred: **`argentina`'s LNG tank** — whether it should have one is a
  DATA question needing a GIIGNL capacity and a stated opening level at
  the M50/M56 standard. Logged for the next data round, not decided
  here. The r2's outcome-(b) branch (sourcing the ten unsourced LNG
  opening levels) also remains available as a data item, per the
  human's M60 answer.
- Open bugs: none.
- Decisions:
  * **The flag is REFEREE-ONLY and measured, not a cheap field in every
    solve.** Offered as a three-way choice at the M61 open and taken as
    the recommendation; recorded here with its reasoning so it can be
    reversed knowingly. A cheap in-solve proxy would have meant detecting
    LP primal degeneracy from HiGHS marginals, where a store column
    sitting strictly interior has zero marginals and is NOT
    indeterminate — a subtle guess shipped as a flag, which is the
    exact failure the flag exists to prevent. A measured flag also
    gives a QUANTITY (the pin penalty, and the free region's width)
    where a boolean proxy gives only a verdict.
  * **The generators were corrected and the committed scorecards were
    NOT regenerated** — offered as a choice at the same point and taken
    as the recommendation. The scorecards
    are dated records of what was measured and believed, the way this
    log is; nothing about their numbers moved, and regenerating them
    would have written an archive entry for a change that was only
    wording. `snapshots/pre_m61/` therefore does not exist, which is
    the M59 archive pattern telling the truth.
  * **The basis has THREE kinds, following `capacity_basis` rather than
    inventing a scheme.** `physics` is separated from `cost` on purpose:
    both are `determinate`, but only `cost` licenses a claim about what
    the planner prefers — a store pinned by M24's curation is
    determinate *by construction*, which is M25's "true but never
    quotable as a finding" warning turned into a field.
  * **`held_floor` is the MINIMUM over the pin's window, not one
    month's level.** A pin is a floor in every month of the window, so
    comparing it against a single month reads a pin the observed path
    never satisfied as a saving. Measured: the US SPR holds 74.18 at
    the seam over a month-1 level of 63.30, and the single-month
    reading made its slack −10.888.
  * **A pin inside an existing authorization's window is REFUSED, not
    measured.** The release would relax the floor in the very months
    the pin is meant to bind. Every shipped release starts at month 3,
    so no shipped scenario reaches it — the guard is for the next one.


## 2026-09-13 — M62: japan's tank retried, and THE POOLING PREMIUM (PHASE 13 CLOSES)

- Shipped: `tools/m62_ownership.py` →
  `snapshots/national_ownership_scorecard.json`; four new invariant
  tests; a hedged/surprise GUARD on M61's `verify_locations`; and
  `tools/m60_probe.py`'s stale `IMPLIED_P` replaced by a read from the
  scorecard. No dataset change, no new op (`VALID_OPS` stays 8), no
  scorecard regenerated but the new one. Suite **333 passed, 5
  skipped**; `verify.py --restart` PASS.
- **THE SPEC CHANGED SHAPE, and it is recorded rather than worked
  around.** The kickoff asks M62 for "M40's extraction re-run under the
  surviving world" — written before M60 measured the location as a tie.
  M61 was outcome (a), so it changed NO world and a full re-run returns
  M58.6's numbers by construction. M62 does a cheap SPOT CONFIRMATION
  instead (one hedged solve: world seam **4.4414** vs the committed
  4.441, japan **0.0000** vs 0.0, both agreeing) and spends its solving
  on the number the spec called the phase's headline.
- **THE POOLING PREMIUM IS 514.76 — 1.33% OF THE BILL — AND IT IS A
  SUPPLY COST, NOT A LOCATION COST.** The twin is EQUAL MONTHS OF COVER
  (share = S x own LNG demand / world LNG demand, S held fixed, seam-
  window pin), which is the `days_of_cover` shape M52's obligations
  already have. Four-way decomposition, closing to **6.8e-13** and the
  closure ASSERTED: **shortage +625.77, carry +118.58, freight −39.92,
  relay −189.68.** So letting every nation hold its own reserve is
  **CHEAPER TO MOVE** — freight and relay fall by 229.60, mostly RELAY
  (transshipment 2,268 → 2,078 Mt), because pooling concentrates stock
  in china's spare tanks and relays it out.
- **AND THE IDENTITY RUNS BACKWARDS: EXTRA STOCK HELD == DEMAND NOT
  SERVED, tonne for tonne, gap 8.9e-16 Mt.** A national obligation is a
  FLOOR ("hold at least"), so the national world holds **2.0652 Mt
  more** than the pool chose to — and with the strait at its ceiling
  every extra stored tonne is a tonne never delivered. M26's
  each-channel-erases-its-own-volume identity on the ownership axis.
  Those tonnes price at **303.01/t**, exactly the dataset's `switchable`
  LNG tranche (the `captive core` is 613.76), so it is the
  cheapest-to-lose buyers who go without — M17 choosing, not a flat
  penalty. **The headline is a LOWER BOUND by construction**:
  floors-plus-caps is a subset of floors-only.
- **THE FRONTIER, and it is the phase's sharpest sentence: above
  S\* = 10.1286 Mt equal national cover is IMPOSSIBLE, not dear.** It
  binds first on **europe_nw** (20.0% of world LNG demand against a
  2.029 Mt tank — M31 could source only Europe's STRATEGIC layer). The
  implied fear holds 4.441 Mt and is FEASIBLE; foresight holds 12.537 Mt
  and is NOT. **At the stock a frightened world chooses to hold, every
  nation can carry its own share; at the stock a world with FORESIGHT
  holds, it cannot.**
- **WHY THE FIXED-TOTAL TWIN CANNOT BE BUILT, and what that reveals.**
  Capping japan and korea at their shares is infeasible: both are CYCLE
  stores that must close the year at their sourced JODI openings, and
  those exceed their shares — japan 5.313 vs 2.209 (**2.41x**),
  south_korea 4.903 vs 1.584 (**3.10x**). **The two nations whose
  opening levels this project actually SOURCED are the two already
  holding far MORE than equal cover, while the ten whose levels were
  never sourced hold nothing.** That is the quantitative shape of M60
  row (b)'s curation asymmetry, and it blocks the exact twin from the
  DATA side rather than the model side.
- **JAPAN'S TANK IS THE RIGHT PLACE ON FREIGHT AND THE WRONG PLACE ON
  RENT, which gives M40's observation a mechanism at last.** Forcing 1.5
  Mt (M60's node-sweep volume, so the axes compare) into japan all year
  costs 139.17 of which carry alone is 148.26 — the move **SAVES 9.09**
  in freight and relay; south_korea likewise (−3.71); every other nation
  is positive. Put beside M60 (location is a TIE, 0.0e+00) and M61 (ten
  of twelve tanks indeterminate): **the model leaves japan empty not
  because japan is a poor place to store, and not because a cheaper tank
  wins, but because nothing in a riskless model will pay the cryogenic
  rent. Fear buys the QUANTITY and never the ADDRESS.**
- **AN EXPECTATION WRONG IN KIND, WHICH IS THE DESIGN WORKING.** The
  flag re-read was expected to show every row of M40's location table as
  a tie. It cannot: the hedged path allows only an ALL-YEAR floor
  (`_head_world` forbids an authorization on the baseline world, and
  M61's pin releases with one), and an all-year floor buys eleven months
  of rent nobody asked for — **carry is 90–100% of every penalty in the
  table**, the same swamping M60 measured (459.84 of 498.43). The
  instrument cannot ask M61's question, and the scorecard says so under
  `what_this_can_and_cannot_say` rather than dressing the numbers up.
  The clean flag verdict is the FORESIGHT one, already committed at M61.
- **Sensitivity: every case keeps the premium positive and S\* at
  10.129.** carry ±20% → 540.45 / 489.08 (**±25.688, symmetric**);
  window −1 → 517.41, +1 → 506.64. The carry sensitivity is *exactly its
  own carry component* (±20% of 118.58 = ±23.7 against a measured
  ±25.7), an internal consistency check falling out for free. The
  premium scales only with the QUARTER of it that is carry, because the
  rest is shortage and shortage does not care what a tank costs.
- **A SECOND STALE CONSTANT CAUGHT, the same class as M61's count.**
  `tools/m60_probe.py` hardcoded `IMPLIED_P = 0.17437` labelled as
  M57's re-extraction; M58.5 moved it to 0.17124 and M58.6 to 0.17358,
  both regenerating the scorecard without touching the constant. M60's
  headline never used it (its pin is a FORESIGHT pin, exactly 0.0e+00),
  so the finding is unaffected; its secondary hedged row was measured at
  a fear 0.0008 too high. Fixed structurally — **read it from the
  scorecard, never hardcode it** — which is the same answer
  `leverage_census.json`'s staleness needs.
- Deferred: **the FIXED-TOTAL premium** (blocked by japan's and korea's
  sourced cycle openings — a data fact, not a bug); **argentina's LNG
  tank** (still open from M61, a DATA item at the M50/M56 standard);
  the rolling-fear gap (M40/M48, untouched); national ownership as a
  CONSTRAINT rather than a preference, which is what reproducing japan's
  observed level would actually require and is a different model.
- Open bugs: none.
- Decisions:
  * **M62's scope was re-cut because its premise was void.** Offered as
    a three-way choice at the M62 open and taken as the recommendation:
    spot confirmation + flag re-read + the premium, rather than
    re-solving M40's whole curve to prove a null result. Recorded here
    with its reasoning so it can be reversed knowingly.
  * **The twin is EQUAL MONTHS OF COVER, pro-rata by own consumption.**
    Offered against two alternatives at the same point and taken as the
    recommendation.
    Pro-rata by consumption IS equal cover, it is the `days_of_cover`
    concept already in the dataset, and it holds the total fixed, which
    is what keeps the premium a measurement of ownership rather than of
    quantity (the like-with-like rule M26 pinned a test against). The
    rejected "cover your own demand through the window" variant would
    have changed the total and blended the two.
  * **The twin is FLOORS, not floors-and-caps, and the consequence is
    the finding.** A `days_of_cover` obligation says "hold at least",
    never "hold exactly" — so floors are the faithful representation,
    and the extra stock they induce is a real cost of national ownership
    rather than an artifact. The exact fixed-total variant is also
    infeasible here, so the floors-only figure is reported as a LOWER
    BOUND with the subset argument stated.
  * **The decomposition is FOUR-way, and it asserts its own closure.**
    A two-way carry/rest split reported the rest as one number when it
    was three moving in two directions — a +625.77 shortage against
    −229.60 of freight and relay savings. Their net says the premium is
    small; their parts say what it actually is. The relay term has no
    per-record home to sum over, so it is read as the residual and the
    reconstruction of `total_cost` is checked rather than trusted.
  * **`verify_locations` now REFUSES a hedged or surprise Solution.**
    Its penalty differences `solve(pinned).total_cost` against
    `solution.total_cost`, and a hedged total is an expected value over
    branches while a surprise's is stitched — so either would difference
    two different questions and could come back negative for a reason
    that is not a bug. M62 needed the hedged path and this was the hole
    it would have fallen into; the guard is the fix and the all-year
    floor with a decomposition is the workaround, both documented where
    they are used.


## 2026-09-13 — M62.5: the live drive, and the third stale figure it found

- The live browser drive M60's stop folded into M62's checkpoint (when
  M63 was struck), plus the fix it turned up. Shipped:
  `mapview.IMPLIED_FEAR` read from `snapshots/fear_scorecard.json`,
  `vm.implied_fear_pct` exposed, `templates/map.html` reading it instead
  of a literal, and one new invariant test arming the whole staleness
  class. Suite **334 passed, 5 skipped**; `verify.py --restart` PASS.
- **THE DRIVE PASSED to the digit.** Loaded `hormuz_2026_timed`, set the
  hedge at the implied fear, and the page reported a bill of
  **37,091.2** against `national_ownership_scorecard.json`'s
  `pooled_cost` of **37091.2245**. The HEDGED stamp printed in the alarm
  ink (a shocked state, so the M42 spine is honoured), the authorisation
  chip read "authorise 23.5 Mt from United States "spr", Mar+" — M27's
  AUTHORISE-never-draw rule and M33's month names both intact — and
  there were **zero console errors** in either drive.
- **AND THE DRIVE FOUND A THIRD STALE FIGURE, this one user-facing.**
  The console's fear input was `value="10.3"` with a title calling it
  "the implied fear M40 extracted" — hardcoded in the markup at M41,
  when M40 had just measured 0.10327. M53, M57, M58.5 and M58.6 then
  moved it to 0.10229, 0.17437, 0.17124 and 0.17358 **without anyone
  updating the console**, so the page spent four milestones calling
  17.4% "10.3%". A 68% relative error on a number the page names as a
  measurement.
- **The fix is the one M49 had already written down and M41 had not
  followed.** `mapview.py`'s comment beside `IMPLIED_HAZARD` says in so
  many words that it lives there "because every on-screen number starts
  life in this file (the M4 rule); M41 hardcoded its 10.3% in the
  markup, which is the older habit". So: `IMPLIED_FEAR` now sits beside
  the hazard, **reads the scorecard** rather than restating it, and the
  template renders `vm.implied_fear_pct`. Driven live: the input now
  shows **17.36%** and a hedge at that default reproduces the engine's
  bill. M49's own `IMPLIED_HAZARD = 0.05932` was checked against
  `rolling_scorecard.json`'s [0.0592578, 0.0592969] and is stale only in
  the fifth decimal — it displays as 5.93% either way, so it is left
  alone and recorded rather than churned.
- **THE STALENESS CLASS IS NOW ARMED**, which matters more than the
  number: `test_no_measured_figure_is_hardcoded_where_it_can_go_stale`
  checks `mapview.IMPLIED_FEAR` and `tools/m60_probe.IMPLIED_P` against
  the scorecard AND greps the markup for `vm.implied_fear_pct`, so a
  literal cannot creep back into the page. Proved it fires: putting
  M41's 10.3% back trips it. Its message says to make the consumer read
  the scorecard rather than re-pin the number — the fix that stops it
  firing again.
- **THE RULE THIS LEAVES, and it generalises past the console:** a
  figure that was MEASURED belongs to the artifact that measured it, and
  any consumer reads it from there. Three occurrences in one session —
  M60's probe constant, M41's markup literal, and M61's twelve-vs-
  thirteen LNG count — are a pattern, not bad luck. The fourth is
  already logged and still open: `snapshots/leverage_census.json` is
  stale against today's bill and must be regenerated AND re-aimed before
  any data round reads it.
- Deferred: nothing new. `leverage_census.json` and argentina's LNG tank
  both stay open exactly as recorded.
- Open bugs: none.
- Decisions:
  * **The fix went in at M62 rather than waiting**, even though M63 —
    the console milestone — was struck. It is a correctness fix to a
    stale user-facing figure the checkpoint's own live drive turned up,
    not a new console feature: no control was added, no mode changed,
    and the markup now reads a number `mapview.py` already owned. M61
    set the precedent by correcting the twelve-vs-thirteen count in the
    two live documents the same way.
  * **`IMPLIED_HAZARD` was left at its literal.** It is stale in the
    fifth decimal and displays identically, so wiring it would have been
    churn dressed as a fix. Recorded here instead, which is the honest
    trade — and the new test covers the fear, where the error was real.


## 2026-09-13 — Phase 14 scoped: how long is this going to last? (kickoff drafted, reviewed, r2 shipped)

- Shipped: `chokepoint_phase14_kickoff.md` and
  `chokepoint_phase14_kickoff_r2.md`. No code, no dataset change — a
  scoping session. **Phase 14 is DURATION SURPRISE AND DISCOVERY LAGS**,
  chosen by the human from a four-option hand (against risk aversion,
  data hardening round 4, and rolling-past-the-event) — the item M26
  named the most urgent mechanism and the Phase 13 spec carried at the
  top of its list. **M63 was struck at Phase 13's stop and is not
  reused; the phase runs M64–M68.**
- **THE SCOPING MEASUREMENT, read off the real dataset this session, and
  it reshaped the phase before it started.** Re-windowing the frozen
  2026 scenario (truth months 3–6) and solving each belief under
  foresight: **the LNG seam is 12.537 Mt at EVERY believed duration —
  4, 5, 6, 7, 8 — to the digit.** The channel Phases 8, 10 and 13 have
  been mining has nothing whatever to say about duration; it saturates
  on two months' logistics and stops. That is M40's window-±1 footnote
  and M36's "identical to the fourth decimal" being the same fact, seen
  from a third axis. **The crude channel is where duration lives**: the
  all-commodity seam moves −6.017 / −3.994 / +15.488 / +23.226 Mt and
  the SPR's month-2 level tracks 68.165 → 74.182 → 97.408. **And there
  is a ceiling**: at a believed end of month 8 the SPR sits at 97.408 —
  its exact capacity — and the world goes **7.7508 Mt short anyway,
  under FORESIGHT**. So M40's "the fear threshold is per-commodity,
  ordered by the rent on the tank" has a duration twin.
- **A SECOND MEASUREMENT SETTLED THE BACKTEST'S SHAPE.**
  `hormuz_2026_timed` is the ONLY shipped scenario whose window ends
  inside the horizon (3–6); `spr_2022` runs 3–12, to the year's end. So
  2026 can be believed wrong in BOTH directions and 2022 only ever too
  SHORT — which happens to be the real story ("nobody knew in March 2022
  how long the war would run" is already in the project's own
  FORESIGHT_EXPLAINER). Both are scored on one scorecard, M36's
  precedent, with 2022's no-scarcity caveat on its face.
- **The review's four unconditional fixes**, all applied before r2:
  (1) the spec was about to commit the very like-with-like error it
  warns about — quoting M26's 100%/36.7% window figures as a "prior" for
  a BELIEF experiment, when they measure a shock whose window really was
  that long; (2) M64's census re-aim was left as a hunt, and is now a
  pick from **six measured candidates** (`hormuz_closed` 411.539,
  `hormuz_2026`/`_contested` 167.557, `europe_2022_gas` 28.917,
  `iran_blockaded` 10.550, `spr_release_example` 6.659 Mt unmet under
  foresight — with `hormuz_2026_timed` and `spr_2022` both at 0.0000,
  which is exactly why the census went blind); (3) which machinery
  repeated discovery extends (`solve_surprise` or `solve_rolling`) was
  ambiguous and is now explicitly M65's to answer; (4) the entry point's
  expected shape named, following the shipped `shock.solve_*`
  convention.
- **Three choices put to the human and answered**: M64 (the
  housekeeping) stays FIRST so the two unowned items cannot be skipped
  again; **the EXCHANGE RATE between the two kinds of ignorance is IN**
  — report the phase's answer in M36's own currency (how many months of
  warning that a shock will CONTINUE equal one month of warning that it
  will BEGIN), with the guard that if the two axes have different shapes
  a single ratio flatters the steeper one; and the FULL-suite checkpoint
  gate is kept as a deliberate, now-explicit deviation from the kit's
  `test_invariants.py` line.
- **M64 finally owns the two housekeeping items** the log has carried
  unowned for several phases: `leverage_census.json` regenerated AND
  re-aimed, and `clock_neutrality.json` retired or armed — one or the
  other, not both and not neither.
- Deferred to Phase 15, carried forward explicitly in the spec's §5:
  risk aversion and the objective (the wall M40, M48 and M62 all ended
  at); dreading two things at once; floating storage; the per-buyer
  stop-prices; the overland share problem; the fixed-total pooling
  premium; argentina's missing LNG tank and the ten unsourced LNG
  opening levels; and **data hardening round 4, which M64 unblocks and
  which should be Phase 15's first consideration.**
- Open bugs: none. Nothing in the repo changed this session but this
  file and the two new spec documents.


## 2026-09-19 — M64: the housekeeping, finally owned (PHASE 14 BEGINS)

- Shipped: `snapshots/leverage_census.json` **regenerated and re-aimed**
  (three worlds, `tools/m56_leverage.py` generalised from two, plus a
  `--survey` mode that re-derives the aim); `snapshots/clock_neutrality
  .json` **armed as a decomposition** via the new `tools/m64_clock.py`;
  two new invariant tests, one per item; a cross-instrument guard in
  `tools/m58_rerun.py`. Suite **336 passed, 5 skipped** (was 334);
  `verify.py --restart` PASS.
- **THE CENSUS WAS BLIND IN THREE WAYS AND ONLY ONE WAS ON THE LIST.**
  Stale bill (36,296.586 recorded against today's 36,356.260) was the
  logged item. It was also stale in its LEAF LIST (82 recorded, **77**
  today), and — the one that mattered — **its shocked world had stopped
  going short**. 41 of the 77 recollection leaves are TRANCHE figures,
  and a stop-price moves nothing unless its tranche sits at its bound,
  so **all 41 ranked at leverage EXACTLY 0.0**: inert by construction,
  not by measurement. That was visible in the file's own `unmet: 0`
  field from M58 onward. M58 diagnosed it and wrote down the fix; three
  phases passed before M64 applied it.
- **THE AIM IS NOW MEASURED, and the deciding column is not unmet
  tonnage.** `python tools/m56_leverage.py --survey` prints what each
  shipped scenario exposes, ranked by **biting tranche bounds**:
  `hormuz_closed` 411.5392 Mt / **29**, `hormuz_2026` 167.5574 / 14,
  `europe_2022_gas` 28.9172 / 4, `spr_release_example` 6.6594 / 2,
  **`iran_blockaded` 10.5500 / 0** — the standing proof the two columns
  are different questions, since the demand it strands is untranched
  grain. `hormuz_2026_timed` and `spr_2022` are 0.0000 / 0.
- **THE HUMAN CHOSE BOTH HORMUZ SHOCKS over a single-shock re-aim
  (2026-09-19), and the result vindicates it with a number.** Of the
  **29 of 41** tranche leaves that now rank above zero (archive: **0 of
  41**), only **four** are lit by `hormuz_2026`; **twenty-five are lit
  ONLY by `hormuz_closed`**. The 31-copy crude stop-price group reads
  `baseline 0.00 / hormuz_2026 0.00 / hormuz_closed 18,491.23`. **A
  spec-literal re-aim at `hormuz_2026` alone would have left the largest
  class in the census still ranking exactly zero** — blind in precisely
  the way M64 existed to fix.
- **THE MECHANISM, and it generalises past this milestone.** Crude
  demand carries TWO tranches: an `inelastic core` (93%, at the
  REMEMBERED 1,000/t) and an `elastic margin` (7%, at a SOURCED 760.19).
  A 167.6 Mt disruption strands only the elastic margins — china's
  inelastic core is still **fully served, unmet 0.0000** — so the
  remembered figure prices nothing. `hormuz_closed`'s 411.5 Mt cuts
  **62.1701 Mt** into that core, and only then does it set a price.
  **A stop-price is load-bearing only in a shock deep enough to reach
  its own tranche.** The LNG group is *identical* under both shocks
  (4,059.66), because LNG shortage is 66.9888 Mt in both — severity buys
  nothing on that channel.
- **The re-aimed hunt list**: inert leaves **51 → 19**; fifteen of the
  top twenty are crude inelastic-core stop-prices at 17.5k–18.4k; the
  top non-tranche figure is **`norway.production.crude_oil` at
  17,817.50**, one of **21 leaves ranking in all three worlds** (128.45
  / 13,607.88 / 17,817.50, monotone in severity). Six tranche leaves
  stay unperturbable (LNG shares — the loader refuses a mutant whose
  shares no longer sum to 1, a row never a crash) and **the six that
  remain inert are exactly the six Gulf producers**, which is structural:
  they hold the crude, so closing their export route never leaves them
  short.
- **CLOCK NEUTRALITY WAS MIS-STATED, NOT EXPIRED — so it is ARMED, not
  retired.** M24's precondition was its own words, "no store may move";
  Phase 6 broke it deliberately and M58 read the 182.3 residue as an
  expired identity. **Restore the precondition on BOTH sides and the
  clock still changes nothing**: 12,126.840143 against 12,126.840143,
  a gap of **9.8e-11 on a 12,127 figure (relative 8e-15)**. One exact
  identity plus two named mechanisms, pulling in OPPOSITE directions —
  cycle stores **+249.809548**, seasons **−69.284275**, total
  **+180.525272**, closing to 0.0 — which is why the single residual
  read as decay rather than structure.
- **One row nobody had measured on the real dataset**: freeze the three
  cycle stores while the seasons still run and freight goes to
  **191,359.80, a penalty of +179,052.43** — M30's per-store boundary
  decision ("a floor store cannot do a silo's job") confirmed on the
  world instead of the M29 toy.
- **M24's table is kept, restated where it is true** — the FLATTENED
  world, all shipped scenarios rather than M24's eleven, worst freight
  gap **2.328e-10**. **Three scenarios have no static twin**
  (`hormuz_2026_timed`, `spr_2022`, `spr_release_example` name months
  and the engine rightly refuses a month range on a single-period
  world); each is recorded with the engine's own refusal on its face
  rather than dropped.
- **Both tests proved to fire**, which is the point of arming: the clock
  guard by moving a recorded term 5.0 off its measured value, the census
  guard against the actual pre-M64 file. The census guard needs **no
  solve at all** — the blindness was legible in the record.
- Deferred: nothing new. Phase 15's list is unchanged, and **data
  hardening round 4 is now UNBLOCKED** — the census is the instrument
  that aims it, and its hunt list is live again.
- Open bugs: none. **But one machine observation worth a future
  session's time, measured rather than guessed:** `verify.py` FAILED
  three times in a row during this milestone with "nothing responded
  within 20s", while the census and the suite were saturating the CPU.
  It is not a bug — the app binds and answers correctly (920,121 bytes,
  200, all markers) — it is a **thin margin**. `app.py` solves the world
  and renders twelve layer sets at import, which takes **12–15 s on an
  idle machine against `STARTUP_TIMEOUT_SECONDS = 20`**, so any
  concurrent load pushes it over. Diagnosed properly before it was
  dismissed: raw loopback, in-process HTTP and cross-process HTTP to a
  plain `http.server` all worked, which is what ruled out the sandbox
  and pointed at startup time. `verify.py --restart` PASSES on an idle
  machine. **Left alone deliberately** — widening the timeout is a
  change to shared infrastructure that M64 was not asked to make — but
  a future session that sees this FAIL should check machine load before
  believing it.
- Decisions:
  * **The census measures THREE worlds, not two, which is more than the
    spec's "pick a shock".** Flagged as a deviation before it was built
    and chosen by the human off the measured table. The generalisation
    is small (`measure`/`compare` loop over a dict of worlds instead of
    one optional scenario) and `leaves[].name/value/leverage/
    unperturbable` keep their shapes, so `m58_rerun` still reads it.
    Vindicated after the fact: 25 of the 29 revived leaves are visible
    only in the second shocked world.
  * **`--survey` was added so the aim is re-derivable by one command.**
    The last aim went blind because the argument for it lived in a
    comment while the world moved underneath. The tool now measures its
    own justification.
  * **`tools/m58_rerun.py` gained a cross-instrument guard rather than
    being left to mislead.** It compares the archived census against the
    live one, and after a re-aim those are two different questions; it
    now detects the schema change (`shock` vs `shocks`) and says so in
    capitals instead of reporting meaningless rank deltas as movement in
    the data. Its M58 reading is kept as the dated finding it was.
  * **`clock_neutrality.json` was corrected rather than deleted**, and
    the deciding fact was measured before the choice was put to the
    human: retiring would have thrown away an exact, live, unguarded
    invariant. The file now supersedes M24's table rather than replacing
    it, and says so on its face.
  * **An overclaim of mine was corrected mid-milestone.** The first
    draft of the tool and snapshot said the clock gap was "0.00e+00
    EXACTLY", read off a six-decimal print; it is 9.8e-11. The file now
    carries `clock_alone_relative` (8.1e-15) and a
    `tie_break_noise_floor`, so the characterisation is computed rather
    than remembered — the same discipline M62.5's rule asks of every
    other measured figure.


## 2026-09-20 — M65: the probe — has duration belief anything to move? (STOPS HERE for the human's choice)

- Shipped: `tools/m65_probe.py` + `snapshots/duration_probe.json` — a
  TABLE, not a mechanism. No engine change, no dataset change, no new
  op (`VALID_OPS` still 8): instrumentation only. **The expectations
  were git-committed (`2a32a4e`) before the probe had ever been
  executed** — the M58 rule kept more literally than M60 kept it.
  Twelve expectations, **seven held, five wrong**, scored BY THE PROBE
  from its own run (no figure typed in — the M62.5 rule). One command,
  61 s. Suite **336 passed, 5 skipped** (M64's count exactly — a probe
  adds no tests, M60's precedent); `verify.py --restart` PASS.
- **THE INSTRUMENT IS ONE FUNCTION, `chain()`**: a list of `(from_month,
  believed scenario)` stages, each a foresight LP on the remaining
  horizon via the SHIPPED `_remaining_world`. Single re-learn, repeated
  discovery and the `announced` composition are just different stage
  lists. The world learns the first month reality contradicts the
  belief: `L = min(B, E) + 1`. **Validated four ways before any finding
  was believed**: a toy to the digit (760 / 20,540); M35's bracket never
  broken (−1.7e-10 at B = E); the shipped `solve_surprise` reproduced to
  **1.7e-10** at a = 1, 2, 3; and a tail starting INSIDE the window (new
  territory) inspected by hand — strait at its ceiling, rent 742.91.
- **(b) THE HEADLINE: BEING WRONG ABOUT DURATION IS ASYMMETRIC 23 TO 1.**
  One month too SHORT costs **6,869.99 (17.7% of the 38,711.62 bill)**;
  one month too LONG costs **299.05 (0.8%)**. Too short by 2 and 3
  months: 14,075.94 and 21,608.10.
- **THE TWO-CHANNEL IDENTITY, which my expectation missed by 3×.** I bet
  on "extra unmet = the stock not built" (3.99 Mt at B = 5); measured
  12.31. The SPR has **0.000 Mt drawable on the eve of learning at
  every short belief** — a believed plan empties its reserve by its
  believed end. And there is a SECOND channel nobody predicted: in
  month 3 the believed-short plan draws 16.35 Mt (truth: 8.38) and
  **leaves 8.31 Mt of a THROTTLED strait unused** (12.017 of 20.332) —
  a world that thinks the shock is short has stock to burn avoiding the
  war-risk premium. **Extra unmet = stock not built + berths thrown
  away**: 3.9939 + 8.3148 = 12.3087 (residual −1.5e-10); 6.0175 +
  20.0550 = 26.0725 (−3.0e-10). **At B = 3 it leaves +1.116 Mt
  unexplained — recorded, not rounded away.**
- **TOO LONG IS NOT JUST RENT — and BELIEF PICKS THE MIX.** Expected a
  plateau from B = 8; measured 508 → 1,602 → 2,543 → 2,543 → 3,894.
  Beyond B\* the regret is a **self-inflicted LNG shortage in months
  4–6 (100% LNG) while 26–31 Mt sits unused in the SPR**. Through the
  strait inside the true window: **81.327 Mt at every belief ≥ 6 —
  M26's figure to the digit** — with crude 61.816 → 71.944 against LNG
  10.128 → 0.000, an exact swap. M26 said storage only picks the mix;
  so does belief. *Why B = 12 steps up again is NOT measured; the
  cycle-store guess in DATA_NOTES is labelled a guess.*
- **THE SCOPING FRAMING IS CORRECTED, not the kickoff rewritten.** "The
  LNG channel has nothing to say about duration" is true of the
  PRE-BUILD (seam 12.537 at every belief 4..12; **7.824 at B = 3**, so
  it saturates after one month) and FALSE of the DAMAGE: **LNG is
  32–37% of the tonnes a too-short belief strands.**
- **(a) B\* = 8, caused by the SPR's sourced 97.408 Mt capacity**, which
  carries **100.0%** of the crude seam's movement. Beyond it foresight
  unmet steps **15.4883 Mt a month, identical to nine digits** — the
  same 15.4883 that B = 7 over-builds. My 12–15 band missed by half a
  tonne because I divided the PERMANENT shock's annual unmet by twelve:
  the like-with-like rule, broken in an expectation. LNG tanks
  `china`/`brazil` move with belief at a flat LNG total — M61's tie;
  nothing is read off it.
- **(c) REPEATED DISCOVERY BUYS NOTHING: ladder − single = 1.5e-10,
  6.5e-11, 0.0** from first beliefs 3, 4, 5 (toy: exactly 0). Measured
  reason: nothing is drawable at a catch-out, so there is no
  intertemporal choice left for better news to improve. **All the
  damage is done by the FIRST belief.** Not measured, and said so:
  revisions arriving BEFORE the believed end (no sourced revision
  calendar exists to aim it); the too-long direction cannot repeat.
- **(d) THE MACHINERY COMPOSES WITH `announced`; THE ECONOMICS DO NOT,
  AND THE INTERACTION FLIPS SIGN.** At no warning (a = 3) one month too
  short costs **6.47 against 6,869.99** — no pre-build to fall short
  of — while one month too long costs **1,184 against 299 (4.0×; 5.7× at
  a = 2)**: a world already short of stock that expects a long closure
  rations against months that never come. **There is no single "cost
  of duration ignorance"; M67's exchange rate must state the
  announcement month it is read at.**
- **RECOMMENDATION (the human decides)**: build **(a) single re-learn**;
  if (b) is ever wanted it extends `solve_surprise`'s stitch, never
  `solve_rolling` (a hedged LP every month is a different question),
  with belief == truth DELEGATING to `solve_surprise` so the reduction
  is bit-exact for free; **M68 console: YES, minimal** — this phase
  yields a parameter a person can turn with a visible consequence,
  unlike Phases 12 and 13.
- Deferred to M66, found here rather than there: (1) `solve_surprise`'s
  assembler ASSERTS the committed head never goes short and a believed
  head does — `_assemble_path` tolerates it but returns an empty
  `shortage_detail`; (2) `solve_surprise`'s `announced <= first physical
  month` guard forbids a mid-window tail, so the new entry point needs
  its own rule. Direction tests on the duration figures are M67's, with
  the scorecard (the spec's §5 list) — until then
  `duration_probe.json` is a dated record with no guard, **logged here
  so it is not the next leverage_census.**
- Open bugs: none. `verify.py` passed first try on an idle machine,
  consistent with M64's thin-startup-margin note (run it AFTER the
  suite, never beside it).
- Decisions:
  * **The honest denominator is the SAME-TRUE-WINDOW foresight twin**
    (and the same announcement month in row d). The kickoff's "its own
    believed-duration twin" reads either way; this follows M36's rule
    and is flagged in DATA_NOTES for the human to overrule.
  * **The probe scores its own expectations from the run**, so a re-run
    on a changed world re-scores itself instead of carrying stale
    verdict prose.
  * **Row (c) ran on the real event as well as the toy**, which is more
    than the spec's "on toys": the toy validates the instrument, but
    "does (b) buy anything" is a question about the real world, and it
    cost five extra solves.
  * **An instrument bug was suspected and ruled out before the strait
    under-use was believed**: the caught-out tail was solved by hand
    and sits at its ceiling; the under-use is in the BELIEVED plan's
    month 3, where it belongs.


## 2026-09-20 — M65's stop answered (the human's choice, recorded; no milestone)

- **The human chose ALL THREE recommendations (2026-09-20):** (1) M66
  builds shape **(a), the SINGLE RE-LEARN**; (2) **M68, the console,
  RUNS**, minimal; (3) **the honest denominator stands as M65 read it**
  — a wrong-belief figure is compared against the foresight solve of
  the SAME TRUE WINDOW (and the same announcement month), never the
  believed window's. Repeated discovery (b) is NOT built; M65's note on
  which machinery it would extend stays on file for a later phase.
- Open bugs: none.


## 2026-09-20 — M66: the mechanism — solve_duration_surprise, the single re-learn

- Shipped: `shock.solve_duration_surprise(world, scenario,
  believed_end=None, announced=1)` beside `solve_surprise`,
  `solve_hedged` and `solve_rolling`; `shock.physical_window`; the CLI's
  `--believed-end B`; one ADDITIVE solver field,
  `Solution.period_shortage_detail`; `tools/m66_reduction.py` (the
  proof); five new invariant tests. `VALID_OPS` still **8**; `solve()`
  still takes `world` and nothing else. Suite **341 passed, 5 skipped** (was 336; +5);
  `verify.py --restart` PASS.
- **THE MECHANISM IS M65's `chain()` MOVED INTO THE ENGINE, and it
  reproduces the probe to 0.0e+00** on all three cases tried (a=1 B=5:
  45,581.6054; a=1 B=9: 40,313.1399; a=2 B=7: 42,372.6708 — the last a
  THREE-stage stitch). The world learns of the shock at `announced`,
  believes it ends at `believed_end`, commits to that plan until the
  first month reality contradicts it — `L = min(B, E) + 1` — then learns
  the whole truth and re-plans. Up to three pure foresight LPs
  (baseline / believed / truth) on `_remaining_world`; no policy rule
  anywhere. A one-month tail uses M47's `solve_block`, so its tanks stay
  live and no refusal was needed.
- **THE REDUCTION IS BIT-EXACT, PROVED TWO WAYS** (`python
  tools/m66_reduction.py`): the project's own `snapshot.compare` reports
  **0 differences** AND a no-tolerance pass reports an exact gap of
  **0.0e+00**, on four pairs — no belief and belief == truth at full
  warning against `solve(apply(...))` (bill 38,711.617913), belief ==
  truth at announced 2 against `solve_surprise(.., 2)` (40,680.952762),
  no belief at announced 3 against `solve_surprise(.., 3)`
  (51,044.974214). Bit-exact for free, because the reductions are
  DELEGATIONS (the M35 a=1 / M39 S=1 / M47 h=0 pattern).
- **THE SOLVER CHANGE MOVED NOTHING**: pre/post snapshots of the real
  baseline with only `solver.py` swapped — **ZERO differences above
  1e-9**. (`snapshot.py diff` is NOT that proof and I briefly misread it
  as one: it compares against the frozen PHASE 1 fixture, and its 1,460
  differences are Phase 1 -> today. The valid comparison is `compare`
  on a before/after pair, which is what was run.)
- **WHY THE SOLVER NEEDED ONE NEW FIELD.** M65 had flagged that
  `solve_surprise`'s assembler cannot be reused: it takes the tranche
  story from its tail's stage-wide aggregate, which is only right
  because its committed head never goes short — and it ASSERTS so. A
  believed head DOES go short (M65: LNG in months 4-6 under a too-long
  belief). The aggregate covers months the stitch never commits, so the
  honest source is per-month: `period_shortage_detail` = {node,
  commodity, tranche, month, unmet, bound_dual (the month's RAW upper
  marginal)}, added beside `shortage_detail`, which keeps its annual
  meaning. The solver's own numbers, not a reconstruction — M35's
  `period_costs` precedent.
- **THE PRICE IDENTITY, RE-VERIFIED LIVE.** On the real dataset:
  `price == dual + shortage_bound_dual` to **9.3e-15**, and the bound
  dual == sum(share x tranche bound dual) to **1.4e-17**, asserted
  NON-trivially (some tranche bound must actually price, or the identity
  was checked on zeros). On a tranched toy, post-learning months against
  perturb-and-resolve with the bump riding WITH the information
  structure (M34's rule): a cut-off month prices at exactly **540 = 0.6
  x 700 + 0.4 x 300** and an open month at the freight, **5**, both
  within 1e-4 of the measured derivative. Committed months carry the
  believed plan's duals and are MARKED — `pre_announcement` (baseline
  months) or `believed_duration` (wrong-belief months); nothing invents
  a corrected price.
- **The theorem, armed**: a wrong duration is never cheaper than its
  SAME-TRUE-WINDOW, SAME-ANNOUNCEMENT twin, pinned on the real dataset
  at beliefs 5 and 7 and at announced 2. M65's direction (too short > 10x
  too long > 0) is pinned loosely; the figures themselves are M67's.
- Deferred: the like-with-like tripwire and every scored figure -> M67's
  scorecard, as the spec lays out. `solve_rolling`'s private `absorb`
  and the new module-level `_absorb` are ~12 duplicated lines; left
  duplicated ON PURPOSE rather than refactoring a shipped mode mid-phase
  (rule 3) — a tidy-up candidate, logged so it is a decision and not an
  oversight.
- Open bugs: none.
- Decisions:
  * **`believed_end=None` delegates BEFORE any other rule runs.** The
    first draft called `physical_window` first, which would have made a
    two-window scenario — one that never asked a duration question —
    newly refusable. Caught before it shipped and pinned by
    `test_the_duration_belief_is_a_question_and_its_absence_is_today`.
  * **ONE ENDING per scenario is the stated v1 limit — and the first
    cut of that rule was WRONG, caught by reading ahead to M67 before
    this milestone was committed.** It required one shared WINDOW, which
    refuses `spr_2022`: a PHASED embargo (sea lanes 3-12, pipelines
    6-12) — the very scenario M67 must score. A believed END is a claim
    about the ending, so changes must share an END month and their
    starts may differ; a phase that would only start after the believed
    end is not believed in at all and is learned with the rest of the
    truth. `physical_window` returns (earliest start, shared end).
    Driven on 2022 including the hardest case — believed end 11, a
    ONE-MONTH re-plan through M47's `solve_block` — regret 0.9105,
    unmet 0.0000.
  * **`--believed-end` REFUSES to combine with `--contemplate` or
    `--feared`** (it was silently ignored in the first cut — found by
    driving the CLI). The M41 rule: knowledge modes that do not compose
    say so. Being wrong about the length of something merely FEARED is a
    different question, and nothing answers it yet. It DOES compose with
    `--announced`, which M65 measured.
  * **No record file for the reduction proof.** The property is pinned
    in the suite; a JSON beside it would be one more artifact to go
    stale in place (M64's lesson).
  * **A test of mine was wrong, not the engine**: an empty scenario
    never reaches the "nothing physical" rule because `plan()` already
    refuses it with a better message. The case that does reach it is an
    authorisation-only scenario, and that is what the test now uses.


## 2026-09-20 — M67: the backtest — what a wrong duration costs

- Shipped: `tools/m67_duration.py` + `snapshots/duration_scorecard.json`
  (both events, 39 cells, through the ENGINE's
  `solve_duration_surprise`); `test_the_duration_backtest_direction_holds`
  (re-measures live; PROVED TO FIRE by moving a recorded regret 5.0 off
  its value). Five expectations git-committed (`61c65dc`) before the
  first run: **four held, one wrong.** Every 2026 figure at full warning
  reproduces M65's probe to the digit. Suite **342 passed, 5 skipped** (was 341; +1);
  `verify.py --restart` PASS.
- **THE VERDICT: ASYMMETRIC 23 TO 1.** One month too short costs
  **6,869.99 (17.7% of the 38,711.62 bill; 12.31 Mt unserved)**; one
  month too long costs **299.05 (0.8%; rent)**. The bracket — never
  cheaper than the same-true-window, same-announcement twin — holds in
  all 39 cells.
- **2022 SCORES ZERO, the third instrument to say so**: largest regret
  **3.8484**, largest unmet **0.0000 Mt**, over 18 cells (beliefs 3-11
  at full warning and at the sourced month-3 announcement) — 0.056% of
  2026's one-month-short regret. M25: it reroutes rather than removes;
  M36: knowledge-insensitive; M67: duration-insensitive. The regrets are
  not even monotone in the belief — freight noise, and nothing is read
  off their order.
- **THE EXCHANGE RATE DOES NOT ADMIT ONE NUMBER (spread 3.06x), and the
  SHAPE is the headline.** Losing ONSET warning is CONVEX (1,969.33 then
  12,333.36 — the second lost month costs 5.3x the first, because the
  pre-build saturates on two months' logistics); losing CONTINUATION
  warning is NEAR-LINEAR (6,870 / 7,206 / 7,532 a month). So a month of
  continuation warning is worth **3.49x** a month of onset warning read
  at one month, and **1.14x** read at two. **Warning that a shock is
  coming has increasing returns that then run out; warning that it will
  continue pays the same every month.** And the rate is itself
  conditional on the announcement month (M65 row d): the continuation
  curve's first point is 6,870 at announced 1 and 6.47 at announced 3.
- **M36's figures were READ FROM ITS SCORECARD, not the kickoff** — the
  spec's quoted 28.76 / 52.58 / 67.98 Mt are from an older dataset;
  today's scorecard reads 0 / 7.37 / 31.59. The tool cross-checks the
  scorecard against its own solves to 1e-3 and refuses to read an
  exchange rate off a stale one. **The fifth sighting of the M62.5
  class, and the first one caught BEFORE it was copied anywhere.**
- **THE LIKE-WITH-LIKE TRIPWIRE IS ARMED.** At belief 7: honest twin
  **+299.05**, believed-window foresight **-977.98** — the wrong
  denominator says being wrong is CHEAPER than knowing, which the
  theorem forbids of the right one. The test re-measures both live and
  requires opposite signs and > 500 between them. A firing is a
  STOP-and-report.
- **The one wrong expectation (e3), and it failed for a reason this
  phase had already measured.** At no warning, the shortest belief costs
  **9,805.14**, not "under 8,000": the extra unmet is **8.388 Mt** —
  the same one-month crude gap (8.38) every caught-out month shows —
  because stock dumped inside a believed window displaces production
  and IS lost (M65's second channel). I had generalised from the
  belief-4 cell, which really is a pure mix swap.
- **New at no warning: the too-long penalty is FLAT — 1,184.21 at
  beliefs 7, 8 AND 9**, 1.573 Mt of crude whatever is believed. With no
  pre-build there is one mistake available and any over-belief makes it.
- **Sensitivity, zero sign flips**: carry +/-20% moves the too-short
  regret -0.20% / +0.21% (a shortage does not care what a tank costs)
  and the too-long regret +10.7% / -12.2%; window +/-1 moves the
  asymmetry 41.46 / 12.88, almost all of it on the too-long side (174 /
  299 / 552), which climbs as the truth nears B* = 8.
- Deferred: nothing new. Still unmeasured and labelled: revisions
  arriving before the believed end; why M65's belief-12 row steps up;
  the un-decomposed remainder of the too-long carry sensitivity.
- Open bugs: none.
- Decisions:
  * **The exchange rate is read at STATED points and `admits_one_number`
    is COMPUTED** (spread < 1.25), so the guard the kickoff asked for is
    a field in the record rather than a sentence in a write-up.
  * **`duration_probe.json` (M65) stays a dated record with no test**,
    by M60's precedent; its live successor is this scorecard, which is
    armed. Said here so the unguarded file is a decision.
  * **An operational note for every future milestone: the full suite now
    takes ~25 minutes and outlives the tool's 10-minute cap.** Launch it
    DETACHED (PowerShell `Start-Process`, output to a file with a
    completion marker) and never edit the tree under it — a run that
    finished green on a half-edited tree was discarded at M66 for
    exactly that reason.


## 2026-09-21 — M68: the console — the world's guess on screen (PHASE 14 COMPLETE)

- Shipped: the duration control on the console — **"the world expects
  this to last: [as long as it does / until month N]"** — POSTed as
  `believed_end` through the still-stateless `/api/shock`, which runs
  `shock.solve_duration_surprise` (composes with `announced`; refuses
  `contemplate` / `rolling` with a plain-English 400, the M41 rule).
  `mapview` builds `vm.believed` — `believed_end / true_end / learned_at
  / direction`, a server-built `stamp` and a hover `detail` — and the
  MISJUDGED stamp follows the SERVER's answer, never the select (the
  M37/M41 rule): a belief equal to the truth comes back with no stamp,
  because M66 makes it the ordinary solve. `FORESIGHT_EXPLAINER` (shared
  CLI/console, the M15 rule) gains its DURATION MODE sentence. Three new
  tests in `tests/test_app.py`. Suite **345 passed, 5 skipped** (was
  342; +3), in **5 min 18 s** launched detached on an idle machine —
  M67's ~25 minutes was not reproduced and is not explained here; the
  detached launch stays the default. `verify.py --restart` PASS, run
  after the suite and never beside it.
- **DRIVEN LIVE, TO THE DIGIT** (`hormuz_2026_timed`, truth shut
  Mar–Jun): no belief **38,711.6** (twin); until May **45,581.6** (unmet
  12.3 Mt, stamp "caught out"); until June = the truth, **38,711.6** and
  no stamp; until July **39,010.7** (unmet none, "over-prepared"); until
  July with the news at month 2 **42,372.7** (unmet 15.8 Mt, SURPRISE and
  MISJUDGED both lit — the two ignorances compose on screen as M65
  measured they compose in the engine). Every figure matches the CLI to
  its printed digit and `duration_scorecard.json` (45,581.6054 /
  39,010.6677 / 42,372.6708 / twin 38,711.6179; unmet 12.3087 / 0 /
  15.7529) to the console's rounding. A belief before the shock starts
  is refused with the engine's own sentence on the status line; a fear
  and a belief switch each other off visibly. **Payload against M33's
  ceiling** (1.4 MB; M33 measured 868 KB): duration responses 940–957
  KB, the twin 929 KB, the page 922 KB. **Zero console errors** on a
  clean page load — the only entry in the session's log was the 400 I
  provoked on purpose (request .14, believed end 2), confirmed from the
  network log rather than assumed.
- **RESUMED FROM AN INTERRUPTED SESSION.** The first cut of this
  milestone was found UNCOMMITTED in the working tree (six files, no log
  entry) and was audited against the engine, the CLI and the scorecard
  before anything was built on it. Its wiring was right; two things were
  not, and a third turned up beside it — all three found by DRIVING it,
  none by the suite:
  1. **The stamp was a ~200-character paragraph in capitals**, wrapping
     into a two-line block beside siblings that are ~60-character
     captions. Now split: `stamp` says what happened ("MISJUDGED —
     expected to end in May; it ran on to Jun: caught out", pinned at
     <= 90 characters) and `detail` rides as the hover slip — the month
     it learned, that earlier months are the believed plan priced by its
     duals, and **the phase's honest denominator: the cost of the mistake
     is this bill less the same shocks' bill with no belief**, because
     the console's bill has compared against the BASELINE since M5 and
     under a belief that change contains the shocks too (+2,654.4 at a
     July belief, of which the mistake is 299.05).
  2. **The MISJUDGED stamp stayed lit after CLEAR ALL** — alarm ink on
     the undisturbed baseline, which DESIGN.md reserves against. Fixed
     for M68's own stamp: an empty list takes it down (the belief stays
     selected, like every knowledge control). Verified live on a fresh
     load: no `.warn` stamp visible, bill back to 36,356.3.
- Open bugs:
  * **PRE-EXISTING, found by driving M68, NOT FIXED (rule 3): the
    SURPRISE (M37), HEDGED (M41) and ROLLED (M49) stamps have the same
    flaw** — CLEAR ALL returns the page to the undisturbed baseline and
    leaves them printed in the alarm ink. SURPRISE was reproduced live
    (it stayed lit over a 36,356.3 / unmet-none baseline); HEDGED and
    ROLLED were READ, not driven — `applyMods`' empty-list branch
    updates none of the three stamps, so they share the path. The fix is the one
    M68 applied to its own stamp (call each update function with null in
    `applyMods`' empty-list branch); it touches three shipped milestones,
    so it waits for the human. No test guards the reserved-ink rule
    anywhere in the suite — worth one if the fix lands.
  * **PRE-EXISTING OBSERVATION (M24), not on screen:**
    `vm.report.bill.freight_before` subtracts the SHOCKED world's
    carrying charge from the BASELINE bill — correct when M24 wrote it
    (the charge was a constant), stale since M31 made it
    scenario-dependent. The same baseline reads freight 12,113.4 beside
    the no-belief twin and 12,207.7 beside a May belief. No template or
    JS reads it; M24-era tests pin the one-rent formula. Logged so it is
    a known quantity before anything puts it on screen.
- Deferred: **the regret itself on screen** — solving the no-belief twin
  inside the same request (+~0.7 s, still stateless) would print
  "+6,870 against knowing" instead of leaving the reader to subtract.
  Not built, because the spec asked for the minimal control; offered to
  the human as a choice. Phase 15's list is unchanged.
- Decisions:
  * **`modLabel` needs NO case, and the spec's line is recorded as not
    applying rather than silently skipped.** It is M27's rule for OPS;
    the belief is a parameter of the question (`VALID_OPS` still 8), it
    never enters `state.mods`, so it never reaches `modLabel`. Like
    `announced`, it lives in its own console row with its own stamp.
  * **The select says "until month N"** like its siblings ("at month N",
    "revealed at month N") and the spec's own wording; the STAMP names
    months (M33). Renaming all three selects would touch M37/M41's
    markup, and was not done.
  * **The explainer's term is aligned to the CLI's**: "same-true-window
    twin", as `shock.py`'s report and `solve_duration_surprise`'s
    docstring say it (the first cut wrote "same-window twin").
  * **The new payload test reads M33's ceiling** (`M33_PAYLOAD_CEILING`,
    now one constant) instead of copying 1_400_000 — a figure belongs
    to the test that set it (the M62.5 rule's spirit).
  * **Operational: bare `python` on this machine is the SYSTEM
    interpreter, with scipy 1.18.0; the project's `.venv` has 1.18.1**,
    the version CLAUDE.md's LP notes were probed against. `verify.py`
    and the launch config already use the venv; every figure and test
    in this entry ran under `.venv\Scripts\python.exe`. A quick test run
    under bare `python` passed and was discarded for that reason.


## 2026-09-21 — M68.5: every knowledge stamp comes down (the bug M68 found, fixed on the human's yes)

- Shipped: `applyMods`' empty-list branch (`static/map.js`) now (1)
  SUPERSEDES any solve still in flight (`++applySeq`, exactly what a
  newer click already did) and (2) takes all FOUR knowledge stamps down
  — SURPRISE, MISJUDGED, HEDGED, ROLLED — by calling each
  `update<Name>Badge(null)`. One new test,
  `test_an_emptied_shock_list_takes_every_knowledge_stamp_down`: it reads
  the template's `.warn` stamps and requires, for each, an
  `update<Name>Badge` in `map.js` that the empty-list branch calls with
  null, plus the supersede. **Written first and PROVED TO FIRE twice**:
  red on the unfixed code at the supersede check, red again at SURPRISE
  with only the supersede line in, green after the full fix. Suite
  **346 passed, 5 skipped** (was 345; +1), in **10 min 39 s** — against
  M68's 5 min 18 s on the same machine the same day, so the suite's
  runtime varies by 2x and neither figure is "the" duration; launch it
  detached either way. `verify.py --restart` PASS, run after the suite.
- **The human said yes (2026-09-21)** to the M68.5 that M68 proposed.
  The fix touches three shipped milestones (M37, M41, M49), which is
  why it waited for the answer (rule 3) instead of riding in M68.
- **A SECOND DOOR, found by reading before fixing and reproduced before
  it was believed.** The empty-list branch never bumped `applySeq`, so a
  solve still in flight when CLEAR ALL was pressed was ACCEPTED when it
  landed. Measured on the unfixed code: CLEAR ALL half a second into a
  hedged solve, and six seconds later the header read **37,091.3
  (+735)**, the map was in shocked mode, HEDGED was lit — and the chip
  list was EMPTY. Worse than a stray stamp: the whole page showed a
  shock its own list said was not there. Included under the same yes
  because it is the same symptom (the shocked state back after CLEAR
  ALL) through a second path, and flagged here so it reads as a
  decision rather than a silent extension.
- **Driven live on the fixed code** (fresh load, `hormuz_2026_timed`):
  SURPRISE + MISJUDGED lit together (42,372.7) → CLEAR ALL → no stamp,
  36,356.3, both controls still selected; HEDGED (37,091.3) → cleared;
  ROLLED (37,858.4) → cleared; **the race under the hedge AND under the
  roll** — each late reply arrived (200 OK in the network log) and was
  discarded, and the page stayed on the baseline with an empty status.
  **Zero console messages of any kind.** HEDGED was reproduced live on
  the unfixed code this time (M68 had only read it); ROLLED's pre-fix
  behaviour was not driven — it shares the path, and was driven after.
- Deferred: nothing new. M68's offer (the regret against the no-belief
  twin, on screen) still stands, unbuilt.
- Open bugs: none known. Left as they are, deliberately, and recorded
  so they are decisions: (a) a REFUSED request (400) still leaves the
  last good solve on screen WITH its stamps — consistent, since the
  stamps describe what the map shows; (b) the "baseline" VIEW button
  with a shock still loaded keeps the stamps up (read, not driven) —
  the console still holds that shocked solve.
- Decisions:
  * **Four explicit calls, not a class-driven "hide every `.warn`"
    helper.** Each stamp keeps following its own function (the M37/M41
    rule — the badge follows the server's answer, and "no solve" is an
    answer of null), and the test makes a fifth stamp's omission fail
    BY NAME.
  * **The test reads `map.js` and the template as TEXT**, because the
    console has no JS runner; the precedent is M62.5's markup grep. It
    is tied to the branch's shape (`if (state.mods.length === 0) {` to
    its first `return;`), so a refactor makes it fail loudly rather
    than pass silently.
  * **The roll took 9.7 s here** against the console's "about half a
    minute" (M49 measured ~29 s). The warning text was not changed: it
    was measured once, and a slower machine should still be warned.


## 2026-10-20 — Phase 15 scoped: data hardening round 4 — the price of the last tonne (no milestone; spec drafted, awaiting review)

- Shipped: `chokepoint_phase15_kickoff.md`. No code, no dataset change —
  a scoping session. **Phase 15 is DATA HARDENING ROUND 4**, chosen by
  the human from a four-option hand ("a") — over risk aversion and the
  objective, dreading two things at once, and floating storage — the
  item the Phase 14 spec's §5 said should be Phase 15's first
  consideration, because M64 re-aimed the census precisely to aim it.
  The phase runs **M69–M71** (census confirmed + hunt with a STOP; the
  data; the re-run and a new SWEEP), with no console and no engine
  milestone — the Phase 12 precedent.
- **THE SCOPING MEASUREMENT, read off the committed census this
  session.** Of 77 recollection leaves, the top fifteen of twenty are
  ONE decision copied 31 times: the crude `inelastic core` stop-price,
  1,000/t recalled since M19.5, at 17.5k–18.4k per node and 18,491.23
  as a group — and ONLY under `hormuz_closed` (0.00 in the baseline and
  under `hormuz_2026`). DATA_NOTES M19.5 already says the core's stop
  has NEVER been observed and the sourced record is a FLOOR (~$815/t,
  2011–2013), so the honest expected outcome is **a sourced BAND and a
  SWEEP of every published headline across it**, not a figure; the
  carried value is the human's choice at the M69 stop. The second block
  is remembered crude PRODUCTION (norway 17,817.50, the highest
  non-tranche leaf and monotone across all three worlds; argentina,
  the UK, india, australia, europe_med, turkey, ukraine), with M58's
  failed hunt recorded against it (STEO 3d folds them away; EIA IES
  changed its addressing; the Energy Institute workbook is crude+NGL).
- **A SUSPECTED DATA BUG, found at scoping and put at the front of
  M69**: `united_kingdom.production.crude_oil` and
  `india.production.crude_oil` carry the IDENTICAL recollection,
  34.8568 Mt/yr (`data/world.json` lines 2050 and 4016) — a copied
  value, not a coincidence, and both leaves rank (6,935.63 / 6,917.04).
  The Phase 12 precedent is the OECD Europe double count, found by a
  review and confirmed at M56.
- Also in the round, each with its rule in the spec: the four LNG
  `switchable` stop-prices (303.01 recalled, 4,059.66 as a group,
  identical under both shocks); the TEN unsourced LNG opening levels
  (M60 measured they decide WHICH tank, never HOW MUCH — realism in the
  dataset, not a different answer, said so); argentina's missing tank
  (storage capacity, never send-out); the LNG consumption
  recollections, gated by the 0.5% world-total reconciliation; and the
  overland commodity SPLIT on the four `share 1.0` corridors — a
  curation choice for the human, never narrowed silently, and moved as
  a set if at all (M58.9's lesson).
- **Two things the spec names as STOP-and-report rather than pins to
  move**: M67's like-with-like tripwire and M61's location guard. And
  one new data product: the `band` on a tranche-value leaf (loader-
  accepted, solver-ignored) with `snapshots/stop_price_sweep.json` read
  off it, so the sweep lives in the data and not in a tool's constant.
- Deferred to Phase 16, carried in the spec's §5: risk aversion and
  the objective; dreading two things at once; floating storage;
  revisions before a believed end; the fixed-total pooling premium; the
  regret on screen (M68's offer, still open); M24's `freight_before`.
- Open bugs: none. Nothing in the repo changed this session but this
  file and the new spec. **Next: the spec review (the r2 step every
  phase since 10 has had), then M69.**


## 2026-10-21 — M69: sourcing pass 7 — the census confirmed, then the hunt (PHASE 15 BEGINS, AND STOPS HERE)

- Shipped: `tools/m69_stage.py` + `data/m69_staging/` (six files:
  census confirmation, the production block, the crude core band with
  its burden table and the stop's own table, the LNG set, the overland
  splits, the failed hunts) and the M69 findings memo in
  `DATA_NOTES.md`. **The dataset is untouched** — that is M70's job, after
  the stop. Suite **346 passed, 5 skipped** (M68.5's count exactly — a
  staging milestone adds no tests, the M56/M60 precedent), 4 min 52 s
  detached; `verify.py --restart` PASS, run after the suite.
- **THE CENSUS IS CONFIRMED TO THE DIGIT.** `--survey` reproduced M64's
  aim table, and a fresh census (549 s) compares with the committed file
  at a worst leverage gap of **0.000e+00 over 77 leaves**, both groups
  identical; the committed file was restored (only timestamps differed).
- **THE DUPLICATE FIT NEITHER COUNTRY.** 34.8568 Mt stood on both the UK
  and india; the UK's own statistics say **28,826.73 kt** of crude in
  2025 (DESNZ ET 3.10, NGLs separate) and EIA's crude-only series says
  india **581 kb/d = 28.93 Mt**. A stale figure in two places, not a
  copy; both replaced at M70.
- **THE CRUDE CORE LANDS AS A BAND, as the spec predicted, and its
  ceiling is DERIVED from four fetched inputs.** Floor **815.5 $/t** —
  2011's $111.26 Brent re-read from the registry's own documents, with
  demand +1.2% — OBSERVED. Ceiling **1,548.8 $/t** — the 1980 world oil
  burden (**6.80% of GDP**, the most the world has ever spent on oil)
  applied to 2025 consumption and income — DERIVED by precedent. An
  equal-burden anchor **1,096.6** (the 2011–13 regime's 4.82% at 2025
  income); the 1,000 placeholder is 4.39%. Inputs: EIA IES world
  consumption 1980–2024 (the route M56 logged as changed, **re-opened by
  capturing the page's own JSON call and decoding its bitmaps against
  the server's echoed filter** — the same route then gave the whole
  production block), STEO 3a for 2025 (104.40 Mb/d), EIA prices (Brent;
  the 1980 imported RAC), World Bank GDP. **No per-nation
  differentiation exists in any source; the core stays one block.**
- **THE STOP TABLE SAYS WHAT THE BAND CAN MOVE: ONLY `hormuz_closed`'s
  BILL.** All 31 core values set to each candidate: baseline bill
  36,356.26 at every value (prediction (i) confirmed before M70),
  `hormuz_2026` 132,581.2 and the timed 2026 event 38,711.6 at every
  value (the core never binds there — M64's depth rule), and
  `hormuz_closed` **328,424 / 345,482 / 354,413 / 396,222** at floor /
  carried / anchor / ceiling with its unmet **411.539 Mt identical** in
  every row. The number prices a fixed shortfall; it does not change it.
  So M67's asymmetry, M62's pooling premium and M40's implied fear cannot
  move with it, and the M71 sweep will say so by construction.
- **THE PRODUCTION BLOCK LANDED ON THE CRUDE-ONLY MEASURE, all nine
  nodes, one route, with the regulators as cross-checks.** EIA IES 2025,
  crude including lease condensate: norway 1,858 kb/d (92.53 Mt; Sodir's
  December release says **106.8 MSm³ of oil** in 2025, which is 1,840.6
  kb/d + ~19 condensate — **0.1% apart**), united_kingdom 616 (native
  28.8267 Mt carried), india 581 (28.93), argentina 794 (39.54; IAPG/SE
  46,983,347 m³, 2% above), australia 246 (12.25), turkey 125 (6.22; the
  ministry's 47.9 Mbbl = 131 kb/d via press), ukraine 31 (1.54),
  europe_med 94.5 (4.71, Italy + Croatia + Greece), qatar 1,297 (64.59 —
  matches the recollection to the digit).
- **ARGENTINA'S TANK LANDED, AND THE M28 PARSER HAD MISSED IT**:
  GIIGNL 2026's terminal table lists Escobar (Excelerate Expedient FSRU,
  **125,000 liq m³**, 6.1 MTPA, start-up 2011) — 0.0525 Mt at 0.42 t/m³,
  a storage figure never a send-out. The row's label sits on its own line
  in the PDF text and the M28 regex did not expect it; its coverage
  counter never saw the row. Logged as an instrument gap.
- **TWO EUROPEAN OPENINGS LANDED from GIE's ALSI** (daily LNG in tank by
  country, read through the site's own JSON endpoint from the page; gas
  day 2025-12-31; the twelve countries sum to the EU row): **europe_nw
  0.7257 Mt, europe_med 1.3152 Mt** at 0.42 t/m³, both under their
  capacities. The UK reports no data. India is a stale candidate (JODI
  2024-09, 0.202 Mt, fifteen months old) and southeast_asia a partial one
  (Thailand + Philippines, 0.268 Mt); china, brazil, mexico and
  north_africa have no stock series; turkey's JODI stock is underground
  storage — refused. GIIGNL's import table gives the four LNG consumption
  recollections (turkey 12.0, brazil 1.9, mexico 0.4, argentina 1.0).
- **THE OVERLAND SPLITS ARE A FINDING BEFORE THEY ARE A CHOICE.** Through
  the Kazakhstan–China corridor the operator reports oil cargo of
  **322,800 t** (Jan–Nov) and grain of **328 kt** (Jan–May): crude and
  grain are 3–4% of what crosses, where the model routes 28 Mt of them.
  The Georgian railway carried **13.3 Mt of everything** in 2025 and
  reports no crude category at all; the model's 20.6 Mt of Caspian crude
  on that lane exceeds the railway's whole traffic. RZD omits grain.
- Deferred: the data to M70 and the re-run plus sweep to M71, per the
  spec. The switching price stays M16's fallback (Wood Mackenzie's 2023
  European $10/mmbtu is a reference, not a carry).
- Open bugs: none. A tooling note: `energy.gov.au` and `energyinst.org`
  refused or timed out; Sodir and EIA's data browser refuse the fetch
  tool and were read in the browser pane.
- Decisions:
  * **EIA IES carried for the whole production block, regulators as
    cross-checks**, rather than a different source per country — one
    measure, one vintage, with the UK the one exception (native tonnes
    from its own accredited statistics, as `oil_annual_mt()` was built
    for).
  * **The ceiling is a share-of-income precedent and is labelled so.**
    No document observes the core stopping; a derived ceiling with four
    fetched inputs is the honest maximum, and the sweep is what makes it
    usable.
  * **The stop asks exactly two questions** (the core's carried value;
    the overland shares) and REPORTS the rest, per the spec.
  * **The staging is a tool, not a heredoc** — `tools/m69_stage.py`
    carries every figure with its document, so the memo is regenerable
    by one command (the M56 pattern).

**STOP HERE and wait for the human's two choices from the stop table.**


## 2026-10-21 — M69's stop answered (the human's two choices, recorded; no milestone)

- **The human chose (2026-10-21): (1) the crude core's carried value
  moves to 1,096.6 $/t — the DERIVED equal-burden anchor (the 2011–13
  regime's 4.82% of world income, at 2025 income), inside the sourced
  band 815.5–1,548.8, which rides on the leaf; (2) the four overland
  corridors' shares NARROW AS A SET, off the M69 throughput table, with
  one re-baseline at M70.** The India and southeast_asia opening
  candidates were reported as not recommended and are not carried.
- Open bugs: none.


## 2026-10-21 — M70: the data — the figures enter the world (STOPPED at four tripwires)

- Shipped: `data/world.json` rebuilt with the M69 haul and the human's
  two choices (`tools/build_world.py`: the core band, nine crude
  production figures, four LNG consumption figures, `lng_annual_mt()`,
  `OVERLAND_SHARE`, the ALSI openings, thirteen registry entries);
  `engine/world.py` gains two OPTIONAL fields — `band` on a tranche value
  (carried, solver-ignored) and `capacity_real` / `modelled_share` on an
  edge, the product checked as a chokepoint's is; `tools/m28_giignl_
  tanks.py` fixed for headerless rows and re-run (203 rows, one added,
  none moved); `snapshots/current.json` re-frozen; every scorecard
  archived under `snapshots/pre_m70/` with `EXPECTATIONS.md` committed
  before the regeneration (`4018a15`); two new invariant tests; six
  pins re-pinned with reasons. Suite **343 passed, 5 FAILED, 5 skipped** (8 min 01 s detached) — the five
  are the four tripwires and the producer-less record named below, every
  one with its reason on its face; `verify.py --restart` PASS.
- **THE DATA: recollection leaves 77 → 33, sources 72 → 85, 50 leaves
  changed, 12 added, 0 removed** — the table is in `DATA_NOTES.md` M70.
- **THE BASELINE MOVED 36,356.26 → 37,116.54 (+760.28): carry +468.46,
  freight +291.82; no shortage; no chokepoint saturates (max 0.592);
  the two narrowed corridors bind at their new ceilings.**
- **BOTH SPEC PREDICTIONS MEASURED.** (i) The core value moves nothing
  in the baseline: every core reset to 1,000 on the new world gives the
  identical bill and a flow gap of **0.000e+00**. (ii) An idle store's
  sourced opening raises the bill by exactly opening × carry —
  **europe_nw 0.7257 × 207.05 = 150.256, to the tonne** — while
  europe_med, already in seasonal use, rose 251.07 (its frozen floor
  272.31 less the seasonal carry it no longer pays below the floor);
  the full +468.46 decomposes to the hundredth across six stores.
- **THE CORRIDOR FINDING ON SCREEN**: with the Kazakhstan–China lane at
  1.12 Mt, Caspian crude goes by BTC to Ceyhan (55.6 of 59.75) and on by
  tanker to Mediterranean Europe — **Türkiye relays 20.61 Mt** — the
  route it takes in reality. Russian grain leaves the China rail lane
  (27.8 → 4.9) and the world's grain re-sorts; 165.5 Mt rerouted gross.
- **THE DATA SAID TWO THINGS BACK**: the 2022 backtest's Asian LNG
  shortage moved for the first time in seven data milestones (28.9 →
  29.2; +0.31 Mt net LNG demand and 2.04 Mt of frozen European tankage,
  consistent, not decomposed), and the Suez detour costs 45% more
  freight on a world where less Caspian crude reaches the Mediterranean
  overland. A cut-off crude node now prices at 1,073.0513 (0.93 × 1,096.6
  + 0.07 × 760.19) — the first time the 983.2133 pin moved, by
  arithmetic, in eight datasets.
- **Driven live**: europe_med's tanks "1.3 Mt opening, 2.2 Mt capacity
  (0.9 Mt of room to build)"; Norway "produces 92.5 of 92.5 Mt"; the
  2026 scenario under a May belief 47,507.4 (unmet 13.9), the MISJUDGED
  stamp, zero console messages.
- **THE REGENERATION (thirteen tools, all exit 0; 40 min detached) AND
  THE EXPECTATIONS, SCORED — 9 held, 4 wrong, and the four share one
  cause.** Held: 2022 still draws 100% at month 3 with zero unmet; the
  81.3273 Mt strait identity exact in every storage row; japan's pin
  still 0.0 (the tie survives; ties 10 → 11 with argentina's new tank);
  the clock identity 1.1e-10 with both terms' signs kept (cycle +286.84,
  seasons −131.07); the US grain trough still month 8 (amplitude 1.0878
  → 1.0725, inside ±3%); 2022 scores zero on duration (largest regret
  2.18) AND on foresight — 0.0578 → **0.0000 to the digit**, because the
  grain lane-month M59 found binding (russia__china) is no longer where
  the plans differ; the duration console figure 47,507.4 is the
  scorecard's to the digit; the census shrinks 77 → 33 leaves (inert 19
  → 14) and its top is now the LNG switchable group (4,078.5), the crude
  core and every production leaf gone from the list as predicted. WRONG,
  all four on the LNG channel: the value of foresight **31.59 → 37.52
  Mt** (I said under 1 Mt); the implied fear **0.17358 → 0.05945** (I
  said ±0.01); the implied hazard **0.0593 → 0.0463** (I said ±0.005);
  the 2026 event's unmet with no release **0.24 → 8.18 Mt**. The
  mechanism is in the fear file's own rows: `where_the_fear_sits` now
  lists europe_med 1.315 and europe_nw 0.726 — **the two FROZEN openings
  count as stock held at the seam**, so a far smaller fear reaches the
  target; and the same frozen floors removed 2.04 Mt of the free
  European tankage the world pre-built in, so the Hormuz twin's LNG
  gap opens. The crude side of the same moves is the sourced production
  block: ~17 Mt/yr less world crude surplus (UK −6.0, india −5.9,
  europe_med −5.3, australia −2.7 against norway +2.9), so a closure
  strands more (the 2026 twin's crude unmet 24.1 → 31.2). Duration's
  asymmetry 23:1 → **22:1** (7,918.95 against 355.96), the exchange-rate
  spread 3.06 → 2.45, still "does not admit one number".
- **THE QUESTION THIS LEAVES FOR THE HUMAN, stated here and at the
  checkpoint: FLOOR or CYCLE for the two European LNG openings.** The
  spec (and this milestone) wrote them as FLOOR stores — frozen, the
  baseline paying their carry. But ALSI is a daily series that shows the
  same seasonal swing JODI's monthly series showed for japan and korea,
  which is exactly M30/M31's argument for the CYCLE rule ("working stock
  with a seasonal job"). Frozen, these 2.04 Mt sit in the tanks the
  world used to pre-build in and are counted as precaution by the fear
  extraction; cycled, they would draw by the seam and rebuild by autumn
  as japan's and korea's do, and the four wrong expectations would
  likely reverse. A per-store curation decision (M30's rule), proposed
  as **M70.5** if the human wants it; nothing was flipped quietly.
- Deferred: the re-run's headline table, the sweep across the band, the
  census comparison and the direction tests' write-up → M71, as the
  spec lays out. The Australian Petroleum Statistics workbook (timed
  out) is a retry item. India's and southeast_asia's opening candidates
  were not carried (reported at M69 as not recommended).
- **STATUS: STOPPED, NOT DONE.** Four direction tests are RED by
  design — `test_the_implied_fear_extraction_direction_holds`,
  `test_the_implied_hazard_extraction_direction_holds`,
  `test_the_pooling_premium_scorecard_direction_holds`,
  `test_the_location_determinacy_table_is_committed` — each a tripwire
  on the LNG channel firing on the frozen-floor cause above, and a
  firing tripwire is a STOP-and-report, never a re-pin (the spec's own
  rule). They are re-pinned against whichever world the human chooses
  at M70.5. A fifth test is red for a different reason, below.
- Open bugs: **`snapshots/tranche_sensitivity.json` HAS NO PRODUCER IN
  THE TREE.** `test_the_sensitivity_records_exist_and_one_replays_live`
  re-solves the "ALL LNG cores x0.8" case and finds the stored record
  stale (unmet 167.5574 stored against 184.8776 live — the sourced
  production block's doing). The record was written at M19, re-scored
  at M19.5 and M20 (24 cases, both backtests) and regenerated at M57 —
  every time by a session script that was never committed; no tool in
  `tools/`, no commit in the history, carries its `fear_only_ladder`
  key. The guard exists; the instrument does not — the M64 lesson's
  mirror image. To be written as a committed tool (`tools/m70_tranche_
  sensitivity.py` or folded into `severity_sweep.py`) and regenerated
  after the floor/cycle choice, since it would need regenerating again
  anyway. Logged, not fixed: the notes have written the LNG carry as
  207.06 $/t-yr since M31; the dataset computes 207.05 — the data is
  right and the prose is a rounding.
- Decisions:
  * **The overland share is the M8 product ON THE EDGE, not a rewritten
    capacity** — `capacity_real` and `modelled_share` beside `capacity`,
    loader-checked, so a reader sees the sourced corridor and the argued
    slice separately; a sea lane or pipeline carries no share.
  * **Shares derived from throughput, labelled as bounds where they are
    bounds**: caspian__china 0.04 is the operator's own commodity mix;
    caspian__europe_med 0.517 and russia__china 0.12 are UPPER bounds
    (crude is not a reported category in Georgia; grain is not reported
    by RZD); caspian__turkey 0.38 is an extension of the Georgian transit
    mix. All written at the edge.
  * **The European openings are FLOOR stores, not cycle stores.** ALSI
    is a daily series and could argue a cycle; no such argument was made,
    so the stock is held and the baseline pays its carry — the spec's
    prediction, and the honest claim until someone makes the seasonal
    case per store (M30's rule).
  * **The M28 parser was FIXED and RE-RUN rather than the row hand-added**,
    and the diff proves the fix moved nothing else: 202 → 203 rows, the
    same three unparsed candidates, every other country unchanged.
  * **Expectations before numbers, again**: the scorecards were archived
    and `EXPECTATIONS.md` committed BEFORE the regeneration driver ran,
    so M71 scores a prediction rather than narrating a result.
  * **The first regeneration launch died silently** — a shell-in-shell
    command line mangled by quoting left no log and touched no file;
    the second is a Python driver that writes its own markers. Logged
    because the quiet failure is the kind this project hunts.


## 2026-10-21 — M70's stop answered (the human's choice, recorded; no milestone)

- **The human chose CYCLE (2026-10-21): the two European LNG openings
  (europe_nw 0.7257 Mt, europe_med 1.3152 Mt, GIE ALSI gas day
  2025-12-31) become CYCLE stores — working stock with a seasonal job,
  closing >= opening, never counted as precaution — on the same argument
  M31 made for japan and korea from JODI's monthly series: ALSI's daily
  series shows the seasonal swing.** M70.5 flips the two stores,
  regenerates every scorecard, re-pins the four tripwires against the
  chosen world, and writes the producer `tranche_sensitivity.json` never
  had.
- Open bugs: none new.


## 2026-10-21 — M70.5: the European openings CYCLE (the human's choice at M70's stop)

- Shipped: `tools/build_world.py` writes europe_nw's and europe_med's
  LNG stores with `boundary: "cycle"` and the ALSI seasonal argument in
  the note (one line per store; nothing else in the dataset moved);
  `data/world.json` rebuilt; `snapshots/current.json` re-frozen; every
  scorecard regenerated by a fifteen-tool driver AFTER
  `snapshots/pre_m70_5/EXPECTATIONS.md` was committed (`c060bc7`);
  **`tools/m70_tranche_sensitivity.py`** — the committed producer
  `snapshots/tranche_sensitivity.json` never had (M70's open bug); the
  four M70 tripwires re-read against the chosen world and re-pinned with
  reasons where they still moved; `tools/m61_locations.py` guards and
  records trial-vs-world ORDER; two generator verdicts (`m60_probe.py`,
  `m61_locations.py`) read their seam totals from their own rows instead
  of a 12.537 literal. Suite: first full run 346 passed / 2 failed (both the cycle world's, resolved below); **final run 348 passed, 0 failed, 5 skipped (14 min 01 s detached)**; `verify.py` PASS against a server restarted after the last edit.
- **THE BASELINE: 37,116.54 → 36,942.40 (−174.14 = carry −176.07,
  freight +1.93); prices unchanged; no shortage; nothing saturates.**
  The carry saved is not the floors' 422.6 of frozen rent: the LP
  re-sites seasonal stock (europe_med −169.11, europe_nw −127.06, china
  +108.59, brazil +11.52). The two tanks do what japan's and korea's do
  — drain first-chance (nw by month 1, med by month 7), rebuild by
  December.
- **THE REGENERATION, SCORED — 9 held, 5 wrong, and the five share ONE
  cause M70 could not see: a cycle store OWES its opening back by
  December, and in a shocked year that rebuild is DEMAND, tonne for
  tonne (M62's identity wearing a cycle store).** Frozen, the 2.04 Mt
  were a pre-build the dataset had done for free. Measured: value of
  foresight 37.52 → **39.56 (+2.0409, the two openings to the fourth
  decimal)**; too-long duration regret 355.96 → 476.78; korea's mandate
  cost 89.86 → 86.91 (not gas-local once Europe's tanks swing); the
  implied fear **0.059 → 0.152** (pre-M70 0.174; my ±0.02 band missed
  by 0.002); the hazard **0.046 → 0.0587** (pre-M70 0.0593, inside
  ±0.005) with the fearless baseline back at korea's 1.128 mandate.
  Held: the 81.327 strait identity (exact); japan's seam 0.0 (the
  ownership tripwire clears; premium 508.99, S\* 10.1569 identical);
  the clock identity 0.0 (cycle +288.77, five stores; seasons −131.08);
  census 33/20/4,078.5 identical; US grain path identical to the
  hundredth; 2022 zero on three instruments.
- **TWO INVARIANCES THE FLIP EXPOSED.** (1) The Hormuz twin's
  no-authorisation gap is **8.1776 Mt under floors and 8.1776 under
  cycles** — M70 blamed the frozen floors; it is the sourced crude
  production block via M26's mix rule, and the SPR release erases it
  by vacating the strait. (2) The foresight LNG seam total is
  **14.5258 whichever tanks hold it** (china and brazil take up exactly
  what the European tanks let go): quantity determinate, location a tie
  — M60's finding on a third instrument.
- **THE M70 LOCATION TRIPWIRE WAS A DRIVER-ORDERING ARTIFACT.** M61
  reads M60's committed free edge; both M70's and M70.5's drivers ran
  M61 BEFORE M60, so each compared the new world's instrument against
  the OLD world's trial (0.127 at M70; 0.739 here before the re-run).
  Run in order: **gap 1.6e-04 Mt, inside resolution.** The tool now
  writes `trial_predates_world` and withholds the verdict on a stale
  trial; the test fails BY NAME on it.
- **THE SENSITIVITY INSTRUMENT'S FIRST HONEST RUN**: 24/24 cases hold
  every conclusion on both backtests (unmet 184.88 / 29.23; cores fed;
  LNG through Hormuz 0); the 2022 shed's GEOGRAPHY moves in four cases
  (a buyer's switchable value ×0.8 makes it the cheapest to drop) —
  stored in the diagnosis column, never as a flip, per M20. The ladder
  reproduces M19's peel between premiums 260 and 313/t.
- Driven live: the fear input reads 15.17 from the regenerated
  scorecard; europe_med's store row shows the cycle (0 0 0 0 0 0 0 1 2
  2 2 1); `hormuz_2026_timed` hedged at the implied p reads 37,775.1
  against the insurance table's 0.8483 x 37,326.27 + 0.1517 x
  40,285.21 = 37,775.14, unmet 0.4 (= 0.1517 x 2.383), the HEDGED
  stamp, three chips naming their months, zero console messages.
- **TWO LATE TRIPWIRES from the full suite, both the cycle world's.**
  (1) The rolling tool's plateau classifier counted six FULL tanks
  (argentina months 8-11, brazil 8, europe_med 11) as fear-held in the
  fearless baseline -- held by their walls, not by dread; a third
  class, `capacity_held`, set apart as M58 set mandate-held apart, and
  the scorecard regenerated (fearless: 0 fear-held / 10 mandate-held /
  6 capacity-held). (2) Korea's mandate is NO LONGER PRICE-LOCAL:
  with Europe's tanks cycling its 1.128 Mt floor shifts the world's
  seasonal LNG build by a month and every LNG importer's annual price
  by exactly 7/12 of the monthly cryo rent (10.0649/t at 8 of 12;
  china 10.81; no crude or grain price moves). OVERTURNED and pinned
  as the measured shift, M57-style. (3) The console's hazard default
  was the last hardcoded measured figure (`mapview.IMPLIED_HAZARD`
  0.05932, M49; M62.5 left it); it now reads the rolling scorecard and
  the guard test covers it.
- Deferred: M71 as the spec lays out (the headline table, the band
  sweep, the census comparison, the direction tests' write-up).
  `hardening_scorecard.json` is Phase 12's dated record, not
  regenerated. The 207.06-vs-207.05 LNG carry prose rounding still
  stands in the notes.
- Open bugs: none new. The machine was shared with another project's
  twelve-worker job for the whole regeneration (driver 1 h 25 min
  against M70's 40 min; `verify.py --restart` could not bring the
  server up inside its 20 s and the server was started detached
  instead — the M68.6 margin item, now seen twice).
- Decisions:
  * **A cycle store is a decision, a floor store is a gift** — the
    sentence that explains all five wrong rows. Written into the
    boundary invariant in CLAUDE.md so the next data round reads it
    before writing an opening.
  * **Regeneration order is part of a cross-check's provenance**: M60
    before M61, now guarded in the tool and the test rather than
    remembered in a driver.
  * **The tripwires were re-pinned ONLY where the chosen world still
    moved them** (the fear window figures); two cleared on their own
    (ownership, hazard) and one was explained (location). Nothing
    widened.


## 2026-10-21 — M71: the re-run and the sweep — what the data moved, and how much of each headline is data (PHASE 15 COMPLETE)

- Shipped: `tools/m71_rerun.py` → `snapshots/hardening_scorecard.json`
  (37 rows before / floor world / after with the expectation per row;
  standing identities re-read from this round's records; the census
  compared; the sweep cross-referenced) and `tools/m71_sweep.py` →
  `snapshots/stop_price_sweep.json` (twelve headlines at the band's
  floor / recollection / carried / ceiling, the band READ FROM THE
  LEAF, the carried column cross-checked against the scorecards, the
  generators imported from the tools that published each headline);
  `test_the_stop_price_sweep_still_brackets_the_scorecards`; the M71
  memo in DATA_NOTES. Suite **349 passed, 0 failed, 5 skipped** (detached; the runner's completion marker was lost overnight but every dot is green); `verify.py --restart` PASS.
- **THE HEADLINE TABLE: 18 held, 19 moved as predicted, 0 unexpected.**
  The no-scarcity rows did not move (2022's zeros, three instruments);
  the identities are exact (strait 0.0 across the binding rows; release
  residual 0.0; value == pre-build 0.0; M62 closure 0.0; clock 0.0;
  M61/M60 1.6e-04). The IEA-wide release row has sat BELOW the strait's
  ceiling since M57 (min utilisation 0.18) and is listed apart.
- **THE SWEEP: ELEVEN ROBUST, ONE BRACKETED.** `hormuz_closed`'s bill
  is 342,987 at the floor, 373,758 carried, 423,258 at the ceiling —
  **109.466 Mt per dollar on either side, the core tonnes a permanent
  closure strands — with its unmet 428.8594 identical in every
  column.** The baseline, the 2026 event (bill and unmet), M67's
  regrets and asymmetry, M62's premium, M40's seam and event unmet at
  the implied p, and the census top group are IDENTICAL at every value:
  the core never binds in a world not short of crude (M64's depth rule,
  measured). Every carried value agrees with its committed scorecard
  (worst gap 2e-04, rounding).
- **THE CENSUS: 77 → 33 leaves, same aim, so one question asked twice.**
  44 leaves LEFT the list because they were sourced (the core ×31,
  norway's and the rest of the production block, four LNG consumptions,
  two openings); nothing inert became load-bearing; caspian grain
  consumption became inert. **The next hunt list, by rank**: the LNG
  `switchable` stop-price ×4 (303.01, group 4,078.5 — a gas-to-coal
  parity document), north_africa and norway LNG production (GIIGNL's
  exports table, already in hand — a quick win), iraq / uae / kuwait /
  qatar grain consumption (USDA PSD).
- Driven live: `hormuz_2026_timed` under a May belief reads 47,630.1,
  unmet 16 Mt, against the scorecard's 47,630.1184 / 15.948; the
  MISJUDGED stamp; zero console messages.
- Deferred: the Phase 16 hand (the human's choice at this STOP): the
  hunt list above; the mechanism items the Phase 15 kickoff set aside
  (risk aversion and the objective; dreading two things at once;
  floating storage; revisions before a believed end; the fixed-total
  pooling premium; the regret on screen; M24's `freight_before`); the
  Australian Petroleum Statistics workbook (retry); the `verify.py`
  startup margin (seen three times this phase under a shared CPU; M68.6
  still offered); the study-queue prunes (7 proposed at M68, unanswered).
- Open bugs: none new.
- Decisions:
  * **The sweep's columns are floor / recollection / carried / ceiling**
    — the retired 1,000 kept as a dated reference column so the round's
    move can be read on the same line, never as a live value.
  * **The implied fear is swept through its seam, not re-extracted
    four times**: identical seam and event unmet at the carried p at
    every value means the extraction lands on the same p by
    construction; the record says so in its honesty clause.
  * **`hardening_scorecard.json` is M71's record now**; M58's is kept
    under `snapshots/pre_m70/` as the dated Phase 12 artifact.
  * **The ceiling identity is read over the rows where the ceiling
    BINDS**; a storage row that un-binds the strait is a different
    statement and is listed apart, not averaged in.

**STATUS: PHASE 15 COMPLETE. STOPPED for the human's confirmation
before Phase 16.**


## 2026-10-26 — Phase 16 scoped: risk aversion and the objective (kickoff drafted, awaiting review)

- Shipped: `chokepoint_phase16_kickoff.md`. No code, no dataset change
  — a scoping session. **Phase 16 is RISK AVERSION AND THE OBJECTIVE**,
  chosen by the human from a five-option hand ("b") over data
  hardening round 5, dreading two things at once, floating storage and
  the small probes; the three scoping questions answered "write it",
  so every structural call is the builder's recommendation, stated as
  such. The phase runs **M72–M75** (probe with a STOP; the mechanism;
  the backtest; the console), the Phase 7/8 shape.
- **THE OBJECTIVE IS CVaR, as a PARAMETER OF THE QUESTION**:
  `solve_hedged(..., risk={"measure": "cvar", "alpha", "weight"})`
  minimises `(1 - l) E[bill] + l CVaR_a[bill]` in the
  Rockafellar-Uryasev linear form (one free threshold column, one
  non-negative excess column per branch, one row per branch), columns
  appended AFTER every block so the tie-break's indices are untouched;
  `solve()` keeps one argument and `VALID_OPS` stays 8.
- **A THEOREM STATED BEFORE IT IS MEASURED, and the phase's first
  finding**: with TWO branches CVaR-hedging is a plain hedge at a
  relabelled probability (`p' = p + l(1 - p)` for a above the quiet
  mass), so M40's implied fear has always been a risk-ADJUSTED
  probability and one stock level cannot identify p and l separately.
  Risk aversion has distinct content only with three or more branches,
  so the backtest dreads the sourced 2026 event at THREE DURATIONS
  (ends 5 / 6 / 7 — M66's windows), the event mass split equally.
- **Predictions committed at scoping**: the two-branch equivalence to
  zero snapshot differences; the address does NOT move (japan's tanks
  0.0 at the seam under every l — M60/M62's tie; a fill is a STOP with
  M61's retirement on trial); E rises and CVaR falls monotonically in
  l; the quantity l buys erases tail unmet tonne for tonne (M26's
  identity on the risk axis, the first stated for a tail); the duals
  obey `price_s = dual_s / w_s` with w_s the branch's EFFECTIVE weight
  read from HiGHS's own CVaR-row dual.
- **The extraction maps the (p, l) IDENTIFICATION CURVE** against the
  unchanged JODI target and quotes two rows (l at p = 0.15171; p at
  l = 0.5) — chosen over fixing p, which would promote M40's reading
  to a fact. Like-with-like gains a risk axis: a l row compares only
  against the SAME branch set's risk-neutral hedge.
- Deferred (named in the spec's §5 so the list survives): a second
  feared event; national ownership as a constraint (Phase 17's question
  if the address prediction holds); per-nation risk preferences;
  rolling fear under CVaR; floating storage; the M71 hunt list; the
  console items.
- Open bugs: none. The kickoff is DRAFTED and awaits the human's
  review; nothing builds until it is confirmed.
- Decisions: the nine in the kickoff's opening block; the one worth
  repeating here is that the three-duration question stays a CLI and
  scorecard instrument — the console's risk row applies to the
  two-branch fear it already has, and its live drive proves the
  relabelling theorem on screen.


## 2026-10-26 — M72: the probe — what risk aversion does to a hedge (STOPPED for the human's choice)

- Shipped: `tools/m72_probe.py` (the CVaR hedge by hand on the M38 toy
  and through the engine's own block assembly on the real world; the
  japan CAP instrument; kink-aware duals) and `snapshots/risk_probe.json`;
  thirteen expectations committed BEFORE the first run (`6a2bedf`),
  scored by the run: **12 held, 1 wrong**. Four runs: an effective-weight
  convention (the CVaR rows' multipliers sum to λ, so `w_s = (1 − λ) p_s
  + μ_s`), a missing per-block dual slice, and the shipped hedge's refusal
  of a zero-probability branch at λ = 1 — each fixed in the tool, the
  expectations untouched. Suite **349 passed, 0 failed, 5 skipped** (14 min 48 s detached); `verify.py --restart` PASS.
- **THE THEOREM IS EXACT: two branches, CVaR == the plain hedge at p′**
  (toy 0.00e+00 across 27 cells in both regimes; real 4.5e-15 relative,
  seam 1.3e-08 Mt). M40's implied fear has always been a risk-adjusted
  probability. The minimax corner equals a hand-built min-max LP to
  0.00e+00.
- **CVaR IS A HEDGE AT ENDOGENOUS RISK-ADJUSTED WEIGHTS** `w_s = (1 − λ)
  p_s + μ_s` (sum 1 to 1e-16; the plain hedge at w reproduces the CVaR
  objective to ≤ 1e-14 on the real four-branch question). What λ adds is
  the RULE: weight moves from the quiet and SHORT branches to the truth
  and the LONG one (quiet 0.848 → 0.636; ends-7 0.051 → 0.164 at λ =
  0.25). Both monotone theorems hold on both worlds; the duals obey
  `price_s = dual_s / w_s` to 0.0 against the w-hedge (the toy's duals
  all at kinks, 6 of 6 inside their one-sided ranges).
- **THE DREAD BUYS THE FORESIGHT PRE-BUILD**: on the three-duration
  question the world's LNG seam goes 5.162 → 11.777 (λ = 0.1) → **14.5258
  at λ ≥ 0.25 — M60's foresight figure to the fourth decimal** — for an
  expected bill +162 (0.43%) and a tail bill −1,977 (4.7%); the tail
  identity (seam bought == month-7 unmet erased) holds to 6.5e-10 Mt.
  Solve time 8–11 s per four-branch solve.
- **THE ADDRESS: the prediction's LETTER was wrong, M61's SUBSTANCE is
  confirmed.** japan's own tanks hold 3.1–5.5 Mt under every λ where the
  risk-neutral hedge holds 0.0 — and capping them at ZERO costs **0.0 at
  every λ** (≤ 1e-10), the LNG seam unchanged to the digit, the stock
  moving to korea/europe/china. The CVaR columns change the column set
  the tie-break canonicalises; the plain hedge at the same weights puts
  japan back at 0.0 with the identical objective. The location is a TIE
  — the same objective with japan at 3.1 or at 0.0 — M61 on a third
  instrument.
- **STATUS: STOPPED for the human's choice (the kickoff's M72 stop)**:
  build the `risk` parameter as probed (M73–M75) — the builder's
  recommendation, because α does measurable work and the three-duration
  row is not a reweighting over p — or re-scope to minimax only, or stop
  at the theorem.
- Deferred: M73–M75 per the kickoff. The M38/M39 assembly is copied in
  the probe (`assemble()`); M73 lifts `_hedge_blocks` into assemble +
  solve so the engine and its probes share one matrix.
- Open bugs: none new.
- Decisions:
  * **The effective-weight convention is written at the probe**: the
    raw CVaR-row multipliers sum to λ; the tail composition reported on
    every output is the NORMALISED μ_s/λ (sum 1), and `w_s = (1 − λ)
    p_s + λ(μ_s/λ)`. The kickoff's decision 6 reads correctly on the
    normalised μ.
  * **A cap is the address instrument under the hedge** (verify_locations
    refuses hedged solutions): capping a store's seam closing is a
    restriction, so a 0.0 penalty is a tie by the same rule M61 uses for
    a floor pin. Probe-only; M73 decides whether it ships.
  * **The expectation stays as written and is scored wrong**, with the
    cap verdict beside it — the M65 pattern, never re-written to match.


## 2026-10-27 — M73: the mechanism — `risk` on the hedge, built as probed

- Shipped: `solve_hedged(..., risk=None)` with `_validate_risk` and the
  CVaR assembly in `_hedge_blocks` (columns last, rows last, tail duals
  by effective weight, zero-weight branches marked indeterminate);
  `Solution.risk / expected_cost / cvar / eta` and per-branch
  `effective_weight / tail_weight / in_tail`; CLI `--risk-weight` /
  `--risk-alpha` composing with `--contemplate` and refusing the other
  modes; `tools/m73_reduction.py` + `snapshots/pre_m73_hedge.json`;
  eight invariant tests; DATA_NOTES M73. Suite: first run 1 failed — the M39 signature pin on `solve_hedged`, amended with its reason (the M66 `believed_end` precedent) — then **349 passed, 0 failed, 5 skipped** (9 min 16 s detached);
  `verify.py --restart` PASS.
- **THE PLAIN HEDGE IS BIT-IDENTICAL after the refactor** (cost, flows,
  prices, stock hashed at p* and p′); **the two-branch theorem holds by
  snapshot** (2.7e-15 relative; effective weights on p′ to six
  decimals).
- Deferred: M74 (the backtest and the identification curve) and M75
  (the console row) per the kickoff.
- Open bugs: none new.
- Decisions:
  * **`total_cost` is the objective, as M38 set it** — the blend at
    l > 0 — with `expected_cost` beside it, so the console's bill and
    the theorem's E are both on the Solution and neither is inferred.
  * **A zero-effective-weight branch prices nothing**: duals left
    unscaled and every price marked `determinate=False` with
    `zero_effective_weight=True`, never NaN.
  * **The probe keeps its own matrix**; the engine's is the one that
    ships, and the reduction tool is what says they agree.


## 2026-10-27 — M74: the backtest — the identification curve, and what the tail buys

- Shipped: `tools/m74_risk.py` → `snapshots/risk_scorecard.json` (seven
  expectations committed pre-run; **6 held, 1 wrong** — the sensitivity
  row, in three parts, two of them findings); the fear scorecard
  regenerated by its own generator with the relabelling sentence (every
  number identical, only the clause changed);
  `test_the_risk_scorecard_direction_holds`; DATA_NOTES M74. Suite
  **350 passed, 0 failed, 5 skipped** (5 min 08 s detached); `verify.py --restart` PASS.
- **THE RELABELLING THROUGH THE ENGINE: exact** at every λ (worst
  4.5e-15 relative, seam 1.3e-08 Mt). **THE SAME-SET DENOMINATOR**: the
  three-duration risk-neutral hedge holds 5.1622 Mt, the two-branch
  hedge's seam to the third decimal — the seam responds to the event
  MASS, not its split.
- **THE LADDER reproduces the probe to the digit**: by λ = 0.25 the dread
  holds the foresight pre-build (14.5258) for +162 of expected bill and
  −1,977 of tail bill; monotone; the tail identity at every row.
- **THE IDENTIFICATION CURVE**: λ at p = 0.02 / 0.05 / 0.08 / 0.10 / 0.12
  / 0.15 = 0.725 / 0.223 / 0.098 / **0.056** / 0.035 / 0.000; p at λ =
  0.10 / 0.25 / 0.50 / 0.75 = 0.079 / 0.046 / **0.027** / 0.019; p* is
  the λ = 0 end by construction. Quoted: λ = 0.056 at p = 0.10; p =
  0.027 at λ = 0.5. One stock level never identified both.
- **THE INSURANCE TABLE** at (0.10, 0.056): premium 375.94; loss avoided
  8,078 / 15,996 / 21,394; break-even 0.0242 < 0.10 (a theorem wearing a
  number). **THE ADDRESS**: japan 3.1–5.5 Mt under the CVaR columns,
  0.0 under the plain hedge at the same weights (λ ≤ 0.5), cap penalty
  0.0 — a tie, reported as one.
- **THE SENSITIVITY ROW, WRONG IN THREE PARTS**: (1) the λ = 0.25 plateau
  is carry-sensitive at the top — +20% rent holds 12.535 not 14.526 (a
  finding); (2) a long-heavy split RAISES the dread's gain (−2,269 vs
  −1,977), the sign I had backwards (a finding); (3) α brackets E in
  substance, with α = 0.9 above α = 0.95 at λ = 0.75 by under a hundredth
  — tie-break noise against a 1e-6 check (a tolerance).
- Deferred: M75 (the console row and the live drive) per the kickoff.
- Open bugs: none new.
- Decisions:
  * **The quoted row is (p = 0.10, λ = 0.056), not p\***: at p* the
    risk-neutral hedge already overshoots the target, so λ = 0 there by
    construction, and the console's default risk weight (M75) reads the
    p = 0.10 row from the scorecard.
  * **The three wrong sub-rows stay scored wrong** with their readings
    beside them — never re-written to match (the M65/M72 pattern).


## 2026-10-27 — M75: the console — the worst case on screen (PHASE 16 COMPLETE)

- Shipped: the risk row inside the fear's parameters (`risk-select`,
  `risk-weight` defaulting to the M74 quoted row through
  `vm.implied_risk_weight_pct`, α on the input from `vm.risk_alpha_pct`);
  `POST /api/shock` takes `risk` beside `contemplate` (refused outside the
  hedge in plain English); `vm.risk` with the stamp text and the hover
  slip built in `mapview`; the RISK-AVERSE line as a second caption
  inside the HEDGED stamp (the M68.5 takedown covers it with no new
  updater); `mapview.IMPLIED_RISK_WEIGHT` / `RISK_ALPHA` read the
  scorecard and the hardcoded-figure guard checks them; two app tests.
  Suite **352 passed, 0 failed, 5 skipped** (5 min 18 s detached); `verify.py --restart` PASS.
- **DRIVEN LIVE — THE THEOREM ON SCREEN**: fear 20% + dread 50% reads
  38,751.1 with both stamp lines and the slip's risk-adjusted probability
  0.6000; dread off + fear 60% reads 38,751.1, identical to the digit;
  CLEAR ALL takes both lines down to the 36,942.4 baseline; zero console
  messages.
- Deferred: Phase 17's hand (the human's choice at this STOP): national
  ownership as a CONSTRAINT ("draw only your own tanks" — the address
  question M72/M74 answered as a tie on the objective side); a second
  feared event and a console branch-set editor; rolling fear under CVaR;
  floating storage; the M71 hunt list (the LNG switchable stop-price,
  which every Phase 16 quantity rests on); the small items (regret on
  screen, M24's `freight_before`, the `verify.py` margin, the study-queue
  prunes).
- Open bugs: none new.
- Decisions:
  * **The risk line is a caption inside the hedged stamp, not a fifth
    stamp** — a risk preference is a property of the hedge's question,
    and the takedown rule (M68.5) is satisfied by construction rather
    than by one more updater.
  * **On screen the risk weight is always the two-branch relabelling**,
    said in the stamp's own slip; the three-duration question stays a
    CLI and scorecard instrument.
  * **The default weight reads the scorecard from the day it was born**
    — the fourth live copy of a measured figure, and the first that was
    never a literal.

**STATUS: PHASE 16 COMPLETE. STOPPED for the human's confirmation
before Phase 17.**


## 2026-10-28 — Phase 17 scoped: the nation as owner — stock that stays home, and the price every LNG finding rests on (kickoff drafted, awaiting review)

- Shipped: `chokepoint_phase17_kickoff.md`. No code, no dataset change
  — a scoping session. **Phase 17 is NATIONAL OWNERSHIP AS A
  CONSTRAINT**, chosen by the human from a six-option hand ("do that
  recommendation") with data hardening round 5's switchable stop-price
  folded in as the first milestone; the three scoping questions answered
  "write it", so every structural call is the builder's recommendation,
  stated as such. The phase runs **M76–M81** (the stop-price hunt and
  sweep with a STOP; the data; the probe with a STOP; the mechanism and
  the curation; the backtest; the console).
- **THE RULE: "drawn stock stays home" — one row per node-month,
  `transit <= inflow`, at a node whose tanks discharge at home.** The
  objective side of the address question is closed (M60/M72: a tie
  under every fear and every risk weight); this is the constraint side.
  Per-store data `discharge: "home" | "any"`, default "any" bit-exact;
  `VALID_OPS` stays 8. Which tanks are home is the human's choice at
  the probe's stop, off a three-curation table.
- **The prediction committed at scoping**: under the rule the address
  becomes DETERMINATE — capping japan's tank costs more than zero for
  the first time; a surviving tie is the finding and a STOP.
- **The stop-price first**: 303.01/t is M16's fallback (iii), never
  retrieved, the top of the census, and the number M19, M40, M62 and M74
  all price at; M76 hunts a gas-to-coal switching range, lands a band or
  a value at the M69 standard, and sweeps every headline that rests on it
  — including M40's implied fear re-extracted at the band's ends —
  before the constraint is built.
- **M61's guard is re-aimed, not silenced**: it keeps measuring the
  POOLED world (the rule stripped); a new guard asserts the ruled
  world's pin costs more than zero.
- Deferred (named in the spec's §5): crude and grain tanks under the
  rule; a second feared event; rolling fear under a risk weight;
  floating storage; the rest of the hunt list; the console items.
- Open bugs: none. The kickoff is DRAFTED and awaits the human's
  review; nothing builds until it is confirmed.


## 2026-10-28 — M76: sourcing pass 8 — the switchable stop-price, and the sweep across its band (STOPPED for the human's choice)

- Shipped: `tools/m76_stage.py` → `data/m76_staging/` (the band with its
  arithmetic and sources, the sweep's expectations committed BEFORE the
  sweep, the failed hunts); `tools/m76_sweep.py` →
  `snapshots/switchable_sweep.json` (fifteen headlines at floor /
  carried / ceiling, generators imported, carried column cross-checked);
  `test_the_switchable_sweep_still_brackets_the_scorecards`; DATA_NOTES
  M76. Suite **353 passed, 0 failed, 5 skipped** (8 min 31 s detached); `verify.py --restart` PASS.
- **THE BAND IS SOURCED: 262.61–315.13 $/t LNG** — the IEA's own
  switching convention (a 50% gas plant against coal at 35–42%, Gas
  Market Report Q3-2026 pp. 48–50) at the 2025 Newcastle coal price
  (USD 104/t, IEA Coal 2025 p. 76), every input fetched, the arithmetic
  reproducing the IEA's own EU comparison (gas $140 vs coal $130/MWh).
  **The carried 303.01 sits inside it** (coal at 36.4%). Carbon is a
  stated sensitivity (China/Korea ~USD 10/t → 293.7–357.6); Japan and
  India have none comparable.
- **THE SWEEP: nine expectations held, three wrong — and the wrong one
  that matters is the implied fear, which is 0.1517 at EVERY value.**
  M40's and M48's "cryo rent over the switchable value" arithmetic is a
  coincidence, not a mechanism: the value moves 17% and p* moves 0.
  The bills and the pooling premium move by exactly the tonnes stranded
  (67.3 and 2.04 Mt per dollar); the peel moves with the value; the
  throttled unmet does not.
- **STATUS: STOPPED for ONE choice that is not the builder's** — the
  carried switchable value (keep 303.01 inside the band and say so;
  the midpoint 288.87; the ceiling 315.13; the floor 262.61), off the
  sweep's table.
- Deferred: M77 (the data, if the value moves; the band on the leaf
  either way), then M78 (the probe). The rolling hazard was not swept
  (26 min an extraction) — M77's regeneration is its test if the value
  moves.
- Open bugs: none new. The study queue stands at 45 active against its
  ~35 cap; prunes proposed at this stop (see the checkpoint message),
  nothing added.
- Decisions:
  * **The band is the IEA's convention applied to the Asian marker at
    zero carbon** — one block for four nodes, as the registry carries
    it; the carbon term a sensitivity, never folded in.
  * **The sweep's M74 row bisects on M74's own bracket** (0.001 … p*),
    so the carried column reproduces the committed row to its own
    resolution — the first run used a wider bracket and read a
    "disagreement" that was grid resolution.
  * **The 1% robustness rule misclassifies a linear 0.9% move** (the
    closed bill moves 67.3 Mt per dollar, same as the 2026 bill, and is
    called robust); the reading column says so rather than the rule
    being moved.


## 2026-11-01 — M77: the data — the switchable band on the leaf; the value kept

- Shipped: `LNG_SWITCH_BAND` in `tools/build_world.py` on the four
  `switchable` tranches (value unchanged at 303.01, recollection, now
  bracketed and dated); eight registry entries; `data/world.json`
  rebuilt — **ZERO snapshot differences** (the band is solver-ignored);
  the band test knows both bands and counts 4 + 31; the sweep guard
  reads the leaf; `mapview._tranche_band` and the panel's tranche row
  show the band; `test_the_panel_tranche_row_carries_the_leaf_band`.
  Suite **362 passed, 0 failed, 5 skipped** (11 min 15 s detached; first recorded as 360/6 from a character count that caught the marker lines, then as 355/5 from a miscount — the 362/5 figure is the progress lines counted by script, and the M78 run reproduced it exactly); `verify.py --restart` PASS; driven live.
- **Nothing regenerated, nothing re-pinned** — the human kept the value,
  and the kickoff said this milestone would then be the band, the guard
  and a line. The recollection census stays at 33 leaves.
- Deferred: M78 (the probe: drawn stock stays home). The rolling
  hazard's sensitivity to the switchable value (deferred to a round in
  which the value moves).
- Open bugs: none.
- Decisions:
  * **The band rides on the leaf with the value's own label untouched**:
    `recollection`, bracketed — the record never dresses a recollection
    as a derivation because a derivation now surrounds it.
  * **The panel shows the band where one exists and nothing where none
    does**, so a bare number on screen means the record has none.


## 2026-11-01 — M78: the probe — drawn stock stays home (STOPPED at decision 4's failure clause)

- Shipped: `tools/m78_probe.py` + `snapshots/ownership_probe.json` (the
  home-discharge row by hand on a three-node toy and through `_build` /
  the M72 assembly on the real world; three curations × two variants
  under foresight and the hedge at p*; M72's cap as the address
  instrument; M62's decomposition for the premium); nine expectations
  committed pre-run (`681232d`), **7 held, 2 wrong** (A3 vacuous — the
  row never bound on the toy; B4 — variant B's premium is 19% of the
  bill, not under 1%). Suite **362 passed, 0 failed, 5 skipped** (10 min 7 s detached; identical to M77's — the probe adds no test); `verify.py --restart` PASS.
- **VARIANT A (`transit <= inflow`) IS INERT**: no row binds anywhere
  (baseline, foresight, hedge); every bill and every seam identical to
  the pooled world's; japan 0.000, cap penalty 0.0. A home nation
  re-exports fresh imports and eats its stock — the toy predicted it,
  the reversed expectation was committed, and it held.
- **VARIANT B (no relay from a home node) IS DESTRUCTIVE AND STILL DOES
  NOT PIN THE ADDRESS**: binds undisturbed (41 node-months; the baseline
  bill +7,893.66, +21%), the foresight premium +7,326.83 is **shortage
  +8,169.4** (relay −609, carry −148, freight −85; closure 0.0), the
  hedge's quiet branch goes 6.8 Mt short — and japan's tank holds 0.000
  under every curation with a cap penalty of 0.0.
- **THE FINDING, per the kickoff's failure clause: a rule about tanks
  cannot pin a location in a fungible market.** M61's retirement extends
  to the constraint side: not the objective (M60/M72), not a tank rule
  (M78) — the market reroutes supply on the water. What would put stock
  in japan's tank is a FLOOR (M62's instrument, a supply cost) or a rule
  on imports in the shocked months; neither is this phase's rule.
- **STATUS: STOPPED for the human's re-scoping choice.** M79–M81 as
  specified would build an inert field. M76 and M77 stand.
- Deferred: the phase's remaining milestones, pending re-scope; the
  rolling hazard's switchable sensitivity (M77 note).
- Open bugs: none.
- Decisions:
  * **The stronger variant was measured without being asked for**,
    because the toy's logic said the specified one could not bind; a
    probe that only measures the spec's form would have reported
    "inert" without saying why or what else was possible.
  * **The reversed prediction was committed before the run** (B2/B3),
    so the scoring is honest in both directions.


## 2026-11-01 — Phase 17 closed at the finding (PHASE 17 COMPLETE, by the human's choice)

- Shipped: the CLAUDE.md section "What M76–M78 added"; this entry. No
  code, no dataset change. `verify.py` PASS; the documentation tests in
  `tests/test_invariants.py` re-run green (the full suite ran at M78,
  362 passed / 5 skipped, and nothing executable changed since).
- **THE CHOICE**: at M78's stop the human took option (a) — close the
  phase at the finding; M79–M81 (the `discharge` mechanism, the
  national-ownership backtest, the console) are STRUCK, not deferred,
  because the probe showed the specified rule inert and its strong form
  destructive without moving the address. **M76 and M77 stand**: the
  switchable stop-price is sourced, banded on the four leaves and swept;
  the value 303.01 kept inside 262.61–315.13.
- **What the phase settled**: the implied fear is ROBUST to the
  switchable band (0.1517 at every value); the address of the
  precaution is a TIE on the objective side (M60/M72) AND under a tank
  rule (M78) — M61's retirement extends to the constraint side.
- **Not taken, recorded for a later hand**: (b) national FLOORS as
  per-store data (M62's instrument; known supply cost 514.76 world-wide
  as equal cover; infeasible above S* = 10.13 Mt on europe_nw's tank);
  (c) a market-access rule capping shocked-month imports at the
  baseline rate (closes the leak the probe found; needs its own probe).
- Deferred: the M71 hunt list (north_africa / norway LNG production;
  Gulf grain consumption); the rolling hazard's switchable sensitivity;
  `argentina`'s LNG tank (a DATA item at the M50/M56 standard); the
  small items (regret on screen, M24 `freight_before`, the `verify.py`
  margin). The study queue stands at 35 active (all box 1, none yet
  drilled) — two Phase 17 items proposed with two prunes at this
  checkpoint, nothing written until the human chooses.
- Open bugs: none.
- Decisions:
  * **A phase may close on a negative result.** The probe's job was to
    say whether the rule had an address to offer; it said no, with the
    reversed prediction committed in advance, and that is a finished
    finding rather than an unfinished build.
  * **The kickoff is left as written** — a dated record of what was
    predicted and why; the build log and CLAUDE.md say what happened.

**STATUS: PHASE 17 COMPLETE (closed at the finding). STOPPED for the
human's confirmation before the next phase is scoped.**


## 2026-11-11 — M82: the publication pass — a front door, pinned versions, and a README that reads its scorecards

- Shipped: `README.md` (what it is, two plates, quick start, the
  knowledge modes with their console controls and CLI flags, seven
  findings, the retraction, what the model does not represent, the repo
  map, how it was built); `requirements.txt` pinned to the versions
  verified here (scipy 1.18.1, numpy 2.5.2, Flask 3.1.3, pytest 9.1.1;
  searoute 1.6.0 marked as needed only to rebuild the dataset);
  `tools/make_screenshots.py` → `docs/img/atlas-baseline.png` and
  `docs/img/atlas-suez-closed.png`; the 24 phase briefs moved with
  `git mv` from the root into `docs/kickoffs/` with an index;
  `test_the_readme_quotes_the_scorecards`; two stale lines in CLAUDE.md
  corrected. Suite **363 passed, 0 failed, 5 skipped** (6 min 16 s detached, counted by script; one more than M78 — the README guard); `verify.py --restart` PASS.
- **The milestone number skips M79–M81**, which Phase 17 struck; reusing
  a struck number would make the log ambiguous.
- **THE README QUOTES NINE MEASURED FIGURES AND A TEST OWNS EVERY ONE.**
  Each is formatted in the test from the scorecard that measured it and
  must appear on the page. Proved to fire: the crude figure changed to
  70.0% on the page failed the test; restored, it passed. Writing the
  page from CLAUDE.md would have published four stale figures on day
  one — the duration asymmetry is 17 to 1 on today's scorecard, not the
  23 to 1 M67 measured before M70.5; the pooling premium 1.29% of the
  bill, not 1.33%; the foresight seam 14.53 Mt, not 12.54; the implied
  fear 15.2%, not 10.3%.
- **A stale instruction found by trying it**: CLAUDE.md's "How to run"
  listed `python -m engine.inspect`, and no such module exists — the
  dataset query has been `python -m engine <command>` since M1 shipped
  `engine/__main__.py`. The README was written from commands that were
  run, not from the list.
- **The plates are captures of the real page** — the app served on an
  OS-chosen free port (never 5087), one extra route on that throwaway
  copy that presses the console's own "load" button, headless Edge.
  Captured at 1760 px: at 1600 the title block wraps its ink key onto a
  second line once a shock adds the change figure to the bill, so the
  header grows a line when a shock lands. Cosmetic, observed, NOT fixed
  (a header change is DESIGN.md's business and wants its own look).
- Deferred, each the human's decision: a LICENSE (the README says all
  rights are reserved until one is chosen); creating the remote and
  pushing; the header wrap between roughly 1500 and 1700 px. Still
  standing from Phase 17: the M71 hunt list, `argentina`'s LNG tank, the
  rolling hazard's switchable sensitivity, the `verify.py` margin, regret
  on screen, M24's `freight_before`.
- Open bugs: none. Not tested: a fresh clone on a machine other than
  this one, and any platform other than Windows 11 — the README says so.
- Decisions:
  * **The briefs moved, unedited.** The append-only entries above still
    name them by file name, which still resolves by search; CLAUDE.md
    carries the new path and the rule that the next brief is written
    there.
  * **No licence was added on the human's behalf.** A licence is a
    grant of rights; choosing one is his, and "all rights reserved, to
    be chosen" is the honest state of the page until he does.
  * **Nothing was pushed.** The repository has no remote; publishing it
    is one command the human runs after choosing the licence and the
    visibility.


## 2026-11-26 — M82.1: the licence and the upload (private)

- Shipped: `LICENSE` (MIT, copyright 2026 gatorryan6-oss); the README's
  licence section and clone URL; the repository created PRIVATE at
  `github.com/gatorryan6-oss/chokepoint` and `master` pushed. Invariants
  and `verify.py` re-run before the push (see below).
- **The human chose MIT and the upload; the private-first order is the
  M82 recommendation he accepted.** The repository is NOT public. Making
  it public is one command and his decision after reading the page.
- **The copyright name is an assumption, stated**: the GitHub profile
  carries no display name and the commits say `gator`, so the licence
  names the account `gatorryan6-oss`. One line to change.
- **Flagged, not changed**: all 124+ commits carry the author's Gmail
  address. Private, nobody sees it; public, anyone can. Rewriting the
  history to hide it would be destructive and is his call.
- **The dataset is not relicensed**: the README says the figures remain
  their publishers' and reuse follows the publishers' terms. MIT covers
  the code and the notes.
- Deferred: making the repository public; the header wrap (M82).
- Open bugs: none.


## 2026-12-23 — M83: the hull-paint redesign (the human: "washed out", "hard to read", "not very distinctive")

- Shipped: a new look for the map page. Navy field; white crude, sky LNG,
  yellow grain; red reserved for trouble; Franklin Gothic; solid blocks.
  The map fills its canvas, text is 13px and up at full size, straits are
  tags that fill and read SHUT when closed. DESIGN.md rewritten, README
  pictures recaptured, PRODUCT.md records the choice.
- **How it was chosen**: three candidates (signal flags, hull paint, the
  atlas re-inked) built in a throwaway copy and captured from the REAL page
  with Suez closed. He took hull paint's colours with signal flags'
  formatting and lettering.
- **The complaint was measurable**: grain on paper stood at 3.1 to 1;
  labels ran 9 to 12px; the map used the middle half of its frame; the
  crude and alarm inks were 1.3 to 1 apart and nearly the same hue.
- **An honesty fault caught in the drafts**: outlining bands one at a time
  sliced the Hormuz to Malacca crude trunk into thin strips, so the
  world's biggest flow looked small. Casings now go down per cargo, before
  any of that cargo's bands, and cargoes run side by side through straits
  (`STRAIT_SIDE`, `LANE_OFFSET`).
- **An older fault fixed on the way**: a strait whose ceiling is "inferred
  from observed traffic" printed that caveat in the alarm colour on the
  undisturbed world. It is now a dashed underline.
- Tests: one amended with its reason (the arcs layer now holds a casing per
  band, so the count is of bands); four added (contrast, red is never a
  cargo, the map fills its canvas, no cargo hides another). Full suite, run
  as eight parallel parts on the committed tree: 367 passed, 0 failed, 5 skipped. The page is
  1.06 MB against the 1.4 MB ceiling.
- Driven live: tooltip, month scrub, close Suez (37,319, +1.0%), clear all
  (back to 36,942.4 with nothing red left), no console errors; no overflow
  at 390px. Captured: hedge with risk, contested strait, Hormuz closed with
  428.9 Mt unmet, changes only. NOT driven under the new look: the rolling
  mode (about 30 s a solve; it shares the stamp style).
- Removed: `static/grain.png` and `tools/make_grain.py` (the paper texture;
  in git history).
- Deferred: "changes only" tells growth from shrinkage by green and red
  alone, which is hard for some colour-blind readers. The M82 header wrap
  is gone.
- Open bugs: none.


## 2026-12-26 — M84: every LNG exporter from one table (Phase 18, the data step)

- Shipped: eleven LNG production figures from GIIGNL Annual Report 2026,
  "Source of LNG imports in 2025" (PDF p.9), fetched and read this
  session, staged verbatim in `data/m84_staging/giignl_exports.json`.
  `tools/run_suite.py` (the suite in eight parallel parts, counted by
  script). `tools/m84_rerun.py` and `snapshots/hardening_m84.json`.
  The Phase 18 brief. DATA_NOTES M84.
- **Two stops, both at the brief's own tripwire.** The hunt was for
  north_africa (13.49 -> 9.9) and norway (4.50 -> 3.2). Those two alone
  left exports 1.1% under the world total. Rebuilding the omitted list
  from the same table did not close it either: the other nine exporters
  (EIA, mixed years) were off in both directions and the two
  recollections had been covering the gap. The human chose to take all
  eleven. Modelled 398.1 + omitted 29.7 = 427.8 against 427.9.
- **The 0.5% rule is a test now** (`test_lng_exports_reconcile_to_the_
  giignl_table`); it had been prose since M9.5, which is how it broke
  unnoticed.
- Regenerated: eighteen tools in dependency order, four workers, 46
  minutes, all exit 0. Scorecards archived to `snapshots/pre_m84/` and
  `EXPECTATIONS.md` committed there first (`4d78a2c`).
- Scored: 13 of 14 held. Baseline 36,942.40 -> 36,955.34; implied fear
  0.1517 -> 0.1311; value of foresight 39.56 -> 40.00 Mt; asymmetry
  16.9 -> 15.7; premium 509.0 -> 501.5; foresight pre-build 14.5258 ->
  14.4588. Every identity held. **Wrong: prices.** I predicted European
  LNG dearer and Asian cheaper; no baseline price moved.
- **A verdict that read a tie, fixed.** The plain hedge now leaves 0.175
  Mt in japan's tank (was 0.0). Capping it costs 3e-11: a tie-break. The
  risk scorecard's `f_address` had scored the LEVEL and took its cap from
  M72's dated probe; it now scores the cap, re-measured on this world.
  Risk scorecard back to 6 held, 1 wrong, as at M74.
- **Two more hardcoded measurements** (`m74_risk.py` and its test, the
  literal 14.5258): both read `location_trial.json` now.
- Pins re-read, each because the world moved, none silently: the fear
  window pins (0.19585 -> 0.17974; 0.10396 -> 0.09876), two console
  bills (45,594.6 -> 45,709.9; 12,655.5 -> 12,656.3), five README
  figures, `current.json` refrozen. One test's flat 0.06 rounding
  allowance replaced by the arithmetic it stood for.
- CLAUDE.md corrected: argentina HAS a tank (since M70); thirteen LNG
  stores.
- Tests: 369 passed, 0 failed, 5 skipped (374 tests, counted by `tools/run_suite.py`, 196 s). `verify.py` PASS.
- Deferred: the two world totals disagree (GIIGNL 427.9, EIA about 422);
  the import side is still argued against EIA. Whether west_africa's LNG
  should include Equatorial Guinea and Congo, as its crude does.
  `hardening_m84.json` is one file per round rather than merged into
  M71's, a departure from the brief, stated.
- Open bugs: none.
- Decisions: all eleven exporters from one table (the human, 2026-12-26).

## M85 — the probe: a floor and a buying limit, both forms (2026-12-26) — STOP

- Shipped: `data/m85_staging/expectations.md` and `sources.json`
  (committed as a9660d8 BEFORE the tool existed), `tools/m85_probe.py`,
  `snapshots/holder_probe.json`, one guard test. Engine untouched;
  `VALID_OPS` still 8.
- The instruments: FLOOR(L) on japan's seam closing at three levels (0.07
  Mt, one Strategic Buffer LNG cargo, the only government instrument
  found; 2.424 equal cover; 4.803 observed, BY CONSTRUCTION). NODE
  RULE(k), the brief's form: each importer's LNG inflow in the shocked
  months at most k x its baseline. LANE RULE(s), the strongest form: each
  LNG lane at most its baseline + s x the receiver's baseline inflow; s = 0
  is contracts only, s = 0.35 and 0.427 are GIIGNL 2026's spot and
  spot-plus-short-term shares. CAP on japan's tank to score the address.
- The toy, by hand first: 60.6 / 60.6 / 258.6, cap penalty 0 / 0 / 395.4.
  Solved to the fourth decimal. In the toy the lane rule DOES make the
  address chosen, because the toy's J buys from behind the strait.
- **The real world: japan's address is a TIE in all twelve cells** (seven
  rule cells under foresight, five under the hedge; worst cap penalty
  1.5e-11; japan's seam 0.000 everywhere). **Why: the model's japan buys
  0.000 Mt of LNG from the Gulf** (australia 42.8, russia 19.2, canada
  1.8), where GIIGNL's matrix has the real japan taking 7.1 Mt, 10.8%,
  from the Middle East. A Hormuz event does not threaten its supply, so a
  rule that holds everyone to their normal lanes protects it.
- The lane rule at s = 0 costs 456.73 under foresight and strands NOTHING:
  relay +395.51, freight +37.54, carry +23.68, shortage 0.00 (closure 0.0).
  The world reroutes through third ports. At the sourced spot shares it
  costs 1.65 and 0.52: reality's spot market is deep enough that the rule
  barely binds. The node rule costs 0.63 at k = 1 and nothing above.
- Floors under foresight: all three free (1.5e-11), world seam 14.4588
  unchanged. M60 again. Under the hedge: 0.07 and equal cover free; **the
  observed 4.803 Mt costs 7.91 in expectation, 0.02% of the bill, and
  strands nothing.** The world then holds 5.931 Mt = the floor 4.803 +
  south_korea's 1.128 mandate, and no other tank holds anything.
- Scored: 4 of 8 held. Held: the builder's prediction that the rule
  protects japan (2), the node rule inert (3), floors free under foresight
  (6), japan empty under the hedged lane rule (8). Wrong: the brief's
  prediction that the address becomes determinate (1); contracts-only
  strands supply (4: it strands none); the observed floor costs 20 to 300
  (7: 7.91). Void as written: (5) was scored on extra unmet, which is zero
  everywhere; in cost the direction held.
- A caveat that must travel with the record: the hedge is read AT the
  implied fear, the knife edge where one more stored tonne pays for itself
  exactly, so world seam totals there (4.2 to 4.8 Mt across rules, event
  unmet identical at 2.584) differ by tie. Quote costs and cap penalties.
- Sources consulted this session: Reuters 2025-11-06 (via BOE Report) and
  S&P Global 2023-11-28 (via Hellenic Shipping News), both read in full
  through the fetch agent; GIIGNL 2026 pp. 3, 11, 12 from the staged PDF
  text. NOT retrieved: METI's weekly utility stock survey (the Argus page
  refused the fetch); a 1.98 Mt five-year average seen in a search summary
  is not used anywhere.
- Deferred: M86 to M88 are provisional and not started. The exposure
  question (lanes pinned to GIIGNL's matrix, or an event that threatens
  japan's own suppliers) is unscoped.
- Open bugs: none.
- Decisions: awaiting the human.
- Verification: 370 passed, 0 failed, 5 skipped (375 tests, `tools/run_suite.py`, 140 s); `verify.py` PASS. The first run failed one test: the runner's parallel parts shared pytest's one temp folder and cleared each other's files. Each part now has its own.

## Phase 18 closed; Phase 19 scoped (2026-12-26)

- Decisions: the human closed Phase 18 at M85's finding (decision 8's
  failure clause) and asked for the exposure phase to be scoped. The
  provisional M86 to M88 of the Phase 18 brief are struck, unbuilt.
- Shipped: `docs/kickoffs/chokepoint_phase19_kickoff.md` (eight decisions:
  contracts as lane minimums, force majeure, the GIIGNL matrix read by
  position, one source for both sides of the LNG ledger, probe first, a
  stated prior that the address stays a tie, a failure clause).
- Open bugs: none.

## 2026-12-27 — M86 and M86.5: the LNG ledger closed on one table, netted — STOP

- Shipped: GIIGNL 2026's trade matrix read by position and checked by its
  own sums (`tools/m86_matrix.py`); every LNG importer's demand and every
  exporter's production NETTED against it (`tools/m86_net.py`,
  `data/m86_staging/giignl_net.json`); a sourced ceiling per exporter
  (`giignl_capacity.json`). `tools/build_world.py` reads the staged
  ledger. Supply 374.9, demand 347.9, slack 27.0 = sourced spare 26.2 +
  reloads and rounding 0.8. Baseline bill 36,955.34 -> 36,338.40, nothing
  short, nothing saturated (malacca 0.571).
- M86's first cut (imports only) is kept as a record, not as a world:
  26.2 Mt of unsourced slack, 10 of 15 predictions, 15 failing tests
  (`snapshots/pre_m86/naive_ledger_hardening.json`). The human chose
  "fix the supply side properly"; M86.5 is that.
- Scored (`tools/m86_rerun.py`, `snapshots/hardening_m86.json`): 12 of 14
  predictions held. WRONG: pinning japan at the observed 4.803 Mt costs
  1.19 (predicted a tie); the pooling premium is 58.73 (predicted 300 to
  900).
- THE REGIME CHANGE. Under foresight the 2026 window leaves nobody short,
  with or without the release; only the tankless twin still does. Read
  and restated, each in its test with the reason:
  1. value of foresight 26.25 Mt; pre-build 26.72 = that + 0.46 of strait
     tonnage foresight chose not to send.
  2. the strait ceiling identity holds on the one world still short
     (81.3273); it re-arms when a second goes short.
  3. pooling premium 58.73 = carry 48.03 + freight 10.54 + relay 0.15, no
     shortage. M62's supply-cost reading is retired for this world; the
     tool now writes the headline the run supports. The fixed-total twin
     is blocked by europe_med as well (a sourced opening since M70).
  4. japan's free region 5.98 -> 3.79 Mt; the observed level is 1.01 Mt
     outside it. Still a tie inside. M61's retirement stands up to the
     edge; above it the planner has a small real preference.
  5. the dread reaches foresight's LNG pre-build (11.62 Mt) at l = 0.75;
     at 0.25 it holds 10.47.
  6. rolling hazard 0.0596 at base but 0.114 under throttle +20%.
  7. korea's mandate footprint local again (0.0115/t).
  Also: 2022 shed 29.6 -> 13.6 Mt (predicted); implied fear 0.1311 ->
  0.1636; asymmetry 15.7 -> 17.8; hormuz_closed unmet 429.6 -> 396.8;
  korea's mandate 1.128 -> 1.097 Mt (nine days of netted demand).
- Tool fixes: `m62_ownership.py` crashed formatting a price that no
  longer exists and would have republished two stale sentences;
  `m71_sweep.py`'s cross-check tolerance now allows half the last digit
  of a figure stored rounded. `hardening_m84.json` and its test are
  retired (copy in `snapshots/pre_m86/`).
- Mistakes this round, kept: the regeneration ran `m74_risk` beside
  `m60_probe` instead of after it (re-run in order); a relaunch line lost
  its log path and two sweeps silently did not start (re-run).
- Deferred / open, unmeasured: whether the three-duration neutral seam's
  0.69 Mt gap from M40's two-branch seam is the knife edge or real (the
  test's bound was loosened to 1 Mt under M85's rule 1, and says so); the
  same-world unmandated rolling hazard (the old comparison against the
  literal 0.05932 was removed); month 5's mandate dual 1.16/t above the
  cryo rent. Carried: west_africa LNG scope, grain consumption for iraq /
  uae / kuwait / qatar, study items for Phases 17 and 18.
- Open bugs: none known.
- Decisions: the ceiling rule (observed peak, or 2025 exports plus trains
  started in 2025) is the builder's, made after nameplate-minus-actual
  was found to count feedgas-starved plants as spare. Awaiting the human.
- Sources consulted: GIIGNL Annual Report 2026 (the staged PDF text):
  trade matrix, 2024 and 2025 exports, liquefaction plant table. Nothing
  else.
- Verification: 372 passed, 0 failed, 5 skipped (377 tests, `tools/run_suite.py`, 130 s); `verify.py --restart` PASS.

## 2026-12-27 — M87: the probe — contracts as minimum flows; japan's tank is weakly CHOSEN under the hedge (STOPPED)
- Shipped: `tools/m87_contracts.py` -> `data/m87_staging/contracts.json`
  (contract = received minus spot-and-short-term, GIIGNL 2026 pp. 11-12,
  per country cell, summed to nodes; 168.2 Mt on 43 lanes the model has,
  20.0 Mt on 27 pairs with no direct lane, reported and not used).
  `tools/m87_probe.py` -> `snapshots/exposure_probe.json`. Expectations
  and a four-row hand-worked toy committed first (31b8727); the toy
  solves to its hand figures exactly. Engine untouched; `VALID_OPS` 8.
  Guard: `test_the_exposure_probe_record_still_describes_this_world`.
- What it measured (event `hormuz_2026_timed`, hedge at the committed
  implied fear 0.16362):
  1. **The contracted baseline is healthy.** World-wide contracts cost
     283.00 (0.78% of the bill), 266.52 of it freight; nothing unserved,
     worst strait malacca at 0.576. Japan-only: 52.95.
  2. **Japan takes exactly its contract through the strait**: 2.900 Mt
     (0.000 without contracts). GIIGNL's "Middle East 7.1 Mt" for japan
     includes 3.0 from Oman, which loads outside the strait; the real
     exposure is 4.2 Mt received, 2.9 on contract.
  3. **Foresight, contracts alone: an exact tie** in all four cells (worst
     cap penalty 7e-12). Nobody short in any cell.
  4. **Hedge, contracts alone: CHOSEN in all four cells.** Cap penalty
     0.0565 (japan-only) and 0.4633 (world-wide), against -5e-11 with no
     contracts. World-wide, japan holds 1.090 Mt and the level is pinned
     from both sides: cap at 0 costs 0.4633, at half 0.1890, at the held
     level 0.0000; a floor of 1.5 Mt costs 0.84, 3.0 costs 6.67, the
     observed 4.803 costs 21.19. Capped, the event branch costs 2.06
     more: freight, toy row D, not a shortage.
  5. **Contracts plus no buying above normal (lane s=0): CHOSEN under
     foresight too**, penalty 30.83 (suspend) and 39.34 (pro rata); japan
     holds 0.967 Mt = the suspended contract cargo (2.9 x 4/12). At the
     spot share (s=0.35) foresight is a tie again.
  6. **The implied fear on the contracted world is 0.0985** (0.1636
     without). At that fear japan holds 0.197 Mt and the cap costs 0.026:
     under the committed tie threshold (1e-6 of the bill = 0.037), far
     above solver noise. The preference scales with the fear.
- Predictions: 5 of 8. Wrong: 2 (japan-only contracts cost 52.95, guessed
  under 50); **4 (contracts alone leave a tie: false under the hedge)**;
  8 (the implied fear moved 0.065, guessed under 0.05).
- Deferred / open, unmeasured: WHY the hedge pins the address and
  foresight does not; why the held level is 1.090 in four different
  hedge rows; the 20 Mt of contracts with no direct lane (oman to japan,
  1.6 Mt, is one). Contracts are ratable (a twelfth a month) and lower
  bounds only. Carried: west_africa LNG scope, grain consumption for
  iraq / uae / kuwait / qatar, study items for Phases 17 and 18, and
  M86.5's three open items.
- Open bugs: none known.
- Decisions: a country with no row in GIIGNL's spot table is read as
  zero spot (the table's own totals close without it). Two force-majeure
  forms were probed (suspend, pro rata) because the event throttles a
  shared strait rather than closing a lane, so "what the lane can carry"
  has no single reading. The pinned-amount sweep was added after the
  first run and is labelled a measurement, not a prediction.
- Sources consulted: GIIGNL Annual Report 2026, through the tables
  already staged at M86. Nothing else.

- Verification: 373 passed, 0 failed, 5 skipped (378 tests, `tools/run_suite.py`, 287 s); `verify.py --restart` PASS.

## 2026-12-27 — M87.5: why fear pins japan's tank and foresight does not (STOPPED)
- Shipped: `tools/m87_why.py` -> `snapshots/exposure_why.json`;
  expectations committed first (bf104f1). World-wide contracts, suspend
  form. Guard: `test_the_exposure_why_record_still_says_two_futures`.
- What it measured:
  1. **Scarcity is not the reason** (prediction 1, wrong). Foresight with
     the world's LNG seam stock held to 9, 7, 5.852 (the hedge's level), 4
     and 2 Mt: capping japan's tank costs nothing at every budget (worst
     3.6e-11), and japan holds 0.000.
  2. **The fear sweep.** Cap penalty 0.000 at fear 0.05 (nothing is
     stored beyond korea's mandate), 0.026 at 0.0985, 0.463 at 0.164,
     **1.42 at 0.30 (the peak)**, 1.16 at 0.50, 0.88 at 0.70, 0.50 at
     0.90, 0.054 at 0.99. Japan holds 1.09 to 1.57 Mt from 0.164 up.
  3. **The cost lands on one future or the other.** Reading a future as
     the shared months plus its branch (the block split shuffles between
     them by tie; the path does not): event / quiet = 4.97 / -0.51 at
     0.0985, 2.83 / 0.00 at 0.164, 0.84 / 1.67 at 0.30, 0.00 / 2.93 at
     0.70, 0.01 / 4.99 at 0.90, 0.00 / 5.12 at 0.99. The split closes on
     the penalty to 1e-6 (the tool refuses otherwise).
- The reading: with one future there is always another tank that does as
  well. With two, no other tank is as good in both. The address is the
  hedge's doing, which is why M60 (foresight) and M72 (which scored the
  cap on an unexposed japan) found a tie.
- Deferred / open, unmeasured: WHY japan's tank is the one that serves
  both futures. A guess, labelled as one: japan can burn unneeded stock in
  place of spot cargo, and it is where the suspended contract is missed.
- Open bugs: none known.
- Decisions: none.

- Verification: 374 passed, 0 failed, 5 skipped (379 tests, `tools/run_suite.py`, 233 s); `verify.py --restart` PASS.

## Phase 19 closed (2026-12-27)

- Decisions: the human closed Phase 19 at M87.5's finding. M88 (the
  mechanism), M89 (the data and the re-run) and M90 (on screen) are
  struck, unbuilt. Contracts stay instrumentation; `VALID_OPS` stays 8;
  the dataset carries no contract.
- What the phase leaves: the LNG ledger closed on one netted table (M86,
  M86.5); japan's address weakly CHOSEN under the hedge once its real
  Gulf contracts are forced on, and a tie under foresight (M87); the
  reason is the two futures, not scarcity of stock (M87.5).
- Deferred / open, unmeasured: why japan's tank is the one that serves
  both futures; why it holds 1.090 Mt across the hedge rows; the 20.0 Mt
  of contracts with no lane to sit on; the level itself (4.803 Mt
  observed, at most 1.6 reproduced). M86.5's three items stand.
- Open bugs: none known.
- Verification: no code or data changed since M87.5's run (374 passed, 0
  failed, 5 skipped); `verify.py` PASS.

## Phase 20 scoped (2026-12-27)

- Decisions: the human chose "grain for the rest of the world" from four
  offered directions. Eight builder's decisions are in the brief, all
  open to change before the build: a grower gets a season only with both
  a fetched harvest calendar and a fetched within-year stock reading;
  wheat and corn blended; new silos are cycle stores; probe before the
  data is written; the question on trial is M32's untested explanation
  of the US silo's too-deep summer.
- Shipped: `docs/kickoffs/chokepoint_phase20_kickoff.md`.
- Open bugs: none known.

## 2026-12-27 — M91: the hunt (harvest calendars, silo readings, eight small figures)

- Shipped: `data/m91_staging/` (`calendars.json`, `stocks.json`,
  `small_consumers.json`, `growers.json`, `downloads.json`) and
  `tools/m91_table.py`. Nothing is wired into the engine or the dataset.
- **All four recollected calendars are replaced** (ukraine, canada,
  australia, brazil's second crop), and china's June wheat with them.
- **Eight growers have a calendar AND a within-year stock reading.** The
  brief's rule alone would admit all eight. The size check says it should
  not be read alone: a harvest that lands in three months and leaves over
  twelve needs a pile, and the published series is that pile only where
  every holder is counted.

  | grower | crop, Mt | 1 Jan stock | pile needed | pile seen | share |
  |---|---|---|---|---|---|
  | south_africa | 16.5 | 6.1 | 8.4 | 9.6 | 115% |
  | canada | 51.5 | 39.5 | 34.3 | 33.6 | 98% |
  | caspian | 16.0 | 16.2 | 12.0 | 10.6 | 89% |
  | russia | 105.7 | 40.6 | 67.8 | 32.9 | 49% |
  | ukraine | 57.2 | not found | 33.4 | 15.0 | 45% |
  | argentina | 76.0 | 26.5 | 23.3 | 8.9 | 38% |
  | india | 173.0 | 27.5 (wheat) | 90.8 (wheat) | 31.6 | 35% |
  | brazil | 139.0 | 22.8 | 51.9 | 4.7 | 9% |

  The US put through the same check scores 128% (needed 224, seen 287 from
  1 September to 1 December), so the check is not biased low.
- Reading: a full season on a half-counted silo leaves the model nowhere to
  put the crop, which is M31's starved-baseline trap from the other side.
- **South_africa and caspian were not in the brief's candidate list**; the
  hunt found them.
- Not found: ukraine's 1 January 2026 reading (all grain sits between 20.6
  and 20.8); any within-year stock for the EU, australia or china.
- **The eight small figures** (USDA PSD, December 2026) against what is
  carried: iraq 9.85 (5.0), caspian 14.2 (3.0), venezuela 4.8 (2.0),
  australia 10.0 (8.0), uae 2.3 (2.0), oman 1.26 (1.0), kuwait 0.575 (1.0),
  qatar corn 0.05 with no wheat row (0.8). **Four of the eight also grow
  grain the model carries low or at zero** (iraq 6.3 against 0, venezuela
  1.6 against 0, caspian 20.7 against 16.0, australia 32.9 against 28.0),
  so consumption cannot move alone (the M86 rule).
- Corrected on the way: the summary note that Canada had no July corn
  reading was wrong; the full Statistics Canada table has it.
- Deferred: M92 (the probe) waits on the human's choice. Study items for
  Phases 17, 18 and 19 still owed.
- Open bugs: none known.
- Decisions: large downloads are not committed; their URLs and hashes are.
- Verification: 374 passed, 0 failed, 5 skipped (379 tests, `tools/run_suite.py`, 209 s); `verify.py --restart` PASS.

## 2026-12-27 — M92: the grain probe (STOP for the human)
- The human chose (b) at M91's stop: three growers in full, four in part;
  and (d): at M93 every grain figure comes from one USDA table.
- Shipped: `data/m92_staging/expectations.md` (committed first, fff31d0),
  `tools/m92_probe.py` (about 40 s), `snapshots/grain_probe.json`,
  `data/m92_staging/world_balance.json`, one guard test. Nothing is in the
  dataset.
- **The US silo on 1 September**, error against observed stocks, as the range
  of levels available at the same bill:

  | world | 1 Sep error | bill |
  |---|---|---|
  | as it stands | -28.3% | 36,338 |
  | A: three growers | -22.4 to -16.3% | 37,278 |
  | B: seven growers | -17.4 to -11.5% | 38,306 |
  | D: every grower, invented full-size silos | -20.4 to -11.0% | 42,637 |
  | as it stands, spare crop cut to 5 Mt | -16.9% | 37,643 |
  | B, spare crop cut to 5 Mt | -6.2 to -3.1% | 39,902 |

  1 June goes from -10.7% to +4.7% in B and +9.9 to +11.1% in B with the
  spare cut, so the fix at September costs some accuracy in June.
- **M32's explanation is WITHDRAWN.** With every other grower flat, the US
  silo had no foreign harvest to bridge. D gives everyone a harvest and a
  silo and most of the gap stays. B's silos with the crops left FLAT shrink
  the gap more (-13.5 to -4.6%) than B does: the stock relieves the US silo,
  the seasons do not. The caveat text is corrected in `tools/m32_seasons.py`;
  the committed scorecard keeps the old wording until M93 regenerates it.
- **The spare crop is the other half.** Holding grain costs money, so the
  model empties silos early and calls on idle crop later. It carries 124.5
  Mt a year of idle crop. USDA's world total (December 2026, every country,
  wheat + corn) is -17.6 in 2026/27, +54.5 in 2025/26, -16.2 in 2024/25. The
  countries the model omits are net buyers of about 142 Mt: M86's LNG fault,
  in grain.
- Health: nobody short and no strait full in any world. C (all eight in
  full) is fed too, against the builder's prediction; its busiest strait
  reaches 98%.
- Predictions, 4 of 9 held. Wrong: 1 (negative prices), 2 (A moved the gap by
  up to 12 points, not under 5), 4 (B's range is 5.8 points, about 6 Mt, not
  over 10), 5 (C is fed), 6 (D does not close the gap).
- `B_small` (the eight small nodes on USDA's figures) was added after the
  first run and is unpredicted. It clears kazakhstan's negative ANNUAL price
  and none of the monthly ones.
- **Open bugs: NEGATIVE GRAIN PRICES IN THE UNDISTURBED BASELINE, since M31
  (2026-08-27).** January to May in the US, January to April in canada and
  mexico, January to March in venezuela; worst -7.87 a tonne (US, January).
  No annual price is negative. They are true duals: the US opens the year
  with more grain than it can use before a harvest whose spare crop is free,
  so one more buyer in January saves five months of storage. With the spare
  cut to 5 Mt they vanish. No test checked for them.
- Decisions: the brief's stop rule (a negative price is a STOP) fired and
  nothing was tuned. Study items for Phases 17, 18 and 19 still owed.
- Verification: 375 passed, 0 failed, 5 skipped (380 tests, `tools/run_suite.py`, 262 s); `verify.py --restart` PASS.

## 2026-12-27 — M93 step 1: the grain ledger closed, staged, and stopped (STOP for the human)
- The human chose (a): seven growers, every grain figure from USDA, and the
  missing countries counted.
- Shipped: `tools/m93_net.py`, `data/m93_staging/psd_net.json`,
  `tools/m93_check.py`, `snapshots/grain_ledger_check.json`, one test.
  `data/world.json` is untouched and nothing was regenerated.
- **How the missing countries are counted.** Those in a region the map
  already has join it (southeast asia, north, west and east africa, central
  asia with kazakhstan). The rest (colombia, bangladesh, peru, taiwan...) buy
  75.6 Mt net; that and 19.7 Mt of exports USDA matches to no importer come
  off net exporters' crops in proportion to net exports. The proportional
  split is an ASSUMPTION: the table has no country-to-country trade.
- **Year moved from 2026/27 to 2025/26.** The carried figures were next
  year's forecast; the silo readings and baseline_year are 2025.
- **Spare is now sourced**: 59.7 Mt, exactly the grain that went into stock.
  China met 20.5 Mt of use from its own stock, so its demand is netted.
- Check: nobody short, busiest strait 58%, no negative ANNUAL price. US silo
  +1.6 / +3.6 / -17.2 / -1.1% (was -3.0 / -10.7 / -28.3 / -1.7%). These are
  levels, not same-bill ranges.
- **Open bug, narrowed: negative monthly prices remain** (January to April,
  worst -5.00 in the US, was -7.87). Spare cut to 40, 20, 5, 1 Mt gives
  -4.77, -3.19, -1.00, 0.00. They vanish only with no spare crop, so M92's
  "with the spare cut they vanish" was read off too small a spare, and my
  expectation that this step would remove them was WRONG. Cause: the model
  charges nothing for the crop, so its zero is the farm price of spare grain,
  and early-year stock with rent still to pay is worth a little less.
- Bug caught in the first cut: importers that re-export (uae, south_korea)
  got negative crops. The netting now uses net exports.
- Verification: SUITE: 376 passed, 0 failed, 0 errors, 5 skipped (381 tests, 297s); verify.py --restart PASS.

## 2026-12-27 — M93: the grain round in the dataset (STOP for the human)
- The human's "yes": option (a) (save the figures, label the price, bound it
  by storage rent). Undisturbed bill 36,338.40 -> 38,828.65; nobody short;
  spare grain 59.7 Mt, all of it sourced stock build.
- Shipped: `tools/build_world.py` reads the staged ledger; seven counted
  silos with harvest seasons; the price label and note; two new tests;
  `tools/regenerate.py` (the whole regeneration in dependency order, six at a
  time); `tools/m93_rerun.py`; `snapshots/pre_m93/`.
- **Scored: 19 of 20 checks.** Oil and gas headlines did not move: implied
  fear 0.1636, foresight pre-build 11.62, pooling premium 58.73, asymmetry
  17.8, 2022 shed 13.56, japan a tie in 12 of 12. Value of foresight 26.25 ->
  26.61. hormuz_closed unmet 396.8 -> 397.8. The US silo's error at 1 June
  went -10.7% -> +3.6%.
- **Wrong: prediction 15.** Caspian crude moved 0.22/t: its grain now fills
  the capped railway to china, so 0.19 Mt of crude goes another way.
- **Prediction 1 first came back 0.1099, not zero.** The Hormuz tool counted
  a strait over 99% full as full; the US-release case rose from 97.7% to
  99.46% and joined the list with 0.11 Mt unused. Full now means full (a
  tightening), and since that makes the spread nearly true by construction,
  the half that can fail is carried beside it: a case that goes short must be
  using the whole strait.
- Eight tests fired and each was traced before it was touched. Two are bill
  figures; the map test met its first grain lane (drawn to the side on
  purpose); the snapshot differed by 4e-8 Mt because it was frozen under one
  thread; japan's tank held 1.21 Mt at fear 0.3, a tie, now tested by emptying
  the tank; 2022's value of foresight is 1.53 (was 0.00), all grain timing;
  two were prices that are ranges (next line).
- **Open bug: a price after a surprise can be one end of a range.** Iraq's
  grain is worth 24.18 whichever way it is measured in the whole-year plan.
  With the first three months locked in it is anywhere from 22.41 to 25.18
  and the solver reports an end. The bill is unaffected. `determinate` does
  not catch it; `verify_prices` does.
- Deferred: M94. Study items for Phases 17, 18, 19 still owed.
- Verification: 378 passed, 0 failed, 5 skipped (383 tests, `tools/run_suite.py`, 301 s); `verify.py` PASS; grain panel driven live.

## 2026-12-27 — M94: the silos scored, and the Black Sea closed in every month

- Shipped: `tools/m94_silos.py` (called by `m32_seasons.py`; the older parts
  of that scorecard are unchanged), `tools/m94_window.py`,
  `scenarios/black_sea_grain_closed.json` (the April row, for the map), two
  invariant tests and one chip test. Both tools run in under two minutes and
  the sweep is in `tools/regenerate.py`. No dataset or engine change.
- The silos (skill = how much closer to the readings than a silo that never
  moves): caspian 0.91, russia 0.78, india 0.66, canada 0.57, south_africa
  0.46, ukraine 0.45, **argentina -5.63**. The six stay above zero whichever
  equally cheap plan is read. Argentina's is empty by April while the counted
  stock hardly moves; WHY is not measured (the reading leaves out farm stock).
  Ukraine's swing is a third of the counted one.
- The closure, four months, grain only: the bill rises 51 to 89 (0.1 to 0.2%)
  and nobody goes short in any month, warned or not. No warning costs 23 to
  68% more. **Working silos do it, not harvests**: 183 with the seven silos
  frozen, 63 with silos working and flat crops, 71 with both.
- **Which month is worst is not a finding.** June if the silos are free at New
  Year, January if they must hold their sourced New Year level. The test
  fires if the two ever agree.
- Predictions: 3 of 8 held (committed at cb7c88a). Wrong: the size of the
  bill, the month, the ratio (1.75 against at most 1.6), what warning is
  worth, and what shutting oil too costs (1.4 times, predicted 5).
- A false result caught: the first run said a winter closure costs up to
  1,886. It was rent on gas frozen in china's spare tanks. `apply()` drops
  `Store.year_opening`, so turning the year froze stock in the shut world
  only. The tool now turns the year another way and checks that a scenario
  which changes nothing costs nothing.
- Fixed on screen: a lane shut to one cargo now says which cargo and names
  its ends; a long list of shocks scrolls the page and no longer squeezes the
  map under the buttons.
- Open bugs: `apply()` drops `Store.year_opening`. No published figure is
  affected, because every engine path applies the scenario first and cuts the
  year second; but applying one to an already-cut year is silently wrong. The
  fix is one line in the engine and is the human's call. Also: a price strip
  can print "-0".
- Deferred: why argentina's silo empties; ukraine's small swing.
- Verification: 383 passed, 0 failed, 5 skipped (388 tests,
  `tools/run_suite.py`, 236 s; its first run had 1 failure, the snapshot
  test, because the shell forced single-threaded maths, and that test passes
  on an ordinary run); `verify.py` PASS; the closure driven live to the table's
  +80.1, scrubbed through all twelve months, no console errors.

## 2026-12-27 — M94.5: the two known bugs

- Shipped: (1) `apply()` copies `Store.year_opening`. (2) `engine/ranges.py`
  measures, for every price, what one tonne fewer saves and one more costs.
  The region panel, the monthly strip, "who got hurt" and the CLI show both
  figures where they differ. `--verify-prices` on a view with locked-in months
  now lists the ranges instead of re-solving the wrong question.
- How often: never in an ordinary year or a foreseen shock. After the 2026
  surprise, all 30 grain prices and no oil or gas price; Iraq's grain is
  272.32 to 274.62. Under the rolling fear 30 grain and 13 gas prices, some
  very wide (South Africa's December grain is 15 to 997), because each month
  is settled with almost nothing left to move.
- Checked against adding and removing a real tonne in all four views
  (`tests/test_ranges.py`). The first check disagreed for the risk view by
  0.015: the check was wrong, nudging one future at a time.
- Costs about half a second on an ordinary solve, 2 seconds on a surprise.
- Caught on the way: solving in threads crashed Python with an access
  violation. The threads are gone, and the time did not change.
- Also fixed: the page no longer prints "-0"; long figures wrap in the side
  panel.
- Limits: a range is read at an infinitesimal tonne, as a price is. With a
  risk preference it is read at the weights the solver settled on.
- No dataset change, and no scorecard was regenerated: no total cost or flow
  moves.
- Open bugs: none known.
- Not a bug, noted: `tools/m73_reduction.py` compares against a record made
  before the later data rounds, so it reports MOVED. Its output is identical
  before and after this milestone, which is the proof that the hedge did not
  change. `tools/m66_reduction.py` is bit-exact.
- Verification: 391 passed, 0 failed, 5 skipped (396 tests,
  `tools/run_suite.py`, 330 s); `verify.py` PASS; the surprise view driven
  live on the map with no console errors.

## 2026-12-27 — Phase 21 scoped: the oil ledger

- Shipped: `docs/kickoffs/chokepoint_phase21_kickoff.md` and its index line.
  No code, no data.
- Decisions: the human chose option (a) of four. Left out on purpose and
  waiting: the overland rail ceilings (the model sends 20.6 Mt of crude
  through Georgia where the whole railway carried 13.3 Mt), why argentina's
  silo empties, and japan's unexplained stock.
- Open bugs: none known.

## 2026-12-27 — M95: the oil hunt

- Shipped: `tools/m95_oil_tables.py`, `data/m95_staging/oil_tables.json`, a
  test that the record adds up, a DATA_NOTES section. No dataset change.
- **The tables fit.** The modelled countries pumped 4,078.5 Mt and used
  3,952.5 (refineries 3,925.8, burned 26.7). The 126.0 over compares with 83.7
  the EIA says the world put into storage.
- *(WITHDRAWN at M96, see that entry; the figures stand, the reading does
  not.)* **The dataset's spare oil is in the wrong places.** Of its 248.7 Mt idle in
  the solved baseline, iraq holds 125.1, brazil 73.2, west_africa 37.3 and
  argentina 13.1. The EIA's 2025 spare capacity is 210.5: saudi_arabia 112.8,
  uae 39.8, iraq 28.5, kuwait 26.0, algeria 3.3. So 124 Mt that the model can
  call on outside the Gulf does not exist, and nearly all that does exist is
  behind Hormuz.
- **Demand moves a lot**, because crude goes to refineries, not drivers:
  russia 139 to 259, china 626 to 738, india 191 to 271, south_korea 96 to
  139, europe_nw 241 to 300; australia 42 to 12, canada 94 to 60.
- **Production was missing countries**: west_africa 97 to 190, southeast_asia
  23 to 76, north_africa 111 to 151, russia 454 to 492.
- Decision 7's prior is already in doubt: it said spare oil falls to well under
  half of 249. Sourced spare capacity alone is 210.
- Open for the human: the year (2025 proposed), the sources (EIA for output
  and spare, JODI then OPEC for intake), and whether oil put into storage
  counts as spare beside spare capacity.
- Known gaps: Duqm's runs (oman is low), Sudan's intake, UAE spare rounded.
- Verification: the parallel suite gave 391 passed, 1 failed, 5 skipped (397
  tests, 438 s). The failure was the solve-speed test, at 3.001 s against its
  3.0 s bar with eight parts running at once; run alone it passed 3 times of
  3. No engine or data file changed. The bar was not moved. `verify.py` PASS.

## 2026-12-27 — M96: the oil ledger, netted and probed

- Shipped: `tools/m96_net.py`, `data/m96_staging/oil_net.json`, ten
  predictions (2b5974c), `tools/m96_probe.py`, `snapshots/oil_probe.json`, a
  test. No dataset or engine change.
- The human's choice: spare oil is spare capacity (210.5) plus the oil stored
  in 2025 (83.7). The 42.3 Mt left over is taken as the left-out countries' net
  purchase, a remainder; OPEC's trade rows for them give about 20 to 33.
- Healthy: nobody short, fullest strait month 68 per cent, no negative oil or
  gas price.

| Mt of crude unmet | today | netted | capacity only | control |
|---|---|---|---|---|
| Hormuz closed all year | 333.4 | 420.0 | 462.3 | 332.1 |
| 2026 throttle all year | 118.6 | 205.3 | 246 | 117 |
| 2026, four months, foreseen | 0 | 1.5 | 24.0 | 0 |
| the same without the US release | 0 | 25.0 | 47.4 | 0 |
| learned in month 3 | 16.1 | 45.0 | 59.1 | 15.6 |
| 2022 embargo, 2022 release | 0 | 0 | 0 | 0 |

- **Why**: outside the Gulf, demand less capacity is 754.4 Mt a year against
  672.0 today. The closure strands that less what the bypass pipelines carry
  (334 to 339 in every world). Added after the run; no prediction covered it.
- **CORRECTION TO M95.** "The spare oil is in the wrong places" compared idle
  wells with spare capacity. The netted world, with its spare capacity in the
  Gulf, idles brazil, west_africa and iraq too: they are the far wells. Outside
  the Gulf the dataset has LESS capacity (2,527) than was really pumped
  (2,802); it understates refinery demand there by more (3,199 against 3,536).
- Scored 6 of 10. Wrong: the bill rose 4.8 per cent, not 5 to 25; the foreseen
  event strands 1.5, not 5 to 40; the surprise 44.95, not 45 or more; the
  control is 88 below the netted world, not 100. The direction held in all four.
- The foreseen 2026 event is on an edge, and the stored-oil choice decides
  which side by itself: 1.5 or 24.0.
- Open for M97: legal obligations are days of cover on crude demand. On
  refinery intake south_korea's would be 15.3 Mt in 10.8 of tank. The probe
  held them at today's Mt.
- Verification: 393 passed, 0 failed, 5 skipped (398 tests, 568 s, six
  parts); `verify.py` PASS.
- Noted: with other projects' test runs loading the machine, the app took 22 s
  to import, past `verify.py --restart`'s 20 s wait, and the check passed once
  the server was started on its own. The wait was not changed.

## 2026-12-28 — M97: the oil ledger in the dataset, everything re-measured

- Shipped: the netted oil ledger in `data/world.json`; obligations that count
  fuel used at home (`home_use`, shown on the map's panel); a test that the
  ledger closes; every scorecard regenerated; `tools/m97_rerun.py` and
  `snapshots/hardening_m97.json`. The old scorecards are in
  `snapshots/pre_m97/`.
- Undisturbed year: bill 38,828.65 to 40,687.34, nobody short, fullest strait
  month 68 per cent.
- **13 of 16 predictions held** (20 of 23 checks). Wrong: the implied fear
  (0.098, not 0.10 to 0.20); the duration ratio (1.7, not above 10); and one
  grain price moved. Caspian grain is 2.00 a tonne cheaper at home, because
  Caspian crude now takes 0.8 of the 1.12 Mt rail line to China that they
  share. No gas price moved.
- What moved:

| | before | after |
|---|---|---|
| Hormuz closed all year, unmet Mt | 397.8 | 484.4 |
| 2026 event, foreseen, with the US release | 0 | 1.5 |
| the same without the release | 0 | 25.0 |
| what advance warning is worth, Mt | 26.6 | 53.9 |
| too short against too long | 17.8 to 1 | 1.7 to 1 |
| implied fear | 0.1636 | 0.0983 |
| four-month closure, January to April | 41.6 | 70.5 |

- **Overestimating a shock is no longer cheap.** The US reserve now fills to
  the brim (97.4 Mt) for the true event. Expecting a month more makes the
  world hold oil back, and 8.8 Mt more goes unserved. This is M65's rule (too
  long is only rent while the reserve has room), met at the true window
  instead of two months past it. A month shorter and the ratio is 35.5; a
  month longer and too long is the dearer mistake.
- **Onset and duration ignorance now trade at one rate** (spread 1.02, was
  7.3). Each month of warning is used to its limit, about 27 Mt built.
- Did not move: the foresight gas pre-build (11.62), the cost of pinning japan
  (1.19), the pooling premium (58.7), the 2022 gas shed (13.6), south_korea's
  gas mandate, the strait identity, the clock.
- japan's address is a tie in all twelve M85 cells; with contracts forced it is
  still chosen under the hedge, and only just (0.35 a year).
- **Three tool faults, all hidden until now by worlds in which nobody was
  short.** `m85_probe.py` and `m87_probe.py` read a column that does not exist
  (`unmet` for `volume`), which an empty list never reached. `m62_ownership.py`
  charged ownership with shortage the pooled world already had, and its
  headline flipped back to "a supply cost". It counts induced shortage now.
- **A fourth fault, in `m74_risk.py`.** The risk relabelling has two forms,
  either side of a fear of 1 - alpha (0.10). The implied fear crossed it and
  the tool knew only one. With the right one the match is 6e-15; the engine
  was always right.
- **Dread buys the stock for the worst future it can see.** At full weight the
  planner holds 15.0274 Mt of gas, foresight of a shock ending in month 7, to
  the fourth decimal; foresight of the event itself (11.62) comes at a quarter
  weight. The old test held it to the second figure and could not tell.
- The 2022 carry search finds a switch again, at 36 per cent of the sourced
  storage cost. It is not the zero-cost tie M58.6 retired: waiting costs money
  there. The month-6 claim stays retired.
- Tests restated, each with its reason in the test: the duration pair, the
  2022 release (West Africa displaced, not Iraq), the 2022 foresight pin, the
  south_africa cut-off case (it has to be cut off now), the fear windows, the
  ownership pair, the M85 and M87 records, the banded tranches, the 2022 carry
  search, three page figures.
- **OPEN BUG, found and not fixed.** `mapview.py`'s `freight_before` subtracts
  the shocked world's storage rent from the undisturbed bill, so one baseline
  reads 14,535.2 beside Suez and 14,084.0 beside 2022 (really 14,498.3). Since
  M31, when rent stopped being constant. Not shown on the page; `freight_pct`
  inherits it.
- **The implied fear now depends on the gas stop-price.** Across the sourced
  band it reads 0.114, 0.098 (carried) and 0.094; at M76 and M86 it was the
  same at every value. Quote it as 9.4 to 11.4 per cent when the band matters.
- The renewing fear lost M86.5's one sensitivity to the event's depth (0.0626
  against 0.0607), which fits the reason given then: that event sat on the edge
  of costing nothing, and this one does not.
- Not measured: why a longer feared event no longer lowers the implied fear.
- Verification: full suite 394 passed, 0 failed, 5 skipped (399 tests);
  `verify.py` PASS; `python -m engine check` shows crude 4,246.8 against
  3,952.5, the 294.2 Mt of named spare.
- STOP. M98 is next.

## 2026-12-28 — M98: What oil now says (PHASE 21 COMPLETE)

**Held.**
- The strait's ceiling pins the total (81.327 Mt); storage only picks the mix.
- The US release is worth exactly its own volume (23.4652 Mt).
- 2022 strands nobody, and nobody's ignorance costs anything in it.
- Restriction never lowers the bill; the ledger balances to 294.2 Mt of named
  spare.

**Changed, and why.** One cause: the world outside the Gulf needs 754 Mt a year
from it, where the old figures said 672.
- The foreseen 2026 event leaves 1.5 Mt unmet (was none). A surprise leaves
  53.9 Mt more (was 26.6).
- Hormuz closed all year leaves 484.4 Mt unmet (was 397.8).
- Expecting too long a shock is no longer cheap (1.7 to 1, was 17.8), because
  the US reserve is already full for the true event.
- The implied fear is 9.8 per cent (was 16.4), and moves with the gas
  stop-price.
- 2022's released barrels displace West African crude, not Iraqi.

**Driven live**, page against terminal and scorecard, no console errors: 2026
43,758.9 and 1.5 Mt; closed 455,363.1 and 484.4 Mt; 2022 41,439.8 and none;
2026 expected to end in July 50,719.8 and 10.4 Mt, in May 55,424.4 and 18.3 Mt;
learned in March 78,384.4 and 55.5 Mt.

- **`freight_before` fixed.** Each bill now loses its own world's rent, so the
  undisturbed freight reads 14,498.3 beside every scenario. The test had
  subtracted the same wrong rent and so agreed with the bug.
- **Three faults found by driving it, fixed.** The impact report printed a
  four-month closure with no months and a release as "store_authorization 0.0";
  a 7.549 per cent change showed as 7.6 (rounded twice) where the terminal says
  7.5; a sea lane and a pipeline between the same two regions read the same.
- The README's Suez caption said 1.1 per cent; it is 0.9, and a test reads it.
- Deferred, unchanged: the overland rail ceilings, argentina's silo, japan's
  unexplained stock, Duqm, why a longer feared event no longer lowers the
  implied fear.
- Open bugs: none known.
- Verification: full suite 395 passed, 0 failed, 5 skipped (400 tests); `verify.py` PASS.
- STOP. No phase is scoped.

## 2026-12-28 — M99: the pipes and rails hunt (Phase 22 opens)
- Shipped: `tools/m99_pipes.py` stages every figure read this session in
  `data/m99_staging/pipes.json` (16 sources, each marked `fetched` or
  `search_excerpt`) beside today's ceilings and flows, and prints the table.
  `--check` and `test_the_pipes_hunt_still_describes_this_world` hold the
  record to the dataset. Nothing is wired into the dataset.
- Found: (1) the Saudi bypass's real limit is what Yanbu can LOAD (4.5 mb/d
  nominal, 224.1 Mt; 4.0 to 5.0 across sources, never tested for a year), not
  what the pipe pumps; the dataset's 249.0 is the top of that range by
  coincidence. (2) It ends on the Red Sea, behind Bab-el-Mandeb for Asia;
  the model ends it at oman. (3) The UAE line's 89.6 holds. (4) CPC, the
  Caspian's main export pipe (72.5 Mt, carried 64.8 in 2025), is missing, so
  the model runs Baku-Tbilisi-Ceyhan full at 59.8 where it really carried
  28.2, and runs 19.3 Mt of crude through a Georgian corridor whose railway
  reports carrying none. (5) Canada's sea lanes have no ceiling: the model
  ships 122.1 Mt of Canadian crude by sea normally and 188.3 with Hormuz
  shut; the two real tanker outlets total 43.3 and carried 27.4 in 2025.
  (6) Iraq-Turkey and Goreh-Jask are real Hormuz bypasses with usable
  figures (26.5 and 14.9 Mt); Atyrau-Samara (17.5) was found on the way.
- Deferred: fetch the `search_excerpt` sources whole before any figure enters
  the dataset (M101). Druzhba, Skovorodino-Mohe, Canada-US pipes and three
  rail lanes were not hunted again. SUMED needs a Red Sea node or a rule.
- Open bugs: none.
- Decisions: none taken; four are the human's (see Current state). The
  brief's decision 2 said the 20.6 against 13.3 Georgia disagreement was
  open; M70 had already cut that lane to 19.3. The remaining fault is that
  19.3 is still more crude than the railway carries of everything.

## 2026-12-29 — M100: the pipes probe
- Shipped: `data/m100_staging/expectations.md` (the four choices and twelve
  predictions, committed at 127397b before the tool existed);
  `tools/m100_probe.py` (seven worlds by nine runs, every ceiling read from
  M99's staged table); `snapshots/pipes_probe.json`;
  `test_the_pipes_probe_used_the_staged_ceilings`.
- Measured, crude nobody gets (Mt), today / all changes: Hormuz closed
  420.0 / 399.3; 2026 event all year 205.3 / 184.6; four months foreseen
  1.5 / 0.0; no release 25.0 / 18.1; learned in month 3 45.0 / 38.1; 2022
  and Suez closed 0 / 0. By cause, Hormuz closed: ceilings +34.7 (Yanbu
  24.9, Baku-Ceyhan 9.8 of stranded Caspian oil), new pipes -45.6 (Iraq-
  Turkey 26.5, Jask 14.9, Caspian oil released 4.2), Canada 0.0, endings
  0.0. Ways round Hormuz: 338.6 today, 355.1 after. Undisturbed bill 40,687
  to 40,388.
- The brief's prior (decision 7) is WRONG on three of four clauses, as
  predicted before the run: more bypass, both closures strand less, the
  foreseen 2026 event strands nobody; 2022 still strands nobody.
- Wrong predictions: (6) with the new pipes Baku-Ceyhan falls from full to
  11.2 Mt undisturbed (Iraq-Turkey feeds Turkey, Atyrau-Samara is cheaper),
  the Georgian corridor still carries 19.0 of crude. (12) SUMED changes one
  bill: Suez closed, by 0.8%, because the scenario's own text says SUMED
  stops with the canal and the probe's pipe stays open.
- Found, not predicted: (a) with the line ending on the Red Sea the model
  sends 158 Mt a year through Yanbu to Europe in an ORDINARY year (it
  carries nothing today): Suez use goes 22% to 57%, the Bosphorus 27% to
  59%, and two Russian pipes run full. Nothing is full, but that is more
  than Yanbu is known to ship in normal times; no source for its normal-year
  exports has been read. (b) Canada's two outlets both run full undisturbed
  (43.3 against 27.4 carried in 2025).
- Deferred: Yanbu's coordinates and the four new pipe lengths are map
  estimates; the eleven `search_excerpt` sources are not yet fetched whole.
- Open bugs: none.
- Decisions (the human's, before M101): (1) whether `suez_closed` shuts
  SUMED too, as its text says; (2) how the dataset holds Canada's Pacific
  outlet, shared by two lanes (the probe used a seventh "strait"; the other
  way is one lane); (3) whether to accept 158 Mt through Yanbu in an
  ordinary year or first hunt its real normal-year exports.
- Verification: full suite 397 passed, 0 failed, 5 skipped (402 tests); `verify.py` PASS.

## 2026-12-31 — M100.5 and the M101 probe: Yanbu hunted, the canal tolls on trial

- Shipped: `data/m101_staging/hunt.json` (Yanbu 0.76 mb/d = 37.84 Mt of
  crude in 2025, Argus quoting Kpler; all eleven M99 snippet sources read
  whole and confirmed; four of five pipe lengths sourced).
  `tools/m101_tolls.py` -> `data/m101_staging/tolls.json`: laden toll in
  dollars a tonne from the Suez Canal Authority's schedule (in force since
  15 January 2024, plus the 2025 surcharge, at SDR 1 = $1.35491) and the
  Panama Canal Authority's 2025 tariff. Suez crude 3.99, grain 4.50, LNG
  11.67; Panama 4.10, 3.27, 9.01. `tools/m101_probe.py` ->
  `snapshots/tolls_probe.json`, on M100's `all_sumed` world, the toll added
  to the solver's cost vector after the LP is built (probe-only device).
  Expectations first (a908432); 9 of 11 held.
- Measured, ordinary year: Yanbu 159.4 Mt with no toll, 25.2 with the laden
  toll and SUMED charged the canal's crude toll, 124.5 with SUMED free
  (it becomes the free way round the toll). Real 37.8. Suez use 58% to 14%,
  Bosphorus 63% to 37%. Bill +1.1%. No shortage figure moved in
  `hormuz_closed` (399.3 / 35.2 / 29.2), `hormuz_2026_timed`, `suez_closed`,
  `black_sea_grain_closed` or `spr_2022`. Largest price move 4.50
  (east_africa grain).
- Wrong predictions: (6) Panama carries NOTHING in the model with or without
  a toll, in today's dataset too, so its toll changes nothing. (9) charging
  the empty return changes no crude tonnage: the 25.2 Mt moves to SUMED.
- Found, not predicted: (a) the LNG toll (11.67) removes all 12.4 Mt of
  Qatar LNG from Suez. The model's freight is one rate for every cargo
  (1 per tonne per 1,000 km), which is cheap for LNG, so a real-dollar toll
  outweighs 11,000 km of sailing. Whether that rate is right for LNG has no
  source read. (b) Panama idle in the ordinary year is a standing gap: the
  real canal carries US gas and grain to Asia.
- Deferred: the dry bulk and LNG surcharge start dates; Yanbu's coordinates
  and Atyrau-Samara's length (snippets only); SUMED's tariff (not public).
- Open bugs: none.
- Decisions (the human's, before the dataset is written): (1) SUMED's
  charge: the canal's crude toll, stated as an assumption, or nothing;
  (2) the LNG toll: charge it as published, or hold LNG's toll out until
  LNG freight is sourced; (3) laden only, or the empty return too.
- Verification: no engine, dataset or served file changed; the suite and
  `verify.py` stand from M100 (397 passed, 0 failed, 5 skipped; PASS).

## 2026-12-31 — M101: the pipes, the Red Sea ending and the canal tolls in the dataset

- Shipped (engine): `World.canal_tolls` (canal -> cargo -> $/t, dataset
  state), added to the solver's cost vector by `solver.lane_toll` and
  carried through `apply`, `collapsed` and the stitched worlds; used by
  `cheapest_route`, the hand check and `tools/m62_ownership.py`.
  `Chokepoint.kind` ("strait" or "terminal"). Proved bit-exact on the old
  dataset before any data moved (snapshot compare: zero differences).
- Shipped (dataset, every figure read from `data/m99_staging/pipes.json` or
  `data/m101_staging/tolls.json` by the builder): new place `saudi_red_sea`
  (Yanbu); the Saudi line ends there at 224.1 Mt (Yanbu's loading capacity);
  eight crude-only sea lanes out of it; SUMED 124.5 Mt, priced as the canal
  lane plus the canal's crude toll (an assumption, labelled);
  Baku-Ceyhan 50.0; CPC 72.5; Atyrau-Samara 17.5; Iraq-Turkey 26.5;
  Goreh-Jask 14.9; Westridge 31.4 as a seventh shared ceiling (kind
  terminal) on two new Canadian Pacific crude lanes, Atlantic crude capped
  at 12.0. Tolls: Suez crude 3.99, grain 4.50; Panama crude 4.10, grain
  3.27; LNG 0 at both, held out. `suez_closed` shuts SUMED by name. 32
  nodes, 125 lanes, 7 ceilings, 114 sources.
- Shipped (tools, tests): `tools/m101_rerun.py` ->
  `snapshots/hardening_m101.json`; `python -m engine check` lists every
  pipe with its ending, ceiling and source, and the tolls. New tests: the
  pipes are the staged pipes; the tolls are the staged tolls; a toll rides
  through every world the engine builds. Retired with its reason:
  `test_the_pipes_probe_used_the_staged_ceilings`.
- Measured, ordinary year: bill 40,812.63 (from 40,687.34), nobody short.
  Suez 18% used, Bosphorus 37, Hormuz 60, Malacca 64, Panama 0.
- Measured, shocks: `hormuz_closed` unmet 463.7 (crude 399.3). Foreseen
  2026 event: unmet 0 (was 1.5); surprise at month 3: 48.6 Mt, and the
  pre-build is 48.6 (M36's identity in its plain form again). Duration:
  one month short 11,464, one month long 4,075, ratio 2.8 (was 1.7); too
  long still strands 4.8 Mt though the US reserve is no longer full on the
  eve (92.0 of 97.4). Implied fear 0.0994. 2022: the reserve empties in one
  month and stands in for US (-14.0) and Canadian (-10.6) output only.
  Closing Suez now raises freight 1.2% (was 2.9%).
- Predictions: 22 of 23 held (`snapshots/pre_m101/EXPECTATIONS.md`, commit
  f828c7a, before the regeneration). Wrong: duration asymmetry above 3.
- Tests re-read, each with its reason in the test: the dread reaches the
  foresight pre-build by weight 0.5, not 0.25 (M86.5's reading again); the
  exchange rate between the two kinds of warning does not admit one number
  again (0.98 at one month, 0.77 at two); the stock-budget identity holds
  only among rows that are short; holder probe 4 of 8, exposure probe 6 of
  8; a level left by a tie is no longer asserted in the holder probe.
- Found, not predicted, and NOT fixed (the human's call):
  (a) WESTRIDGE RUNS FULL in the ordinary year (31.4 of 31.4; real 2025:
  22.9). The no-strait-saturates checks now look at straits only, with the
  reason in `_straits`. (b) TWO NEW PIPES RUN FULL in the ordinary year:
  Iraq-Turkey 26.5 (real 2025: 2.7) and Atyrau-Samara 17.5 (real 11.1).
  M99's rule says a pipe full in the undisturbed world usually means a real
  route or a real cost is missing. (c) CPC carries 38.6 (real 64.8),
  Baku-Ceyhan 11.2 (real 28.2), the Georgian corridor 19.0 (real about 0).
  (d) Yanbu's oil goes by the canal or by SUMED at exactly the same cost: a
  tie; read nothing off which. (e) After a surprise only one grain price is
  a range, where thirty were. (f) The page's header counts 32 regions and 7
  chokepoints; one is a pipe's end and one a terminal.
- Deferred: Atyrau-Samara's length is still a map estimate (the source page
  did not load; labelled recollection); LNG freight and so the LNG toll;
  SUMED's real tariff; Panama idle; the Georgian corridor's unused room;
  Druzhba, Skovorodino-Mohe, Canada-US pipes and three rail lanes not
  re-hunted.
- Open bugs: none known.
- Verification: suite 399 passed, 0 failed, 5 skipped (404 tests, by `tools/run_suite.py`); `verify.py --restart` PASS; all 24 scorecard tools regenerated.

## 2026-12-31 — M102: what the pipes now say (PHASE 22 COMPLETE)

- Shipped: the page header counts 31 regions, 6 chokepoints and 1 export
  terminal (it said 32 and 7); `n_terminals` in the view model; a README
  paragraph on the bypass; both plates recaptured;
  `test_the_header_counts_regions_and_straits_not_places`.
- Driven live (port 5087, zero console errors), page against CLI:
  `hormuz_closed` 433,548.3 and 463.7 Mt unmet on both; Hormuz SHUT, Bab
  el-Mandeb 48%, Malacca 14%; the Saudi line 224.08, UAE 89.63, Iraq-Turkey
  26.48, Goreh-Jask 14.94, all at their ceilings. `hormuz_2026_timed`
  43,124.7, unmet none, chips naming months 3-6 and "authorise 23.5 Mt".
- WHAT HELD: the strait's ceiling pins the total and storage picks the mix;
  a release is worth its own volume; value of foresight equals the
  pre-build; 2022 strands nobody under any belief; japan's address is a tie
  in all twelve cells; the clock alone is exact; no gas figure moved
  (mandate 1.0973, rolling hazard 0.0607, pooling premium 58.7, foreseen gas
  pre-build 11.62).
- WHAT CHANGED, and why:
  1. A closed Hormuz strands 399 Mt of crude, not 420. The four bypass
     pipes carry 355 Mt at their ceilings (Yanbu's loading limit cut the
     Saudi line by 25; Iraq-Turkey and Goreh-Jask added 41).
  2. The Saudi bypass oil goes EAST through Bab el-Mandeb (India 82,
     Southeast Asia 117, China 26), none to Europe. It used to appear at
     oman, past every strait.
  3. The foreseen 2026 event strands nobody (was 1.5 Mt); as a surprise it
     strands 48.6 (was 53.9). More oil can leave without the strait.
  4. Guessing a month too short costs 2.8 times guessing too long (was
     1.7). The US reserve no longer fills before the event, but too long
     still strands 4.8 Mt; why is not measured.
  5. In an ordinary year Yanbu ships 25 Mt (was 159 with no toll; real
     38), and Suez runs at 18% (was 58%). The toll did that.
  6. Closing Suez raises freight 1.2% (was 2.9%): with the toll charged,
     little oil used the canal to begin with.
  7. The 2022 release stands in for US and Canadian output only. Canadian
     oil can no longer leave by sea beyond its two real outlets.
  8. The dread buys the foresight stock by a half weight, not a quarter.
- Deferred, open for the next phase: three ceilings full in the ordinary
  year (Iraq-Turkey, Atyrau-Samara, Westridge); CPC and Baku-Ceyhan under
  their real volumes; LNG freight and toll; SUMED's tariff; Panama idle;
  Atyrau-Samara's length; the study items owed since Phase 17.
- Open bugs: none known.
- Verification: suite 400 passed, 0 failed, 5 skipped (405 tests, by
  `tools/run_suite.py`); `verify.py --restart` PASS.

## 2027-01-01 — M103: the freight hunt (Phase 23 opens)

- Shipped: `tools/m103_freight.py` -> `data/m103_staging/freight.json`
  (13 sources, all fetched; every conversion written out; a
  looked-for-and-not-found list); `test_the_freight_hunt_still_describes_
  this_world`. Wired into nothing.
- Found, 2025, dollars a tonne per 1,000 km (today: 1.0 for every cargo):
  CRUDE (OPEC's annual bulletin, spot): Gulf to East 1.59, West Africa to
  East 1.38, West Africa to US Gulf 1.81. The two big-ship routes differ by
  15%, inside the brief's one-third test.
  GRAIN (USDA, 2025 averages): US Gulf to Japan 2.74 (Panama toll taken
  out), to Rotterdam 2.53, to China 2.45; Santos to Shanghai 1.85, Santos
  to Hamburg 3.48. The US pair agree (9%); the Brazil pair do NOT (88%):
  Santos pays nearly the same to ship 10,000 km as 20,000.
  GAS: 2025 spot 2.99 to 3.70 (GECF, one quarter and one month only); a
  modelled 2025 voyage 6.25, of which 45% is boil-off (FTI for the ACCC);
  a new ship at long-run rates 5.98 (Gaffney Cline). 2025 spot charter
  rates were the lowest on record (GECF: $20,000 a day, half of 2024; IEA:
  about 40% of the five-year average).
  PIPELINES (published tariffs): CPC 25.2, KazTransOil export lines 21.7,
  Trans Mountain to Westridge 49 to 63. Today: 0.6.
- Verdict on the brief's prior: gas is 2 to 4 times oil per tonne-km, and
  grain sits between. Held.
- Not predicted: (a) EVERY sourced sea rate is above 1.0, so all freight
  rises, not only gas. (b) A pipeline tariff is 15 to 40 times sea freight
  per kilometre, the opposite of the model's 0.6 discount. A tariff repays
  the builder and is not the cost of pumping one more tonne; which the
  model should charge is the human's call. (c) Short sea routes cost 12 to
  20 a tonne whatever their length, so a fixed cost per voyage is real.
- Not found (in the staged file): OPEC's route definitions and ship sizes;
  an annual 2025 gas shipping cost by route in numbers; grain rates for the
  Black Sea, Argentina and Australia; tariffs for Baku-Ceyhan, Iraq-Turkey,
  Goreh-Jask, the Saudi and UAE lines and SUMED; any rail tariff; the
  headings of Trans Mountain's five toll schedules; Trans Mountain's length
  (1,150 km is a recollection).
- Decisions for the human (the brief's stop): the rate rule for each cargo;
  which gas figure (2025 spot or long-run cost); whether gas boil-off
  counts as freight; what pipelines pay.
- Open bugs: none known.
- Verification: suite 401 passed, 0 failed, 5 skipped (406 tests, by `tools/run_suite.py`); `verify.py` PASS.

## 2027-01-01 — M104: the freight probe

- The human's choices at M103's stop ("1a 2a 3a 4a"): one rate per cargo,
  the mean of its long-haul routes; gas at 2025 spot; boil-off is not
  freight; pipelines keep 0.6 with the tariffs probed apart. Recorded in
  the staged file (`chosen`): oil 1.5917, grain 2.6094, gas 3.037 per tonne
  per 1,000 km of sea.
- Shipped: `tools/m104_probe.py` -> `snapshots/freight_probe.json` (eleven
  cases by six runs); `test_the_freight_probe_still_describes_this_world`.
  Predictions committed first (a8c7fc9). Nothing is in the dataset.
- Measured, ordinary year, every cargo re-priced (`all`): bill 40,813 ->
  53,545 (+12,732: oil +5,717, grain +2,601, gas +4,407, and they add up
  because no cargo's price moves another's, measured 0.0). Nobody short,
  fullest strait month 62%, no negative oil or gas price.
- Measured, shocks: unmet tonnes identical to today's to 1e-6 in all five
  (closed Hormuz 399.32 / 35.20 / 29.21). Closing Suez costs 819 (today
  171); the Black Sea closure 211 (81); the 2026 event 2,802 (2,312).
- 11 of 12 held. WRONG, 7: I predicted gas would stay in Suez once gas
  freight was sourced. It leaves at every rate (19.5 Mt -> 0). It does not
  sail round Africa: Qatar sells to Asia instead and Europe buys Atlantic
  gas, a swap that costs the system 64 in all, 3.3 a tonne, against a toll
  of 11.67. The brief's prior (a) is wrong for the same reason.
- The brief's prior, verdicts: (a) wrong, above. (b) Panama carries gas:
  WRONG, it carries nothing in any case. (c) gas prices spread: held, +2.7
  to +25.7 a tonne; the implied fear is not measured here. (d) oil
  shortages do not move: held. (e) the pipes' gaps narrow only with a
  tariff: WRONG both ways; they do not narrow without one, and with one
  CPC and Atyrau-Samara carry nothing (real 64.8 and 11.1).
- Found, not predicted:
  (1) YANBU IS A KNIFE EDGE ON THE TOLL. 159 Mt with no toll (M101), 25.2
  with the loaded-ship toll at today's freight, 114.7 at sourced freight,
  25.2 again with the toll charged both ways. Real: 37.8. Two cases were
  ADDED AFTER THE FIRST RUN to measure that (`all_rt`, `all_rt_gastoll`);
  they carry no prediction and the file says so.
  (2) Against 2025 the seven-route gap gets WORSE with sourced freight and
  a one-way toll (114 -> 177), and is the same as today with the toll both
  ways (113).
  (3) Dearer sea freight fills Russia's land routes in the ordinary year:
  the pipe to China 0 -> 30.0 (its ceiling), the pipe to NW Europe 31.5 ->
  49.8 (its ceiling), rail to China 0 -> 5.3. Neither pipe was re-hunted
  in Phase 22.
  (4) The round-trip and loaded gas toll give the same answer: no gas in
  Suez either way.
- Still full with no shock applied: Westridge, Iraq-Turkey, Atyrau-Samara,
  the Caspian lanes to China, the Georgian corridor, Canada's Atlantic
  crude lane; and now the two Russian pipes.
- Decisions for the human: whether the rates go in; the canal toll one way
  or both ways (this reopens M101's "loaded ship only"); the gas toll.
- Not measured: the implied fear, the duration figures, any scorecard.
- Open bugs: none known.
- Verification: suite 402 passed, 0 failed, 5 skipped (407 tests, by `tools/run_suite.py`); `verify.py` PASS.

## 2027-01-01 — M105: freight by cargo, in the dataset

- The human's choices at M104's stop: the sourced rates go in; canal tolls
  are charged for both passages (this reverses M101's loaded-ship-only
  choice); gas pays the toll.
- Shipped, engine: `World.lane_costs` ({lane: {cargo: cost}}), read only
  through `solver.lane_cost(world, edge, commodity)`, which falls back to
  the lane's single cost. Proved on the OLD dataset before any figure
  moved: zero snapshot differences above 1e-9, and four shocked bills
  identical to the last digit (`snapshots/pre_m105/pre_engine*`).
  `test_a_lane_cost_rides_through_every_world_the_engine_builds` holds the
  field through every place a World is built and greps that nothing prices
  a lane from `edge.cost`.
- Shipped, data (all through `tools/build_world.py` from
  `data/m103_staging/freight.json` and `data/m101_staging/tolls.json`): a
  `freight` block with each rate and its sources; every lane carries
  `cost_by_cargo`; tolls are `round_trip_per_tonne` (Suez oil 7.11, grain
  8.32, gas 21.59; Panama oil 7.59, grain 6.05, gas 16.66). Pipelines stay
  at 0.6 and rail at 1.0, both unsourced and labelled so.
  `test_each_lane_charges_each_cargo_its_staged_rate` holds each rate to
  the staged file. `python -m engine check` prints the freight table with
  its sources.
- The round: 21 predictions committed before regeneration
  (`snapshots/pre_m105/EXPECTATIONS.md`, cfa4f96); all 24 tools re-run;
  scored by `tools/m105_rerun.py` into `snapshots/hardening_m105.json`:
  26 of 28 checks held. M101's record is archived in `snapshots/pre_m105/`.
- Decision 8's stop rules, checked on the regenerated ordinary year: nobody
  short; no strait full (fullest Malacca 65%); no negative oil or gas
  price in any month. No stop.
- WRONG, row 3: the implied fear FELL, 0.0994 -> 0.0745 (predicted a rise
  to 0.10 to 0.16). Why is not measured. A candidate: the event's gas
  comes by longer routes than an ordinary month's, so dearer freight
  raises what a stored tonne saves in the event by more than what it
  costs to buy; not tested.
- WRONG, row 18: two undisturbed prices fell by more than 0.5, both grain
  at an exporter (argentina 2.26 -> 0.36, brazil 3.35 -> 2.68). An
  exporter's price is the buyer's price less freight, and freight rose.
  Median moves: oil +1.5, gas +20.3, grain +18.5 a tonne.
- Did not move at all: every shortage (closed Hormuz 463.7 Mt in all), the
  value of foresight (48.58 Mt), the foreseen gas pre-build (11.62 Mt),
  the 2022 gas shed (13.56 Mt), the window sweep, Korea's mandate.
  Moved as predicted: duration asymmetry 2.81 -> 2.76; pooling premium
  58.7 -> 73.9; rolling hazard 0.0607 -> 0.0616; cost of pinning japan
  1.19 -> 5.26; the dearest Black Sea closure 0.25% -> 0.43% of the bill.
- RESTATED, three findings, each with its reason in its test:
  (1) THE OWNERSHIP IDENTITY GAINS A TERM. Extra stock the floors force ==
  demand not served + supply produced earlier. The national world holds
  0.793 Mt more at the seam and nobody is short: exactly 0.793 Mt more gas
  is produced in months 1-2 from wells with room, and the year's
  production is unchanged. M62's form was the case where that term is
  zero. `tools/m62_ownership.py` writes `produced_earlier_mt`.
  (2) "THE SEAM RESPONDS TO THE EVENT MASS, NOT ITS SPLIT" (M74) IS OFF
  TRIAL, and M86.5's open question is answered: the gap is real, not the
  knife edge. Two-future / three-duration seams: 3.88 / 1.10 Mt at 0.9 p*,
  4.99 / 1.60 at p*, 6.11 / 2.87 at 1.1 p*, 6.13 / 5.15 at 1.3 p*. Why is
  not measured.
  (3) THE DREAD LADDER SLID DOWN ITS OWN STAIRCASE. A quarter weight now
  stores 7.95 Mt (10.47), a half 10.47 (13.09), full weight 13.09 (15.03,
  foresight of the longest duration). The seam is the same function of
  the weight on each event future; the implied fear fell below 1 - alpha,
  so full weight no longer puts everything on the event.
- Re-read, not restated: the implied fear no longer moves with the window
  on EITHER side (M40's first reading; M57 had overturned it). Korea's
  mandate prices 16.22 in February and 18.29 in March where both were the
  rent (17.25); the four deep months still average the rent to the cent.
  japan's tank holds 0.755 Mt in the p = 0.2 hedge and capping it costs
  -7e-11: a tie, and that test now scores the cap (M84's rule). The 2022
  value of foresight is 0.85 (0.0015% of the bill): grain timing and one
  month of India's crude tank, traced. The 2022 shed is shared differently
  among four equal-value slices (japan 2.35 -> 3.18, total unchanged).
  M85's record scores 3 of 8 (was 4): prediction 5 is void again.
- Full with no shock applied, by name: Westridge (terminal); pipes
  Iraq-Turkey (26.5), Atyrau-Samara (17.5), Russia-China (30.0),
  Caspian-China (17.5); rail Russia-China (5.27), Caspian-China (1.12),
  the Georgian corridor (19.28); Canada's Atlantic crude lane (11.95).
  Russia's pipe to China is new on this list, as M104 measured.
- Suez carries 47.5 Mt (14%): 22.3 grain, 25.2 Yanbu crude, no gas. Panama
  carries nothing. Yanbu ships 25.2 Mt (real 37.8).
- A known inconsistency, left for the human: the staged grain rate took
  the LOADED Panama toll (3.27) out of the US Gulf to Japan quote, and the
  dataset now charges 6.05 for both passages. About 1.5% of the grain rate.
- README: only the figures its test guards were re-read (implied fear
  7.5%, the dread paragraph, the pinning share, the Suez caption 0.9%);
  both pictures re-taken. The rest is M106's.
- The caption test now solves the scenario FILE the picture loads (it
  shuts SUMED too); its own canal-only shock rounds to 0.8%.
- Not measured: why the implied fear fell; why the split matters; which
  lanes make February's gas cheaper than March's; whether the longest
  duration is still what full dread would buy at a fear above 1 - alpha.
- Open bugs: none known.
- Verification: suite 404 passed, 0 failed, 5 skipped (409 tests, by `tools/run_suite.py`); `verify.py --restart` PASS.

## 2027-01-01 — M106: what freight now says (PHASE 23 COMPLETE)

- Shipped: the README re-read in full against the scorecards and the
  dataset (the freight rates named; a finding on freight; "one freight
  rate for every cargo" replaced by what is true now; 118 sources; 23
  phases; the parallel suite runner). `test_the_readme_quotes_the_
  scorecards` now also holds the three rates, the registry's size and
  Qatar's real sales to Europe. No dataset, engine or page change.
- Driven live (port 5087, zero console errors), page against engine:
  ordinary year 53,880.9, unmet none, Hormuz 60%, Malacca 65%, Suez 14%
  (47.5 of 337.3 Mt: Yanbu crude 25.25 and grain, no gas), Panama 0 of
  103.5, Westridge 100%. `suez_closed` 54,364.2 (+0.9%); `hormuz_closed`
  444,374.8 and 463.7 Mt unmet, Bab el-Mandeb 49%, Suez 1%;
  `hormuz_2026_timed` 56,589.0, unmet none. All equal to the engine's.
- THE GAS LANES: on the page all of Qatar's gas goes east (China 34.84,
  India 8.80, South Korea 3.98) and Europe's comes from the US (81.6),
  West Africa, Canada, Russia and North Africa. No gas lane passes Suez
  or Panama in the ordinary year or in any of the fifteen saved shocks
  (measured, each one solved). GIIGNL's 2025 matrix (staged at M86) has
  Qatar selling 9.0 Mt to Europe. The model's swap costs a single planner
  less than the toll (M104: 3.3 a tonne against 11.67); real cargoes
  follow contracts, which are not in the engine (Phase 19).
- WHAT HELD: every shortage in every shock (closed Hormuz 463.7 Mt); the
  value of foresight (48.58 Mt) and its equality with the pre-build; the
  foreseen gas pre-build (11.62 Mt); the 2022 gas shed (13.56 Mt); the
  strait's ceiling pins the total; a release is worth its own volume;
  japan's address is a tie; Korea's mandate; the window sweep.
- WHAT CHANGED, and why:
  1. The ordinary bill is 53,881, not 40,813. Every sourced sea rate is
     above the old 1.0.
  2. The implied fear is 7.5%, not 9.9%. Predicted to rise. Why is not
     measured.
  3. No gas uses Suez (was 19.5 Mt before the gas toll). The toll is
     dearer than swapping buyers.
  4. Each nation holding its own reserve costs 73.9 (was 58.7), and the
     extra stock is gas produced two months earlier, not demand unserved.
  5. Three possible durations store less than two futures at the same
     fear (1.6 against 5.0 Mt). "Mass, not split" is withdrawn. Why is
     not measured.
  6. The dread stores 8.0 Mt at a quarter weight (was 10.5) and 13.1 at
     full weight (was 15.0). It follows from 2.
  7. Closing Suez costs 0.9% of the bill (was 0.4%); the dearest Black
     Sea closure 0.43% (was 0.25%). Detours cost more at real freight.
  8. Grain prices at two exporters fell (argentina, brazil): an
     exporter's price is the buyer's less freight.
  9. Russia's pipe to China runs full in the ordinary year. Sea freight
     rose and the pipe's unsourced 0.6 did not.
- Deferred, open for the next phase: why the implied fear fell; why the
  split matters; pipeline and rail rates (unsourced); the Russian and
  Chinese pipes (not re-hunted); nine lanes and one terminal full in the
  ordinary year; Panama idle; Yanbu 25 against 38; the grain rate's toll
  inconsistency (about 1.5%); SUMED's charge; argentina's silo; japan's
  stock; the study items owed since Phase 17.
- Open bugs: none known.
- Verification: suite 404 passed, 0 failed, 5 skipped (409 tests, by `tools/run_suite.py`); `verify.py` PASS.

## 2027-01-02 — M107: why the implied fear fell (Phase 24 opens)

- Shipped: `tools/m107_fear_why.py` -> `snapshots/fear_why.json`;
  predictions first (`data/m107_staging/expectations.md`, 68e41e4, with an
  addendum committed before the follow-up);
  `test_the_fear_decomposition_still_describes_this_world`; the tool is in
  `tools/regenerate.py` after `m40_fear`. No dataset or engine change.
- HOW: the old and new datasets differ only in per-cargo lane costs and
  canal tolls (checked field by field on every run; SUMED's single cost
  carries the canal toll inside it and is priced per rung). Each rung is
  the old world with one change, in memory. The two ends reproduce the two
  committed fear records exactly, and the old rung the old bill.
- THE LADDER (implied fear): old 0.0994; gas rate alone 0.0662; gas toll
  alone 0.1035; oil rate alone 0.0983; grain rate, tolls both ways: no
  change; gas rate + gas toll 0.0745 = the whole. The singles sum to
  -0.0304 against -0.0249: the gas toll bites twice as hard on top of the
  gas rate (+0.0084) as alone (+0.0040), and the oil rate's -0.0012
  vanishes on the path.
- THE TWO SIDES, a tonne of the jump, from bill differences:
  | rung | costs if nothing happens | event gains over quiet | fear |
  |---|---|---|---|
  | old | 28.27 | 284.32 | 0.0994 |
  | gas rate | 17.25 (one month's rent) | 260.63 | 0.0662 |
  | gas toll | 29.76 | 287.73 | 0.1035 |
  | whole | 19.07 | 255.84 | 0.0745 |
- THE STAIRCASE (unpredicted, added after). Both worlds have two groups of
  tonnes. Group 1, up to 3.88 Mt: made in February, cost one month's rent;
  its fear ROSE (0.058 to 0.060 -> 0.055 to 0.068), which is M105's
  prediction, correct for those tonnes. Group 2, 3.88 to about 6.1 Mt:
  made in January (Australia), two months' rent less a freight saving; its
  fear FELL (0.098 to 0.110 -> 0.072 to 0.078). The target 4.803 sits in
  group 2 in both worlds. Old has a flat stretch from 0.060 to 0.098.
- SCORE: 2 to 7 held. 8 wrong by a hair (interaction 0.0055, allowance
  0.005). 10 WRONG: N / D from the duals equals the fear the hedge was
  solved at, on every rung, so it is an identity. 9 VOID by the committed
  rule. 11: six of eight toy figures; my hand arithmetic for case G's
  second step was wrong and the LP was right (recorded, corrected).
  Addendum A and B held.
- VERDICTS: A1 as written RULED OUT (the event's gain over quiet fell, it
  did not rise). A2 RULED OUT as the cause (the gas toll pushes the fear
  up). A3 RULED OUT. A4 RULED OUT (1.0973 Mt at zero fear on every rung).
  A5 (winter's marginal gas comes from further away, so a tonne made early
  saves freight, and that saving scales with the rate) is CONSISTENT with
  every row and NOT CONFIRMED: no world was built to satisfy it.
- Deferred: the world that would confirm A5 (flat gas seasons: the saving
  should vanish and the target's fear rise to about two rents over the
  gain). The human's call at this stop.
- Open bugs: none known.

- Verification: suite 405 passed, 0 failed, 5 skipped (410 tests, by `tools/run_suite.py`); `verify.py` PASS.

## 2027-01-02 — M107.5: the world built to test A5 (flat gas seasons)

**Why a decimal milestone.** M107 left one candidate standing (A5: winter's
last tonne of gas comes from further away, so a tonne made early saves
freight) and Phase 24's own rule says an explanation is a prediction until
a world built to satisfy it is solved. The human chose to test it.

**Shipped.** `tools/m107_5_flat.py`, `snapshots/fear_flat.json`, a direction
test, a `regenerate.py` entry. Predictions F1 to F4 committed first
(29ace94). Nothing in the dataset or the engine changed.

**The test world.** Today's dataset with gas demand seasons removed in
memory (annual figures untouched), on the `old` and `whole` freight rungs,
same event, same 4.803 Mt target.

| world | fear, old freight | fear, today's freight | change | saving a tonne, old | today |
|---|---|---|---|---|---|
| seasonal (M107) | 0.0994 | 0.0745 | -0.0249 | 6.24 | 15.44 |
| all gas seasons flat | 0.1051 | 0.0787 | -0.0264 | 6.24 | 14.41 |
| Asia flat only (unpredicted) | 0.1038 | 0.0745 | -0.0292 | 6.24 | 15.44 |
| Europe flat only (unpredicted) | 0.1464 | 0.0776 | -0.0689 | see below | 14.41 |

(Saving = months held x 17.255 rent, less the measured cost if nothing
happens. Every jump's tonnes are made in January.)

**Score: 1 of 4.** F1 held (both flat worlds feed themselves). F2 WRONG: the
fall did not disappear; by the committed rule A5 is wrong. F3 WRONG: the
saving still grows with freight (8.17 against 9.20). F4 WRONG: the saving is
6.24 and 14.41, not under 3.

**What it says.** The January tonnes' freight saving does not come from the
gas seasons. At old freight it is 6.2412 a tonne in the seasonal world, the
flat world and the Asia-flat world alike. Europe's season is worth 1.03 of
today's 15.44. The zero-fear stock is 1.097 Mt in every world.

**Not to be read.** The Europe-only old-freight row sits on a different
step of the staircase (event gain 82 a tonne against about 270 elsewhere,
cost if quiet 12.0), so its fear and its change are not comparable with the
other rows. Unpredicted, unexplained, recorded.

**Open.** Why a tonne made in January saves 6.2 a tonne of freight (14 to
15 at today's rates) when gas demand is the same every month. Candidates
nobody has tested: the four cycle tanks draining in January and rebuilding
in December; the event's own pre-build in other cargoes. Neither is
claimed.

**Verification.** `tools/run_suite.py`: 405 passed, 1 failed, 0 errors, 5
skipped (411 tests). The one failure was the speed test
(`test_real_world_solves_fast_enough_to_explore`) on a busy machine (the
suite took 576 s against the usual 180); run alone it passes. `verify.py`
PASS.

## 2027-01-02 — M107.6: why a January tonne saves freight

**Why a decimal milestone.** M107.5 ruled the seasons out and left the
saving unexplained. The human chose to chase it before M108.

**Shipped.** `tools/m107_6_january.py`, `snapshots/fear_january.json`, a
direction test, a `regenerate.py` entry, one sentence in the README (no
figures). `tools/m107_fear_why.py` gained `jump_between` (the old `jump`
split in two, same arithmetic) and one added key in `_side`. Predictions G1
to G5 committed first (3fb0384). Nothing in the dataset or engine changed.

**The test worlds** (in memory), each on old and today's freight, read as a
whole staircase on a fear grid of 0.002:

| world | first January step: who makes it | saving a tonne, old | today | fear reaching 4.803 Mt, old | today |
|---|---|---|---|---|---|
| control | Australia | 6.25 | 15.44 | 0.100 | 0.076 |
| four cycle gas tanks opened low | United States | 0.00 | -0.55 | 0.122 | 0.136 |
| no room in the crude tanks | Australia | 6.26 | 15.44 | 0.100 | 0.076 |

**Score: 5 of 5.** G1 control reproduces M107. G2 with no January drain no
step saves more than 1.03 (allowance 2.0): B1 held. G3 the crude pre-build
is not involved. G4 without the saving, dear freight raises the fear. G5
every world feeds itself.

**A scoring error, mine, corrected without a re-solve.** The first scoring
took "the January step" to be the largest one. On today's freight that is
a later step (United States tonnes, saving 9.91), so G1 and G3 printed as
failed. The committed wording names the step whose saving is 6.24 / 15.44,
which is the first January step. `score()` carries the note and
`--rescore` re-reads the saved record.

**What it says.** The four cycle gas tanks open the year holding 12.26 Mt
and drain it in January (M31's first-chance drain). January therefore buys
less gas than March, and Australia has room in January that it does not
have in March. A tonne made in January and released in March replaces a
tonne from further away. That is the saving, and it grows with the gas
freight rate, which is why the implied fear fell at M105. With the tanks
opened low the fear behaves as M105 predicted: it rises.

**Unpredicted, recorded.** The February tonnes come from the United States
(and Qatar on today's freight). Gas stock at zero fear is 1.097 Mt in
every world: south_korea's legal minimum. No shared ceiling is full in
January or February in the control; Westridge is when the crude tanks get
no room. Later January steps (United States, Qatar) save 9.91 down to
nothing. One control step at old freight (fear 0.154) costs 13.2 if quiet;
not explained.

**Open.** The implied fear now visibly depends on the four tanks' opening
levels and on their draining in January, which the real tanks do not do
(M32: reality holds 4.7 to 4.9 Mt through the winter). Whether that makes
the 7.5% too low is a question for the human, not tuned here.

**Verification.** `tools/run_suite.py`: 407 passed, 0 failed, 0 errors, 5
skipped (412 tests). `verify.py` PASS.

## 2027-01-02 — M108: why the split matters

**Shipped.** `tools/m108_split.py`, `snapshots/split_why.json`, a test
(`test_the_split_record_still_describes_this_world`), a line in
`tools/regenerate.py`. Nothing in the dataset or the engine changed.
Predictions were committed three times, each before its run: the rule
(651e39c), the predicted three-duration stock itself (516ae8c, before any
three-duration hedge was solved), and the follow-up (dad806c, before the
test world was solved).

**The instrument.** For each duration alone (the closure ends in month 5,
6 or 7) the gas stock at the end of February against the weight on the
event, grid 0.004 from 0.020 to 0.200, on today's world and on the
pre-M105 freight. Every one of the 44 steps on today's three staircases is
explained from whole-bill differences across it (M107's rule).

**The rule on trial, and it FAILED.** "Three durations hold level s when
the average of the three one-duration values covers (1 - p) / p." On
today's world the three staircases are identical up to 6.1 Mt, so the rule
says three durations hold what two futures do.

| fear | two futures | rule predicted | three durations solved |
|---|---|---|---|
| 0.9 x | 3.881 | 2.297 to 3.881 | 1.097 |
| 1.1 x | 6.110 | 6.109 | 2.871 |
| 1.3 x | 6.127 | 6.127 to 7.003 | 5.152 |

Pre-M105 freight: 3.881 / 3.881 / 5.035 solved against 3.881 / 3.881 /
6.05 to 6.11 predicted (two of three inside).

**Why it failed, CONFIRMED by a built world.** Each duration alone wants
the same gas plan (same tonnes, same tanks) but a different amount of
crude stored ahead: US reserve 76.8, 92.0 and 97.4 Mt. Feared together,
the crude stock is sized for the longer closures (92.0 to 97.4). In the
short future that is more crude than it needs; the crude leaves room in
the strait and gas sails instead: 7.60 Mt of gas crosses Hormuz in the
short future's shocked months when the three are feared together, 0.09
when it is feared alone. A stored tonne of gas is then worth little in
that future. With the two crude tanks given no room (`no_oil_prebuild`),
the gap is 0.000 Mt at all three fears. This is M26's rule (storage picks
the strait's mix; crude vacating the strait is what lets gas through)
acting across futures.

**Score.** First set: H1, H4, H5, H6, H8 held; H2, H3, H7 wrong (5 of 8).
Follow-up: H9, H10 held (2 of 2).

**Verdicts on the brief's candidates.**
- B1 (a staircase in the weight on each future): WRONG as a rule, in both
  forms. The exact form over-predicts (H3); "each alone at a third"
  under-predicts (1.097 at every fear, H5).
- B2 (the short duration needs no gas stock): WRONG as worded. Alone, the
  short closure wants the same gas (and under foresight 10.47 Mt against
  11.62 and 15.03). It is the odd one all the same, through crude: any mix
  containing it drops the gas (pairs 5+6 and 5+7 hold 1.21 Mt, 6+7 holds
  6.11; scratch diagnostic, at 1.1 x).
- B3 (M74's equality was the accident): the pre-M105 world shows the gap
  too (2.23 and 1.23 Mt at 1.1 x and 1.3 x), so the equality is not a
  property of that world. M74's own world cannot be loaded by today's
  loader and was not tested.

**A correction to the brief, not a change to it.** The brief says the
pre-M105 implied fear was 0.15. The pre-M105 scorecard says 0.0994.

**Unpredicted, recorded.** On the old freight the short closure alone
needs a weight of 0.168 to hold 4.803 Mt against 0.100 for the other two;
on today's freight all three need 0.076. In `no_oil_prebuild` the feared
futures leave 27 to 65 Mt unserved (no crude bridge), and nobody is short
with no fear. All six staircases are monotone.

**Open.** The README's dread paragraph and its "three durations" wording
are M109's job and were not touched. Not measured: why the old freight
makes the short closure's gas worth less on its own.

**Verification.** `tools/run_suite.py`: 407 passed, 1 failed, 0 errors, 5
skipped (413 tests, 709 s). The one failure is
`test_real_world_solves_fast_enough_to_explore` (3.4 to 5.2 s against a
3.0 s bar, six tries). Other programs on this machine were running their
own test suites throughout; no engine, app or dataset file differs from
904f3c9, where it passed. NOT re-run on a quiet machine yet: do that
before trusting the timing. `verify.py` PASS.

