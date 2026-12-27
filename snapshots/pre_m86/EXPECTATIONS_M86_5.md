# M86.5 expectations, written BEFORE the regeneration on the netted ledger

2026-12-26. M86's first cut (imports moved to GIIGNL's matrix, nothing else)
was regenerated and scored 10 of 15; that record is kept beside this file as
`naive_ledger_hardening.json`. It was never committed as the world, because
it left the modelled exporters 26.2 Mt of supply with no buyer, an accident
of who the model leaves out. The human chose to fix the supply side.

## The change (tools/m86_net.py -> data/m86_staging/giignl_net.json)

Both sides are netted cell by cell from the same matrix:

- demand = a node's imports less what it bought from exporters left out
- production = what a node sold to modelled importers + its spare capacity
- spare = ceiling - 2025 exports; ceiling = best of 2024 and 2025
  (observed_peak) or, where trains started in 2025, 2025 exports plus those
  trains, capped at nominal capacity in service at the end of 2025 (nominal)

| | M84 world | naive M86 | M86.5 |
|---|---:|---:|---:|
| modelled LNG demand | 380.5 | 371.9 | 347.9 |
| modelled LNG supply | 398.1 | 398.1 | 374.9 |
| slack | 17.6 | 26.2 | 27.0 |
| of which sourced spare capacity | none | none | 26.2 |

Spare by node: canada 12.3, australia 3.7, russia 2.6, north_africa 2.5,
norway 2.1, united_states 1.1, southeast_asia 1.0, uae 0.9; qatar, oman and
west_africa 0.0. Qatar's modelled production falls from 80.5 to 56.6 because
24.1 Mt of its sales went to importers the model leaves out.

That the sourced spare (26.2) equals the naive cut's accidental slack (26.2)
is a COINCIDENCE of two unrelated sums. It is not a validation of either.

## Already seen (so NOT predictions)

- Everything in `naive_ledger_hardening.json` (a neighbouring world: same
  total slack, different demand, different place for the spare).
- The new undisturbed baseline: bill 36,338.40, nothing short, highest
  strait utilisation 0.571 (malacca), japan buys from australia, canada and
  russia and nothing from the Gulf.

## Predictions (against the M84 world archived in this folder)

1. Strait identity: where the ceiling binds, the total through the strait
   is unchanged at 81.327 Mt and its spread across storage worlds stays
   under 1e-9.
2. South Korea's mandate is 9 days of its NETTED demand: about 1.097 Mt
   (from 1.128).
3. Value of foresight, 2026 window: between 26 and 36 Mt (from 40.00; the
   naive cut gave 34.18, and now less Gulf LNG is modelled). It still
   equals the pre-build to 1e-6.
4. Implied fear stays between 0.08 and 0.20 (from 0.1311).
5. Duration asymmetry stays above 10 to 1; 2022 still scores zero unmet.
6. Pooling premium stays positive, between 300 and 900 (from 501.46), and
   its four-way split closes to 1e-6.
7. Rolling hazard moves by less than 0.002 (from 0.0587). M86's prediction
   that it would not move at all was wrong by 0.0006.
8. hormuz_closed unmet FALLS to between 385 and 410 Mt (from 429.57): about
   24 Mt of Gulf LNG is no longer modelled, and there is 9 Mt more spare
   outside the Gulf.
9. The 2022 backtest's LNG shed lands between 8 and 20 Mt (from 29.63),
   BELOW its test's 20 to 40 band, so `test_the_2022_backtest_direction_holds`
   fires. Its band was set on the M84 world's 17.6 Mt of accidental slack.
   A firing is to be read and reported, not re-pinned quietly.
10. japan's address is still a tie in every cell of the M85 probe.
11. Every identity holds (value == pre-build, release residual, premium
    closure, clock) and no finding flips sign.

A row outside its prediction is reported as wrong, not adjusted.
