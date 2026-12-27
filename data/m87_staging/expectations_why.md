# M87.5 expectations, committed before tools/m87_why.py exists

Written 2026-12-27. M87 found that with world-wide contracts (suspend form)
capping japan's tank costs 0.46 under the hedge at fear 0.164 and exactly
nothing under foresight. The question: why the difference?

## What is already known (from M87's record)

Capped, the hedge's shared months cost 0.77 more, the quiet branch 0.77
less, the event branch 2.06 more. So the whole penalty is in the EVENT
branch (2.83 a year if the event comes). Foresight IS the event for
certain, and there the cap is free. The two differ in one visible thing:
foresight stores 11.6 Mt of LNG before the window, the hedge 5.9.

## The idea on trial: SCARCITY OF STOCK

When stock is plentiful, some of it can sit anywhere at no cost. When the
world holds only a little, each tonne has to sit where it saves the most
freight, and for japan's lost contract cargo that is japan's own tank.

## Two instruments

- **A. The fear sweep.** The hedge at fears 0.05 to 0.99; cap penalty, and
  penalty divided by the fear (the cost if the event comes).
- **B. Foresight on a stock budget.** Foresight with one extra row: the
  world's LNG in store at the end of month 2 may not exceed X. X from the
  free level down to 2 Mt. Cap penalty at each.

## Predictions

1. **B shows the penalty.** At X = 5.852 (what the hedge held) capping
   japan under foresight costs more than 0.5. At the free level it costs
   nothing (already measured).
2. **B is monotone**: a smaller budget never makes the cap cheaper.
3. **A fades at high fear**: penalty divided by fear at 0.99 is under a
   tenth of its value at 0.164.
4. **At fear 0.99 the hedge stores within 1 Mt of foresight's 11.62.**

If 1 fails, scarcity is not the reason and the cause is something in the
hedge itself (the shared months serving two futures). That would be
reported as "not explained".
