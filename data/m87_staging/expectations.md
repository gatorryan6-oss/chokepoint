# M87 expectations, committed before tools/m87_probe.py exists

Written 2026-12-27. The contract table (`contracts.json`, made by
`tools/m87_contracts.py`) is input data and was built first; no solve of a
contracted world has been run.

## The instruments

- **CONTRACT.** On each placed lane the LNG flow in every month is at least
  `contract_mt / 12`. Two strengths: **japan-only** (the seven lanes into
  japan) and **world-wide** (all 43 placed lanes).
- **FORCE MAJEURE**, two forms, in the months a shock cuts a chokepoint on
  the lane. `f` is the smallest ratio of shocked to undisturbed ceiling over
  the lane's chokepoints that month.
  - *suspend* (the brief's form, weakest): if `f < 1` the minimum is zero.
  - *pro rata* (the strongest the logic admits): the minimum is `f x` the
    contract. Contract cargo keeps its share of what the strait still passes.
- **LANE RULE(s)**, M85's, re-based: in the shocked months each LNG lane
  carries at most its flow in the CONTRACTED world's own undisturbed month
  plus `s x` the receiving node's inflow. `s = 0` and `s = 0.35` (GIIGNL's
  spot share). Tried on the world-wide contracted world only.
- **CAP.** japan's tank closes month 2 at zero. Penalty 0.0 is a tie; a
  positive penalty means the address was chosen. This is what is scored.
  Never the level.

Event: `hormuz_2026_timed.json`, foresight and the two-branch hedge at the
committed implied fear (read from `fear_scorecard.json`), and at the fear
re-extracted on the world-wide contracted world.

## The toy, by hand

X makes 16 a month, G makes 6. J and C each need 10 a month. Three months.
G sells only to J and is shut in month 3. Lanes cost 1 a tonne, a tank 0.1 a
tonne-month, a tonne unserved 100. Months 1 and 2 have 22 of supply against
20 of need, so 4 can be put by for month 3, when supply is 16 against 20.

| world | free | J's tank capped | reading |
|---|---|---|---|
| A. no contracts | 60.6 | 60.6 | tie (M85's toy) |
| B. japan-only: G->J >= 6 in months 1-2, suspended in 3 | 60.6 | 60.6 | tie |
| C. world-wide: also X->C >= 10 and X->J >= 4 every month | 60.6 | 456.0 | chosen, 395.4 |
| D. C, plus a relay lane C->J costing 3 a tonne | 60.6 | 72.6 | chosen, 12.0 |

Working. Free, every world: ship 22 + 22 + 16 = 60, and hold 2 then 4 in J's
tank, 0.2 + 0.4 = 0.6. In A and B a capped J loses nothing: C holds the 4
and X sends J its full 10 in month 3. In C, X owes C 10 in month 3, so J can
get only 6 from X and needs 4 of its own; capped, J goes 4 short: 20 + 20 +
16 + 400 = 456. In D, C holds the 4 and relays it: 22 + 22 + 16 + 4 x 3 +
0.6 = 72.6.

**What the toy says:** a contract on the exposed buyer alone changes
nothing. The address becomes chosen only when OTHER buyers' contracts tie up
the spare supply, and then the penalty is whatever the cheapest way round
costs (a relay), up to the shortage price if there is none.

## Predictions for the real world

1. **The contracted baseline stays healthy.** World-wide contracts: nothing
   unserved, no chokepoint saturated, and the bill rises by between 0.3% and
   4%.
2. **Japan-only contracts are cheap**: under 50 on the baseline bill.
3. **Japan takes exactly its contract through the strait and no more.**
   Baseline qatar + uae into japan equals the contracted 2.9 Mt (within
   0.05). Cost alone would send none, so the minimum binds.
4. **CONTRACTS ALONE LEAVE THE ADDRESS A TIE**: every cell, both strengths,
   both force-majeure forms, foresight and hedge, cap penalty under 1e-6 of
   the bill. This is the brief's prior and mine. The reason: about 40% of
   world LNG is spot and 26 Mt is spare, and that free cargo can sail to
   japan as easily as anywhere. Japan loses about 0.24 Mt a month.
5. **Contracts plus the lane rule at s = 0 make the address CHOSEN** under
   foresight (cap penalty above 10) with japan's own tank holding 0.5 Mt or
   more. With real exposure and no way to buy above normal, japan must hold
   its own. This is toy row C or D.
6. **At s = 0.35 it is a tie again.**
7. **A fully foreseen closure still leaves under 1 Mt unserved** with
   world-wide contracts (suspend form).
8. **The re-extracted implied fear moves by less than 0.05** from the
   committed value.

Instrument checks, not predictions (a failure means the tool is wrong):
a contracted world never costs less than its uncontracted twin; pro rata
never costs less than suspend; a cap penalty is never negative; the toy
matches the table above to 1e-6.

## What decides the phase (decision 8 of the brief)

Prediction 4 is the question. If it holds, the contracted world leaves
japan's address a tie and the phase closes here, whatever 5 says. Row 5 is
the strongest form, reported so the finding says what WOULD pin the address.
