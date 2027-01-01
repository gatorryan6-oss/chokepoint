# M105 expectations, written BEFORE any scorecard was regenerated

2027-01-01. The change, all of it from staged files:

- every sea lane charges each cargo its own sourced 2025 freight rate per
  1,000 km: oil 1.5917, grain 2.6094, gas 3.037 (from 1.0 for all). Pipelines
  stay at 0.6 and rail at 1.0, both unsourced.
- canal tolls are charged for both passages (loaded and the empty return),
  and gas now pays them: Suez oil 7.11, grain 8.33, gas 21.59; Panama oil
  7.59, grain 6.05, gas 16.66. SUMED pays the canal's crude toll both ways.
- the engine step that makes this possible (`World.lane_costs`, read through
  `solver.lane_cost`) was proved to change nothing on the old dataset first:
  zero snapshot differences, and four shocked bills identical to the last
  digit (`snapshots/pre_m105/pre_engine*.`).

No ledger figure, ceiling, stock or stop-price moves.

## Already seen (so NOT predictions)

From `snapshots/freight_probe.json` and one solve of the wired world: the
ordinary bill is 53,880.94 (from 40,812.63), nobody short, no strait full.
Yanbu ships 25.2 Mt. No gas passes Suez; Panama carries nothing. A closed
Hormuz strands the same 399.3 / 35.2 / 29.2 Mt and bills 444,374.8. The 2026
event, a closed Suez, the Black Sea closure and 2022 strand nobody. Russia's
pipe to China runs full with no shock applied (30.0 Mt). Gas prices rise by
2.7 to 25.7 a tonne.

## Predictions

1. Strait identity: the total through the contested strait has spread under
   1e-9 across the storage worlds whose ceiling binds, and no storage world
   goes short with room left in the strait.
2. South Korea's gas mandate does not move (1.0973 Mt).
3. Implied fear RISES, to between 0.10 and 0.16 (from 0.0994): a stored
   tonne of gas now saves less, because the gas it replaces costs more to
   deliver in an ordinary month. (M76 found it did not move with the
   stop-price, so this may be wrong for the same reason.)
4. The value of foresight on the 2026 window moves by under 2 Mt (from
   48.58): it is set by ceilings and logistics, not by freight.
5. Duration asymmetry stays between 2 and 4 (from 2.81).
6. 2022 scores zero unmet under every belief.
7. The pooling premium RISES, to between 60 and 200 (from 58.7), because it
   is rent and freight and gas freight tripled. It closes to 1e-6.
8. The rolling hazard moves by less than 0.01 (from 0.0607).
9. The 2022 gas shed moves by no more than 1 Mt (from 13.56).
10. japan's address is a tie in all twelve cells of the M85 probe. (Less
    sure than last round: freight differences between tanks have tripled.)
11. The window sweep: months 1-4 stays the worst window, within 3 Mt of
    63.57, and the largest of the others stays under 25.
12. The US release erases its own volume: residual under 1e-3 Mt at every
    announcement month.
13. 2022: the reserve still draws all it is allowed, still peaks in month 3,
    and still nobody is short. (The largest monthly oil price step should
    grow with freight, towards the 1.83 carry; if it passes it, the peak
    moves later, and that would be M25's rule at work, not a fault.)
14. The clock alone is still exact (relative gap under 1e-9).
15. The storage-rent bound on monthly grain prices holds.
16. The foreseen gas pre-build stays between 9 and 14 Mt (from 11.62).
17. The cost of pinning japan's tank under foresight RISES, to between 2 and
    6 (from 1.19): it is freight and relay, and gas freight tripled.
18. No undisturbed price FALLS by more than 0.5.
19. Six of the seven grain silos still beat one that never moves.
20. The US grain silo still troughs in August.
21. A four-month Black Sea closure still strands nobody in any month it
    lands, and its worst case costs under 1% of the bill.

The stop rules (brief, decision 8): if the regenerated baseline goes short,
fills a strait or shows a negative oil or gas price, STOP and report. A
standing finding that goes off trial is restated with its reason in its
test; a pinned figure is read before it is re-pinned.
