# Chokepoint — Claude Code Kickoff Prompt
### Phase 3: Contested-strait rationing — the model, corrected

> **Three assumptions, made so this spec could be written, all easy to change
> before the build starts.** They were the recommended options when Phase 3
> was scoped; if any is wrong, say so and this section gets edited — nothing
> below survives it unchanged.
>
> 1. **The mechanism is PRICED, not quota'd.** A contested strait adds a
>    per-tonne war-risk cost that differs by commodity, derived from sourced
>    components. The LNG-first collapse must *emerge* from the price — and if
>    it does not, that failure is a recorded finding brought to the human,
>    never an automatic fallback to quotas.
> 2. **Scope is the mechanism plus the two deferred MODEL warts** (per-
>    commodity edge closure from M3; overland lanes carrying cargo they
>    physically could not, from M7). No data hunts beyond what the mechanism
>    itself needs — the six recollection pipeline capacities stay deferred.
> 3. **The feature reaches the console** — a contest control and a premium
>    readout on the chokepoint panel, in the console's existing style. The
>    deferred visual redesign stays deferred; nothing gets restyled.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine and
loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it; build
in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions; commit
at every milestone; patch gaps with decimal milestones (M12.5), never
regenerate this document mid-build. Project state lives in `BUILDLOG.md`, not
chat history.

**This is a Phase 3 spec for an existing repo. Before doing anything: read
`BUILDLOG.md` end to end, confirm Phase 2 (M6–M10) is committed, lead with
any open bugs logged there (none were open at Phase 2 sign-off — but the log
is the truth, not this sentence), and read the M10 section of
`DATA_NOTES.md` — it is the measurement this whole phase exists to
answer.** The project `CLAUDE.md` and `tests/test_invariants.py`
carry the architecture invariants; they all still apply, except where §2
below explicitly amends one (the engine API gains one scenario op — Phase 2
was forbidden from engine changes; this phase is *about* one).

## 1 — What we're building (and why)

The 2026 Hormuz backtest now has one dominant error, and M10 proved it is a
model question: the LP hands a contested strait's surviving capacity to LNG
(−31.6%) while reality cut LNG first and hardest (−93.2%), because reality
rationed by war-risk insurance and willingness to sail, not by cargo value.
Phase 3 gives the model a representation of that mechanism — a war-risk
premium per tonne, priced from real components — plus fixes for the two
deferred model bugs the logs carry. The priority order stands: a correct LP
formulation > honest, sourced data > structured data products > the map UI.
The framing to preserve: the economics is not bolted on. **A quota copied
from the observed split would make the backtest stop testing the model; a
premium derived from sourced components keeps it a genuine test that can
fail.**

Why this can work at all, measured at M10: under a binding strait the LP's
allocation between commodities is a near-tie decided by freight differences
of a few per mille of the shortage penalty. War-risk premia are a percentage
of hull value per transit; an LNG carrier's hull is worth roughly 2.5× a
crude tanker's while carrying roughly 3.5× less cargo, so the per-tonne
asymmetry is around an order of magnitude — far larger than the per-mille
differences that currently decide the tie. **Those two ratios are unverified
recollection — sourcing or refuting them is exactly M11's job; nothing may
enter the dataset on their strength.** Priced honestly, LNG-first may
simply fall out, the way the bypass-pipeline ordering fell out at M10.

## 2 — Locked-in design decisions

- **The mechanism is a per-tonne, per-commodity cost adder on contested
  passage — never a post-solve rationing rule.** Prices must remain the
  solver's duals; a rationing layer bolted on after the solve would make
  every price on screen a fiction about a different problem.
- **The premium is DATA, derived from sourced components, and never tuned to
  the answer.** `premium_per_tonne(commodity) = rate × hull_value ÷ cargo_per
  _transit`, each component carrying its own provenance in
  `tools/build_world.py`. Calibrating the result to reproduce −93.2% is the
  move M8 forbade at chokepoints and M9 forbade at shortages; it does not
  stop being forbidden here. If the derived premium fails to reproduce the
  2026 direction, **stop and report** — the residual is "willingness to
  sail", a genuine finding about what insurance alone cannot explain.
- **One new scenario op: `contest_chokepoint`**, with the chokepoint id and
  an optional `severity` factor (default 1.0) scaling the premium.
  `VALID_OPS` grows from six to seven — the engine change Phase 2 was not
  allowed to make, made deliberately here. **Severity 1.0 means the sourced
  2Q26 Hormuz rate** — the one contested-strait datum in hand — so the
  dataset's premium schedule is stated at severity 1.0 and every scenario
  scales from it; the peacetime rate M11 records is context for the reader,
  never the unit. Severity 0 must be an exact no-op (test-pinned), and the
  op must stack with `scale_capacity` because the backtest scenario is a
  throttle AND a contest at once.
- **`contest_chokepoint` raises costs; it never touches capacity.** Closing
  and throttling already exist. Contest is a different physical claim — the
  water is passable, passing it costs more — and conflating them would make
  the backtest's two effects inseparable.
- **A contested world can never be CHEAPER — and that is a new invariant.**
  Raising cost coefficients cannot lower the optimum of a minimisation, the
  cost-side analogue of restriction monotonicity. Encode it as a test. But
  do NOT fold contest into `is_restriction()` silently: the console's
  monotonicity verdict currently means "the network was restricted", and
  whether a cost increase earns the same on-screen claim (by a different
  argument) is a wording decision to bring to the human at M12, options laid
  out.
- **The LP already has one column per (edge, commodity), so the premium is a
  per-column cost adder** — no new variables, no new rows. Verify this
  against the installed scipy/solver code by probe before designing (hard
  rule; the M0 precedent). An edge transiting two contested chokepoints pays
  both premia — two charging passages is the correct physics.
- **`hormuz_2026.json` is frozen; the contested backtest is a NEW file**
  (`hormuz_2026_contested.json` = the M10 throttle + contest at the sourced
  2026 severity). The M10 tripwire (`test_the_2026_backtest_direction_holds`)
  keeps guarding the throttle-only scenario untouched, and the two files
  side by side ARE the measurement of what the mechanism adds.
- **Per-commodity edge closure: `close_edge` gains an optional `commodity`
  field.** Omitted = close everything, so every existing scenario file keeps
  its exact meaning. This settles the M3 deferral that
  `russia_sanctioned.json`'s own notes apologise for.
- **Overland lanes carry only what they can physically carry.** M1 gave
  overland edges `mode: sea` and all three commodities; the result, measured
  at M7, is a 1,500 km "rail lane" moving 111 Mt/yr of LNG from Canada to
  the US. The fix is a real `mode` for the five named overland/Caspian lanes
  and an allowed-commodities restriction argued per lane in `DATA_NOTES.md`
  — not a cost fudge. Whether crude-by-rail survives on any of them is a
  per-lane argument, not a global rule. This WILL move baseline flows;
  the snapshot diff is the documentation, and the M9.5 balance invariants
  (no baseline shortage, no baseline saturation) must survive it.
- **`apply()` stays pure, scenarios stay files, closing stays zero-capacity
  — all Phase 1/2 invariants hold.** The loader learns the new fields and
  validates them; `solve()` still takes no time argument; the engine still
  never imports Flask.
- **Baseline year stays 2025, and the baseline is untouched by contest.**
  The premium exists only when a scenario applies it; the undisturbed world
  carries peacetime costs. (The M11 sourcing pass still records the
  peacetime war-risk rate it finds, so the reader can see how many
  multiples of peacetime 2Q26 was.)

## 3 — Tech stack

No new runtime stack. The phase is `engine/shock.py`, `engine/solver.py`,
`tools/build_world.py`, `data/world.json`, `DATA_NOTES.md`, the console, and
tests.

- **Python + the existing `.venv`** (scipy 1.18.1, flask 3.1.3, pytest 9.1.1)
  — unchanged.
- **Web retrieval for the sourcing pass happens in-session**, the M1/M6
  precedent: retrieve, cite, list in `DATA_NOTES.md`; nothing uncited,
  nothing unretrieved cited.
- **`tools/snapshot.py` generates every before/after diff**, as in Phase 2.
  `snapshots/current.json` is re-frozen at the end of each milestone that
  changes data or flows.

## 4 — Milestones

Numbering continues from Phase 2. Build in order. Each milestone ends at a
runnable checkpoint, and a milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine. Append to
`BUILDLOG.md` at the end of every milestone (shipped / deferred / open bugs /
decisions). Milestones that regenerate `world.json` need
`python verify.py --restart` — the stale-refusal is the check working.

- **M11 — Sourcing pass 3: the price of a contested strait.** One
  consolidated retrieval session, the M6 pattern. Hunt, in priority order:
  **(a)** war-risk premium rates for Hormuz during the 2026 disruption —
  marine insurance reporting (Lloyd's List, insurers, shipping press), as a
  percentage of hull value per transit, ideally before-vs-during; **(b)**
  representative insured hull values: a VLCC, a modern LNG carrier, and a
  grain bulker; **(c)** cargo per transit for each — tonnes of crude on a
  VLCC, tonnes of LNG on a standard carrier, tonnes on a Panamax bulker
  (M8's Suez tonnes-per-transit arithmetic is a sanity check already in
  hand); **(d)** any quantitative evidence of the NON-price rationing — 
  transit declines among insured, willing carriers — to bound what a premium
  can honestly claim to represent. Findings memo appended to
  `DATA_NOTES.md`, accounting for (a)–(d) by name — source id, or "not found
  → falls back to X". A hunt coming up empty is a fine outcome; the fallback
  for any missing component is a `derived` or `recollection` figure that
  says so on its face. **No data changes yet.**
  ✅ *Checkpoint: the memo accounts for all four targets by name; every new
  sources-table entry names a document actually retrieved and read; the
  suite is untouched.*

- **M12 — The mechanism in the engine.** Begin with the probe (hard rule):
  confirm in `engine/solver.py` against installed scipy 1.18.1 that the cost
  vector really is one entry per (edge, commodity) column and that a
  per-column adder flows through both HiGHS calls (the M3.5 canonical
  re-solve must see the same adjusted costs, or ties will break against a
  different objective than the cost that was minimised). Then: premium
  components into `tools/build_world.py` with provenance; per-commodity
  `war_risk_premium_per_tonne` derived and stored on the dataset (loader
  validates it; census counts it); `contest_chokepoint` in `VALID_OPS`,
  `plan()`, `apply()`. **One representational decision to bring to the
  human before coding, options laid out, because `apply()` returns a World
  and never sees LP columns:** either apply() marks the chokepoint
  contested (severity stored on the chokepoint — the M8 precedent, where
  apply() throttles `capacity` and carries the rest through) and solve()
  adds `premium × severity` to each (edge, commodity) column whose edge
  transits it while building the LP; or apply() bakes the premium into
  per-commodity edge costs, which means the edge schema grows a
  per-commodity cost. Either way the numbers reaching HiGHS are the same
  per-column adder — the choice is where the contest lives in the World.
  Bring the `is_restriction()` wording decision at the same time.
  New invariants, armed here: severity 0 is a bit-exact no-op; a contested
  world never costs less than the uncontested one; `apply()` purity covers
  the new op; premium components carry provenance. A hand-built toy world
  pins the headline mechanism: two commodities, one binding strait, premium
  asymmetry flips which cargo wins the marginal slot.
  ✅ *Checkpoint: `python -m engine.shock` runs a contest scenario from a
  file and the report shows the premium in its "what the scenario did"
  block; the toy-world test demonstrates the allocation flip; full suite
  passes.*

- **M13 — The model warts.** Two deferred model bugs, both settled by
  making the dataset say what it means. *(1)* `close_edge` gains optional
  `commodity`; omitted closes all (every shipped scenario keeps its
  meaning); a worked example joins `scenarios/` — the existing test that
  every op has a worked example will demand it anyway. *(2)* The five
  overland/Caspian lanes get a real `mode` and per-lane allowed commodities,
  argued lane by lane in `DATA_NOTES.md`; regenerate `world.json`;
  re-solve. The Canada→US rail-LNG distortion must be gone, the M9.5
  balance invariants must survive (no baseline shortage, no baseline
  saturation — if either fires, STOP and reconcile, never tune), and the
  snapshot diff documents everything that moved and why it is explainable.
  **Be alert that this wart may be data-entangled, not purely topological:**
  real Canada→US gas trade is pipeline gas, not LNG, so if removing the
  lane's LNG breaks the M9.5 reconciliation, the thread to pull is whether
  Canada's LNG production figure was quietly standing in for pipeline
  exports — the dry-gas-vs-LNG measure trap, caught at M9/M9.5, back for
  another round.
  ✅ *Checkpoint: baseline `canada__united_states` LNG is zero or argued;
  `python tools/snapshot.py` diff is in `DATA_NOTES.md`; a per-commodity
  closure scenario runs on the CLI; `verify.py --restart` passes; full
  suite passes.*

- **M14 — The backtest, contested.** Build `hormuz_2026_contested.json`:
  the M10 throttle (factor 0.1578, unchanged) plus `contest_chokepoint` at
  severity 1.0 — which by §2's definition IS the sourced 2Q26 rate. Re-run both backtest
  files and write the M14 section of `DATA_NOTES.md`: a three-column table
  — throttle-only (M10), contested (new), observed — for the same rows M10
  scored (Saudi/Iraq/Kuwait crude sold, crude through Hormuz, LNG through
  Hormuz). The LNG row is the one on trial: does pricing the contest move
  −31.6% toward −93.2%? The crude rows are the regression guard: they were
  nearly right at M10 and must not be wrecked. **If the premium fails to
  reproduce the LNG-first direction, that is the milestone's finding, not
  its failure — report it with the measured residual and stop for
  discussion before encoding anything.** If it succeeds: encode the
  direction as a test — under the contested scenario, LNG through Hormuz is
  cut proportionally deeper than crude, rough band, observed figures as
  documentation — alongside the untouched M10 tripwire. **Then the severity
  sweep, the phase's second data product:** re-solve the throttled world at
  severities stepping from 0 up past wherever the LNG flip happens (~20
  solves, sub-second total) and record, per step, the per-tonne premium and
  the LNG and crude volumes through Hormuz — the model's own tipping point,
  "LNG stops sailing above X/t of war-risk", set beside the real 2Q26
  level. The records are stored as a queryable JSON alongside the snapshots
  (the M6 reasoning: an output the app never reads lives outside `data/`),
  and the table drawn from them goes in `DATA_NOTES.md` — store, don't just
  draw. Run `shock.verify_prices()` on the contested world and every
  shipped scenario: the premium changes cost coefficients, which is exactly
  the kink degeneracy's opening. Refresh `BUILDLOG.md` Current state.
  ✅ *Checkpoint: the three-column table AND the tipping-point table are in
  `DATA_NOTES.md` and I can read what pricing the contest bought; the
  direction test guards it (or the failure is written up and we stopped);
  the sweep records exist as data; `verify_prices` clean or its findings
  logged; full suite passes.*

- **M15 — The console.** The contest control in the existing console bar —
  same chip/stacking semantics as every other shock, POSTing the same
  modification list to `/api/shock` (the console stays a client of the
  engine, never a second implementation). The chokepoint panel, when its
  chokepoint is contested, shows the per-commodity premium, names the
  mechanism in one sentence, and **decomposes the cost of passage: the
  congestion rent (the solver's dual — scarcity, the queue) beside the
  war-risk premium (the data — fear, the insurance), labelled as the two
  different kinds of number they are.** The "what changed" report carries
  the premium line the CLI already shows. Every number the panel shows is
  computed in `mapview.py` first, where a test reads it — the M4 rule,
  unchanged. Scenario save/load round-trips the new op (save validates
  through `plan()` as always), and loading `hormuz_2026_contested.json`
  from the picker reproduces M14's numbers. No restyling — the deferred
  redesign stays deferred.
  ✅ *Checkpoint: driven in the live browser — one click contests Hormuz,
  the re-solve matches the CLI to the digit, the panel shows the premium
  and decomposes rent from premium, save/load round-trips,
  `verify.py --restart` passes, full suite passes.*

**STOP at the end of this phase and wait for my confirmation before Phase 4.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product.** The M11 memo, the per-lane
  overland arguments, the M14 three-column table and the premium derivation
  all live there. The premium derivation gets the full M8 treatment: every
  component sourced or labelled, the arithmetic shown, and what the number
  does NOT represent (willingness to sail) said out loud.
- **The premium schedule is a data product**: per-commodity per-tonne
  figures with provenance, stored in `data/world.json`, printed by
  `python -m engine sources` like everything else, never a constant buried
  in solver code.
- **The severity sweep is a data product** (M14): the per-step records live
  in a queryable JSON file, not only in the `DATA_NOTES.md` table drawn
  from them — the standing store-don't-draw rule. Any later phase (or the
  console, someday) can re-plot the tipping point without re-solving.
- **Census expectations, stated not gated:** M11–M12 add a handful of
  sourced/derived quantities (premium components); M13 relabels five lane
  modes and may retag their commodity lists. Recollection may tick up
  slightly if a hull value cannot be sourced — the honest outcome is a
  label, never a hunt declared successful by assertion.
- **New invariants to encode** (declared architecture goes in
  `tests/test_invariants.py`): severity-0 no-op; contested-world cost
  monotonicity; premium provenance; per-commodity closure leaves other
  commodities flowing; overland lanes never carry a forbidden commodity;
  the contested backtest's direction (arms at M14, only if the mechanism
  succeeds); all existing invariants — baseline feeds itself, nothing
  saturates in the baseline, prices are duals, apply purity — survive
  every milestone of this phase.
- **Scenario files keep working, and two of them are the phase's
  measurement.** `hormuz_2026.json` (throttle-only) is frozen as the M10
  reference; `hormuz_2026_contested.json` is what Phase 3 adds; their side
  by side diff is the cleanest statement of what the mechanism bought.
