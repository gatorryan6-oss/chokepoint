# M92 expectations, committed before tools/m92_probe.py exists

Written 2026-12-27. The human chose at M91's stop: probe growers as option
(b), with option (a) beside it. No solve of a seasonal non-US grain world has
been run. Already seen, so NOT predicted: the undisturbed world as it stands
(bill 36,338.40; the US silo path in `snapshots/seasons_scorecard.json`,
errors -3.0 / -10.7 / -28.3 / -1.7% at Mar 1, Jun 1, Sep 1, Dec 1).

## How a grower gets a season

- **Shape.** Each crop's harvest months (`WINDOWS` in `tools/m91_table.py`,
  from the staged calendars), blended by the node's carried tonnes. The stock
  series never shapes a profile.
- **Share.** `phi` of the crop is seasonal, the rest flat: weight =
  phi x harvest + (1 - phi) x 1. The three fully counted growers take phi = 1.
  The four partly counted ones take phi = pile seen / pile needed
  (`growers.json`). India's corn stays flat, so its phi applies to wheat only.
  **phi is an ASSUMPTION**: that the uncounted grain leaves evenly.
- **Silo.** A `cycle` store at $18.8967 a tonne-year. Opening = the counted
  level at 31 December 2025, wheat + corn. Russia: 37.09, the staged
  crop-by-crop total (barley out). Ukraine: 18.7, INFERRED (all grain 20.7
  between the two readings around it x the 0.905 wheat-and-corn share of 1
  March). It REPLACES the node's frozen `carryover` store where one exists
  (Russia 12.0, India 21.8), so nothing is counted twice.
- **Capacity.** The larger of the observed peak and (opening + one month of
  seasonal crop for each month between the end of harvest and 31 December).
  The second leg is an inference: Canada and Kazakhstan publish no November
  reading, so their December figure is not the peak, and a silo exactly full
  on 31 December cannot be drawn in December. World `B_as_read` drops it.

## The worlds

| name | what |
|---|---|
| base | the dataset as it stands |
| A | canada, south_africa, caspian in full |
| B | A plus russia, ukraine, argentina, india in part |
| B_as_read | B with capacity = the observed peak only |
| B_silos_only | B's silos with every new crop left flat (control) |
| C | all eight with phi = 1 and their counted silos |
| D | DIAGNOSTIC: every grower with a calendar (the eight, china, europe_med, australia) in full, each with an invented silo of exactly the size its own harvest needs. Never data |
| base_tight, B_tight | base and B with every non-US crop scaled down alike until world supply exceeds demand by 5 Mt instead of 124.5 |

## What is scored

The US silo at the four reading dates, as M32 scored it; and at each date the
RANGE of levels available at the same bill (lowest and highest level with the
bill held within 0.001). M84's rule: a level read off a tie is not a finding.
A gap is called closed or shrunk only if the whole range says so.

## Two rival causes for the 28% summer gap

- **M32's**: the US silo bridges everyone's harvest. Then D closes it and
  base_tight does not.
- **Mine**: with every other grower flat there is nothing of theirs to
  bridge. The silo is drawn too far because storage costs money and 124.5 Mt
  of spare crop elsewhere can be idled early in the year and called on late.
  Then base_tight closes a good part of it.

## Predictions

1. **A and B are healthy**: nobody short in any month, no chokepoint
   saturated, no grain price below -1e-6.
2. **A barely moves the US silo**: the Sep 1 error changes by under 5 points.
3. **B shrinks the Sep 1 gap but does not close it**: the error lands between
   -25% and -5%.
4. **In B the US level is NOT pinned**: the same-bill range at Sep 1 is wider
   than 10 Mt, because which silo drains first is close to free. In base it is
   under 1 Mt.
5. **C goes short** in at least one month.
6. **D puts the Sep 1 error within 12%.**
7. **base_tight puts the Sep 1 error between -20% and -5%**: the spare crop,
   not the missing harvests, explains a good part of the gap.
8. **B's bill rises by 500 to 2,500**, over 80% of it storage rent.
9. **B_as_read is also fed.** The inferred capacity is not what keeps B alive.

## Instrument checks (a failure means the tool is wrong)

- base reproduces the committed US path to 0.01 Mt.
- every profile averages exactly 1 and is never negative.
- the solver's own level lies inside the range at every date.
- pinning the US silo at the low end of B's Sep 1 range costs under 0.01.
- no world with nobody short has a bill below base minus the storage rent it
  saved (rent and freight must add up to the bill).
- phi = 0 with the silo removed gives base's bill exactly.
