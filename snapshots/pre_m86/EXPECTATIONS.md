# M86 expectations, written BEFORE any figure in the dataset was changed

2026-12-26. The change: LNG consumption at nine nodes moves from EIA
figures of mixed years to the row totals of GIIGNL 2026's 2025 trade matrix
(`data/m86_staging/giignl_matrix.json`, read by position, every row, region
and grand total checked). Four nodes were already on that table.

| node | before | after |
|---|---:|---:|
| japan | 63.80 | 65.9 |
| south_korea | 45.75 | 48.7 |
| china | 63.71 | 67.0 |
| india | 26.47 | 25.3 |
| southeast_asia | 29.83 | 26.2 |
| europe_nw | 76.00 | 66.9 |
| europe_med | 38.00 | 37.8 |
| united_kingdom | 12.67 | 9.6 |
| north_africa | 8.99 | 9.2 |
| turkey, mexico, brazil, argentina | unchanged | 12.0, 0.4, 1.9, 1.0 |

Modelled LNG demand 380.51 -> 371.9 Mt. Europe's three nodes fall 12.4 Mt
because the EIA's "Europe" total they were split from included Türkiye,
which is its own node: a double count, the M57 pattern again. Asia's four
big buyers rise 6.9 Mt.

Omitted importers, named in the staging file: 55.8 Mt, of which Taiwan 23.5,
Bangladesh 7.0, Kuwait 6.8, Pakistan 6.7. Modelled supply stays 398.1 Mt
(M84), so the slack between modelled supply and modelled demand widens from
17.6 to 26.2 Mt. Stated, not hidden: the buyers this model omits are bigger
than the sellers it omits.

## Already seen (so NOT predictions)

Only the table above and the omitted list. No solve has been run on the
new figures.

## Predictions

1. The undisturbed baseline stays fed and nothing saturates.
2. The undisturbed bill FALLS (8.6 Mt less LNG to move), to between 36,600
   and 36,950 (from 36,955.34).
3. At least one determinate LNG price in the baseline moves by more than
   0.01 (unlike M84: this time demand moved, and it moved between basins).
4. japan still buys nothing from the Gulf in the baseline (cost alone
   still picks its suppliers; that is Phase 19's whole point).
5. Strait identity: the total through the contested strait is unchanged at
   81.327 Mt and its spread across storage worlds stays under 1e-9.
6. South Korea's mandate scales with its demand: 1.128 -> about 1.201 Mt
   (9 days of 48.7).
7. The 2026 window: value of foresight stays between 37 and 44 Mt (from
   40.00) and still equals the pre-build to 1e-6.
8. Implied fear stays between 0.08 and 0.20 (from 0.1311). Direction not
   predicted: Asian demand rose, slack widened; they pull opposite ways.
9. Duration asymmetry stays above 10 to 1 (from 15.7); 2022 still scores
   zero unmet.
10. Pooling premium stays positive, between 350 and 650 (from 501.46), and
    its four-way split still closes to 1e-6.
11. The rolling hazard does not move (0.0587): it is a rent-over-value
    threshold and neither rent nor value changed.
12. hormuz_closed: unmet moves by less than 5 Mt (from 429.57).
13. The 2022 Asian LNG shed moves by less than 3 Mt (from 29.63).
14. Every direction test in the suite still passes after its pins are
    re-read; no finding flips sign.

A row outside its prediction is reported as wrong, not adjusted.
