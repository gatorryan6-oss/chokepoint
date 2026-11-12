# Chokepoint — Claude Code Kickoff Prompt
### Phase 2: Data hardening — replace the dataset's weakest numbers with sourced or measured ones, then re-run the backtest that scores them

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine and
loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it; build
in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions; patch
gaps with decimal milestones (M7.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an entry
(shipped / deferred / open bugs / decisions) at the end of every milestone
below**, per the project's own standing rule #2. This phase changes numbers
rather than features, so the log is the only place the reasoning behind a
changed figure survives; skipping it loses exactly what the phase produced.

**This is a Phase 2 spec, so there is no M0.** Instead, before anything else:
read `BUILDLOG.md` end to end and confirm Phase 1's state — M0 through M5
committed, 140 tests passing, 1 skipped, `verify.py` PASS. Lead with anything
logged as an open bug. As of this writing there is exactly one, and it needs
awareness rather than action: the *kink degeneracy* (a dual where supply is
exactly exhausted with zero shortage is a range, not a number) is inherent,
occurs zero times on the real dataset, and is pinned by a test on a toy world.
`shock.verify_prices()` detects it if hardened data ever brings it to life —
which this phase, by changing supply and cost numbers, genuinely could. Also
logged and **explicitly not this phase**: the visual redesign. It is deferred
by decision, with its diagnosis recorded in `BUILDLOG.md`; do not restyle
anything while working through these milestones.

## 1 — What we're building (and why)

Phase 2 ships no new features. It attacks the list `DATA_NOTES.md` already
maintains under "What to fix first": the chokepoint ceilings every saturation
claim rests on are derived from observed transit rather than engineering
figures, all 101 sea-lane distances are eyeballed from a world map, two unit
conversion constants are unverified recollection, and a handful of
production/consumption figures are placeholders. The priority is **provenance
honesty first, magnitude accuracy second, and nothing else** — at the end of
the phase every number is *at least as honestly labelled* as before and most
are better sourced, the recollection count in the provenance census has
dropped by roughly two-thirds, and the 2026 Hormuz backtest — the one
instrument that scores this dataset against reality — has been re-run on the
hardened numbers to see whether the magnitude gap closes. The app should look
and behave identically except where a number honestly changed.

## 2 — Locked-in design decisions

- **Data only. Fix #6 is deferred to Phase 3 by decision (2026-08-24).** How
  a contested chokepoint rations its remaining capacity (the LP hands scarce
  space to the highest-value cargo; 2026 reality cut LNG first, via war-risk
  insurance) is a *model* question, and it deserves its own design
  conversation. Nothing in this phase touches the LP formulation, the cost
  *formula*, or the engine API — Phase 2 replaces *inputs*. (Every one of the
  109 cost coefficients will change at M7, because each is `derived` from a
  distance the phase is replacing. That is new input flowing through an
  unchanged formula, which is the whole design.)
- **Distances come from an offline sea-routing package, probed before use.**
  To my recollection `searoute` on PyPI computes port-to-port distances over
  a maritime graph — **unverified, and the hard rule applies**: M7 begins by
  installing it and probing the API actually installed, including checking a
  handful of well-known distances against published tables retrieved at M6,
  before a single lane is computed. If the probe fails (package gone, wrong
  API, bad answers), the fallback is geodesics routed through the chokepoint
  waypoints we already store — a precision upgrade even though it stays our
  own estimate — and the switch is logged as a decision, not smuggled.
- **A fourth provenance tier: `computed`.** Tool-generated figures are
  neither a retrieved document, nor arithmetic on sourced figures, nor
  recollection. They get `src: "computed:<tool>@<version>"`, the census and
  `DATA_NOTES.md` gain the tier, and the notes document what the tool itself
  computes from. The tier table is the working agreement's no-fabricated-
  provenance rule made mechanical; extending it honestly is the whole game.
  Precisely, a valid `src` is **either** an id listed in the `DATA_NOTES.md`
  sources table (optionally suffixed, as `eia_faq_709:total_liquids` already
  is) **or** one of `derived`, `recollection`, `computed:<tool>@<version>`.
  That is the rule the invariant test encodes — "four tiers" is the shape,
  not a closed list of four strings, because source ids are open-ended.
- **Every node gets a representative port, and that is new data.** The
  dataset's `xy` is schematic map units for drawing — a routing tool needs
  real coordinates. Each node gains a named representative port with lat/lon
  (e.g. india → Sikka/Jamnagar area for crude), chosen and documented in
  `DATA_NOTES.md`, because *which* port stands for a region is itself an
  assumption that moves the answer. The schematic `xy` stays display-only
  and untouched.
- **A capacity is a real ceiling TIMES a documented modelled share, and this
  is the most important decision in the phase.** A published chokepoint
  capacity covers *all* cargo — containers, cars, everything. This model
  carries three commodities. Substituting one for the other would raise
  Suez's ceiling far above anything the model can route and Suez would never
  saturate again, which deletes "which chokepoint saturates next" — half the
  project's point. So capacity becomes two fields: `capacity_real` (the
  published figure, carrying whatever source tag it earns) and
  `modelled_share` (the fraction of that ceiling attributable to oil, LNG
  and grain — `derived`, with its reasoning written out per chokepoint).
  The solver consumes the product. This *formalises* what the current
  derived number already does implicitly (peak oil transit × a non-oil
  cargo factor × 1.15 headroom) while anchoring it to a real ceiling instead
  of an observed peak. **A better-sourced number that makes the model answer
  a worse question is a regression, not progress.**
- **Canal capacities come from authority figures; strait capacities get
  hunted; both fall back the same honest way.** Suez and Panama publish real
  capacity figures (transits/day — converting to Mt/yr needs a documented
  tonnage-per-transit assumption, which is `derived` and says so). For the
  straits, M6 hunts for navigational-capacity studies (they exist for
  Malacca and the Turkish Straits, to my recollection — unverified). Where a
  real figure is found, it is sourced; where not — **canal or strait
  alike** — the current derived peak-transit ceiling **stays but is
  relabelled**: a new `capacity_basis` field on every chokepoint
  (`authority`, `study`, or `observed_peak`), carried through the view model
  and shown on the chokepoint panel, so a saturation claim on screen always
  names the kind of ceiling it rests on.
- **If a hardened ceiling binds in the BASELINE, stop and report it.** The
  baseline is the undisturbed reference the whole project compares against;
  a chokepoint saturating with no shock applied means either the new ceiling
  or the modelled share is wrong. That is a finding to bring to me, never
  something to quietly tune away by nudging the share until it stops
  happening.
- **Build-time dependencies stay out of `requirements.txt`** — the pypdf
  precedent. The routing package is used by `tools/build_world.py` territory
  only; the runtime app gains no dependency and stays fully offline. The
  no-external-URLs invariant on `templates/` and `static/` is untouched.
- **Every milestone that changes data ends with a re-solve and a documented
  before/after diff** — which lanes reordered, which utilizations moved, and
  why that is explainable. The monotonicity tripwire does not apply across
  *data* edits (it is about restricting a fixed network), so the check here
  is reading the diff, not the tripwire. Baseline totals recorded in
  `BUILDLOG.md`'s Current state (12,185.0430, Hormuz 59.2%, the census
  figures — already stale at 72/193/135 vs. the actual 72/206/149) are
  refreshed at M10, in the Current state section only; history entries are
  never rewritten.
- **The baseline year stays 2025.** Hardening does not change the reference
  year or its rationale.

## 3 — Tech stack

No new runtime stack — the phase is almost entirely `tools/build_world.py`,
`data/world.json`, `DATA_NOTES.md`, and tests.

- **Python + the existing `.venv`** (scipy 1.18.1, flask 3.1.3, pytest) —
  unchanged.
- **A sea-routing package (candidate: `searoute`), build-time only** —
  installed into `.venv` but kept out of `requirements.txt`, verified by
  probe before any design leans on it.
- **Web retrieval for the sourcing pass happens in-session**, exactly as the
  M1 sourcing pass did: retrieve, cite, and list in `DATA_NOTES.md`; nothing
  uncited, nothing unretrieved cited.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a milestone
is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine.

**Operational note for every data-changing milestone below:** `data/*.json`
is in `verify.py`'s `SERVED_SOURCES` by deliberate M0 decision, so
regenerating `world.json` makes any running server stale and `verify.py`
will refuse rather than hand back a false green. Use
`python verify.py --restart`. That refusal is the check working, not a bug
to route around.

- **M6 — Sourcing pass 2, and freeze the baseline.** Two products, both
  prerequisites for every milestone after it.

  *First, the snapshot.* Build `tools/snapshot.py`, and use it to freeze the
  current Phase 1 solution — total cost, flows, prices, shortages,
  chokepoint utilizations, and the provenance census — as a fixture in the
  repo **before a single number changes**. It also emits a before/after
  report between any two snapshots: which lanes moved, which prices moved,
  which utilizations moved, and how the census shifted. M7 through M10 each
  say "document the diff"; this is what generates them, so those diffs are
  computed and auditable rather than hand-written four times. Storing it as
  queryable data rather than prose is the standing "store data products,
  don't just draw them" rule.

  *Second, the sourcing pass* — one consolidated retrieval session, the M1
  precedent. Hunt, in priority order: **(a)** canal authority capacity
  figures for Suez and Panama; **(b)** navigational-capacity studies for
  Hormuz, Malacca, Bab-el-Mandeb and the Bosphorus; **(c)** published
  port-to-port distance tables (the spot-check standard for M7); **(d)** the
  two unit conversion constants (barrels/tonne for crude, Bcf/Mt for LNG);
  **(e)** country-level LNG import volumes for Japan, South Korea, China and
  India; **(f)** crude-only production for the UAE, Canada and Brazil. Every
  retrieved document joins the sources table in `DATA_NOTES.md` with id,
  URL, publication date and retrieval date. The milestone's second product
  is a **findings memo** appended to `DATA_NOTES.md` which must account for
  **every one of (a) through (f)** by name, each resolving to either a
  source id or an explicit "not found → falls back to X" (recorded so the
  next person does not repeat the hunt). A hunt coming up empty is a fine
  outcome; an unaccounted-for item is not. No data changes yet — the census
  is untouched.
  ✅ *Checkpoint: `python tools/snapshot.py` writes the baseline fixture and
  re-running it against the unchanged world reports zero differences; the
  findings memo in `DATA_NOTES.md` accounts for all six hunt targets by
  name; every new sources-table entry names a document actually retrieved;
  and the full test suite still passes untouched.*

- **M7 — Measured distances.** Begin with the probe (hard rule): install the
  routing package, verify its actual API, and check a handful of famous
  routes (Rotterdam–Singapore via Suez, Houston–Yokohama via Panama) against
  the M6 distance tables before trusting it. Then: give every node its
  documented representative port (lat/lon); compute all 101 sea-lane
  distances; tag them `computed:<tool>@<version>`; spot-check at least 12
  lanes against the published tables and record every discrepancy over ~5%
  in `DATA_NOTES.md`. **Pipelines are not sea routes:** their lengths come
  from published figures where M6 found them, otherwise all 8 stay
  `recollection` and are counted honestly — that is the expected, correct
  outcome, not a gap to be closed by inventing numbers. Regenerate
  `world.json`, re-solve, and generate the before/after diff with
  `tools/snapshot.py` into `DATA_NOTES.md` — expected effects worth checking
  by hand: route *orderings* should barely move (the map estimates got those
  right), the M2 short-hop relaying deferral (southeast_asia→china,
  japan→south_korea carrying crude the destination could import directly)
  should finally settle one way or the other, and total cost will move
  because all 109 cost coefficients did. New invariant, armed here: no
  **sea-lane** distance may carry `src: recollection` again (the 8 pipelines
  are deliberately outside this check).
  ✅ *Checkpoint: `python -m engine sources` shows recollection down from
  149 to about 48 — the 101 sea lanes moved to `computed` — the spot-check
  table is in `DATA_NOTES.md`, the snapshot diff shows the re-solved world
  still looks like the real one, and the full suite passes.*

- **M8 — Chokepoint ceilings.** Restructure capacity into `capacity_real ×
  modelled_share` per §2, for all six chokepoints. Suez and Panama take
  authority figures (documented Mt/yr conversion); the straits take whatever
  M6 found; anything with no real figure keeps its current derived number as
  `capacity_real` and is **relabelled rather than upgraded**. Each
  `modelled_share` is written out with its reasoning per chokepoint — this
  is the number that decides whether saturation still means anything, so it
  gets argued in `DATA_NOTES.md`, not just asserted. Add `capacity_basis`
  (`authority` / `study` / `observed_peak`) to the dataset, the loader's
  schema, the chokepoint view model, and the panel — the derived-capacity
  caveat the panel already shows becomes specific to the basis. New
  invariants, armed here: every chokepoint carries a `capacity_basis` from
  the allowed set and exposes it in the view model; and **no chokepoint is
  at or above 100% utilization in the baseline** — the §2 tripwire, which
  fires as a test rather than waiting to be noticed. Re-solve; utilizations
  move wherever a ceiling did; generate the diff with `tools/snapshot.py`.
  ✅ *Checkpoint: clicking each chokepoint shows its capacity, names the kind
  of ceiling it is, and shows the modelled share it was multiplied by; no
  chokepoint saturates in the baseline; utilization figures match the new
  ceilings; and the full suite passes.*

- **M9 — The residual figures.** The two conversion constants verified
  against M6 sources (and every quantity derived through them recomputed —
  this touches most of the oil and LNG table, so the re-solve diff matters
  here); country-level LNG imports for the big four Asian buyers; crude-only
  production for the UAE, Canada and Brazil, retiring the total-liquids
  measure mismatch — the loader's warning for those three nodes comes *out*,
  and `test_total_liquids_mismatch_is_warned_not_hidden`
  (`tests/test_world.py:192`, which exists and passes today) flips to
  asserting the mismatch is gone. Regenerate, re-solve, generate the diff
  with `tools/snapshot.py`.
  ✅ *Checkpoint: the loader runs warning-free on the full dataset, the
  census shows recollection well below 48 (M7's figure) as the M9 items move
  to sourced, and the full suite passes.*

- **M10 — Re-baseline and re-run the backtest.** The payoff milestone.
  Recompute `scenarios/hormuz_2026.json`'s throttle factor honestly: 22.7%
  was 4.9/21.6 *of the old derived ceiling* — against a new ceiling the
  factor must be re-derived so the scenario still means "Hormuz passes what
  it observably passed in 2Q26", not "22.7% of whatever the ceiling now
  is". Concretely: convert 4.9 million b/d to an absolute Mt/yr target and
  set `factor = target ÷ new_hormuz_ceiling`. **Do this by recomputing the
  factor, not by adding a `set_capacity` op** — `VALID_OPS` is the six ops
  in `engine/shock.py` and extending it is an engine change this data-only
  phase does not get to make. Re-run the backtest and write the before/after
  comparison into
  `DATA_NOTES.md`: did hardened data close the magnitude gap (model −12.5%
  vs. observed −26.6% on Saudi crude, and the rest of that table), and is
  the LNG-vs-crude structural miss unchanged (it should be — that one is
  fix #6's problem, and finding it unmoved is *evidence the deferral was
  right*, not a failure). **Then encode the backtest as a test.** Today it
  is prose in `DATA_NOTES.md` — it scores the dataset but guards nothing. As
  a pytest case asserting the *direction* of each prediction (Saudi crude
  sold down, Iraqi crude sold down, LNG through Hormuz down, Gulf production
  stranded), with the observed 2026 figures sitting in the test as
  documentation, it becomes a tripwire: any future data or model change that
  breaks the mechanism fires immediately. Assert direction and rough
  magnitude band, never an exact number — the point is to catch the
  mechanism dying, not to freeze today's arithmetic. Run
  `shock.verify_prices()` on the hardened baseline and every shipped
  scenario — this phase changed supply and cost numbers, so the kink
  degeneracy gets its first real chance to appear. Refresh `BUILDLOG.md`'s
  Current state numbers (baseline cost, busiest chokepoint, census) and the
  stale counts in `DATA_NOTES.md` — it says 400 quantities and 96 lanes; the
  dataset actually holds 427 quantities across 109 edges (101 sea, 8
  pipeline), and it has been wrong since M2 added lanes.
  ✅ *Checkpoint: the backtest before/after table is in `DATA_NOTES.md` and
  I can read whether hardening moved the model toward 2026 reality; the
  backtest now fails the suite if the mechanism breaks; `verify_prices` is
  clean or its findings are logged; `verify.py --restart` and the full suite
  pass; Current state tells the truth again.*

**STOP at the end of this phase and wait for my confirmation before Phase 3.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product.** The findings memo, the spot-check
  table, the per-milestone diffs and the backtest re-run all live there —
  it is the teachable document a curious human reads, and this phase is
  mostly *about* it.
- **Census expectations are stated, not gated.** The measured starting point
  (run `python -m engine sources`) is **72 sourced / 206 derived / 149
  recollection** across 427 quantities. M7 alone moves the 101 sea-lane
  distances out of recollection, landing it at **48**; M9 takes it lower as
  the conversion constants, LNG import volumes and the three crude figures
  move to sourced. The 8 pipeline distances are expected to remain
  recollection. If a number cannot be sourced, the honest outcome is that it
  *stays* recollection and the memo says so — the phase fails only if a
  label overclaims, never if a hunt comes up empty.
- **New invariants to encode as tests** (per the standing rule — declared
  architecture goes in `tests/test_invariants.py`, not prose): every `src`
  tag is a listed source id or one of the three non-source tiers; no
  sea-lane distance is `recollection` (arms at M7); every chokepoint has an
  allowed `capacity_basis` surfaced in the view model, and no chokepoint
  saturates in the baseline (both arm at M8); the total-liquids mismatch is
  retired (flips at M9); the 2026 backtest's direction holds (arms at M10).
- **The engine API is untouched.** `load / solve / apply / diff` signatures
  and return shapes do not change. The loader learns the new fields
  (`capacity_real`, `modelled_share`, `capacity_basis`, ports, the
  `computed` tier) and validates them; the solver never knows this phase
  happened.
- **The snapshot fixture is a data product, not scaffolding.** It is what
  makes every "document the diff" instruction in M7–M10 mechanical, and it
  outlives the phase: any future change to data or model can be diffed
  against the Phase 1 baseline it froze.
- **Scenario files keep working.** The seven shipped scenarios are
  modifications relative to whatever baseline is loaded, so they stay valid
  as data — but their *reports* change with the baseline, and
  `hormuz_2026.json` is the one whose meaning must be actively re-derived
  (M10). A quick re-run of all seven at M10 confirms none turned degenerate.
