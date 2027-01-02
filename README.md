# Chokepoint

**A simulator of the world's physical trade plumbing. Solve the cheapest
way to feed the planet its crude oil, LNG and grain, then break something
and read the damage.**

![The baseline world: flows of crude oil, LNG and grain between 31 regions, on a navy map with a report and a console](docs/img/atlas-baseline.png)

The world is a graph. Thirty-one regions produce and consume three
commodities. One hundred and twenty-five shipping lanes and pipelines
connect them, each with a real capacity and a cost. Six maritime
chokepoints (Hormuz, Suez, Malacca, Panama, Bab el-Mandeb, the Bosphorus)
sit on top as shared ceilings, and the two canals charge their published
toll. Each cargo pays its own sourced sea freight: oil 1.59, grain 2.61
and gas 3.04 dollars a tonne per 1,000 km. Pipelines end where they really end: the Saudi bypass of Hormuz
comes out on the Red Sea, so its oil still has a strait or a canal to
pass. The engine finds the minimum-cost way to meet world
demand, which gives a baseline: who ships what to whom, through where,
at what delivered cost.

Then you shock it. Close Suez, sanction a producer, halve a harvest, or
merely *fear* a closure at some probability. It re-solves and reports
the difference: what reroutes, whose costs rise, who goes short, which
chokepoint fills up next.

![The same world with the Suez Canal closed: Suez marked SHUT in red, emptied lanes dotted, the bill up 0.9%](docs/img/atlas-suez-closed.png)

Think of it as fault injection at planetary scale.

## The idea that holds it together

**The prices are the solver's own dual values.** A region's price is what
one more tonne delivered there would cost the whole system, and a
chokepoint's congestion rent is what the world would save if it could
pass one more tonne. Neither is a separate calculation bolted on
afterwards. Both fall out of the same linear programme that produced the
flows, and every price on screen carries the raw duals it came from.

Three more commitments follow from taking that seriously:

- **Shortage is explicit.** Unmet demand is a reported number with a
  price, never absorbed by a fudge factor.
- **Indeterminate numbers are labelled, not printed.** Where the
  mathematics pins a figure only to a range, the model says so. That
  applies to prices and, since a retraction described below, to *where*
  stock sits.
- **The data says where it came from.** Every figure in the dataset is
  tagged as sourced, derived or recalled, and
  [`DATA_NOTES.md`](DATA_NOTES.md) argues each one.

## Quick start

It needs Python 3.13 and a handful of packages. It runs fully offline: no map
tiles, no CDN, no network calls.

```bash
git clone https://github.com/gatorryan6-oss/chokepoint.git
cd chokepoint
python -m venv .venv
.venv\Scripts\activate          # Windows; use "source .venv/bin/activate" elsewhere
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5087/>. On Windows, double-clicking
`run.bat` does the last step for you.

The same engine runs headless from the terminal:

```bash
python -m engine.solve                                  # the baseline world
python -m engine.shock scenarios/suez_closed.json       # an impact report
python -m engine.shock --list                           # the saved scenarios
python -m engine node japan                             # one region's balance sheet
python -m engine routes saudi_arabia japan              # the lanes between two regions
```

The terminal report and the browser console print the same figures from
the same code path. A scenario is a small JSON file, and stacking several
is just listing them:

```json
{
  "name": "Suez closed",
  "modifications": [
    {"op": "close_chokepoint", "chokepoint": "suez"}
  ]
}
```

There are eight operations: close a lane, a chokepoint or a region;
scale a capacity, a region's production or its demand; contest a
chokepoint (keep it open at a war-risk premium); and authorise a
strategic reserve to be drawn.

> **Platform note.** Chokepoint was built and verified on Windows 11. The
> engine and the app are plain Python and should run anywhere, but that
> has not been tested. The page is set in typefaces that ship with
> Windows and falls back to system serifs elsewhere. The restart helper
> in `verify.py` is Windows-only.

## What you can ask it

The simulator has a twelve-month clock, seasons and storage. On top of
the plain "what if this happened" question it can vary **what the world
knows**, which turns out to matter more than most of the physics.

| Question | Console control | CLI flag |
|---|---|---|
| What if this happened, and everyone knew from January? | the default | none |
| What if nobody knew until month N? | "the world learns" | `--announced N` |
| What if the world guessed wrong about how long it would last? | "the world expects this to last" | `--believed-end B` |
| What if it merely *might* happen, at probability p? | "the world fears" | `--contemplate --probability p --branch-month b` |
| What if that fear renewed every month? | "the world's fear renews" | `--feared FILE --hazard h` |
| What if the planner dreads the worst case, not just the average? | "and dreads the worst case" | `--risk-weight l` |

Two referee flags check the model against itself. `--verify-prices`
measures every price by adding a tonne of demand and re-solving.
`--verify-locations` measures whether each tank's stock level is a real
result or an arbitrary tie.

## What the model has said so far

Every figure below is conditional on this 31-region model and on the
event it was measured against. None of it is a forecast. The numbers are
read from the committed scorecards in [`snapshots/`](snapshots/), and a
test fails if this page and those files ever disagree.

- **It reproduces the 2026 Hormuz disruption in direction, and roughly
  in size.** Crude through the strait falls 74.6% in the contested
  months against an observed 77.3%. That match is partly by construction,
  because the strait's ceiling is taken from the same event. LNG falls
  100.0% against an observed 93.2%: the model squeezes it out entirely
  where reality kept a little moving.
- **A chokepoint's ceiling pins the total; storage only picks the mix.**
  While the strait is at its limit and someone is short, drawing a
  reserve does not change how much crosses. It changes which cargo
  crosses.
- **The bypass of Hormuz is real, limited, and ends at another strait.**
  With Hormuz shut, the Saudi pipeline to the Red Sea runs at its limit,
  which is what the port of Yanbu can load and less than the pipe can
  pump. Nearly all of that oil then sails east through Bab el-Mandeb to
  Asia. The bypasses together cover just under half of what the rest of
  the world needs from the Gulf.
- **The value of foresight is the stock built in advance.** Losing all
  warning of that event leaves 48.6 Mt of demand unserved. A forewarned
  world serves everyone, out of exactly that much stock built ahead.
- **Being wrong about duration costs either way, about 3 to 1.** Believing
  a shock will end a month too early costs nearly three times what
  believing it will end a month too late does, and both leave people
  short. The ratio has moved with every correction to the oil data (18 to
  1, then 2 to 1), so read it as a direction, not a constant.
- **The observed winter stock implies a fear of about 7.5%.** That is
  the probability of disruption at which a hedging planner holds, across
  the world, the winter LNG stock Japan was observed to hold. It is an
  implied volatility, not a hazard
  rate, and with only two futures it cannot be told apart from risk
  aversion: the two are provably the same number relabelled. It also
  depends on stock the tanks already hold: four gas tanks open the year
  part full and drain in January, which leaves nearby exporters idle
  that month, so gas made then and kept for March saves freight. Open
  those tanks low and the saving is gone and the implied fear is higher.
- **A planner who dreads the tail stocks up for the worst case it can
  see.** Give the same planner three possible durations and a quarter
  weight on the worst outcomes, and it stores 8.0 Mt of LNG, about two
  thirds of the 11.6 that perfect foresight of the event itself stores; at
  a half weight it stores 10.5, and at three quarters and above 13.1,
  which is more than that foresight does.
- **Dearer freight changes the bill, not who goes short.** Replacing one
  invented freight rate with a sourced rate per cargo raised the ordinary
  year's bill by about a third and moved no shortage in any shock. How
  many tonnes a closed strait strands is set by ceilings and stocks, not
  by what shipping costs.
- **Letting each nation hold its own reserve costs about 0.1% of the
  bill.** On the current data the cost is tank rent and freight, and
  nobody extra goes short. An earlier dataset, whose LNG supply and demand
  were not netted against each other, put this at 1.3% and called it a
  supply cost. That reading did not survive the correction.

### A retraction worth reading

Twice this project published an explanation for why the model leaves
Japan's tanks empty before a feared disruption: a cost-minimising world
planner pools its precaution in whichever tank is cheapest. That
explanation was **withdrawn**. Forcing stock into Japan's tanks costs
exactly nothing up to a few million tonnes, and about a hundredth
of one percent of the bill at the level Japan was observed to hold, so
the location was never a real choice. It was the solver's tie-break. The quantity of precaution is a real result; its
address is not, under any fear, any risk weight, or any rule about
tanks tried so far.

The fix was an instrument, `--verify-locations`, that labels every
stock level as physics, cost or tie. Only the first two may be quoted.

## What it does not represent

The model is stylised on purpose, and the notes say where.

- **One planner, not a market.** Flows are a global cost minimum. Real
  cargoes move on contracts, politics and habit.
- **Perfect foresight is the default.** The surprise, misjudged and
  hedged modes relax it one assumption at a time.
- **Demand does not respond to price.** Its volume is fixed. What is
  priced is whether the cheapest-to-lose buyers get served.
- **Growing grain is free in the model.** So a grain price here means
  "above or below the farm price", and it can dip below zero before a
  harvest, by no more than the rent still owed on stored grain. A test
  holds it to that.
- **No gas uses either canal.** With sourced freight and the canal toll
  both charged, the model sends no gas through Suez and nothing at all
  through Panama. Qatar really sold 9.0 Mt of gas to Europe in 2025; here
  all of Qatar's gas goes east and Europe buys Atlantic gas, a swap that
  costs a single planner less than the toll. Real cargoes follow
  contracts, which the model does not have.
- **Pipeline and rail freight are not sourced.** Published pipeline
  tariffs repay the builder and are far above what the model charges.
  Several pipes, and Canada's one Pacific oil terminal, run full in the
  model's ordinary year, which usually means a real cost is missing.
- **Three commodities, thirty-one regions.** Refined products,
  containers and most countries are not here.
- **The map is a schematic.** Regions sit where they read clearly, and
  there are deliberately no coastlines to be wrong about.
- **Some inputs are still recollection.** They are labelled as such, and
  the leverage census in `snapshots/` ranks which of them the results
  lean on most.

## How the repository is laid out

| Path | What it is |
|---|---|
| `engine/` | The headless solver: `load`, `solve`, `apply`, `diff` and the knowledge modes. Never imports Flask. |
| `data/world.json` | The dataset: regions, lanes, chokepoints, stores, tranches and a registry of 118 sources. |
| `scenarios/` | Fifteen saved shocks, from a closed canal to the 2022 and 2026 backtests. |
| `app.py`, `mapview.py`, `templates/`, `static/` | The map page. Server-rendered SVG; the browser computes nothing. |
| `tools/` | Probes, backtests and sweeps. Each one regenerates a scorecard. |
| `snapshots/` | The committed scorecards the findings are read from. |
| `tests/` | About 400 tests, including the architecture invariants. |
| [`DATA_NOTES.md`](DATA_NOTES.md) | Every data decision, with its source or its admission. |
| [`BUILDLOG.md`](BUILDLOG.md) | The full history, milestone by milestone, including what went wrong. |
| [`CLAUDE.md`](CLAUDE.md) | The project's working memory: invariants, traps and the reasoning behind them. |
| [`DESIGN.md`](DESIGN.md), [`PRODUCT.md`](PRODUCT.md) | The visual system and what the tool is for. |
| [`docs/kickoffs/`](docs/kickoffs/) | The written brief each phase started from, unedited. |

## Tests

```bash
python -m pytest tests/ -q
```

Run that way the full suite takes ten to twenty-five minutes, because
many tests re-solve the real twelve-month world.
`python tools/run_suite.py` runs the same tests in parallel in a few
minutes. The suite checks the things that would
quietly make the numbers fiction: flow conservation, capacity limits,
that restricting the network never lowers total cost, that every price
equals the sum of the duals it claims to be, and that the committed
scorecards still describe the current dataset.

## How it was built

Chokepoint was built over twenty-three phases and more than a hundred milestones by
a scientist describing what he wanted in plain English, with
[Claude Code](https://claude.com/claude-code) writing and running the
code. Three habits did most of the work:

1. **Probe before building.** Every mechanism was first tried by hand
   on a toy problem. Phase 17 ended at its probe, because the probe
   showed the planned rule could not do what it was for.
2. **Write the expectation down before reading the number.** Predictions
   were committed to git ahead of each run and scored afterwards. Many
   were wrong, and the wrong ones are where the findings came from.
3. **A measured figure belongs to the file that measured it.** Anything
   that quotes a result reads it from the scorecard, and a test checks
   that it still does.

## Regenerating the pictures

The two pictures above are captures of the real page, not illustrations.
They need Microsoft Edge or Google Chrome installed.

```bash
python tools/make_screenshots.py
```

## License

The code and the notes are released under the [MIT License](LICENSE):
use them for anything, keep the copyright notice. The dataset is a
curation of figures from the public sources listed in its registry;
the underlying figures remain the property of their publishers, and
reusing them is governed by those publishers' own terms.
