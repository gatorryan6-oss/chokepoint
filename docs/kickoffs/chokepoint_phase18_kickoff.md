# Chokepoint — Claude Code Kickoff Prompt
### Phase 18: The nation as holder — what would actually put stock in Japan's tank

> **Nine decisions, made when this phase was scoped (2026-12-26), all easy
> to change before the build starts.** The human chose this phase from a
> four-option hand ("a, with the data step folded in"). Every structural
> call below is the builder's recommendation, stated as such. If a
> decision is wrong, say so and this section gets edited; nothing below
> survives it unchanged.
>
> 1. **THE QUESTION, in one sentence: what rule makes the model hold LNG
>    in JAPAN'S OWN tanks?** JODI observed 4.803 Mt there at the end of
>    February. The model holds 0.0 at any fear (M40), any renewing fear
>    (M48), any risk weight (M72) and under any rule about where drawn
>    stock may go (M78). Four phases have ended at this wall. Phase 17's
>    close named the only two ideas left: a FLOOR (the nation must hold
>    at least so much) and an IMPORT-ACCESS rule (in a crisis a nation
>    cannot simply buy its way out). This phase puts both on trial with
>    one probe, then stops.
> 2. **DATA FIRST, because both ideas are read off LNG numbers.** Two LNG
>    production figures are still recollections and sit at ranks 4 and 8
>    of the M71 census: north_africa (13.49 Mt) and norway (4.50 Mt).
>    The dataset's own notes say why they stayed recalled: the EIA series
>    cannot separate piped gas from LNG. GIIGNL's 2026 exports table can.
>    M84 reads that table THIS session (re-fetched if the file is not on
>    disk; never quoted from the M71 note, which is a recollection of the
>    artifact), replaces both figures, and re-reconciles.
> 3. **ARGENTINA'S TANK IS ALREADY IN THE DATA, and the project memory
>    says otherwise.** `world.json` carries an argentina LNG store
>    (0.0525 Mt, the Escobar FSRU, GIIGNL 2026); `CLAUDE.md` still says
>    argentina "has no tank" in three places. M84 corrects the memory
>    file with a dated note. It does not touch the data. This is the
>    M62.5 rule again: a statement about the data belongs to the data.
> 4. **THE FLOOR IS ONLY A FINDING IF IT IS SOURCED.** A floor set to
>    JODI's observed 4.803 Mt reproduces 4.803 Mt by construction. That
>    is fitting, not explaining, and the probe labels it so. The honest
>    version needs a real basis: a statute, a ministry target, or a
>    published operating minimum for Japan's LNG stock, fetched this
>    session. The builder's recollection is that Japan has no LNG
>    stockholding law comparable to its oil one, only a small strategic
>    buffer programme; that is UNVERIFIED training memory and may not be
>    written anywhere as fact. The probe therefore measures three floors
>    side by side: the sourced one if the hunt lands, the observed level
>    (labelled "by construction"), and equal months of cover (M62's
>    twin). For each: the cost against the same question without the
>    floor, taken apart M62's four ways (shortage, carry, freight,
>    relay), closing to the total.
> 5. **THE IMPORT-ACCESS RULE, defined before it is measured.** In the
>    shocked months, each LNG importer's inflow may not exceed `k` times
>    its own baseline inflow for that month. In plain words: in a crisis
>    nobody can grab more cargoes than they normally take, times a
>    margin. With the rule, a nation that loses Hormuz cargoes cannot
>    replace them from the spot market beyond `k`, and cannot be topped
>    up from another nation's tank either (that would also be inflow).
>    So the only cover for its own shortfall is stock already inside its
>    own border. The margin `k` stands for the share of trade that is
>    spot rather than contracted; GIIGNL publishes that share and M85
>    reads it from the fetched document. The probe sweeps `k` across
>    1.0, the sourced value, 1.5 and "no rule".
> 6. **THE PROBE MEASURES THE SPEC'S FORM AND THE STRONGEST FORM (the
>    Phase 17 rule).** For the import rule the strongest form is `k` =
>    1.0 on every importer in every shocked month. For the floor it is
>    the observed level held all year. A toy world is solved by hand
>    first, so the real-world result has something to be checked against.
>    Everything is instrumentation inside `tools/m85_probe.py`. The
>    engine is not touched before the stop: `VALID_OPS` stays 8, `solve()`
>    keeps one argument.
> 7. **THE PREDICTIONS, committed in git before the first number is
>    read.** (i) Under the import rule the address becomes DETERMINATE:
>    capping japan's tank at zero costs more than zero for the first
>    time in this project. (ii) The floor leaves it a TIE in the hedged
>    world wherever the floor does not bind, and costs supply where it
>    does (M62's finding). (iii) The REVERSED prediction is committed
>    beside them: the import rule also leaves a tie, because the planner
>    pre-ships to japan in the months before the window and that is
>    inflow in an unruled month. Whichever holds, the probe scores
>    itself from its own run.
> 8. **THE FAILURE CLAUSE, binding at the stop.** If neither instrument
>    makes the address determinate with a sourced parameter, the phase
>    CLOSES AT THE FINDING. No engine milestone is built to rescue a
>    prediction. The finding would then read: japan's stock is explained
>    by nothing this model can represent without being told the answer,
>    and that sentence goes into the README's list of what the model
>    does not represent.
> 9. **TRIPWIRES, STOP-AND-REPORT, never a band to widen.** The baseline
>    feeds itself and nothing saturates after the data step. LNG
>    reconciles to `eia_lng_2025`'s world total within 0.5% on both
>    sides. The strait identity (81.327 Mt) holds. M61's guard keeps
>    measuring the unruled world and must still read 0.0. The README's
>    quoted figures are re-read from the scorecards if the data step
>    moves any of them (the M82 test will fail until they are).

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` on this
machine and loads automatically; follow it. The load-bearing points:
explain each significant step in one or two plain-English sentences
before doing it; build in small runnable increments; STOP at phase
checkpoints and wait for confirmation; offer plain-English choices as a
lettered list in chat; commit at every milestone; patch gaps with
decimal milestones (M84.5), never regenerate this document mid-build.

**Read `BUILDLOG.md` first**, confirm the scaffolding exists, and lead
with any open bugs logged there. Then read `CLAUDE.md` sections M60 to
M62 and M76 to M78: this phase starts where they stopped.

Three operating rules that are new or have bitten recently:

- **The repository is PUBLIC.** Commit locally at every milestone. A
  push publishes, so ask before each one. `git fetch` before committing:
  the human edits on GitHub too.
- **Run everything under `.venv\Scripts\python.exe`.** Never edit the
  tree while the suite runs. Count the suite by script, never by eye.
- **Regenerate in dependency order**: `m40_fear` before `m62_ownership`
  and `m60_probe`; `m60_probe` before `m61_locations`; `m40_fear` before
  `m74_risk`.

## 1 — What we're building (and why)

A small data correction, then one probe that tests the last two
explanations for the model's oldest miss: Japan's LNG tanks are full in
reality and empty in the model. The priority is an honest answer over a
matching number. A rule that reproduces 4.803 Mt because it was told
4.803 Mt is not a result, and the phase is designed so that case is
labelled rather than celebrated.

## 2 — Locked-in design decisions

The nine decisions above. In short: data first; the memory file
corrected about argentina; a floor counts only if sourced; the import
rule is `inflow <= k x baseline inflow` in shocked months with `k` read
from GIIGNL; both forms measured; predictions committed first; the
failure clause binds; the engine is untouched until the human chooses.

## 3 — Tech stack

Unchanged: Python 3.13, scipy 1.18.1 (HiGHS), Flask on port 5087. One
addition, proposed for M84: `tools/run_suite.py`, the parallel test
runner that M83 used from a scratch folder. It splits the suite into
eight independent parts and prints script-counted totals. It finished
in a few minutes where the serial suite takes about twenty-five.

## 4 — Milestones

Build in order. A milestone is done only when
`.venv\Scripts\python.exe verify.py` and
`.venv\Scripts\python.exe -m pytest tests/test_invariants.py -q` pass on
this machine, the full suite is green, and `BUILDLOG.md` has its entry.

- **M84 — The data step and the housekeeping.**
  Read GIIGNL 2026's exports table and replace the north_africa and
  norway LNG production figures, each with its page, its table name and
  the original unit. Re-reconcile LNG on both sides; if the balance
  leaves the 0.5% band, STOP and report rather than adjusting anything
  else. Regenerate the scorecards in dependency order and extend
  `hardening_scorecard.json` with before/after rows and an expectation
  per row, as M71 did. Correct `CLAUDE.md` about argentina's tank and
  `BUILDLOG.md`'s "not pushed" line with dated notes. Promote the
  parallel runner into `tools/run_suite.py` and prove it runs the same
  set of tests as the serial suite (same count, by script).
  ✅ *Checkpoint: `python -m engine sources` shows both figures sourced;
  the baseline is fed, unsaturated and reconciled; I can run the whole
  suite with one command in a few minutes.*

- **M85 — The probe (STOP).**
  `tools/m85_probe.py` and `snapshots/holder_probe.json`. Commit the
  expectations file first, alone, so git shows it predates the run.
  Hunt the two sourced parameters (a basis for a Japanese LNG floor;
  GIIGNL's spot share for `k`) and record plainly which landed. Solve
  the toy by hand, then the real world: three floors and four values of
  `k`, under foresight and under the hedge at the implied fear read
  from `fear_scorecard.json`. For every cell report: what japan's own
  tank holds at the seam, the world LNG seam total, the cost against
  the unruled twin in M62's four parts, the cap penalty on japan's tank
  (M72's instrument; zero means still a tie), and whether the
  undisturbed baseline is changed by the rule at all. Keep each
  measuring run to about a minute where the solve allows; say so where
  it does not.
  ✅ *Checkpoint: I can read one table that says, for each rule, whether
  Japan's tank fills, whether that was chosen or told, and what it
  costs.*

  **STOP here.** Offer the lettered choices the table supports. The
  expected hand: (a) build the surviving rule as per-node data with a
  backtest and a console row; (b) close at the finding per decision 8;
  (c) something the probe turned up that this brief did not foresee.

- **M86 to M88 — PROVISIONAL, and only if the human chooses (a).**
  M86 the mechanism (loader field, solver rows, every store- or
  node-construction site carrying it, default off and bit-exact by
  snapshot); M87 the backtest (the implied fear re-extracted against
  JAPAN'S OWN tank, the original M40 question, quoted beside today's
  figure with the honesty clause, plus carry and window sensitivities);
  M88 the console row and a live drive to the digit. These are
  sketches. They get written properly as a patch to this section after
  the stop, when it is known which rule survived and in what form.

**STOP at the end of this phase and wait for my confirmation before
Phase 19.**

## 5 — Notes / data products

- `snapshots/holder_probe.json` holds every cell of the probe, the
  expectations and their scores, and the two sourced parameters with
  the documents they came from. It gets a direction test only if the
  phase goes on to M87; if the phase closes at M85 the build log says
  so by name (the M64 lesson: a record with no test goes stale in
  place).
- The implied fear is read from `fear_scorecard.json`, never typed.
- Study items: the queue in `~/.claude/STUDY.md` is at its cap of 35,
  and Phase 17's items are still waiting. At the phase end propose
  specific prunes before adding two or three new ones.
- Still deferred, not in this phase: the grain consumption figures for
  iraq, uae, kuwait and qatar; the rolling hazard's sensitivity to the
  switchable value; the mistake's own cost on screen; a colour-blind
  cue for "changes only"; a cross-platform `verify.py --restart`.
