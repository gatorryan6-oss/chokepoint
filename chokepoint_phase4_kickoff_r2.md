# Chokepoint — Claude Code Kickoff Prompt
### Phase 4: Rationing by willingness to pay — why 6 Mt kept sailing

> **Four decisions, made when this phase was scoped and reviewed
> (2026-08-25), all easy to change before the build starts.** They were the
> recommended options and the human confirmed each one; if any is wrong, say
> so and this section gets edited — nothing below survives it unchanged.
>
> 1. **The mechanism is TRANCHED DEMAND.** Each (node, commodity) demand may
>    split into 2–3 tranches with different per-tonne values — a small captive
>    core that pays almost anything beside a larger price-sensitive remainder
>    — so the LP can serve some of a nation's demand through a war-risk
>    premium while dropping the rest. Not per-commodity flat penalties (which
>    keep the rationing all-or-nothing) and not many-step demand curves
>    (more realism than the data can honestly support).
> 2. **Success is scored against TWO events**: the 2026 contested-Hormuz
>    overshoot (reality kept ~6 Mt/yr of LNG sailing at −93.2%; the model
>    goes to −100.0%) and the 2022 European gas crisis (Europe outbid
>    price-sensitive Asia for cargoes — a pure rationing-by-price event with
>    no chokepoint involved). Two independent events scoring one mechanism.
> 3. **Coverage is EVIDENCE-LED, asymmetric by design.** Tranche where
>    sources support tranches: richly for LNG (captive power-sector buyers
>    are well documented), coarser for crude, possibly not at all for grain —
>    staple-food demand really is near-absolutely inelastic, so the current
>    cliff may already be the honest model, and the argument gets recorded
>    either way.
> 4. **Both scorecards get a SENSITIVITY check** (added at the r2 review):
>    each tranche value perturbed ±20% one at a time, both backtests
>    re-solved, and which conclusions flip recorded as a stored data
>    product — the M14 knife-edge lesson (grain's flip sat 10% from not
>    happening) made standing practice. A conclusion that dies inside its
>    own values' uncertainty band gets labelled, never quoted bare.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine and
loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it; build
in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions; commit
at every milestone; patch gaps with decimal milestones (M17.5), never
regenerate this document mid-build. Project state lives in `BUILDLOG.md`, not
chat history.

**This is a Phase 4 spec for an existing repo. Before doing anything: read
`BUILDLOG.md` end to end, confirm Phase 3 (M11–M15) is committed, lead with
any open bugs logged there (none were open at Phase 3 sign-off — but the log
is the truth, not this sentence), and read the M14 section of
`DATA_NOTES.md` — the overshoot documented there is the measurement this
whole phase exists to answer.** The project `CLAUDE.md` and
`tests/test_invariants.py` carry the architecture invariants; they all still
apply, except the ONE this phase deliberately amends: **"demand is
inelastic; shortage is explicit at `SHORTAGE_PENALTY`" becomes "demand
volume is fixed; shortage is explicit, and its price is structured DATA — a
step curve of tranche values, with the uniform penalty as the default for
any demand the evidence leaves untranched."** Total demand never responds to
price; whether the *last tranche of it is worth serving* becomes a priced
question, which is the feature. Amend the project `CLAUDE.md` and the
affected invariant tests deliberately and log the amendment — never let a
test failure be the first notice.

## 1 — What we're building (and why)

M14 ended Phase 3 with a verdict and a question. The verdict: war-risk
insurance alone is MORE than sufficient to explain the 2026 Gulf LNG
collapse — the model's LNG stops sailing at a tenth of the premium reality
charged. The question the model cannot answer: **why did 6 Mt/yr keep
sailing?** Reality's answer is that some buyers paid and most did not —
Japanese and Korean power plants with no substitute bought through a $104/t
premium while price-sensitive buyers stepped back. The model cannot say
this because every unmet tonne costs the same uniform penalty, so a linear
programme rations bang-bang: any premium asymmetry bigger than the freight
differences flips a whole commodity from all-flowing to zero. M14 measured
exactly that (the LNG flip is two hundredths of a severity point wide) and
called the overshoot structural, not a tuning problem. Phase 4 is the
structural fix: give demand a value structure, so "some paid, most did not"
is something the LP can *choose*. The priority order stands: a correct LP
formulation > honest, sourced data > structured data products > the map UI.
The framing to preserve: the economics is not bolted on — **a post-solve
rule allocating who gets served would make every price on screen a fiction;
tranche values in the objective keep the prices being the solver's own
duals, and make them MORE meaningful, because a cut-off node's price lands
on the value of its marginal unserved buyer instead of on an arbitrary
constant.**

Why this can work, from numbers already in hand: the 2Q26 LNG premium is a
sourced **$104.17/t** (M12). A tonne of LNG at ordinary Asian spot prices is
worth several hundred dollars, and 2022 demonstrated that captive buyers
will pay several THOUSAND per tonne when the alternative is blackouts —
while a buyer who can switch to coal stops far lower. If those magnitudes
survive sourcing, the value gap BETWEEN tranches is an order of magnitude
larger than the premium, which is itself an order larger than the freight
differences that used to decide everything — so partial rationing can
emerge the way LNG-first emerged at M14. **Every figure in this paragraph
except the $104.17 is unverified recollection — sourcing or refuting them
is exactly M16's job; nothing may enter the dataset on their strength.**

## 2 — Locked-in design decisions

- **Tranches live in the dataset, and the LP prices them — never a
  post-solve rationing rule.** A demand entry may carry `tranches`: a list
  of {share of the node's demand, value per tonne, label, provenance}. In
  the LP each tranche gets its own shortage column, bounded by the tranche's
  volume, costed at the tranche's value. Prices remain the solver's duals.
  No new scenario ops: `VALID_OPS` stays at seven — the phase changes what
  demand IS, not what scenarios can do.
- **A tranche value is willingness to pay, and it is DATA — sourced or
  derived with provenance, never tuned to a backtest.** And because BOTH
  backtests are scored, the anchors must be independent of BOTH events:
  substitute-fuel switching arithmetic (gas-to-coal and gas-to-oil parity),
  structural facts (the power-sector share of a country's LNG use, contract
  structures, documented fuel-switching capability), pre-2021 price
  history. **2022 and 2026 observations enter the scorecards and nothing
  else** — sourcing a tranche value FROM an event and then scoring against
  that event would make the backtest a mirror. Calibrating a value to move
  a score is the move M8 forbade at chokepoints, M9 at shortages, and
  Phase 3 at the premium; it does not stop being forbidden here.
- **Absent tranches ≡ one tranche at `SHORTAGE_PENALTY`, bit-exact,
  test-pinned.** The engine change lands with zero data change: the
  snapshot must show dataset unchanged, solution ZERO differences (the M12
  pattern). `SHORTAGE_PENALTY` survives as the default value of untranched
  demand rather than the universal price of failure. Before the mechanism
  lands, hunt every consumer of `SHORTAGE_PENALTY` and every test or tool
  that assumes "price at a cut-off node ≈ the penalty" — the M3.5 price
  identity, the invariants suite, `mapview.py`, the explainer strings — and
  amend each deliberately.
- **The price identity must be RE-DERIVED by probe, never assumed.** M3.5
  established price = IN-row dual + shortage-bound dual, because demand
  appears in the LP twice. With tranches, demand's second appearance
  becomes SEVERAL bounds, each with its own dual, and which of them sum
  into the marginal price must be probed against the installed scipy 1.18.1
  on a toy world BEFORE the design is committed (the M0 hard rule, third
  time). `shock.verify_prices()` is the referee, as always.
- **Every tranche boundary is new kink territory, and a kink is reported,
  never smoothed.** A tranche exactly exhausted is the M2/M3 kink
  degeneracy with new clothes: one more tonne costs the next tranche's
  value, one fewer saves the freight, and the dual is a range. The project
  has been watching this case since M2 and has never seen it on the real
  dataset; tranches multiply its openings. Expect `verify_prices` findings,
  pin any that appear in a toy-world test, and extend the `determinate`
  machinery if needed — printing an indeterminate dual as a price remains
  the plausible-but-wrong number this project keeps refusing to produce.
- **The revealed-preference floor: every tranche value must exceed that
  node's baseline delivered price, enforced as a test.** The demand figures
  are observed consumption — those buyers pay today's delivered price, so a
  willingness-to-pay below it would be the dataset contradicting itself,
  and the LP would manufacture voluntary shortage in the UNDISTURBED world.
  `test_no_shortage_in_the_baseline` already guards the symptom; this
  check names the cause. If it fires, the tranche data is wrong — reconcile
  it, never nudge a value until the test goes quiet (the M9.5 rule).
- **Aggregated shapes survive; detail is added, never substituted.**
  `solution.shortages` keeps its locked M0 shape {node, commodity, volume}
  as the sum over tranches, so every existing consumer — tests, `diff`,
  `mapview.py`, the console — keeps working unmodified. Per-tranche records
  arrive as a NEW `solution.shortage_detail` (and the Diff gains a matching
  detail view). A test pins aggregate = sum of detail.
- **`scale_demand` scales tranche volumes proportionally; values are
  untouched.** A bigger appetite, the same willingness to pay. If the 2022
  scenario turns out to need something richer — demand injected INTO a
  named tranche — that is a decision to bring to the human with options
  laid out, not a quiet extension.
- **The M3.5 canonical tie-break must cover the new columns.** Tranche
  shortage columns need a canonical order like every other column, under
  the same SQUARED index weights — and the squares are load-bearing (the
  M3.5 lesson); do not "simplify" them while extending.
- **Both backtest scenario files are frozen instruments.**
  `hormuz_2026_contested.json` is untouched — re-running it on the tranched
  world IS the overshoot measurement, and the M14 numbers in `DATA_NOTES.md`
  are the before. The 2022 event gets a NEW file built from sourced
  observables. The existing direction tripwires
  (`test_the_2026_backtest_direction_holds`,
  `test_the_contested_backtest_cuts_lng_deeper_than_crude`, and M14's
  composition-not-total check) were written floor-free ON PURPOSE for this
  moment and are EXPECTED to keep passing untouched. But go in with eyes
  open about one interaction: under the throttle-ONLY backtest, a captive
  tranche valued far above the uniform penalty can now outbid crude for
  slots at the binding ceiling, which could shift the M10 allocation that
  first matched reality. **If any existing tripwire fires once the
  tranche data lands, that is a STOP-and-report moment** — the human
  decides whether the test or the data is right (standing rule 3); never
  widen a band or tune a value to quiet a tripwire.
- **The 2022 scenario says what it stylizes, in its own notes.** The model
  carries no pipeline gas (M13 settled that), so Europe's 2022 pipeline
  shortfall arrives as `scale_demand` on European LNG — the standard
  representation, stated out loud. And the baseline is the 2025 world, so
  this is a 2022-SHAPED shock applied to 2025, exactly as the Hormuz file
  is a 2026-shaped one; the scorecard tests direction and rough shares,
  never year-exact tonnages.
- **Failure is a finding, twice.** If honestly-anchored tranches fail to
  keep any LNG sailing through contested Hormuz at severity 1.0, or fail to
  reproduce 2022's allocation direction (price-sensitive Asia drops first,
  captive cores hold), **stop and report with the measured residual** —
  never nudge a value. A mechanism that cannot fail is not a test.
- **The feature reaches the console; nothing gets restyled.** Shortage gets
  a face — which tranches went unserved, by name — in the node panel and
  the impact report, computed in `mapview.py` where tests read it (the M4
  rule). The deferred visual redesign stays deferred.
- **`apply()` stays pure, scenarios stay files, the engine never imports
  Flask, `solve()` takes no time argument** — all Phase 1–3 invariants hold
  except the one §0 amends.

## 3 — Tech stack

No new runtime stack. The phase is `engine/solver.py`, `engine/world.py`'s
loader, `tools/build_world.py`, `data/world.json`, `DATA_NOTES.md`, two
scenario files, the console, and tests.

- **Python + the existing `.venv`** (scipy 1.18.1, numpy 2.5.2, flask 3.1.3,
  pytest 9.1.1) — unchanged.
- **Web retrieval for the sourcing pass happens in-session**, the M1/M6/M11
  precedent: retrieve, cite, list in `DATA_NOTES.md`; nothing uncited,
  nothing unretrieved cited. PDFs via the WebFetch + pypdf pattern that got
  the Howden report at M11.
- **`tools/snapshot.py` generates every before/after diff**;
  `snapshots/current.json` is re-frozen at the end of each milestone that
  changes data or flows. Milestones that regenerate `world.json` need
  `python verify.py --restart` — the stale-refusal is the check working.

## 4 — Milestones

Numbering continues from Phase 3. Build in order. Each milestone ends at a
runnable checkpoint, and a milestone is only done when `python verify.py`
and `python -m pytest tests/test_invariants.py -q` pass on my machine.
Append to `BUILDLOG.md` at the end of every milestone (shipped / deferred /
open bugs / decisions).

- **M16 — Sourcing pass 4: what a tonne is worth.** One consolidated
  retrieval session, the M6/M11 pattern. Hunt, in priority order: **(a)**
  the LNG captive core — power-sector share of LNG consumption for the
  model's big Asian buyers (japan, south_korea; china and india as found)
  and documented fuel-switching capability or its absence; **(b)** the
  price-sensitive backstop — gas-to-coal and gas-to-oil switching parity
  levels, which is what a switchable buyer stops paying. These are quoted
  in $/MMBtu, and converting to $/t needs the Bcf→Btu heat-content
  constant as well as the sourced 48.7 Bcf/Mt — that constant is its own
  number and needs its own source (the M9 dry-gas-vs-LNG units trap,
  third appearance); **(c)** crude demand-side evidence —
  short-run crude demand elasticity estimates from the literature,
  strategic-reserve release behaviour, anything that supports (or refuses
  to support) a coarse crude tranche structure; **(d)** grain — staple-food
  demand response in the 2007-08 and 2010-11 price spikes; the expected
  honest outcome is that grain KEEPS its cliff, argument recorded; **(e)**
  the 2022 scorecard — Europe's LNG import surge (2021 → 2022), the
  pipeline shortfall that drove it (this sets the scenario's
  `scale_demand` factor), which Asian buyers dropped out (in-model these
  map onto india and southeast_asia; say so), and which captive buyers
  held. **Restate the circularity rule in the memo itself: (e) is
  scorecard, never anchor; anchors must be independent of both 2022 and
  2026.** Findings memo appended to `DATA_NOTES.md` accounting for (a)–(e)
  by name — source id, or "not found → falls back to X". A hunt coming up
  empty is a fine outcome; the fallback is a `derived` or `recollection`
  figure that says so on its face, and an untranched commodity is a fine
  outcome too. **No data changes yet.**
  ✅ *Checkpoint: the memo accounts for all five targets by name; every new
  sources-table entry names a document actually retrieved and read this
  session; the suite is untouched.*

- **M17 — The mechanism in the engine: shortage with a value structure.**
  Begin with the probe (hard rule): on a hand-built toy world against the
  installed scipy 1.18.1, put two shortage columns with different costs and
  bounds on one node and read back what the duals look like when a tranche
  is slack, exhausted, and exactly-at-the-boundary — this re-derives the
  M3.5 price identity for the tranched case BEFORE any design is committed,
  and finds the new kink shape on purpose rather than in production. The
  probe must also settle what `verify_prices` MEANS under tranches: "add
  one tonne of demand and re-solve" now has to say which tranche the
  extra tonne belongs to, and the perturbation must match whatever
  identity the probe derives — the referee has to be re-derived before it
  referees anything. Then:
  the `tranches` schema on demand entries (share, value, label,
  provenance); loader validation (shares sum to 1, values positive,
  canonical descending order); tranche columns in the solver's
  column layout (`_index` in `engine/solver.py`) with the M3.5
  squared-weight tie-break extended over them; `scale_demand` scaling
  volumes proportionally; `solution.shortages` unchanged as the aggregate
  with `solution.shortage_detail` new beside it; the CLI report and
  `Diff` carrying the detail. Absent tranches ≡ one tranche at
  `SHORTAGE_PENALTY`, bit-exact — armed as a test, and proven by the
  snapshot: dataset unchanged, solution ZERO differences. A toy world pins
  the headline mechanism both ways round: one binding strait, one buyer
  with a high-value core and a cheap remainder, one uniform buyer; a
  premium prices out the remainder while the core keeps sailing — "some
  paid, most did not" in miniature. `verify_prices` runs clean on the toy
  worlds or its findings are pinned as tests.
  ✅ *Checkpoint: the toy test demonstrates partial rationing; the probe's
  price-identity findings are written into the project `CLAUDE.md` the way
  M0's and M3.5's were; baseline solution byte-identical; full suite
  passes.*

- **M18 — The demand side, curated.** Write the tranches the M16 evidence
  supports into `tools/build_world.py` with provenance, evidence-led and
  asymmetric: LNG richest (captive power cores for the big Asian buyers, a
  switchable remainder; Europe's split as the evidence allows), crude
  coarser, grain as argued — possibly untouched. Regenerate `world.json`;
  the census grows and `python -m engine sources` counts every tranche
  value. Arm the revealed-preference floor test. **The baseline must not
  move where it matters**: still shortage-free, still nothing saturating,
  total cost unchanged — shortage columns are idle in a fed world, their
  costs unexercised, and the revealed-preference floor is what guarantees
  it. Flows are EXPECTED unchanged too, but are NOT demanded byte-exact,
  for a reason worth knowing in advance: the new tranche columns shift
  the solver's column layout, and the M3.5 canonical tie-break weighs
  columns by their index — so an exact tie can legitimately re-break into
  a different equally-cheap plan. Any flow that moves must be shown to be
  exactly that: a tie, `freight_delta` ≈ 0, listed in `DATA_NOTES.md`. A
  flow change with a REAL freight delta means a tranche value or the
  floor is wrong — STOP and reconcile, never tune. Then re-run all
  shipped scenarios and
  document the re-scoring in `DATA_NOTES.md`: cut-off nodes' prices now
  land on tranche values instead of the uniform penalty, bills change
  wherever shortage was binding, and every changed number gets a sentence.
  `verify_prices` across the baseline and every shipped scenario — the
  kink watch, at full strength for the first time. **And one suite
  collision to handle deliberately, not follow blindly: the M14 sweep's
  two live-agreement tests will fire here, by design.**
  `test_the_stored_sweep_still_agrees_with_a_live_solve` and
  `test_the_sweep_at_severity_zero_is_the_throttle_only_backtest`
  re-solve against the CURRENT world and compare to
  `snapshots/severity_sweep.json` — and the tranched world can no longer
  reproduce the bang-bang file. Their error message says "regenerate the
  sweep"; **doing that would destroy the phase's before-record while M19
  still needs it.** Instead, retire both tests deliberately: v1 becomes a
  frozen historical document of the uniform-penalty engine, kept under a
  schema-only check, with the retirement logged in `BUILDLOG.md` — the
  non-agreement IS the phase's result. M19 arms their equivalents on
  sweep v2.
  ✅ *Checkpoint: snapshot shows dataset changed, baseline cost identical
  and shortage-free, any flow movement shown to be pure ties; the
  re-scored scenario table is in `DATA_NOTES.md`;
  `verify_prices` clean or its findings logged and pinned;
  `verify.py --restart` passes; full suite passes.*

- **M19 — The overshoot, re-scored.** Re-run `hormuz_2026_contested.json`
  — the file untouched — on the tranched world. The question on trial:
  does a captive core keep sailing through a $104/t premium? Score against
  the M14 table: LNG through Hormuz (was −100.0%, observed −93.2%), the
  crude rows as regression guard (they must not be wrecked), M14's
  composition-not-total identity re-checked under tranches. Write the M19
  section of `DATA_NOTES.md` as a FOUR-column table: throttle-only (M10),
  contested-uniform (M14), contested-tranched (new), observed. **Then the
  severity sweep, v2:** re-run `tools/severity_sweep.py` on the tranched
  world into a NEW file beside M14's (which stays frozen as the record of
  the bang-bang model) — tranches should turn the single cliff into steps
  that peel one at a time, each tranche's flip premium bisected like M14
  did, and the two files side by side ARE the measurement of what tranches
  bought. The two live-agreement tests retired at M18 return here pointed
  at v2 — rows re-solved against the current world, and v2's severity-0
  row reproducing `hormuz_2026.json` on the tranched world — so a stale
  file cannot pass as measurement. If the mechanism succeeds, encode it: under the
  contested backtest, LNG through Hormuz falls deep but NOT to zero, rough
  band, observed figures as documentation — beside the untouched M10/M14
  tripwires. **If honestly-anchored tranches leave the overshoot at
  −100.0%, that is the milestone's finding, not its failure — report the
  measured residual and stop for discussion before encoding anything.**
  Run `verify_prices` on the contested tranched world. **Then the
  sensitivity check (scoping decision 4):** perturb each tranche value
  ±20% one at a time, re-solve the contested backtest per perturbation
  (~a few dozen solves, seconds), and record which of the milestone's
  conclusions flip — stored as a queryable JSON beside the sweeps, with
  the table drawn from it in `DATA_NOTES.md`. Refresh `BUILDLOG.md`
  Current state.
  ✅ *Checkpoint: the four-column table is in `DATA_NOTES.md` and I can
  read what tranching bought; sweep v2 exists as queryable data beside the
  frozen v1; the sensitivity table says which conclusions are robust and
  which are knife-edge; the non-zero-LNG band test guards it (or the
  failure is written up and we stopped); full suite passes.*

- **M20 — The 2022 backtest: Europe outbids Asia.** Build
  `europe_2022_gas.json` from the M16(e) observables: `scale_demand` on
  the European LNG nodes by the sourced shortfall-equivalent, notes
  stating both stylizations out loud (pipeline gas arrives as LNG demand;
  a 2022-shaped shock on the 2025 world). No chokepoint is touched — this
  is the pure allocation test the Hormuz file cannot give, because there
  is no ceiling and no premium, only price competition for a roughly fixed
  world cargo pool. Score against the M16(e) scorecard, direction and
  rough shares: European imports rise; the price-sensitive Asian tranches
  (india, southeast_asia) are what gets outbid; the captive cores (japan,
  south_korea) hold. If proportional `scale_demand` cannot express the
  story, STOP and bring options to the human (a tranche-targeted demand
  op is decimal-milestone territory, not a quiet extension). If it
  succeeds, encode the direction as a test with the observed figures as
  documentation. **If it fails, report and stop — a second independent
  event failing is exactly the kind of thing the phase exists to
  surface.** Run the same ±20% sensitivity check over this scorecard
  (scoping decision 4), storing its records with M19's. Write the M20
  section of `DATA_NOTES.md`.
  ✅ *Checkpoint: the scenario runs on the CLI and its impact report reads
  correctly; the scorecard table is in `DATA_NOTES.md`; the sensitivity
  table covers the 2022 conclusions too; the direction test guards it (or
  the failure is written up and we stopped); full suite passes.*

- **M21 — The console: shortage with a face.** The node panel's shortage
  row decomposes by tranche — label, unmet volume, value per tonne — so
  "japan: LNG short 12.4 Mt" becomes "the switchable half went unserved;
  the captive core was fed". The impact report's who-got-hurt ranking
  names unserved tranches the same way. At a cut-off node the price panel
  now lands on a tranche value; extend the explainer strings in
  `engine/solve.py` (beside `RENT_EXPLAINER` and `PREMIUM_EXPLAINER`, so
  CLI and console cannot drift) with one sentence saying what that number
  is: the value of the marginal unserved buyer. Every new on-screen number
  is computed in `mapview.py` first, where tests read it — the M4 rule,
  unchanged. The scenario picker serves `europe_2022_gas.json`; loading it
  reproduces M20 to the digit, and loading `hormuz_2026_contested.json`
  reproduces M19. Save → clear → reload round-trips. No restyling — the
  deferred redesign stays deferred.
  ✅ *Checkpoint: driven in the live browser — the tranche breakdown
  appears for a shocked world and matches the CLI to the digit; both
  backtest scenarios reproduce their milestones from the picker;
  `verify.py --restart` passes; full suite passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 5.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product.** The M16 memo, every tranche
  argued per commodity per node-class, the M19 four-column table, the M20
  scorecard, and — said out loud, the M8 treatment — what a tranche value
  does NOT represent: it is a stylized step on a curve, not a contract
  price, and the model still cannot price panic, hoarding, or resale.
- **The tranche schedule is a data product**: shares, values, labels and
  provenance in `data/world.json`, counted by `python -m engine sources`
  like everything else, never constants buried in solver code.
- **`solution.shortage_detail` is a data product** — per-tranche served /
  unserved records returned by the engine API, never only drawn into the
  panel. The aggregate `solution.shortages` keeps its locked M0 shape, and
  a test pins aggregate = sum of detail.
- **The severity sweep v2 is a data product**, stored beside the frozen v1
  — the pair is the phase's cleanest before/after: one cliff versus
  tranches peeling in order, each flip premium bisected. Live spot-resolve
  tests keep v2 honest; v1 is a frozen historical document under a
  schema-only check, because the current engine can no longer reproduce
  it — which is the phase's result, not a staleness bug.
- **The sensitivity records are a data product** (M19–M20): every ±20%
  perturbation of a tranche value and which backtest conclusions it
  flips, stored queryably beside the sweeps — never only a table. This is
  what lets the write-up say "the Hormuz result survives every
  perturbation" or "the India dropout is knife-edge" as measurement
  rather than impression.
- **Two scenario files are the phase's measurement.**
  `hormuz_2026_contested.json` frozen from Phase 3 and re-scored;
  `europe_2022_gas.json` new. Their `DATA_NOTES.md` sections carry the
  scorecards.
- **New invariants to encode** (declared architecture goes in
  `tests/test_invariants.py`): absent-tranches ≡ uniform penalty
  bit-exact; tranche shares sum to 1 with positive, canonically ordered
  values and provenance; the revealed-preference floor (every tranche
  value exceeds its node's baseline delivered price); aggregate shortages
  = sum of detail; the two backtest direction tests (arming only on
  success); and every existing invariant — baseline feeds itself, nothing
  saturates in the baseline, prices are duals, monotonicity, apply()
  purity — survives every milestone of this phase. The M10/M14 tripwires
  stay untouched and are expected to survive too; if one fires after the
  tranche data lands, that is the §2 STOP-and-report, not a test to edit.
- **Census expectations, stated not gated:** M18 adds tranche values as
  new quantities — sourced where the anchors held, `derived` where a
  share or parity calculation produced them, `recollection` where a hunt
  came up empty and the human chose to proceed. Recollection ticking up
  is an honest outcome; a label is never a failure. The six recollection
  pipeline capacities and the uncapped overland lanes (fix-list item 9)
  stay deferred — this phase touches the demand side only.
