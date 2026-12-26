# M85 expectations, committed BEFORE the probe's first number

2026-12-26. The probe: `tools/m85_probe.py`. Two instruments on trial for
japan's LNG tank, on the sourced 2026 Hormuz window (months 3 to 6), under
foresight and under the hedge at the implied fear (read from
`snapshots/fear_scorecard.json`).

## What I looked at before writing this (so it is not blind)

- The undisturbed baseline's LNG lanes. japan's supply in the model is
  australia 42.8, russia 19.2, canada 1.8 Mt. **None of it crosses Hormuz.**
  china (qatar 48.0), india (qatar 9.9, oman 11.5, uae 5.1), europe_med
  (qatar 9.8) and south_korea (qatar 8.8) are the Gulf-fed importers.
- GIIGNL 2026's trade matrix (PDF p.11, the Japan row; its subtotals add
  up: Atlantic 5.6 + Middle East 7.1 + Pacific 52.8 + re-exports 0.4 =
  65.9). **Real japan took 7.1 Mt, 10.8%, from the Middle East in 2025**,
  and 18.7 Mt (28%) on spot and short-term terms (p.12).
- M60's committed result: under FORESIGHT, forcing japan to hold up to
  6.93 Mt at the seam costs nothing.
- Nothing from the probe itself. The toy below was worked by hand first.

## The instruments, defined before they are measured

- FLOOR(L): japan's LNG tank must close month 2 (the seam) at L or more.
  Three levels: **0.07 Mt** (the only government instrument found: the
  Strategic Buffer LNG programme, one cargo of about 70,000 t a month;
  Reuters 2025-11-06 and S&P Global 2023-11-28, both read in full; japan
  "to date has only had commercial stocks for LNG"), **equal cover** (its
  M62 share of the pooled pre-build) and **4.803 Mt** (the observed level:
  reproduces itself BY CONSTRUCTION and is labelled so).
- NODE RULE(k), the brief's form: in the shocked months each importer's
  total LNG inflow <= k x its own baseline inflow that month.
- LANE RULE(s), the strongest form: in the shocked months each LNG lane
  into an importer carries <= its baseline flow that month + s x the
  importer's baseline inflow that month. s = 0 is a world of contracts
  only. Sourced s: 0.35 ("35% of total trade imported on a spot basis",
  GIIGNL 2026 p.3) and 0.427 (spot and short-term, 182.6 of 427.9 MT,
  p.12: contracts of four years or less).
- CAP: japan's tank closes month 2 at zero. A restriction, so a penalty
  of 0.0 is a tie and a positive penalty means the address was chosen.

## The toy, by hand

X exports up to 16 a month; G (behind a strait) up to 6. J and C each
consume 10 a month. Baseline: J takes 6 from G and 4 from X; C takes 10
from X. Freight 1 on every lane, carry 0.1 a tonne-month, penalty 100,
tanks at J and C. Month 3 of 3 closes G to J.

- Pooled: X has 2 a month to spare, so 4 are pre-built (2 at the end of
  month 1, 4 at the end of month 2: carry 0.6) and month 3 is fed.
  **60.6.** J's tank or C's: a tie. Capping J's tank costs **0.0**.
- NODE RULE k = 1: J's inflow in month 3 may be 10, as in the baseline.
  Identical to pooled: **60.6**, still a tie. **Inert.**
- LANE RULE s = 0: X to J may carry only its baseline 4 in month 3, so J
  must live off its own tank. Only 4 can be pre-built: J is 2 short.
  Freight 58 + carry 0.6 + 200 = **258.6**. Capping J's tank leaves J 6
  short: 54 + 600 = **654.0**. Cap penalty **395.4: determinate.**

## Predictions for the real world

1. THE BRIEF'S PREDICTION (decision 7 i), kept on the record: under the
   import rule japan's address becomes determinate (cap penalty > 0).
2. **MY PREDICTION, having seen where japan's LNG comes from: it does
   not.** Under the LANE RULE at s = 0 japan keeps its australian and
   russian lanes and loses nothing, so it has no shortfall to insure:
   **japan's cap penalty stays 0.0 and its tank holds under 0.5 Mt**. The
   rule PROTECTS japan. The importers whose tanks fill by choice are the
   Gulf-fed ones: at s = 0, china or india or europe_med holds more than
   1 Mt at the seam under foresight.
3. NODE RULE: japan's cap penalty is 0.0 at every k. The rule costs under
   1% of the shocked bill at k = 1 and nothing at k = 1.35 and 1.5.
4. LANE RULE at s = 0 costs SUPPLY: unmet demand in the window rises
   against the pooled twin, by more than 5 Mt.
5. LANE RULE at the sourced s (0.35, 0.427): much weaker than s = 0. The
   extra unmet is under a third of the s = 0 figure.
6. FLOORS under foresight: all three cost under 1e-6 and leave the world
   seam total unchanged (M60 again).
7. FLOORS under the hedge: 0.07 and equal cover cost under 1.0 (the world
   holds that much anyway and where is a tie). 4.803 costs MORE than
   zero, because south_korea's mandate and others' cycle stock cannot move
   into japan, so the world must hold extra; I guess between 20 and 300.
8. Under the hedge with the LANE RULE at s = 0, japan's tank still holds
   under 0.5 Mt at the implied fear.

If 2 holds, the failure clause (decision 8) is in play for the import
rule: it does not explain japan. A row outside its prediction is reported
as wrong.
