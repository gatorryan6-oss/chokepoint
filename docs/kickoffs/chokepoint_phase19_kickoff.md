# Chokepoint — Claude Code Kickoff Prompt
### Phase 19: Exposure — who actually buys from whom

> **Eight decisions, made when this phase was scoped (2026-12-26), all easy
> to change before the build starts.** The human asked for this phase at
> M85's stop ("close phase 18, scope the exposure phase"). Every structural
> call below is the builder's recommendation, stated as such. If one is
> wrong, say so and this section gets edited.
>
> 1. **THE QUESTION, in one sentence: if the model's japan buys what the
>    real japan buys, does fear fill its tank?** M85 found that the model's
>    japan takes 0.000 Mt of LNG from the Gulf. GIIGNL's 2025 matrix has the
>    real one taking 7.1 Mt of 65.9. The model picks every trade route by
>    cost alone, so it gives japan its nearest suppliers and the Hormuz
>    event never reaches it. Five phases asked why japan does not insure.
>    None checked that japan had anything to insure against.
> 2. **THE MECHANISM ON TRIAL IS A CONTRACT: a minimum flow on a lane.**
>    Real LNG mostly moves on long contracts, not to the cheapest buyer. A
>    lane may carry a `contract` figure (Mt a year); the solver must send at
>    least that much down it. Absent means today's world, bit-exact. This is
>    the smallest change that lets sourced trade data, not cost alone, say
>    who buys from whom. It is DATA on a lane, not a shock: `VALID_OPS`
>    stays 8.
> 3. **A CONTRACT CANNOT OUTLIVE ITS LANE.** If a shock cuts a lane's
>    capacity below its contract, the minimum drops to what the lane can
>    carry (force majeure). Without this every closure scenario becomes
>    infeasible. The probe confirms it on Hormuz before anything is built.
> 4. **THE CONTRACTED SHARE IS SOURCED, AND THE MATRIX IS READ CELL BY
>    CELL.** GIIGNL 2026 p. 11 gives every importer's tonnes from every
>    exporter; p. 12 gives the spot and short-term part of each. Contract =
>    the first minus the second. M85 found the PDF's text extraction drops
>    blank cells, so the columns cannot be trusted from text alone. M86
>    reads the table by position (word coordinates) and checks every row and
>    column against the table's own totals. A row that does not add up is
>    not used. If the table cannot be read reliably, STOP and ask the human
>    to supply it.
> 5. **ONE SOURCE FOR BOTH SIDES OF THE LNG LEDGER, in the same step.**
>    M84 left exports checked against GIIGNL and imports against the EIA,
>    1.4% apart. The matrix's row totals ARE the import side. M86 moves LNG
>    consumption to them, so every contract is a share of a figure from the
>    same page. This is a full data round: scorecards archived, expectations
>    committed first, everything regenerated (about 46 minutes).
> 6. **PROBE BEFORE BUILDING, both forms, predictions first.** M87 puts the
>    contracts on as instrumentation (lower bounds on the solver's own
>    columns; engine untouched) at two strengths: japan's lanes only, and
>    every importer's. It measures what the undisturbed bill becomes, whether
>    the baseline stays fed and unsaturated, how much Gulf LNG japan now
>    takes, and then the question itself: under the hedge at the re-extracted
>    implied fear, what does japan's tank hold and what does capping it cost.
> 7. **THE PRIOR, stated so it can be wrong: probably still a tie.** 7.1 Mt
>    is 11% of japan's supply, and M60 says the precaution can sit in any
>    tank. For the address to become chosen, moving stock to japan in the
>    window must cost something, which needs japan's other lanes to be
>    full or dear. The toy in M85 shows the mechanism can work; the real
>    world may not have the squeeze. A positive cap penalty is the phase's
>    success; zero is its finding.
> 8. **THE FAILURE CLAUSE.** If the contracted world still leaves japan's
>    address a tie, the phase closes at M87 with that sentence, the data
>    round and the import reconciliation kept (they stand on their own), and
>    no engine change. The remaining idea would then be an event that
>    threatens japan's own suppliers, which is a different question and is
>    not smuggled in here.

## 0 — Working agreement (read this first)

The full agreement is in `~/.claude/CLAUDE.md` and the project's
`CLAUDE.md`; both load automatically. Read `BUILDLOG.md` first. Explain each
significant step in a sentence or two; small runnable increments; STOP at
checkpoints; patch gaps with decimal milestones; never rewrite this brief
mid-build. A milestone is done when `tools/run_suite.py` reports a clean
count and `verify.py` passes. The repository is public: fetch before
committing, ask before pushing.

## 1 — What we're building (and why)

A way for the dataset to say who buys LNG from whom, taken from one sourced
trade table, and one experiment that uses it: does a japan that really
depends on the Gulf hold stock against a Gulf shock? Priority order is the
project's own: a correct formulation, honest sourced data, the structured
results, then the screen.

## 2 — Locked-in design decisions

The eight above, plus the standing ones: three commodities; `solve()` takes
one argument; `VALID_OPS` stays 8; absent data means today's world bit-exact,
proved by a zero-difference snapshot; a tie is never read as a preference
(score the cap, never the level); measured figures are read from the
artifact that measured them.

## 3 — Tech stack

Unchanged: Python 3.13 in `.venv`, scipy 1.18.1 (HiGHS), Flask on port
5087. PDF reading with the `pypdf` already installed; verify its
word-position API against the installed version before use.

## 4 — Milestones

- **M86 — The matrix, and one ledger.** Stage GIIGNL's 2025 import matrix
  and its spot table in `data/m86_staging/`, read by position and checked
  against the table's totals. Map to model nodes (the M84 map, extended to
  importers). Move LNG consumption to the matrix's row totals. Archive the
  scorecards, commit `EXPECTATIONS.md`, regenerate, score.
  ✅ *Checkpoint: both sides of the LNG ledger reconcile to one table and a
  test holds them there; the round's record shows what moved.* **STOP.**
- **M87 — The probe.** `tools/m87_probe.py`, `snapshots/exposure_probe.json`.
  Expectations and a hand-worked toy committed first. Contracts as lower
  bounds, japan-only and world-wide, with the force-majeure rule. Baseline
  health; japan's Gulf share; the hedge at the implied fear; cap penalty on
  japan's tank; the four-way cost split.
  ✅ *Checkpoint: a table I can read, and a plain verdict: chosen or tie.*
  **STOP for the human's choice.**
- **M88 — The mechanism (only if M87's verdict is "chosen").** `contract` on
  a lane in the loader and solver; `apply()` carries it and caps it at
  capacity; absent ≡ today, zero snapshot differences; invariant tests.
  ✅ *Checkpoint: `python -m engine.solve` shows japan's Gulf lane carrying
  its contract.*
- **M89 — The data and the re-run (provisional).** Contracts written into
  the dataset for every sourced cell; full regeneration; what moved.
- **M90 — On screen (provisional).** A contracted lane says so in its panel.

**STOP at the end of this phase and wait for confirmation.**

## 5 — Notes / data products

`data/m86_staging/giignl_matrix.json` (every cell, its page, the row and
column checks); `snapshots/exposure_probe.json`; if built, `contract` as a
lane field with a clean accessor and the per-lane contracted and spot
tonnes in the solution's flow records, added beside the locked shapes.
