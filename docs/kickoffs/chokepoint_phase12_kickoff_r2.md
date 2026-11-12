# Chokepoint — Claude Code Kickoff Prompt
### Phase 12: Data hardening round 3 — Europe's tanks, and the lanes that were never measured

> **Eight decisions, made when this phase was scoped (2026-09-06), all
> easy to change before the build starts.** The human chose this phase
> from a four-option hand — over duration surprise, nations as choosers,
> and Phase 10's own stated limits — with the words "just worry about
> the app, #1". No interview followed, so every structural call below
> was the builder's recommendation — and on **2026-09-06 the human
> confirmed all three that the review raised, plus the kit deviation**:
> (i) if the double count in decision 2 is CONFIRMED, the demand
> figures are re-curated in M57 rather than deferred, because no
> European obligation can be computed honestly on a basis a fifth too
> high; (ii) the leverage census stays as M56's opener, which is what
> makes round 3 systematic rather than ad hoc; (iii) Europe gets TWO
> store layers where the hunt lands both, matching the US and China;
> (iv) this phase has NO console milestone — the live browser drive is
> folded into the M57 and M58 checkpoints, the first phase since
> Phase 3 to end without one, because nothing here changes what the
> page can show. If a decision is still wrong, say so and this section
> gets edited — nothing below survives it unchanged.
>
> 1. **THE HEADLINE IS THE EUROPE RE-CURATION, and it is the M50.5
>    deferral arriving on schedule.** The M50 hunt parsed Council
>    Directive 2009/119 Article 3(1) verbatim — "90 days of average
>    daily net imports or 61 days of average daily inland consumption,
>    whichever of the two quantities is greater" — and the feasibility
>    screen found it INFEASIBLE at current curation for every European
>    node: measured this session, europe_nw needs 67.72 Mt against
>    12.13 of tankage, europe_med 47.57 against 8.08, the UK 9.47
>    against 2.26, turkey 9.02 against 1.66. The cause is CURATORIAL,
>    named at M24 and never closed: Europe carries only its strategic
>    layer (OECD Europe's 179 Mbbl, split by demand share) because that
>    is all `eia_tie_67504` published, while Eurostat reports the real
>    EU held **108.6 Mt of emergency stocks in May 2025** with 45.7 Mt
>    of commercial stock beside them. The dataset therefore asserts a
>    sourced statute its own tanks cannot obey, and the record has
>    said so since M50. This phase closes it.
> 2. **COMPLIANCE IS A SOURCED FACT, and it is the rule that resolves
>    the measure trap.** The Directive counts crude AND products in
>    crude-oil equivalent; this model's oil is CRUDE with a demand
>    basis of 0.7587; and the model's Europe is OECD Europe split
>    across nodes, not the EU-27 that Eurostat reports. Three measures
>    meet on one number, and the phase must not guess the mapping.
>    What IS known: the real EU is compliant — its reported 108.6 Mt
>    meets its reported obligation. So any mapping that carries
>    Eurostat's level into the model's crude commodity must reproduce
>    compliance per node (the loader-computed obligation must sit AT or
>    BELOW the re-curated opening), and a mapping under which a
>    compliant Europe reads as non-compliant is a WRONG MAPPING, never a
>    finding about Europe. Already visible before any fetch: the model's
>    own net-import basis puts europe_nw + europe_med's obligation at
>    115.3 Mt, ABOVE the 108.6 Mt the whole EU-27 holds — so at least
>    one of the three measures is out of line, and M56's reconciliation
>    table is the deliverable that says which. **And the review of this
>    spec found the likeliest culprit, unverified and named as such:**
>    europe_nw and europe_med consume 100% of STEO's OECD Europe figure
>    (60% + 40% of 13.43 Mb/d, 507.4 Mt on the crude basis) while
>    united_kingdom, turkey and norway are SEPARATE nodes consuming
>    another 105.8 Mt — and if EIA's OECD Europe aggregate includes
>    those three countries (recollection says it does; M56 verifies
>    against EIA's own definition, never memory), the model double
>    counts about a fifth of European crude demand, and the arithmetic
>    fits exactly: subtract the three and nw + med's net imports fall
>    to ~362 Mt, whose 90 days is ~89 Mt, comfortably UNDER Eurostat's
>    108.6. Verifying this is unconditional at M56(b), and **the human
>    answered the follow-up on 2026-09-06: if it is CONFIRMED, M57
>    re-curates the demand figures** — which moves baseline flows and
>    prices, not only stock, so M57 reports that move as its own
>    table and re-pins with reasoning in place. If EIA's definition
>    says the aggregate EXCLUDES the three, the double count does not
>    exist, the reconciliation must find its answer elsewhere, and
>    that too is a finding to write down. Candidate mappings are
>    measured, tabled and brought to the human (the M29 pattern); if
>    none reproduces compliance, the tanks are re-curated anyway and
>    the obligation is NOT carried, with the reason on the store's face
>    — the Phase 11 rule (never shrink a mandate until it fits) applied
>    from the other side.
> 3. **TWO LAYERS FOR EUROPE, as the US and China already have.** The
>    obligation's SUBJECT is emergency stock (government agencies plus
>    industry's obligated share), so that is the store it lands on:
>    `emergency`, replacing today's `strategic` label at the four
>    obligated nodes. Eurostat's 45.7 Mt of commercial stock beside it
>    becomes a `commercial` store where the hunt can split it per node,
>    exactly the two-layer shape M24 gave the US and China. Both keep
>    M24's rule — `capacity = opening` wherever no tank size is
>    published, floor at the opening — unless the hunt lands a European
>    tank capacity, which is the phase's second target (decision 5).
> 4. **THE DIRECTIVE'S GREATER-OF-TWO IS EVALUATED AT CURATION, NOT IN
>    THE ENGINE.** Phase 11's schema carries ONE basis per obligation
>    (`net_imports` or `consumption`), and that is enough: the winning
>    leg is computed from the dataset's own figures and carried as data
>    with its note, and a CURATION TEST pins that the carried leg is
>    still the greater under the dataset's figures, so a later demand
>    re-curation that flips a leg fires a test instead of silently
>    carrying the wrong law. Measured this session on the dataset's
>    figures: net imports win at europe_nw and europe_med, and the test
>    is non-vacuous there — it asserts net imports stay above 61/90 of
>    consumption, a condition that production growth or a demand
>    re-curation could flip. **The UK is NOT under the Directive**: it
>    left the EU (transition ended 2020-12-31), so its statutory rule
>    is a hunt item at M56 — the IEA 90-day rule (net imports of all
>    oil) is the fallback subject — and the draft's "consumption wins
>    at the UK" arithmetic (9.47 vs 5.38 on the two legs) is recorded
>    only as what the Directive WOULD say, not as the UK's law. Turkey
>    is an IEA member outside the EU, so its rule is likewise the IEA
>    one, subject-matched at M56 or not carried. Norway is a net
>    exporter: vacuous, no obligation, exactly as the IEA exempts it. No engine change:
>    `VALID_OPS` stays 8, `solve()` keeps its one argument, the loader's
>    two bases are untouched.
> 5. **A FROZEN STORE IS INERT, AND THAT IS THE PHASE'S PREDICTION,
>    STATED BEFORE THE DATA LANDS.** A store with `capacity = opening`
>    and its floor at the opening has exactly one feasible level in
>    every month, so making Europe's tanks four times bigger must move
>    NO baseline flow and raise the bill by EXACTLY the added stock
>    times the sourced $21.99/t-yr carry — roughly +7% by arithmetic,
>    measured at M57 as the milestone's own checkpoint. One honest
>    exception, known since M18 and seen at M24: new store columns
>    shift the tie-break's column layout, so an EXACT tie between two
>    equally cheap plans may re-break into the other plan at a freight
>    delta of zero — that is not a moved flow, and M57 reports any such
>    swap with its freight delta (which must be ~0) rather than calling
>    it drift. A flow that moves with a REAL freight delta means either
>    an obligation landed above its opening (at a `capacity = opening`
>    store that is not a forced build but an INFEASIBLE LP — lower
>    bound above upper bound, the M26 arithmetic — STOP, decision 2
>    was violated) or an overland cap bit (decision 6). The instruments that CAN move are the ones with
>    a European AUTHORISATION, and today only one exists: the 2026
>    backtest's "IEA-wide (DERIVED)" case, which splits the IEA's 400
>    Mbbl pro-rata by what each member store HOLDS — a split that
>    today starves Europe because Europe's stores are tiny. **This is
>    why the hunt also wants a European tank CAPACITY**: headroom is
>    what would let the model park a pre-build or a fear in Europe's
>    crude tanks, and without a sourced ceiling the stores stay frozen
>    and the phase says so rather than inventing one.
> 6. **THE LANES ARE THE SECOND HEADLINE, and they are load-bearing
>    TODAY, measured rather than argued.** Six pipeline capacities have
>    been `recollection` since M9.5, and the five overland lanes have
>    had NO capacity since M13 (fix-list item 9). In the undisturbed
>    baseline this session: `caspian__china__pipe` runs at 19.92 of its
>    19.92 recollection ceiling — SATURATED — with 34.16 Mt/yr of crude
>    overflowing onto its uncapped overland twin `caspian__china`;
>    `russia__europe_nw__pipe` runs at 72.86 of 74.69 (97.5%);
>    `russia__china` carries 27.81 Mt/yr of grain on rail with no
>    ceiling at all. Pipeline capacity decides how much crude escapes a
>    closed strait, so these recollections sit under exactly the
>    scenarios this project runs. The rule for a sourced figure that
>    lands BELOW today's baseline flow: it is a RE-BASELINE (the M6/M10
>    precedent — re-freeze the snapshot, re-pin with reasoning in
>    place), and a shortage appearing in the baseline means the
>    origin-destination data is wrong, not the ceiling — the M9.5 rule,
>    STOP and reconcile, never raise a figure until the shortage stops.
> 7. **THE LEVERAGE CENSUS COMES FIRST, so the hunt is aimed.** The
>    provenance census counts 83 `recollection` entries; the hunt
>    cannot chase all of them and should not chase the inert ones. M56
>    opens with a cheap instrument — perturb every recollection leaf
>    ±20%, re-solve, rank by what moved (bill, worst price, any
>    saturation) — and hunts in that order after the two headlines. A
>    figure that moves nothing at ±20% stays recollection with its rank
>    recorded, which is a finding: the next hardening round knows where
>    not to look.
> 8. **NO CONSOLE MILESTONE, NO ENGINE MILESTONE.** Everything in this
>    phase is data; the panels already reveal stores, mandates and lane
>    capacities from the view model, so the phase ends with the
>    re-run and a live drive, not a restyle. Deliberately NOT in scope:
>    new nodes (EU-27 vs OECD Europe coverage stays a stated measure
>    caveat, not a graph change); European LNG (M31's GIIGNL tanks
>    stand); the non-US half of the 2022 IEA collective action as a
>    backtest (considered and rejected — M25 showed a no-scarcity event
>    dumps a reserve at first chance for its rent, so a European
>    release into that event would test nothing M25 did not); and every
>    mechanism item on the deferred list, which survives intact to
>    Phase 13.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M56.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 12 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 11's state — M50
through M55 committed, the post-phase M23 reduction re-proof recorded,
the full suite green (326 passed, 5 skipped), `verify.py` PASS — and
lead with anything logged as an open bug. As of this writing there are
none; the standing awareness items are the kink degeneracy (inherent,
pinned, `verify_prices` the referee), the headless-capture floor
(~500px, an M45 tooling caveat), and the caveats Phase 11 carried out
(the planner is still ONE objective; the korea crude store conflates
two layers; two sources are search-summary tier — one of which,
`eurostat_oilstk_2025`, is this phase's headline figure and MUST be
fetched directly before it is used, as M50's own failed-hunts record
demands).

**The probe-first rule applies in its DATA form.** Phase 2 established
the shape of a hardening round: measure what is load-bearing, hunt,
reconcile against a sourced world total, re-baseline, re-run the
backtests. Nothing in this phase touches a formulation, so the danger
is not a wrong LP but a wrong MEASURE — this project has hit the
measure trap six times (crude vs total liquids, dry gas vs LNG, Suez
net tonnage, STEO's "and other liquids", underground vs terminal
storage, and now crude-equivalent emergency stock), and every one was
caught by writing down what a figure counts BEFORE using it. Decision
2 is that discipline made into a rule with a test.

## 1 — What we're building (and why)

Every phase since M24 has said, in writing, that Europe looks less
resilient in this model than it is: 0.5 months of crude cover at
europe_nw where the real EU holds several. M26's European bridging
result, M40's fear location and M50's INFEASIBLE verdict all inherit
that gap, and Phase 11 turned it from a caveat into a contradiction —
the dataset now carries the sourced European law and cannot obey it.
Meanwhile the lanes that decide how much crude ESCAPES a closed strait
have run on remembered numbers since M9.5, and one of them is already
saturated in the undisturbed baseline with the overflow riding a lane
that has no ceiling at all. This phase replaces both with sourced
figures, reconciles the European stock against Eurostat's world total
the way M9.5 reconciled LNG against EIA's, re-freezes the baseline,
and re-runs every instrument the project has built so that each
scorecard is a measurement of the hardened world. Success is specific:
the leverage census ranks the 83 recollections; Europe's tanks carry
sourced openings in two layers; the 2009/119 obligation is carried
wherever a mapping reproduces compliance and refused with its reason
wherever none does; the six pipelines and five overland lanes carry
sourced ceilings or a recorded failed hunt; the baseline still feeds
itself, nothing saturates, flows are unchanged where decision 5 says
they must be; and every direction test is re-armed against the world
it now describes. Priorities unchanged: correct LP > honest data >
structured products > map UI.

## 2 — Locked-in design decisions

- **The Europe stores.** At the four candidate nodes — europe_nw,
  europe_med, united_kingdom and turkey, whether or not an obligation
  finally lands at each — the crude store list becomes `[emergency,
  commercial]` where the hunt lands both layers and `[emergency]`
  where it lands one; norway keeps its single allocated store.
  `emergency` is the obligation's subject and gets it; `commercial`
  never does. The label change from `strategic` is safe by grep this
  session — no test, tool or view reads a European store by that
  label (only japan's and korea's are named), and the 2026 tool's
  IEA-wide split iterates every crude store a member node holds — but
  the M57 build re-runs that grep before committing. Openings
  are the sourced observed levels at the dataset's December 2025 basis
  where the series allows (Eurostat's monthly series does; state the
  month actually used and the gap to the basis, as M24 did for
  India's March figure). The EU-27 total is split across europe_nw and
  europe_med by the SAME demand-share derivation M24 used, stated on
  the store; the UK and turkey are hunted as their own national
  figures, falling back to the allocation with the tier on their face.
  `build_world.py` keeps `_oecd_europe_split()` for the fallback and
  gains the sourced path beside it — extend, never rebuild.
- **The mapping rule (decision 2), as a test.** Whatever mapping the
  human chooses at the M56 stop, `test_every_carried_obligation_is_met_
  by_its_opening` asserts per store that the loader-computed level is
  at or below the curated opening, in plain English: "europe_nw's
  emergency store opens at X but its law needs Y — either the mapping
  or the basis is wrong; see DATA_NOTES M56." This is the compliance
  fact encoded, and it is what stops a silent failure of either kind:
  at a store with headroom an obligation above the opening is a forced
  month-1 build that breaks stationarity; at a `capacity = opening`
  store it is an INFEASIBLE LP, because the floor would sit above the
  ceiling (M26's arithmetic, the reason its twin removes stores
  instead of zeroing them). It also covers japan and korea today
  (both compute below their openings, M53), so it is a generalisation
  of an existing fact rather than a new assumption.
- **The winning-leg rule (decision 4), as a test.**
  `test_the_carried_leg_is_the_greater` recomputes both legs of
  2009/119 from the dataset's own consumption and production for every
  store whose obligation note names the Directive, and asserts the
  carried basis is the greater. The UK's consumption leg is the case
  that makes this test non-vacuous.
- **The lane rule (decision 6).** A sourced pipeline or overland
  capacity replaces the recollection figure in `build_world.py` with
  its provenance; the five overland lanes gain `capacity` where the
  hunt lands one and keep `None` with a recorded failed hunt where it
  does not — an unsourced ceiling is worse than none, because it would
  reroute the baseline on a guess. `OVERLAND_LANES` in the invariants
  (what each lane may CARRY) is untouched; the existing capacity test
  already covers any edge that has one. If a sourced ceiling lands
  below today's flow, M57 reports the reroute as a table (what moved,
  where to, at what freight) before re-freezing the snapshot.
- **The leverage census is a data product.**
  `tools/m56_leverage.py` writes `snapshots/leverage_census.json`:
  for every `{"value": v, "src": "recollection"}` leaf in
  `data/world.json`, the baseline solved at v × 0.8 and v × 1.2, with
  the bill delta, the worst determinate price delta, and any
  chokepoint or edge that saturated — ranked by the largest absolute
  bill move. Not every leaf CAN be perturbed alone: a tranche share
  must still sum to 1 with its siblings, tranche values must stay
  descending, a profile's mean must stay exactly 1, and the loader
  REJECTS the mutant world in plain English when they do not. The
  walker catches that rejection and records the leaf as
  `unperturbable` with the loader's own message — a row in the census,
  never a crash and never a silent skip — so the checkpoint below can
  actually be met. Runtime bound: 83 leaves × 2 canonical solves ×
  ~0.6–1 s ≈ 2–3 minutes; if the generic walker turns out to need
  more than a day of engineering, it becomes M56.5 and the hunt
  proceeds on the two headlines. The census is re-run at M58 on the hardened world, and
  the two rankings are compared: a figure that was load-bearing and is
  now sourced should have LEFT the list.
- **THE BASELINE INVARIANTS ARE NOT NEGOTIABLE.** After the data
  lands: no month short, no chokepoint saturating undisturbed, the
  periodic baseline stationary in the M24/M31 sense, LNG still
  reconciled to `eia_lng_2025` within 0.5%. If sourced data breaks any
  of them, STOP and report which figure and which measure — the remedy
  is reconciliation, never a number softened until the test passes.
- **The carrying charge will move, and the prediction is exact.**
  Today's bill is 34,199.98 of which 21,009.20 is carry. Decision 5
  predicts the M57 bill equals today's bill plus (added frozen stock ×
  its carry) to solver precision, and M57 measures it. Any residual is
  a moved flow and must be explained by an overland cap or reported
  as a STOP.
- **Snapshots and pins move WITH REASONING IN PLACE** — the M31/M53
  pattern. `snapshots/current.json` is re-frozen; every app pin and
  direction-test band that moves gets its old value, its new value
  and the sentence that explains the move at the pin. A band widened
  to silence a tripwire is forbidden; a pin moved by a data milestone
  with the move explained is the job.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) — no formulation change, so solve time should not
move and the 3.0 s bar is untouched; Flask on dedicated port 5087,
server-rendered SVG, fully offline; pytest for invariants; no new
dependencies. `tools/build_world.py` gains the sourced Europe path and
the lane capacities; `pypdf` stays a build-time tool for reading source
documents. Fetches happen at build time in the builder's session, never
at runtime — the app stays offline.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine, with
a `BUILDLOG.md` entry appended and a commit made.

- **M56 — Sourcing pass 6: the census, then the hunt.** (a) THE
  LEVERAGE CENSUS first, `tools/m56_leverage.py` →
  `snapshots/leverage_census.json`, and its top ten printed in the
  memo — the six pipelines and the five overland lanes' flows are
  expected near the top; if they are not, say so, because it changes
  where the hunt goes. (b) EUROPE'S TANKS: fetch Eurostat's emergency
  oil stocks DIRECTLY (the `nrg_stk_oilm`-family series and the
  Statistics Explained page M50 only saw through a search summary),
  the Directive's Annex that defines crude-oil equivalent (READ, never
  recalled — the products factor is exactly the kind of number this
  project keeps almost remembering), **EIA's own definition of the
  OECD Europe aggregate — does it include the United Kingdom, Türkiye
  and Norway? — because if it does, europe_nw + europe_med's 13.43
  Mb/d already contains the three nodes the model counts again
  (decision 2), and every European obligation is computed on a basis
  a fifth too high until that is settled**, the UK's and Turkey's
  statutory stockholding rules and national stock figures (the UK is
  outside the Directive — decision 4), and any published European
  crude TANK CAPACITY
  (industry-association totals are the likeliest genre; a failed hunt
  is recorded, not worked around). (c) THE RECONCILIATION TABLE, the
  milestone's real deliverable: per European node, the obligation
  computed on the model's basis versus the observed level carried in
  under each candidate mapping — (i) crude-equivalent 1:1, the
  Directive's own unit; (ii) scaled by the 0.7587 basis, stock treated
  as demand was; (iii) any coverage correction for OECD Europe vs
  EU-27 the fetched series supports — with a COMPLIANT / NON-COMPLIANT
  cell for each, and the sentence that says which measure is out of
  line where the model's 115.3 exceeds Eurostat's 108.6. (d) THE
  LANES: the six pipelines (ESPO, Kazakhstan–China, BTC, the
  cross-border Canada–US aggregate, the residual Druzhba/Baltic line,
  Druzhba's Ukrainian branch) and the five overland corridors, each
  with a sourced throughput or a recorded failed hunt. (e) THE SCREEN:
  `tools/m50_screen.py` re-run against the staged openings and
  capacities so every European row's verdict changes from INFEASIBLE
  to FEASIBLE or to "refused, and why". All of it staged in
  `data/m56_staging/`, wired into NOTHING, every figure carrying the
  document actually consulted or the word recollection.
  ✅ *Checkpoint: staging files, the census, the reconciliation table
  and a findings memo in `DATA_NOTES.md`; failed hunts recorded so
  they are not repeated. **The stop clause, narrowed by the human's
  2026-09-06 answers**: the layer shape is settled (two stores where
  the hunt lands both), so the phase STOPS here for ONE choice — the
  MAPPING, off the table in (c) — because it moves the baseline by
  tens of Mt and is not the builder's to make. The stop also REPORTS,
  without asking: whether the double count is confirmed (and so
  whether M57 re-curates demand), and which lanes the hunt failed.*
- **M57 — The data: Europe's tanks and the lanes enter the world.**
  The M56 haul into `data/world.json` via `tools/build_world.py`: the
  two-layer Europe stores at sourced openings; the 2009/119
  obligations on the `emergency` stores where the chosen mapping
  reproduces compliance, refused with their reason where it does not;
  the sourced pipeline capacities; the overland capacities that
  landed. Then the invariant sweep, which is the milestone's real
  work: the baseline still feeds itself, nothing saturates, stationary,
  LNG still reconciled; the two new curation tests (compliance,
  winning leg) and `test_the_dataset_carries_exactly_the_sourced_
  obligations` re-pinned to the new set with the M56 memo as its
  warrant; the frozen-store prediction MEASURED (flows identical to
  `snapshots/current.json` wherever no lane cap moved them, up to
  exact-tie re-breaks reported with their ~0 freight delta — decision
  5; bill = old bill + added stock × carry); any reroute from a lane cap
  tabled; `snapshots/current.json` re-frozen; `python -m engine
  sources` re-run and the recollection count's fall recorded; app pins
  re-pinned with reasoning in place.
  ✅ *Checkpoint: full suite green including the baseline invariants;
  the before/after table in `DATA_NOTES.md` (stores, lanes, bill,
  carrying charge, census); the M50 table's European rows re-verdicted;
  the store panel driven live at europe_nw showing months of cover
  that are no longer 0.5.*
- **M58 — The re-run: what the data moved.**
  `tools/m58_rerun.py` + `snapshots/hardening_scorecard.json`. (a)
  EVERY INSTRUMENT regenerated whose direction test demands stored ==
  live — 2022 (`spr_2022.py`), 2026 (`hormuz_2026.py`), seasons
  (`m32_seasons.py`), foresight (`m36_foresight.py`), fear
  (`m40_fear.py`), national (`m54_national.py`), the severity sweeps
  — and ONE re-run of the rolling extraction (`m48_rolling.py`, the
  Phase 10 record M53 deliberately left alone; ~28 s a rolled year, so
  budget minutes, not seconds). (b) THE HEADLINE TABLE: for each
  instrument, its quotable figure before and after, with the sentence
  that explains any move — and the explicit expectation that most rows
  move NOT AT ALL, because frozen stores are inert and the LNG
  instruments never touched a crude tank; a row that moves when it
  should not is a finding to chase, not a band to widen. (c) THE ONE
  ROW THAT SHOULD MOVE: the 2026 "IEA-wide (DERIVED)" case, whose
  pro-rata split now weights Europe by real stock. Report Europe's
  share of the authorisation, what it bridged, and whether M26's
  finding holds — only stock held BEHIND the constraint frees capacity
  inside it, so Atlantic-basin stock should help Europe's own gap and
  buy no berth through Hormuz. If the split can now be sourced rather
  than derived, promote the case from sensitivity to reported and say
  so; if not, it stays DERIVED on its face. (d) THE LEVERAGE CENSUS
  re-run on the hardened world, the two rankings compared, and the
  next round's hunt list written from what is STILL load-bearing and
  unsourced. (e) Direction tests re-armed against the new scorecards.
  ✅ *Checkpoint: scorecard committed; every direction test green
  against the hardened world; the headline table quotable row by row;
  `verify.py --restart` PASS; driven live — the europe_nw store panel,
  the 2026 scenario loaded, the mandate line on an obligated European
  store where one landed; zero console errors.*

**STOP at the end of this phase and wait for my confirmation before
Phase 13.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M56 findings memo (the
  census ranking, what was found, what was not, every failed hunt),
  the reconciliation table with its compliance cells, the M57
  before/after with the carrying charge's exact move and any lane
  reroute, and the M58 headline table — plus, in the M8 treatment,
  what the re-curated Europe does NOT represent: a nation choosing
  (still one objective), tickets and CSO ownership structures, product
  stocks as anything but crude-equivalent, and any claim that a
  modelled European level is a forecast.
- **The leverage census is a DATA PRODUCT with a stable shape**
  (`snapshots/leverage_census.json`: one record per recollection leaf
  — path, value, source note, the two perturbed bills, worst price
  move, saturations — ranked), regenerable by one command and diffed
  across rounds; the next hardening phase reads it before it reads
  anything else.
- **The reconciliation table is stored, not only printed** — in the
  staging JSON beside the figures it reconciles, so the M57 curation
  can cite the exact cell the human chose.
- **New invariants to encode**: every carried obligation met by its
  opening (the compliance rule); the carried 2009/119 leg is the
  greater; the sourced obligation set re-pinned; a frozen store is
  inert (toy: adding a `capacity == opening` floor store to a world
  changes no flow and raises the bill by exactly its carry); overland
  and pipeline capacities respected (existing test, now non-vacuous on
  more lanes); the baseline invariants surviving the data; the LNG
  world-total reconciliation; `VALID_OPS` still 8; `solve()`'s
  one-argument signature. A tripwire firing is a STOP-and-report,
  never a band to widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 13**: duration surprise and discovery lags (the mechanism
  item M26 made most urgent — window length is what a bridging claim
  is most sensitive to), nations as choosers (per-nation objectives,
  or the one-LP "hold your own fear at home" constraint), rolling
  PAST the contemplated event and dreading two things at once, risk
  aversion, floating storage, the per-buyer stop-prices, and whatever
  the M58 census leaves on the recollection tier.
