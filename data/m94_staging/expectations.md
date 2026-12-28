# M94 expectations, committed before the sweep tool exists

Written 2026-12-27.

## Part 1, the silos: NO predictions

The undisturbed silo paths and the observed readings had both been printed on
screen before this file was written. Calling anything about them a prediction
would be false, so the silo scores are reported as measurements only.

Rules fixed now, before any score is computed:

- A model month is compared with the 2026 reading of that month where one
  exists, otherwise the 2025 one. The year used is shown.
- A reading that set the silo's opening or its size is an ANCHOR: shown, never
  scored. Russia's, ukraine's, argentina's and india's seasonal SHARE was set
  from the size of their observed swing (M92's phi), so for those four the
  swing size is circular and only the timing and the levels between count.
- Russia's readings cover farms by crop and processors for all grain. Except
  at 31 December and 30 September, processors' wheat + corn is DERIVED as its
  31 December share of processors' all grain (14.67 of 18.18).
- Every score is read with the range of levels available at the same bill.
- The benchmark is a silo that never moves from its opening level. A model
  silo that does not beat it has no skill.

## Part 2, the closure

**The shock.** Grain may not pass the Bosphorus for four months (M32's window
length); every lane through that strait is shut to grain. Oil still sails, so
the result is about grain. A second version shuts the strait to everything.

**The trap this avoids.** M32's sweep slid a closure along one January to
December year, so a late closure also had more warning and less time to
recover. Here the CALENDAR is turned instead: the closure always covers months
4 to 7 of a twelve-month run, and the run starts in a different month each
time, every silo opening at the level the undisturbed year has on that date.
Each row is compared with its own undisturbed run. Two knowledge settings:
known from the start (three months' warning) and no warning at all. The plain
January-start version is reported beside them where it fits in the year.

**The comparison world.** `us_only`: the seven growers added at M93 go back to
flat crops and frozen silos, so only the US has a season.

**Instrument checks.** A world with no seasons and no cycling silos must give
twelve identical rows. No warning is never cheaper than warning. A closure is
never cheaper than none. The April row with an unturned calendar must equal
the plain January-start solve.

### Predictions

1. Nobody goes short of grain in any month, warned or not (four months).
2. The bill rises 100 to 400 in every row (four months, warned).
3. The dearest month to start costs 1.1 to 1.6 times the cheapest.
4. The dearest start is July, August, September or October: the harvest is
   arriving and the Black Sea silos are filling, so the crop has nowhere to go.
5. No warning adds under 10% to the rise in every month: north Africa and
   Turkey have no silo to fill beforehand.
6. The spread between months is wider with the seven new seasons than in
   `us_only`.
7. Six months costs 1.3 to 1.8 times four months, averaged over the twelve.
8. Shutting the strait to oil as well costs at least five times as much as
   shutting it to grain, and varies less by month in proportion.
