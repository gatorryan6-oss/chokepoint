# Chokepoint — Claude Code Kickoff Prompt
### Phase 11: The national reserve — whose tank is it anyway?

> **Five decisions, made when this phase was scoped (2026-08-30), all
> easy to change before the build starts.** The human said "go" on the
> deferred list's headline candidate — NATIONAL STOCKPILES, the gap
> M40 identified and Phase 10 conceded — and confirmed all three
> structural recommendations: sourced obligations as data, the japan
> retrial with a hazard rider, and a sourcing pass first. If any
> decision is wrong, say so and this section gets edited — nothing
> below survives it unchanged.
>
> 1. **The mechanism is a SOURCED RESERVE OBLIGATION, carried as
>    per-store DATA — and it comes in TWO SHAPES because the physics
>    does.** For oil, the real obligation is DAYS OF COVER AGAINST NET
>    IMPORTS (the IEA's 90-day rule); for gas it CANNOT be, and that is
>    a fact rather than a modelling convenience — see decision 3. So
>    v1 builds ONE shape: `days_of_cover` (oil's). Gas's shape — a
>    `fill_fraction` reached `by_month`, the EU regulation's form — is
>    designed here but BUILT ONLY as a decimal milestone (M52.5) if and
>    only if M50 lands a gas obligation whose SUBJECT actually matches
>    a store this model carries; see the subject-matching rule in
>    decision 3. Obligations are DATA with provenance, validated by
>    the loader, turned into bounds by the solver.
>    Deliberately NOT: a new scenario op (`VALID_OPS` stays 8 — an
>    obligation is a standing fact about a country, not a shock);
>    per-nation OBJECTIVES (each node minimising its own cost is the
>    purer economics and it stops being one LP — the duals stop being
>    prices, which is this project's spine since M0); reserving a
>    nation's stock from export (physically false for traded cargo, and
>    unsourced).
> 2. **Absent ≡ today, BIT-EXACT.** A store with no obligation must
>    produce the identical LP, column for column — proved by a
>    pre/post snapshot with ZERO differences on the real dataset. This
>    is the M17 (absent tranches), M23 (T=1) and M30 (absent profiles)
>    pattern, and it is what makes the reduction free rather than
>    engineered.
> 3. **THE FEASIBILITY SCREEN IS A DELIVERABLE, NOT A RISK — and it is
>    already half-measured.** Against net imports, a 90-day obligation
>    is FEASIBLE for US crude (25.1 Mt needed against 153.5 of
>    tankage), china crude (101.7 vs 185.5) and japan crude (28.6 vs
>    35.9); VACUOUS for every net exporter (norway, saudi_arabia, iran,
>    uae, north_africa LNG, southeast_asia LNG — a country that exports
>    more than it imports owes nothing); and IMPOSSIBLE for everyone
>    else. The impossibility has TWO DIFFERENT CAUSES and the phase
>    must never blend them. **(a) PHYSICAL, for gas**: japan needs 1.9x
>    its LNG tankage to hold 90 days, korea 1.8x, china 1.3x, europe_nw
>    9.2x — and M28 already established that ALL the LNG tankage on
>    earth is about 1.2 months of world trade. You cannot store 90 days
>    of gas, which is precisely why the real gas obligations are shaped
>    as a share of CAPACITY by a date. **(b) CURATORIAL, for some
>    crude**: europe_nw needs 5.6x, india 13.2x, south_korea 2.2x —
>    but M24 set `capacity = opening` wherever no tank size was
>    published, and recorded that Europe carries only its STRATEGIC
>    layer. Those are DATA GAPS, not physics. Where a sourced
>    obligation exceeds sourced capacity, the store carries NO
>    obligation and the write-up names which cause it was. **Never tune
>    an obligation down until it fits** — that is the M6 ceiling rule
>    and the M9.5 shortage rule, generalised. **And an obligation's
>    SUBJECT must match the store it lands on** — the EU gas rule's
>    90%-by-November governs UNDERGROUND storage, while this model's
>    LNG stores are GIIGNL TERMINAL TANKS (M31), a different asset an
>    order of magnitude smaller; pinning that rule to these tanks would
>    be the M1 measure trap (crude vs total liquids) wearing a mandate.
>    M50 verifies subject-match per obligation, on its face.
> 4. **The target is M40's OWNED FAILURE, retried on the tank it
>    named.** M40 measured that a world planner insures COLLECTIVELY at
>    whichever tank is cheapest, so japan's own tanks stay empty at any
>    probability while the pre-build parks in china/india/europe_med;
>    Phase 10 conceded the LOCATION to keep the QUANTITY. The question
>    now: with sourced obligations in place, does the model hold
>    japan's observed 4.7–4.9 Mt IN JAPAN'S TANKS? Plus a rider that is
>    nearly free — re-run M48's extraction and measure whether the
>    IMPLIED HAZARD FALLS, the mandate doing work the fear was doing.
>    Success is stated in advance and includes the honest failure mode:
>    if the obligation simply pins japan at its mandated level, the
>    "retrial" proves only that a bound binds, so the phase must ALSO
>    report what the obligation did to nodes it does NOT bind. **And
>    the retrial has a CIRCULARITY GUARD**: if M50 sources japan's
>    STATUTORY REQUIREMENT (a rule that exists independently of the
>    outcome), matching JODI is a finding; if all it can source is the
>    OBSERVED level relabelled as a mandate, the retrial is a
>    tautology and M54 must say so instead of claiming the headline.
>    M50 records which kind each obligation is, on its face.
> 5. **The console gets the minimal control, M55.** No new mode — an
>    obligation is not a question the user asks, it is a fact about the
>    world. The store panel names the obligation, says whether it BINDS
>    this month, and — where it binds — quotes the mandate's SHADOW
>    PRICE (see M54(e)); the explainer (shared CLI/console, the M15
>    rule) gains a sentence. No restyle; DESIGN.md governs.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically — follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices
before structural decisions; commit at every milestone; patch gaps with
decimal milestones (M52.5), never regenerate this document mid-build.
Project state lives in `BUILDLOG.md`, not chat history — **append an
entry (shipped / deferred / open bugs / decisions) at the end of every
milestone below.**

**This is a Phase 11 spec, so there is no M0.** Before anything else:
read `BUILDLOG.md` end to end and confirm Phase 10's state — M46
through M49 committed, the full suite green, `verify.py` PASS — and
lead with anything logged as an open bug. As of this writing there are
none; the standing awareness items are the kink degeneracy (inherent,
pinned, `verify_prices` the referee), the headless-capture floor
(~500px, an M45 tooling caveat), and the three caveats Phase 10 carried
out (the implied hazard is model-conditional; a roll's quiet branch
believes quiet forever; the planner is still a WORLD planner — which
is this phase's subject).

**The probe-first rule applies, but this phase's danger is DATA rather
than formulation.** The mechanism is small — bounds on columns that
already exist. What is not small is whether the sourced obligations can
be met at all: they ADD constraints to a world whose baseline must
still feed itself (`test_no_shortage_in_the_baseline`) and whose
chokepoints must not saturate undisturbed. A sourced obligation that
makes the baseline short is a FINDING to report, never a number to
soften.

## 1 — What we're building (and why)

Every phase since M23 has been able to say WHY a tonne moves and none
has been able to say why a tonne WAITS in one country rather than
another. Phase 5 gave the world tanks and admitted the model could not
explain why anyone holds stock; Phase 8 gave it fear and M40 measured
the consequence exactly — a cost-minimising world planner insures
COLLECTIVELY, filling whichever tank is cheapest, so japan's own tanks
sit empty at any probability while its insurance sits in china's spare
capacity. Phase 10 closed the QUANTITY question and conceded the
LOCATION, in writing, twice. This phase closes the location: reality's
reserves are national because national LAW makes them so, and that law
is published. With sourced obligations the model can finally answer
"why does japan hold 4.8 Mt of LNG in February?" with a documented
reason instead of a preference nobody can source. Success is specific:
absent obligations are bit-exact; the feasibility screen is measured
and reported per store with its cause; the baseline still feeds itself;
japan's own tanks are re-scored against JODI; and the implied hazard is
re-extracted to see how much of Phase 10's fear the mandate absorbs.
Priorities unchanged: correct LP > honest data > structured products >
map UI.

## 2 — Locked-in design decisions

- **The schema.** A store may carry `obligation`:
  `{"kind": "days_of_cover", "days": D, "basis": "net_imports",
  "src": ...}`. Optional; absent means no obligation and an identical
  LP. (The designed-but-deferred second shape, M52.5 only:
  `{"kind": "fill_fraction", "fraction": F, "by_month": M}`.)
  `days` is strictly positive; unknown `kind`s and unknown `basis`es
  are REJECTED in plain English, so the M52.5 shape cannot arrive by
  accident. The loader computes
  the obligation's LEVEL in Mt and stores it alongside, so the number
  the solver bounds with is inspectable and traceable — never
  re-derived at solve time in two places.
- **`days_of_cover` is against NET IMPORTS, not consumption, and the
  distinction is load-bearing.** Net imports are `consumption -
  production` for that (node, commodity), floored at zero, taken from
  the ANNUAL figures — a statutory reserve is an annual quantity, not
  a monthly one, so the level does NOT breathe with a seasonal
  profile. A net exporter's obligation is therefore vacuous by
  construction, which is correct and is what the IEA's own rule does.
- **How the shape becomes a bound.** `days_of_cover` raises the
  store's FLOOR in every period to the obligation level (composing
  with M23's opening-level floor by `max`, so an obligation weaker
  than the curated floor changes nothing). It adds no ROW — a bound on
  columns that already exist, exactly as M23's boundary rule is.
  (M52.5, if built: `fill_fraction` is a single bound — the level at
  `by_month` at least `fraction x capacity`.)
- **FOUR PLACES CONSTRUCT A STORE, AND ALL FOUR MUST CARRY THE
  FIELD — this is the phase's likeliest silent bug, named before the
  build.** The loader (`world.py:740`) plus THREE in `shock.py`:
  `_evolve`/apply (~740), `_remaining_world` (~1518) and `_head_world`
  (~1880) each rebuild stores field by field. Miss any one and
  surprise, hedge and rolling solves silently DROP every obligation —
  and M54's hazard rider runs THROUGH `solve_rolling`, so the
  backtest itself would measure an unobligated world while reporting
  an obligated one. This is M23's `_evolve` trap (read the scalar,
  reset the shock) in its Phase 11 costume. The M52 invariants must
  include one test per construction site: an obligated store's
  obligation SURVIVES apply(), the stitch, and the hedge's head.
  `World.collapsed()` passes stores by reference into a `periods=1`
  world; a days-of-cover floor is period-free so that is sound, and
  if M52.5 ever lands, `collapsed()` must strip `by_month`
  obligations exactly as it strips profiles. The M30 per-store
  `boundary` field is untouched and composes: a `cycle` store with an
  obligation keeps its year-end closing bound AND gains its floor,
  which is the mechanism by which japan and south_korea — the only
  non-US `cycle` stores, floor zero all year — stop draining
  first-chance. The one column where two bounds land together is a
  cycle store's LAST month (the obligation floor and the year-end
  closing bound compose by `max` there too); the probe measures that
  composition explicitly.
- **`authorize_drawdown` releases an obligation the same way it
  releases a floor**, and that is deliberate: a real release IS a
  temporary suspension of the mandate, which is what the US and the
  IEA actually did in 2022 and 2026. The op is unchanged; what changes
  is only which floor it lowers. The interaction is probed at M51 and
  test-armed at M52.
- **The reductions, test-armed.** (i) No obligation anywhere ≡ today,
  BIT-EXACT, by zero-diff snapshot on the real dataset. (ii) An
  obligation weaker than a store's existing floor changes nothing.
  (iii) An obligation exactly equal to the opening level of a `floor`
  store changes nothing (it is already that store's floor). (iv) A net
  exporter's `days_of_cover` obligation is vacuous. Each is a
  reduction rather than a behaviour, so each is cheap and exact.
- **THE BASELINE INVARIANTS ARE NOT NEGOTIABLE.** After the data
  lands, the undisturbed world must still feed itself (no month
  short), no chokepoint may saturate, and the periodic baseline must
  stay stationary in the sense M24 and M31 established. If a sourced
  obligation breaks any of them, STOP and report which store, which
  obligation, and which of the two causes (physical or curatorial) is
  responsible. The remedy is to carry that store WITHOUT an obligation
  and say so — never to shrink the obligation until it fits.
- **The carrying charge will move, and that is expected.** M24
  measured the carrying charge at 57% of the bill and M31 already
  killed the "it is constant across scenarios" clause. Obligations
  force stock to be held that otherwise would not be, so the bill
  rises; the phase reports the change as the COST OF THE MANDATE, in
  the same register Phase 10 reported the fear premium.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`) — obligations add bounds, not rows, so solve time
should not move measurably and the 3.0 s bar is untouched; Flask on
dedicated port 5087, server-rendered SVG, fully offline; pytest for
invariants; no new dependencies. `tools/build_world.py` gains the
obligation fields; `pypdf` stays a build-time tool for reading source
documents, as it has since M1.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine, with
a `BUILDLOG.md` entry appended and a commit made.

- **M50 — The sourcing pass: the obligations, and the tanks that make
  them enforceable.** Hunt and record, staged in `data/m50_staging/`
  and wired into NOTHING: the IEA 90-day obligation (its exact
  definition — days of WHAT, against WHICH year's net imports — and
  which of this model's nodes are members), the EU gas storage
  regulation (the fraction, the date, what it is a fraction OF), and
  the statutory reserves of japan, south_korea, china and india where
  published. **And the tank capacities**, because an obligation
  without a sourced capacity is unenforceable: M24 set `capacity =
  opening` wherever no size was found, which is exactly why the
  feasibility screen currently fails for european and indian crude.
  Every figure carries its provenance or is labelled recollection on
  its face; failed hunts are recorded so they are not repeated.
  ✅ *Checkpoint: the staging files and a findings memo in
  `DATA_NOTES.md`; the feasibility screen re-run against SOURCED
  capacities and reported per store with its cause. **The stop
  clause, decided at scoping**: a thin haul is fine — two or three
  sourced obligations exercise the mechanism — but if JAPAN's
  obligation cannot be sourced (statutory kind, subject-matched), the
  phase STOPS here for the human, because the M54 retrial is the
  phase's reason to exist and cannot run without it.*
- **M51 — The probe: the obligation on trial, BEFORE the engine.**
  Hand LPs on the M34/M38/M46 toy, extended with an obligated store.
  Measure: the days-of-cover floor as a bound against a hand-built
  expectation; that a
  `cycle` store with a floor STOPS draining first-chance (the
  mechanism the whole phase rests on, on a toy before the world);
  that `authorize_drawdown` lowers an obligation floor exactly as it
  lowers a curated one, including the `from` month biting; the four
  reductions; what an obligation does to the DUALS (a binding floor
  is a bound, so it has a dual — establish that it IS the shadow
  price of the mandate against perturb-and-resolve, because M54(e)
  and the M55 panel will quote it — and does the M17 price identity
  survive?); and the
  interaction with M30's `cycle` closing bound, which is the one place
  two bounds land on the same column.
  ✅ *Checkpoint: probe script in `tools/m51_probe.py`, findings in
  `BUILDLOG.md` and `DATA_NOTES.md`; any identity that fails stops the
  phase for discussion before M52.*
- **M52 — The mechanism.** `obligation` through the store schema,
  loader (validation, level computation, plain-English rejections) and
  solver (bounds, composing with the existing floor by `max` and with
  the cycle closing bound); `Store.obligation_level(...)` as the
  single inspectable accessor so the number on screen is traceable;
  `authorize_drawdown` releasing it. The dataset stays
  obligation-free in this milestone ON PURPOSE — an unchanged dataset
  is what proves the reduction. Invariants land in the same commit:
  all four reductions, the zero-diff snapshot, the rejections, the
  signature pins, `VALID_OPS` still 8.
  ✅ *Checkpoint: `tools/snapshot.py diff` reports ZERO differences
  above 1e-9 against `snapshots/current.json`; full suite green.*
- **M53 — The data: the obligations enter the world.** The sourced
  obligations (and any sourced capacities M50 landed) into
  `data/world.json` via `tools/build_world.py`. Then the invariant
  sweep, which is the milestone's real work: the baseline still feeds
  itself, nothing saturates, the periodic baseline stays stationary,
  and the provenance census is re-run. Report the carrying charge's
  move as the COST OF THE MANDATE and the diff against
  `snapshots/phase1_baseline.json` as this milestone's documentation.
  Stores whose obligation was refused by the feasibility screen are
  listed with their cause.
  ✅ *Checkpoint: full suite green including the baseline invariants;
  the before/after table in `DATA_NOTES.md`; `python -m engine sources`
  re-run and its census recorded.*
- **M54 — The backtest: whose tank held?** `tools/m54_national.py` +
  `snapshots/national_scorecard.json`. (a) THE JAPAN RETRIAL: does the
  model now hold japan's observed 4.694 / 4.803 / 4.894 Mt in JAPAN's
  own tanks, and what does it hold elsewhere — reported together,
  because a bound that binds is not by itself a finding. (b) THE
  HONEST CONTROL: what the obligation does at nodes it does NOT bind,
  so the retrial cannot pass by construction. (c) THE HAZARD RIDER:
  re-run M48's extraction on the obligated world and report whether
  the implied hazard FALLS — how much of Phase 10's fear the mandate
  absorbs — with the same cliff/interval honesty M48 used. (d)
  Sensitivity: the obligation ±20% and the carry ±20%.
  (e) THE SHADOW PRICE OF THE MANDATE: a binding obligation floor is
  a bound, so the solver already prices it — the marginal cost per
  tonne of the last unit of mandated cover, per store, per month.
  Read off the duals (the M51 probe establishes which dual and checks
  it against perturb-and-resolve), reported beside the fear premium
  as its policy twin: Phase 10 priced what DREAD costs, this prices
  what LAW costs. (f) What this does NOT fix, stated: the planner is
  still a single objective, so the obligation is a CONSTRAINT on a
  collective plan rather than a nation choosing for itself; a mandate
  explains the level, not the motive. Direction test pinning the
  earned parts.
  ✅ *Checkpoint: scorecard committed; direction test green; the
  retrial's verdict quotable in one sentence, including if it fails.*
- **M55 — The console: the mandate on screen.** The store panel names
  the obligation (its shape, its level, its source), says whether it
  BINDS this month, and — where it binds — shows the SHADOW PRICE of
  the mandate beside it, in the rent/premium register M15 set (two
  kinds of number, each labelled) — all server-computed in
  `mapview.py` where the tests read it (the M4 rule), never in JS; the store explainer in
  `engine/solve.py` gains the mandate's sentence (the M15 rule, so CLI
  and console cannot drift). No new mode, no restyle; the plate's
  grammar (DESIGN.md) governs, and the alarm ink still prints only in
  shocked states.
  ✅ *Checkpoint: driven in the live browser — an obligated store's
  panel shows its mandate and binding state, matching the CLI to the
  digit; zero console errors; `verify.py --restart` passes; full suite
  passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 12.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M50 findings memo (what
  was found, what was not, and every failed hunt recorded so it is not
  repeated), the M51 probe table, the M53 before/after with the
  carrying charge's move, and the M54 scorecard — plus, in the M8
  treatment, what this model of a national reserve does NOT represent:
  a nation CHOOSING (the objective is still collective; the obligation
  is a constraint on it), the cost of building tankage, obligations
  that change with the year, enforcement failures and derogations, and
  any claim that a modelled national level is a forecast.
- **The obligation is a DATA PRODUCT with provenance**, carried on the
  store, with its computed level stored beside it and reachable
  through one accessor — never re-derived in two places, and never a
  number that exists only on screen.
- **New invariants to encode**: the four reductions (absent, weaker
  than the floor, equal to the opening, net exporter); the zero-diff
  snapshot; loader rejections (non-positive days, unknown kind or
  basis); ONE TEST PER STORE-CONSTRUCTION SITE (an obligation
  survives apply(), `_remaining_world` and `_head_world` — the
  phase's named silent bug); `authorize_drawdown` releasing an
  obligation floor; the
  baseline invariants surviving the data (no shortage, no saturation,
  stationary); `VALID_OPS` still 8; `solve()`'s one-argument
  signature. A tripwire firing is a STOP-and-report, never a band to
  widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 12**: per-nation OBJECTIVES (the competitive-equilibrium
  formulation, considered and rejected at scoping — it stops being one
  LP), rolling PAST the contemplated event and dreading two things at
  once (Phase 10's own stated limits), risk aversion, duration
  surprise and discovery lags, floating storage, the per-buyer
  stop-prices, the six recollection pipeline capacities, and the
  uncapped overland lanes.
