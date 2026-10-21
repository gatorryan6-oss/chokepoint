# M70 — expectations, written BEFORE any scorecard is regenerated

The M58/M65/M67 rule: say what each instrument should do under the new
data before reading its number, so the re-run can be scored rather than
narrated. The archived scorecards in this folder are the pre-M70 record;
M71 scores every row below against the regenerated files.

What M70 changed in the world (measured on the baseline, 2026-10-21):
bill 36,356.26 → 37,116.54 (+760.28 = carry +468.46, freight +291.82);
the crude core 1,000 → 1,096.6 (moves nothing in the baseline, measured
gap 0.0); nine crude production figures sourced (UK 34.86 → 28.83, india
34.86 → 28.93, europe_med 9.96 → 4.71, norway 89.63 → 92.52, australia
14.94 → 12.25, turkey 4.98 → 6.22, ukraine 2.49 → 1.54, qatar ±0,
argentina ±0.3); four LNG consumption figures (turkey 12.0, brazil 1.9,
mexico 0.4, argentina 1.0); argentina's 0.0525 Mt tank; europe_nw /
europe_med LNG openings 0.7257 / 1.3152 (floor, frozen); the four
overland shares (caspian__china 28 → 1.12, caspian__europe_med 37.3 →
19.28, caspian__turkey 5 → 1.9, russia__china 43.9 → 5.27). 165 Mt
rerouted gross: Caspian crude goes by BTC to Ceyhan and on by tanker to
Mediterranean Europe (turkey relays 20.6 Mt); Russian grain leaves the
China rail lane (27.8 → 4.9) and the world's grain re-sorts.

| instrument (file) | the quotable figure, pre-M70 | expectation under the new data |
|---|---|---|
| `current.json` | bill 36,356.2599 | 37,116.5441, measured; no expectation needed |
| `spr_2022_scorecard` | the LP draws 100% of the authorisation, peaks in month 3; unmet 0.0 either way | UNCHANGED in kind: still 100%, still month 3, still no gap — a no-scarcity event; the bill shifts by the baseline's +760 |
| `hormuz_2026_scorecard` | strait total 81.327 Mt at utilisation 1.0 in every storage world; the twin's gap and what storage bridges | the 81.327 ceiling identity HOLDS (physics); the LNG bridging share may move by a few % because the European tanks now hold frozen stock (less free headroom: nw 1.30, med 0.87 Mt) — the frozen floors bridge NOTHING themselves |
| `foresight_scorecard` | value of foresight = the pre-build, 39.2191 Mt tonne for tonne; unmet 0 / 7.37 / 31.59 at a = 1/2/3 | the identity (value == pre-build) holds to 1e-6; the quantities move by under 1 Mt — the crude channel's logistics are unchanged and the LNG seam of 12.537 still fits in the spare tanks (china 11.8 alone) |
| `fear_scorecard` | implied fear p = 0.17358 | within 0.17358 ± 0.01; the extraction is an LNG-channel quantity and the LNG world moved by 0.31 Mt net |
| `duration_scorecard` | one month too short 6,869.99 (12.31 Mt unmet), one month too long 299.05; asymmetry 23:1; 2022 scores zero | 2022 still ZERO (largest regret < 5); 2026's too-short regret moves — the console already reads 47,507.4 at belief 5 against 45,581.6 — but stays > 10× the too-long regret; the bracket holds in every cell |
| `national_scorecard` (M54) | korea's mandate costs 89.8595 and binds in 11 months | unchanged to the second decimal (gas-local; M58 measured it immune to a crude re-curation) |
| `national_ownership_scorecard` (M62) | pooling premium 514.76 (1.33% of the bill), S* = 10.1286 | premium within ±10% — LNG-only, and europe_nw's tank (the S* binder) now opens at 0.73 of its 2.03, so the equal-cover frontier moves: S* FALLS |
| `location_determinacy` (M61) | pinning japan costs exactly 0.0; ten of twelve LNG tanks are ties | japan still 0.0 (the tie is structural); the european stores' basis may change from `tie` to `physics` or `cost` because their floors now hold stock — ONE expectation I am unsure of, said so |
| `location_trial` (M60) | the four-row trial; japan pin 0.0 | row (a) still 0.0e+00 |
| `clock_neutrality` (M64) | flat-world identity gap 9.8e-11; cycle stores +249.81, seasons −69.28, total +180.53 | the identity still holds (< 1e-9); the two named terms change magnitude but keep their SIGNS (cycle +, seasons −) |
| `leverage_census` | 77 leaves, 19 inert, 6 unperturbable; top = the crude core ×31 at 18,491 | 33 leaves; the crude core and the nine production figures GONE from the list (sourced); the LNG switchable ×4 group (4,059.66) now tops it; norway's leaf gone |
| `seasons_scorecard` (M32) | the US grain cycle troughs in month 8, amplitude ratio 1.088 | trough month UNCHANGED (8); amplitude within ±3% — the grain re-sort touches the silo's neighbours, not its calendar |
| `rolling_scorecard` (M48) | implied hazard 0.0593 | within ±0.005 |

Written 2026-10-21, before `tools/m70_regenerate` was run.
