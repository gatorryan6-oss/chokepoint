# M107 (why the fear fell): predictions, written before the tool exists

Date: 2027-01-02. Phase 24, decision 4. Nothing here has been run. What is
already known, from the two committed records
(`snapshots/pre_m105/fear_scorecard.json`, `snapshots/fear_scorecard.json`):

- implied fear 0.09944 before the freight change, 0.07454 after: a fall of
  0.0249;
- the gas in store with almost no fear (p = 0.001) is 1.0973 Mt in both;
- the stock does not rise smoothly with the fear. It jumps. The implied fear
  is the fear at which the jump that passes 4.803 Mt happens;
- the old and new datasets differ ONLY in the freight a lane charges each
  cargo and in the canal tolls (checked field by field, 2027-01-02).

## The rungs

Each is the OLD world with one thing changed, built in memory:

| rung | what changes |
|---|---|
| `old` | nothing (one rate of 1.0, tolls one way, no gas toll) |
| `gas_rate` | gas sea freight 1.0 -> 3.037 |
| `grain_rate` | grain sea freight 1.0 -> 2.6094 |
| `oil_rate` | oil sea freight 1.0 -> 1.5917 |
| `tolls_both_ways` | oil and grain pay the canal both ways |
| `gas_toll` | gas pays the canals (Suez 21.59, Panama 16.66) |
| `whole` | all five (today's dataset) |

A second path adds them one after another (gas rate, gas toll, grain rate,
oil rate, tolls both ways), so any interaction has a row of its own.

## The two sides of the threshold

For a tank that could hold one more tonne over the end of February:

    N = price in February + one month's rent - price in March if nothing happens
    D = price in March if the event happens - price in March if nothing happens
    the tank is worth filling when  fear >= N / D

All four terms are the solver's own duals (the IN-row dual at the tank's
node; the rent is the store's `carry_cost` / 12). Read at 0.9 times the
implied fear, before the jump, at every gas tank with room.

## A candidate the brief did not name

(A5) *The ordinary year's own month-to-month gas price rise pays part of the
rent, and that rise is a freight difference, so it grows with the gas rate.*
Then N falls when gas freight rises. It is tested on the same rows as A1.

## Predictions

1. CHECK, not a prediction: `old` gives [0.09941, 0.09946] and `whole` gives
   [0.07451, 0.07456]. If either fails the tool is wrong and stops.
2. The gas in store at zero fear is 1.0973 Mt on EVERY rung. **A4 is ruled
   out.**
3. `oil_rate` alone moves the fear by less than 0.002.
4. `grain_rate` alone moves the fear by less than 0.002.
5. `tolls_both_ways` alone moves the fear by less than 0.002. (3 to 5
   together: **A3 is ruled out**, and so is the oil and grain half of A2.)
6. `gas_toll` alone moves the fear by less than 0.005. (**A2 is ruled
   out.**)
7. `gas_rate` alone gives a fear between 0.065 and 0.085: at least 60% of
   the fall.
8. The five single changes add up to the whole fall (-0.0249) within 0.005.
9. On `gas_rate`, at the tank that fills next, **D is SMALLER than on
   `old`**: the event's value of a tonne is capped by the 303.01 stop-price
   of switchable gas, while its ordinary value rises with freight. So **A1
   as the brief wrote it is ruled out**. The fall comes from N: N falls by a
   larger share than D does, because the February-to-March price rise in the
   ordinary year is larger with dear freight (**A5 confirmed**).
10. The formula predicts the jump: at 0.9 times the implied fear, the
    smallest N / D among gas tanks with room is within 0.003 of the implied
    fear, on `old` and on `whole`.

## The toy, worked by hand before it is solved

One buyer, one tank (rent r = 2 a tonne a month), two months. Month 1 is
shared; month 2 is either quiet or the event. Supplier A is near (1
thousand km). Freight is f a tonne per thousand km, f = 1 then f = 3. A
tonne unserved costs V = 100. The event closes A's lane in month 2.

- **Case S (the event leaves the buyer short).** No other supplier. A stored
  tonne saves f in a quiet month 2 and V in the event. Threshold
  r / (V - f): 0.02020 at f = 1, 0.02062 at f = 3. **Dearer freight RAISES
  the fear needed.** (M105's committed prediction assumed this case.)
- **Case R (the event is met by a longer haul).** Supplier B is 4 thousand
  km away, unlimited. A stored tonne saves 4f in the event. Threshold
  r / (3f): 0.66667 at f = 1, 0.22222 at f = 3. **Dearer freight LOWERS
  it.** (This is A1.)
- **Case G (the quiet second month already buys from further away).** A can
  ship 12 a month; demand is 10 then 14; supplier G, 1.5 thousand km away,
  covers the rest in a quiet month 2 and can ship only 5 in the event. The
  first 2 stored tonnes are bought from A: N = r + f - 1.5f, D = V - 1.5f,
  threshold 0.01523 at f = 1 and 0.00524 at f = 3. **Dearer freight LOWERS
  it, through N.** (This is A5.) Past 2 tonnes the tank is filled from G:
  threshold r / (V - 1.5f), 0.02030 then 0.02094, a second step that RISES.

The tool solves each case as a small LP, finds the threshold by bisection,
and must match these eight figures to 1e-4.

## What would count as "not identified"

If prediction 8 fails, the interaction row is reported and no single cause
is named. If prediction 10 fails, the two sides of the threshold are not
the right reading of the jump and 9 is void, not held.

## Addendum, 2027-01-02, written AFTER the first full run and BEFORE the follow-up

The first run is in `snapshots/fear_why.json`. What it showed, stated here so
the follow-up's predictions are honest about what was already seen:

- predictions 2 to 7 held; 8 missed by a hair (interaction 0.0055 against a
  0.005 allowance); 10 was WRONG, so 9 is void by the rule above;
- why 10 was wrong: N / D at a tank with room came out equal to the fear the
  hedge was solved at (0.9 times the implied fear, to five digits, on every
  rung). February's price is not a cost the fear has to beat; it is bid up
  by the fear itself. So N / D is an identity and predicts nothing;
- what the same rows do show: on `old`, February's gas price sits 8.5 a
  tonne ABOVE an ordinary March at every tank; on `gas_rate` it sits at or
  below it.

The follow-up reads each jump from both sides (the two ends of the implied
fear's own bracket, which are 0.00005 apart and on either side of it):

A. The premium identity: on each side, (February dual - quiet March dual)
   equals fear x D - one month's rent within 0.05, at every ordinary tank
   holding stock. (A check that the reading is right, not a finding.)
B. The jump's extra stored tonnes are extra PRODUCTION in January and
   February (within 0.1 Mt of the jump), not tonnes taken from any buyer:
   unmet demand in the shared months stays zero.
C. No prediction is made about WHICH exporter supplies them or why that
   costs less with dear freight. Those rows are observations and are
   labelled unpredicted.

## M107.5, 2027-01-02: the world built to test A5. Written BEFORE the tool exists

M107 left one candidate standing and unconfirmed. A5 says: gas demand is
seasonal, so the last tonne bought in a winter month comes from further away
than the last tonne bought in March; a tonne made in January and stored
therefore saves freight while it waits, and that saving grows with the gas
freight rate. In the seasonal world the saving was 6.2 a tonne on `old` and
15.4 on `whole` (two months' rent, 34.51, less the measured cost if nothing
happens).

The test world: today's dataset with every gas demand season removed in
memory (each node's gas demand the same in all twelve months; the annual
figure untouched). Nothing else changes: stores, openings, the event, the
4.803 Mt target. Two rungs of it, `old` freight and `whole` freight.

Definitions. Months held = 2 for a tonne made in January, 1 for February,
weighted by the jump's extra production. Saving = months held x 17.255
- the measured cost if nothing happens, per tonne of the jump.

Predictions:

F1. (A check, not a finding.) Both flat worlds feed themselves with no
    fear applied: no unmet demand. If not, stop and report.
F2. The fall disappears. The implied fear on flat `whole` is not more than
    0.002 below flat `old`. (Seasonal world: 0.0249 below.) If the fall is
    still more than 0.010, A5 is WRONG.
F3. The saving does not grow with freight. It rises by less than 2.0 a
    tonne from flat `old` to flat `whole`. (Seasonal world: 9.2.)
F4. The saving itself is under 3.0 a tonne on both flat rungs.

Between 0.002 and 0.010 on F2, or F2 and F3 disagreeing: "partly", and A5
stays unconfirmed.

Unpredicted rows, labelled so: the same two rungs with only the Asian
seasons removed (japan, south_korea, china) and with only the European
seasons removed (europe_nw, europe_med). They say which season does it, if
one does. Also unpredicted: the flat world's stock at zero fear and which
months the jump's tonnes are made in.

What is already known and could bias this: nothing has been solved on a
flat-gas world in this phase.

## M107.6, 2027-01-02: chasing the January saving. Written BEFORE the tool exists

M107.5 ruled the gas seasons out. Still unexplained: the tonnes that reach
the target are made in January, and each saves freight while it waits (6.24
a tonne at old freight, 15.44 today).

What is already known and could bias this: only M107 and M107.5. Nothing
has been solved with the tanks changed.

Candidate B1 (the cycle tanks). Four gas tanks (japan, south_korea,
europe_nw, europe_med) open the year holding 12.26 Mt and may drain it.
They drain in January, so January needs fewer imports than March, so the
last tonne bought in January comes from nearer than the last tonne bought
in March. A tonne made in January and released in March then swaps a far
tonne for a near one.

Candidate B2 (the other cargoes). The feared event also makes the world
store crude in January and February (the US reserve and india have room).
That could reach gas only through a ceiling both cargoes share.

Test worlds, all in memory, seasons left as they are:
- `control`: today's dataset.
- `tanks_open_low`: each of the four cycle gas tanks opens at the lowest
  level it may hold (zero, or its legal minimum), so there is nothing to
  drain in January.
- `no_oil_prebuild`: the two crude tanks with room (US reserve, india) get
  no room.

Each on `old` and `whole` freight. The reading is the whole staircase, not
one step: gas stock against the fear on a grid of 0.002 from 0.04 to 0.16,
and for every step the months its tonnes are held and

    saving = months held x 17.255 - measured cost if nothing happens.

Predictions:

G1. (A check.) `control` reproduces M107: it has a step made in January
    whose saving is 6.24 (old) and 15.44 (whole), each within 0.3.
G2. B1 is right: in `tanks_open_low` no step has a saving above 2.0, on
    either rung. If any step there saves more than 5.0, B1 is WRONG.
    Between 2 and 5: "partly".
G3. B2 is wrong: in `no_oil_prebuild` the January step's saving is within
    0.5 of `control`'s on both rungs.
G4. (What G2 implies.) In `tanks_open_low` the fear at which the gas stock
    first reaches 4.803 Mt is not lower on `whole` than on `old` by more
    than one grid step (0.002): without the saving, dear freight no longer
    lowers the fear.
G5. (A check.) Every test world feeds itself with no fear applied. If
    `tanks_open_low` does not (winter gas with empty tanks), stop and
    report before reading anything.

Unpredicted, labelled so: which exporter makes each step's tonnes, the
stock at zero fear in each world, and whether any shared ceiling is full in
January or February.

## M108, 2027-01-02: why the split matters. Written BEFORE the tool exists

The question (B): at the same total fear, a hedge against three possible
durations (the closure ends in month 5, 6 or 7, a third of the fear each)
stores less gas than a hedge against the one sourced duration (ends month
6).

What is already known and could bias this. M107.6's staircase for the
sourced duration on today's world (first tonnes made in February, the
tonnes that reach 4.803 Mt made in January at fear 0.072 to 0.076). The
committed risk scorecards: AT the implied fear (a knife edge, so not a
finding) three durations hold 1.60 Mt against 4.99 today and 3.88 against
4.84 before M105, and the dread ladders reach 6.26 Mt at a weight of 0.047
on each event future today. Nothing has been solved for the short or the
long duration alone. A correction to the brief, not a change to it: the
brief says the pre-M105 fear was 0.15; the pre-M105 scorecard says 0.0994
(0.15 was M74's own, older world, which today's loader cannot read).

The instrument. For each duration d alone (two futures: nothing happens,
or the closure ends in month d), the gas stock at the end of February
against the weight w on the event, on a grid of 0.004 from 0.020 to 0.200.
Call the smallest weight at which d alone holds at least s tonnes w_d(s).
It is bracketed by two grid points.

THE RULE (candidate B1 made exact). A tonne is stored when what it costs
if nothing happens, times the chance of nothing, is covered by what the
event gains, times the chance of the event. One duration alone buys level
s when gain_d / cost >= (1 - w) / w, so the staircase gives

    v_d(s) = gain_d(s) / cost(s) = (1 - w_d(s)) / w_d(s).

Three durations at total fear p, a third each, should then buy level s when

    (v_5(s) + v_6(s) + v_7(s)) / 3  >=  (1 - p) / p.

A duration that never reaches s on the grid counts as v = 0 for the low end
of the prediction and as (1 - 0.2) / 0.2 for the high end. The grid
brackets give a low and a high predicted stock at each fear. THE TOOL WRITES
THOSE PREDICTED NUMBERS TO THE RECORD, AND THE RECORD IS COMMITTED, BEFORE
ANY THREE-DURATION HEDGE IS SOLVED.

The rule assumes the stock is one quantity with one cost whichever duration
is feared. If different durations want different tonnes (another month,
another tank), it can fail.

Predictions (today's world unless it says otherwise; p* is read from
fear_scorecard.json; every comparison at 0.9, 1.1 and 1.3 times p*):

H1. (A check.) The sourced duration's staircase first holds 4.803 Mt at a
    grid weight of 0.072, 0.076 or 0.080.
H2. (B2.) The short duration (ends month 5) is worth less: alone, it needs
    a weight at least 0.008 higher than the sourced duration to hold 4.803
    Mt, or never holds it on the grid. The long duration (ends month 7)
    needs no more than the sourced one plus 0.004. If the short one needs
    the same weight (within 0.004), B2 is WRONG.
H3. (B1, the rule.) The solved three-duration stock lies inside the
    predicted low-to-high range, widened by 0.1 Mt, at all three fears.
H4. (A check on the gap.) The three-duration stock is below the
    two-future stock at the same fear by more than 0.5 Mt at two or more
    of the three fears.
H5. The cruder reading of B1, "each future alone at a third of the fear"
    (the largest of the three staircases read at p / 3), is too low: the
    solved stock is at least that at every fear and more than 0.5 Mt above
    it at one or more. The weights pool.
H6. (The steps.) Each step of each staircase is read from whole-bill
    differences across it (M107's rule, not duals on one side): fear from
    the bills = cost if nothing happens / the event's gain over that. A
    step is "explained" if that figure lies inside its grid cell widened by
    one cell each side, otherwise "unexplained". At least four fifths of
    the steps on today's three staircases are explained.
H7. (B3, the pre-M105 world, from git into memory.) The rule holds there
    too (H3's test at 0.9, 1.1, 1.3 times that world's own implied fear),
    and that world also shows a gap of more than 0.5 Mt at one or more of
    the three fears. So the equality M74 saw is not a property of the
    pre-M105 world either. M74's own world is not tested; that is stated,
    not worked around.
H8. (B2 under foresight.) With the event certain, the gas held at the end
    of February is no larger for a shorter closure: F5 <= F6 <= F7, each
    within 0.001 Mt.

Verdicts these imply. B1 confirmed if H3 holds (and on the old world, H7).
B2 confirmed if H2 holds. B3: "the equality belonged to a world that is
gone" if H7 holds; not tested further.

Unpredicted, labelled so: which month and exporter makes each step's
tonnes for the short and long durations, the stock at zero weight, and
whether any staircase is not monotone (if one is not, the tool uses its
running maximum and says so).

## M108 follow-up, 2027-01-02: why the rule failed. Written BEFORE the test world is solved

Scored so far: H1, H4, H5, H6, H8 held; H2, H3, H7 wrong. The rule
over-predicts: each duration alone holds the same gas at the same weight,
yet three together hold less.

What is already known and could bias this (one scratch diagnostic at 1.1
times the fear, today's world): the gas plan is the same for each duration
alone (6.11 Mt, same tanks); the crude stored ahead is not (US reserve
76.8, 92.0, 97.4 Mt for closures ending month 5, 6, 7); a pair containing
the short closure holds 1.21 Mt of gas, the pair 6+7 holds 6.11.

Candidate C1. Crude and gas stock are substitutes through the strait's
shared ceiling (M26: storage picks the mix). Feared together, the crude
stock is sized for the longer closures; in the short future that is more
crude than it needs, the crude leaves room in the strait, more gas sails,
and a stored tonne of gas is worth less there.

The test world: `no_oil_prebuild` (M107.6's: the two crude tanks with room
get none), so no duration can store more crude than another. Read at 0.9,
1.1 and 1.3 times today's implied fear.

H9.  In `no_oil_prebuild`, three durations hold within 0.5 Mt of what the
     sourced duration alone holds at the same total fear, at all three
     fears. If the gap there is still more than half of today's gap at two
     or more fears, C1 is WRONG.
H10. On today's world at 1.1 times the fear, more gas crosses Hormuz in
     the shocked months of the short future when the three are feared
     together than when the short closure is feared alone (by more than
     0.1 Mt).

Unpredicted: what `no_oil_prebuild` does to the stock each duration alone
holds, and whether anyone goes short there.
