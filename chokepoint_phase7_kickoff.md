# Chokepoint — Claude Code Kickoff Prompt
### Phase 7: The surprise — what knowing is worth

> **Five decisions, made when this phase was scoped (2026-08-27), all
> easy to change before the build starts.** The human chose the phase's
> subject ("let's work on a myopic/no-foresight comparison mode"); the
> shape below is the recommended way to build it. If any decision is
> wrong, say so and this section gets edited — nothing below survives it
> unchanged.
>
> 1. **The mode is a SURPRISE solve, not a myopic one, and the
>    distinction is the phase's core honesty.** Pure month-by-month
>    myopia kills storage by construction — storage only pays against a
>    future, so a world that cannot see next month lets the harvest rot
>    in September and starves in April, and the Phase 5 spec rightly
>    rejected it ("storage draw would need a hand-written policy rule,
>    which is the economics bolted on"). The honest split: **the
>    CALENDAR is known to everyone — harvests and winters are what a
>    calendar is — but the SHOCK is not.** The world plans optimally
>    against the seasonal year it believes in, and re-plans from the
>    month the shock is ANNOUNCED. What Phase 6's window sweep measured
>    as "warning time" (damage saturating at four foreseen lead months)
>    becomes a real axis: foreseen by whom, from when.
> 2. **The mechanism is a STITCHED pair of the existing solves — no new
>    LP, no policy rule.** Stage 1: solve the believed (baseline) world;
>    commit its months up to the announcement. Stage 2: re-solve the
>    REMAINING horizon on the shocked world, opening every store at the
>    level the believed path left behind. Both stages are pure cost
>    minimisation; only the information set changes between them. Two
>    theorems fall out of the construction and become invariants: the
>    stitched plan is feasible for the full-foresight LP, so **surprise
>    can never be cheaper than foresight**; and by the same argument
>    **earlier news never hurts** (cost is monotone in the announcement
>    month). Two reductions get test-pinned: announced at month 1 IS
>    perfect foresight (bit-exact), and a surprise that never comes
>    changes nothing (perfect-foresight plans are time-consistent — the
>    tail of the optimal plan is optimal for the tail problem — so the
>    no-shock stitch must reproduce the baseline within tie-break
>    tolerance; ties may re-break, freight_delta 0, the M18 rule).
> 3. **It lives in the engine, beside apply() — and solve() is not
>    touched.** A new function (`solve_surprise(world, scenario,
>    announced)`) in `engine/shock.py`, where scenario composition
>    already lives; `solve()` keeps taking exactly one argument and its
>    enforcing test survives verbatim; `VALID_OPS` stays 8 (the
>    announcement month is a parameter of the QUESTION, not an op — a
>    scenario-file `announced` field is a decision DEFERRED until M36's
>    sourced announcement dates show it earns one). The CLI gains
>    `--announced N` on `python -m engine.shock`.
> 4. **v1 models ONE belief switch, announced no later than onset.**
>    The world learns the whole truth — the shock, its duration, any
>    authorisation — at one month `a`, with `a <= the first shocked
>    month` (the physics binds regardless of belief, so a shock
>    discovered AFTER it starts needs stage 1 to carry constraints the
>    believed world lacks — discovery lags are out of scope, stated).
>    What v1 deliberately does NOT model, said in the spec so nobody
>    expects it: probabilities, hedging, precautionary demand. **The
>    M32 winter-tanks divergence will NOT close in this phase** — a
>    surprise-capable world still holds nothing for fear, because fear
>    needs risk, and risk (stochastic programming) is Phase 8
>    territory. This phase prices the absence of foresight ex post; it
>    cannot price the fear of it ex ante.
> 5. **The backtest separates warning time from the season, and the
>    console gets the minimal control.** M36 re-runs the 2026 Hormuz
>    window with announcement swept from "start of year" to "the moment
>    it starts" — the value-of-foresight curve, cleanly separating what
>    M32's sweep conflated (lead time vs landing month) — and re-runs
>    the 2022 release under its SOURCED announcement calendar (the DOE
>    announcement dates are already in `doe_spr_history`). M37 puts one
>    control on the shock console ("the world learns: from the start /
>    N months early / when it starts"), a SURPRISE badge on the
>    readout, and the amended FORESIGHT_EXPLAINER. No restyle — the
>    visual redesign stays deferred, eighth phase running.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this machine
and loads automatically — follow it. The load-bearing points: explain each
significant step in one or two plain-English sentences before doing it;
build in small runnable increments; STOP at phase checkpoints and wait for
confirmation; offer plain-English choices before structural decisions;
commit at every milestone; patch gaps with decimal milestones (M35.5),
never regenerate this document mid-build. Project state lives in
`BUILDLOG.md`, not chat history — **append an entry (shipped / deferred /
open bugs / decisions) at the end of every milestone below.**

**This is a Phase 7 spec, so there is no M0.** Before anything else: read
`BUILDLOG.md` end to end and confirm Phase 6's state — M28 through M33
committed, the full suite green, `verify.py` PASS — and lead with anything
logged as an open bug. As of this writing there are none; the standing
awareness items are the kink degeneracy (inherent, pinned on toys,
`verify_prices` the referee) and the M32 winter-tanks divergence (a
recorded finding with its mechanism pinned — and per decision 4, NOT this
phase's to fix).

**The probe-first rule applies with full force.** M34 is the probe, and
the stitch's index arithmetic — sliced profiles, re-based period ranges,
store bounds across the seam — is exactly the off-by-one country where a
plausible-but-wrong build would pass a casual glance. No engine code
before the probe's identities hold on toys.

## 1 — What we're building (and why)

Phase 6 ended with a caveat pointed at its own best table: the window
sweep priced "warning time", but under perfect foresight all warning is
foreseen warning — the model cannot say what a SURPRISE costs, and every
real chokepoint crisis is some mixture of the two. This phase builds the
instrument that separates them: the same shock, the same physics, solved
under different information — and the difference IS the value of
foresight, measured in tonnes and dollars. The confession M23 wrote into
the model ("everyone knows the shock's duration from the moment it
starts") stops being a fixed assumption and becomes an axis with a knob.
Success is specific: the reductions hold exactly (full warning ≡ today's
model; no shock ≡ no change), the two monotonicity theorems hold on
every scenario anyone writes, and the backtests report what knowing was
worth in 2022 and 2026. Priorities unchanged: correct LP > honest data >
structured products > map UI.

## 2 — Locked-in design decisions

- **The stitch, precisely.** Stage 1 solves the believed world `W` (the
  baseline — under decision 4 nothing of the scenario is believed before
  `a`) and commits months `1..a-1`: their flows, production, shortages,
  and every store's closing level. Stage 2 builds the REMAINING-horizon
  world from `apply(W, scenario)`: `T' = T - a + 1` periods; every
  store opens at its stage-1 closing (times the retain linking the seam
  months, exactly as the one-LP coefficient would); profiles are SLICED
  to months `a..T` and rescaled by `T'/T` so each remaining month's
  quantity is numerically identical to the full LP's (`annual x w_t / T
  == annual x w'_i / T'` — the mean-1 convention deliberately does not
  hold on a stitched world, which is constructed programmatically and
  never touches the loader); period-ranged ops and `authorize_drawdown
  from` months are re-based by `-(a-1)` and clipped. The stitched
  Solution re-bases stage-2 records back to calendar months and carries
  both stages' months side by side; annual aggregates follow the
  standing conversion rule (quantities sum, prices demand-share-weight)
  over the stitched months.
- **Store bounds cross the seam with their YEAR-scale meaning intact,
  and this needs one small engine field.** A `cycle` store's one
  obligation is closing >= ITS OWN opening — the year's opening, not
  the seam's. The stitched store opens at the stage-1 level but its
  closing bound must still reference the original dataset opening, so
  `Store` gains an optional `closing_floor` (default None = today's
  behaviour, `initial`; the loader never reads it from a file; only the
  stitch sets it). A `floor` store's floor is likewise its ORIGINAL
  opening — under decision 4 stage 1 believes no authorisation, so
  every floor store sits frozen at that floor through the seam and the
  two coincide; the probe asserts it rather than assuming it.
- **Prices on a stitched solution are STAGE-LOCAL duals, and the spec
  says so on the record.** There is no single LP whose duals a stitched
  path carries; each month's price is the dual of the stage that
  COMMITTED that month, `price == dual + shortage_bound_dual` holds
  stage-wise term for term, and the annual figure is the demand-share-
  weighted mean of the stitched months exactly as M30 defined it. The
  referee question changes shape: perturbing a committed month must
  perturb it IN ITS OWN STAGE (a stage-1 month's demand bump also
  shifts the seam state stage 2 inherits — the probe measures whether
  `verify_prices`' whole-horizon question still matches the reported
  annual price on stitched solutions, and if the answer is no, the
  HONEST resolution is a stitched-aware referee in the same module,
  never a silently wrong reported price).
- **The two theorems are invariants, armed on every scenario.**
  (i) `solve_surprise(W, S, a).total_cost >= solve(apply(W, S)).
  total_cost` — foresight is never worth negative, because the stitched
  plan is feasible for the full LP (stage-1 months satisfy the shocked
  world's constraints too: the shock has not started before `a`, which
  decision 4 guarantees). (ii) Monotone in `a`: for `a < a'`,
  `cost(a) <= cost(a')` — earlier news never hurts, because the
  later-announced plan is feasible for the earlier-announced problem.
  Both to solver tolerance; a violation is a bug in the stitch, full
  stop.
- **The reductions are the containment pattern, fifth appearance.**
  `a = 1` must return the perfect-foresight answer BIT-EXACT (the
  slice at `a=1` is the identity: `T' = T`, rescale 1, openings
  untouched, `closing_floor` equal to `initial`); a no-shock scenario
  must reproduce the baseline within tie-break tolerance for every `a`
  (time-consistency of the optimal plan; ties may re-break, and the
  test asserts freight-scale equality, not bit-equality, saying why).
- **`solve()` is untouched; the surprise is a question ABOUT a
  scenario.** `solve_surprise` lives in `engine/shock.py` beside
  `plan/apply/diff/verify_prices`; the "solve takes no time argument"
  test survives verbatim, and a new companion pins `solve_surprise`'s
  signature so the announcement stays a parameter of the question
  rather than leaking into world state. `VALID_OPS` stays 8.
- **Diffing a surprise against its foresight twin is the honest
  comparison, and it reuses `diff()` unchanged** — two Solutions in,
  structured delta out. The M36 instrument (`tools/`) composes
  `solve_surprise` at several `a` values against `solve(apply(...))`;
  nothing new in the Diff schema is expected, and if the backtest
  finds it needs a field, that is a decimal milestone, not a rewrite.
- **Solve cost: up to 2x per surprise solve** (two HiGGS pairs instead
  of one; stage 2 is smaller than full). The 3.0 s bar applies to
  `solve()` and is not moved; the surprise CLI reports its own timing
  and the M34 probe measures the real numbers before anything is
  promised.

## 3 — Tech stack

Unchanged, one line each: Python + scipy 1.18.1 (`linprog`,
`method="highs"`); Flask on dedicated port 5087, server-rendered SVG,
fully offline; pytest for invariants; no new dependencies. The stitch is
pure composition of existing engine calls plus world-construction code
in `engine/shock.py`.

## 4 — Milestones

Build in order. Each milestone ends at a runnable checkpoint, and a
milestone is only done when `python verify.py` and
`python -m pytest tests/test_invariants.py -q` pass on my machine, with
a `BUILDLOG.md` entry appended and a commit made.

- **M34 — The probe: the stitch on trial, BEFORE the engine is
  touched.** Hand-built toys through the EXISTING engine API (no new
  code paths yet — the stitch is composed by the probe script itself,
  which is how the design gets validated before it is built). Measure:
  the `a=1` reduction bit-exact on a seasonal toy; the no-shock
  time-consistency reduction (and HOW ties re-break, so the tolerance
  is a measurement); the seam arithmetic on a cycle store (harvest toy:
  surprise mid-lean-season must draw the silo exactly as the full LP's
  tail would, and the year-end closing bound must still bite at the
  ORIGINAL opening); an authorisation re-based across the seam; the
  two monotonicity theorems across a range of `a` on a shocked toy;
  the stage-local price identity against perturb-and-resolve, and
  whether the whole-horizon referee still matches the reported annual
  price on a stitched solution; solve timing at real dimensions.
  ✅ *Checkpoint: probe script in `tools/m34_probe.py`, findings in
  `BUILDLOG.md` and `DATA_NOTES.md`; any identity that FAILS stops the
  phase for discussion before M35 writes engine code.*
- **M35 — The mechanism.** `solve_surprise(world, scenario, announced)`
  in `engine/shock.py`, built exactly as probed: the sliced-world
  constructor, the `closing_floor` field on Store (default-None,
  loader-ignored, reduction-safe), the stitched Solution with re-based
  period records, plain-English rejections (announced outside `[1, s]`
  where `s` is the first shocked month; announced on a single-period
  world). CLI: `--announced N` on `python -m engine.shock`, printing
  the same report the foresight solve prints plus a SURPRISE header
  naming what was known when. Invariants land in the same commit:
  both reductions, both theorems, the signature pin, `VALID_OPS` 8.
  ✅ *Checkpoint: full suite green; the probe's toy table reproduced
  through the new API to the digit.*
- **M36 — The backtest: what knowing was worth.** The instrument
  (`tools/m36_foresight.py`, scorecard
  `snapshots/foresight_scorecard.json`): (a) the 2026 timed Hormuz
  window with `a` swept 1/2/3 (three months' warning down to none) —
  the value-of-foresight curve, its decomposition against M26's two
  channels (the pre-build channel should die as `a` approaches onset;
  the release channel should survive), and the comparison that
  SEPARATES what M32 conflated: M32's window sweep moved the season
  and the lead together, this holds the season fixed and moves only
  the knowledge. (b) The 2022 release under its sourced announcement
  calendar (`doe_spr_history`: announced March 1, doubled April 7 —
  input-side facts) — and the M25 timing question re-asked under
  surprise, with the expectation STATED IN ADVANCE that the early-dump
  stands (it was carry-driven, and surprise does not change the
  carry; if it moves anyway, that is a finding). (c) Sensitivity:
  carry +/-20% and window length +/-1 month on the headline
  value-of-foresight number; flips recorded queryably. Scorecard in
  `DATA_NOTES.md`; direction test pinning the earned parts and naming
  the unearned.
  ✅ *Checkpoint: scorecard + sensitivity records committed; direction
  test green; the headline number quotable in one sentence.*
- **M37 — The console: the surprise on screen.** One control in the
  console's existing style: "the world learns —" [from the start / N
  months early / when it starts], POSTing `announced` through
  `/api/shock` (which stays a pure stateless pipe — the surprise solve
  is deterministic given its inputs); a SURPRISE badge on the readout
  and the month strip marking the announcement month; the
  FORESIGHT_EXPLAINER amended in `engine/solve.py` so CLI and console
  cannot drift (the M15 rule); `modLabel` untouched (no new op). The
  timeline table stays the CLI's block to the digit. No restyle.
  ✅ *Checkpoint: driven in the live browser — the same Hormuz shock
  under "when it starts" visibly loses its pre-build months and the
  bill moves by the scorecard's number; zero console errors;
  `verify.py --restart` passes; full suite passes.*

**STOP at the end of this phase and wait for my confirmation before
Phase 8.**

## 5 — Notes / data products

- **`DATA_NOTES.md` remains the product**: the M34 probe table, the
  M36 scorecard with the value-of-foresight curve and its like-with-
  like framing (a surprise number may only be compared against its
  same-window foresight twin, never across windows — the M26 rule,
  new axis), and — the M8 treatment — what this mode does NOT
  represent: probabilities, hedging, precautionary stocks (the winter
  divergence stays, by design), discovery lags, asymmetric
  information, gradual news.
- **The stitched Solution is a data product** with the locked shapes:
  annual aggregates keep their meanings, period detail carries a
  `committed_under` marker (which stage knew what), and the scorecard
  stores the sweep queryably.
- **New invariants to encode**: the `a=1` bit-exact reduction; the
  no-shock time-consistency reduction (tolerance measured at M34);
  surprise >= foresight cost on every shipped scenario; announcement
  monotonicity; `solve()`'s signature untouched plus
  `solve_surprise`'s pinned; `VALID_OPS` still 8; every existing
  invariant survives every milestone. A tripwire firing is a
  STOP-and-report, never a band to widen.
- **What this phase deliberately does NOT touch, so the list survives
  to Phase 8**: stochastic risk / precautionary demand (the natural
  Phase 8, and the only thing that can close the winter-tanks
  divergence), duration surprise (the world learns the closure but
  not its length — a clean decimal-milestone extension of the stitch
  if a backtest demands it), discovery lags (announced after onset),
  the visual redesign (deferred since M5, untouched on principle),
  floating storage, the per-buyer stop-prices, the six recollection
  pipeline capacities, and the uncapped overland lanes.
