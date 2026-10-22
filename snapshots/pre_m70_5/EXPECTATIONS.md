# M70.5 — expectations, written BEFORE any scorecard is regenerated

The M58/M65/M67/M70 rule: say what each instrument should do under the
changed world before reading its number. The archived scorecards in this
folder are the M70 record (the frozen-floor world); M71 scores every
row below against the regenerated files, beside M70's own table in
`snapshots/pre_m70/EXPECTATIONS.md`.

What M70.5 changed in the world (one thing, the human's choice at M70's
stop, 2026-10-21): the two European LNG openings — europe_nw 0.7257 Mt
and europe_med 1.3152 Mt, both sourced from GIE ALSI's gas-day
2025-12-31 reading — are CYCLE stores, not FLOOR stores. Nothing else
moved. Measured on the baseline before anything was regenerated:

- bill 37,116.5441 → **36,942.4004** (−174.1437 = carry −176.0701,
  freight +1.9264); unmet 0.0; no chokepoint saturates (max 0.5942);
  **determinate prices unchanged** (the snapshot diff reports none).
- the two tanks do what japan's and korea's do: europe_nw drains to
  zero in month 1 and rebuilds in months 10–12; europe_med drains to
  zero in month 7 and rebuilds from month 8, touching its 2.18 Mt
  capacity in months 10–11 — M25's lesson (a riskless model holds stock
  only for arbitrage or a bound) showing in two more tanks. 1.3152 Mt
  of US LNG displaces Qatari LNG one-for-one in the annual production
  mix.

The reasoning behind every row: M70's four wrong expectations shared one
cause — 2.04 Mt of frozen European stock sat at the seam and was
COUNTED AS PRECAUTION, and the same 2.04 Mt removed free tankage the
world pre-builds in. A cycle store holds nothing at the seam unless
something pays it to, and its tankage is free again. So the LNG-channel
instruments should return TOWARD their pre-M70 readings, with the
residual being M70's other changes (the +0.31 Mt net LNG demand, the
sourced crude production block, argentina's tank), which the flip does
not touch.

| instrument (file) | the quotable figure at M70 (this folder) | expectation under the cycle world |
|---|---|---|
| `current.json` | bill 37,116.5441 | 36,942.4004, measured above; no expectation needed |
| `fear_scorecard` | implied fear p = 0.05945 (M70); 0.17358 before M70 | **RETURNS to within 0.17358 ± 0.02** — the frozen floors are gone from the seam, so the fear has to buy the whole target again; `where_the_fear_sits` no longer lists europe_med 1.315 / europe_nw 0.726 at the seam in the fearless world. Sensitivity shape intact: carry ±20% moves it, window ±1 month does not |
| `rolling_scorecard` (M48) | implied hazard 0.0463 (M70); 0.0593 before | **fearless baseline back to korea's mandate 1.1281 Mt** in every reading month (the test's premise); implied hazard within 0.0593 ± 0.005 |
| `foresight_scorecard` | value of foresight 37.52 Mt (M70); 31.59 before | the identity (value == pre-build) holds to 1e-6; the quantity **falls back toward 31.59 — within 31.59 ± 2.5** — because the 2.04 Mt of European tankage the pre-build used is free again; 2022 still 0.0000 |
| `hormuz_2026_scorecard` | strait total 81.327 Mt at utilisation 1.0 in every storage world; twin's no-release unmet 8.18 Mt (M70; 0.24 before) | the 81.327 identity HOLDS exactly; **the LNG side of the twin's gap closes back toward 0.24** — the tanks-no-authorisation world bridges the LNG gap again; the CRUDE twin unmet (31.2 at M70) does NOT move — it is the sourced production block's doing |
| `duration_scorecard` | too-short 7,918.95 / too-long 355.96, asymmetry 22:1; 2022 zero | 2022 still ZERO (largest regret < 5); asymmetry stays > 10:1; the too-short regret moves by under 10% (its LNG share can now use free European tankage); the too-long regret moves by under 15% (rent, and two tanks no longer carry frozen stock) |
| `national_ownership_scorecard` (M62) | premium 503.41; S* = 10.1569; japan seam 0.041 (the M70 tripwire) | **japan's seam back to 0.0 within 1e-3** (0.041 was a tie breaking across frozen floors); the confirmation agrees with the NEW fear scorecard by construction (it reads it); premium within ±10% of 503; **S* UNCHANGED to 1e-3** — the frontier is a question about TANK SIZE and demand shares, neither of which the flip touches; still binds first on europe_nw |
| `location_determinacy` (M61) | M61 free_to 6.111 vs M60 bisection 5.984, gap 0.127 (the M70 tripwire); seam census cost 4 / physics 21 / tie 11 | the two instruments **agree within resolution again** (pre-M70 they agreed to 1.4e-04) — stated as the expectation I am LEAST sure of; the frozen floors are the only thing that changed between the agreeing and the disagreeing runs. Baseline still no ties; seam ties 11 → 11–13 (two emptied cycle tanks with room are tie candidates) |
| `location_trial` (M60) | row (a) 0.0e+00; free seam total 14.526 | row (a) still 0.0e+00; **free seam total falls by ~2.04 to 12.5 ± 0.3** (the frozen floors leaving the seam) |
| `clock_neutrality` (M64) | identity 1.1e-10; cycle stores +286.84, seasons −131.07 | identity < 1e-9; the cycle-stores term keeps its sign (+) and GROWS (five movers, not three); seasons keeps its sign (−) |
| `leverage_census` | 33 leaves; top = LNG switchable ×4 (4,078.5) | shape unchanged: 33 leaves, the same top group; magnitudes may move with the shocked worlds' LNG rows |
| `seasons_scorecard` (M32) | trough month 8, amplitude 1.0725 | trough 8; amplitude within ±1% — grain is untouched by the flip |
| `spr_2022_scorecard` | draws 100%, peaks month 3, unmet 0.0 | UNCHANGED in kind; the bill shifts by the baseline's −174 |
| `national_scorecard` (M54) | korea's mandate costs 89.8595, binds in 11 months | unchanged to the second decimal (korea's own tank; gas-local) |
| `severity_sweep_tranched` | the LNG tipping severity | within ±5% — the contest runs on the collapsed world, which strips cycle behaviour; the baseline's LNG mix moved 1.3 Mt |
| `tranche_sensitivity` | NO PRODUCER (the M70 open bug); stale | the first run of a COMMITTED producer, `tools/m70_tranche_sensitivity.py`: 24 cases + the fear-only ladder + both backtests' reference conclusions, in the record's schema. "ALL LNG cores x0.8" replays live by construction. No expectation on the flip set — it is the instrument's first honest run; M57's was zero flips |
| `hardening_scorecard` | M58's record | NOT regenerated by the driver (M70 did not either); it is Phase 12's dated record |

Written 2026-10-21, before the M70.5 regeneration driver was run.
