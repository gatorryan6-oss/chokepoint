# M101 probe: the canal tolls. Predictions, committed before the probe exists.

2026-12-31. The human chose (a): charge the published toll on every lane
through Suez and through Panama, each cargo at its own rate, probed first.

The tolls are in `tolls.json` beside this file (`tools/m101_tolls.py`).
Laden, dollars a tonne: Suez crude 3.99, grain 4.50, LNG 11.67; Panama crude
4.10, grain 3.27, LNG 9.01.

The world probed is M100's `all_sumed` (every M100 choice in). Five toll
settings:

- **none**: M100's world, no toll.
- **laden**: the laden toll at both canals; SUMED charged the canal's crude toll.
- **sumed_free**: the same, SUMED charged nothing.
- **round_trip**: the cargo also pays for the empty ship's return; SUMED at
  the laden canal toll.
- **suez_only**: laden toll at Suez, Panama free.

Runs: the ordinary year, `hormuz_closed`, `hormuz_2026_timed`, `suez_closed`,
`black_sea_grain_closed`, `spr_2022`.

A tie is 1e-6 of the bill. "Yanbu" is crude through the Saudi pipe. The real
2025 figure is 37.8 Mt (`hunt.json`).

## Predictions

1. **laden, ordinary year: Yanbu carries between 20 and 60 Mt.**
2. **laden, ordinary year: nobody is short, none of the six straits is full
   in any month, and no oil or gas price is negative.**
3. **laden: `hormuz_closed` strands the same tonnes as with no toll**, each
   cargo within 0.5 Mt of 399.3 / 35.2 / 29.2.
4. **laden: `hormuz_2026_timed`, `suez_closed`, `black_sea_grain_closed` and
   `spr_2022` each strand what they strand with no toll**, within 0.5 Mt.
5. **laden, ordinary year: the bill rises by less than 2%.**
6. **laden, ordinary year: Panama carries fewer tonnes than with no toll, but
   more than half as many.**
7. **laden, ordinary year: LNG through Suez does not rise.**
8. **sumed_free, ordinary year: Yanbu carries more than 100 Mt.** A free pipe
   beside a tolled canal is the cheap way round the toll.
9. **round_trip, ordinary year: Yanbu carries less than under laden, and
   nobody is short.**
10. **laden against none, ordinary year: no determinate annual price moves by
    more than 12** (the largest toll is 11.67).
11. **suez_only against laden, ordinary year: Yanbu is the same within 1 Mt.**
    Panama's toll is a Pacific matter.

## What a miss would mean

1 missing low (under 20) says the toll alone overshoots and something else
holds Saudi crude on the Red Sea route (term contracts, refinery ownership);
missing high says the toll is not the cause. 3 or 4 missing means a toll
changes who goes short, which the first sweep did not see. 8 missing means
SUMED's charge does not matter and need not be argued.
