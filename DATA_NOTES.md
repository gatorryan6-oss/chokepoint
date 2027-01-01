# DATA_NOTES.md — what's in `data/world.json`, where it came from, and what to distrust

This is the curated, sourced, teachable model of world trade that
`data/world.json` encodes. It is meant to be read by a curious human, not
just by the loader.

The dataset is **stylized but honest**: figures are rounded, regions are
aggregated, and a great deal is simplified. That is a design decision
(kickoff §2), not a shortcut. What is *not* negotiable is that a number
never looks better-sourced than it is.

Regenerate the dataset with:

```bash
python tools/build_world.py
```

Every figure lives in `tools/build_world.py` next to the source it came
from. That file is the primary document; this one explains it.

---

## Read this before you trust a result

Three caveats led this file from M1. Phase 2 (M6–M10) retired two of them
and half of the third; this is their current state, refreshed at M10.

**1. Half the chokepoint ceilings are still derived, and they are the
loaded half (M8).** Still the number to distrust first. A ceiling is now
`capacity_real × modelled_share` with a `capacity_basis` naming what kind of
ceiling it is: **Panama** has the canal authority's own maximum-sustainable
capacity (`authority`), **Malacca** a study figure (`study`), **Suez** the
SCA's record-year cargo tonnage (`observed_peak` — observed traffic, not an
engineering limit). But **Hormuz, Bab el-Mandeb and the Bosphorus have no
published capacity at all**: theirs is still the M1 derivation — highest
observed quarterly oil transit, converted to Mt/yr, × a non-oil cargo
factor × 1.15 headroom — relabelled `observed_peak`, and the panel says so
on screen. Replace those three with real navigational-capacity studies
before believing a specific saturation claim about them. The model's
*structure* is sound; those three ceilings are assumptions.

**2. ~~Route distances are unverified recollection.~~ Measured at M7.** 96
of the 101 sea lanes are computed port-to-port by searoute 1.6.0 and tagged
`computed:searoute@1.6.0`, spot-checked on 22 pairs against a transcription
of NGA Pub. 151 (median 4.4% out, max 8.9%, systematic +4.4% bias — see the
M7 section). The five "sea" lanes that are not actually sea routes (three
Caspian, two overland) and the 8 pipeline distances keep their estimates
and honestly stay `recollection`.

**3. ~~Two different measures of "oil" appear in the sources.~~ Retired at
M9.** The UAE, Canada and Brazil now carry crude-only production from EIA
IES, the `:total_liquids` tier is empty, and the loader runs warning-free.
The trap itself is worth remembering for any future sourcing pass, because
this project has now hit four versions of it: crude vs total liquids (M1),
net tonnage vs cargo tonnage (M6/M8), LNG vs dry-gas conversion (M9), and
dry-gas trade standing in for LNG trade (M9/M9.5). They all look like "the
same statistic" until a balance breaks.

---

## Provenance tiers

Every quantity in `world.json` carries a `src` tag. This is the working
agreement's rule about never fabricating provenance, made mechanical:

| Tier | Meaning |
|---|---|
| a source id (e.g. `eia_steo_3d`) | Taken from a document **actually retrieved and read** during a build session; every id and its retrieval date is in the tables below. |
| `derived` | Arithmetic on sourced figures — unit conversions, residuals, regional splits. Traceable, but no source states this number. |
| `computed:<tool>@<version>` | Measured by a build-time tool, which the tag names with its version — today that is `computed:searoute@1.6.0` (M7). |
| `recollection` | From model training. **NOT verified.** Treat as a placeholder with roughly the right magnitude. |

As of M10, the 499 quantities in the dataset break down as:

- **82 sourced** — the spine: oil production by country, chokepoint transit
  volumes, LNG trade, the entire grain table, both unit conversion
  constants, and the Panama / Suez / Malacca ceiling inputs.
- **219 derived** — per-lane costs (computed from distance), regional
  splits, the crude demand reconciliation, and each chokepoint's
  `capacity = capacity_real × modelled_share` product.
- **156 computed:searoute@1.6.0** — the measured sea-lane distances and the
  representative-port coordinates behind them (M7).
- **42 unverified recollection** — 23 node figures the sources aggregate
  away, the 8 pipeline and 5 overland distances kept deliberately (see M7),
  and **6 pipeline capacities** — Russia–China, Russia–Europe,
  Russia–Ukraine, Canada–US and two Caspian lines — now the most
  load-bearing recalled numbers left in the dataset.

Run `python -m engine sources` to print this census from the data itself
rather than trusting this document to stay current. (This paragraph said
"400 quantities" from M1 until M10 while the dataset had grown to 499 —
which is exactly why the command exists.)

---

## Sources actually consulted (2026-08-24)

Every URL below was retrieved during the M1 build. Nothing else is cited.

| id | document | published |
|---|---|---|
| `eia_steo_3d` | [EIA STEO Table 3d — World Crude Oil Production](https://www.eia.gov/outlooks/steo/tables/pdf/3dtab.pdf) | Aug 2026 STEO |
| `eia_steo_3a` | [EIA STEO Table 3a — World Petroleum Production, Consumption, Inventories](https://www.eia.gov/outlooks/steo/tables/pdf/3atab.pdf) | Aug 2026 STEO |
| `eia_steo_chokepoints` | [EIA STEO — Energy Security / maritime chokepoint volumes](https://www.eia.gov/outlooks/steo/report/energysecurity/article.php) | 2026-08-12 |
| `eia_hormuz` | [EIA Today in Energy — the Strait of Hormuz remains a critical oil chokepoint](https://www.eia.gov/todayinenergy/detail.php?id=65504) | 2025-06-16 |
| `eia_lng_2025` | [EIA Today in Energy — global LNG trade reached a record high in 2025](https://www.eia.gov/todayinenergy/detail.php?id=67864) | 2026-07-14 |
| `eia_lng_2024` | [EIA Today in Energy — the US remained the largest LNG exporter in 2024](https://www.eia.gov/todayinenergy/detail.php?id=64844) | 2025-03-27 |
| `usda_grain` | [USDA FAS — Grain: World Markets and Trade](https://apps.fas.usda.gov/psdonline/circulars/grain.pdf) | Aug 2026 |
| `eia_faq_709` | [EIA FAQ — top producers and consumers of oil](https://www.eia.gov/tools/faqs/faq.php?id=709&t=6) | updated 2024-04-11 |

Later passes added more. **M6** added `sca_2023`, `sca_2025`, `acp_ops_2512`,
`jodi_conversion`, `doe_rglng_uprate` and `pemp_passages` (table in the M6
memo below). **M8** re-read `acp_ops_2512` and `pemp_passages`. **M9** added
`eia_ies` and re-read `jodi_conversion`, `doe_rglng_uprate` and
`eia_steo_3d`:

| id | document | published | retrieved |
|---|---|---|---|
| `eia_ies` | [EIA International Energy Statistics](https://www.eia.gov/international/data/world) — crude oil incl. lease condensate (production), dry natural gas (imports) | crude to 2025, gas to 2024 | 2026-08-25 |

---

## The baseline year is 2025, and that was a decision

The sources retrieved show a **severe Persian Gulf disruption during 2026**.
From EIA STEO (August 2026):

- Saudi crude production falls from 9.17 million b/d (1Q26) to 6.73 (2Q26);
  Iraq 3.40 → 1.52; Kuwait 2.07 → 0.79.
- OPEC unplanned production outages reach **10.57 million b/d** in 2Q26.
- Hormuz oil transit falls from 21.6 million b/d (4Q25) to **4.9** (2Q26),
  while LNG through Hormuz collapses from 11.7 Bcf/d to 0.8.
- Cape of Good Hope LNG traffic rises to 9.7 Bcf/d.

Building the *baseline* from 2026 figures would bake a shock into the world
that is supposed to be the undisturbed reference, leaving nothing to compare
a scenario against. So the baseline is **calendar year 2025**, the last
complete undisrupted year in the sources.

This turns the 2026 disruption into an asset. At M3 it becomes a
**validation scenario**: shock the 2025 baseline at Hormuz and check whether
the model reroutes the way the 2026 data says the world actually did —
more traffic round the Cape, Gulf volumes collapsing, Asia bidding up. That
is a genuine backtest against observed data, not a toy.

---

## The 2026 backtest, run (M3)

*Superseded at M10: the throttle factor below was re-derived against the
real ceiling and the backtest re-run on the hardened dataset — see the M10
section at the end of this file. This section records the M3 run as it
stood, because the M10 comparison is scored against it.*

The promise above was kept. `scenarios/hormuz_2026.json` throttles Hormuz to
**22.7%** of its baseline ceiling — the factor is 4.9 / 21.6, both figures
from `eia_steo_chokepoints` as quoted in the section above — and changes
nothing else. No production is cut by hand. Run it with:

```bash
python -m engine.shock scenarios/hormuz_2026.json
```

**What the model predicts, from the transit constraint alone:**

| | model | observed | observed figures |
|---|---:|---:|---|
| Saudi crude sold | −12.5% | **−26.6%** | 9.17 → 6.73 M b/d, `eia_steo_3d` |
| Iraqi crude sold | −21.1% | **−55.3%** | 3.40 → 1.52 M b/d, `eia_steo_3d` |
| Kuwaiti crude sold | 0.0% | **−61.8%** | 2.07 → 0.79 M b/d, `eia_steo_3d` |
| Iranian crude sold | −55.1% | — | not quoted in the retrieved tables |
| LNG through Hormuz | −21.9% | **−93.2%** | 11.7 → 0.8 Bcf/d, `eia_steo_chokepoints` |

**The mechanism is right.** Given only a narrowed strait, the model strands
Gulf crude and Qatari LNG at the wellhead — 233 Mt/yr of production that
could physically be made and can no longer be sold — reroutes what escapes,
and puts 116 Mt/yr of demand into shortage. Nobody told it that Gulf
producers were the ones to hurt; it worked that out from the graph.

**The magnitudes are too small, and that is explainable rather than
mysterious.** The scenario imposes a *transit* constraint and nothing else,
while the real 2026 was a shooting conflict: the same sources report OPEC
unplanned production outages of 10.57 million b/d, which is supply
destruction the scenario deliberately does not impose. A pure chokepoint
throttle cannot reproduce shut-in wells.

**One disagreement is a genuine finding about the model, not about 2026.**
The model keeps LNG moving (−22%) and cuts crude (−66%); reality did close
to the opposite, with LNG through Hormuz collapsing 93%. The reason is
structural: a chokepoint here is one shared ceiling, and the LP hands the
surviving capacity to whatever cargo is worth most per tonne of strait. Real
chokepoint capacity is not allocated that way — it is rationed by war-risk
insurance, convoy priority and which masters are willing to sail, and the
LNG carriers stopped first. **The model has no representation of that, so
any per-commodity claim about who gets through a contested strait should be
distrusted accordingly.** The aggregate and the crude figures are the
defensible outputs.

**One caveat on the method.** The 4.9 million b/d figure is an *observed
outcome*, not a measured capacity, so using it as a ceiling partly assumes
the answer: the model's Hormuz throughput lands on that ceiling by
construction. What the backtest genuinely tests is the *distribution* — who
gets cut, who reroutes, who pays — and there it is right in kind and light
in degree.

---

## Units: everything is million tonnes per year

A chokepoint is one physical ceiling shared by oil, LNG and grain, so the
three cannot stay in their native units. Tonnes is the honest common
denominator for a ship.

| from | to | factor | provenance |
|---|---|---|---|
| million barrels/day (crude) | Mt/yr | × 49.80 | `derived` — 365 days ÷ 7.33 barrels per tonne, `jodi_conversion` (sourced at M9; M1's recalled value was right) |
| Bcf/day (LNG) | Mt/yr | × 7.49 | `derived` — 365 days ÷ 48.7 Bcf per Mt LNG, `doe_rglng_uprate` (sourced at M9, moved from the recalled 48.0) |
| thousand tonnes (grain) | Mt/yr | ÷ 1,000 | exact |

Both constants were verified at M9 — see that section, including why the
LNG factor is 48.7 and **not** the same document's 51.75, which converts
*dry natural gas* rather than LNG. Picking the wrong one moves every LNG
figure by 6%.

---

## Reconciling crude supply with crude demand

Production comes from STEO Table 3d (**crude only**, 78.89 million b/d).
Consumption comes from Table 3a (**petroleum and other liquids**, 103.98
million b/d). Subtracting one from the other would manufacture a permanent
~24% world shortage that has nothing to do with geography and would drown
out every real scenario.

The gap is natural gas liquids, biofuels and refinery processing gain —
none of which is crude, and none of which travels the crude routes this
model is about. So crude demand is scaled onto the same basis by the ratio
of the two sourced world totals:

```
crude_demand_basis = 78.89 / 103.98 = 0.7587
```

The inputs are sourced; the ratio is `derived`; the reasoning is here and in
`tools/build_world.py` rather than hidden in an unexplained constant. After
the adjustment the world balances at +6.8% production surplus for crude,
+1.2% for LNG and +7.2% for grain — a modest surplus, which is what a
min-cost flow with production-as-capacity wants.

---

## Per-commodity notes

### Crude oil

- Country-level production for OPEC and OPEC+ members is sourced directly
  from STEO Table 3d, 2025 annual column.
- **The UAE is not in STEO 3d's OPEC list**, so its figure comes from the
  FAQ as 2023 total liquids. Same for Canada and Brazil. All three are
  flagged by the loader.
- Consumption is regional in the source (OECD Europe, Other Asia), so
  `europe_nw` / `europe_med` and `southeast_asia` splits are `derived`.
- The **Hormuz bypass pipelines are sourced and matter**: the Saudi
  East-West line (5.0 million b/d) and the UAE Fujairah line (1.8 million
  b/d), from `eia_hormuz`. These are the only edges whose capacity is a real
  published figure, and they are exactly the edges that decide how bad a
  Hormuz closure gets.

### LNG

- 2025 exporter volumes for the US (15.1 Bcf/d) and Qatar (10.6) are
  sourced. **Australia's 9.8 is `derived`**: the source states the top three
  exporters were 63% of a 56.3 Bcf/d global total, and subtracting the US
  and Qatar leaves Australia.
- Importer detail is thin in the 2025 source, which reports changes rather
  than levels for most countries. Japan, South Korea, China and India
  volumes are `recollection` anchored to the sourced regional movements.

### Grain (wheat + corn aggregated)

- The strongest part of the dataset. Production, consumption, exports and
  imports by country all come from one table in the USDA FAS August 2026
  circular, marketing year 2026/27.
- Wheat and corn are summed per kickoff §2. The component figures are kept
  in each quantity's `note` field, so the split is recoverable.
- The column order in the extracted PDF text runs newest-first; this was
  verified against Egypt's wheat imports (2022/23 ≈ 11.2 Mt) before any
  figure was used, because reading the wrong column would have been silent
  and total.

---

## What to fix first

In priority order, if someone wants to harden this dataset:

1. **Real chokepoint engineering capacities.** *Partly done at M8, and the
   remaining half is now labelled instead of hidden.* A ceiling is now
   `capacity_real x modelled_share` with a `capacity_basis` naming what kind
   of ceiling it is. **Panama** has a genuine authority capacity
   (`authority`); **Malacca** has a study figure (`study`); **Suez** has the
   authority's own record-year cargo tonnage, which is observed traffic
   rather than an engineering ceiling (`observed_peak`). **Hormuz, Bab
   el-Mandeb and the Bosphorus still have no published capacity at all** —
   they keep M1's derived number, relabelled `observed_peak`, and the panel
   now says so on screen. Still the top of this list, because those three are
   the most geopolitically loaded passages in the model. What would close it:
   a navigational-capacity study for any of the three. See the M8 section.
2. ~~**Measured sea distances** for the 96 lanes, replacing map estimates.~~
   **Done at M7.** 96 of the 101 sea lanes are measured by searoute 1.6.0
   and tagged `computed:searoute@1.6.0`; the other five are not sea routes
   (three landlocked Caspian lanes, plus two the M1 notes themselves call
   overland) and honestly keep their estimates. Spot-checked on 22 pairs
   against a transcription of NGA Pub. 151: median 4.4% out, max 8.9%, with
   a systematic +4.4% bias that barely affects an LP comparing routes
   against each other. It also closed M2's short-hop relaying deferral and
   corrected three wrong chokepoint assignments. See the M7 section below.
3. ~~**The two unit conversion constants**, which are five minutes of work.~~
   **Done at M9.** Crude confirmed at 7.33 bbl/tonne (`jodi_conversion`) —
   the value M1 recalled was right, only the label changed. LNG moved 48.0 →
   **48.7** Bcf per million tonnes (`doe_rglng_uprate`), which is a measure
   decision, not a lookup: the same document's 51.75 converts DRY GAS, not
   LNG. See the M9 section.
4. ~~**Country-level LNG import volumes** for the big Asian buyers.~~
   **Done at M9.** Japan, South Korea and India sourced from EIA
   International Energy Statistics; China derived from `eia_lng_2025`,
   because its gas imports include Central Asian and Russian pipeline gas.
5. ~~**UAE, Canada and Brazil crude-only production**, to retire the
   total-liquids mismatch entirely.~~ **Done at M9.** All three moved to EIA
   IES crude-including-lease-condensate; the loader now runs warning-free and
   the `:total_liquids` tier is empty.

**New, and now the most urgent item on this list:**

8. ~~**LNG SUPPLY IS UNDERSTATED AND THE BASELINE IS IN SHORTAGE.**~~
   **Done at M9.5, and the diagnosis was wrong twice.** The recalled
   producers were roughly right; the error was European demand (20.0 vs a
   sourced 16.9 Bcf/d) plus southeast_asia counting Malaysia alone. Both
   sides of the LNG balance now reconcile to the sourced global total within
   0.5%, the baseline is shortage-free, and `test_no_shortage_in_the_baseline`
   guards it. Superseded text follows for the record:
   **LNG SUPPLY IS UNDERSTATED AND THE BASELINE IS IN SHORTAGE.** M9 sourced
   the LNG *demand* side and left *supply* on recollection, which broke a
   global identity: world LNG supply is 377 Mt against 381 Mt of demand, so
   the undisturbed baseline carries a 4.1 Mt shortage and **every LNG price
   sits at roughly the shortage penalty and carries no information.** Model
   supply is also 11% below the sourced global total of 422 Mt, and 14% of it
   (51 Mt across five producers) is still `recollection`. **Deferred to M9.5
   by decision.** Crude and grain are unaffected. See the M9 section for the
   full diagnosis — the short version is that the model omits LNG exporters
   *and* importers, those roughly cancelled, and the cancellation was luck.

Two items promoted onto this list by the M3 backtest above, both about the
model rather than the data — see `BUILDLOG.md` for their status:

6. **How a contested chokepoint rations its remaining capacity.** The LP
   allocates it to the highest-value cargo. The 2026 data says reality
   allocated it by war-risk insurance and willingness to sail, which cut
   LNG first. Per-commodity chokepoint claims are not trustworthy until
   this is represented. *M10 re-ran the backtest on the hardened dataset
   and this miss is byte-identical under either throttle factor (model LNG
   −31.6% vs observed −93.2%) — proof it is a model question, not a data
   one, and with the crude rows now closing it is the dominant remaining
   error in the backtest. Deferred to Phase 3 by decision.*
9. **Overland lanes have no capacity** (new at M13). The five lanes that
   now carry `mode: overland` inherited sea-lane semantics, where the ocean
   is not the constraint and so a lane is uncapped. That is right for an
   ocean and wrong for a railway: `russia__china` moves 31.4 Mt/yr of grain
   and `caspian__china` 34.2 Mt/yr of crude on corridors whose real rail and
   pipe throughput is a fraction of those figures. M13 fixed what these
   lanes may CARRY; how much they may carry is still unbounded. What would
   close it: throughput figures for the Kazakhstan-China crude pipeline, the
   ESPO spur, and rail grain capacity on the Russia-China and
   Kazakhstan-China corridors. See the M13 section.

7. ~~**Distances that do not satisfy the triangle inequality** create exact
   cost ties, and the solver breaks a tie arbitrarily, so a diff shows lanes
   "rerouting" that were never affected by the shock.~~ **Handled at M3.5**
   by breaking ties canonically in the solver: the same probe that showed
   73.7 Mt of phantom rerouting now shows 7.8e-11 Mt. Measured distances are
   still worth having (item 2), but no longer for this reason.

---

## M6 findings memo — Phase 2 sourcing pass (2026-08-24)

The Phase 2 spec sent this pass after six targets. Every one is accounted
for below with either a source id or an explicit not-found and the fallback
it triggers. **No data changed in M6** — the census is untouched; this
records what the later milestones get to use.

The rule from the working agreement applies at full strength here: the
sources table below lists only documents actually retrieved AND read this
session. Several figures that appeared in search-engine summaries are
deliberately NOT recorded as sourced, and are named as such.

### Sources added by this pass

| id | document | published | read how |
|---|---|---|---|
| `sca_2025` | [Suez Canal Authority — Suez Canal Statistics for 2025 Compared to 2024](https://www.suezcanal.gov.eg/English/Downloads/DownloadsDocLibrary/Navigation%20Reports/Annual%20Reports%E2%80%8B%E2%80%8B%E2%80%8B/2025.pdf) | for CY2025 | PDF, text extracted |
| `sca_2023` | [Suez Canal Authority — Suez Canal Statistics for 2023 Compared to 2022](https://www.suezcanal.gov.eg/English/Downloads/DownloadsDocLibrary/Navigation%20Reports/Annual%20Reports%E2%80%8B%E2%80%8B%E2%80%8B/2023.pdf) | for CY2023 | PDF, text extracted |
| `acp_ops_2512` | [Panama Canal Authority — Advisory to Shipping A-01-2026, Monthly Canal Operations Summary, December 2025](https://pancanal.com/wp-content/uploads/2026/01/ADV-01-2026-Monthly-Canal-Operations-Summary-December-2025.pdf) | 2026-01-08 | PDF, text extracted |
| `jodi_conversion` | [JODI — Conversion Factors (volume to mass and vice versa)](https://www.jodidata.org/_resources/files/events/joint-apec-jodi-training-workshop-on-oil-and-gas-statistics/04.-conversion-factors-volume-to-mass-and-vice-versa.pdf) | APEC/JODI training | PDF, text extracted |
| `doe_rglng_uprate` | [US DOE — RGLNG Entities Uprate Application](https://www.energy.gov/sites/default/files/2025-12/RGLNG%20Entities%20DOE%20Uprate%20Application.pdf) | Dec 2025 | PDF, text extracted |
| `pemp_passages` | [Port Economics, Management and Policy (Notteboom, Pallis, Rodrigue) — Capacity of Key Strategic Passages](https://porteconomicsmanagement.org/pemp/contents/part1/interoceanic-passages/capacity-key-strategic-passages/) | 2nd ed., 2026 | web page |

`eia_steo_3d` was re-consulted rather than added; see target (f).

### The measure trap, for the third time in this project

**Suez Canal "net tonnage" is not tonnes of cargo.** SCNT is a volumetric
measure of a ship's earning capacity. The SCA reports it and cargo tonnage
as two different tables, and they are different numbers:

| year | transits | net tonnage (1000) | **cargo tonnage (1000 t)** |
|---|---|---|---|
| 2022 | 23,851 | 1,409,882 | 1,177,430 |
| 2023 | 26,434 | 1,568,257 | **1,322,733** |
| 2024 | 13,213 | 524,527 | 457,803 |
| 2025 | 12,758 | 522,084 | 464,440 |

Building a capacity from "522 million tons" would have silently used a
volume measure as a mass, on top of the crude-vs-total-liquids trap M1
caught twice. **Only the cargo column is in the same units as this model.**

**And 2024–25 are crisis years, not capacity.** Suez cargo fell from
1,322.7 Mt (2023) to 464.4 Mt (2025) — the Red Sea disruption. Using a
2025 figure as a ceiling would bake that collapse into the baseline world,
exactly the mistake M1 avoided by choosing 2025 over 2026 for production.
**M8 must use the 2023 column.**

### (a) Canal authority capacities — FOUND, both, but they are not the same kind of number

**Panama is a genuine engineering capacity statement**, printed by the
authority itself (`acp_ops_2512`, verbatim):

> The normal transit capacity of the Panamax locks is 34-36 vessels per day,
> and in the Neopanamax locks is 9-11 vessels per day, depending on vessel
> mix, transit restrictions, and other factors. The maximum sustainable
> capacity of the Panama Canal (Panamax and Neopanamax locks) is
> approximately 36-38 vessels per day.

That is `capacity_basis: authority`. December 2025 actuals for scale: 1,075
oceangoing transits, 34.68/day average. `pemp_passages` independently puts
Panama at "about 45 transits per day" — noted as a cross-check, and the
disagreement is itself informative: the ACP figure is water-constrained and
current, the textbook figure is a design maximum.

**Suez is observed traffic, not an engineering ceiling.** The SCA publishes
what passed, not what could. `pemp_passages` gives "about 100 [transits] per
day (78 before the expansion)", which is a capacity claim from a reputable
academic text — `capacity_basis: study` at best. So Suez's honest basis is
`observed_peak` on the 2023 cargo figure unless M8 prefers the textbook
figure, which then needs a tonnes-per-transit assumption of its own.

### A sourced basis for `modelled_share`, which the review flagged as load-bearing

The SCA breaks traffic down by ship type. This model carries crude oil
(tankers), LNG (LNG ships) and grain (bulk carriers). Net tonnage share,
2023 (`sca_2023`):

| ship type | net ton (1000) | share |
|---|---|---|
| Tankers | 416,368 | 26.6% |
| LNG ships | 91,850 | 5.9% |
| Bulk carriers | 295,127 | 18.8% |
| **subtotal — the three this model carries** | **803,345** | **51.2%** |
| Container ships | 657,033 | 41.9% |
| everything else | 107,879 | 6.9% |

**51.2% is an UPPER bound, not the answer.** Tankers carry refined products
as well as crude, and bulk carriers carry iron ore and coal as well as
grain. M8 must argue the number down from here and write the reasoning
down; this pass supplies the sourced starting point, not the conclusion.

Sanity check for M8, so the restructure is not a surprise: 1,322.7 Mt ×
0.512 ≈ 677 Mt/yr against the current derived Suez ceiling of 540.58.
Same order of magnitude — the change is a correction, not an explosion.

### (b) Strait navigational-capacity studies — PARTIAL

* **Malacca**: `pemp_passages` gives "about 210 commercial ships are
  transiting each day". Usable as `capacity_basis: study`, still needing a
  tonnes-per-transit assumption.
* A Maritime Institute of Malaysia (MIMA) study putting Malacca's maximum
  carrying capacity at 122,640 vessels appeared in a **search summary
  only**. The study itself was not retrieved, so it is **not** a source and
  must not be cited as one. Worth a targeted hunt later.
* **Hormuz, Bab-el-Mandeb, Bosphorus: NOT FOUND this session.** No
  navigational-capacity study was located for any of the three. **Fallback:
  they keep their current derived peak-transit ceilings, relabelled
  `capacity_basis: observed_peak` at M8.** This is the honest outcome, and
  it means the project's single weakest number stays weak at its three most
  geopolitically loaded chokepoints — so say so on screen.

### (c) Port-to-port distance tables — STANDARD IDENTIFIED, NOT OBTAINED

**NGA Pub. 151, "Distances Between Ports"**, is the authoritative reference
and is what M7's spot-check should measure against. The official NGA
download (`msi.nga.mil`) returns **403 to automated fetch**, and a mirror at
`maritimesafetyinnovationlab.org` does the same, so **the document was not
read this session**.

A third-party JSON transcription exists at `github.com/kaklin/sea-routes`
(raw `PUB151_raw.txt` plus a Python parser). Its README states it is a
reformatting, not an official product, carries **no licence**, and has
**unapplied special-case corrections**. It is a convenience, not a source:
any distance taken from it is `recollection`-grade until checked against
Pub. 151 itself.

**Consequence for M7, which needs deciding before that milestone starts:**
the spot-check standard is not currently in hand. Either obtain Pub. 151 by
some route a browser can follow, or M7's spot-check compares the routing
package against a handful of independently published distances instead —
in which case say so, and do not call it a Pub. 151 check.

### (d) The two unit conversion constants — BOTH FOUND, both with a nuance

**Crude, barrels per tonne** (`jodi_conversion`). The standard table:

| | Barrels | Metric tonne | Cubic metres |
|---|---|---|---|
| Barrels | 1 | 0.136 | 0.159 |
| Metric tonne | **7.33** | 1 | 1.165 |
| Cubic metres | 6.289 | 0.858 | 1 |

with grade-specific values given as Brent 7.52 and Dubai 7.20 barrels per
tonne. JODI states explicitly that 7.33 is what is applied when a country
does not submit its own factor. So **7.33 is a defensible sourced default,
and the ±2% grade spread is a real uncertainty** worth recording rather
than hiding — Gulf crude sits nearer Dubai's 7.20 than the average.

**LNG, Bcf per million tonnes** (`doe_rglng_uprate`) — and this is a measure
trap in miniature. The document is an application to *change* the factor,
so it states both:

* **48.7 Bcf per million metric tons** — the 2015 basis, applied to LNG.
* **51.75 Bcf per million metric tons of dry natural gas** — DOE/FECM's
  current standard, citing 82 Fed. Reg. 41,573 (2017-09-01).

Both check out inside the document: 27 MTPA × 48.7 ≈ 1,318 Bcf/y (the
originally authorised volume) and 27 × 51.75 = 1,397.25 Bcf/y (the figure
printed in the application). **They are not interchangeable** — one converts
LNG, the other dry gas. M9 must pick the one matching what the source data
measures and record which, or it will move every LNG figure by 6%.

### (e) Country-level LNG imports for the big Asian buyers — NOT OBTAINED

The **IGU World LNG Report 2025** is the right source and its PDF URL is
known, but the file **exceeds the fetch size limit and was not read**.
Import volumes for Japan, South Korea, China and India did appear in a
search summary; they are **not recorded here and must not be cited**,
because a summary is not a consulted source.

**Fallback: the current figures stay as they are, tagged as they are.**
Fix #4 remains open. Route for next time: obtain the IGU report by a means
that can handle a large PDF, or use GIIGNL's annual report instead.

### (f) UAE, Canada and Brazil crude-only production — DIAGNOSIS CONFIRMED, FIGURES NOT OBTAINED

`eia_steo_3d` was re-read to test M1's claim that these three are simply
absent. **They are.** Table 3d's OPEC list is Algeria, Congo (Brazzaville),
Equatorial Guinea, Gabon, Iran, Iraq, Kuwait, Libya, Nigeria, Saudi Arabia
and Venezuela; its OPEC+ others are Azerbaijan, Bahrain, Brunei, Kazakhstan,
Malaysia, Mexico, Oman, Russia, South Sudan and Sudan. The UAE appears in
neither, and neither do Canada or Brazil. M1 read the table correctly.

Table 3d's own footnote names the route: historical data comes from **EIA
International Energy Statistics** (`eia.gov/international/data/world`). That
browser is JavaScript-driven and did not yield the table to a plain fetch.

**Fallback: the three keep their `eia_faq_709:total_liquids` tags and the
loader keeps warning about them.** Fix #5 remains open, and the
`crude_demand_basis` reconciliation stays in force.

Worth noting for whoever picks this up: Table 3d carries its own caveat,
verbatim — *"Differences in the reported historical production data across
countries could result in some inconsistencies in the delineation between
crude oil and other liquid fuels."* Even the fix will be fuzzy at the edges.

### Where this leaves the fix list

| fix | status after M6 |
|---|---|
| 1. Chokepoint capacities | **Panama sourced** (authority). **Suez sourced** as 2023 cargo tonnage (observed traffic, not a ceiling). **Malacca** has a study figure. **Hormuz, Bab-el-Mandeb, Bosphorus: no source found** — they stay derived and get relabelled. |
| 2. Measured distances | Standard identified (Pub. 151), **not obtained**. M7 needs a decision on its spot-check standard. |
| 3. Conversion constants | **Both sourced**, each with a documented nuance to resolve at M9. |
| 4. LNG imports by country | **Not obtained** — source identified, file too large to read. |
| 5. UAE/Canada/Brazil crude-only | **Not obtained** — diagnosis confirmed, route identified. |

Three of the six targets came back with usable sources, one partially, and
two empty. That is a normal result for a sourcing pass, and it is recorded
here so the next person does not repeat the same six hunts.

---

## M7 — measured sea distances (2026-08-25)

Fix #2 is done. All 96 genuine sea lanes are now measured by a routing tool
instead of read off a world map; 5 "sea" lanes and all 8 pipelines keep their
estimates, for reasons given below. Every one of the 109 cost coefficients
moved, because each is `derived` from a distance.

### The tool, and the probe that came before it

`searoute` 1.6.0, installed into the venv as a **build-time tool only** —
it is not in `requirements.txt`, exactly like `pypdf`. `engine/` never
imports it; `tools/build_world.py` does, when regenerating the dataset.

Per the working agreement's hard rule, its API was probed against the
installed version before a line was written against it. That probe earned its
keep immediately: the property holding traversed passages is
`traversed_passages`, not `passages`, and a guess at the latter returns
`None` silently rather than raising. Benchmarks, all physically correct:

| route | searoute | passages reported |
|---|---|---|
| Rotterdam → Singapore | 8,364.7 nmi | babalmandab, gibraltar, suez, malacca |
| Houston → Yokohama | 9,353.7 nmi | panama |
| Ras Tanura → Yokohama | 6,690.0 nmi | malacca, ormuz |
| Ras Tanura → Rotterdam | 6,515.1 nmi | ormuz, babalmandab, suez, gibraltar |

Rotterdam–Singapore is the canonical Suez benchmark; published figures put it
at 8,288 and 8,440 nmi, so 8,364.7 sits between them.

### Ports: chosen by hand, positioned by the tool

A node is a region; a route needs a point. Each node gets one representative
port. **Which port represents a node is a judgement** — that is recorded here
and in `tools/build_world.py`. **The coordinates are not**: they come from
searoute's bundled database of 3,955 ports, so they are tagged
`computed:searoute@1.6.0` rather than recalled, and are stored on the node as
`port` so a later phase does not have to re-derive them. A node's `xy` is
still the schematic map position and has nothing to do with geography — the
two must not be confused.

Two choices are load-bearing and must not be "tidied":

* **UAE is Das Island and Qatar is Ras Laffan, both INSIDE the Gulf.** Using
  Fujairah for the UAE — the obvious pick, since it is the famous oil
  terminal — would route Emirati crude around Hormuz and quietly delete the
  most important chokepoint story in the project.
* **Oman is Sohar, OUTSIDE Hormuz**, which is precisely why the Saudi and UAE
  bypass pipelines terminate there.

Three countries have more than one coast and cannot be one point. The
dataset's own edge notes say which coast each lane leaves from, so the port
follows the note: Russia is Novorossiysk (Black Sea) by default, Primorsk for
the Baltic lane to north-west Europe, and Nakhodka for the Pacific lane to
Japan; Canada is Vancouver by default and Halifax for the Atlantic crossing.

### The rule that saved the Cape routes

**Canals are a choice; straits are geography.** Several lanes exist precisely
so that closing a canal has an alternative, and say so in their notes —
`saudi_arabia→europe_nw` is annotated *"around the Cape of Good Hope — the
long way, no canal"*. Left to itself the router sent those lanes through
Suez, because Suez is shorter. That would have collapsed them onto the canal
routes and **removed the Cape alternative from the model entirely** — the
single worst thing this milestone could have done.

So a lane is computed with any canal its chokepoint list omits *restricted*,
and the result is the route the lane actually means. Straits are never
restricted: you cannot leave the Gulf without passing Hormuz, so where the
router reports a strait, geography wins.

This exposed a significant Phase 1 error. The Cape lanes were priced at
roughly their *Suez* distance:

| lane | M1 estimate | measured (Cape) | via Suez, for comparison |
|---|---|---|---|
| `saudi_arabia__europe_nw` | 11,500 km | **20,954 km** | ~12,065 km |
| `qatar__europe_nw` | 11,300 km | **20,780 km** | — |
| `united_states__india` | 14,000 km | **22,846 km** | — |

The Cape was therefore about 75% too cheap in Phase 1, which made closing
Suez far less painful than it should have been. **Every Suez result before
M7 understated the damage.**

### Five "sea" lanes that are not sea routes

These keep their map estimates and stay `recollection`. That is the honest
outcome, not a gap to close by inventing numbers, and the M7 invariant
excludes them by name with this list as the written reason:

| lane | why a routing tool cannot measure it |
|---|---|
| `caspian__china` | the Caspian is landlocked; pipeline and rail |
| `caspian__europe_med` | landlocked; pipeline plus a short sea leg |
| `caspian__turkey` | landlocked; the BTC pipeline corridor |
| `russia__china` | the M1 note itself says "overland rail and road" |
| `canada__united_states` | the M1 note itself says "pipeline and rail" |

Finding that two of these were already labelled overland *by M1's own notes*
while carrying a `mode: sea` edge is worth flagging: the dataset has always
modelled some overland trade as shipping. That is a modelling question, not a
distance one, and it is not fixed here.

### The routing tool checked the dataset back

searoute reports which passages each route traverses, so the hand-assigned
chokepoint lists could be checked against measurement for the first time.
**93 of 96 agreed exactly.** The three that did not were all dataset errors,
and all three are corrected in this milestone:

| lane | M1 said | measured | correction |
|---|---|---|---|
| `russia__india` | suez, bab_el_mandeb | + **bosphorus** | Novorossiysk is in the Black Sea; the lane must transit the Bosphorus first. M1 missed it. |
| `russia__north_africa` | bosphorus, **suez** | bosphorus only | Novorossiysk → Alexandria is Black Sea to Mediterranean. Suez leads the other way, to the Red Sea. Over-assigned. |
| `australia__india` | **malacca** | none | Dampier → Sikka crosses the open Indian Ocean. Malacca is thousands of km off that track. Over-assigned, which overstated Malacca's utilization and would have wrongly stranded this lane in a closure. |

These are topology changes, not distance changes, so they are called out
separately in `BUILDLOG.md` rather than folded into the distance story.

### Spot-check against NGA Pub. 151 — 22 pairs

**Provenance, stated plainly.** The official NGA download returns 403 to an
automated fetch, so Pub. 151 itself was not obtained. The figures below were
read on 2026-08-25 from a **third-party transcription**
(`github.com/kaklin/sea-routes`, `PUB151_raw.txt`), which its own README
describes as a reformatting, not an official product, with no licence and
unapplied corrections. **It is used only to check searoute. No figure from it
enters `world.json`.** This is the M6 memo's documented fallback, and it is
not a Pub. 151 check in the strict sense — call it what it is.

Distances in nautical miles. Discrepancies over 5% are flagged, as the
milestone requires:

| from | to | Pub. 151 | searoute | diff |
|---|---|---|---|---|
| Bandar Abbas | Singapore | 3,381 | 3,430 | +1.5% |
| Aden | Penang | 3,344 | 3,401 | +1.7% |
| Abu Dhabi | Penang | 3,221 | 3,278 | +1.8% |
| Abu Dhabi | Singapore | 3,517 | 3,592 | +2.1% |
| Aden | Singapore | 3,631 | 3,716 | +2.3% |
| Abu Dhabi | Belawan | 3,188 | 3,264 | +2.4% |
| Aden | Port Sudan | 658 | 677 | +2.9% |
| Aden | Djibouti | 133 | 128 | −3.4% |
| Aden | Mumbai | 1,657 | 1,713 | +3.4% |
| Abu Dhabi | Fremantle | 5,045 | 5,255 | +4.2% |
| Aden | Maputo | 2,953 | 3,084 | +4.4% |
| Bandar Abbas | Karachi | 643 | 671 | +4.4% |
| Aden | Karachi | 1,472 | 1,539 | +4.5% |
| Aden | Beira | 2,610 | 2,727 | +4.5% |
| Aden | Port Louis | 2,341 | 2,456 | +4.9% |
| **Aden** | **Ras Tanura** | **1,773** | **1,866** | **+5.2%** |
| **Aden** | **Mina Al Ahmadi** | **1,897** | **2,007** | **+5.8%** |
| **Abu Dhabi** | **Mumbai** | **1,187** | **1,260** | **+6.1%** |
| **Aden** | **Bandar Abbas** | **1,453** | **1,541** | **+6.1%** |
| **Abu Dhabi** | **Aden** | **1,593** | **1,703** | **+6.9%** |
| **Aden** | **Mombasa** | **1,602** | **1,744** | **+8.8%** |
| **Aden** | **Dar Es Salaam** | **1,740** | **1,895** | **+8.9%** |

**Median |difference| 4.4%, maximum 8.9%, and a mean bias of +4.4%.** Seven
of the 22 exceed 5%; all seven are on the high side.

The bias is systematic, not random: searoute walks a discrete maritime graph,
so its paths are slightly longer than the optimal tracks Pub. 151 records.
**That matters far less than the raw number suggests**, because the LP
compares routes against each other. A near-uniform +4% on every lane scales
all freight costs together and changes no routing decision; only the *spread*
can, and at 1.5–8.9% it is tight. The error that was replaced was not 4% —
the Cape lanes were out by 75%.

A separate check, deliberately excluded from the table: very short
coastal hops are where this tool is weakest. Amsterdam → Rotterdam is 67 nmi
in Pub. 151 and 144 from searoute (+115%), because it routes around by sea
rather than through inland waterways. **No lane in this dataset is a short
coastal hop**, so it does not bite here — but anyone adding one should know.

### What re-solving did

Measured against the frozen Phase 1 baseline (`tools/snapshot.py`):

* **Total system cost 12,185.04 → 12,773.88 (+4.83%).** Distances rose on
  balance (median lane +14.3%), so the world's freight bill rose with them.
* **69 flows changed, 67 determinate prices moved, no new shortages.**
* **Chokepoint utilization:** Bab-el-Mandeb 0.576 → 0.423, Suez 0.503 →
  0.363, Bosphorus 0.205 → 0.228, Hormuz 0.592 → 0.589, Malacca 0.271 →
  0.272. Nothing saturates; the baseline stays undisturbed.

**The M2 short-hop relaying deferral is settled, and it settled itself.**
M2 logged that `southeast_asia → china` and `japan → south_korea` carried
crude the destination could import directly, and said measured distances
would decide it. They did: `southeast_asia__china` crude went **278.5 Mt →
0**, and `saudi_arabia__southeast_asia` **275.1 → 0**, replaced by
`saudi_arabia__china` 0 → 128.7 and `uae__china` 0 → 161.8. With real
distances the relay is no longer cheaper than sailing direct. Fix #2 has
therefore also closed an M2 deferral.

**One distortion introduced, and worth watching.** `canada__united_states`
keeps its 1,500 km estimate because it is overland, while every sea lane
around it grew. That made it relatively cheaper, and LNG on it rose 21.3 →
111.0 Mt. A 1,500 km rail lane moving 111 Mt of LNG a year is not physical.
The root cause is older than M7 — M1 gave that overland edge `mode: sea` and
all three commodities — but M7 made it more attractive. Candidate fix for a
later milestone; noted rather than quietly patched.

### Census after M7

| tier | before | after |
|---|---|---|
| sourced | 72 | 72 |
| derived | 206 | 206 |
| `computed:searoute@1.6.0` | 0 | **156** |
| recollection | **149** | **53** |
| total quantities | 427 | 487 |

The 156 computed are 96 lane distances plus 60 port coordinates (30 ports ×
lon/lat). The Phase 2 spec predicted recollection would land near 48; it is
53, because five lanes turned out not to be sea routes and honestly kept
their estimates. The spec said census expectations are stated, not gated —
this is the stated expectation meeting reality, and reality is 5 higher.

---

## M8 — chokepoint ceilings (2026-08-25)

The dataset's single weakest number, and the one every saturation claim in
the project rests on. Before M8 a chokepoint had one capacity, derived from
peak observed oil transit, and the panel showed the same blanket caveat on
all six. After M8 it has two numbers and a label saying what kind of ceiling
it is — because three of the six are much weaker than the other three, and
the old presentation hid that.

```
capacity  =  capacity_real  x  modelled_share
```

* **`capacity_real`** — the best available ceiling on ALL cargo through the
  passage, Mt/yr.
* **`modelled_share`** — the fraction of it that crude oil, LNG and grain can
  claim. `derived` in every case, argued per chokepoint below.
* **`capacity_basis`** — `authority`, `study` or `observed_peak`. What kind
  of ceiling `capacity_real` is.

**Why the share exists at all.** A published capacity covers containers,
cars, ore and everything else. This model carries three commodities. Handing
the solver a raw published figure would lift Suez's ceiling far above
anything the model can route, and Suez would never saturate again — deleting
"which chokepoint saturates next", which is half the point of the project.
A better-sourced number that makes the model answer a worse question is a
regression, not progress.

### Which of these documents was read, and when

M8 uses three sources, all first retrieved by M6's pass and all listed in its
table above. Their status, precisely, because "M6 found it" is not the same
claim as "I read it":

* **`acp_ops_2512`** (Panama) — **re-retrieved and re-read on 2026-08-25**,
  this milestone. The capacity quote below is checked against the PDF text,
  not against M6's transcription of it. It confirmed M6 exactly, and it also
  settled a question M6 left open: the advisory publishes **no cargo
  tonnage**, only transit counts, which is why Panama needs a derived
  tonnes-per-transit at all.
* **`pemp_passages`** (Malacca, Panama, Suez cross-check) — **re-retrieved
  and re-read on 2026-08-25.** It confirmed M6's three transit-capacity
  quotes and yielded one figure M6 did not record: each passage's share of
  global maritime trade (Malacca ~30%, Suez ~15%, Panama ~5%). That new
  figure is what makes Malacca's and Panama's ceilings expressible in Mt/yr.
* **`sca_2023`** (Suez) — **not re-read this milestone.** The figures used
  here are M6's transcription of the SCA's annual report: the year-by-year
  transits / net tonnage / cargo tonnage table and the 2023 ship-type split.
  M6 retrieved and read that PDF and wrote the numbers into this file, which
  is exactly what the memo exists for. The chain is intact and it is one link
  long, but it is a link, and this sentence is where it is recorded.

### `capacity_basis` and `src` are different claims

Easy to conflate, and worth stating once. **`src` says how a number was
MADE** — retrieved, arithmetic on retrieved figures, tool-computed, recalled.
**`capacity_basis` says what the number IS.** Panama's `capacity_real` is
tagged `derived`, because it is arithmetic across three documents; its basis
is `authority`, because the ceiling that arithmetic converts is the canal
authority's own statement of its maximum sustainable capacity. Both labels
are true and they are not redundant.

### The measure trap, avoided for the fourth time

The Suez Canal Authority publishes **net tonnage** and **cargo tonnage** as
two different tables, and for 2023 they read 1,568,257 and 1,322,733 thousand
tonnes. Net tonnage is a measure of a ship's earning **volume**, not a mass.
Building a ceiling from the net-tonnage column would have used a volume as a
mass — after the crude-vs-total-liquids trap M1 caught twice and the
SCNT trap M6 caught. **Only the cargo column is in this model's units**, and
that is the column `capacity_real` uses.

And **2023, not 2025**: Suez cargo fell to 464.4 Mt in 2025 under the Red Sea
disruption. Using a crisis year as a *ceiling* would bake that collapse into
the undisturbed baseline — the same mistake M1 avoided by choosing 2025 over
2026 for production.

### The six ceilings, and the argument for each share

| chokepoint | `capacity_real` Mt/yr | basis | share | `capacity` Mt/yr | was |
|---|---:|---|---:|---:|---:|
| Hormuz | 1,546.1 | `observed_peak` | 1.00 | 1,546.1 | 1,546.1 |
| Malacca | 2,645.5 | `study` | 0.40 | **1,058.2** | 1,924.9 |
| Suez | 1,322.7 | `observed_peak` | 0.255 | **337.3** | 540.6 |
| Bab el-Mandeb | 463.8 | `observed_peak` | 1.00 | 463.8 | 463.8 |
| Panama | 470.4 | `authority` | 0.22 | **103.5** | 320.7 |
| Bosphorus | 369.9 | `observed_peak` | 1.00 | 369.9 | 369.9 |

**Every ceiling that moved got tighter.** That is the right direction for a
project about saturation: a looser ceiling would have made the interesting
question unanswerable.

#### Panama — `authority`. The only real engineering ceiling of the six.

`acp_ops_2512`, verbatim, re-read on 2026-08-25:

> The normal transit capacity of the Panamax locks is 34-36 vessels per day,
> and in the Neopanamax locks is 9-11 vessels per day, depending on vessel
> mix, transit restrictions, and other factors. The maximum sustainable
> capacity of the Panama Canal (Panamax and Neopanamax locks) is
> approximately 36-38 vessels per day.

Take the midpoint, 37/day, against December 2025's actual 34.68/day — so the
authority states 6.7% of headroom above what the canal was running. The ACP
publishes **no cargo tonnage**, so the conversion to Mt/yr is derived:
`pemp_passages` puts Panama at ~5% of global maritime trade against Suez's
~15%, so Panama ≈ 1,322.7 ÷ 3 = 440.9 Mt/yr observed, × 37/34.68 = **470.4
Mt/yr**. That implies ~34.8 kt of cargo per transit, which is sane for a
Panamax-and-Neopanamax mix and comfortably below Suez's directly measured
50.0 kt.

*Share 0.22.* Sourced oil transit is 2.8 million b/d = 139.4 Mt/yr, 29.6% of
`capacity_real`, and that figure is crude **plus products**. Panama's
petroleum traffic is dominated by US Gulf refined products and LPG rather
than crude, so crude is taken as a third of it — 9.9%. Grain and LNG are
Panama's signature modelled cargoes, both US Gulf to Asia, and together they
exceed the crude: roughly 12 points more. **0.22.**

**This is the least anchored share of the six** — no ship-type or commodity
split was found for Panama, unlike Suez. Flagged rather than smoothed over.

#### Suez — `observed_peak`, and the share with the best evidence behind it

`sca_2023` gives 26,434 transits carrying 1,322,733 thousand tonnes of cargo:
the busiest year in the authority's own table. But the SCA publishes what
passed, not what could pass, so this is **observed traffic and the basis says
so**. Cross-check: `pemp_passages`' "about 100 [transits] per day" implies
36,500/yr against 2023's actual 26,434, putting this ceiling at ~72% of the
textbook throughput maximum. Conservative — and it avoids a
tonnes-per-transit assumption entirely, which the textbook route would have
required.

*Share 0.255,* and this is the one built on real evidence rather than
judgement alone. `sca_2023` breaks 2023 traffic down by ship type (net
tonnage): tankers **26.6%**, LNG ships **5.9%**, bulk carriers **18.8%** —
**51.2%** for the three vessel classes this model's commodities travel in.
That is an **upper bound**, not the answer, because tankers also carry
refined products and bulkers also carry ore and coal. Argued down:

| | reasoning | share |
|---|---|---:|
| crude | half of tanker traffic — Suez is a products artery (Gulf→Europe diesel and jet, Russian products heading east) | 13.3% |
| grain | a third of dry bulk — Suez bulk is grain-weighted, but carries coal, iron ore and fertiliser too | 6.3% |
| LNG | LNG ships carry LNG; maps 1:1 | 5.9% |
| | | **25.5%** |

**Conservative in one known direction, and this is worth stating because it
cuts the other way from every adjustment above.** These are shares of *net*
tonnage, and tankers and bulk carriers carry more cargo per net ton than
container ships do. So the true share of *cargo* tonnage is **higher** than
0.255. The share is left where the arithmetic put it rather than nudged up,
because a lower ceiling makes saturation easier to reach, and erring toward
"this could bind" is the safe direction for this project.

#### Malacca — `study`

`pemp_passages` puts Malacca at ~30% of global maritime trade against Suez's
~15%, so twice Suez's sourced cargo tonnage: **2,645.5 Mt/yr**. The same
source's "about 210 commercial ships are transiting each day" implies 34.5 kt
per transit at that tonnage — a cross-check, not a second number, and
consistent with Panama's 34.8 kt and below Suez's 50.0 kt because a count of
*commercial ships* through a strait includes regional traffic that a canal
transit list does not. **This ceiling sits at observed traffic with no
headroom above it, so it is conservative.**

*Share 0.40.* Sourced oil transit is 24.9 million b/d (4Q25) = 1,239.9 Mt/yr,
46.9% of `capacity_real`, again crude plus products. Unlike Suez, **Malacca
is primarily the Gulf-to-Northeast-Asia crude artery**, so crude is taken as
two-thirds of it — 31.3%. Qatari LNG bound for Northeast Asia and Asia-bound
grain add roughly 9 points more. **0.40.**

#### Hormuz, Bab el-Mandeb, Bosphorus — `observed_peak`, share 1.0 by construction

M6's hunt for navigational-capacity studies came up empty for all three
(target (b), "NOT FOUND this session"). Per the Phase 2 spec they keep the
number M1 derived, **relabelled rather than upgraded** — the value is
unchanged to the last decimal.

**Their `modelled_share` is 1.0, and that is a statement about the shape of
the number, not a claim about the water.** For these three, `capacity_real`
is *already* a three-commodity ceiling — peak observed oil transit × a
non-oil cargo factor × 1.15 headroom — so the share's job was done inside
`capacity_real` and there is nothing left to take a fraction of. It does not
mean nothing but oil, LNG and grain transits Hormuz. `capacity_basis:
observed_peak` is what carries the warning, and the panel now says it in
words: *"NO capacity figure has been found for this passage. The ceiling is
inferred from the highest observed traffic, which is what the water carried,
not what it could carry."*

So the project's weakest number stays weak at its three most geopolitically
loaded chokepoints. That is the honest outcome M6 predicted, and it is now
visible on screen instead of buried in this file.

### Two assumptions, recorded rather than smuggled

1. **`pemp_passages` does not say whether its global-trade shares are by
   tonnage or by value.** Both Malacca and Panama's `capacity_real` depend on
   reading them as tonnage. The tonnage reading is what survives its own
   sanity check: it implies ~34.5 and ~34.8 kt per transit against Suez's
   directly measured 50.0 kt — lower, which is what a strait full of regional
   traffic and a canal full of Panamaxes should give. If the shares turn out
   to be by value, both figures move and this note is where to start.
2. **Suez's crude/products and grain/dry-bulk splits are judgement**, not
   sourced. They are the weakest step in the best-evidenced share, which is
   worth sitting with: the ship-type table is real, what those ships carry is
   inferred.

### What re-solving did — nothing, and that is the finding

Measured against `snapshots/current.json` (the M7 sign-off):

```
total system cost: 12,773.8759 -> 12,773.8759  (+0.0000, +0.000%)
flows          : no change
prices (det.)  : no change
shortages      : no change
capacities     : 3 changed
utilizations   : 2 changed
```

**A ceiling only changes the answer if it binds, and none of these did.**
Verified rather than argued: every one of the seven shipped scenarios was
re-solved against both the old and the new ceilings, and all seven came back
bit-identical in total cost with **zero flows differing**. Hormuz is the only
chokepoint that saturates in any scenario, and its ceiling did not move — so
**the 2026 backtest is untouched by M8**, and M10 re-derives its throttle
factor for reasons that have nothing to do with this milestone.

What did change is what the model *reports about pressure*:

| | baseline before | baseline after |
|---|---:|---:|
| Suez | 36.3% | **58.2%** |
| Malacca | 27.2% | **49.4%** |
| Panama | 0.0% | 0.0% |

and under shock the difference is sharper still. With Suez closed, Malacca
now reads **66.9%** where the old ceiling would have shown 36.8%; Bosphorus
reads 65.9%. Malacca was effectively invisible as a constraint before this
milestone — permanently a quarter full — and is now a legible second-order
chokepoint. **That is what the restructure bought: not different behaviour,
but an honest reading of how much room is left.**

**No chokepoint saturates in the baseline**, which the Phase 2 spec made a
tripwire and which is now a test
(`test_no_chokepoint_saturates_in_the_baseline`) rather than something
waiting to be noticed. Panama at 0.0% remains expected, not a bug: its real
traffic is containers and vehicles, which this model does not carry.

### Census after M8

| tier | after M7 | after M8 |
|---|---|---|
| sourced | 72 | **73** |
| derived | 206 | **217** |
| `computed:searoute@1.6.0` | 156 | 156 |
| recollection | 53 | 53 |
| total quantities | 487 | **499** |

Twelve new quantities: six `modelled_share` and six `capacity_real`. Eleven
are `derived`; the twelfth is Suez's `capacity_real`, the one real figure in
this milestone that arrived in the model's own units, tagged `sca_2023`.
**Recollection did not move**, which is correct — M8 replaced derived numbers
with better-argued derived numbers and one sourced one. The recollection
count falls at M9.

---

## M9 — the residual figures (2026-08-25)

Three targets, all three hit, and **one of them broke the baseline in an
instructive way.** Read the LNG section below before trusting any LNG number
in this dataset.

### The route M6 could not open, opened

M6 recorded two hunts that failed for the same reason: EIA's International
Energy Statistics browser is JavaScript-driven and "did not yield the table
to a plain fetch." That is what blocked crude-only production for the UAE,
Canada and Brazil, and it is what left the LNG import volumes unsourced.

M9 opened it with a real browser. The page loads its data from its own
unauthenticated JSON API, `/international/api/series_data/data`, keyed as
`INTL.<product>-<activity>-<ISO3>-<unit>.A`. The product and activity codes
came from `/international/api/products/data` and `/api/activities/data`
rather than from memory: **product 57 is "crude oil including lease
condensate"**, **product 26 is "dry natural gas"**, **activity 1 is
production** and **activity 3 is imports**.

The series were validated against figures the dataset already holds before
anything was taken from them:

| | EIA IES 2025 | STEO 3d 2025 | |
|---|---:|---:|---|
| United States | 13,586 kb/d | 13.59 | **matches** |
| Saudi Arabia | 9,556 | 9.33 | +0.23 |
| Iraq | 4,388 | 4.33 | +0.06 |
| Russia | 9,885 | 9.12 | **+0.77** |

**That disagreement is a finding, not noise.** The US matches exactly and the
OPEC+ producers do not, which is what you would expect if STEO reports those
countries on the OPEC+ quota basis — crude excluding condensate — while IES
reports crude *including lease condensate*. Russia's ~0.77 M b/d gap is the
right size for Russian condensate. This is inference from the pattern, not
something either document states, and it is flagged here rather than asserted
in the dataset.

**Consequence, stated plainly:** the three nodes M9 fixed now sit on IES's
crude-including-lease-condensate basis, while the Gulf producers and Russia
remain on STEO's slightly narrower one. For Canada and Brazil that is no
inconsistency at all — they are not OPEC+, so STEO would draw on IES for them
anyway. It leaves exactly **one** node, the UAE, on a marginally broader crude
measure than its OPEC neighbours. That is a far smaller mismatch than the one
it replaced (crude vs *total liquids*), and it is now the residue rather than
the problem.

### (f) Crude-only production — the total-liquids mismatch is retired

| node | was (2023 total liquids) | now (2025 crude + lease condensate) | change |
|---|---:|---:|---:|
| Canada | 5.76 M b/d → 286.8 Mt/yr | 4.964 → **247.2 Mt/yr** | −13.8% |
| Brazil | 4.28 → 213.1 | 3.769 → **187.7** | −11.9% |
| UAE | 4.16 → 207.1 | 3.771 → **187.8** | −9.4% |

**The loader now runs warning-free**, and `eia_faq_709:total_liquids` has gone
from 3 quantities to 0. `test_total_liquids_mismatch_is_warned_not_hidden`
has flipped to `test_total_liquids_mismatch_is_retired` — and it does two
things, because a test that only asserts the warning is absent would pass
just as happily if someone deleted the check. It asserts the mismatch is gone
**and** injects a synthetic `:total_liquids` tag to prove the detector still
bites.

M9 also re-read STEO 3d to re-check M6's claim that the UAE is simply absent
from it. It is: **the itemised OPEC members sum to exactly 24.63, the stated
OPEC total**, so the UAE is not inside that aggregate either.

### (d) The two conversion constants — one confirmed, one moved

**Crude: 7.33 barrels per tonne, and the value does not move.** The standard
factor table in `jodi_conversion` reads barrel 0.136 t / tonne 7.33 bbl / m³
6.289 bbl, with grade-specific values of **Brent 7.52** and **Dubai 7.20**.
M1 recalled 7.33 and the document says 7.33, so only the label changed,
`recollection` → sourced. Worth keeping in view: the ±2% grade spread is real,
and Gulf crude sits nearer Dubai's 7.20 than the average — so Gulf tonnages
carry about 2% of unstated uncertainty in the direction of being *understated*.

*(A note on the citation: the document is an OPEC Secretariat presentation
delivered at a Joint APEC/JODI workshop, hosted on jodidata.org. M6's table
called it "JODI — Conversion Factors"; the authorship is OPEC's.)*

**LNG: 48.0 → 48.7 Bcf per million tonnes, and choosing that number is a
measure decision.** `doe_rglng_uprate` states two factors and they are not
interchangeable:

* **48.7** Bcf per million metric tons **"of natural gas"** — the factor the
  2015 application derived from a terminal's rated output in MTPA of **LNG**.
* **51.75** Bcf per million metric tons **"of dry natural gas"** — DOE's
  standard factor, citing 82 Fed. Reg. 41,573.

A tonne of LNG carries heavier hydrocarbons than a tonne of dry gas, so it
regasifies to *less* volume — which is why 48.7 < 51.75. **Every LNG figure
in this dataset comes from EIA reporting LNG trade in Bcf/d**, so 48.7 is the
matching factor. It moves every LNG quantity down by 1.44%.

**And the document itself is arguing the other way, which is worth knowing
before someone "corrects" this.** The RGLNG filing is an *application asking
DOE to apply 51.75 to LNG* on heating-value grounds. It is a request, not
settled practice. Adopting it would move every LNG figure by +6.3%.

### (e) LNG imports — three of the big four sourced, and why not the fourth

EIA IES publishes **dry natural gas imports, not LNG imports.** That series
is only usable where a country's gas imports *are* its LNG imports — i.e.
where it has no import pipeline.

| node | was (recollection) | now | source |
|---|---:|---:|---|
| Japan | 8.0 Bcf/d | **8.51** (3,107 Bcf in 2024 ÷ 365) | `eia_ies` |
| South Korea | 5.5 | **6.10** (2,228 ÷ 365) | `eia_ies` |
| India | 3.5 | **3.53** (1,289 ÷ 365) | `eia_ies` |
| China | 8.5 | 8.5 (unchanged) | `derived` from `eia_lng_2025` |

Japan is an island; South Korea's only land border is closed; India's import
pipelines (TAPI, IPI) were never completed. **China is the excluded case, and
the data shows why rather than being asserted:** China's 2024 dry gas imports
were 6,307 Bcf/yr = **17.3 Bcf/d** against LNG imports near 10 — the balance
is Central Asian and Russian pipeline gas. Using the gas series for China
would have close to doubled its LNG demand.

China's figure is instead arithmetic on a retrieved document: `eia_lng_2025`
reports "a 15% (1.5 Bcf/d) reduction in imports to China", so 2024 was 10.0
and 2025 was 8.5 Bcf/d. That confirms M1's recalled 8.5 exactly, and the tag
moves `recollection` → `derived`.

### THE FINDING: sourcing the demand side alone broke the LNG balance

**World LNG went from +1.2% surplus to −1.1% deficit, and the baseline now
carries a 4.1 Mt shortage.** Turkey goes short 3.36 Mt and Argentina 0.75 Mt,
and because demand is inelastic, *every* LNG price in the world jumps to
roughly the shortage penalty — from single digits per tonne to ~1,000.

The cause is arithmetic and was confirmed rather than guessed. Reconstructing
the pre-M9 world from the new one reproduces M1's documented +1.2% exactly:

```
pre-M9   production 382.5   consumption 377.9   (+1.2%)
post-M9  production 377.0   consumption 381.1   (-1.1%)
```

The conversion change scales both sides equally and cannot move the balance.
**The whole swing is the +8.6 Mt/yr that the corrected Japanese and Korean
figures added to demand** — against a pre-existing surplus of only 4.6 Mt.

**Why this was always going to happen, which is the part worth keeping.**
Global LNG trade is an *identity*: every tonne imported was exported. But
this model carries 31 nodes, not 190 countries, and its omissions run both
ways. It has no Trinidad, Papua New Guinea, Mozambique or Peru on the export
side (~25 Mt), and no Taiwan (~21 Mt), Thailand, Pakistan or Bangladesh on
the import side. **Those roughly cancelled, and that cancellation is the only
reason the LNG balance ever looked healthy.** It was luck, not structure.
Sourcing three importers upward was enough to tip it.

Two further measurements pin the diagnosis:

* Model LNG supply is **377 Mt/yr against a sourced global total of 422**
  (`eia_lng_2025`: 56.3 Bcf/d in 2025) — 11% low.
* **14% of that supply (51 Mt) is still `recollection`** — west_africa 16.5,
  north_africa 13.5, oman 10.5, uae 6.0, norway 4.5 — while the demand side
  is now sourced for every large buyer.

So the supply side is both the weaker-sourced and the likelier-understated
half. **Deferred to M9.5 by the human's decision (2026-08-25):** hardening
LNG supply. Not fixed inside M9, because closing a 45 Mt gap by inflating
five recalled numbers until the shortage disappears is exactly the "quietly
tune it until it stops happening" move this project forbids at chokepoints,
and the same rule applies here.

**Until M9.5, treat every LNG price in this dataset as unusable.** They are
all pinned near `SHORTAGE_PENALTY` and carry no information about relative
scarcity between regions. Crude and grain are unaffected and are strictly
better than before M9.

**`shock.verify_prices()` was run on this baseline and came back clean** —
all prices verified by re-solving. The kink degeneracy that CLAUDE.md has
carried as an inherent open risk since M3 got its first genuine chance to
appear here, in a world where LNG supply is exactly exhausted, and did not.

### What re-solving did

Measured against `snapshots/current.json` (the M8 sign-off):

* **Total system cost 12,773.88 → 17,049.90 (+33.5%)**, almost all of it the
  shortage penalty on 4.1 Mt of unmet LNG demand rather than freight.
* **32 flows changed, 13 determinate prices moved, 2 shortages opened.**
* **The crude reroute is real and explainable.** Cutting 84.5 Mt of Canadian,
  Brazilian and Emirati production out of the world forces Europe to buy from
  elsewhere: `iraq → europe_med` crude rises 50.5 → 109.5 Mt,
  `qatar → europe_med` closes entirely and that cargo goes to China instead,
  and Russian crude swings 39.6 Mt from the China pipeline to the Europe
  pipeline. Canada's own exports to Europe fall 122.3 → 82.7. Nobody told the
  model that removing NGLs from three producers would make Iraq Europe's
  marginal barrel; it worked that out from the graph.
* **No chokepoint saturates in the baseline** — M8's tripwire still holds.

### Census after M9

| tier | after M8 | after M9 |
|---|---|---|
| sourced | 73 | **78** |
| derived | 217 | 218 |
| `computed:searoute@1.6.0` | 156 | 156 |
| recollection | 53 | **47** |
| total quantities | 499 | 499 |

Six quantities left recollection: the two conversion constants and the four
LNG import figures (three sourced, China derived). Five joined the sourced
tier via `eia_ies`, `jodi_conversion` and `doe_rglng_uprate`; the
`eia_faq_709:total_liquids` tier went from 3 to **0**.

The Phase 2 spec projected recollection "well below 48" after M9. It is 47.
The spec's own arithmetic assumed M7 would land at 48 and it landed at 53, so
M9 removed the six it could and the shortfall is inherited, not new.

The remaining 47 break down as **28 node production/consumption figures** and
**19 edge quantities** — the 8 pipeline distances and 5 overland/landlocked
lanes that a sea-routing tool cannot measure (both deliberate, see M7), plus
**6 pipeline capacities** that no hunt has yet reached: the Russia–China,
Russia–Europe, Russia–Ukraine, Canada–US and two Caspian lines. Those six are
worth naming, because pipeline capacity is what decides how much Gulf and
Russian crude can escape a closed strait — they are load-bearing in exactly
the scenarios this project exists to run. Census expectations are stated, not
gated, and this is the stated expectation meeting reality one more time.

---

## M9.5 — the LNG balance, reconciled (2026-08-25)

M9 sourced LNG demand, left supply on recollection, and broke a global
identity: world LNG supply came out *below* world LNG demand, so the
undisturbed baseline carried a 4.1 Mt shortage and every LNG price sat at the
penalty. This milestone fixes it. **The diagnosis was twice not what was
expected, and both surprises are worth recording.**

### Surprise 1: the five recalled producers were roughly right

The M9 entry pointed here — 51 Mt of LNG supply, 14% of the total, sitting on
recollection across five producers. The obvious story was that they were
understated. **They were not.** Checked against EIA IES dry natural gas
exports (2024, Bcf/d):

| node | recalled | measured | verdict |
|---|---:|---:|---|
| west_africa | 2.20 | **2.24** (Nigeria 1.79 + Angola 0.45 + Gabon 0) | confirms |
| oman | 1.40 | **1.55** | close |
| uae | 0.80 | **0.78** | confirms |
| norway | 0.60 | *unusable* — 12.19 total, almost all piped to Europe | keeps recollection |
| north_africa | 1.80 | *unusable* — Algeria 4.73, mostly Medgaz and Transmed | keeps recollection |

Sourcing all three usable ones moves the world balance by **less than 0.2
Bcf/d**. Had M9.5 stopped at "harden the supply side", it would have hardened
the right numbers and not fixed the problem.

Norway and north_africa **stay `recollection` by measurement rather than by
neglect**, and their notes now carry the measurement that disqualified the
series — which is a better state than before, even though the tier did not
change.

### Surprise 2: the error was in European demand

`eia_lng_2025` reports European LNG imports rising **29% (3.8 Bcf/d)** in
2025. That pins the total: 3.8 ÷ 0.29 = 13.1 Bcf/d in 2024, so **16.9 Bcf/d
in 2025**. The dataset carried **20.0** across europe_nw (12.0), europe_med
(6.0) and the UK (2.0) — **18% too high**.

M1's own note on europe_nw *mentions* the +29% but never anchored the total
to it, so three separately-plausible figures summed to something the source
contradicts. The three are now shares of the sourced total, in M1's original
proportions:

| node | was | now | tier |
|---|---:|---:|---|
| europe_nw | 12.0 | **10.14** | derived from a sourced total |
| europe_med | 6.0 | **5.07** | derived from a sourced total |
| united_kingdom | 2.0 | **1.69** | was recollection |

**The total is sourced; the 60/30/10 split is not** and stays derived.
Türkiye is excluded — `eia_lng_2024` says "Europe (including Türkiye)" when
it means to include it, so plain "European countries" reads as excluding it,
and turkey keeps its own recalled 1.5.

### And one aggregation bug: southeast_asia counted Malaysia alone

The `southeast_asia` node stands for Malaysia, Brunei, Indonesia, Vietnam,
the Philippines, Thailand and Singapore everywhere else in the dataset — its
crude note reads "Malaysia 0.37 + Brunei 0.09", its grain notes name
Indonesia, Vietnam and the Philippines. **Its LNG production counted Malaysia
and nothing else.**

| | was | now |
|---|---:|---:|
| production | 3.70 (Malaysia) | **6.40** (Malaysia 3.78 + Indonesia 2.00 + Brunei 0.62) |
| consumption | 1.00 (recollection) | **3.98** (regional gas imports) |
| net export | +2.70 | **+2.42** |

Both sides were wrong and **they were wrong in the same direction**, so the
node's *net* position barely moved — and the net is all that reaches the rest
of the world, since a net exporter meets its own demand across the free
domestic arc. Fixing only the production side would have manufactured 2.7
Bcf/d of LNG that does not exist. **That is M9's error exactly, and it was
one edit away from being repeated.**

Consumption is taken **gross on purpose**: some of that 3.98 is Myanmar
pipeline gas into Thailand and some is intra-regional piping to Singapore, so
it slightly overstates LNG demand. That is the conservative direction, it
needs no split this project cannot source, and it is what makes the
reconciliation below tie out.

### The check that makes this trustworthy

Global LNG trade is an **identity** — every tonne imported was exported — so
both sides of the model must reconcile to the sourced world total of **56.3
Bcf/d** (`eia_lng_2025`) once the countries a 31-node model omits are added
back. **They do, within 0.5%:**

| | modelled | omitted | total | vs sourced 56.3 |
|---|---:|---:|---:|---:|
| exports | 53.17 | 3.32 | **56.49** | +0.3% |
| imports | 50.73 | 5.87 | **56.60** | +0.5% |

*Omitted exporters:* Trinidad 1.00, Papua New Guinea 1.06, Mozambique 0.84,
Peru 0.42. *Omitted importers:* Taiwan 2.80, Pakistan 1.00, Kuwait 0.91,
Bangladesh 0.67, Dominican Republic 0.25, Puerto Rico 0.24. All EIA IES 2024
dry gas, all countries with no import or export pipeline, so for each of them
gas trade *is* LNG trade.

**This reconciliation is the real product of the milestone.** Before M9.5 the
LNG balance held at +1.2% because omitted exporters happened to roughly
cancel omitted importers — luck, not structure, which is precisely why one
sourced correction at M9 was enough to tip it. A balance that ties out
against a sourced world total on *both* sides is not luck.

It also settles the question M9 left open: **the omitted nodes are not the
problem.** They are worth about 3.3 Bcf/d of supply against 5.9 of demand,
and the model is internally consistent once its own figures are right. Adding
Trinidad, PNG and Mozambique as nodes — the graph change M9 floated — is not
needed to balance LNG. If it happens later it should be for a modelling
reason, not an arithmetic one.

### EIA IES is a dry-gas series, and the rule for using it

Stated once, because M9 and M9.5 both turn on it. The series counts **all**
natural gas trade, so it stands in for LNG **only where pipeline trade is
small next to LNG**, and every figure taken from it names which side of that
line it sits on:

* **Used:** Japan, South Korea, India (no import pipelines); Nigeria, Angola,
  Indonesia, Brunei, Malaysia (only minor, intra-regional pipelines); Oman,
  UAE (small lines to neighbours).
* **Refused:** China (17.3 Bcf/d of imports against ~10 of LNG — the rest is
  Central Asian and Russian pipeline gas); Norway (12.19 of exports, nearly
  all piped to Europe); Algeria (4.73, Medgaz and Transmed).

### What re-solving did

Measured against `snapshots/current.json` (the M9 sign-off):

* **Total system cost 17,049.90 → 12,802.27 (−24.9%)** — the shortage penalty
  coming back off the bill. Against M8's pre-M9 12,773.88 the world is now
  0.2% more expensive, which is the honest cost of better data.
* **Both baseline shortages closed** (turkey 3.36 Mt, argentina 0.75 Mt → 0).
* **LNG prices are meaningful again**: a real spread from India 1.97/t to
  Argentina 14.22/t, tracking distance from supply, instead of thirteen
  numbers all pinned near 1,000.
* **20 flows changed.** `southeast_asia` LNG output used rises 27.7 → 48.0 Mt
  and displaces 14.6 Mt of Qatari LNG in Asian markets — Qatar now runs below
  its ceiling, which is a healthier world than one where every exporter is
  maxed out. `australia → japan` LNG closes and Canada picks it up.
* **No chokepoint saturates**, and Malacca rises to 52.9% as more LNG moves
  out of Southeast Asia.
* **`shock.verify_prices()` clean.**

### New invariant: the baseline must feed itself

`test_no_shortage_in_the_baseline`. Shortage is a deliberate, legitimate
output of this model — but it belongs to *shocked* worlds. M9 put the
undisturbed baseline into deficit, every LNG price became fiction, **and
nothing failed.** The suite went green. That is the gap this test closes, and
its failure message says the fix is to reconcile the dataset, never to raise
a figure until the shortage disappears.

### Census after M9.5

| tier | after M9 | after M9.5 |
|---|---|---|
| sourced | 78 | **82** |
| derived | 218 | 219 |
| `computed:searoute@1.6.0` | 156 | 156 |
| recollection | 47 | **42** |
| total quantities | 499 | 499 |

Recollection has now fallen 149 → 42 across Phase 2. What remains: 23 node
figures, the 8 pipeline distances and 5 overland lanes (both deliberate, see
M7), and **6 pipeline capacities** — Russia–China, Russia–Europe,
Russia–Ukraine, Canada–US and two Caspian lines — which decide how much crude
escapes a closed strait and are the most load-bearing recalled numbers left
in the dataset.

---

## M10 — the 2026 backtest, re-run on hardened data (2026-08-25)

The payoff milestone. Phase 2 existed to answer one question: **does
replacing the dataset's weakest numbers with sourced or measured ones move
the model toward what 2026 actually did?** This section is that answer.

### First, the throttle factor had to be re-derived, because the old one was quietly wrong

M3's scenario throttled Hormuz to `factor 0.227 = 4.9 / 21.6` — the
observed collapse in oil transit (`eia_steo_chokepoints`: 21.6 million b/d
in 4Q25 → 4.9 in 2Q26), applied as a ratio to the model's ceiling. But the
ceiling is **not** 21.6 million b/d. It is peak oil transit × 1.25 non-oil
cargo × 1.15 headroom = 1,546.1 Mt/yr, so 22.7% of it is **351 Mt/yr — 44%
more than reality observed**. The scenario claimed "Hormuz passes what it
observably passed in 2Q26" and then let half again as much through. Part of
M3's "magnitudes too small" verdict was this arithmetic, not the model.

The honest derivation, now in the scenario file:

```
target = 4.9 million b/d × 365 ÷ 7.33 bbl/tonne   = 244.0 Mt/yr   (jodi_conversion, sourced)
factor = 244.0 ÷ 1,546.1                           = 0.1578
```

**Sensitivity, so nobody re-litigates it:** the observed 2Q26 LNG transit
(0.8 Bcf/d = 6.0 Mt/yr at the sourced 48.7 Bcf/Mt) arguably belongs in the
target too, giving `factor 0.1617`. Both were run: every table row below is
identical to one decimal except total cost (+2,068% instead of +2,115%),
because the extra 6 Mt of strait capacity goes to crude and shaves the
shortage. The spec's oil-only formula is what shipped; the alternative
changes no conclusion.

### The re-run, scored against 2026

Model figures are per-producer **crude sold** (`production_used`, the
number `Diff.production_changes` reports) and LNG volume through Hormuz.
"M3 model" is the old dataset under the old factor, from the M3 section
above. "Hardened, 0.227" isolates what the data alone changed; "hardened,
0.1578" is the shipped backtest — data and factor both honest.

| | M3 model | hardened, 0.227 | **hardened, 0.1578** | observed | observed figures |
|---|---:|---:|---:|---:|---|
| Saudi crude sold | −12.5% | −0.2% | **−16.7%** | **−26.6%** | 9.17 → 6.73 M b/d, `eia_steo_3d` |
| Iraqi crude sold | −21.1% | −78.7% | **−78.7%** | **−55.3%** | 3.40 → 1.52 M b/d, `eia_steo_3d` |
| Kuwaiti crude sold | 0.0% | −87.8% | **−87.8%** | **−61.8%** | 2.07 → 0.79 M b/d, `eia_steo_3d` |
| Iranian crude sold | −55.1% | 0.0% | **0.0%** | — | not quoted in the retrieved tables |
| crude through Hormuz | — | −65.8% | **−78.6%** | **−77.3%** | oil transit 21.6 → 4.9 M b/d |
| LNG through Hormuz | −21.9% | −31.6% | **−31.6%** | **−93.2%** | 11.7 → 0.8 Bcf/d, `eia_steo_chokepoints` |

Headline numbers of the shipped run: total system cost 12,802 → 283,575
(+2,115%), 273.3 Mt/yr of demand unmet (China crude 222.6, South Africa
crude 19.5, South Korea LNG 17.9), **363.7 Mt/yr of production stranded, of
which 351.0 is Gulf**, Hormuz binding at 100.0% with a congestion rent of
989.34/t.

### What hardening fixed

* **The ordering of who gets hurt is now RIGHT, and for the right reason.**
  Reality's ranking was Saudi least hurt (−26.6%), Iraq and Kuwait worst
  (−55.3%, −61.8%). M3's model had Kuwait untouched at 0.0% and Iran hit
  hardest — the wrong shape entirely. The hardened model produces Saudi
  −16.7% / Iraq −78.7% / Kuwait −87.8%, and the mechanism is visible in the
  reroute list: `saudi_arabia → oman` opens at 249.0 Mt/yr — the sourced
  East-West bypass pipeline (`eia_hormuz`, 5.0 million b/d) — and Oman
  re-exports outside the strait, exactly what the pipeline exists for and
  exactly what reality used it for. Iraq and Kuwait have no bypass, so the
  throttle amputates them. That distinction was in the dataset since M1;
  the honest factor is deep enough to expose it.
* **Saudi crude closed a third of its gap** (−12.5% → −16.7% against
  −26.6%), all of it attributable to the factor column: with the old loose
  0.227 on hardened data Saudi barely moves (−0.2%), because the bypass
  covers a 351 Mt strait almost entirely.
* **Aggregate transit is nearly exact** — crude through Hormuz −78.6%
  against the observed −77.3%. Partly by construction (the ceiling IS the
  observed transit — the M3 method caveat, unchanged and restated below),
  but M3's version of the same construction landed at −65.8%: honest
  arithmetic is what closed it.

### What hardening did not fix, and what that means

* **Iraq and Kuwait now OVERSHOOT** (−78.7 / −87.8 vs −55.3 / −61.8). The
  scenario imposes a transit constraint and nothing else, while the real
  2026 was a shooting conflict with 10.57 million b/d of OPEC unplanned
  outages — supply destruction hit Saudi too (which is why observed Saudi
  is twice the model's cut), and quota politics spread the remaining sales
  across members. An LP has no politics: it amputates the producers whose
  barrels save the least freight and keeps the rest whole. Directionally
  right, distributionally too clean.
* **Per-producer splits inside a binding strait are soft, and now we know
  why.** Every averted shortage tonne saves the same ~1,000/t penalty, so
  which flag rides the surviving 244 Mt is decided by freight differences
  of a few per mille of the penalty (plus the canonical tie-break). Iran
  keeping its full 96.5 Mt export to Southeast Asia while Iraq loses
  everything is that arithmetic, not a geopolitical claim. Read the
  aggregate (351 Mt Gulf production stranded) and the bypass/no-bypass
  distinction as robust; read individual Gulf market shares as indicative.
* **The LNG structural miss is unchanged, which is what the deferral
  predicted.** The model still hands surviving capacity to LNG (−31.6%)
  while reality cut LNG first and hardest (−93.2%): the LP rations a
  contested strait by cargo value, reality rationed it by war-risk
  insurance and willingness to sail. No data edit moved it — LNG through
  Hormuz is byte-identical under both factors — because it is not a data
  problem. **That is evidence the fix #6 deferral was right**, and with the
  crude rows now closing, this structural miss is the dominant remaining
  error in the backtest.

### The backtest is now a tripwire, not prose

`test_the_2026_backtest_direction_holds` in `tests/test_invariants.py`
loads the real scenario file, re-solves, and asserts the DIRECTIONS with
rough bands: Hormuz binds, Saudi crude sold falls (band −5% to −60%), Iraqi
crude sold falls at least 30%, LNG through Hormuz falls at least 10%, and
at least 100 Mt/yr of Gulf production is stranded. The observed 2026
figures sit in the test as documentation. Bands are deliberately loose —
the test exists to catch the mechanism dying, never to freeze today's
arithmetic — and the LNG assertion has **no floor on purpose**: asserting
the model KEEPS LNG flowing would enshrine the miss, and if fix #6 ever
lands and LNG collapses, the test must keep passing.

### Phase-2 exit checks

* **`shock.verify_prices()` on the hardened baseline and all seven shipped
  scenarios: CLEAN.** 73 determinate prices measured per world, 584 total,
  zero kinks, zero disagreements. Phase 2 changed supply and cost numbers,
  so this was the kink degeneracy's first real chance on hardened data; it
  still has never appeared outside a hand-built toy world.
* **All seven scenarios re-ran without degenerating**: canonical tie-break
  holds everywhere, every pure restriction raises cost (monotonicity),
  shortages appear only where a shock puts them — china_demand_surge
  +15.0%, hormuz_2026 +2,115%, hormuz_closed +4,004%, iran_blockaded
  +82.2%, russia_sanctioned +1.1%, suez_closed +4.5%,
  ukraine_harvest_halved +1.4%.
* **The method caveat from M3 stands.** The throttle target is an observed
  *outcome*, not a measured capacity, so total Hormuz throughput lands on
  it by construction. What the backtest genuinely tests is the
  distribution — who gets cut, who reroutes, who pays — and that is where
  hardening moved the model toward reality.

---

## M11 findings memo — Phase 3 sourcing pass (2026-08-25)

The hunt: price a contested strait. Four targets from the Phase 3 kickoff —
**(a)** war-risk premium rates for Hormuz through the 2026 disruption,
**(b)** representative hull values, **(c)** cargo per transit, **(d)**
evidence of the NON-price rationing a premium cannot represent. All four
came back with retrieved documents. **No data changed this milestone** —
everything below is input to M12's derivation, recorded here first.

### New sources (all retrieved and read 2026-08-25)

| id | document | published | retrieved |
|---|---|---|---|
| `howden_hormuz` | [Howden Re Business Intelligence — Strait of Hormuz: (Re)insurance impact from recent events in the Middle East](https://www.howdenre.com/sites/howdenre.howdenprod.com/files/2026-03/HowdenRe_Strait_of_Hormuz_report_March272026.pdf) — 19-page PDF, text extracted with pypdf | 2026-03-26 | 2026-08-25 |
| `fairway_wri` | [Fairway ETA — War Risk Insurance 2026: The Hidden Cost of Shipping](https://www.fairwayeta.com/insights/war-risk-insurance-2026-hidden-cost-shipping) — commercial industry blog, labelled accordingly | May 2026 | 2026-08-25 |
| `national_wri` | [The National — Shipping insurance surges again as attacks intensify over Strait of Hormuz](https://www.thenationalnews.com/business/2026/07/17/war-risk-shipping-premium-surges-again-as-tensions-escalate-at-strait-of-hormuz/) | 2026-07-17 | 2026-08-25 |
| `khaleej_wri` | [Khaleej Times — Strait of Hormuz reopening won't mean cheaper shipping as insurance premiums surge](https://www.khaleejtimes.com/world/strait-hormuz-reopening-shipping-costs-insurance-premiums) | 2026 | 2026-08-25 |
| `gulfnews_1225` | [Gulf News — Global shipping rates surge to multi-year highs, raising costs for oil, LNG](https://gulfnews.com/business/energy/global-shipping-rates-surge-to-multi-year-highs-raising-costs-for-oil-lng-1.500377094) | 2025-12-14 | 2026-08-25 |
| `yahoo_pandi` | [Yahoo Finance — Shipping Costs Surge as Insurers Drop War Risk Protection in Gulf](https://finance.yahoo.com/news/shipping-costs-surge-insurers-drop-143000136.html) | March 2026 | 2026-08-25 |
| `newsonair_0410` | [NewsOnAir (All India Radio) — Maritime traffic through Strait of Hormuz remains restricted despite two-week ceasefire](https://www.newsonair.gov.in/maritime-traffic-through-strait-of-hormuz-remains-restricted-despite-two-week-ceasefire-between-tehran-washington) | 2026-04-10 | 2026-08-25 |
| `eia_tankers` | [EIA Today in Energy — Oil tanker sizes range from general purpose to ultra-large crude carriers on AFRA scale](https://www.eia.gov/todayinenergy/detail.php?id=17991) | 2014-09-16 | 2026-08-25 |
| `riviera_lng` | [Riviera Maritime Media — LNG shipping by numbers](https://www.rivieramm.com/opinion/opinion/lng-shipping-by-numbers-36027) | 2015-08-21 | 2026-08-25 |
| `usgc_vessels` | [US Grains Council — Common Grain Vessel Sizes](https://grains.org/mexico/wp-content/uploads/sites/7/2018/02/USGC-Grain-Vessels-12-13-17.pdf) — 1-page PDF, text extracted with pypdf | 2017-12-13 | 2026-08-25 |
| `martool_kmx` | [Martool — Kamsarmax Bulk Carrier: Size, Cargo, Rates and BPI](https://martool.com/markets/vessels/bulk-carriers/kamsarmax) — commercial reference page, labelled accordingly | 2024 figures | 2026-08-25 |

**Not retrievable by automated fetch (403), recorded so the next hunt does
not repeat it:** S&P Global Commodity Insights (two Marsh-quoting articles,
2026-03-30 and 2026-07-22), Strauss Center's Hormuz insurance-market page,
PropertyCasualty360 (2026-03-18), CNBC's Frontline interview (2026-06-11),
Natural Gas Intelligence. Lloyd's List Intelligence publishes weekly
"Strait of Hormuz Brief" transit counts — found late, 3Q26 scope, a lead
for anyone extending (d). Nothing from any of these enters the record.

### (a) War-risk premium rates — FOUND, with a full trajectory

The premium is an **Additional War Risk Premium (AWRP), quoted as a
percentage of hull (vessel) value, charged PER TRANSIT** of the listed
area (`howden_hormuz` states the basis explicitly in its rate table;
`khaleej_wri` and `fairway_wri` agree). That is exactly the shape the
Phase 3 mechanism needs. The trajectory, each point from a retrieved
document:

| period | rate (% of hull value, per transit) | source |
|---|---|---|
| calm 2025 | ~0.10–0.125% | `howden_hormuz` rate table; `fairway_wri` |
| 4Q25, after the Nov 2025 tanker seizure | ~0.5% | `gulfnews_1225` |
| pre-war eve (to 2026-02-28) | ~0.25% | `howden_hormuz` prose; `national_wri`; `fairway_wri` |
| early March 2026 | 1–3% | `howden_hormuz` (table: 2–3%); `fairway_wri` |
| peak, ~Mar 19 | ~5% (Lloyd's CEO Tiernan); 5–10% quoted for US/UK/Israel-linked | `howden_hormuz`; `fairway_wri` |
| **2Q26 (May, indicative)** | **1–5%, worked VLCC example at 2%** | `fairway_wri` |
| July 2026 | 3–10% (Marsh); 3–8% | `national_wri`; `khaleej_wri` |

Two honest wrinkles, recorded rather than smoothed: `howden_hormuz`'s own
table says pre-conflict ~0.10–0.125% while its prose (and everyone else)
says 0.25% — likely calm-2025 vs eve-of-war bases; both are kept. And the
only in-quarter 2Q26 figure comes from `fairway_wri`, a commercial blog —
the strongest documents (Howden, Lloyd's CEO quote) bracket 1Q26 instead.
**M12 must pick the severity-1.0 rate from this table and argue it**; the
candidate is the 2Q26 indicative band 1–5% with a central 2–3%, which is
also consistent with interpolating Howden's March 2–3% toward July's 3–10%.

Also found and kept: Howden's Black Sea 2022 comparison (~5% war cover),
its warning that annual Gulf war cover no longer exists (voyage-by-voyage
only — a structural repricing), and that **cargo war risk can roughly
double the bill** when the cargo is insured too ("the cargo could now be
worth almost the same value as the ship"). M12 decides hull-only vs
hull+cargo and writes the reasoning.

### (b) Hull values — FOUND, one per commodity class

* **Crude (VLCC): ~USD 100M.** Triangulated across three retrieved
  documents that each use it as *the* example: `yahoo_pandi` (explicitly
  "a $100-million Very Large Crude Carrier"), `howden_hormuz` ($100M
  vessel in its transit arithmetic), `gulfnews_1225` ($100M tanker).
* **LNG carrier: USD 200–300M, average ~250M.** `howden_hormuz`:
  "industry experts suggest the average value of most tankers/LNG values
  are between USD 200-300m", and its own arithmetic assumes $250M.
  Cross-check from a different era: `riviera_lng` (2015) put a ~170,000 m³
  newbuild at $200–210M. The kickoff's recollection said $200–250M —
  sourcing moved the top of the range UP.
* **Grain bulker (Panamax/Kamsarmax): USD 35–45M newbuild, ~$25–38M
  5-year-old** (`martool_kmx`, 2024 figures; Kamsarmax is the modern
  standard hull in the Panamax class).

### (c) Cargo per transit — FOUND, one per commodity class

* **Crude, VLCC: 1.9–2.2 million barrels** (`eia_tankers`). At the
  dataset's sourced 7.33 bbl/tonne (`jodi_conversion`): **~259–300 kt,
  central ~273 kt** per transit.
* **LNG, standard ~170,000 m³ carrier: ~72,000 t fully loaded**
  (`riviera_lng`). Physics, not market data — the 2015 date is harmless.
* **Grain, Panamax: 60,000–69,000 t** of corn/sorghum (`usgc_vessels`;
  Kamsarmax 69–71 kt, Supramax 40–60 kt also recorded there).

### What the components imply (derived preview — NOT yet in the dataset)

At a given AWRP rate `r`, premium per tonne = `r × hull ÷ cargo`. At the
2Q26 worked-example rate of 2%:

| commodity | hull | cargo/transit | implied premium |
|---|---:|---:|---:|
| crude (VLCC) | $100M | ~273 kt | **~$7.3/t** |
| LNG (174k m³) | ~$250M | ~72 kt | **~$69/t** |
| grain (Panamax) | ~$35M | ~65 kt | **~$10.8/t** |

**The kickoff's order-of-magnitude recollection survives sourcing: LNG
carries roughly 9× the war-risk cost per tonne of crude.** Grain sits
between them — a Panamax's hull-to-cargo ratio is worse than a VLCC's.
The rate `r` scales all three equally, so the ASYMMETRY is robust to the
severity choice; only the absolute size depends on it.

**One derivation question M12 must bring to the human before the premium
enters the dataset:** the model's costs are stylized per-tonne freight
units (baseline crude prices run ~2–12/t against a shortage penalty of
1,000), and real Gulf→Asia crude freight is of the same order in $/t — but
nobody has ever asserted the model unit IS a dollar. Either assert it
(documented) or scale the premium by the same stylization as freight.
The asymmetry is unaffected; the absolute bite is not.

### (d) The non-price rationing — FOUND, and it bounds M14's target

The premium mechanism represents fear as a price. The record shows three
things a price cannot represent, and one it partially can:

* **Permission, not price, gated the strait.** By 2Q26 Iran ran a
  selective-passage regime: advance permission, political vetting,
  IRGC-monitored corridor, with movers being mostly Iranian-linked "dark
  fleet" or Russian/Chinese-flagged (`newsonair_0410`); Howden's incident
  log records the first "selective passage: Turkish/Indian ships, IRGC
  approved" on Mar 13 (`howden_hormuz`). No premium models a veto.
* **The market itself withdrew for a period.** The P&I clubs issued
  72-hour war-risk cancellations effective Mar 5 (`yahoo_pandi`,
  `howden_hormuz`) — coverage unavailable at ANY price — though war
  markets "reinstated coverage... prices elevated but stabilised" within
  weeks, and Howden expects owners to "renew to reinstate their previous
  cover, even at the higher price". So availability rationing was real
  but transient; price rationing is the durable regime.
* **Part of the LNG collapse was SUPPLY DESTRUCTION, not rationing.**
  Ras Laffan was struck twice (Mar 4, Mar 19) and **~37% of Qatar's LNG
  capacity was offline** (`howden_hormuz`). This matters for scoring M14:
  the observed −93.2% LNG-through-Hormuz collapse mixes transit
  unwillingness with production that physically stopped, and the backtest
  scenario deliberately imposes no production shut-ins (M3/M10 method).
  **A perfect rationing mechanism should therefore NOT fully reach
  −93.2%, and M14's write-up must say so instead of chasing it.**
* **The suppression outlasted the shooting — evidence that fear priced
  or unpriced, not physics, was binding.** Traffic stayed ~95% below
  pre-crisis DURING a two-week ceasefire, with 800+ vessels waiting west
  of the strait and ~20,000 seafarers stranded (`newsonair_0410`, IMO
  figures); Windward counted 16 AIS-visible crossings in the week to
  Mar 22 (`howden_hormuz`); traffic was still at a two-month low in July
  with ~6,000 seafarers stuck (`national_wri`).
* **And Iran literally charged a per-transit fee** — up to ~$2M per
  vessel, some paid in yuan (`newsonair_0410`, `howden_hormuz`) — which
  IS a per-transit cost on top of insurance, supporting the cost-adder
  shape of the mechanism. Roughly $7/t on a VLCC's cargo, incidentally —
  the same order as the implied insurance premium on crude.

### What this means for M12–M14, in one paragraph

The mechanism's inputs are in hand and the shape is confirmed: a
per-transit cost, proportional to hull value, wildly asymmetric per tonne
across the three commodities. The severity-1.0 rate needs an argued choice
(1–5% band, central 2–3%); hull-only vs hull+cargo needs a decision; the
stylized-cost-unit mapping needs a decision. And M14's success criterion
is now sharper than the kickoff could make it: reproduce the DIRECTION
(LNG cut deeper than crude) and a substantial share of the magnitude — but
the full −93.2% contains Ras Laffan burning, which no transit-cost
mechanism should be tuned to absorb.

---

## M12 — the mechanism in the engine (2026-08-25)

The model can now be afraid. A new scenario op, `contest_chokepoint`,
marks a strait contested at a `severity`; every tonne moving through it
then pays the dataset's war-risk premium for its commodity, times that
severity, as a cost adder in the LP's objective. Nothing about capacity
changes — fear is a price, not a wall — and the adder lands in the same
cost vector the M3.5 canonical tie-break reuses for its ceiling, so both
HiGHS calls see identical economics (probed against scipy 1.18.1 before
any design leaned on it). Severities of stacked contests ADD, the way two
capacity halvings compound: escalation, and the addition is what keeps
every contest cost-monotone against the baseline, whose severity is
always zero. Severity 0 is a bit-exact no-op, and that is a test.

### Four decisions, made by the human (2026-08-25)

1. **Severity 1.0 charges 3% of hull value per transit, hull cover
   only.** From the M11 trajectory: 3% is the midpoint of 2Q26's
   indicative 1–5% band, the top of `howden_hormuz`'s March 2–3% table,
   and the bottom of July's 3–10%. Hull-only is the sourced floor;
   `howden_hormuz`'s note that insured cargo can roughly double the bill
   stays a sensitivity here: **doubling every premium is severity 2.0**,
   so the cargo question is explorable on the dial without touching data.
2. **The contest lives on the chokepoint** (`contested_severity`, default
   0.0, scenario state like a throttled capacity — the M8 pattern), and
   `solve()` applies the premium while building the LP. The alternative —
   baking per-commodity costs onto edges — would have grown the edge
   schema for all 109 edges for one feature; the probe showed the LP's
   cost vector is already one entry per (edge, commodity, direction), so
   the chokepoint representation reaches the identical arithmetic with no
   schema surgery.
3. **One model cost unit is read as one US dollar per tonne,** and the
   argument is a measurement, not an assertion: the dataset's freight is
   `COST_PER_1000KM = 1.0` per tonne per 1,000 km, and real seaborne
   crude freight runs about $1.0–1.5 per tonne per 1,000 km. Honest to
   within ~50%, which is inside the premium's own 1–5% rate band.
4. **The monotonicity verdict now reads "restricts or taxes".** A contest
   joins the monotone-safe ops by a different argument than a closure —
   raising a cost coefficient cannot lower the optimum of a minimisation
   — and the CLI and console wording now name both.

### The premium, derived (all components in the M11 memo)

| commodity | rate | hull | cargo/transit | premium at severity 1.0 |
|---|---:|---:|---:|---:|
| crude_oil | 3% | $100M (`yahoo_pandi`) | 272,851 t (2.0 M bbl ÷ 7.33) | **10.995/t** |
| grain | 3% | $35M (`martool_kmx`) | 65,000 t (`usgc_vessels`) | **16.1538/t** |
| lng | 3% | $250M (`howden_hormuz`) | 72,000 t (`riviera_lng`) | **104.1667/t** |

LNG pays **9.5×** crude's fear per tonne. The schedule lives in
`data/world.json` as a `war_risk` block with per-component provenance;
the loader refuses a dataset without it and re-derives the product
(premium = rate × hull ÷ cargo) the same way it checks a chokepoint's
`capacity = capacity_real × modelled_share`. Census: +5 sourced, +5
derived → **87 sourced / 224 derived / 156 computed / 42 recollection
across 509 quantities**. The baseline solve is bit-identical —
`tools/snapshot.py` against the M9.5 fixture: dataset CHANGED, solution
ZERO differences — because the baseline is never contested.

### First measurement: fear alone (`scenarios/hormuz_contested.json`)

Hormuz fully open, severity 1.0, no capacity touched. The worked example
the op ships with, and its report is worth reading:

* **Total system cost +98.2%** (12,802 → 25,378) with **zero unmet
  demand** — fear is expensive long before anything is impossible.
* **Hormuz transit falls 939 → 517 Mt/yr (−45%) through an open
  strait.** No ceiling did that; the premium alone did.
* **The bypass pipelines activate on price**: `saudi_arabia → oman`
  opens at 249.0 Mt/yr because the pipeline detour is cheaper than
  11.0/t of fear. Iraq, with no bypass, strands 86.6 Mt (−61%).
* **Qatari LNG barely moves (−6%)**: its buyers have no alternative
  supplier with spare capacity, so they pay the 104.17/t rather than go
  short — LNG demand is captive, which is exactly why the M14 backtest
  needs the throttle AND the contest together.
* **The hand-check validates the premium in the duals**: China's crude
  dual moves 11.17 → 22.17/t and `cheapest_route()` — which now pays the
  premium in its walk, so a contested gap is never misread as congestion
  — lands on the same number to the digit.

### What the number does not represent

Unchanged from the M11 memo's (d): Iran's permission-and-vetting regime,
crews refusing to sail at any premium, and the brief period when P&I
cover was unavailable at any price. The premium is the PRICED part of the
fear; M14 measures how much of 2026 that part explains, and the residual
is a finding, not an error.

---

## M13 — the model warts (2026-08-25)

Two deferred model bugs, both settled by making the dataset say what it
means. No new sources were consulted for this milestone and none are cited:
everything below is either a measurement taken from the model this session,
or an argument about physical mode. Where an argument rests on general
knowledge of a corridor rather than a document, it says so.

### Wart 1 — five lanes that were pretending to be sea routes

M1 gave every lane `mode: sea` and all three commodities. Five of them are
not sea routes at all, and the dataset's own notes said so from the start —
they are the `NOT_SEA` set in `tools/build_world.py`, kept out of M7's
measured-distance pass for exactly that reason. What nobody did was stop the
solver putting seaborne cargo on them.

**The cost of the shortcut, measured on the M12 baseline:**

| lane | note the dataset already carried | it was carrying |
|---|---|---|
| `canada__united_states` | "pipeline and rail" | **109.4 Mt/yr of LNG** + 4.0 grain |
| `caspian__china` | "overland pipeline" | 34.2 crude + 13.0 grain |
| `russia__china` | "overland rail and road" | 31.4 grain |
| `caspian__europe_med` | "pipeline plus a short sea leg" | nothing |
| `caspian__turkey` | "BTC-style pipeline to the Med" | nothing |

The Canada line is the wart. Canada produces **2.2 Mt/yr** of LNG in this
dataset and consumes none; the United States produces **113.2**. The solver
railed 109.4 Mt of American LNG 1,500 km into Canada and then shipped
**111.7 Mt** back out of Canada to Europe (71.1) and Japan (40.6). The US
LNG export business was happening from Canada, by rail, because the model's
US node is one point with one port and the overland lane was the cheapest
way to reach the Pacific.

**The fix is a statement about physical mode, not a cost fudge.** The five
lanes get `mode: "overland"` — a third transport mode the loader now knows
and validates (`TRANSPORT_MODES` in `engine/world.py`) — and a commodity
list argued lane by lane. The general argument, which does the most work:

> **LNG cannot make an overland trip in this model.** An LNG cargo here is
> a cryogenic ship's cargo. The world's overland gas trade is *pipeline
> gas* — a different product, in a different physical state, which this
> model does not carry as a commodity. Every overland lane therefore loses
> LNG. Crude and grain genuinely do move by rail and by pipe, so which of
> those survives is argued per lane below.

**Per-lane arguments:**

* **`canada__united_states` -> crude oil, grain.** Crude: the Canada-US
  pipeline system is real and large, and this model already carries a
  separate `canada__united_states__pipe` edge for it. Grain: Canadian grain
  moves into the US by rail. LNG: **no** — Canada-US gas trade is pipeline
  gas, not cryogenic cargo. (LNG-by-rail exists in North America as a
  regulated novelty in tank containers; it is nowhere near a 109 Mt/yr
  trade, and treating it as one is what produced the wart.)
* **`caspian__china` -> crude oil, grain.** Crude: the Kazakhstan-China
  crude pipeline. Grain: Kazakh grain reaches China by rail. LNG: **no** —
  there is no liquefaction on the Caspian, so there is no cargo to load;
  Central Asian gas reaches China as pipeline gas.
* **`caspian__europe_med` -> crude oil, grain.** Crude: Caspian crude
  reaches the Black Sea and the Mediterranean by pipeline and then tanker,
  which is what this lane's "pipeline plus a short sea leg" describes.
  Grain: Kazakh grain moves through Black Sea ports. LNG: **no**, same
  liquefaction argument.
* **`caspian__turkey` -> crude oil only.** The dataset's own description of
  this lane is a BTC-style *crude pipeline corridor*. Nothing else rides in
  the tube. A rail corridor along roughly the same ground exists in reality,
  but this lane is not it, and inventing a grain option here would be adding
  a lane the dataset never claimed. It carried nothing in the baseline
  either way, so this change costs no flows — it just stops the lane being
  available for cargo it cannot hold under a future shock.
* **`russia__china` -> crude oil, grain.** Crude: the ESPO pipeline and rail
  tank cars. Grain: Russian grain moves to China by rail. LNG: **no** — the
  Russia-China gas trade is Power-of-Siberia pipeline gas. Russian LNG
  reaches Asia by sea and continues to do so here (`russia__japan` carries
  23.2 Mt of it), so nothing is stranded by this restriction.

**What moved when the world was regenerated** (`python tools/snapshot.py`,
against the M12 fixture):

```
  total system cost: 12,802.2729 -> 13,008.4968 (+206.2239, +1.611%)
  flows          : 16 changed
    closed  canada__united_states|lng     109.4250 -> 0 Mt
    closed  canada__europe_nw|lng          71.1089 -> 0 Mt
    opened  united_states__europe_nw|lng    0 -> 67.3788 Mt
    opened  australia__japan|lng            0 -> 38.3161 Mt
     moved  canada__japan|lng              40.5646 -> 2.2485 Mt
     moved  qatar__china|lng               17.8687 -> 56.1848 Mt
    closed  australia__china|lng           27.7002 -> 0 Mt
    opened  united_states__europe_med|lng   0 -> 23.7434 Mt
     moved  qatar__europe_med|lng          37.9990 -> 14.2556 Mt
    ... 7 more, all LNG re-sorting
  prices (det.)  : 13 changed   (LNG only; crude and grain untouched)
  production used: 3 changed
     moved  united_states|lng             113.1725 -> 94.8697 Mt (-18.3028)
     moved  qatar|lng                      64.8729 -> 79.4456 Mt (+14.5727)
     moved  west_africa|lng                13.0584 -> 16.7885 Mt  (+3.7301)
  utilizations   : suez 0.559->0.489, bab_el_mandeb 0.407->0.356,
                   malacca 0.529->0.565, hormuz 0.607->0.617
  shortages      : no change (none, before or after)
  provenance census: no change (509 quantities; mode and commodity lists
                     are not `q()`-wrapped quantities)
```

**Every line of that is explainable, and the new picture is the more
honest one:**

* **The trade map now looks like the real LNG trade.** US LNG goes to
  Europe (67.4 Mt) and the Mediterranean (23.7); Qatar serves China (56.2,
  up from 17.9); Australia serves Japan (38.3) and Korea (35.1). That is
  the actual shape of the world LNG business — Atlantic basin supply serving
  Europe, Gulf and Australian supply serving Asia — and it emerged from
  removing a fiction, not from adding a correction.
* **Panama stayed at 0%.** The US did *not* respond by pushing LNG through
  the canal to Asia; it sold into the Atlantic instead and let Qatar take
  Asia. That is the right answer and it was not put there by hand.
* **The 18.3 Mt of newly idle US LNG is the world's LNG surplus, not a
  shortage.** World LNG production exceeds consumption by 18.3 Mt in this
  dataset (+4.8%), so some producer is always idle. Before M13 the idle
  margin sat on Qatar (14.6) and West Africa (3.7); now it sits on the
  United States, which — once it can no longer rail cargo to the Pacific —
  really is the producer furthest from the marginal buyer. Demand is met in
  full, before and after. **`test_no_shortage_in_the_baseline` passes.**
* **No chokepoint saturates.** Hormuz is the busiest at 61.7% (was 60.7%),
  and it rose for a legible reason: Qatari LNG now serves China directly
  instead of American LNG doing it out of Canada. Malacca rose the same way
  (52.9% -> 56.5%); Suez and Bab el-Mandeb *fell* because Qatar sends less
  to the Mediterranean. **`test_no_chokepoint_saturates_in_the_baseline`
  passes.**
* **Total cost rose 1.61%,** which is the correct direction: the model lost
  a cheap route that should never have existed.

**This matters for M14.** There is now more LNG through Hormuz than there
was before this milestone — Qatar's Asian trade goes through the strait
rather than being displaced by fictional Canadian cargo. The contested
backtest is scored on how much of that LNG stops sailing, so the M13
baseline is a fairer test than the M12 one would have been.

**The data-entanglement the kickoff warned about did not materialise.**
The Phase 3 spec flagged that if removing this lane's LNG broke the M9.5
reconciliation, the thread to pull would be whether Canada's LNG production
figure was standing in for pipeline exports. It did not: Canada's LNG
production is 2.2 Mt with a real note ("first exports began June 2025"), the
109 Mt was never Canadian gas, and the balance is a routing question, not a
measure trap. The M9/M9.5 dry-gas-vs-LNG trap stayed shut.

**Deferred, and worth writing down while it is visible:** an overland lane
is still *uncapped*, because it inherited sea-lane semantics where the ocean
is not the constraint. That is wrong for a railway. `russia__china` moves
31.4 Mt/yr of grain and `caspian__china` 34.2 Mt/yr of crude on lanes whose
real-world rail and pipe throughput is a fraction of those figures. Fixing
it means capacities for five overland lanes, which is a sourcing job (and
would put five more numbers on the recollection tier if the hunt failed);
M13's scope was mode and commodities. Logged here so the next capacity pass
has the numbers in hand.

### Wart 2 — `close_edge` could not name a cargo

`scenarios/russia_sanctioned.json` carried an apology in its own notes: it
shuts three lanes to *everything* because the op set had no way to ban one
commodity from one lane, so a stylized oil embargo also stopped Russian gas
and grain. `close_edge` now takes an optional `commodity`. Omitted, it means
exactly what it always meant — capacity to zero, the whole lane shut, so
every scenario written before M13 keeps its meaning to the digit. Named, it
removes that one commodity from the lane's list, which is precisely what the
solver reads: `build_columns` skips any commodity a lane does not carry, so
the ban costs the LP its columns rather than pricing them out. No new
schema, no new variables.

**The worked example is `scenarios/russia_oil_embargo.json`,** and it is
worth running beside `russia_sanctioned.json`. Japan barred Russian crude in
2022 and deliberately kept taking Sakhalin LNG; until M13 this model could
not express that. Measured this session:

| | world bill | russia->japan crude | russia->japan LNG |
|---|---|---|---|
| baseline | 13,008.5 | 212.3 | 23.2 |
| crude barred (M13) | 14,117.1 (+8.52%) | 0.0 | **23.2** |
| whole lanes shut (pre-M13) | 14,289.2 (+9.84%) | 0.0 | 0.0 |

**The gap between +8.52% and +9.84% is the price of a sanction too blunt to
name its target** — 1.3 percentage points of world freight bill, plus the
Sakhalin gas that in reality never stopped.

A per-commodity closure is still a restriction: it only ever takes columns
away from the LP, so `is_restriction()` keeps returning true for it and the
monotonicity tripwire stays armed on every scenario that uses it.

---

## M14 — the backtest, contested (2026-08-25)

The milestone Phase 3 exists for. M10 left the 2026 Hormuz backtest with one
dominant error: the LP handed a contested strait's surviving capacity to LNG
(−31.6%) while reality cut LNG first and hardest (−93.2%). Phase 3's bet was
that pricing the fear — a per-tonne war-risk premium derived from sourced
components, never tuned to the answer — would make the LNG-first collapse
*emerge*. This section is the measurement.

**Short version: it emerged, and it overshoots. And a large part of the gap
had already closed at M13, for a reason nobody predicted.**

No new sources were consulted for this milestone. Every figure below is
either measured from the model this session, or an observed figure already
in the sources table (`eia_steo_chokepoints`, `eia_steo_3d`,
`doe_rglng_uprate`, `jodi_conversion`), quoted in `scenarios/hormuz_2026.json`.

### First, a correction to M10's conclusion

M10 wrote that the LNG miss was "byte-identical under either throttle
factor — proof it is a model question, not a data one." **The measurement
was right and the inference was too broad.** Byte-identical under two
factors rules out the *throttle factor*. It does not rule out the rest of
the dataset, and M13 — a milestone about physical transport mode on five
overland lanes, with no connection to Hormuz at all — moved the LNG row
further than the entire contest mechanism did.

Re-run on the same scenario file, same throttle, nothing else changed:

| world | LNG through Hormuz, baseline → throttled | |
|---|---:|---:|
| M12 (pre-M13) | 70.7 → 48.4 Mt/yr | **−31.6%** |
| M13 (now) | 85.3 → 14.9 Mt/yr | **−82.6%** |

The M12 figure reproduces M10's published −31.6% to the digit, which is how
the harness was checked before anything was concluded from it.

**Why a lane in Canada moved a number in the Persian Gulf.** Before M13, a
rail lane let US LNG reach the Pacific cheaply, so all 113.2 Mt of American
LNG was sold and the world's spare LNG capacity sat on **Qatar** (14.6 Mt
idle) and West Africa (3.7). Spare capacity *inside* the strait is no use
when the strait closes — so the LP had no substitute for Gulf LNG and kept
pushing it through. M13 removed the fiction, and the idle margin moved onto
the **United States**, which is where the world's swing LNG supply actually
is. Now when Hormuz throttles, American cargoes fill the gap and Qatari LNG
stops sailing. **The location of spare capacity is what makes Gulf LNG
substitutable, and the model had it in the wrong place.**

An independent check nobody fitted, using two sourced figures: observed LNG
through Hormuz in the 2025 baseline was 11.7 Bcf/d (`eia_steo_chokepoints`)
= **87.7 Mt/yr** at the sourced 48.7 Bcf/Mt (`doe_rglng_uprate`).

| model baseline LNG through Hormuz | vs 87.7 observed |
|---|---:|
| pre-M13 | 70.7 Mt/yr — **19.4% low** |
| post-M13 | 85.3 Mt/yr — **2.7% low** |

M13 was argued entirely on physical grounds (an LNG cargo is a ship's cargo;
overland gas is pipeline gas) with no reference to Hormuz. It landed the
strait's LNG traffic within 3% of a sourced figure.

### The three-column table

Model figures are per-producer **crude sold** (`production_used`, what
`Diff.production_changes` reports) and commodity volume through Hormuz.
"M10" is the throttle-only backtest as published, on the pre-M13 world;
"throttle-only" is that same scenario file re-run on today's world;
"contested" is `scenarios/hormuz_2026_contested.json` — the identical
throttle plus `contest_chokepoint` at severity 1.0, the sourced 2Q26 rate.

| | M10 (published) | throttle-only (now) | **contested** | observed | observed figures |
|---|---:|---:|---:|---:|---|
| Saudi crude sold | −16.7% | −16.0% | **−9.5%** | **−26.6%** | 9.17 → 6.73 M b/d, `eia_steo_3d` |
| Iraqi crude sold | −78.7% | −78.7% | **−78.7%** | **−55.3%** | 3.40 → 1.52 M b/d, `eia_steo_3d` |
| Kuwaiti crude sold | −87.8% | −87.8% | **−87.8%** | **−61.8%** | 2.07 → 0.79 M b/d, `eia_steo_3d` |
| Iranian crude sold | 0.0% | 0.0% | **0.0%** | — | not quoted in the retrieved tables |
| Qatari LNG sold | −34.5% | −88.7% | **−100.0%** | — | see Ras Laffan caveat below |
| crude through Hormuz | −78.6% | −74.6% | **−70.9%** | **−77.3%** | oil transit 21.6 → 4.9 M b/d |
| **LNG through Hormuz** | **−31.6%** | **−82.6%** | **−100.0%** | **−93.2%** | 11.7 → 0.8 Bcf/d, `eia_steo_chokepoints` |
| grain through Hormuz | −44.9% | −44.9% | **−100.0%** | — | no counterpart; see below |

Headline numbers of the contested run: total system cost 13,008 → 286,625
(+2,103%), **273.3 Mt/yr of demand unmet — the same total as throttle-only**,
350.1 Mt/yr of Gulf production stranded, Hormuz binding at 100.0% with a
congestion rent of 978.17/t. The reroute list is the M10 story intact: the
sourced Saudi East-West bypass pipeline opens at 249.0 Mt/yr and Oman
re-exports outside the strait (`oman → europe_med` 29.5 → 139.0,
`oman → southeast_asia` 0 → 99.0).

### What the contest actually does — and it is easy to state backwards

**Under a binding throttle, the premium does not change how much crosses the
strait. The ceiling does. The premium changes WHICH cargo crosses.**

Unmet demand is 273.3 Mt/yr with the contest and 273.3 without it, to the
decimal. Total delivered tonnage is pinned by the 244.0 Mt/yr ceiling, so
the total deficit is pinned too; the premium re-sorts the queue rather than
shortening it. What moves is the composition:

| unmet demand | throttle-only | contested |
|---|---:|---:|
| china crude | 189.1 | 158.7 |
| india LNG | — | 14.9 |
| iran grain | — | 10.6 |
| saudi/iraq/kuwait/uae/qatar grain | 12.7 | 17.6 |
| japan + south korea + turkey LNG | 52.2 | 52.2 |
| south africa crude | 19.5 | 19.5 |
| **total** | **273.5** | **273.5** |

That is exactly what `DATA_NOTES` fix #6 asked for — "how a contested
chokepoint rations its remaining capacity" — and it is now pinned by
`test_pricing_the_contest_does_not_change_how_much_gets_through`, so nobody
can read the contested backtest as "the contest made the shortage worse".

**A hand-check that validates the mechanism inside the duals.** The Hormuz
congestion rent is 989.168200/t under the throttle alone and 978.173200/t
with the contest. The fall is **10.995000**, which is *exactly* the crude
war-risk premium at severity 1.0 — agreement to 5e-15. Crude is the marginal
cargo through the strait, so one more tonne of capacity is worth exactly the
premium less than it was. The rent (scarcity, the solver's dual) and the
premium (fear, the data) are separable, and that is the decomposition M15
puts on the chokepoint panel.

### The tipping point — the phase's second data product

`python tools/severity_sweep.py` re-solves the throttled world at 30
severities and writes `snapshots/severity_sweep.json`. Store, don't just
draw: the table below is drawn from those records, and
`tests/test_snapshot.py` re-solves two rows on every run so a stale file
cannot pass as a measurement.

| severity | crude $/t | grain $/t | LNG $/t | crude Mt | grain Mt | LNG Mt |
|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | 0.00 | 0.00 | 213.6 | 15.5 | 14.9 |
| 0.05 | 0.55 | 0.81 | 5.21 | 213.6 | 15.5 | 14.9 |
| 0.09 | 0.99 | 1.45 | 9.38 | 213.6 | 15.5 | 14.9 |
| **0.10** | 1.10 | 1.62 | **10.42** | 228.5 | 15.5 | **0.0** |
| 0.20 | 2.20 | 3.23 | 20.83 | 230.6 | 13.3 | 0.0 |
| 0.50 | 5.50 | 8.08 | 52.08 | 236.7 | 7.3 | 0.0 |
| 0.75 | 8.25 | 12.12 | 78.13 | 236.7 | 7.3 | 0.0 |
| **1.00** | **10.99** | **16.15** | **104.17** | **244.0** | **0.0** | **0.0** |
| 2.00 | 21.99 | 32.31 | 208.33 | 244.0 | 0.0 | 0.0 |

Bisected rather than read off the grid, because a tipping point quoted from
a grid is a statement about the grid:

* **LNG stops crossing a throttled Hormuz at severity 0.0958 — a war-risk
  premium of $9.98 per tonne.** The sourced 2Q26 rate is **10.4× that.**
* **Grain stops at severity 0.8993 — $14.53 per tonne.** The sourced rate is
  only 1.1× that, so the grain result at severity 1.0 is a knife-edge: it
  sits 10% of a severity point past the flip.
* **Crude never stops.** It takes the whole ceiling from severity 0.10 up.

In one line: **the model's LNG stops sailing once war-risk insurance costs
about ten dollars a tonne, and 2Q26 charged a hundred.** That is the
project's answer to "price the fear, not the outcome", and the number was
derived from hull values and cargo sizes before anyone looked at what it
would do.

### What the model gets wrong, said out loud

**1. It overshoots, and the overshoot is structural.** Observed LNG through
Hormuz fell 93.2%, not 100%. Reality kept 0.8 Bcf/d (6.0 Mt/yr) sailing at a
premium the model says is ten times too high for any of it to move. The
model cannot reproduce that residual, and the reason is the formulation, not
the data: **a linear programme with a uniform shortage penalty rations
bang-bang.** Every commodity's unmet tonne costs `SHORTAGE_PENALTY`, so the
LP simply passes the cheapest-to-deliver tonne, and any premium asymmetry
larger than the freight differences decides the whole allocation. Tested
directly against M10's alternative target, which adds the observed LNG
transit to the ceiling:

| ceiling | severity 0 | severity 1.0 |
|---|---|---|
| 244.0 Mt (factor 0.1578) | crude 213.6, LNG 14.9, grain 15.5 | crude **244.0**, LNG 0.0, grain 0.0 |
| 250.0 Mt (factor 0.1617) | crude 219.7, LNG 14.9, grain 15.5 | crude **250.0**, LNG 0.0, grain 0.0 |

Widening the strait by exactly the 6 Mt of LNG that really did cross gives
that 6 Mt to **crude**. The model has no way to say "some LNG paid and most
did not", because nothing in it distinguishes one LNG shipper's willingness
to sail from another's. That is the residual the Phase 3 spec asked to be
measured and reported rather than tuned away, and it has a name: **the
model prices fear, and fear in reality is distributed.**

**2. The grain result has no counterpart in reality.** Gulf grain imports
did not stop in 2026. The model stops them entirely at severity 1.0 — and
the sweep shows why to distrust it: the grain flip is at 0.8993, so it is a
knife-edge outcome rather than a robust one. Grain's premium (16.15/t) sits
close to crude's (10.995/t), which is exactly where bang-bang rationing is
least trustworthy.

**3. Part of the observed −93.2% is not the model's to explain.** M11's
finding (d): roughly 37% of Qatar's LNG capacity was physically offline
after the Ras Laffan strikes. The contested backtest imposes no production
shut-in, so a share of the observed collapse is supply destruction the
scenario deliberately does not model. **The model must not be credited with
explaining that part** — which is another reason the honest verdict is
"overshoots" rather than "nearly exact".

**4. The crude rows moved slightly away from observed, and that is the
trade.** Saudi crude sold −16.0% → −9.5% against an observed −26.6%, and
crude through Hormuz −74.6% → −70.9% against −77.3%. With LNG and grain
priced out, crude inherits the whole ceiling, so less Saudi crude is
stranded. Worth noting in absolute terms, though: under the contest crude
through Hormuz is **244.0 Mt/yr, which IS the observed 2Q26 oil transit**
(4.9 M b/d at 7.33 bbl/tonne) — the percentage differs because the model's
2025 baseline through the strait (839.8 Mt/yr) is 22% below the observed
1,075.6, a 31-node model carrying three commodities.

### The verdict

The mechanism works. LNG through a contested strait is cut proportionally
deeper than crude — the ordering reality had and the model never previously
produced — and it falls out of a premium built from hull values and cargo
sizes, with nothing calibrated to the outcome. Both directions are now
tests: `test_the_contested_backtest_cuts_lng_deeper_than_crude` and
`test_pricing_the_contest_does_not_change_how_much_gets_through`, alongside
M10's untouched throttle-only tripwire.

The honest scoring, though, is that **the priced contest is not the whole
explanation and it is not even most of it.** Of the gap between M10's
−31.6% and the observed −93.2%, roughly four-fifths closed at M13 by
deleting a fiction about Canadian railways, and the contest then carried it
past the target to −100%. The premium's real contribution is better read
from the sweep than the backtest: it says the model's LNG stops sailing at
$10/t, that 2Q26 charged $104/t, and therefore that **insurance alone is
more than sufficient to explain a Gulf LNG collapse — the interesting
question is no longer why LNG stopped, but why 6 Mt of it kept going.**

---

## M16 findings memo — Phase 4 sourcing pass (2026-08-25)

The hunt: what a tonne is worth to the buyer who doesn't get it. Five
targets from the Phase 4 kickoff (r2) — **(a)** the LNG captive core,
**(b)** the price-sensitive backstop and its unit chain, **(c)** crude
demand-side evidence, **(d)** grain, **(e)** the 2022 scorecard. All five
came back with retrieved documents. **No data changed this milestone** —
everything below is input to M18's curation, recorded here first.

**The circularity rule, restated where the numbers live:** Phase 4 scores
the mechanism against TWO events — contested Hormuz 2026 and the 2022
European gas crisis. Therefore **(e) is scorecard, never anchor**: no
tranche value may be derived from 2022 or 2026 observations, or the
backtest becomes a mirror. The anchors below are Fukushima-era prices
(2011–2014), structural shares, switching physics, and pre-crisis
literature. One entanglement is flagged rather than smoothed: the
October-2021 price records are the crisis's own onset (Russian flows were
already falling), so they corroborate but must not anchor.

### New sources (all retrieved and read 2026-08-25)

| id | document | published | retrieved |
|---|---|---|---|
| `eia_tie_61945` | [EIA Today in Energy — Japan's energy policies aim to reduce use of fossil fuels in electricity generation](https://www.eia.gov/todayinenergy/detail.php?id=61945) | 2024-05-02 | 2026-08-25 |
| `eia_tie_10391` | [EIA Today in Energy — Japan's fossil-fueled generation remains high because of continuing nuclear plant outages](https://www.eia.gov/todayinenergy/detail.php?id=10391) | 2013-03-15 | 2026-08-25 |
| `eia_ngwu_0313` | [EIA Natural Gas Weekly Update — In the News: Japan](https://www.eia.gov/naturalgas/weekly/archivenew_ngwu/2013/03_07/index.cfm) | 2013-03-07 | 2026-08-25 |
| `eia_tie_27652` | [EIA Today in Energy — As Japan and South Korea import less LNG, other Asian countries begin to import more](https://www.eia.gov/todayinenergy/detail.php?id=27652) | 2016-08-24 | 2026-08-25 |
| `eia_tie_23132` | [EIA Today in Energy — Natural gas prices in Asia mainly linked to crude oil, but use of spot indexes increases](https://www.eia.gov/todayinenergy/detail.php?id=23132) | 2015-09-29 | 2026-08-25 |
| `eia_faq_45` | [EIA FAQ — converting natural gas prices between $/cf and $/Btu](https://www.eia.gov/tools/faqs/faq.php?id=45&t=8) | 2025 figure | 2026-08-25 |
| `eia_calculators` | [EIA Energy Explained — energy conversion calculators](https://www.eia.gov/energyexplained/units-and-calculators/energy-conversion-calculators.php) | 2026 estimates | 2026-08-25 |
| `eia_wp_elasticities` | [EIA Working Paper — Review of Key International Demand Elasticities for Major Industrializing Economies, Huntington, Barrios & Arora](https://www.eia.gov/workingpapers/pdf/key_international_demand_elasticities.pdf) — 49-page PDF, text extracted with pypdf | Dec 2017 | 2026-08-25 |
| `fao_bobenrieth_wright` | [FAO joint IGG panel paper — The Food Price Crisis of 2007/2008: Evidence and Implications, Bobenrieth & Wright](https://www.fao.org/fileadmin/templates/est/meetings/joint_igg_grains/Panel_Discussion_paper_2_English_only.pdf) — 11-page PDF, text extracted with pypdf | Nov 2009 | 2026-08-25 |
| `eia_tie_57000` | [EIA Today in Energy — Global liquefied natural gas trade volumes set a new record in 2022](https://www.eia.gov/todayinenergy/detail.php?id=57000) | 2023-07-05 | 2026-08-25 |
| `eia_tie_56680` | [EIA Today in Energy — China's natural gas consumption and LNG imports declined in 2022, amid zero-COVID policies](https://www.eia.gov/todayinenergy/detail.php?id=56680) | 2023-06-01 | 2026-08-25 |
| `eia_tie_53379` | [EIA Today in Energy — Russia's natural gas pipeline exports to Europe decline to almost 40-year lows](https://www.eia.gov/todayinenergy/detail.php?id=53379) | 2022-08-09 | 2026-08-25 |
| `mees_korea_2022` | [MEES news brief — South Korea: record LNG import bill as Australia overtakes Qatar](https://www.mees.com/2023/1/20/news-in-brief/south-korea-record-lng-import-bill-as-australia-overtakes-qatar/e9184300-98c5-11ed-b7b1-bddb9f82312e) — commercial trade press, labelled accordingly | 2023-01-20 | 2026-08-25 |
| `eia_ngwu_1021` | [EIA Natural Gas Weekly Update — international prices](https://www.eia.gov/naturalgas/weekly/archivenew_ngwu/2021/10_21) | 2021-10-21 | 2026-08-25 |

**Not obtained, recorded so the hunt is not repeated:** the IEA report
*Gas Market Lessons from the 2022–2023 Energy Crisis* refuses automated
fetch (403) — its "anatomy" chapter would have been the single best (e)
document. Japan's exact 2022 LNG import change ("a 3% decrease") appeared
only in a search-result snippet, never in a page this session actually
retrieved, so it is NOT citable here; Japan's 2022 hold is evidenced
instead by `eia_tie_57000` (Japan resumed top-importer rank in 2022) and
Korea's +2% (`mees_korea_2022`). A precise gas-to-COAL switching parity in
$/MMBtu was not found in any retrievable independent document — see (b)
for the fallback options.

### (a) The LNG captive core — FOUND, strongest for Japan

* **Japan's LNG demand is structurally captive.** 98% of Japan's natural
  gas arrives as LNG (no international pipelines); the electric power and
  industrial sectors took **82% of all natural gas consumed in 2022**;
  gas-fired plants made **34% of generation in 2022**, the largest share
  of any fuel (`eia_tie_61945`).
* **The demonstrated substitute is OIL-fired generation, and Japan used
  it.** Post-Fukushima 2012: nuclear fell from a ~30% historical share to
  2%, fossil generation hit 90%, LNG use set a record near 9 Bcf/d, and
  power companies burned **an additional 105,000+ b/d of crude and heavy
  fuel oil** for electricity (`eia_tie_10391`). So the captive core's
  ceiling is not infinite — it is roughly OIL PARITY, the cost of doing
  what Japan actually did.
* **And the revealed price floor: Japan paid an average $16.62/MMBtu for
  LNG through 2012 — while increasing volumes 11%.** The trajectory:
  $10.92 (2010) → $14.78 (2011, +35%) → $16.62 (2012, +12%), with
  power-sector LNG consumption up 27% FY10→FY11 (`eia_ngwu_0313`). A
  full year of a hundred-plus-Mt buyer paying crisis prices and buying
  MORE is the cleanest willingness-to-pay evidence this hunt found, and
  it predates both scored events by a decade.
* **South Korea has more switching room than Japan.** In early 2015,
  Korean gas burn fell 20% while coal generation rose 8% and nuclear 3% —
  "lower-priced competing fuels" displacing LNG in dispatch
  (`eia_tie_27652`). Korea's captive core exists (city gas, industry) but
  its power sector demonstrably switches toward coal and nuclear on
  price. M18 should tranche Korea less captive-heavy than Japan.
* **Contract structure corroborates a two-tier market**: most Asian LNG
  moved on long-term oil-indexed contracts, with spot/short-term trade
  ~30% of global LNG by 2014 and Asia-Pacific three-quarters of it
  (`eia_tie_23132`) — a contracted base plus a price-exposed margin is
  the physical counterpart of a captive tranche plus a switchable one.

### (b) The backstop and the unit chain — PARTS FOUND, one gap

**The unit chain, each constant sourced separately** (the M9 units trap,
third appearance, handled by refusing to let one number stand in for
another):

* 1 Mt LNG = 48.7 Bcf (`doe_rglng_uprate`, in hand since M9).
* 1 cf of delivered natural gas = **1,037 Btu** (`eia_faq_45`, 2025 US
  average; `eia_calculators` says 1,036 for 2026 — a 0.1% spread,
  recorded, immaterial at this project's precision).
* 1 barrel of crude = **5,689,000 Btu** (`eia_calculators`, 2026
  estimate).

Derived (preview, NOT in the dataset): **1 tonne of LNG ≈ 48,700 cf ×
1,037 Btu/cf ≈ 50.5 MMBtu.** So a $/MMBtu price × 50.5 is the model's
$/t, at M12's one-unit-is-one-dollar reading.

**What the anchors imply (derived preview — M18 argues the actual
values):**

| anchor | $/MMBtu | ≈ $/t LNG | reading |
|---|---:|---:|---|
| Japan 2012 average, paid while buying more | 16.62 | **~839** | captive core's revealed FLOOR (`eia_ngwu_0313`) |
| oil parity at $70/bbl crude | 70 ÷ 5.689 ≈ 12.3 | **~621** | the switch Japan demonstrably makes (`eia_tie_10391`, `eia_calculators`) |
| oil parity at $112/bbl (2012-era crude) | ~19.7 | ~995 | why Japan's 16.62 was rational — below parity of its day |
| Oct 2021 Asian spot records | ~35 | ~1,767 | corroboration ONLY — crisis-onset entangled (`eia_ngwu_1021`) |
| summer 2020 record lows | ~35 ÷ 20 ≈ 2 | ~88 | the switchable margin's floor in a glut (`eia_ngwu_1021`, ">20-fold") |

Two observations worth keeping. First, **the current uniform
`SHORTAGE_PENALTY` of 1,000/t is almost exactly a captive buyer's
oil-parity ceiling at 2012 crude prices** — the cliff was accidentally
calibrated to the one buyer who never jumps, which is precisely why it
rations everyone as if they were Japan. Second, the captive story is
internally consistent: Japan paid $16.62 when its own parity was ~$19.7,
i.e. it paid UP TO the cost of burning oil instead, and burned some oil
at the margin.

**The gap: no retrievable independent document stated a gas-to-coal
switching parity in $/MMBtu.** The switchable tranche's value therefore
has three fallback options for M18, in preference order: (i) derive from
the pre-2021 Asian spot RANGE the documents do support (glut floor ~$2,
oil-parity ceiling ~$12–14 at 2025-baseline crude — a switchable buyer
lives inside that band, and its top is the honest value), (ii) a further
hunt for coal-parity arithmetic, (iii) `recollection`, labelled. Nothing
in the dataset yet.

### (c) Crude demand-side — FOUND, and it argues for a thin tranche or none

`eia_wp_elasticities` (Huntington, Barrios & Arora, EIA working paper,
Dec 2017), measured at the CRUDE price level (their Table 5): **average
short-run price elasticity −0.07** (long-run −0.15), with China's
long-run at **−0.01**, the Middle East ~−0.25, Non-OECD combined −0.26.
Gasoline measured at the product level is bigger (SR −0.33, LR −0.61)
but the paper itself explains the denominator effect: crude is a
fraction of the pump price, so crude-level elasticities are the ones in
this model's units. Reading for M18: a doubling of delivered crude cost
removes ~7% of short-run demand on the world average — **the evidence
supports at most a thin price-sensitive tranche on crude (single-digit
percent of demand), and a cliff for the rest is honest.** Strategic
reserves are a stockpile response this single-period model deliberately
cannot represent (kickoff §2), so SPR behaviour is recorded as
out-of-scope rather than as a tranche.

### (d) Grain — FOUND, and the cliff survives; the only honest split is feed-vs-food

`fao_bobenrieth_wright` (Bobenrieth & Wright, FAO panel paper, 2009) on
2007/08, when rice rose 224%, wheat 108%, corn 89% peak-vs-2004 while
world consumption barely moved: staple FOOD demand is where "a large
increase in price is needed to achieve a relatively small reduction in
their consumption"; rich and middle-class consumers "make little or no
adjustment"; and **"most of the adjustment to negative shocks is made in
the consumption of animal feed."** The paper ties the 2007/08 price
magnification to "low consumption demand price elasticities for major
grain" plus near-irreducible stocks. Reading for M18: **the kickoff's
expectation holds — grain's cliff is already the honest model of food
demand.** If any grain tranche is written, the evidence supports exactly
one shape: a FEED tranche (price-elastic, absorbs the shock) above a
FOOD cliff — not an income split. Whether the model's Gulf-importer
grain demand is feed-heavy enough to justify it is M18's call, argued
per node, and "no grain tranches" is a fine outcome.

### (e) The 2022 scorecard — FOUND, the event in five sourced numbers

The event: Russia's pipeline exports to the EU+UK — 16.0 Bcf/d (2019),
12.4 (2020), 10.9 (2021) — fell ~40% year-on-year in the first seven
months of 2022, reaching 1.2 Bcf/d by mid-July, the lowest in ~40 years
(`eia_tie_53379`). Europe replaced the pipe with cargoes: **EU-27+UK LNG
imports rose 73% (+6.3 Bcf/d) in 2022** (`eia_tie_57000`). The cargoes
came out of Asia, sorted exactly by price exposure:

| 2022 vs 2021 | change | source |
|---|---|---|
| EU-27 + UK LNG imports | **+73% (+6.3 Bcf/d)** | `eia_tie_57000` |
| China LNG imports | **−20% (−2.0 Bcf/d, to 8.3)** — zero-COVID, coal prioritized, "relatively high LNG spot prices" | `eia_tie_56680` |
| India + Pakistan + Bangladesh LNG | **−18% (−0.9 Bcf/d)** — spot-reliant buyers priced out | `eia_tie_57000` |
| Japan | held — resumed rank as world's TOP LNG importer | `eia_tie_57000` |
| South Korea | held — 46.39 Mt, **+2%**, at a record import bill | `mees_korea_2022` (trade press) |
| price backdrop | Asia ~$35/MMBtu, Europe ~$40 records by Oct 2021, >20× the summer-2020 lows | `eia_ngwu_1021` |

That is the allocation M20 must reproduce: **the captive cores (japan,
south_korea) held at record cost; the spot-exposed buyers (China and
South Asia) surrendered the cargoes.** In-model mapping, stated per the
kickoff: India maps to the `india` node directly; Pakistan and
Bangladesh are NOT nodes in this 31-node world, so their dropout has no
exact counterpart and `southeast_asia` is the nearest price-sensitive
proxy — the scorecard tests direction and rough shares, never node-exact
tonnages.

**One trap for M20, caught now rather than in the scenario file: the
model's 2025 baseline already contains the post-2022 elevated European
LNG demand** (the sourced 16.9 Bcf/d European total, M9.5). Scaling
European demand by +73% ON TOP of 2025 would apply the surge twice. The
honest 2022-shaped shock is argued from the ABSOLUTE surge — +6.3 Bcf/d
≈ +37% on the model's own European total — or from removing-and-re-adding
the pipe another defensible way; M20 lays the options out and picks one
in the scenario's notes.

### What this means for M17–M20, in one paragraph

The tranche structure the evidence supports is asymmetric, as the kickoff
predicted: **LNG gets the real structure** (a Japanese captive core
anchored at oil parity with a revealed 2012 floor of ~$839/t; a Korean
core with documented coal/nuclear switching room; a switchable remainder
whose value tops out near oil parity ~$620/t at baseline crude and whose
floor in a glut is ~$90/t — the one number still needing either a
coal-parity hunt or an honest label); **crude gets at most a thin
tranche** (short-run elasticity −0.07, China −0.01); **grain keeps its
cliff** unless M18 can argue a feed tranche per node. The 2022 scorecard
is five sourced numbers with the captive/spot split exactly where the
mechanism needs it — and the M20 scenario must anchor its scale factor
on the absolute +6.3 Bcf/d, because the 2025 baseline already ate the
surge. Nothing above entered the dataset; M18 does that, value by value,
with this memo as its bibliography.

---

## M18 — the demand side, curated (2026-08-25)

The M16 evidence became data: **four LNG buyers gained a two-tranche value
structure; everything else deliberately kept the uniform penalty.** The
kickoff's evidence-led rule, applied: tranche where the sources support
tranches, and let the asymmetry show.

### What entered the dataset

Every tranched buyer uses the same two-tier shape — a captive/contracted
core at OIL PARITY above a switchable slice at the alternative-fuel
stop-price — because those are the two values the M16 anchors support.
Only the SPLIT differs per node, and each split is argued in its own
provenance note in `world.json`:

| node | core share | source of the split |
|---|---:|---|
| japan | 0.80 | `derived` — power + industry took 82% of gas in 2022 (`eia_tie_61945`); city gas is MORE captive, so 0.8 understates the core |
| south_korea | 0.60 | `recollection` — set BELOW Japan because Korea's power sector demonstrably swings to coal/nuclear on price (`eia_tie_27652`) |
| china | 0.60 | `recollection` — oil-indexed contract base (`eia_tie_23132`) with pipeline and coal at the margin |
| india | 0.30 | `recollection` — the most spot-exposed of the four (`eia_tie_57000`, qualitative only) |

The two values, shared across all four:

* **captive core: 613.76/t** — `derived`, oil parity end to end: Brent
  2025 $69.14/bbl (`eia_brent_annual`) ÷ 5.689 MMBtu/bbl
  (`eia_calculators`) × 50.50 MMBtu/t LNG (`doe_rglng_uprate` ×
  `eia_faq_45`). The parity story is internally consistent with the
  Fukushima anchor: Japan paid ~84% of its own parity through 2012 while
  raising volumes (`eia_ngwu_0313`) and burned oil at the margin
  (`eia_tie_10391`).
* **switchable: 303.01/t** — **`recollection`**, ~$6/MMBtu × 50.50. No
  gas-to-coal parity document was retrievable (hunted at M16 and again at
  M18); $6 is the recalled middle of the pre-2021 Asian spot range whose
  sourced ENDS are the 2020 glut floor (~$2, `eia_ngwu_1021`) and oil
  parity above. **The label is the finding**; flagged for a coal-parity
  hunt.

Crude and grain are deliberately untranched: short-run crude demand
elasticity averages −0.07 (`eia_wp_elasticities`), so the crude cliff is
approximately honest, and staple-food demand barely moved through 2007/08
(`fao_bobenrieth_wright`) — the grain cliff IS the honest model. Census
**509 → 525**: +6 derived (the parity values and Japan's split), +10
recollection (the recalled splits and switch values, on their faces).

### The baseline did not move — measured, not asserted

Total cost **13,008.4968 → 13,008.4968 (+0.0000)**; prices unchanged; no
shortage; nothing saturates. Shortage columns are idle in a fed world, and
the revealed-preference floor (now a test:
`test_every_tranche_value_clears_the_baseline_price`) guarantees the LP
never prefers a tranche value to delivery — baseline LNG prices are
single-digit against values of 303 and 614.

Three flows "moved" by **±1.8e-08 Mt — eighteen grams a year** — on the
tied Gulf-crude triangle (`saudi_arabia__china` / `saudi_arabia__india` /
`uae__china`), with a combined freight delta of **−3.4e-08**. This is the
layout tie-reshuffle CLAUDE.md's M17 note predicted: tranche columns shift
the M3.5 tie-break's column indices, and an exact tie may re-break. Pure
ties, zero freight — exactly the allowance the kickoff r2 wrote.

### The shipped scenarios, re-scored (tranched vs untranched world)

The untranched world under the M17 engine is bit-exact the old model, so
this table is an exact measurement of what the M18 DATA changed. **Seven
of ten scenarios are numerically identical** — including
`hormuz_contested.json`, the fear-only contest, which is a finding in its
own right: at severity 1.0 the premium plus freight (~115/t) is still
BELOW the switchable stop-price (303/t), so fear alone prices out nobody
and the bill stays 25,610.7 to the digit. Tranches bite where a CEILING
binds:

| scenario | bill | unmet Mt | what moved |
|---|---|---|---|
| `hormuz_2026.json` | 283,763.9 → **237,236.1** | 273.3 → 273.3 | LNG through Hormuz **14.9 → 0.0**; crude 213.6 → 228.5; china crude unmet 189.1 → 174.2 |
| `hormuz_2026_contested.json` | 286,624.5 → **239,964.7** | 273.3 → 273.3 | through-Hormuz volumes unchanged (crude has the whole ceiling either way); the unmet COMPOSITION moved |
| `hormuz_closed.json` | 525,589.5 → **478,929.6** | 517.3 → 517.3 | composition only |

The bills fall because an unserved tonne now costs its tranche's value
(303–614) instead of the uniform 1,000 — the model stopped pricing every
disappointed buyer as if it were a captive Japanese power plant, which is
what the M16 memo said the old penalty amounted to.

**The composition is the phase's mechanism working.** In every
shortage-bearing world the captive cores are FED and the switchable slices
absorb the deficit: japan's unmet LNG is exactly its switchable 12.8 Mt
with the 34.0 Mt core served; china's core is served with 21.1 of its
switchable 25.5 unmet; untranched turkey (still valued at the full
penalty) now outbids the tranched switchable slices and gets served in
full. Unmet TOTALS are pinned by the ceiling (273.3 either way — the M14
identity holds); what the tranches move is who, inside a nation, goes
without. "Some paid, most did not" is now on the record per buyer.

### Two flags raised here and left for M19 — not tuned away

1. **LNG through a THROTTLED Hormuz is now 0.0 with no contest applied**
   (was 14.9). Under a binding ceiling the LP allocates slots by marginal
   value, and untranched crude demand — still worth the arbitrary 1,000/t
   penalty — outbids the sourced LNG cores at 613.76/t. The throttle-only
   LNG row moves from −82.6% to −100% against the observed −93.2%. Whether
   that is the model being more honest (reality's ceiling went almost
   entirely to oil) or a distortion from comparing a sourced value against
   an unsourced penalty is EXACTLY the cross-commodity question the
   kickoff's coverage decision flagged, and it belongs to M19's scoring,
   with the numbers above as evidence.
2. **The contested backtest's LNG row is unchanged at −100%** — the
   overshoot M19 exists to score did not close by itself. The captive
   cores are fed from OUTSIDE the strait (US/Australian/African cargoes
   reroute to them); no Gulf LNG pays its way through Hormuz against
   crude at the penalty. M19 scores this honestly and stops for
   discussion, per the spec.

### The checks

`verify_prices` across the baseline and ALL TEN scenarios: **803 prices
measured, zero disagreements, zero kinks, 54 s** — the tranched engine's
first full production kink-watch, clean. The two M14 sweep live-agreement
tests fired here by design and were **deliberately retired**
(`snapshots/severity_sweep.json` is now a frozen historical document of
the uniform-penalty engine under a schema-only check; the retirement note
is in `tests/test_snapshot.py` and the BUILDLOG); M19 arms their
equivalents on sweep v2. `snapshots/current.json` re-frozen at sign-off:
total cost 13,008.4968, 79 flows, 93 prices, 525 quantities.

---

## M19 — the overshoot, re-scored, and it did not close (2026-08-25)

The milestone the phase was pointed at: re-run `hormuz_2026_contested.json`
— the file untouched — on the tranched world and score whether a captive
core now keeps LNG sailing through a $104/t premium. **It does not. The
overshoot stands at −100.0% against the observed −93.2%, the physical
allocation is identical to M14's, and the sensitivity check says the
result is structural rather than knife-edge. Per the kickoff (r2), this
is the milestone's FINDING, reported with the measured residual — no
direction test is armed, and the build STOPS here for discussion.**

### The scoring table

Model rows are per-producer sold volumes (`production_used`) and
commodity through Hormuz, % vs the tranched baseline. "uniform" columns
are the M14-era engine (byte-reproduced by stripping tranches, see M18);
"tranched" columns are this world. The contested column's physical rows
are IDENTICAL under either demand side — at severity 1.0 the premium had
already handed crude the whole ceiling — so what tranches changed is the
throttle-only column, the bills, and the composition of who goes without.

| | throttle-only, uniform (M14) | throttle-only, **tranched** | contested, uniform (M14) | contested, **tranched** | observed |
|---|---:|---:|---:|---:|---:|
| Saudi crude sold | −16.0% | **−12.8%** | −9.5% | **−9.5%** | −26.6% |
| Iraqi crude sold | −78.7% | −78.7% | −78.7% | −78.7% | −55.3% |
| Kuwaiti crude sold | −87.8% | −87.8% | −87.8% | −87.8% | −61.8% |
| Iranian crude sold | 0.0% | 0.0% | 0.0% | 0.0% | — |
| Qatari LNG sold | −88.7% | **−100.0%** | −100.0% | −100.0% | — (Ras Laffan caveat, M11d) |
| crude through Hormuz | −74.6% | **−72.8%** | −70.9% | −70.9% | −77.3% |
| **LNG through Hormuz** | −82.6% | **−100.0%** | −100.0% | **−100.0%** | **−93.2%** |
| grain through Hormuz | −44.9% | −44.9% | −100.0% | −100.0% | — |
| the bill | 283,763.9 | 237,236.1 | 286,624.5 | **239,964.7** | — |
| unmet demand, Mt/yr | 273.3 | 273.3 | 273.3 | 273.3 | — |

### Why it did not close — the residual, diagnosed three ways

1. **The flip is below zero.** Sweep v2
   (`snapshots/severity_sweep_tranched.json`, 30 solves, the M14 grid on
   the tranched engine) records LNG through the throttled strait at 0.0
   from severity 0.00 upward — the tranched LNG cores, worth at most
   613.76/t, lose the ceiling to untranched crude demand worth the
   1,000/t penalty before any fear is priced at all. Grain (untranched)
   flips at severity 0.8993 = $14.53/t, identical to v1 to four decimals
   — an unplanned consistency check that the engine change touched
   nothing it shouldn't have.
2. **±20% moves nothing.** The sensitivity check (scoping decision 4;
   `snapshots/tranche_sensitivity.json`, 20 perturbations: each of the 8
   node-tranche values ±20% one at a time, then all cores and all
   switchable together): **20 of 20 hold every conclusion** — LNG through
   0.0, crude 244.0, unmet 273.3, all four captive cores fed. Even all
   cores at ×0.8 (491/t) or ×1.2 (737/t) changes nothing, because the gap
   to crude's 1,000 never closes. The overshoot does not hang on the
   weakest numbers; it hangs on the comparison the data cannot yet make.
3. **The cores ARE served — from outside the strait.** In the contested
   world every captive core is fed in full (japan's 34.0 Mt core intact;
   its unmet is exactly its 12.8 Mt switchable slice) by rerouted
   US/Australian/African cargoes. The model's answer to "who paid" is
   "the cores, by paying for longer routes" — a different mechanism from
   reality's "6 Mt paid the war-risk premium and sailed through Hormuz".

**The one-sentence diagnosis: under a binding ceiling the LP compares a
SOURCED LNG value against an UNSOURCED crude penalty, and the penalty
wins.** Reality's captive LNG buyers outbid the marginal crude barrel for
strait passage; the model's cannot, because crude demand still carries
the arbitrary 1,000/t cliff on every node. This is the cross-commodity
question the kickoff's coverage decision flagged (the "LNG-only pilot"
risk that evidence-led coverage partially shares), now measured instead
of feared.

### What DID emerge, and is worth having regardless

* **The demand curve of fear exists and steps.** The fear-only ladder
  (contest, no throttle; stored beside the sensitivity records): at
  severity 1.0, substitution — Qatar's sales fall 79.4 → 61.1 Mt as
  buyers with alternatives re-source, nothing unserved; flat to severity
  2.5; then **between 2.5 and 3.0 — premium $260→$313/t against the
  switchable stop-price of 303.01/t — all four switchable slices stop
  buying at once** (china 21.1 + india 14.9 + japan 12.8 + korea 18.3 =
  67.1 Mt/yr) and Gulf LNG exits entirely. The peel the phase promised,
  at three times the observed 2Q26 fear level.
* **Within-LNG rationing is right**: cores fed everywhere, switchable
  absorbs, at every severity and under every perturbation.
* **The bills stopped lying**: unserved demand now costs what its buyers
  would have paid (the contested bill falls 286,624.5 → 239,964.7 on
  identical physical flows).

### Where this stops, and the options for the human

Per the kickoff: *"If honestly-anchored tranches leave the overshoot at
−100.0%, that is the milestone's finding, not its failure — report the
measured residual and stop for discussion before encoding anything."*
Stopped. The options, laid out but NOT chosen:

* **(a) Accept the overshoot as structural-with-diagnosis** and proceed
  to M20 (the 2022 backtest involves no chokepoint, so the crude-cliff
  question does not touch it) — the phase then ships with the residual
  documented as the crude-demand-side gap.
* **(b) Insert M19.5: source a crude willingness-to-pay** so the
  cross-commodity comparison is values-vs-values — the same M16→M18
  pipeline, applied to crude importers (candidate anchors: product crack
  spreads, historical demand response to the 2008 price spike, the −0.07
  elasticity already in hand). Then re-score.
* **(c) Both, in order (a) then (b)** — finish the phase's independent
  2022 test first, then decide whether crude values are Phase 4 scope or
  a Phase 5 item.

No tranche value was touched to move any number above. The tripwires
(M10 direction, M14 LNG-deeper-than-crude, composition-not-total) all
still pass on the tranched world.

---

## M19.5 — crude demand gets a value structure, and the verdict firms up (2026-08-25)

At the M19 stop the human chose option (b): source a crude willingness to
pay so the ceiling contest is values-vs-values, then re-score. Done — and
the overshoot stands, now on ground that can carry it.

### The anchors (retrieved 2026-08-25; a decade before either scored event)

* **The elastic margin's SIZE**: short-run crude-price elasticity −0.07
  (`eia_wp_elasticities`, already in hand) — a doubling of delivered cost
  removes ~7% of demand.
* **The revealed floor under everything else**: the world bought MORE
  crude — demand +1.2% (+1.1 M b/d) — at $111.26/bbl in 2011, the first
  $100+ year (`eia_tie_4550`), then paid $111.63 (2012, `eia_tie_9530`)
  and $108.56 (2013, `eia_brent_annual`): three consecutive years above
  **$815/t delivered** with demand growing throughout.
* **What it took to make demand actually fall**: a global financial
  crisis on top of $97/bbl — −0.6% (2008) and −1.7% (2009), "the only
  decreases in world demand since 1983", after 24 straight years of
  increases (`eia_perf_profiles`).

### The structure (one GLOBAL block — the anchors are world-level)

Every crude-consuming node (all 31) carries:

* **inelastic core: share 0.93 (`derived`), value 1,000.0
  (`recollection`)** — where the core actually stops has NEVER been
  observed; the sourced floor is ~$815/t, and the value deliberately
  equals the old uniform penalty so the relabelling is visible as exactly
  that. The label carries the bound.
* **elastic margin: share 0.07 (`derived` from the elasticity), value
  760.19/t (`derived`)** — 1.5 × the 2025 delivered value of a tonne
  ($69.14/bbl × 7.33), the mean stop-price of the slice that leaves
  between 1× and 2× under the linear elasticity reading.

Census **525 → 649** (+93 derived, +31 recollection — the 31 core values,
each carrying the floor argument on its face). Baseline: **unchanged
again** — total cost ±0.0000, prices identical, no shortage, nothing
saturates, the same three tied Gulf-crude flows shuffling ±1.8e-08 Mt.

### The re-score — three rows moved toward reality, one stood still

With values on both sides, throttle-only and contested are now
PHYSICALLY IDENTICAL at severity 1.0 — the fear differentials (11.0 /
16.2 / 104.2 per tonne) are an order smaller than the value gaps, so the
premium re-prices the crossing without re-sorting it:

| | M14 (uniform) | M19 (LNG tranched) | **M19.5 (both tranched)** | observed |
|---|---:|---:|---:|---:|
| crude through Hormuz, contested | −70.9% | −70.9% | **−74.3%** | **−77.3%** |
| grain through Hormuz, contested | **−100.0%** | −100.0% | **0.0%** | did not stop |
| Saudi crude sold, contested | −9.5% | −9.5% | **−15.5%** | −26.6% |
| LNG through Hormuz, contested | −100.0% | −100.0% | **−100.0%** | −93.2% |
| the bill (throttled / contested) | 283,764 / 286,625 | 237,236 / 239,965 | **188,725 / 191,553** | — |

* **The grain fix nobody tuned for.** M14 listed the grain row as a known
  wrong ("Gulf grain imports did not stop in 2026; the model stops them
  entirely — a knife-edge"). With crude's elastic margin at 760/t,
  untranched grain (still worth the full penalty) outbids it for ceiling
  slots and **keeps its entire baseline transit through the contested
  strait — exactly what reality did.** The knife-edge is gone: sweep v2
  (regenerated) now finds NO flip for grain at any severity to 2.0.
* **Crude through the strait is the closest it has ever been** (−74.3%
  vs −77.3% observed), and Saudi moved toward the observed −26.6%.
* **The overshoot stands at −100.0%, and it is now a values-vs-values
  result**: the LNG cores at oil parity (613.76) sit below crude's
  elastic margin (760.19), which sits below grain and the crude core
  (1,000). The marginal Hormuz slot is worth more to crude and grain
  buyers than to any LNG buyer the two-tranche structure can see.
  Sensitivity (regenerated, now 24 perturbations including the crude
  core and margin at ±20%): **24 of 24 hold every conclusion.**

### The phase's answer on the overshoot, stated once

**At historically-evidenced demand values on every side, war-risk
insurance at any severity cannot push Gulf LNG through a throttled
Hormuz past crude and grain.** Reality's 6 Mt/yr of surviving LNG
transit belonged to buyers whose effective willingness to pay exceeded
oil parity — a tail above the captive core's average that a two-tranche
approximation cannot represent, entangled with the contracts, vetting
and flag politics M11(d) documented. The residual is no longer "a
sourced value lost to an arbitrary penalty"; it is a measured,
sensitivity-proofed statement about where the model's demand resolution
ends. No non-zero-LNG direction test is armed — asserting the overshoot
away would still be dishonest — and the M10/M14 direction tripwires all
pass.

### Three test amendments, deliberate and on the record

The M19.5 data legitimately broke three behavioral pins; each was
amended to keep the relationship it proved while updating the value it
pinned (the kickoff r2's escape hatch, exercised in the open):

1. `test_the_real_world_case_the_m3_5_price_fix_was_built_for` —
   south_africa's cut-off price is now the share-weighted tranche
   average **983.2133** (= 0.93×1,000 + 0.07×760.19, the M17 identity),
   not the flat penalty; the price = dual + bound relationship is
   asserted first, unchanged.
2. `test_pricing_the_contest_does_not_change_how_much_gets_through` —
   unmet stays pinned by the ceiling (unchanged); the "composition must
   differ" half was true of the uniform-penalty model only, and is
   replaced by "fear is not free": the contested bill must exceed the
   throttle-only bill (it does, by the premium paid: +2,827.8).
3. `test_the_shipped_contested_backtest_loads_from_the_picker` — the
   panel now rightly shows grain lanes crossing contested Hormuz; the
   claim that survives is that NO LNG crosses.

---

## M20 — the 2022 backtest: Europe outbids Asia (2026-08-25)

The phase's SECOND scored event, and the pure one: no chokepoint, no
premium — a desperate buyer enters the market and the question is who
surrenders the cargoes. `scenarios/europe_2022_gas.json`: European LNG
demand +47.2 Mt/yr (the observed absolute EU+UK surge of +6.3 Bcf/d,
`eia_tie_57000`, at the sourced 48.7 Bcf/Mt), factor 1.3728 on each of
the three European nodes. **The factor is argued from the ABSOLUTE surge
because the 2025 baseline already contains the post-2022 elevated
European demand** — the double-count trap the M16 memo flagged, dodged in
the scenario's own notes, where the +73%-relative alternative is recorded
and rejected.

### What the model did

Bill 13,008.5 → 21,849.3 (+68.0%). **Unmet: 28.92 Mt/yr — exactly the
surge minus the world's 18.3 Mt of idle LNG capacity.** Europe is served
in full (Suez and Bab el-Mandeb utilisation rise as Qatari cargoes swing
west; the US Atlantic supply feeds europe_nw +33.1). Every captive core
is fed. The entire shed lands on switchable tranches: japan/switchable
12.8 of 12.8, south_korea/switchable 16.2 of 18.3.

### Scored against 2022, honestly split

| claim | observed 2022 | model | verdict |
|---|---|---|---|
| Europe gets the cargoes | EU+UK +73% | served in full | **emerges** |
| the captive cores hold | Japan top rank again; Korea +2% at a record bill | every core fed, everywhere | **emerges** |
| the shed is price-sensitive demand | spot-exposed buyers surrendered | 100% of unmet is switchable-tranche | **emerges** |
| WHO sheds | China −20%, India+Pakistan+Bangladesh −18% | japan + south_korea switchable slices | **misses** |

**The geography miss, diagnosed to one number.** All four switchable
slices share the same global stop-price (303.01/t, `recollection` — the
dataset's flagged weakest number), so freight decides who sheds, and the
buyers farthest from the swing supply (japan, south_korea) lose. The M20
sensitivity records prove the diagnosis: **perturb india's switchable
value −20% and the shed moves onto india; china's −20% moves it onto
china** — a 20% asymmetry, inside that number's own honest uncertainty,
reproduces the observed geography. Unlike the Hormuz overshoot
(structural), this residual is pure data resolution: what would close it
is per-buyer switchable stop-prices, i.e. the coal-parity hunt the memo
has now flagged twice. Recorded, not tuned — nudging india's number down
to pass the backtest is precisely what the circularity rule forbids.

Two observed drivers this scenario deliberately does not impose, per the
sourced record: part of China's −20% was zero-COVID demand contraction,
not price (`eia_tie_56680` says so in as many words), and 2022's global
supply pool was tight where the model's 2025 baseline carries +18.3 Mt
of slack. Both soften the geography miss; neither excuses it.

### Encoded, at the level the mechanism earned

`test_the_2022_backtest_direction_holds` asserts the four rows that
emerge — Europe served, cores fed, shed price-sensitive-only, shed size
in a loose band around demand-minus-slack — and its docstring records
why the geography is deliberately NOT asserted. The sensitivity file
(`snapshots/tranche_sensitivity.json`, regenerated) now scores BOTH
backtests under all 24 perturbations: **24/24 hold every conclusion on
both**, with the shed-geography column stored per case as the diagnosis.

---

## M22 findings memo — Phase 5 sourcing pass (2026-08-25)

The hunt: what the world holds in its tanks, and the clocks of the two
scored events. Seven targets from the Phase 5 kickoff (r2) — **(a)** the
US strategic reserve, **(b)** commercial and world strategic stocks,
**(c)** grain carryover, **(d)** LNG storage honesty, **(e)** carrying
costs, **(f)** the 2026 clock, **(g)** the 2022 timeline. All seven came
back accounted for; five with retrieved primary documents end to end, two
with labelled gaps ((d)'s boil-off rate and part of (e), below). **No
data changed this milestone** — everything here is input to M24's
curation, recorded first.

**The circularity split, restated where the numbers live** (the r2's
adaptation of the standing rule): a policy INPUT is fair data — an
authorization volume the government announced, a window's duration, a
capacity — because reality published it in advance of the behaviour. The
observed BEHAVIOUR — the monthly drawdown curve, monthly transit — is
scorecard, and may anchor nothing. Both scored events have both kinds of
number below, and each is labelled which side it is on.

### New sources (all retrieved and read 2026-08-25)

| id | document | published | retrieved |
|---|---|---|---|
| `eia_spr_monthly` | [EIA petroleum data — U.S. Ending Stocks of Crude Oil in SPR, monthly (series MCSSTUS1)](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=MCSSTUS1&f=M) | data to Dec 2025 | 2026-08-25 |
| `eia_crude_stocks_monthly` | [EIA petroleum data — U.S. Ending Stocks excluding SPR of Crude Oil, monthly (series MCESTUS1)](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=MCESTUS1&f=M) | data to Dec 2025, release 2026-08-31 | 2026-08-25 |
| `doe_spr_ceser` | [DOE CESER — Strategic Petroleum Reserve program page](https://www.energy.gov/ceser/strategic-petroleum-reserve) | current | 2026-08-25 |
| `doe_spr_history` | [DOE — History of SPR Releases](https://www.energy.gov/hgeo/opr/history-spr-releases) | updated 2025-09-15 | 2026-08-25 |
| `doe_spr_2026` | [DOE — United States to Release 172 Million Barrels of Oil From the Strategic Petroleum Reserve](https://www.energy.gov/articles/united-states-release-172-million-barrels-oil-strategic-petroleum-reserve) | 2026-03-11 | 2026-08-25 |
| `eia_tie_54359` | [EIA Today in Energy — As much as 15 million barrels of crude oil sold from the U.S. Strategic Petroleum Reserve](https://www.eia.gov/todayinenergy/detail.php?id=54359) | 2022-10-24 | 2026-08-25 |
| `eia_tie_67504` | [EIA Today in Energy — China, the United States, and Japan hold most strategic oil inventories in 2025](https://www.eia.gov/todayinenergy/detail.php?id=67504) | 2026-04-20 | 2026-08-25 |
| `eia_tie_67865` | [EIA Today in Energy — Petroleum markets responded to disruptions in the Middle East in the second quarter](https://www.eia.gov/todayinenergy/detail.php?id=67865) | 2026-07-15 | 2026-08-25 |
| `eia_press589` | [EIA press release — EIA expects a drop in global oil demand will limit price increases from Hormuz disruptions](https://www.eia.gov/pressroom/releases/press589.php) | 2026-06-09 | 2026-08-25 |
| `eia_steo_global_oil` | [EIA STEO — global oil markets](https://www.eia.gov/outlooks/steo/report/global_oil.php) | Aug 2026 STEO | 2026-08-25 |
| `eia_tie_56400` | [EIA Today in Energy — Europe ended winter 2022–23 with the most natural gas in storage on record](https://www.eia.gov/todayinenergy/detail.php?id=56400) | 2023-05-08 | 2026-08-25 |
| `farmdoc_2024` | [farmdoc daily (Univ. of Illinois) — Post-Harvest Grain Marketing in a Low-Price Environment](https://farmdocdaily.illinois.edu/2024/09/post-harvest-grain-marketing-in-a-low-price-environment.html) | 2024-09-09 | 2026-08-25 |
| `okenergy_cushing` | [Oklahoma Energy Today — Interest surges in Cushing's long-term oil storage](http://okenergytoday.com/2020/03/interest-grows-in-cushings-long-term-oil-storage/) — trade press reprinting Reuters, labelled accordingly | 2020-03-17 | 2026-08-25 |
| `ec_sanctions_energy` | [European Commission — EU sanctions against Russia: energy](https://commission.europa.eu/topics/eu-solidarity-ukraine/eu-sanctions-against-russia-following-invasion-ukraine/sanctions-energy_en) | current | 2026-08-25 |
| `csis_russia_ban` | [CSIS — European Union Imposes Partial Ban on Russian Oil](https://www.csis.org/analysis/european-union-imposes-partial-ban-russian-oil) — think-tank analysis, labelled accordingly | 2022-06-08 | 2026-08-25 |

Re-read this pass: `eia_steo_3a` (the OECD commercial inventory rows),
`eia_steo_chokepoints` (the quarterly Hormuz trajectory), `usda_grain`
(the Aug 2026 circular's ending-stocks tables — a fresh retrieval of a
standing source id).

**Not obtained, recorded so the hunts are not repeated:** Iowa State
AgDM file A2-33 *Cost of Storing Grain* and C2-24 both refuse automated
fetch (403) — `farmdoc_2024` covers the same ground from a peer
institution. The MDPI *Energies* paper on full-containment boil-off
(1996-1073/13/21/5578) returns 403, its DOAJ record also 403, and the
CME Group storage article timed out twice — so **no boil-off rate and no
exchange-listed storage-rate series was actually read this session**;
both fall back to `recollection` labels below. The GIIGNL 2024 annual
report mirror 404'd (global LNG tank capacity stays unretrieved).
Search-result snippets quoting a 0.03–0.05%/day design boil-off and CME
LOOP futures at $0.07→$0.55/bbl-month are leads, NOT citations — nothing
from a snippet enters this memo's sourced claims (the M6 rule).

### (a) The US strategic reserve — FOUND, end to end

* **The monthly stock series is retrieved whole** (`eia_spr_monthly`,
  thousand barrels, crude only — the series name says so, no measure
  trap): Dec 2021 **593,682**; then 2022 monthly: 588,317 / 578,872 /
  566,061 / 547,866 / 523,109 / 493,324 / 468,006 / 445,057 / 416,393 /
  398,569 / 388,419 / **372,030** (Dec 2022); Jan 2023 371,579 — the
  draw stops. **Net calendar-2022 draw: 221.7 million barrels ≈ 30.2 Mt**
  at the sourced 7.33 bbl/t. The shape: mild Jan–Feb (−5.4, −9.4 Mbbl),
  accelerating Mar–Apr (−12.8, −18.2), heavy May–Sep (−24.8 to −29.8
  each month — the June peak is ~0.98 M b/d ≈ 4.1 Mt/month), tapering
  Oct–Dec. **This curve is the M25 scorecard and may anchor nothing.**
* **The authorizations, all input-side** (`doe_spr_history`): the 2022
  IEA-coordinated release — **180.0 Mbbl** (initial 60 Mbbl commitment
  with 30 countries announced Mar 1, 2022; second notice Apr 1; "largest
  oil release in history" announced Apr 7) — plus **FY2022
  congressionally-mandated sales 38.0 Mbbl** and a 1.8 Mbbl Keystone
  exchange. Programmed total ≈ **219.8 Mbbl vs 221.7 observed — the
  ledger ties out within 0.9%**, an identity check nobody fitted.
  `eia_tie_54359` closes the program: the final 15 Mbbl notice of sale
  Oct 18, 2022, delivery December 2022; SPR at 405 Mbbl on Oct 14, 2022
  was "the lowest inventory level the SPR has held since June 1984."
* **Capacity and the 2025 opening stock**: authorized storage capacity
  **714 Mbbl ≈ 97.4 Mt** (`doe_spr_ceser`). Dec 2025 stock **413,464
  kbbl ≈ 56.4 Mt** (`eia_spr_monthly`) — the M24 opening stock, cross-
  checked against `eia_tie_67504`'s independent "413 million barrels."
  The 2025 refill is visible in the series: +19.9 Mbbl over calendar
  2025 (~+2.7 Mt/yr), a trickle next to the 2022 draw rate.

### (b) Commercial and world strategic stocks — FOUND, with the measure trap named

* **World strategic inventories as of December 2025 — the baseline
  year — in one sourced table** (`eia_tie_67504`, covering ~70% of
  global totals): China **~1.4 billion bbl ≈ 191 Mt** (government ~360
  Mbbl ≈ 49 Mt; commercial ~1,000 Mbbl ≈ 136 Mt — China does not report,
  these are EIA's third-party-method estimates and keep that label);
  US SPR 413 Mbbl ≈ 56.4 Mt; Japan **263 Mbbl ≈ 35.9 Mt** (government);
  OECD Europe 179 Mbbl ≈ 24.4 Mt; South Korea 79 ≈ 10.8 Mt; Saudi
  Arabia 82 ≈ 11.2 Mt (on-land); UAE 34 ≈ 4.6 Mt; Iran 71 ≈ 9.7 Mt;
  India 21.4 ≈ 2.9 Mt (Mar 2025). China added ~1.1 M b/d to inventories
  through 2025 — the build is recent and fast.
* **US commercial crude, monthly, crude-only** (`eia_crude_stocks_monthly`):
  Dec 2025 **411,237 kbbl ≈ 56.1 Mt** — almost exactly the SPR's size.
  And a scorecard-side fact for M25: **through the 2022 drawdown,
  commercial crude stocks barely moved** (408–440 Mbbl band all year,
  Dec 2021 421.2 → Dec 2022 430.1, a net BUILD of 8.9 Mbbl) — reality's
  2022 net draw came out of the SPR, not commercial tanks. A model that
  drains commercial storage instead has gotten it wrong.
* **THE MEASURE TRAP, sixth appearance**: `eia_steo_3a`'s inventory rows
  are "commercial crude oil **and other liquids**" — products included,
  NOT crude-only, and not comparable to this model's crude commodity
  without saying so. On that basis OECD commercial inventories run
  2,829 Mbbl end-2025, drawn to a forecast 2,477 by end-2026 (quarterly:
  2,798 / 2,644 / 2,527 / 2,477) and rebuilt to 2,905 through 2027. Use
  for trajectory shape and OECD scale ONLY; the crude-only store sizes
  come from the series above.

### (c) Grain carryover — FOUND, and half of it is in China

* From the Aug 2026 `usda_grain` circular (2025/26 marketing year,
  ending stocks, Mt): **wheat world 280.2** — China 122.2 (44%), US
  25.0, India 21.8, EU 19.1, Russia 12.0; **coarse grains world 330.5**
  — China 178.1 (54%), US 52.3, EU 15.6, Brazil 14.2. The model's grain
  is wheat+corn; country coarse-grain stocks stand in for corn with the
  overstatement (barley, sorghum, oats included) on its face. Combined:
  **~611 Mt of world carryover, ~300 Mt of it Chinese** — grain's
  stocks-to-use is ~25% of a year (wheat 34%, coarse 20%), an order of
  magnitude deeper than oil's strategic cover, and the deepest single
  store in the model will be Chinese grain.
* **The column-order trap bit BOTH WAYS this time, and both were caught
  by anchor-checking before any figure was read off** (the M1 rule): the
  circular's summary table (p.16) extracts oldest→newest while the
  world S&D tables (pp.18, 24) extract newest→oldest. Verified against
  two independent anchors each way (US corn 2024/25 ≈ 378 Mt; world
  wheat 2024/25 ≈ 799 Mt; US coarse 2025/26 ≈ 448 = record corn crop +
  minors; cross-table agreement of 2025/26 wheat 280.2 on both pages).
  Every number above survives both checks.

### (d) LNG storage — the physics labelled, the counterexample recorded

* **The boil-off rate was NOT retrieved** — three documents refused
  (ledger above) — so the M24 `loss_rate` will carry `recollection` on
  its face: full-containment terminal tanks are designed to hold
  boil-off to roughly **0.03–0.05% of contents per day (~1–1.5% per
  month)**; LNG carriers run higher (~0.10–0.15%/day). The label is the
  finding, exactly as the coal-parity hunt twice was. Global terminal
  tank capacity likewise unretrieved (GIIGNL 404) → `recollection`,
  order tens of Mt worldwide — small against a 400+ Mt/yr trade.
* **The honest counterexample, sourced and recorded rather than
  smoothed** (`eia_tie_56400`): Europe's UNDERGROUND gas storage held
  2.02 Tcf on Apr 1, 2023 at 56% full — implying ~3.6 Tcf ≈ **74 Mt of
  LNG-equivalent capacity** — was 95% full entering winter 2022, and
  was filled partly by record LNG imports (14.9 Bcf/d, +65% on 2021).
  Reality's 2022 bridge was storage-shaped. The phase's locked decision
  (LNG stores near-nil, boil-off physics) stands — underground storage
  is pipeline-gas infrastructure, the same product-boundary M13 drew
  for overland lanes, and the model's LNG is cargo — but the evidence
  is on the record: **a future winter-gas backtest would need this
  store, and adding it is kickoff-amendment territory, not a quiet
  commit.**

### (e) Carrying costs — both found as bands, tiers labelled

* **Crude tank storage**: Cushing rates "doubled over the past month"
  to "as high as about 50 cents per barrel per month" in the March 2020
  squeeze, with a real 540,000-bbl sublease offered at 50 ¢/bbl-month
  (`okenergy_cushing`, trade press reprinting Reuters — the weakest
  sourced tier, labelled). Reading the doubling backwards gives a
  normal-times ~25 ¢. Band: **~$0.25–0.50/bbl-month ≈ $1.8–3.7/t-month**
  at 7.33 bbl/t. A wide sourced band, which the kickoff said beats a
  precise recollection.
* **Grain storage**: "four cents per bushel per month, which roughly
  approximates the current price charged to farmers by commercial
  elevators for storage in the Corn Belt" (`farmdoc_2024`, Univ. of
  Illinois). At corn's standard 56 lb bushel (39.37 bu/t — the bushel
  weight itself is a standard constant recalled, labelled when it
  enters the dataset): **≈ $1.6/t-month**. Same order as crude —
  storage costs a dollar-and-change per tonne-month in both markets,
  against commodity values of hundreds per tonne. Carry is real but
  thin, which is what makes multi-month bridging affordable and the
  LP's draw-vs-hold choice non-trivial rather than foregone.
* LNG's carrying cost is dominated by the boil-off loss itself (~1–1.5%
  of a $600+ tonne per month ≈ $6–9/t-month before any tank fee) — the
  physics prices LNG storage out without any hand on the scale.

### (f) The 2026 clock — FOUND, with a sourced stock response

The timeline, assembled entirely from retrieved documents:

| date | event | source |
|---|---|---|
| 4Q25 | Hormuz baseline: oil 21.6 M b/d, LNG 10.5 Bcf/d | `eia_steo_chokepoints` |
| end-Feb 2026 | AIS transit data "especially unreliable" — the escalation marker | `eia_steo_chokepoints` |
| 1Q26 | oil 14.9 M b/d, LNG 7.4 Bcf/d — the slide is already on | `eia_steo_chokepoints` |
| **2026-03-11** | **US authorizes 172 Mbbl SPR release (~120 days); IEA-coordinated 400 Mbbl across 32 members** | `doe_spr_2026` |
| 2026-04-29 | Brent peaks at $118/b | `eia_tie_67865` |
| 2Q26 | oil 4.9 M b/d, LNG 0.8 Bcf/d — the scored quarter; global draws ~4.2 M b/d (est.) | `eia_steo_chokepoints`, `eia_steo_global_oil` |
| 2026-06-09 | EIA: strait "effectively closed in the near term"; OECD inventories lowest since 2003; 2026 demand −1.1 M b/d | `eia_press589` |
| 2026-06-17 | an MOU is signed; prices fall ~$1/b/day after mid-May | `eia_tie_67865` |
| 2026-06-26 | Brent at $72/b | `eia_tie_67865` |
| 3Q26 | draws forecast 3.8 M b/d — still drawing, easing | `eia_steo_global_oil` |
| early 2027 | production and trade patterns "generally return to pre-conflict status" (forecast) | `eia_steo_global_oil` |

* **Input side for M26**: the acute window is roughly **March–June
  2026** (escalation marker to MOU, four months), with a long partial
  tail — the scenario argues its months from this table, and the ±2
  month window sensitivity covers the reading. The **172 Mbbl ≈ 23.5 Mt
  US / 400 Mbbl ≈ 54.6 Mt IEA authorization** is the sourced
  `authorize_drawdown` input, exactly parallel to 2022's 180.
* **Scorecard side**: quarterly transit (`eia_steo_chokepoints`),
  global draw rates and their easing (4.2 → 3.8 M b/d), OECD-lowest-
  since-2003, the price round-trip $118 → $72. Monthly-resolution
  transit was NOT found — quarterly is what exists, and M26 scores at
  the resolution the data has.
* One number to keep in view: global draws of 4.2 M b/d for a quarter
  ≈ **52 Mt pulled from storage in 2Q26 alone** — reality bridged this
  event with stocks at exactly the scale the model's new stores now
  carry, which is the entire bet of the phase in one sourced figure.

### (g) The 2022 timeline — FOUND

* **The disruption's calendar** (`csis_russia_ban`, `ec_sanctions_energy`):
  sixth sanctions package adopted **Jun 3, 2022**; seaborne crude
  import ban effective **Dec 5, 2022**; refined products **Feb 5,
  2023**; Druzhba pipeline exempt (Hungary/Slovakia/Czechia), Germany
  and Poland halting pipeline imports voluntarily — the package covers
  ~90% of EU imports from Russia. Pre-war flow for scale: ~3.1 M b/d of
  Russian crude+products to Europe, ~0.75 via pipeline. So 2022's
  supply shock RAMPED across the year (self-sanctioning, then the
  announced-in-June, binding-in-December ban) rather than arriving in
  one month — M25's scenario months lean on this shape, and its notes
  must say the ramp is stylized.
* **The response's calendar** is (a)'s: IEA coordination Mar 1, the 180
  Mbbl program announced Mar 31/Apr 7, heavy drawdown May–Sep at ~1 M
  b/d, final notice Oct 18, delivery through December, draw stops flat
  in Jan 2023. Input: the authorizations and their dates. Scorecard:
  the monthly curve.

### What this means for M23–M27, in one paragraph

The stores M24 curates now have sourced shapes: a US `spr` store (56.4
Mt opening, 97.4 Mt capacity) beside a US `commercial` store (56.1 Mt);
strategic stores for china (191 Mt on EIA's estimate, label carried),
japan (35.9), OECD-Europe nodes (24.4 to split), south_korea (10.8), and
Gulf on-land stocks; grain carryover concentrated exactly where the
circular puts it (china ~300 Mt, US 74, EU 35); LNG stores near-nil with
a `recollection` boil-off doing the banning and the European
counterexample on the record. Carry costs enter as sourced bands
($1.8–3.7/t-month crude, ~$1.6 grain), thin enough that bridging is
affordable and the draw decision is genuinely the LP's. Both backtests
have their input/scorecard split written down: M25 gets the 180 Mbbl
authorization against the retrieved monthly curve and the
commercial-stocks-flat fact; M26 gets the 172/400 Mbbl authorization
and a March–June acute window against quarterly transit, draw rates,
and the $118→$72 round trip. The clean surprise of the pass: **both
scored events come with their own sourced authorization**, so
`authorize_drawdown` is exercised twice with zero invented volumes —
and the 2022 ledger (219.8 authorized+mandated vs 221.7 drawn) already
ties out before the engine exists.

## M24 — the data: tanks, silos, and twelve months (2026-08-26)

The M22 evidence enters the dataset. Twenty-one stores across fifteen
nodes, `periods` set to twelve, and **not one flow figure touched** — the
dataset stays annual and dividing by twelve is the solver's job, which is
what let a clock land without disturbing a single curated quantity.

### What entered the dataset

| node | commodity | store | opening Mt | capacity Mt | source |
|---|---|---|---|---|---|
| united_states | crude | `spr` | 56.407 | **97.408** | `eia_spr_monthly` / `doe_spr_ceser` |
| united_states | crude | `commercial` | 56.103 | 56.103 | `eia_crude_stocks_monthly` |
| china | crude | `strategic` | 49.113 | 49.113 | `eia_tie_67504` |
| china | crude | `commercial` | 136.426 | 136.426 | `eia_tie_67504` |
| japan | crude | `strategic` | 35.880 | 35.880 | `eia_tie_67504` |
| south_korea | crude | `strategic` | 10.778 | 10.778 | `eia_tie_67504` |
| saudi_arabia | crude | `on_land` | 11.187 | 11.187 | `eia_tie_67504` |
| iran | crude | `on_land` | 9.686 | 9.686 | `eia_tie_67504` |
| uae | crude | `on_land` | 4.638 | 4.638 | `eia_tie_67504` |
| india | crude | `strategic` | 2.920 | 2.920 | `eia_tie_67504` |
| europe_nw | crude | `strategic` | 12.127 | 12.127 | `eia_tie_67504`, allocated |
| europe_med | crude | `strategic` | 8.080 | 8.080 | `eia_tie_67504`, allocated |
| united_kingdom | crude | `strategic` | 2.257 | 2.257 | `eia_tie_67504`, allocated |
| turkey | crude | `strategic` | 1.655 | 1.655 | `eia_tie_67504`, allocated |
| norway | crude | `strategic` | 0.301 | 0.301 | `eia_tie_67504`, allocated |
| china | grain | `carryover` | 300.300 | 300.300 | `usda_grain` |
| united_states | grain | `carryover` | 77.300 | 77.300 | `usda_grain` |
| europe_med | grain | `carryover` | 34.700 | 34.700 | `usda_grain` |
| india | grain | `carryover` | 21.800 | 21.800 | `usda_grain` |
| brazil | grain | `carryover` | 14.200 | 14.200 | `usda_grain` |
| russia | grain | `carryover` | 12.000 | 12.000 | `usda_grain` |

**397.6 Mt of crude and 460.3 Mt of grain**, 857.9 Mt in all. The census
grew 623 → 733 quantities; the new sourced tiers are `eia_tie_67504` (13),
`usda_grain` (+6), `eia_spr_monthly`, `eia_crude_stocks_monthly` and
`doe_spr_ceser` (1 each).

**The sanity check nobody fitted**, months of cover against each node's own
annual demand: United States crude **1.7 months** (reality's SPR plus
commercial is about 41 days), Japan **3.7**, China crude **3.6**, China
grain **7.6**. Those land where the real world's do, from figures curated
one at a time without ever looking at the ratio.

### Five curation decisions, each with its reason

1. **Capacity equals the opening level wherever no tank size was
   published.** Only the SPR has a sourced capacity (714 Mbbl = 97.4 Mt),
   so only the SPR has room to build. Every other store may be drawn down
   and never built up. That is the conservative direction on purpose: a
   store that cannot stockpile ahead of a shock understates the world's
   flexibility, and the phase's headline claim is that stocks bridge —
   inventing tank sizes would put a thumb on that scale.
2. **Carrying costs take the NORMAL-TIMES end of each sourced band.**
   Crude at $0.25/bbl-month — `okenergy_cushing` reports Cushing rates had
   "doubled" to ~50c in the March 2020 squeeze, so ~25c before it, and 2025
   is a normal year — times 7.33 bbl/t times 12 = **$21.99/t-year**. Grain
   at 4c/bushel-month (`farmdoc_2024`) times 39.37 bushels/t times 12 =
   **$18.90/t-year**. Taking the squeeze figure instead would price every
   tank on earth at a crisis rate in the undisturbed baseline. The bushel
   weight (56 lb) is a RECALLED standard constant and is labelled as one.
3. **Every loss rate is zero, and that is stated rather than measured.**
   No loss rate was sourced for a tank or a silo. Crude in steel does not
   meaningfully evaporate, so zero is close to right there; **grain shrink
   is real, unsourced, and unmodelled, which flatters grain storage
   slightly.** The one loss rate M22 did find — LNG boil-off — is a
   `recollection` and goes unused, for the reason below.
4. **OECD Europe's 179 Mbbl is published as one regional figure** and is
   split across the model's five European nodes by their share of the
   region's crude demand — a derived allocation, computed from the
   dataset's own consumption figures so it cannot drift from them.
5. **NO LNG STORE IS WRITTEN, and this is the phase's weakest link — said
   here rather than discovered later.** The M22 hunt for global terminal
   tank capacity came back empty (the GIIGNL mirror 404'd), and the Phase 5
   kickoff is explicit that an empty (d) makes LNG storage "a zero-capacity
   honesty note rather than a store". So **this model's "nothing bridges an
   LNG shock" follows from an unretrieved capacity, not from sourced
   physics**, and M26's asymmetry finding must carry that caveat on its
   face. What M22 did find is recorded and deliberately unused: a recalled
   0.03–0.05%/day boil-off (~13–16%/yr compounded), which would price LNG
   hoarding out on its own if a capacity ever arrives; and a SOURCED
   counterexample — ~74 Mt of LNG-equivalent European UNDERGROUND gas
   storage, 95% full entering winter 2022 (`eia_tie_56400`), which is
   pipeline-gas infrastructure rather than cargo and is kickoff-amendment
   territory. `test_the_dataset_holds_no_lng_and_says_why` fails loudly if
   an LNG store ever appears without that caveat being revisited.

**One asymmetry to carry forward, because it will shape M26's European
result.** The US and China got BOTH layers of inventory — strategic and
commercial — because EIA published both. Everyone else got only the
strategic layer, because that is all the table has. So europe_nw shows
**0.5 months of cover** where the real EU, counting the industry stocks
that satisfy most of its 90-day IEA obligation, holds far more. Europe will
look less resilient in this model than it is, and that is a gap in the
sources rather than a finding.

### The stationary baseline, and the one place the spec was wrong

The undisturbed twelve-month world is twelve copies of the static one, and
every clause of that is measured:

| claim | measured |
|---|---|
| storage flat at its opening level | worst \|closing − opening\| **0.00e+00** over 252 rows |
| twelve identical months | tonnage spread **3.65e-07** Mt |
| no month goes short | zero shortage rows |
| nothing saturates in any month | busiest chokepoint **61.65%** |
| annual prices unchanged | worst gap **1.78e-15** |
| annual lane volumes unchanged | worst gap **3.65e-07** Mt |

**The bill is the one thing the Phase 5 spec got wrong, and M23 already
predicted it.** The spec said the twelve-month bill would EQUAL the static
one. It cannot: the boundary rule freezes every tank at its opening level,
and holding a tonne costs money, so the timed world pays a year's rent the
static world never saw —

    13,008.4968  static bill (freight)
  + 17,440.4514  carrying charge on 857.9 Mt of frozen stock
  = 30,448.9482  twelve-month bill, and the solve agrees to 6.9e-11

That charge is **57.3% of the bill**, it is computable from the dataset
alone, and it is CONSTANT unless a scenario authorises a release — so it
cancels out of every delta the report prints. `Solution.carrying_charge`
carries it so the total can always be taken apart, and the invariant test
asserts the decomposition exactly rather than as a band.

### The neutrality check: every shipped scenario, static vs twelve months

All eleven shipped scenarios are whole-horizon shocks — none names a month
— and none authorises a drawdown, so no tank may move and the clock cannot
change the answer. It does not:

| quantity | worst gap across eleven scenarios |
|---|---|
| bill, freight half | **1.40e-09** |
| carrying charge drift | **0.00e+00** |
| unmet demand | **2.27e-13** |
| prices | **1.14e-13** |
| chokepoint utilisation | **6.77e-10** |
| lane volumes | 1.05e-06 Mt |

The full table is `snapshots/clock_neutrality.json`. The two scenarios whose
lane LISTS differ at all were chased down rather than waved through:
`russia_sanctioned` reports a `uae__india` crude lane in the timed world and
not the static one, and the lane carries **1.05e-06 Mt — one tonne a year**,
straddling the EPS reporting threshold M7 raised to exactly that value;
`europe_2022_gas` shuffles 3.1e-06 Mt at a freight change of 2.0e-06. Both
bills agree to 1e-11. This is the M18 layout-shift warning arriving as
predicted — store columns move the tie-break's column indices — and the
signature it predicted, a freight delta of zero, is what showed up.

The M21 console pin moved by exactly the carrying charge and nothing else:
21,849.3 + 17,440.45 = 39,289.8, with the freight half agreeing to 4e-12.
The test now asserts BOTH halves, so a real change there cannot hide behind
the constant.

### Two instruments re-pointed, and one pin honestly moved

**The severity sweeps and the tranche-sensitivity records are measurements
OF THE STATIC ENGINE**, and their live-agreement tests now replay against
`World.collapsed()` — the same dataset with one period, which IS the
pre-clock world (the figures are annual either way, and a store emits no
column when there is no second month to carry a tonne into). They keep
passing against their existing stored records byte for byte, with nothing
regenerated. `tools/severity_sweep.py` collapses too, so regenerating one
cannot quietly re-point it at the dynamic world.

**M3.5's south_africa pin moved, and the diagnosis is worth keeping.** The
INVARIANT — price equals the IN-row dual plus the share-weighted tranche
bound duals, and at a cut-off tranched node equals the demand-weighted
average of what its buyers would have paid — is untouched, and it is
asserted first. What moved is the SPLIT between the two duals: 1000.6784 →
1000.6219. Reading the months apart shows why. Eleven months report a dual
of 1000.6784 and one reports 1000.0004, each month's bound dual moving the
opposite way so that **every month's price is the same 983.2133**. The
annual figure is the mean of the twelve. So the split is not merely
data-dependent (as it was at M7 and M19.5) but genuinely **non-unique month
to month** — the tie-break canonicalises the primal, not the dual. The
price it makes is pinned; the decomposition is documented, not trusted.

### The referee, on the twelve-month world

`verify_prices` measures every price the report would show by adding a
tonne of that region's demand and re-solving — the definition a price is
supposed to satisfy, computed without going near a dual. Run across the
baseline and all twelve shipped scenarios:

| | |
|---|---|
| prices measured | **949** across 13 worlds |
| disagreements | **0** |
| kinks | **0** |
| worst gap between the dual and the measurement | **6.445e-08** |
| wall clock | **25.3 minutes**, 97–137 s per world |

**The annual check needed no change when the clock arrived, for the second
time in this project.** It perturbs via `scale_demand`, which with no
`periods` range scales every month by the same factor, so the tonne it adds
arrives 1/T in each month — exactly the pro-rata tonne the reported annual
price answers. The referee and the report ask the same question by
construction, which is what happened at M17 with tranches too.

**25.3 minutes is above the ~15 the Phase 5 spec flagged**, and the spec
says that is a measured fact to log rather than a reason to skip the check.
Logged. Each solve is twelve times wider than it was, and the check is one
re-solve per price per direction; the cost is the clock's, not the
referee's.

**Per-month prices are spot-checked rather than swept**, as the spec
prescribes — exhaustive on the toy worlds in `tests/test_invariants.py`,
sampled on the real one. Sampled rows under `spr_release_example.json`, a
genuinely timed shock, with only that month's demand perturbed:

| node | commodity | month | reported | measured | gap |
|---|---|---|---|---|---|
| japan | crude | 5 (shocked) | 761.3371 | 761.3371 | 2.0e-09 |
| china | crude | 5 (shocked) | 764.0990 | 764.0990 | 2.4e-09 |
| europe_nw | crude | 11 (clear) | 8.8920 | 8.8920 | 9.2e-10 |
| japan | lng | 5 (shocked) | 303.9870 | 303.9870 | 4.8e-10 |

That table is also the forward curve doing what M26 will be asked to
report: 761/t inside the contested window against 8.89/t after it, and both
are the solver's own duals.

### What this milestone deliberately did not do

Seasonality is flat — real monthly shape (winter gas, harvest cycles) is a
sourcing job and stays deferred. No floating storage. No LNG store, per
above. Grain shrink unmodelled. The per-buyer switchable stop-prices, the
six recollection pipeline capacities and the uncapped overland lanes are all
untouched, as the Phase 5 kickoff said they would be.

## M25 — the 2022 backtest: the reserve answers the spike (2026-08-26)

`scenarios/spr_2022.json` hands the LP a sourced authorisation to draw the
US Strategic Petroleum Reserve during a 2022-shaped disruption, and asks
three questions of it. The answers came back **PASS, PARTIAL and NULL**, in
that order, and the partial one has a measured cause with a bisected
threshold. **Per the Phase 5 spec's stop clause, the timing residual is
reported here and NOT encoded** — the direction test guards only what the
mechanism earned.

### What the scenario is, and what it is not

| | |
|---|---|
| ops | `russia_oil_embargo.json`'s four per-commodity `close_edge`s, **verbatim**, given months |
| seaborne + Japan | months **3–12** — March 2022 self-sanctioning; Japan's own bar on Russian crude (`csis_russia_ban`, `ec_sanctions_energy`) |
| pipelines | months **6–12** — the sixth sanctions package, adopted **Jun 3 2022**, alongside Germany's and Poland's pledge to halt their Druzhba imports |
| authorisation | **180.0 Mbbl** (`doe_spr_history`) ÷ 7.33 bbl/t (`jodi_conversion`) = **24.5566 Mt**, US `spr`, **from month 3** — anchored on the ANNOUNCEMENT date (Mar 31 / Apr 7 2022), never on the curve |

**The input/scorecard split, enforced by layout.** The authorisation, its
date and the sanctions calendar are policy INPUTS — reality published them
in advance of the behaviour. EIA's monthly SPR stock series is SCORECARD:
it lives in `tools/spr_2022.py` where only the scoring functions read it,
nothing in `data/world.json` or the scenario was derived from it, and it is
what the model is put on trial against. Nothing was moved to improve the
answer.

**Five stylizations, stated out loud** (they are in the scenario's own
`notes` too, so nobody meets the result without them): a 2022-shaped shock
on the **2025 world**; the reserve is therefore the 2025 one — **56.4 Mt
opening against the real Dec-2021 SPR's 593.7 Mbbl ≈ 81.0 Mt, so the model
answers this event with a reserve about 30% smaller than the one that
actually did**; the ramp is a two-step function because `close_edge` is
binary where reality ramped continuously; Druzhba's real exemption for
Hungary, Slovakia and Czechia is not represented (inherited from the M13
file, named rather than quietly fixed); and the 180 Mbbl is the
IEA-coordinated programme, where the full 2022 programmed total including
mandated sales was 219.8 Mbbl — **which the +20% sensitivity case brackets
almost exactly**.

### Question 1 — does the LP choose to draw? **YES, and completely.**

An authorisation is a permission, not an instruction, so a reserve nobody
touches was a live possibility. It did not happen:

| | |
|---|---|
| authorised | 24.5566 Mt |
| net drawdown | **24.5566 Mt — 100.0% of the authorisation** |
| gross drawn | 24.5566 Mt (no pre-build; there is nothing here worth building for) |
| robustness | **100% in all four ±20% cases** — carry ×0.8, ×1.2, authorisation ×0.8, ×1.2 |

### Question 2 — does it draw DURING the disruption? **PARTIAL — gated right, timed wrong.**

Gated correctly: **100% of the draw falls inside the disruption window
(months 3–12) and not one tonne falls before it**, which is the boundary
rule biting exactly as M23 designed it. But *when* inside the window is
wrong, and not marginally:

| | model | observed (`eia_spr_monthly`) |
|---|---|---|
| monthly draw, Mt | 0, 0, **16.01, 8.54**, 0, 0, 0, 0, 0, 0, 0, 0 | 0.73, 1.29, 1.75, 2.48, 3.38, **4.06**, 3.45, 3.13, 3.91, 2.43, 1.38, 2.24 |
| peak month | **3** | **6** |
| centre of mass | **3.35** | **6.96** |
| months drawn | **2** | **12** |
| share in the May–Sep heavy window | **0.0%** | 57.6% |
| shape correlation | **−0.211** | — |

The residual is **−3.61 months** of centre of mass, and the correlation is
*negative*: the model draws while reality was still ramping, and has
finished before reality got heavy.

### Why — and it is one comparison, not a mystery

M23's forward-spread identity, turned into a diagnostic instrument. A store
carrying stock strictly inside its bounds needs `price(t+1) = price(t) +
carry` (every store here has `loss_rate` 0, so the `/retain` term is 1).
Turn it around and it says when a reserve will **wait**: holding a tonne one
more month pays only if the month-on-month price rise covers the carry.

| | |
|---|---|
| carry | **1.8325 /t-month** (the sourced $21.99/t-yr, M24's normal-times reading of `okenergy_cushing`) |
| US crude price path, twin | 4.633, 4.633, **5.627**, 5.627, 5.627, **5.922**, 5.922 … |
| largest month-on-month rise | **0.9941 /t** (month 2 → 3) |
| steps that cover the carry | **none** |

**No step covers the carry, so waiting never pays and the reserve empties as
early as it is allowed to.** Bisected, the way M14 bisected the war-risk
flip rather than reading it off a grid:

> **The draw only begins timing itself below a carry of 8.1902/t-year —
> 37.2% of the sourced 21.99 — and at zero carry the peak moves to month 6,
> the month reality peaked.**

That last clause matters. The timing **mechanism is alive**: at zero carry
the LP holds stock back for months 6–10, which is the deep phase the *input*
calendar creates when the pipelines close on Jun 3. Reality's peak was June.
The model reproduces that ordering the moment the carry stops swamping it.
What failed is not the mechanism but its scale against a disruption this
mild.

### Question 3 — does it send the barrels where the gap is? **THERE IS NO GAP.**

The embargo is a **pure rerouting event: unmet demand is 0.0000 Mt in the
twin and 0.0000 Mt with the release.** Russian crude sails to Asia, Europe
buys elsewhere, and the entire cost of the event is freight. So the question
as posed has no answer here, and the honest substitute is the one a min-cost
model *can* answer — the released tonnes stand in for the dearest tonne
somebody would otherwise have produced:

| producer | twin → authorised | |
|---|---|---|
| iraq | 99.62 → 81.75 | **−17.866 Mt** |
| west_africa | 96.60 → 91.70 | −4.902 |
| venezuela | 46.81 → 45.21 | −1.601 |
| kuwait | 123.99 → 123.80 | −0.188 |
| **total displaced** | | **24.5566 Mt** |

**The displacement identity ties out to 1.07e-14 Mt** — with no shortage to
relieve, every released tonne displaces exactly one produced tonne. It
displaces Iraq hardest, whom this very embargo had just made Europe's swing
barrel. The lane list confirms the reroute is real rather than a tie swap
(`canada__united_states__pipe` −63.3 Mt, `canada__japan` +18.1,
`uae__china` +16.2, each with a substantial `cost_delta`).

**What the release is worth, decomposed** — and this is the finding behind
the finding:

| | |
|---|---|
| benefit (twin − authorised) | **546.21** |
| of which carrying cost saved | **434.35 — 79.5%** |
| of which freight and handling | 111.86 — 20.5% |

**Four fifths of the release's value in this model is the carrying cost it
stops paying, not the scarcity it relieves.** That is the same fact as the
timing failure seen from the cost side: an event that creates no scarcity
gives the reserve nothing to answer, so the LP takes the one saving that is
always on offer — the rent on the tank — and takes it immediately.

### Sensitivity — carry and authorisation ±20%, one at a time

| case | drew | net Mt | peak month | flips |
|---|---|---|---|---|
| reference | yes | 24.557 | 3 | — |
| carry ×0.8 | yes | 24.557 | 3 | centre of mass 3.35 → 3.85 |
| carry ×1.2 | yes | 24.557 | 3 | nothing |
| authorisation ×0.8 | yes | 19.645 | 3 | nothing |
| authorisation ×1.2 | yes | 29.468 | 3 | nothing |

**Nothing that matters flips**, which is the expected result once the
bisection is known: the timing needs carry to fall by 63%, and ±20% does not
reach it. Carry ×0.8 spreads the draw slightly (9.51 / 9.14 / 5.90 across
months 3–5) and moves the centre of mass half a month — visible motion in
the right direction, nowhere near enough. Records:
`snapshots/spr_2022_scorecard.json`, replayed live by
`test_the_2022_reserve_scorecard_exists_and_replays_live`.

### One control that is true but VACUOUS, and must not be quoted

Reality's own check was that **US commercial crude stocks barely moved**
through the 2022 drawdown (a net *build* of 8.9 Mbbl) — the draw came out of
the SPR, not commercial tanks. The model agrees: the commercial store does
not move. **This is not a finding.** M24 curated `commercial` with capacity
equal to its opening level (56.1033 = 56.1033) because no tank size was
published, so it has zero headroom to build and an unauthorised floor it
cannot cross. It agrees with reality **by construction**, and quoting it as
a match would be exactly the kind of plausible-but-empty number this project
keeps almost shipping.

### What is encoded, and what is left open

`test_the_2022_reserve_release_direction_holds` asserts only the earned
parts: the LP draws, takes the whole authorisation, draws nothing before the
window, relieves no shortage because there is none, displaces production
one-for-one, and displaces Iraq hardest. Its docstring carries the residual
in full, so the failure travels with the test rather than living only here.

**Left open for the human, which is where M25 stops.** The model draws 3.6
months early because the sourced carrying cost is about 1.8× the largest
monthly price step this event produces. Three readings, and choosing between
them is a judgement about what the model is for, not something the data
settles:

1. **The carry is right and the disruption is too mild.** Real 2022 was a
   genuine global supply shock — Russian output fell, OPEC spare was thin,
   Brent went past $120. This model's embargo only reroutes, because the
   world has adequate capacity and no risk. On this reading M25 is a correct
   answer to a weaker question, and the fix is a scenario that REMOVES
   barrels rather than moving them.
2. **The carry is right and perfect foresight is the problem.** A real buyer
   in March 2022 did not know how long the war would run; this LP does. A
   reserve that knows exactly when the trouble ends has no reason to hold
   anything back for it.
3. **The carry band's other end does NOT help, and saying so pre-empts the
   obvious proposal.** M24 took the normal-times reading ($0.25/bbl-month)
   of a band whose sourced upper end is $0.50 — and the bisection says
   timing needs carry *lower*, not higher, so that end of the band moves the
   answer further away.

Nothing here was tuned toward any of the three, and no scenario was
escalated until the shape improved. The measured residual is the deliverable.

## M26 — the 2026 backtest, given its duration (2026-08-26)

`scenarios/hormuz_2026_timed.json` takes the frozen contested backtest's
ops — **values untouched**, only months added — and gives them the sourced
March–June 2026 window, plus the release the US announced on 2026-03-11.
Four things scored: bridging, the LNG asymmetry, the forward curve, and
(inherited from M25's stop) the drawdown SHAPE. **All four came back, and
M25's one failure did not repeat.**

### What the scenario is

| | |
|---|---|
| ops | `hormuz_2026_contested.json`'s two, verbatim — the M10 throttle (0.1578 = 244.0 / 1546.1) and the M12 severity-1.0 contest |
| window | months **3–6** (March–June 2026), clear after — escalation marker end-Feb, 2Q26 the scored quarter, MOU signed 2026-06-17 (`eia_steo_chokepoints`, `eia_tie_67865`) |
| authorisation | **172 Mbbl** (`doe_spr_2026`, 2026-03-11) ÷ 7.33 bbl/t = **23.4652 Mt**, US `spr`, from month 3 |
| frozen file | `hormuz_2026_contested.json` is **untouched**, and remains the permanent-shock instrument |

The same document sources an IEA-coordinated **400 Mbbl across 32 members**,
but **no source gives its country split**, so only the US figure enters the
scenario. An IEA-wide pro-rata variant is carried in the sensitivity records
as an explicitly DERIVED allocation — and it turned out to be the most
informative case in the whole milestone (below).

### THE LIKE-WITH-LIKE RULE, measured rather than asserted

The spec's sharpest warning, and it earns its place:

| through Hormuz | in the contested months | blended across the year | observed 2Q26 |
|---|---|---|---|
| crude | **−74.3%** | −23.3% | **−77.3%** |
| LNG | **−100.0%** | −33.3% | **−93.2%** |
| grain | 0.0% | 0.0% | — |

**The blended-year number is not a worse estimate of the same thing; it is
an answer to a different question.** Months 7–12 run clear, and months 1–2
run *above* baseline while the world fills its tanks, so the annual figure
dilutes a four-month event across twelve. Scoring −23.3% against a
quarterly observation of −77.3% would have read as a catastrophic model
failure, and would have been an arithmetic error. For the same reason
nothing here is scored against the permanent shock's 273.3 Mt of unmet
demand — a twelve-month figure for a twelve-month shock. The in-window
crude figure reproduces the static contested backtest's −74.3% exactly,
which is the consistency check that the clock changed nothing it should
not have.

`test_the_2026_timed_backtest_direction_holds` asserts the two figures
stay far apart, so the trap cannot quietly reopen.

### (i) Bridging — against the ZERO-STORAGE TWIN, and in two channels

The honest denominator is the identical timed scenario in a world with **no
tanks at all**. Not the baseline (which blends disruption with bridging),
and not the permanent shock. The twin is instrumentation, deliberately NOT
a scenario op — a diagnostic counterfactual is something a tool does to a
world, not something a scenario says about one.

| world | unmet, Mt | |
|---|---|---|
| no tanks at all | **91.1137** | the gap to be bridged |
| tanks, no authorisation | 64.4313 | **erased by headroom: 26.6825** |
| tanks + the sourced release | **40.9661** | **erased by release: 23.4652** |
| | | **total erased 50.1477 = 55.04%** |

**Both channels erase exactly their own volume**, to 3.2e-14 and 4.3e-14 Mt:

- the **headroom channel** needs no authorisation at all. The SPR is the
  only store M24 gave room to grow (97.4 Mt capacity against a 56.4 opening
  — every other store's capacity equals its opening level because no tank
  size was published), and with perfect foresight it fills that room in
  months 1–2 and spends it in months 3–6. 26.68 Mt built, 26.68 Mt of
  shortage erased.
- the **release channel** is the sourced 23.4652 Mt, and it erases 23.4652
  Mt.

The identity is not a coincidence: with the strait pinned at its ceiling, a
tonne of stock made available inside the window is a tonne of demand
served. Storage here is **100% efficient at converting stock into supply**,
because the binding constraint is transit and the stock sits outside it.

**Crude specifically: 68.78 → 18.64 Mt, a 72.9% reduction.** All four
window months still go short; nothing is fully rescued.

**Does the sourced 2026 record corroborate the direction?** Model draws
33.1 Mt across months 4–6 = **2.67 M b/d**, against observed global draws
of **4.2 M b/d** in 2Q26 (`eia_steo_global_oil`). Same order, 64% of it —
and the model's is one country's reserve where the observation is every
inventory on earth, commercial included, so understating is the expected
direction. The phase's founding bet was M22(f)'s note that 2Q26 pulled
~52 Mt from storage, "exactly the scale the model's new stores now carry".
It does.

### (ii) The LNG asymmetry — DATED, NOT CLOSED, exactly as expected

| | twin | tanks, no release | tanks + release |
|---|---|---|---|
| unmet LNG, Mt | 22.3296 | 22.3296 | 22.3296 |

**Identical to the tonne across all three worlds — 0.00% erased.** Nothing
bridges LNG here, and LNG through the strait is −100.0% in every contested
month against an observed −93.2%: the Phase 4 overshoot **survives the
clock and is merely given dates**, which is precisely the honest
expectation the spec set.

**THE CAVEAT THIS FINDING MUST ALWAYS CARRY, from M24:** the dataset holds
**no LNG store**, because the capacity hunt came back empty. So "nothing
bridges an LNG shock" follows from an **unretrieved number, not from
sourced physics**. `test_the_dataset_holds_no_lng_and_says_why` fires if an
LNG store ever appears without this being revisited.

### The finding nobody predicted: THE CEILING PINS THE TOTAL, STORAGE PICKS THE MIX

The spec said that if the overshoot heals in some month, that is "a finding
to diagnose, not a victory to bank". It heals in two sensitivity cases, and
the diagnosis is clean.

| case | crude | grain | LNG | **total** | utilisation |
|---|---|---|---|---|---|
| twin (no tanks) | 71.94 | 9.38 | 0.00 | **81.327** | 1.0000 |
| tanks, no release | 71.94 | 9.38 | 0.00 | **81.327** | 1.0000 |
| US 172 Mbbl | 71.94 | 9.38 | 0.00 | **81.327** | 1.0000 |
| IEA-wide (DERIVED) | 59.48 | 9.38 | **12.47** | **81.327** | 1.0000 |

*(Mt across the four contested months.)* **Total spread across all four:
1.42e-14 Mt.** The strait is at its ceiling in every case; storage cannot
change how much crosses, only *what* crosses. Crude 71.94 → 59.48 buys LNG
0.00 → 12.47 — an exact swap.

**This is M14's finding restated with a new instrument.** M14: under a
binding throttle the war-risk premium does not change how much crosses, it
changes which cargo crosses. M26: neither does storage. So the LNG
"healing" in the IEA-wide case is **not the model learning to keep LNG
sailing** — it is crude vacating the strait. The Phase 4 overshoot is
untouched as a mechanism; LNG still loses every contest for transit at the
reference release size, and only gains space when crude stops wanting it.

**And the geography is sharp.** The US SPR draws the identical 50.15 Mt in
both the reference and IEA-wide cases and moves the mix **not at all**;
what moves it is Japan (15.70 Mt) and South Korea (4.72) drawing their own
strategic stocks. **Only stock held BEHIND the constraint frees capacity
inside it.** Atlantic-basin stock serves its own region — useful, but it
cannot buy a berth through Hormuz. That is a policy-shaped conclusion the
static model could not have produced, and it is stored in
`snapshots/hormuz_2026_scorecard.json` under `strait_mix`.

### (iii) The forward curve — read off the duals

Mean crude price per tonne, by phase of the year:

| node | pre-window (1–2) | in window (3–6) | reopened (7–12) | in / reopened |
|---|---|---|---|---|
| united_states | 745.77 | 751.26 | 4.63 | **162x** |
| japan | 744.78 | 759.08 | 9.27 | 82x |
| china | 746.14 | 761.94 | 11.17 | 68x |
| europe_nw | 745.54 | 757.57 | 8.89 | 85x |
| india | 737.45 | 753.39 | 2.48 | 304x |

Contested months dear, reopened months cheap — and **the pre-window months
are dear too, nearly as dear as the shock itself.** With perfect foresight
the model prices the *anticipation*, not only the event: months 1–2 are
expensive because the whole world is bidding for tonnes to put in tanks.
Reporting a single "out of window" average would have averaged those two
opposite things into a meaningless 190; the tool keeps pre, in and post
apart for that reason.

**The carry identity holds exactly.** In all five months where the SPR sits
strictly inside its bounds, `price(t+1) − price(t) = carry/12` to a worst
gap of **1.80e-14**. At month 6 the store reaches its authorised floor and
the identity correctly stops applying — a bound, not an interior. The US
path 748.52 → 750.35 → 752.18 → 754.01 steps by exactly 1.8325 each month,
which is the sourced $21.99/t-year over twelve. Calendar-spread
no-arbitrage, emerging from the LP rather than asserted.

### (iv) The drawdown shape — M25's retrial, and it passes

M25 accepted a timing residual on the express grounds that this scenario is
the retrial: an embargo reroutes and creates no scarcity, a throttled
strait destroys capacity and does.

| | M25 (embargo) | M26 (strait) |
|---|---|---|
| draw per month | 0,0,**16.01,8.54**,0,0,0,0,0,0,0,0 | 0,0,**17.04,12.59,11.40,9.11**,0,0,0,0,0,0 |
| months drawn | 2, of a 10-month window | **4, of a 4-month window** |
| drew in every shocked month | no | **yes** |
| centre of mass | 3.35 | 4.25 |
| draw outside the window | 0 | **0.00e+00** |

**The reserve now draws in every shocked month and in no other.** M25's
diagnosis said the timing mechanism was alive and merely swamped — that
waiting pays only when the month-on-month price rise covers the carry
(1.8325/t-month), and the embargo's largest step was 0.9941. Here the price
path steps by exactly the carry while the store is interior, which is the
signature of a store that is *choosing* its schedule rather than dumping.
**The retrial confirms M25's diagnosis rather than merely passing.**

The draw still declines across the window (17.0 → 9.1) while shortage
*rises* (5.7 → 13.7), because the reserve exhausts itself against its
authorised floor by month 6. And it stops dead at month 7 where reality was
still drawing at 3.8 M b/d in 3Q26 — the perfect-foresight edge, since the
model knows in month 1 exactly when the strait reopens.

### Sensitivity — window ±2 months, carry ±20%, plus the IEA variant

| case | erased share | what flipped |
|---|---|---|
| reference (window 3–6, US 172 Mbbl) | 55.0% | — |
| window 3–4 (length −2) | **100.0%** | everything: no shortage at all, and LNG regains the strait |
| window 3–8 (length +2) | 36.7% | erased share, months drawn |
| carry cost ×0.8 | 55.0% | **nothing** |
| carry cost ×1.2 | 55.0% | **nothing** |
| IEA-wide authorisation (DERIVED) | 89.2% | erased share, and the LNG asymmetry |

**Carry is irrelevant here, and that is itself the M25 contrast.** In M25
the carry decided everything about timing because the event supplied no
price gradient; here the event supplies an enormous one (751 against 4.63),
so ±20% on the carry changes not one conclusion.

**The window length is what the answer is most sensitive to** — halve it
and stocks cover the whole event; extend it by two months and they cover
barely a third. That is the honest shape of a stock-bridging claim: a
reserve is a fixed quantity against a shock of a duration nobody knows in
advance, which is exactly the uncertainty this model's perfect foresight
assumes away.

### What is encoded, and what is not

`test_the_2026_timed_backtest_direction_holds` guards: the twin really has
no storage and really goes short; bridging is 35–75% of the twin's gap and
>50% of the crude gap; the release erases exactly its own volume; LNG is
untouched to 1e-6 across all three worlds; LNG in-window ≤ −99% and crude
≤ −60%; the blended and in-window figures stay far apart; the ceiling
identity holds to 1e-3 across three storage levels; and the reserve draws
in every shocked month and none outside.

It does **not** assert the exact tonnages (bands are loose on purpose), and
it does **not** assert the LNG overshoot away — if fix #6 ever lands, the
`≤ −0.99` is to be revisited deliberately and with a write-up, never
loosened.

### What this milestone deliberately did not do

The IEA-wide allocation stays a sensitivity case and never enters the
scenario, because no source gives the split. No value from the frozen
contested backtest was retuned. Europe still holds only its strategic layer
(the M24 gap), so European cover remains understated, and the IEA-wide
case's European draws inherit that. And nothing was done about the
perfect-foresight edge at month 7, which is a formulation property, not a
data one.

## M27 — the console: the clock on screen (2026-08-26)

The last milestone of Phase 5, and the one that makes the previous five
visible. A month scrubber on the console bar; the map draws the selected
month; node panels gain a price strip, a stock line and months of cover;
the chokepoint panel gains its per-month shape; the impact report gains a
timeline. **No restyling — the deferred redesign stays deferred**, and
every new element borrows the existing tokens.

### The rule that makes a scrubber readable

**A drawn month's flows are ANNUALIZED (× T).** A month's tonnage is 1/T
of an annual one, so drawing it raw would collapse every arc to its
minimum width the instant the scrubber moved, and the eye would read that
as the world shutting down. Multiplying back by T puts each month on the
same scale the baseline is drawn in, so **an arc's width changes only when
the world's actual rate of shipping changed** — the only comparison a
scrubber is for. Verified exactly rather than by eye: on the stationary
baseline, month 1 annualized reproduces the annual flow set **lane for
lane with a worst gap of 0.00e+00 Mt and identical widths**.

**LEVELS ARE NEVER ANNUALIZED, and the distinction is test-pinned.** Stock
is tonnes held, not tonnes per year; scaling it by twelve would be
nonsense. Flows are rates and get × T; stock levels, draws and fills are
reported as themselves. Months of cover divides a level by a monthly rate
(annual consumption ÷ T) and so comes out in months —
`test_a_stock_level_is_never_annualized` and
`test_months_of_cover_is_stock_over_that_months_demand` guard both halves,
because this is exactly the kind of inconsistency that gets "fixed" into
consistency later by someone tidying up.

**One place deliberately does NOT annualize: the timeline table.** It is
the CLI's timeline block rendered in a browser, and the checkpoint is that
the two agree to the digit. Measured side by side, month 3 of the M26
backtest reads `233.7 | 5.7 | 867.5 | 17.0` in both.

### The rendering choice, measured before it was made

The spec asked for the payload and latency numbers before the decision.
Measured on the M26 scenario: one layer set is **29.9 KB** and takes
**7 ms** to build and render; a shock response was **182 KB** on top of a
~800 ms solve.

| | render all twelve up front | render one per scrub step |
|---|---|---|
| payload per solve | 182 → **907 KB** | 182 KB |
| added server time per solve | **+88 ms** (~10%) | 0 |
| latency per scrub step | **0 ms** | ~7 ms + a round trip |
| server state | **none** | a cache of the last solve |

**All twelve, chosen for the last row.** A per-step endpoint cannot
re-solve — that is ~800 ms — so it would have to cache the last solve
server-side, and `/api/shock` is a pure `plan → apply → solve → diff` pipe
with no state at all. The measured cost of keeping it that way is 88 ms
and half a megabyte on localhost. (The human did not pick between the two
when asked; the recommendation was taken and is recorded here as
reversible.)

**A STATIONARY WORLD SHIPS ONE SET, not twelve** — and `stationary` is
MEASURED, never assumed. `months_view` compares every month's flows
against month 1 and reports the largest gap; the undisturbed baseline
comes back stationary at a drift of **3.65e-07 Mt**, which is the same
figure M24 measured, so the page ships one layer set and the baseline
payload is **241 KB rather than 569**. A shocked world comes back
non-stationary (drift 2.07e+01) and gets all twelve. Nothing decides this
by asking whether a scenario exists; it looks at the numbers, and the raw
drift rides along in the view model so the flag can never hide the
measurement it came from.

**The tolerance is solver noise, and that is a measurement too.** 1e-6 Mt
— one tonne a year — not the 1e-9 used for exact identities, because M24
had already measured the undisturbed world's month-to-month spread at
3.65e-07 and found a lane straddling the EPS threshold at 1.05e-06.

**Three things are dropped on the wire, in `app._wire_vm` and only
there**: arc `path` strings (the rendered SVG already carries the
geometry), `months[].nodes` and `months[].chokepoints` entirely (they are
render input the browser never reads — panels get their per-month figures
from `price_strip`, `stores` and `utilization_by_month`), and every month
after the first when the world is stationary. The object `mapview` returns
is untouched, so the tests still read exactly what the renderer did.

### Driven in the live browser, and what it showed

Everything below was read out of the live DOM at `127.0.0.1:5087`, not
inferred. (Screenshots were unavailable in this session — the browser pane
was not compositing — so the evidence is the numbers themselves, which is
the stronger check for this milestone anyway.)

**Scrubbing the M26 backtest**, month by month:

| | arcs drawn | Hormuz | readout |
|---|---|---|---|
| the whole year | 96 | 66% | — |
| month 1 | 82 | 66% | 0.0 Mt unmet · 871 Mt in tanks |
| month 4 | 78 | **100%** | 10.2 Mt unmet · 855 Mt in tanks · **12.6 Mt drawn** |
| month 7 | 79 | 62% | 0.0 Mt unmet · 834 Mt in tanks |

The strait saturates **only inside the sourced window**, the tanks build
ahead of it and draw through it, and the map genuinely redraws. The
chokepoint panel's per-month strip says the same thing in one line:
**66 · 66 · 100 · 100 · 100 · 100 · 62 · 62 · 62 · 62 · 62 · 62**.

**The "changes only" view scrubs too**: 50 changed lanes across the year,
16 in month 1 (the pre-build's reroutes), 43 in month 4, and **0 in month
10** — after the strait reopens there is nothing left to draw, which is
the clearest thing the clock put on screen.

**A node panel at month 4** (United States, crude): price strip with month
4 highlighted at **750** (the forward curve's 750.35), and the SPR line
reading `month 4 · 66.1 → 53.5 Mt · drew 12.59 Mt · 0.8 months of cover`.
Both explainers present — the store's boundary rule and the foresight
warning.

**Both scenario files reproduce their milestones from the picker.** M26:
bill 52,005.6, timeline rows identical to the CLI. M25: bill 30,751.3,
stocks drawn 24.6, months in shortage **none**, draws of 16.0 and 8.5 in
months 3 and 4 — M25's front-loaded dump, on screen.

**Save → clear → reload round-trips both new things.** Saved from the
console, the file carried `"periods": [3, 6]` on the throttle and the
contest and the full `authorize_drawdown`, and reloading it reproduced
52,005.6 to the digit. **Zero console errors throughout.**

### Two things the console was getting wrong, found by driving it

1. **A period-ranged shock looked exactly like a whole-year one.** The
   modification chips said `Hormuz capacity ×0.1578` whether the throttle
   ran for four months or twelve — which is precisely the difference
   between M26's timed backtest and the frozen permanent-shock instrument
   it is deliberately not. Chips now say `(months 3–6)`.
2. **`authorize_drawdown` rendered as raw JSON**, because `modLabel` had
   no case for the op M23 added. It now reads
   `authorise 23.5 Mt from United States "spr", month 3+` — and says
   *authorise*, never *draw*, because the op is a permission and the
   drawing stays the solver's choice.

### Where the numbers live

Every per-month figure on screen exists in `mapview.py` first, where the
tests read it — the M4 rule with a calendar attached. New there:
`months_view()`, `month_arcs()`, `month_nodes()`, `month_chokepoints()`,
`month_delta_arcs()`, `_lane_geometry()`, `_price_strip()`,
`_stock_lines()`, `_timeline()`, plus `utilization_by_month` on the
chokepoint panel. The JS formats and reveals; it computes nothing, and the
SVG is server-generated in **every** state including every month.

`FORESIGHT_EXPLAINER` and `STORE_EXPLAINER` are imported from
`engine/solve.py` rather than restated, so the console and the CLI cannot
drift — the same discipline `RENT_EXPLAINER` and `PREMIUM_EXPLAINER` got
at M15.

One test worth naming: **the annual price on a panel must be the MEAN of
the twelve figures in its strip** (M23's conversion rule — quantities sum,
prices average). It holds across every determinate price on the real
world, which is that rule checked on screen rather than in a docstring.

### What this milestone deliberately did not do

No restyling, no chart machinery — twelve figures, numbers only, and the
full curve stays queryable in `period_prices`. No month NAMES: the dataset
has no calendar origin, and inventing "March" for period 3 would be a
claim the data does not make. The scrubber appears only when the world has
a clock, so a single-period dataset renders exactly the console this
project had before Phase 5.

---

## M28 findings memo — Phase 6 sourcing pass: the shapes (2026-08-26)

The hunt: which months the world's grain arrives, which months its LNG
is wanted, whether crude has a season worth modelling, the peak the
grain stores must be allowed to reach, and the re-hunt of the LNG tank
capacity that M22 could not retrieve. Five targets from the Phase 6
kickoff — **(a)** harvest calendars, **(b)** LNG demand shapes,
**(c)** the grain stocks cycle and its peak, **(d)** the LNG tank
re-hunt, **(e)** crude's flatness. All five came back accounted for:
(a) partially (two producers refused retrieval and are labelled),
(b)–(e) with retrieved primary data end to end. **No dataset figure
changed this milestone** — everything here is input to M31's curation,
recorded first. Staged tables live in `data/m28_staging/`; the two
derivation scripts are `tools/m28_giignl_tanks.py` and
`tools/m28_stage_shapes.py`.

**The circularity split, extended to seasons** (third statement of the
rule): a harvest CALENDAR is input — climate and custom, published for
decades, fair anchor for a profile. A monthly demand SHAPE is input for
the same reason. The stocks CYCLE — the path US grain stocks actually
trace through Sep/Dec/Mar/Jun — is **scorecard**, the M32 backtest's
yardstick, and may anchor nothing. One number straddles the line and is
flagged where it lives: the Dec-1 stocks PEAK is used as input to store
CAPACITY curation (an observed level standing in for an unpublished
tank size — M24's capacity=opening honesty, one notch better).

### New sources (all retrieved and read 2026-08-26)

| id | document | for |
|---|---|---|
| `nass_grst_2025_26` | USDA NASS Grain Stocks, the four 2025/26 quarterly reports (PDFs read whole) | the stocks cycle + the Dec peak |
| `nass_fcdate10` | NASS Field Crops Usual Planting and Harvesting Dates (Oct 2010) | US harvest windows, per-state |
| `usda_ah697` | USDA ERS Agricultural Handbook 697 (p.13 read) | bushel→tonne: corn 25.4 kg/bu, wheat/soy 27.2155 |
| `giignl_2026` | GIIGNL Annual Report 2026 edition (public mirror PDF, tables parsed whole) | per-terminal LNG tank capacities; 2025 trade cross-checks |
| `clng_physics` | Center for LNG, The Physics of LNG | density band 420–450 kg/m³ (association page, labelled) |
| `eurostat_nrg_cb_gasm` | Eurostat monthly gas consumption API (updated 2026-08-25) | EU consumption shapes, 9 geographies |
| `eurostat_nrg_ti_gasm` | Eurostat monthly LNG imports API (siec G3200) | EU import shapes, 6 geographies |
| `jodi_gas` | JODI-Gas World Database (full CSV, filtered) | Japan/Korea/China/India monthly LNG imports to 2026-06 |
| `eia_steo_m` | EIA STEO full monthly workbook, Aug 2026, table 3a | world liquids consumption by month |
| `fao_giews_briefs` | FAO GIEWS country briefs: BRA, CHN, RUS, UKR, IND, ARG | harvest month statements, quoted verbatim |
| `jrc_mars_jul2026` | JRC MARS Bulletin Vol. 34 No 6 (July 2026) | the European harvest anchor |

**Not obtained, recorded so the hunts are not repeated:** the FAO
cropcalendar app and the AMIS calendars page are JS applications with no
fetchable text or discovered API; ABARES' Australian Crop Report refused
twice (timeout, then ECONNRESET); GIEWS has no Canada page; the BP/EI
approximate-conversion-factors PDF has moved (returns HTML). Australia
and Canada therefore carry `recollection` harvest labels in the staging
table and **get no profile at M31 unless the human accepts the label** —
Australia matters more, because its Nov–Jan harvest is antiphase to the
whole northern hemisphere.

### (a) Harvest calendars — sourced for the big five, labelled where not

`harvest_calendars.json`, every claim with its verbatim quote and tier.
US: complete, per-state, from `nass_fcdate10` with positional
cross-checks against the harvested-acres column (corn IL Sep 23–Nov 5,
IA Oct 5–Nov 9; soy late Sep–Oct; winter wheat KS Jun 20–Jul 5; spring
wheat ND Aug 8–Sep 13). Russia: winter cereals harvested Jul–Aug, spring
to Nov (GIEWS, verbatim). India: Rabi wheat from late March, Kharif
grains Oct–Jan (GIEWS). Argentina: wheat Nov–Jan, maize from March
(GIEWS). EU: winter-crop harvest complete in the south by early July
2026 (`jrc_mars_jul2026`, verbatim). China: maize harvest October is
sourced; **winter wheat's June harvest is NOT** — the brief states only
its November planting, so China's biggest crop carries a flagged
recollection month. Ukraine: planting-only in the brief (war reporting
displaced the calendar boilerplate); harvest months are recollection,
flagged. Brazil: first-season maize from February is sourced; **soy's
Feb–Apr — most of Brazil's tonnage — is recollection**, flagged.

### (b) LNG demand shapes — and the two shapes DISAGREE, measured

`lng_monthly_shapes.json`: candidate mean-1 monthly weights averaged
over 2023–2025. The finding that will govern M31's curation argument:
**European gas CONSUMPTION peaks in January (EU27 max/min ratio 2.53,
Germany 3.44, France 4.30) but European LNG IMPORTS peak in APRIL
(EU27 ratio only 1.29)** — nearly antiphase, because reality's
underground gas storage sits between the two, absorbing all summer and
serving all winter. This model has NO European gas storage (M24: Europe
holds only its strategic crude layer), so the choice of shape decides
what the model claims: consumption-shaped demand asks the strait system
to deliver Europe's winter directly; import-shaped demand hard-codes
reality's storage cycle into "demand" at the border. Neither is
innocent; M31 argues it per node with this measurement on the table.
Japan and Korea have no such buffer — they burn on arrival, their
import shape IS their consumption shape — and JODI gives them winter
peaks at ratios 1.45 and 1.55 (through June 2026). China: December peak,
ratio 1.69. **India: ratio 1.07 — measured nearly flat**, the honest
flat candidate.

### (c) The US grain stocks cycle — the phase's yardstick, and the peak

`us_quarterly_grain_stocks.json`, all four NASS reports read whole, all
figures verbatim in bushels with AH-697 conversions beside them.
The three-crop total: **Sep 1 105.2 Mt → Dec 1 473.1 → Mar 1 321.6 →
Jun 1 188.3** — peak/trough 4.5×. Two structural facts for M31/M32:
**wheat is in antiphase to corn and soy** (wheat PEAKS Sep 1 at 2.12
Gbu, right off the summer harvest, exactly when corn troughs at 1.53),
so the model's aggregated `grain` profile must be the
production-weighted blend, never one crop's calendar; and **the
seasonal bulge (~368 Mt above the calendar trough) dwarfs the 77.3 Mt
carryover the M24 store holds**, which is arithmetic proof that
capacity=opening cannot admit a harvest — the M31 re-curation is not a
tweak, it is the point.

### (d) The LNG tank re-hunt — LANDED, and the caveat can close

The number M22 could not retrieve exists and is now parsed whole:
`lng_tank_capacity.json`, **202 terminal rows across 34 markets from
`giignl_2026`, world LNG tank capacity 98.6 million m³ liquid = 41.4 –
44.4 Mt at the sourced 420–450 kg/m³ band.** Parse coverage is a
number, not an impression: 3 candidate lines unparsed, all three
regas-only expansions with no tank volume (zero Mt dropped). Per
market: China 28.2 Mm³ (12.7 Mt at 0.45), Japan 20.0 (9.0), Korea 14.9
(6.7), India 3.8 (1.7), Spain 3.5 (1.6), UK 2.1 (0.9). The sentence
the phase has owed since M24: **all the LNG tankage on Earth holds
about 1.2 months of world LNG trade (428 Mt in 2025, same source), and
the US SPR alone (56.4 Mt of crude) exceeds it** — "almost nothing
bridges an LNG shock" is now sourced physics, not an unretrieved
number. Caveats carried on the table itself: volumes are GROSS tank
space (no working-volume fraction was retrieved); FSRUs are included,
tagged; France is mapped whole to europe_nw with its Mediterranean
terminal flagged; the density band, not a point, is what the tonnes
inherit. `test_the_dataset_holds_no_lng_and_says_why` fires by design
when M31 writes the store — this memo is the revisit it demands.

### (e) Crude — flat by measurement, not by omission

`crude_seasonality.json`: world liquid fuels consumption by month,
2024–2025 history from `eia_steo_m`, measured amplitude **±1.9%**
(max December, min January — the two adjacent months straddling the
mean tell you how small the signal is). Against a model whose shocks
move prices 160×, that is noise. Crude demand stays flat, and this
record — not silence — is the argument.

---

## M29 — the probe: the boundary rule on trial (2026-08-26)

The M23 method, same question, new world: hand-built 12-month LPs
against the installed scipy (1.18.1), no engine code touched, in
`tools/m29_probe.py`. The toy: one node, one commodity, annual demand
120 (10/month or profiled), harvest profile putting ALL production in
Sep–Nov, production 5/t, penalty 1000/t, carry 24/t-yr, and optionally
an unprofiled "import" channel at 8/t — the stand-in for the rest of
the world's lanes, without which a single-node toy prices its store
margins on ties.

### The rule trial — the table the mid-phase STOP brings to the human

| rule | FLAT world (production slack 2×) | HARVEST world |
|---|---|---|
| **floor everywhere** (today's engine) | honest: stock flat, bill = static + full-year carry (M23 re-confirmed) | **FAILS: 80 of 120 short** — months 1–8 starve while 80 Mt sits behind an untouchable floor. The silo cannot do its one job. |
| **cycle everywhere** (closing ≥ opening) | **FAILS: the end-dump** — drains 30→0 over three months, refills in Oct–Dec, bill 780 vs 1320: the plan pockets 540 of avoided carry in the undisturbed BASELINE | honest: the cycle emerges (80→0 by Aug, refilled by Nov, closing − opening = 0.000000), no month short |
| **per-store split** (`floor` default, `cycle` curated) | floor stores honest | cycle store cycles; strategic floor sits flat untouched; `authorize_drawdown` from month 3 unlocks exactly at month 3 and unmet 20 → 0 |

One measurement correction to the toy itself, worth keeping: with
production capacity exactly equal to demand the end-dump is
INFEASIBLE (a drained tonne can never be re-produced) and the flat
world looks spuriously honest under `cycle`. Slack is what makes the
pathology expressible; a toy without it proves nothing.

### The alignment trap has TWO directions, both now measured

A cycle store's opening must be the seasonal path's value AT the
calendar origin. Curate it LOW (a trough reading at a January origin:
open 10 where Jan–Aug needs 80) and the world goes **70 short** —
phantom shortage equal to the misalignment. Curate it HIGH (open 90
where the lean season needs 80) and the trapped surplus — the closing
bound forbids shedding it — makes marginal demand a RELIEF: the
annual price comes out **NEGATIVE, −0.5/t, confirmed by
perturb-and-resolve to 2.5e-10**. That is M25's
negative-price-when-forced-to-shed behaviour appearing in a
BASELINE. M31 rule: a `cycle` store's opening is curated at the
sourced level FOR the origin month, and both failure modes are what
the periodic-baseline invariant must catch.

### The annual price identity, re-derived (fourth appearance of the probe-first rule)

**price_annual = Σ_t (w_t/T) · [dual_t + Σ_k share_k · ub_dual_{t,k}]**
— the PROFILE-WEIGHTED mean of M17's monthly identity, reducing to
M23's plain mean when flat. Confirmed against perturb-and-resolve in
five determinate regimes (M23 reduction; cycle store with imports;
floor store with short months; profiled demand over month-varying
costs; tranched interior shortage): **worst gap 1.67e-8**. The PLAIN
mean is measurably WRONG under profiled demand (7.1083 vs the correct
7.3333 — a symmetric profile over a linear cost ramp can accidentally
hide this, which is why the demonstration uses a quadratic ramp).
Tranche bounds ride the month's demand pro-rata with NO mechanism
change, and the perturbation IS `scale_demand`'s — the referee and
the report still ask the same question, fourth time.

**The kinks are the old kinds wearing new clothes, and one is kept in
the probe on purpose**: production cap == demand puts December's
margin at a capacity vertex (claimed 668.50, measured 751.25 — the
base duals are a RANGE there); an opening exactly equal to the lean
need parks the store at exactly-empty-with-zero-shortage (the M3 kink
wearing a tank — first measured here at claimed −0.5 vs measured 664
before the toy gained imports). Zero occurrences expected on the real
surplus-production dataset, and `verify_prices` remains the referee.

### The forward spread, with and without boil-off

`|dual(t+1) − dual(t) − carry/T|` = **0.00e+00** across all 7 interior
months of the honest cycle; with 2%/yr boil-off,
`dual(t+1) = (dual(t) + carry/T)/retain` holds to **0.00e+00** across
9 interior months. Calendar-spread no-arbitrage survives profiles
untouched.

### Solve cost

Today's engine on the real T=12 dataset: **415–1242 ms** across probe
runs (the 3.0 s bar stands). Profiles change bounds and RHS only —
zero new columns or rows — so M30 is expected to re-measure this
unchanged.

**M29 STOPS HERE, per the Phase 6 kickoff: the boundary rule is the
human's decision, made off this table.** The probe's recommendation
matches the kickoff's decision 3: the per-store split — `boundary:
"floor" | "cycle"`, default `floor` (today's dataset bit-exact by
construction), `cycle` curated only where a sourced seasonal gradient
justifies it, `authorize_drawdown` rejected on `cycle` stores.
**The human chose the per-store split on 2026-08-26.**

---

## M31 — the data: the seasons enter the dataset (2026-08-27)

M28's staged tables became curation. Every choice below is argued here;
none is a constant in solver code. The reconciliation rule got used
once, for real, and the periodic baseline now holds: **no month short,
nothing saturating in any month, year-over-year store drift 0.00e+00.**

### The calendar origin is 2026-01, and a collision chose it

The first build used 2025-12 (every crude store is a December 2025
reading; NASS's Dec-1 stocks align). It was WRONG, for a reason nobody
listed in advance: **every shipped scenario's month ranges were
authored against period 1 = January** — `spr_2022`'s months 3–12
REPLAY March–December — so a December origin silently shifts every
frozen instrument's calendar by one month. January restores the
scenario semantics, dates the two LNG cycle stores' openings TO THE DAY
(JODI **December** closing stocks = the January 1 level), and drops the
profile rotation entirely. The one blur it buys: the US grain store's
opening interpolates between two sourced readings (below). India's
crude store keeps its M24 nine-months-off caveat.

### The profiles written, and the ones pointedly not

| node | commodity | shape | src |
|---|---|---|---|
| united_states | grain production | corn Sep 25/Oct 50/Nov 25 + wheat Jun–Sep, blended 90.7/9.3 | derived: usda_grain shares (the exact decomposition of the dataset's 448.4) x nass_fcdate10 windows; the 72/28 winter/spring wheat split is RECOLLECTION, flagged, worth ~1% of the year |
| japan, south_korea, china | LNG demand | JODI import shapes, 2023–25 (winter/summer 1.45 / 1.55 / 1.69) | jodi_gas |
| europe_nw, europe_med | LNG demand | EU27 LNG IMPORT shape (Apr-peak, ratio 1.29) | eurostat_nrg_ti_gasm |

**Europe takes the IMPORT shape, not the consumption shape, and the
measured antiphase is the argument.** EU gas consumption peaks January
at ratio 2.53; EU LNG imports peak April at 1.29, because reality's
underground gas storage absorbs all summer and serves all winter. This
model has no underground gas storage (M24: Europe holds only its
strategic crude layer), so demanding the consumption shape of the LNG
system would hand the missing storage's job to the strait system and
call the failure a finding. The import shape embeds reality's storage
cycle into demand at the border — the honest choice GIVEN the model's
boundary, stated on the profile itself.

**Flat, and why:** india LNG (measured ratio 1.07 — the honest flat
candidate); UK and Türkiye LNG (no monthly series pulled at M28 — gap,
not physics); ALL crude (measured amplitude ±1.9%, `eia_steo_m` —
flat-by-measurement); grain consumption everywhere (eaten year-round);
and **grain production outside the US** — the harvest calendars exist
(M28), but a production profile without working silo capacity behind
it starves the baseline by construction, and no non-US grain store has
a sourced peak (the kickoff's rule: no sourced peak, no cycle). Their
harvests are real; their silo data is not; both stay out together.

### The US grain store, re-curated — and the December that starved

`all_positions`, boundary `cycle`: capacity **383.542 Mt** = the
observed Dec-1 2025 peak (corn 13.3 Gbu × 25.4 kg/bu + wheat 1.68 ×
27.2155, `nass_grst_2025_26` + `usda_ah697`); opening **343.857 Mt** =
the January 1 level, interpolated LINEARLY between the two sourced
readings that bracket it (Dec 1 and Mar 1). Soybeans excluded — the
dataset's grain commodity is corn + wheat, and the proof is an
identity: its US production figure 448.4 IS the circular's 2024/25
corn 406.7 + wheat 41.7. Replaces M24's 77.3 Mt marketing-year
carryover, which was each crop's own-year TROUGH — the alignment trap.

**The first build opened the store at the Dec-1 peak and the horizon's
December starved beside a full silo — 27.0 Mt short across nine
nodes.** Cause, exactly the M29 wrap-around distortion: with opening =
capacity = the peak, the closing bound freezes the tank in the one
month that must draw it. The fix was better curation, not a band, and
the reconcile rule can point to this as its first live catch of the
phase.

### The LNG stores — the M24 caveat closes

Thirteen importer nodes, capacities = the GIIGNL per-terminal sums ×
**0.42 t/m³** (the BOTTOM of clng_physics' band, deliberately
conservative against the phase's own bridging claim and standing in
for the unretrieved working-volume fraction). Carrying cost
**$207.06/t-yr**, a four-link sourced chain: 1.00 EUR/MWh-month (the
Elengy ATTM7 REGULATED tariff — the strongest basis any carrying cost
in this dataset rests on) × 50.453 MMBtu/t (48.7 Bcf/Mt,
`doe_rglng_uprate`, × 1,036 Btu/cf, `eia_units`) × 12 × 1.1669 USD/EUR
(`ecb_fxref`, 2026-08-26). Cryogenic tankage costing ~9× crude tank
farms is physically right, and it is why the LP holds LNG only as a
seasonal buffer, never a warehouse. **Japan and South Korea open at
their sourced December 2025 JODI stock levels (5.31 / 4.90 Mt) and are
CYCLE stores** — their monthly stock series is the sourced seasonal
gradient the boundary rule requires. **Everyone else opens EMPTY as
floor-rule spare capacity** — no inventory reading was retrieved, and
M29 measured what an opening curated above a store's need does
(negative baseline prices). Boil-off stays ZERO and stated: the
0.03–0.05 %/day figure remains unretrieved recollection.

### The periodic baseline, measured

- **US grain**: 343.9 → trough 63.6 (end-Aug) → harvest peak 375.8
  (end-Nov, under the 383.5 cap) → closes exactly 343.9. Model
  quarter-points (Feb 259.1, May 141.2, Aug 63.6 vs observed 264.5,
  159.4, 96.6) — the M32 scorecard's raw material.
- **The grain forward curve is the theory of storage, emerging**:
  china's monthly grain price climbs 4.29 → 13.64 in steps of exactly
  1.57 = the silo's carry/12, while the silo cycles.
- **One lane REVERSES with the seasons**: canada__united_states grain
  runs north (US silo feeding Canada) Jan–Aug and south (Canadian
  harvest) Oct–Dec. No month carries both directions; the annualised
  lane list legitimately shows two. The both-ways solver test now
  checks per month, which is what "at once" meant all along.
- **China's empty tanks do December's work**: fill Jun–Oct to 9.58 Mt,
  drain through Nov–Dec to 0 — spare capacity bridging the seasonal
  peak with no authorisation involved (M26's headroom channel, now in
  the baseline).
- **Japan/Korea's tanks drain at the first opportunity and refill at
  the last** (Japan dumps its 5.31 into January, rebuilds Oct–Dec to
  its closing bound). That is M25's lesson IN THE BASELINE: this
  winter is not scarce enough to out-pay cryogenic carry, and a model
  with no risk holds stock only when arbitrage or a bound makes it.
  Reality holds through winter because reality fears the tail. Stated,
  not tuned away.
- **Bill**: 34,110.12, of which carrying 20,911.88 (61%) — and the
  carrying charge is NO LONGER CONSTANT across scenarios (a shock
  reshapes stock paths: 20,903.5 under Suez, 20,611.9 under the 2022
  squeeze). The M24 "cancels out of every delta" clause is dead;
  `Solution.carrying_charge` still separates the bill exactly.

### The backtests, re-measured on the seasonal world

- **2022 (M25's pins)**: every earned part HOLDS — 100.0% of the
  authorisation drawn, zero early SPR draw, no shortage, displacement
  one-for-one, Iraq hardest (−17.87). The guard now reads the
  AUTHORISED store, because the silo draws 95.0 Mt before March as its
  ordinary season.
- **2026 (M26's pins)**: the strait ceiling identity survives the
  seasons EXACTLY — 81.3273 Mt through contested Hormuz in all three
  storage worlds, spread 0.00e+00. The SPR's draw shape is unchanged
  to the second decimal (17.04/12.59/11.40/9.11). The release still
  erases exactly its own volume (7.1e-15). What changed tells the
  phase's story: the zero-storage twin of a SEASONAL world starves on
  the seasons themselves (gap 91.1 → 288.9 Mt), storage erases 90.0%
  of it — **and the LNG tanks bridge 57.1% of the LNG gap (23.60 →
  10.13 Mt)**, where the flat dataset's answer was "nothing bridges
  LNG" for want of this number. The in-window LNG collapse through the
  strait stays −100% — the Phase 4 overshoot mechanism is untouched.
- **2022 gas (M20's console case)**: japan's switchable tranche unmet
  12.8 → 8.55 Mt (its tanks bridge 4.2 of its own squeeze); total
  Asian LNG shortage **28.9 Mt, unchanged to the digit** — the
  rationing story survives, the composition improves.

### Housekeeping

`snapshots/current.json` re-frozen (diff captured; headline: +12.0%
bill = the seasons' carry and reroutes; 42 annual lanes moved, led by
canada→US grain +20.7). Both scorecards regenerated on the seasonal
world. Test amendments, each with its reasoning in its docstring: the
stationary-baseline five-pack now runs on the FLATTENED world (the
contained case) and the seasonal world got its own periodic invariant;
neutrality tests likewise flattened; the both-ways rule is per-month;
the LNG-caveat test guards the CLOSURE's honesty; the M27 stationarity
and layer-set tests assert the measured NON-stationarity; the price
strip carries per-month demand and its test uses the weighted mean;
data pins re-pinned with their flat-world values recorded.

---

## M32 — the backtest: does the model breathe on reality's calendar? (2026-08-27)

The first backtest in this project to score the BASELINE. Instrument:
`tools/m32_seasons.py`; stored product:
`snapshots/seasons_scorecard.json`; the earned parts pinned by
`test_the_seasons_backtest_direction_holds`, which also names what it
does not pin. Like-with-like throughout: the NASS readings are stocks
ON Dec 1 / Mar 1 / Jun 1 / Sep 1 = the closings of periods 11/2/5/8
under the 2026-01 origin, and the comparison happens at exactly those
four points.

### (a) The US grain cycle — the trough lands on the month

| reading | observed Mt | model Mt | error |
|---|---|---|---|
| Dec 1 2025 (p11 closing) | 383.5 | 375.8 | **−2.0%** |
| Mar 1 2026 (p2) | 264.5 | 259.1 | **−2.0%** * |
| Jun 1 2026 (p5) | 159.4 | 141.2 | −11.4% |
| Sep 1 2025 (p8) | 96.6 | 63.6 | −34.1% |

**Trough month: August — exactly the observed one — emerging from
harvest calendars and carrying costs alone, with nothing fitted to the
stocks series.** Amplitude ratio 1.088: the model draws ~9% deeper than
reality, and STRUCTURALLY so — its one sourced silo also bridges the
world's unprofiled harvests, which is also why the deep-summer point is
the weakest. (* the Mar-1 point is partially constrained: the opening
interpolates Dec-1/Mar-1, so agreement there is earned only against
the interpolation's linearity — flagged in the scorecard itself.)

### (b) Sensitivity — nothing flips

Grain carry ±20%, LNG carry ±20%, harvest amplitude ±20%: **zero
conclusion flips.** The trough month never leaves August; the
amplitude ratio moves proportionately (0.89–1.14) with no cliff; no
month goes short in any case; and japan's tanks dump by end-February
in every case — the divergence below is not a knife-edge.

### (c) The LNG winter — M25's residual, measured again and recorded

Japan holds 4.69/4.80/4.89 Mt through Jan–Mar 2026 (JODI, scorecard
side); the model holds ZERO — it dumps the opening into January and
rebuilds only against the closing bound in Oct–Dec. Korea likewise.
Mechanism, the M25 rule verbatim: waiting pays only when the
month-on-month price rise covers the carry, and cryogenic carry
(17.25/t-month) dwarfs every gradient this baseline produces. **A
riskless model holds stock for arbitrage or a bound, never for fear;
the gap between those rows is the measured price of assuming away the
tail.** Recorded as a finding; the direction test pins the mechanism's
footprint (empty by end-Feb at the sourced carry) so it cannot change
silently.

### (d) The window sweep — WHEN now matters, through two named mechanisms

The frozen Hormuz contested ops, four months long, landed at five
starting months (no authorisation — the shock alone):

| window | unmet Mt | crude | lng |
|---|---|---|---|
| months 1–4 | **82.7** | 68.8 | 13.9 |
| months 3–6 | 52.2 | 42.1 | 10.1 |
| months 5–8 | 37.9 | 27.8 | 10.1 |
| months 7–10 | 37.9 | 27.8 | 10.1 |
| months 9–12 | 37.9 | 27.8 | 10.1 |

**A 2.2× swing (44.8 Mt) from nothing but the landing month — before
M31, every window was the same window** (M24 measured the clock
neutral on every shipped scenario). Two mechanisms, separable in the
table: **warning time** — a window at the horizon's start leaves no
lead months for the M26 pre-build channel, and with ≥4 months of lead
the damage SATURATES (three windows identical to a tonne); and **the
winter overlap** — the no-lead window also sits on the LNG demand
peak (13.9 vs the constant 10.1). Perfect foresight makes "lead time"
mean *foreseen* lead time; a real surprise would land like months 1–4
everywhere, which is the M23 foresight caveat pointed at this table.

---

## M34 — the probe: the surprise stitch on trial (2026-08-27)

Hand-built LPs (`tools/m34_probe.py`), the M29 method pointed at the
Phase 7 mechanism BEFORE the engine is touched. The toy: a harvest
world whose silo covers only HALF the lean season, an import channel
standing in for the world's lanes, and a "strait closure" (imports
zeroed, calendar months 6–9) the world may learn about early or late.
The first toy design was a NULL — the silo covered the whole lean
season, the closure closed an idle lane, and foresight measured worth
exactly nothing; the redesigned toy is the record because the failure
mode (a shock the believed plan wasn't exposed to) is exactly what the
M36 backtest must not accidentally build.

**Every identity the kickoff promised, measured:**

- **a=1 ≡ perfect foresight: 0.00e+00**, stock paths identical — the
  containment reduction, exact.
- **A surprise that never comes changes nothing: 0.00e+00** across
  a ∈ {2,4,6,9} (time-consistency of the optimal plan; on this toy the
  ties did not even re-break — the engine invariant will still allow
  tie re-breaks at freight zero, the M18 rule).
- **The seam is exact**, and the cycle silo's year-end obligation
  bites at the ORIGINAL opening (closing 40.0000 = the year's opening,
  while the seam handed over a mid-season level) — the `closing_floor`
  design validated.
- **Both theorems hold across the whole announcement range**: surprise
  ≥ foresight everywhere, cost monotone in the announcement month. And
  the toy's value-of-warning curve is a STAIRCASE — unmet 0/0/0/0/20/30
  as warning shrinks from five months to none — saturating exactly
  where the import channel's spare monthly capacity says it must.
- **An authorisation re-bases across the seam correctly**: "from month
  7" announced at month 5 first dips below the pre-auth floor in
  calendar month 7, never earlier.
- **Stage-2 (post-announcement) prices ARE the duals** in determinate
  regimes: worst gap 3.0e-08 (interior shortage) and 7.7e-10 (interior
  harvest). The gaps elsewhere are the OLD kink kinds surviving the
  stitch unchanged — a draining cycle store grazing exactly-empty
  (gap = one carry step, M29's kind 2) and the staircase CORNER where
  pre-build capacity is exactly exhausted (dual 12 vs measured 996 —
  the M3 kink wearing the stitch, kept as a labelled exhibit). Nothing
  NEW breaks; `verify_prices`-style perturbation remains the referee
  at vertices.
- **A committed month's price answers the BELIEVED question**, and the
  realized marginal cost differs by a measured SEAM TERM (+2 to +4 on
  the toy — carry-scale: the bumped month's draw moves the seam stock
  the tail inherits). The M35 design decision, made on this
  measurement: stage-1 months are REPORTED as believed-plan duals with
  a `pre_announcement` marker — labelled, not "corrected", because the
  correction is exactly as vertex-unstable as the exhibit above.
- **The engine representation identity is exact arithmetic**: a
  T'-period tail world with every annual rate scaled by T'/T
  reproduces the full LP's monthly quantities to 0.0e+00 — the M35
  constructor's whole job, stated as one line.

---

## M36 — the foresight backtest: what knowing was worth (2026-08-27)

Instrument `tools/m36_foresight.py`; stored product
`snapshots/foresight_scorecard.json`; earned parts pinned by
`test_the_foresight_backtest_direction_holds`. Like-with-like, new
axis: a surprise figure may only be compared against its SAME-WINDOW
foresight twin — never across windows, never against the permanent
shock.

### (a) The 2026 strait, told when

| announced | unmet Mt | no-release | pre-build before the window |
|---|---|---|---|
| month 1 (full warning) | 28.76 | 52.23 | **39.22** |
| month 2 | 52.58 | 76.04 | 15.41 |
| month 3 (at onset) | 67.98 | 91.45 | 0.00 |

**THE VALUE OF FORESIGHT IS THE PRE-BUILD, TONNE FOR TONNE**: losing
all warning costs 39.2191 Mt of unmet demand, and full warning
pre-built 39.2191 Mt — residual 0.0. M26's
each-channel-erases-exactly-its-own-volume identity, reappearing on
the information axis: under a binding ceiling every pre-built tonne is
a served tonne, so the warning is worth exactly what you build with
it. **The release channel survives surprise fully** — the
authorisation arrives with the news and erases exactly its own volume
(23.4652) at every announcement month, residual 0.0. The knowledge
term is the same with or without the release (39.22 both ways —
the two channels stay independent under the information axis too).

**The M32 separation delivered**: M32's window sweep moved season and
lead together; holding this window (3–6) fixed and moving only the
knowledge, the shock-alone pair is foreseen 52.23 vs surprise 91.45 —
a pure knowledge term of 39.22 Mt, season removed.

### (b) The 2022 release, under its sourced announcement calendar

Reality announced on March 1 (`doe_spr_history`), the month the
scenario's physical ops begin — so `announced = 3` is the historically
honest run, and the surprise run is the more faithful backtest.
Result: **2022 is KNOWLEDGE-INSENSITIVE — foresight and the sourced
surprise agree to the digit** (cost delta 0.0; 24.5566 Mt drawn, 100.0%
of the authorisation, peak month 3, both runs). The expectation stated
in advance (the early-dump stands, being carry-driven) held — and more:
the whole answer never depended on when the world knew, because a
no-scarcity event gives the early months nothing worth doing. M25's
reading, confirmed from a new axis.

### (c) Sensitivity — robust to the point of rigidity

SPR carry ±20% and window length ±1 month all return the value of
foresight IDENTICAL to the fourth decimal (39.2191). Not a bug, a
finding: the number is pinned by what the two warning months can
physically pre-build (their logistics slack against the coming
ceiling), and by nothing else the sensitivity moved. Zero sign flips.

**Recorded, not pinned**: the December spillover (months short include
12 in every 2026 run — the tail honouring the silo's year-end closing
bound; a property of the seasonal dataset the surprise inherits, not
of the stitch), and the cost-side value of foresight (23,030 —
freight- and penalty-mixed, data-sensitive by nature).

---

## M38 — the probe: the branch on trial (2026-08-27)

Hand-built one-branch-point stochastic LPs (`tools/m38_probe.py`), on
the SAME toy the M34 probe used — imported, not copied — so every
cross-check against the surprise stitch is apples to apples. The
shared block feeds S recourse blocks through the silo, whose seam
level is now a VARIABLE (the whole difference from Phase 7's stitch,
where it was a solved constant).

**Every identity the kickoff promised, measured:**

- **The S=1 collapses are exact**: a single certain future — null or
  shocked — reproduces the plain LP at 0.00e+00 in cost and stock
  path.
- **PRECAUTIONARY STORAGE EMERGES, and the threshold is arithmetic.**
  The last marginal tonne's indifference point (one month's certain
  carry against p × avoided loss) predicts p* ≈ 0.00202; measured, the
  hedge holdings are a STAIRCASE — 0 tonnes at p ≤ 0.002, 10 at
  0.005, the full 30 at 0.01 and beyond — staggered exactly as the
  tonnes' differing carry vintages demand. In this toy, a one-percent
  fear buys full insurance.
- **The conditional price identity is exact in both determinate
  regimes** (the M29/M34 vertex discipline): at fully-cut event
  months, (balance dual + shortage-bound dual)/p == PENALTY at
  0.00e+00 — the M3.5 two-dual identity wearing a probability — and
  at strictly-interior shortage under a partial (40%) throttle,
  dual/p == PENALTY at 0.00e+00. Shared months' duals are
  unconditional and ascend by the carry (the pre-build ladder).
- **The hedge's echo, worth its own line**: the NULL branch's first
  month prices NEGATIVE (−1.00 conditional) — insurance gluts the
  quiet state, M29's surplus-relief mechanism appearing as the price
  of fear in the future where nothing happens. Real economics
  (hedged inventories depress calm-state prices), emerging unasked.
- **Knowing beats hedging beats not hedging**, at every probability
  tried: Σ p_s × foresight_s ≤ E[hedged] ≤ E[fearless], both
  feasibility theorems, both to hold on every scenario anyone writes.
- **The insurance table** at p=0.05: a premium of 160 in the quiet
  years buys 29,600 of avoided loss in the loud one — break-even
  p ≈ 0.0054, consistent with the staircase, and the
  fearless-surprised cell IS the M34 stitch by construction (the
  engine-level cross-check is M40's).
- **The year-end cycle bound bites in EVERY branch** (closings 40.0
  and 40.0 against the year's opening 40.0).
- **Sizing**: the branched LP is ×1.17 of today's columns for a
  winter event (S=2, branch month 11), ×1.58 at mid-year, ×1.83 at
  month 3, ×1.33 for S=3 at month 11. Real milliseconds are M39's to
  measure.

---

## M40 — the fear backtest: the price of the winter tanks (2026-08-27)

The extraction the Phase 8 kickoff promised — find the disruption
probability at which the HEDGED model holds Japan's observed winter
stock — run against the frozen `hormuz_2026_timed` scenario (contested
ops months 3–6, WITH its authorised release: the feared future includes
the known policy response), revealed at month 3, target 4.803 Mt (the
JODI end-February holding, scorecard side). Built by
`tools/m40_fear.py`; results in `snapshots/fear_scorecard.json`. No new
data consulted; every observed figure was sourced at M28/M31.

### (a) The extraction AS ASKED fails identifiably — and the failure is the finding

The curve p → japan's own end-February holding is **flat at zero
through p = 0.2** (a diagnostic probe at p = 0.9 found 0.76 Mt — a
sixth of observed, at nine-in-ten odds of catastrophe). The diagnosis
is measured, not guessed: even FULL FORESIGHT of the event drains
japan's tanks by February (path 1.10 → 0.00), eats japan's 3.051 Mt of
LNG unmet, and parks the pre-build in OTHER nations' spare tanks
(china 9.42, india 1.61, europe_med 0.95, brazil 0.56 at the seam). A
cost-minimising WORLD planner insures collectively at whichever tank is
cheapest to fill and serve from; reality's stocks are national — each
country buys its own insurance, a constraint this model's single
planner does not have. **No p can close what p = 1 leaves open.**
Owned by the central-planner design; recorded, never tuned.

> **WITHDRAWN AT M61 — the sentence in italics below, not the
> measurement above it.** *"A cost-minimising WORLD planner insures
> collectively at whichever tank is cheapest to fill and serve from"* is
> retired: M60 measured the pin penalty and the planner is
> INDIFFERENT — forcing japan to hold the observed 4.803 Mt costs
> EXACTLY 0.0e+00, four nations price the same pin at zero, and the
> world's seam total is 12.537 Mt whichever tanks hold it. The location
> is M3.5's squared-index tie-break's. Everything else in this section
> stands, including "no p can close what p = 1 leaves open". See M61
> below, and `shock.verify_locations`.

### (b) Re-targeted on the quantity the planner actually chooses, the fear prices the tanks

The world's total LNG in store at the seam (end-February, every node)
slopes: 0.000 fearless → 0.298 (p=0.05) → 4.441 (p=0.10) → 12.537
(p=0.20, the plateau). Against the same 4.803 target — conceding the
location, keeping the sourced quantity — the bisection lands a TIGHT
interval:

    implied fear  p ∈ [0.10322, 0.10332]   (midpoint 0.1033)

**A ~10% chance of a four-month Hormuz closure prices the world's LNG
tanks at Japan's observed level.** Target robustness: halve the target
→ 0.097, double it → 0.131; the answer is "about one in ten" across a
4× target range, so the location concession is not doing the work.

**The first-order arithmetic explains the number.** A seam tonne is
two months of cryogenic rent (207.06/6 = 34.51) against p × the
switchable LNG tranche's value (303.01, `iea_fuelswitch`-derived at
M18): p* = 34.51/303.01 = **0.114**, against the measured 0.1033 — the
same object within the freight wedge (the stored tonne also moves
purchases across months). The implied fear IS the carry-to-value ratio
of the marginal buyer it protects.

### (c) The decomposition: the fear threshold is per-commodity, ordered by carry

Across the full curve the event branch's unmet falls 67.983 → 28.764:
**the unmet erased is 39.219 Mt — M36's value-of-foresight figure to
the digit** — and it equals the all-commodity seam gain tonne for
tonne (M26's each-tonne-erases-its-own identity, now on the fear
axis). Its split is the finding: LNG tanks account for 12.537, and the
remaining 26.68 is the cheap-carry crude channel — **M26's
SPR-headroom pre-build figure, reappearing as the fear channel that
prices in at p ≈ 0.005**, long before a single LNG tonne is stored
(unmet falls 67.98 → 42.42 with the LNG seam still at zero). Crude's
rent is 21.99/t-yr against LNG's 207.06: the cheap tank hedges at a
two-hundredth of the fear the cold one needs.

### (d) The divergence re-scored, and what stands

At the implied p the world holds 4.441 Mt at the seam — the QUANTITY
of fear-priced stock is reproduced — but japan's own tanks hold 0.0
against the observed 4.803: the M32 divergence stands for japan and
moves to the world's ledger. The fear sits in southeast_asia (1.35),
india (1.24), europe_nw (1.05), united_kingdom (0.68), mexico (0.13).
And the NULL branch dumps the moment the branch resolves quiet
(japan's post-reveal path 0, 0, 0, 0): a one-shot model retires its
fear for the year; reality rolls it forward month after month. The
observed MARCH level needs next month's fear — rolling-horizon
territory, out of scope, stated.

### (e) The insurance table at the implied p

    hedged, no event      34,437.83     premium     327.71
    hedged, event         54,430.54     avoided  21,048.06
    fearless, no event    34,110.12     break-even p 0.01533
    fearless, event       75,478.60     (= solve_surprise to the digit
                                         — the Phase 7 cross-check)

At p = 0.1033 the hedge is deep in the money: expected net saving
≈ 1,880/yr. Break-even ≤ implied p is a THEOREM here (the fearless
plan is feasible for the hedged programme, so E[hedge] ≤ E[fearless]),
and the gap between 0.015 and 0.103 is the crude channel again — the
bundle breaks even long before its dearest component does.

### (f) Sensitivity — the implied p pays the rent and ignores the duration

LNG carry ±20% moves the implied p to **0.127 / 0.079** — near
one-for-one with the rent (predicted 0.137/0.091 first-order), as the
carry-to-value reading demands. Event window ±1 month moves it **not
at all** (identical interval to the digit): the seam decision prices
the event's ONSET, and the pre-build saturates on two months'
logistics slack before duration matters — M36's bound, wearing
probability.

**The honesty clause, stated on every output**: the contemplated event
is ONE feared future among many consistent with the same stocks. The
implied p is model-conditional and event-conditional — the same
epistemic object as an implied volatility — and is NOT a hazard-rate
claim about the Strait of Hormuz. It is never written into the dataset
as fact.

---

## M46 — the probe: the roll on trial (2026-08-30)

Hand-built ROLLING LPs (`tools/m46_probe.py`) on the SAME toy M34 and
M38 used — imported, not copied — so every cross-check against the
stitch and the one-shot hedge is apples to apples. At each month the
world solves one two-future hedge over the remaining horizon ("the
4-month closure begins NEXT month at hazard h / it stays quiet"),
EXECUTES that month, and rolls forward, where it fears again. Nothing
carries the fear between rolls but the calendar; the renewal IS the
roll.

**THE ONE-PERIOD-HEAD QUESTION, settled, and the answer is bigger than
the question.** Rolling wants to commit one month and branch at the
next, which is exactly the case M39 fenced off with `branch_month >= 3`.
Both candidate formulations were built by hand and measured: A1 (a
one-month head whose closing stock IS the seam variable) is well posed,
its seam carries stock (+40.0 of lift over the fearless path), and it
is the only formulation that can fear the month it is about to enter;
A2 (a two-month head, fear from t+2) works but is structurally
half-blind — it fears 10 months where A1 fears 11, and it cannot dread
what happens next. **A1 chosen; no ambiguity, so no stop.**

Asked of the SHIPPED engine, the same question returned a finding
nobody had written down: **the M23 no-store-columns rule is about
standalone WORLDS, and it bites at BOTH ends of a block programme.**
Measured — `_head_world` at T=1 emits 0 store columns and at T=2 emits
66; `_remaining_world` at T=1 emits 0 and at T=2 emits 66. A tonne
carried to nowhere cannot change a one-period WORLD's answer, which is
why the rule is right there; a one-period BLOCK of a larger programme
is a different object, because the seam feeds it and the year-end bound
can bind on it. M39 met this at the head and fenced it; **rolling meets
it again at the TAIL**, and the consequence is not a wrong answer but
an INFEASIBLE one: with no store column in a single-period branch, the
seam pours the head's entire closing stock into that month's balance as
a forced injection with nowhere to go. Measured on the real dataset —
rolls 10, 11 and 12 (T' = 3, 2, 1) cannot be built through the shipped
`solve_hedged` at all. **M47's builder must emit store columns for any
block of a joint programme whatever its own period count — one rule,
both ends.** The hand LPs do exactly that, which is why A1 is well
posed here.

**OPEN BUG FOUND IN SHIPPED M39 CODE, not fixed here.**
`engine/shock.py:2108` raises `SolverError` on a failed hedge LP, but
that name is not bound in `shock.py` (it lives in `solver`), so the
error path itself raises `NameError` and the real HiGHS message is
lost. Found because the tail rolls above genuinely fail. One token
(`solver.SolverError`); flagged loudly rather than quietly patched
during a probe milestone, per the standing rule, and M47 fixes it with
disclosure.

**The reductions, both exact:**

- **h=0, quiet == perfect foresight at 0.00e+00** in cost and in the
  whole stock path — time-consistency composed twelve times.
- **h=0 with a truth learned at month a == the M34 stitch at
  0.00e+00**, for every a in 2..6. A fearless roll IS the surprise,
  parameter for parameter.

**THE PER-ROLL INDIFFERENCE POINT, bisected rather than read off a
grid.** A marginal pre-built tonne pays ONE month's certain carry and
earns h x the avoided loss, predicting h* ~ 0.002020. Bisected to 40
iterations, the first step of the holding staircase lands in
**[0.002016, 0.002016] — 0.202% from the arithmetic.** (M38 read its
one-shot threshold off a grid; this one is bracketed, and the sharpness
is what makes it a signature rather than an impression.)

**THE HOLD PERSISTS — the phase's own fingerprint, with its comparison
rule stated on its face.** Two rules had to be fixed in advance, because
both could have been gamed. (1) MATCHED PER-MONTH FEAR: one-shot p =
rolling h, with the cumulative onset probability quoted beside it (the
one-shot dreads one month, the roll dreads every month, and that IS the
difference under test). (2) THE WINDOW: the months after the one-shot
branch resolves and BEFORE the harvest, because the year-end cycle
bound refills every silo in months 9-12 whatever anyone fears.

| one-shot branch | p = h | one-shot mean stock | rolled mean stock | ratio |
|---|---|---|---|---|
| month 3 | 0.005 | 1.667 | 15.000 | **9.00x** |
| month 3 | 0.02 | 10.000 | 23.333 | **2.33x** |
| month 6 | 0.005 | 0.000 | 10.000 | inf |
| month 6 | 0.02 | 10.000 | 10.000 | **1.00x** |

Read it at branch month 3, where the window is the lean season: the
one-shot fear is SPENT once its month resolves quiet and the silo
drains, while the rolled fear renews and the silo stays up. **At branch
month 6 the window runs into the harvest and the signature is MASKED
(1.00x) — the same toy, measured two ways, and the second way is the
one that would have lied.** Recorded because M48 must choose its window
the same way.

**The quiet-year bill rises with h and is MEASURED, not pinned**
(1020.0 at h <= 0.002, 1180.0 at 0.005, 1340.0 at h >= 0.01, flat
thereafter — monotone across the grid). It is expected monotone but is
NOT a theorem: each roll optimises a different objective and the
realized cost is not that objective. A fall would be a STOP-and-report
finding.

**WHAT A COMMITTED MONTH'S DUAL ANSWERS, measured with BOTH one-sided
derivatives** — because a gap against the right derivative alone cannot
tell a KINK from a MISREAD, and this section's first cut called a
systematic offset a "draw-now/import-now tie" before the two-sided
measurement refuted it.

- **THE HEAD DUAL IS THE LEFT DERIVATIVE, always: 7.53e-10 over all 24
  rolls** (two h values x twelve months). That is the identity M47
  relies on.
- **The kinks are ONE-SIDED, not ties: 12 of 24 rolls.** The right
  derivative is what the next physical tonne costs; the left is the
  store's own shadow value; the solver reports the left end.
- **The CARRY LADDER holds at 0.00e+00**: along a strictly interior
  drain, consecutive duals differ by exactly the carry — M23's
  forward-spread identity, alive inside a roll.
- **AND WHERE IT DOES NOT HOLD IS THE POINT.** Leaving a plateau the
  fear held flat, the store was at a BOUND, so the identity does not
  apply and its residual is the FEAR TERM itself: **-13.000 at month
  5** in the h=0.02 toy. This is M48's fear-premium instrument,
  previewed — the carry identity's VIOLATION measures what dread is
  worth per tonne. Kink widths are regime-dependent and are REPORTED,
  not formula'd: two successive cuts of this section each claimed a
  width law and each was refused by its own assertion.
- Across the WHOLE rolled year the realized derivative differs from the
  committing roll's dual (terms of +2.0 fearless, up to +15.0 under
  fear). That is a different question and not an error: a demand bump
  is a fact about the KNOWN calendar, so every EARLIER roll re-plans
  around it too. M47 marks a committed month's price as its roll's own
  belief — the M35 `pre_announcement` precedent.

**WHAT THE FEAR HAD ALREADY BOUGHT when the truth arrived** (the
closure learned at its onset, month 6): at h <= 0.002 the world is
fearless enough to be caught empty — cost 30,780.0, unmet 30.000 — and
at h >= 0.01 it enters month 6 holding exactly 30.0 and the event costs
it **nothing at all**: cost 1340.0, unmet 0.000, identical to its own
quiet year. Not a coincidence but a consequence: the pre-build is drawn
in months 6-8 exactly as it would have been drawn anyway, and the
harvest covers month 9. Above the threshold, this toy's insurance is
COMPLETE. The fear also cannot see the truth — pre-announcement stock
paths are identical to 0.00e+00.

**SIZING, at real dimensions, through the shipped engine.** One
ordinary solve of the real world is 1,120 ms. Formulation A2 is exactly
`solve_hedged(remaining_world, branches, 3)`, so it is measurable
today: rolls 1-9 cost 3,250 / 2,684 / 2,071 / 2,060 / 1,483 / 1,273 /
939 / 713 / 460 ms — **14.9 s for the nine measurable rolls**, with the
three blocked tail rolls being the smallest LPs, so **a rolled year is
~15-16 s** and A1's blocks are strictly smaller still. That puts a
12-step bisection at **~3.0 minutes** (the M48 budget, sized from
measurement, not guessed) and a rolled year INSIDE the ~30 s POST
budget the kickoff set for the M49 console decision.

> **CORRECTION, measured at M47 once `solve_rolling` existed: the two
> sentences above are WRONG, and the direction of the error matters.**
> A1's blocks are NOT strictly smaller than A2's — they are LARGER.
> Count the month-blocks per roll: A1 (one-month head, branch at t+1)
> is `1 + 2(T'-1)`; A2 (two-month head, branch at t+2) is
> `2 + 2(T'-2) = 2(T'-1)`. A1 carries one month MORE per roll, because
> shortening the head by a month lengthens BOTH tails by a month. The
> A2 proxy also skipped the three tail rolls it could not build.
> Measured end to end on the real dataset, A1's rolled year is
> **28.6 s** (5,816 / 4,627 / 4,411 / 3,482 / 2,796 / 2,122 / 1,828 /
> 1,384 / 1,074 / 632 / 362 / 93 ms), not 15–16 s, and a 12-step
> bisection is **~5.7 minutes**, not ~3.0. The M49 conclusion survives
> — 28.6 s is still inside the stated ~30 s POST budget — but it
> survives with almost nothing to spare, which is a different fact
> about the console decision than the one the probe reported.

---

## M48 — the rolling backtest: the implied HAZARD (2026-08-30)

`tools/m48_rolling.py`, `snapshots/rolling_scorecard.json`. M40 asked
what ONE-SHOT fear prices the world's LNG tanks and answered p ~ 0.103,
then recorded the gap that answer leaves open: a one-shot fear is spent
the moment its branch resolves, and the null branch dumps its stock
([0,0,0,0]) where reality holds 4.7-4.9 Mt through January-March. "The
observed MARCH level needs next month's fear." This is that extraction.

**THE TARGET, with M40's concession carried on its face.** The observed
series is JAPAN's (JODI); no sourced world-total series exists. M40
measured that a cost-minimising WORLD planner insures COLLECTIVELY at
whichever tank is cheapest, so japan's own tanks stay empty at any
fear — a failure owned by the central-planner design and NOT retried
here. The target is the world's total LNG in store scored against the
japan-observed quantity: the LOCATION conceded, the QUANTITY kept.
Target 4.797 Mt (the Jan-Mar mean). National stockpiles stay deferred.

> **WITHDRAWN AT M61**: the inherited "insures COLLECTIVELY at
> whichever tank is cheapest" is retired (M60 measured the location as
> a TIE). **This section's hazard is unaffected, and now for a better
> reason than luck**: conceding the LOCATION concedes nothing
> measurable, because the world's seam total is identical whichever
> tanks hold it. See M61 below.

**THE IMPLIED HAZARD IS 5.93% A MONTH** — interval [0.059297,
0.059336], and it is an interval because the curve is a CLIFF:

| hazard | winter mean (Mt) | quiet-year bill |
|---|---|---|
| 0.0000 | 0.000 | 34,110.1 |
| 0.0200 | 0.000 | 35,152.4 |
| 0.0500 | 2.812 | 35,369.2 |
| 0.0600 | 6.349 | 36,377.3 |
| 0.0700 | 11.489 | 37,563.8 |
| 0.0800 | 11.985 | 37,989.2 |
| 0.1000 | 11.985 | 38,212.9 |
| 0.2000 | 11.985 | 38,215.1 |

The plateau at 11.985 is the logistics-feasible maximum — M40's
plateau, on the rolling axis. The bisection's own steps show the
staircase: 4.698 / 4.764 / 4.764 / 5.378 across a sliver of hazard, so
the number is reported as a bracket and never as a point. **The
quiet-year bill is monotone in the hazard across the whole grid —
MEASURED, never pinned**, because no feasibility argument delivers it
(each roll optimises a different objective and the realized cost is not
that objective); a fall would be a STOP-and-report finding.

**THE ARITHMETIC EXPLAINS IT FIRST-ORDER, and the comparison is to the
IMPLIED HAZARD, not to the threshold.** One month's cryo rent over the
switchable tranche value is (207.06/12)/303.01 = **0.05695**, against a
measured 0.05932 — **ratio 1.042, 4.2% high**. That is the rolling twin
of M40's two-month 34.51/303.01 = 0.114 against its measured 0.103, and
it is a closer fit. The **HOLDING THRESHOLD** — where the FIRST tonne
is held rather than where the holding matches the observed level — is a
different and lower number, bisected to **[0.02866, 0.02871]**, about
half the level-matching hazard. Two questions, two numbers; the
arithmetic answers the second.

**THE DIVERGENCE IS CLOSED, ON LEVEL AND ON SHAPE.**

| month | observed (JODI) | rolled at 5.93% | fearless baseline |
|---|---|---|---|
| Jan | 4.694 | 5.550 | 0.000 |
| Feb | 4.803 | 4.165 | 0.000 |
| Mar | 4.894 | 4.576 | 0.000 |

The fearless baseline holds NOTHING in any reading month; the rolling
world holds through ALL THREE. That is the shape M40's one-shot fear
could not produce at any probability, and it is the reason the phase
exists. Nothing was fitted to the stocks series except the one scalar
being extracted.

**WHAT THE DREAD COST, AND WHAT IT BOUGHT.** The quiet-year premium is
**1,532.6 (+4.49%)**, and its SHAPE is evidence rather than decoration:
month by month it runs 260 / 223 / 263 / 167 / 157 / 121 / 83 / 60 / 75
/ 75 / 76 / **-27** — front-loaded on the winter it is insuring against
and NEGATIVE in the final month, where the year-end unwind returns
stock the fear no longer needs. When the truth actually arrives (the
same event, learned at its onset month 3):

| | cost | unmet |
|---|---|---|
| fearless (IS `solve_surprise`) | 75,478.6 | 67.983 Mt |
| rolled at the implied hazard | 54,550.0 | 37.136 Mt |

**The dread bought 30.847 Mt of demand served** that would otherwise
have gone unmet. The fearless cell reproduces M36/M37's at-onset
surprise figure of 75,478.6 and M35's 68.0 Mt TO THE DIGIT — the Phase
7 cross-check riding along for free, and independent confirmation that
the roll's hazard-0 delegation is what it claims to be.

**THE FEAR IS IN THE PRICES, and the instrument is M23's own
identity.** Along a strictly interior drain the carry identity says
consecutive duals differ by exactly the carry; where fear holds a store
FLAT the store is at a bound, the identity does not apply, and its
residual is the fear term. Measured: the fearless baseline has **48
fewer** fear-held plateau store-months than the rolled world (0 against
48) and a worst interior-drain residual of **0.00e+00**. On the
plateaus the residual runs -23.642 to -15.472/t, which read as a
forward curve — residual plus carry IS the month-on-month price step —
means **p(t+1) - p(t) has median +0.001/t, with 34 of 40 within 1.0/t
of FLAT.** So: **a store held by fear earns NOTHING in the forward
curve. It pays the full 17.255/t-month cryo rent and the price does not
rise to repay it, so the whole carry IS the insurance** — the
convenience yield, measured off duals the solve already computed rather
than asserted. The plateaus sit in europe_nw, india, mexico,
north_africa, southeast_asia and turkey — NOT japan, exactly as M40's
collective-planner finding predicts and exactly the strips M41 named.

**SENSITIVITY: THE RENT MOVES IT, THE EVENT DOES NOT.**

| variant | implied hazard | vs base |
|---|---|---|
| LNG carry +20% | 0.07246 | x1.221 |
| LNG carry -20% | 0.04805 | x0.810 |
| event throttle +20% | 0.05933 | unchanged |
| event throttle -20% | 0.05933 | unchanged |
| window +1 month | 0.05933 | unchanged |
| window -1 month | 0.05933 | unchanged |

The implied hazard moves **near one-for-one with the rent on the tank**
— which is what the arithmetic h* = rent/value demands, being linear in
rent — and NOT AT ALL with how deep or how long the feared event is.
That is M40's finding (carry near one-for-one, window not at all)
reproduced on the rolling axis and extended to severity: **the fear
prices the ONSET and the rent, not the disaster.** Resolution note, so
"unchanged" is not overread: each variant is bracketed on four band
points around the base answer and bisected four times, so identical
means "lands in the same bracket", not "equal to machine precision".

**WHAT ROLLING DOES NOT FIX, stated.** The implied hazard is model- and
event-conditional — an implied volatility, NOT a hazard rate about the
Strait of Hormuz — and is never written into the dataset as fact.
Inside any single roll the quiet branch still believes quiet FOREVER;
the renewal comes from the roll, not from the LP. One feared event per
question: rolling PAST the event, and dreading two things at once,
remain out of scope. Fear beyond the horizon is invisible, the feared
window being truncated at month 12. And the planner is still a WORLD
planner — M40's owned failure — so the fear is held wherever tanks are
cheapest rather than nationally.

Runtime: 1,785 s for the whole instrument (48 rolled years in the
sensitivity sweep alone).

---

## M50 findings memo — Phase 11 sourcing pass: the obligations (2026-08-30)

The hunt list: the IEA 90-day rule's exact definition, the EU
instruments, the statutory reserves of japan / south_korea / china /
india, and the tank capacities that make an obligation enforceable.
Staged in `data/m50_staging/obligations.json`, wired into nothing;
`tools/m50_screen.py` is the feasibility screen. Sources named below
were RETRIEVED this session; iea.org and meti.go.jp refused every
automated fetch (403 — the M11 genre) and the failed hunts are recorded
in the staging file so they are not repeated.

**THE HAUL, in one table:**

| node · commodity | obligation | kind | verdict |
|---|---|---|---|
| japan · crude | 90 days of imports (govt target) | statutory (`meti_aperc_2025`) | **FEASIBLE** (28.60 vs 35.88 Mt) |
| south_korea · LNG | 9 days of demand (KOGAS) | statutory (`argus_kogas_2021`) | **FEASIBLE** (1.13 vs 6.27 Mt) |
| south_korea · crude | 40 days of sales (refiners) | statutory (`search_korea_oil`) | **FEASIBLE, barely** (10.56 vs 10.78 Mt), subject caveat |
| europe_nw/med, UK · crude | max(90d NI, 61d cons) (2009/119 Art. 3(1), verbatim) | statutory (`eurlex_2009_119`) | **INFEASIBLE at current curation** (5.6x / 5.9x / 2.4x) — CURATORIAL |
| japan · LNG | — | **sourced ABSENCE** (`meti_aperc_2025`) | no tank-level mandate exists |
| europe · LNG | — | **subject MISMATCH** (`eurlex_2022_1032`, verbatim) | the 90%-by-Nov rule governs UNDERGROUND storage; LNG terminals excluded |
| china · crude | — | sourced absence (`p54_china_spr`) | not IEA-bound; no published data |
| india · crude | — | sourced absence; **capacity LANDED**: ISPRL 5.33 MMT | closes an M24 curation gap |

**THE HEADLINE FINDING, and it fires the circularity guard exactly as
the spec designed it: JAPAN HAS NO STATUTORY TANK-LEVEL LNG
OBLIGATION.** METI's own deck (retrieved whole, read via pypdf) says in
as many words that LNG "is difficult to stockpile in a tank for a long
time like oil", and what Japan built instead — the Strategic Buffer LNG
under the Economic Security Promotion Act, JERA approved 2023-11-24 —
is a PROCUREMENT commitment: about one 70,000-tonne cargo per month
over December–February, ~0.07 Mt per cargo, with a mid-term ambition of
~0.84 Mt/yr. That is two orders of magnitude below the observed 4.7–4.9
Mt the M54 retrial was to target. **The observed japanese winter tank
level is commercial and utility working stock plus prudence — NOT
law.** The retrial as designed (does a MANDATE hold japan's observed
LNG?) cannot run non-circularly, because there is no mandate to source;
relabelling the observed level as one is precisely what the guard
forbids. Per the stop clause, THE PHASE STOPS HERE for the human.

**What the hunt DID land is better than nothing by a wide margin —
three genuinely statutory, subject-matched, feasible obligations:**

1. **Japan crude, 90 days of imports** — the Oil Stockpiling Act (1975),
   FY2024–FY2028 target quoted verbatim from METI: government stocks
   "about a 90-day equivalent to import volume, including one-half of
   joint storage"; private stocks "70-day equivalent to domestic
   demand"; observed end-Jan 2025: government 120 days (~260 Mbbl),
   private 76, joint 7, total 204 days, "days calculated by IEA
   methodology". Japan produces ~no crude, so imports == net imports
   and the model's basis fits. 28.60 Mt needed against 35.88 modelled.
2. **Korea gas, 9 days of demand** — KOGAS's mandatory inventory,
   raised from 7 in Oct 2021, heel excluded (Argus). SUBJECT-MATCHED:
   the mandate is on KOGAS's own tank inventories, the same asset the
   model's `terminal_tanks` store is. 1.13 Mt against 6.27. **This is
   the only sourced, feasible, subject-matched GAS mandate on earth
   that this model can carry — and korea is one of the two nodes whose
   cycle stores drain first-chance in the baseline.**
3. **Korea crude, 40 days of sales** — the refiners' mandate (PAPSA
   2017 frame), 10.56 against 10.78 Mt — feasible by 2%. Subject
   caveat: the mandate is on REFINERS' stocks and the model's single
   korea store is the KNOC strategic layer; carrying it conflates two
   layers the way M24's Europe caveat does. **And a detail that lands
   directly on this project's backtest year: the mandate was CUT to 20
   days effective 2026-05-29 as part of the IEA collective action for
   the 2026 Hormuz event** — the same doe_spr_2026 action M22 sourced.
   The baseline year 2025 keeps 40.

**The schema needs a second legal basis, and the sourced texts are the
argument**: Japan's government target is against IMPORTS, but Korea's
gas mandate is against DEMAND and Korea's refiner mandate against
SALES, and Japan's private obligation against DOMESTIC DEMAND. So
`basis: "net_imports" | "consumption"` — both computed from annual
figures, both days-of-cover shaped. No `fill_fraction` obligation
survived the subject-match rule anywhere (the EU's is underground-only,
Art. 6a(5) allowing LNG only as partial offset), so **M52.5 is not
needed on this haul**.

**Europe's crude obligation is real, verbatim, and unenforceable at
current curation** — Directive 2009/119 Art. 3(1): "90 days of average
daily net imports or 61 days of average daily inland consumption,
whichever of the two quantities is greater" (25 members on the first
leg; DK/EE/NL on the second). The screen needs 67.7 Mt at europe_nw
against 12.13 of modelled tankage — but Eurostat reports the real EU
held **108.6 Mt of emergency stocks in May 2025** (crude component
43.5; commercial stocks 45.7 beside), so the tankage exists in reality
and not in the dataset: the M24 strategic-layer-only caveat, now
quantified with a sourced observed level. Re-curating the Europe
stores from it is possible but is an M53-scale decision (it moves the
baseline's stock by tens of Mt and crosses the crude-vs-products
measure trap — the model's oil is crude with a 0.7587 demand basis,
while the Directive counts products too). Brought to the human at the
stop, not decided here.

**One capacity landed**: India's ISPRL at a sourced 5.33 MMT
(Vizag 1.33 / Mangalore 1.5 / Padur 2.5), holding ~3.37 MMT per a
March 2026 parliament statement — replacing M24's capacity=opening
curation (2.92) with a real ceiling, obligation or no obligation.

**Sourcing-tier honesty**: `meti_aperc_2025`, `eurlex_2009_119`,
`eurlex_2022_1032` and `argus_kogas_2021` were fetched and read
directly (the METI deck whole, via pypdf). The IEA definition, Korea's
oil mandate, ISPRL and the Eurostat figures come from SEARCH-RESULT
SUMMARIES over pages that refused direct fetch or were not separately
fetched — labelled `derived:search_summary` in the staging file, one
tier below a direct retrieval, and the Eurostat page must be fetched
directly before any M53 re-curation leans on it.

---

## M51 — the probe: the obligation on trial (2026-08-30)

Hand LPs (`tools/m51_probe.py`) on the SAME toy Phases 7, 8 and 10
probed — M34's constants imported, and the one extension (the store
columns' LOWER-bound duals, which the shadow price needs back) proven
to reproduce M34's solver at **0.00e+00** in cost and path before
anything leans on it. The toy's silo is a cycle store, floor zero all
year — exactly the shape of japan's and korea's LNG tanks.

**THE MECHANISM THE PHASE RESTS ON, measured**: the unobligated cycle
silo drains first-chance (`[30, 20, 10, 0, 0, ...]` — the M25 lesson in
its smallest form) and an obligation floor of 15 holds it at
`[30, 20, 15, 15, ..., 15, 50, 40]` all year. The cost of the mandate
on the toy: 265.0 over an unobligated 1,020.0.

**All four reductions exact at 0.00e+00**: absent ≡ base (bit-exact
paths); an obligation weaker than an existing floor idles inside the
max; an obligation equal to a floor store's opening changes nothing;
a vacuous (zero-level) obligation — the net-exporter case's shape —
changes nothing.

**An authorisation lowers an obligation floor exactly as it lowers a
curated one.** 10 Mt authorised from month 7 against a floor of 15,
under a mid-year import squeeze: the level sits below the obligation in
months [7, 8, 9, 10] and no earlier, and the authorised bill can only
fall (measured).

**THE ATTRIBUTION RULE — the probe's real finding, and its first cut
got it wrong and was refused by its own assertion.** A store column's
floor is `max(obligation, curated floor, year-end closing bound)`, and
the LP's lower-bound dual prices WHICHEVER TERM GOVERNS. December's
column dual came back 9.000 with the obligation at 15 and the closing
bound at 40 — and relaxing the OBLIGATION there moves the bill by
exactly 0.0000, because the closing bound governs: that 9.000 is the
CLOSING BOUND's shadow price, and the mandate's is ZERO. Attributed
correctly, the mandate's shadow price agrees with perturb-and-resolve
to **2.60e-10 over all twelve months** (5 mandate-governed-and-binding,
1 governed by another bound). **M52 must store WHICH bound governs each
month beside the dual, and M54(e)/M55 must quote the attributed number,
never the raw column dual** — quoting the raw dual would price the
mandate at 9.000/t in a month where the mandate costs nothing, the
exact plausible-but-wrong number this project exists to not print.

**The M17 price identity survives** (the obligation adds bounds, not
rows): demand-perturbation duals agree to 1.02e-09 in interior regimes;
kinks remain kinks and `verify_prices` remains the referee.

**Two bounds, one column, both ways round**: obligation 15 vs closing
bound 40 → December closes at 40 (the closing bound governs);
obligation 50 vs closing bound 40 → December closes at 50 (the
obligation governs). The max composition, measured in both directions.

---

## M52 — the mechanism: the obligation as data (2026-09-01)

Built exactly as M51 probed. A store may carry `obligation`
(`{"kind": "days_of_cover", "days": D, "basis": "net_imports" |
"consumption", "src": ...}`); the loader computes the LEVEL in Mt from
the node's annual figures and stores it beside the raw dict
(`Store.obligation_level`), so the number every bound and every screen
uses is one traceable field. The mandate composes inside
`Store.floor_in` — max with the curated floor, the allowance releasing
the composed value, a cycle store's floor now its obligation floor —
**so the solver needed zero changes** and the closing-bound max arises
where the solver already applies it.

**Rejections, all in plain English**: unknown kind (the M52.5 shape
cannot arrive by accident), unknown basis (the basis changes the
number, so it is never defaulted), non-positive days, missing src
("an unprovenanced mandate is exactly the figure this project refuses
to print"), and an obligation exceeding capacity — REJECTED, never
shrunk, per the M50 feasibility-screen rule, with the message pointing
at the two causes.

**`authorize_drawdown` now releases mandates.** The M30 cycle-store
rejection's scope is amended, not its reason: an unmandated cycle
store still needs no permission and is refused; a MANDATED one has a
floor — the mandate — and a real release is a temporary suspension of
it (what the US and the IEA did in 2022 and 2026). The volume cap
becomes max(opening stock, mandated level).

**The four construction sites, and the named bug happening on
schedule.** The review mandated one survival test per site (loader,
apply, `_remaining_world`, `_head_world`). The M52 edit script
asserted midway and silently never wrote its first three edits — so
the three shock.py sites really did drop every obligation, and the
survival test failed with `obligation=None` on its FIRST run, exactly
as the review predicted the failure would look. Fixed; all four sites
now carry the field, the level crossing seams UNSCALED (it is a
year-scale Mt level, like `initial`), and the head's cycle stores keep
their mandate binding with their closing bound disabled.

**Seven invariants**: absent-is-bit-exact (fifth appearance of the
containment pattern); the mechanism (a mandated cycle store stops
draining first-chance, through the engine); weaker-than-floor and
equal-to-opening reductions; per-site survival; the release (with
`from` biting and the unmandated rejection standing); the loader's
standards; and a tripwire pinning the dataset obligation-free until
M53 retires it deliberately. Snapshot guard: zero differences above
1e-9. `VALID_OPS` still 8.

---

## M53 — the data: the obligations enter the world (2026-09-01)

The M50 haul into `data/world.json` via `tools/build_world.py`: three
sourced obligations, one sourced capacity, four new registry entries
(`meti_aperc_2025`, `argus_kogas_2021`, `korea_papsa_40d`, `isprl_2026`
— the last two carrying their search-summary tier on their faces). The
census: 57 sources; 418 derived / 156 computed:searoute / 83
recollection, `isprl_2026` joining the sourced tier at one quantity.

**WHAT THE MANDATE DID TO THE BASELINE, measured:**

- **The cost of the mandate is 89.86 — +0.26% on the bill** (34,110.12
  → 34,199.98), and it is almost entirely korea's gas floor: the ONE
  LP-visible obligation. Japan's 90-day crude mandate computes to
  28.60 Mt against a curated floor of 35.88, and korea's 40-day crude
  to 10.56 against 10.78 — both IDLE inside the max (M51 reduction ii,
  arriving in production data on day one): **the model's crude stores
  already sit above their laws**, which is itself a small validation of
  M24's curation, and those mandates gain teeth only under releases.
- **Korea's tank now holds the LEGAL MINIMUM, and nothing more**:
  monthly closings `1.128 x 11 months, then 4.903` (the year-end cycle
  bound) where the unmandated world drained to zero. A cost-minimiser
  holds exactly what the law demands — **law explains the floor;
  whatever reality holds above it needs a different explanation, and
  Phase 10 priced one.** This is the M54 retrial's shape, previewed.
- **The baseline still feeds itself** (unmet 0.000000), **nothing
  saturates** (worst chokepoint 61.5%), and the loader runs
  warning-free.

**THE MANDATE MOVED THE KNOWLEDGE INSTRUMENTS, by its own size:**

- **The value of foresight fell 39.219 → 38.091 Mt — down 1.1281,
  korea's mandated floor TO THE DIGIT.** The mandate pre-positions
  1.128 Mt whether or not anyone knows the shock is coming, so
  foresight has exactly that much less left to buy. M26's
  each-channel-erases-its-own-volume identity, now on the POLICY axis:
  a mandate is warning that never expires. (`m36_foresight.py` re-run;
  scorecard regenerated; 2022 stays knowledge-insensitive, 24.5566
  both ways, peak month 3.)
- **M40's implied one-shot fear eased 0.10327 → 0.10229** — the
  mandate absorbed a sliver of the dread, since korea's floor now
  stands in every future including the quiet one. Carry ±20% still
  moves it near one-for-one (0.126 / 0.079); the window still moves it
  not at all. The japan-target extraction STILL fails identifiably
  (japan seam 0.0 at every p) — the central-planner diagnosis is
  untouched.
- Two app pins re-pinned with reasoning in place (suez freight
  13,206.6 → 13,199.2; the 2022 bill 42,675.4 → 42,777.9 — the shock
  pays the mandate's price too; **the 28.9 Mt Asian shortage is
  unchanged**, the test's real cargo). One direction-test band moved
  with the world (japan foresight unmet 3.05 → 1.98, bar 2.0 → 1.5;
  the diagnosis it guards — japan short while its tanks sit empty —
  intact).
- `snapshots/rolling_scorecard.json` is deliberately NOT regenerated:
  it is Phase 10's record of the UNMANDATED world, and M54's hazard
  rider re-runs that extraction on the mandated world as its own
  deliverable — the pre/post pair IS the measurement.

**The milestone's documentation**: `snapshots/current.json` re-frozen
(total cost 34,199.9825, 91 flows, 781 quantities, sha b6b974fa49f8);
the phase1 diff now reads 12,185.04 → 34,199.98 (+180.7%), of which
this milestone's own step is the 89.86 above — the rest is Phases 2–10
standing where they stood.

---

## M54 — the national backtest: whose tank held? (2026-09-01)

`tools/m54_national.py`, `snapshots/national_scorecard.json`, and one
additive engine extraction (`Solution.store_floor_duals`: the store
columns' lower-bound duals, attributed by the M51 rule at extraction —
column dual, mandate dual, and the governing-bound flag; empty on
solves that do not pass lower marginals). Run per the M50.5 re-scope:
the retrial on KOREA's mandate, japan's absence the other half of the
finding.

**(a) THE RETRIAL: LAW IS A FLOOR, NOT A LEVEL.** The mandated floor
(1.1281 Mt, the 9-day rule sourced independently of any stock
observation) HELD in all twelve months, and the model sat AT it — the
legal minimum, exactly — in all eleven non-December months. Reality
holds "well above" nine days (S&P, sourced, qualitative; the December
4.90 in this dataset is curated in and quoted only as context). So the
law explains the floor and nothing above it, and the observed EXCESS is
working stock and dread — **the japan finding (no law at all; the hold
is fear, which Phase 10 priced at 5.93%/month) and the korea finding
(law present; the hold above it still needs fear) are the same
sentence.** M40's collective-planner failure is thereby answered the
only way it honestly could be: not by making the planner national, but
by carrying the national LAW as data and measuring what it does and
does not explain.

**(b) THE HONEST CONTROL.** Against the unmandated twin (obligations
stripped — instrumentation, like M26's zero-storage twin): korea's path
goes `0 x 11, 4.90` → `1.128 x 11, 4.90`; the cost of the mandate is
**+89.8595** (M53's baseline figure, from an independent instrument);
the largest determinate price move anywhere is 0.1961 — **at
south_korea/lng itself** — and the largest AWAY from korea is
**0.0000**: the mandate's footprint is perfectly local. Japan's idle
crude mandate changed its stock path not at all (M51 reduction ii, on
the real dataset).

**(e) THE SHADOW PRICE, refereed.** The attributed mandate duals: month
1 at 11.01, months 2–5 at **17.2542/t — the full monthly cryo rent to
the digit** (M48's convenience-yield reading arriving from a second
instrument: a mandated tonne in a deep-empty month pays its whole rent
and the forward curve repays none of it), months 6–11 at zero
(degenerate-binding: the tank would pass through the floor anyway en
route to the December rebuild), and **December's column dual of 133.82
belonging to the year-end CLOSING BOUND, mandate zero** — the M51
attribution rule's canonical case, on production data. The referee:
d(bill)/d(mandate level) measured by perturbation = **80.0296** against
the sum of attributed duals 80.0296 — **gap 1.51e-08**. The panel and
this scorecard quote only the attributed number.

**(c) THE HAZARD RIDER, and its finding is subtle.** On the mandated
world the fearless winter mean is 1.128 (the law's share of the 4.797
target — 23.5% of the level). M48's extraction re-run: the implied
hazard falls 0.05932 → **[0.057305, 0.057344]** — the law absorbed
only **0.0020 of the dread, ~3.4%,** despite covering a quarter of the
level. The cliff explains it: the fear is not buying a LEVEL, it is
buying a logistics-feasible PRE-BUILD, and the mandate's 1.128 Mt
overlaps only the first step of that staircase. **A mandate is cheap
insurance against the first tonne of a shock and almost no substitute
for dread about the rest.**

**(d) Sensitivity, the reading confirmed**: the obligation's own size
moved the rider almost not at all (±20% → brackets around 0.0573,
the −20% bracket widening to 0.0611 as the cliff's step shifts); the
cryo carry still moves it near one-for-one (0.068–0.072 / 0.045–0.047).
**The implied hazard remains RENT-priced, not mandate-priced.**

**(f) What this does not fix**: the planner is still a single
objective — the obligation is a constraint on a collective plan, not a
nation choosing; the retrial's non-circular content is the RULE, with
the December level curated and quoted only as context; japan's hold
remains explained by no law (sourced absence); year-varying obligations
(korea's 2026-05-29 cut to 20 days) are outside a single-year world.

**One tool bug, caught by the direction test on its first run and
fixed with disclosure**: the retrial compared a 4-decimal-rounded path
against the unrounded floor at tolerance 1e-6, reading all eleven
at-floor months as misses (`months_at_floor_exactly: 0`). Tolerance
corrected to 1e-3; the retrial fields recomputed in place from a fresh
solve; no other scorecard field touched.


## M56 findings memo — Phase 12 sourcing pass: Europe, the lanes, and the census that reordered the hunt (2026-09-06)

The Phase 12 hunt, staged in `data/m56_staging/` and wired into
NOTHING. Three things landed and one of them was not on the list.

### THE DOUBLE COUNT IS CONFIRMED — and it is why Europe never fitted its own law

The M50 screen said the EU's 2009/119 obligation was INFEASIBLE at
current curation, and read the cause as CURATORIAL (Europe carries only
its strategic layer). That was half right. The other half is an
arithmetic error in the demand side, suspected when this phase was
scoped and now confirmed from **two independent EIA documents**:

* `eia_ieo_appm` (retrieved as PDF, read via pypdf), verbatim:
  "Region 4—OECD Europe: Austria, Belgium, Czech Republic, Denmark,
  Estonia, Finland, France, Germany, Greece, Hungary, Iceland, Ireland,
  Italy, Luxembourg, Netherlands, **Norway**, Poland, Portugal,
  Slovakia, Slovenia, Spain, Sweden, Switzerland, **Turkey**, **United
  Kingdom**."
* `eia_steo_3a_2026_08` footnote (d) — **the very table the dataset's
  13.43 Mb/d came from** — lists the same three among OECD's members.

The dataset assigns 100% of OECD Europe's 13.43 Mb/d to europe_nw
(60%) and europe_med (40%), and then gives united_kingdom, turkey and
norway their own consumption on top. Those three are INSIDE the
aggregate. European crude demand is overstated by 105.8 Mt/yr.

**The law's own arithmetic confirms it a third time.** The obligation
this model computes for its two EU nodes:

| | consumption | net imports | 90d NI | 61d cons | obligation |
|---|---:|---:|---:|---:|---:|
| as it stands | 507.4 | 467.5 | 115.29 | 84.80 | **115.29** |
| corrected | 401.6 | 361.8 | 89.20 | 67.12 | **89.20** |

The EU publishes its own answer: summing every member state's
`STK_MIN_CAL` at December 2025 gives **93.5 Mt**. The corrected model
lands at 89.20 — **4.6% apart, from wholly independent data** — while
the uncorrected figure is **1.23x** the real obligation. A dataset bug
invisible since M1 becomes legible the moment a sourced law is asked of
it, which is the argument for carrying laws as data.

*Note in the opposite direction, stated not fixed*: OECD Europe also
covers Switzerland, Iceland and Israel, for which this model has no
node. Adding nodes is a graph change, so the residual is a curation
call at M57.

### EUROSTAT, FETCHED DIRECTLY — the M50 failed hunt, closed

M50 saw Europe's stocks only through a search-result summary, and its
own failed-hunts note demanded a direct fetch before any re-curation.
Done: Eurostat's dissemination API, pulled per member state at
**December 2025 — the dataset's own baseline month**, not May 2025.

| | Mt |
|---|---:|
| emergency stock, all oil | 107.7 |
| of which crude | 43.7 (40.6%) |
| of which products | 64.0 |
| total stock (emergency + commercial) | 154.2 |
| the EU's own calculated minimum | 93.5 |

The EU is compliant, cover ratio **1.15x**. That fact is what makes the
mapping decidable rather than arguable. Sweden does not report at the
baseline month and is carried from November 2025, stated rather than
interpolated.

### THE MEASURE TRAP, SEVENTH APPEARANCE — and the Directive resolves it itself

`eurlex_2009_119` Annex III, verbatim, method (a): "include all other
stocks of the petroleum products ... and calculate the crude oil
equivalent by multiplying the quantities by a factor of **1,065**";
method (b) uses a narrower product list at **1,2**. Annex I computes net
imports as crude + NGL + feedstocks, less **4% for naphtha yield**, plus
other products at 1,065, marine bunkers excluded.

So the Directive's unit IS crude oil equivalent, and the four candidate
mappings score like this against the corrected 89.20 Mt obligation:

| | mapping | Mt | vs obligation | verdict |
|---|---|---:|---:|---|
| i | all-oil tonnage, 1:1 | 107.7 | 1.21x | COMPLIANT |
| ii | crude component only | 43.7 | 0.49x | **NON-COMPLIANT** |
| iii | **crude oil equivalent (Annex III)** | **111.9** | **1.25x** | **COMPLIANT** |
| iv | all-oil x the 0.7587 demand basis | 81.7 | 0.92x | **NON-COMPLIANT** |

**(ii) and (iv) make a compliant Europe read as non-compliant, so by
the phase's decision 2 they are wrong mappings, not findings about
Europe.** (i) and (iii) both reproduce compliance; **(iii) is
recommended** because it is the Directive's own unit, computed with the
Directive's own factor, on the Directive's own subject.

Under (iii), split by the same demand share M24 used (60/40):
europe_nw **67.2 Mt**, europe_med **44.7 Mt** — against 12.1 and 8.1
today, so Europe's crude stock rises **5.5x**. That is the M24
strategic-layer-only gap, quantified and closed. A second `commercial`
layer of 46.5 Mt (27.9 / 18.6) sits beside it, carrying no obligation,
exactly as the US and China already have two layers.

### THE LEVERAGE CENSUS — and it overturned this phase's own prediction

`tools/m56_leverage.py` perturbs every one of the 83 recollection
figures by ±20% and re-solves, **in two worlds**: the baseline and the
frozen 2026 Hormuz scenario. The second world is not optional — no
tranche sits at its bound when nobody is short, so a baseline-only
census would rank the entire Phase 4 sourcing effort at exactly zero.

**The spec predicted the lanes would be near the top. They are not.**
The six remembered pipeline ceilings rank **25, 26, 27, 78, 80 and 83
of 83**, and the largest moves the bill by 14.93 on 34,200 — 0.04%.
What is actually load-bearing is remembered **production**:

| figure | value | worst bill move | of which baseline |
|---|---:|---:|---:|
| norway.production.crude_oil | 89.63 | **6,829.48** | 157.89 |
| argentina.production.crude_oil | 39.84 | 2,954.51 | 0.00 |
| united_kingdom.production.crude_oil | 34.86 | 2,661.13 | 66.88 |
| india.production.crude_oil | 34.86 | 2,624.67 | 24.27 |
| qatar.production.crude_oil | 64.73 | 1,592.29 | 6.66 |
| australia.production.crude_oil | 14.94 | 1,147.62 | 33.68 |
| LNG switchable stop-price (group of 4) | 303.01 | 613.76 | 0.00 |

Norway alone is **20% of the bill**. And the baseline column is the
argument for the two-world design: argentina and the LNG stop-prices
move the undisturbed world by exactly nothing.

Two further readings. **47 of 83 leaves move the bill by less than
1e-6 in both worlds** — genuinely inert, recorded so they are never
hunted again; the crude core stop-price (1,000/t, copied to 31 nodes)
is among them even as a group, so M19.5's value never binds in either
world. And **6 leaves are UNPERTURBABLE**: the LNG tranche shares,
where the loader refuses a mutant whose shares no longer sum to 1. They
are rows carrying the loader's own message, never a crash — the
behaviour the phase spec required.

### THE CENSUS'S BLIND SPOT, MEASURED — an absent ceiling has no leaf to perturb

The five overland lanes have carried no capacity since M13, so the
census cannot see them at all. Their own probe — give each a ceiling at
half what it carries, re-solve:

| lane | carries Mt/yr | bill at half ceiling |
|---|---:|---:|
| canada__united_states | 24.72 | +49.63 |
| russia__china | 27.81 | +24.67 |
| caspian__china | 46.08 | +23.25 |
| caspian__europe_med | 0.00 | nothing to bind |
| caspian__turkey | 0.00 | nothing to bind |

**The three that carry anything are worth ~97.5 between them, about
3.5x the ~28 the six remembered PIPELINE ceilings are worth.** The blind
spot is bigger than what the census could see — and it explains why a
pipeline ceiling barely bites: `caspian__china__pipe` is SATURATED in
the baseline (19.92 of 19.92) yet moving it ±20% moves the bill only
±7.17, because the cargo simply rides its uncapped overland twin. **You
cannot make a pipeline ceiling bite while its overland twin has none.**

### THE LANES — one primary source, one search-tier, five still absent

* **`caspian__china__pipe`: 17.5 Mt/yr**, from KazTransOil's own press
  release (`kaztransoil_2026`, fetched directly): "the actual
  throughput capacity of the Atasu-Alashankou trunk oil pipeline
  reached 17.5 million tonnes of crude oil per year". The often-quoted
  20 Mt/yr is the design aspiration. This is BELOW the model's 19.92
  ceiling and below what the baseline currently pushes through it, so
  it is a **re-baseline** under decision 6, not a free swap.
* **`russia__china__pipe`: 30 Mt/yr** for the Skovorodino–Mohe branch
  (15 from 2011, doubled from 1 January 2018) — the model carries
  **79.67**, 2.7x too high. Baseline flow is 24.86, under 30, so the
  correction does not move the baseline; it roughly halves how much
  crude can escape east when a strait shuts, which is the regime this
  model exists to run. **SEARCH-SUMMARY TIER — not carried without an
  operator figure.**
* No throughput figure was retrieved for any of the five overland
  corridors. They keep `capacity: null` and the failed hunt is recorded.

### FAILED HUNTS, recorded so they are not repeated

* **EIA International Energy Statistics: M9's route is GONE.** The
  series ids M9 recorded (`INTL.<product>-<activity>-<ISO3>-<unit>.A`)
  now return empty, and the page's own API has moved to opaque bitmask
  parameters (`location32=…`, `products32=g`) — watched live in the
  browser to confirm. The `products/` and `activities/` endpoints still
  answer, so the host is fine; the series addressing changed. **This
  blocks the census's top finding.** Re-open it by capturing a request
  from the page with a single country selected.
* **`iea.org`: HTTP 403 on the UK and Türkiye legislation pages** —
  third phase running (M11, M50, M56). Treat as unfetchable and stop
  trying.
* **STEO Table 3d does NOT break out non-OPEC+ countries.** Read via
  pypdf, row by row: Norway, the UK, Argentina, India, Qatar and
  Australia sit inside "Non-OPEC+ excluding United States". This is WHY
  those figures were left on the recollection tier at M1, and it means
  3d can never close them.
* **The Energy Institute Statistical Review** would cover every missing
  producer in one workbook, but its oil-production series is crude+NGL
  — total liquids, the M1 measure trap exactly. **Not used**: a
  wrong-measure figure is worse than a remembered one.
* **No European crude tank capacity retrieved**, so the Europe stores
  keep M24's `capacity = opening` rule and stay frozen — the phase's
  decision 5 prediction stands, and M57 will measure it.

### The UK and Türkiye: rules found, tier insufficient, obligations NOT carried

The UK left the Directive at Brexit and is governed by the IEA's
90-day net-import rule, discounted 25% to 67.5 days for North Sea
production; Türkiye holds 90 days of net imports under Petroleum Market
Law No. 5015 Art. 16. **Both are search-summary tier only**, because
iea.org refused every fetch. Under the phase's own rule a mandate is not
carried without a sourced subject, so neither is carried — the M50
CURATORIAL cause closes for the two EU nodes and stays open for these
two.

### The M56(e) re-screen, and what the stop asks

Re-running M50's screen against the corrected demand and the mapping
(iii) openings (`python tools/m50_screen.py --m56`):

| node | level was | level now | tank was | tank now | verdict |
|---|---:|---:|---:|---:|---|
| europe_nw | 67.72 | 52.06 | 12.13 | 67.16 | **FEASIBLE** |
| europe_med | 47.57 | 37.14 | 8.08 | 44.74 | **FEASIBLE** |

Both European rows flip from INFEASIBLE to FEASIBLE. **The human's one
question at the stop is the mapping** — (iii) recommended, (i) the
live alternative; (ii) and (iv) are ruled out by the compliance rule
rather than by preference.


## M57 — the data: Europe's tanks and the lanes enter the world (2026-09-06)

Three changes landed in `data/world.json`, and they push the bill in
opposite directions, so `tools/m57_decompose.py` walks the dataset from
its pre-M57 state to its current one one change at a time. Reporting
only the net would have hidden both halves.

| step | bill | Δ bill | Δ carry | Δ freight | lanes moved |
|---|---:|---:|---:|---:|---:|
| W0 as M56 left it | 34,199.98 | — | — | — | — |
| W1 + demand correction | 33,253.33 | −946.65 | −0.00 | **−946.65** | 8 |
| W2 + Europe's stores | 36,292.23 | +3,038.91 | **+3,038.91** | −0.00 | **0** |
| W3 + pipeline ceiling | 36,296.59 | +4.35 | −0.00 | +4.35 | 2 |

### THE FROZEN-STORE PREDICTION HOLDS TO 5.4e-10

The phase spec predicted, before the data landed, that Europe's real
tanks would move no flow at all and cost exactly their rent — because a
store whose capacity equals its opening has one feasible level in every
month. Measured: **138.1949 Mt added × 21.99/t-yr = 3,038.9059**
predicted, **3,038.9059** measured, residual **5.4e-10**, freight
delta **0.0000**, lanes moved **0**.

So multiplying Europe's crude stock by 5.5 changed nothing about how
the world ships oil, and **the entire cost of the world's real tanks in
this model is the rent on them**. It is also what let the decomposition
above be trusted: with W2 provably inert, every flow that moved is
attributable to the demand correction or the pipe. Pinned on a toy by
`test_a_frozen_store_is_inert_and_costs_exactly_its_rent` so it cannot
be argued about on the real world later.

### The curation, row by row

* **europe_nw / europe_med crude demand**: 304.5061 → **240.9603** and
  202.8782 → **160.6402** Mt/yr. OECD Europe minus the 2.8 Mb/d
  consumed by united_kingdom, turkey and norway, which are inside that
  aggregate and are separate nodes here. Switzerland, Iceland and
  Israel stay inside the figure and are stated: OECD Europe covers them
  and this model has no node for them, so removing their demand would
  delete it from the world rather than relocate it.
* **Two store layers per EU node**, replacing one: `emergency`
  67.1394 / 44.7596 Mt (mapping (iii), crude oil equivalent under
  Annex III) and `commercial` 27.9019 / 18.6012. Both frozen at
  `capacity = opening`, M24's rule, because the M56 hunt landed no
  European tank capacity.
* **The 2009/119 obligation** on the two `emergency` stores, 90 days of
  net imports, computing to **52.048** and **37.154** Mt — both below
  their openings, so idle in the baseline and with teeth only under a
  release. The `commercial` layer carries none, and a test asserts it.
* **united_kingdom, turkey, norway: FROZEN at their M24 values**
  (2.2569 / 1.6551 / 0.3010 Mt) rather than re-allocated. They came
  from the same 179 Mbbl OECD Europe pool the EU nodes have just left,
  so recomputing that split would have handed them a larger share of a
  pool whose EU portion is now sourced separately — a silent move with
  no source behind it. They stay on the government-agency subject while
  the EU nodes move to the emergency-layer subject, and that
  inconsistency is stated rather than hidden.
* **`caspian__china__pipe`**: 19.9181 → **17.5** Mt/yr
  (`kaztransoil_2026`). Recollection count 83 → **82**; stores 33 → 35.

### THE REROUTE, tabled

The sourced pipeline ceiling is below what the baseline was pushing
through it, so it re-baselines rather than swapping cleanly:

| lane | before | after |
|---|---:|---:|
| caspian__china__pipe (capped) | 19.918 | **17.500** |
| caspian__china (uncapped rail) | 34.163 | **36.581** |

2.418 Mt moves from the pipe to the rail beside it at a freight cost of
+4.35 — **the M56 finding demonstrated rather than argued**: you cannot
make a pipeline ceiling bite while its overland twin has none.

### AND A REMEMBERED CEILING BECAME LOAD-BEARING, which is a warning

The demand correction sends Russian crude east that used to go to
Europe, and `russia__china__pipe` now runs at **79.673 of 79.673 —
SATURATED** (it carried 24.857 before). That ceiling is a
`recollection`, and M56 measured the sourced ESPO branch figure at
**30 Mt/yr — 2.7x lower**. The model is therefore pushing crude through
a pipeline that in reality could not take it.

It is not carried, because M56 could only reach that figure at
search-summary tier and the phase's rule is that a ceiling is not
changed on a search summary. But it is now the most load-bearing
unsourced number in the dataset — the M56 census ranked it 27th of 83
on the OLD world, and the correction has promoted it — and it is the
first item on the next hunt. No baseline invariant forbids a saturated
EDGE (only a saturated chokepoint), so nothing fires; this note is the
tripwire.

### The baseline invariants, all measured

No month short; nothing saturating among chokepoints; the periodic
baseline returns to its opening at a worst drift of **0.00e+00** over
35 stores; Europe's four new stores flat by construction; loader
warning-free; LNG still reconciled. Suite **323 passed, 5 skipped**;
`verify.py --restart` PASS. `snapshots/current.json` re-frozen at
**36,296.5862**, and the pre-M57 scorecards are archived under
`snapshots/pre_m57/` so M58 can measure the before and after.

### WHAT THE DATA MOVED, and one of it overturns a Phase 8 finding

Four consequences, all with the same root: **removing 105.8 Mt/yr of
phantom European crude demand closes the shortage the 2026 scenario
used to produce.** Crude stops competing so hard for Hormuz, LNG takes
the freed berth space, and the gap closes from both sides.

1. **The 2026 backtest's residual is gone.** Unmet under the release
   28.76 → **0.0000** Mt; storage erases **100%** of the zero-storage
   twin's gap where M31 measured 90.0%. Measured apart: **the demand
   correction did all of it** and Europe's tanks did none, exactly as
   the frozen-store prediction says.
2. **The LNG asymmetry closed in this scenario, and the tanks did not
   grow.** All the LNG tankage on earth is still ~1.2 months of trade
   against a 4-month closure. What changed is the competition for the
   strait: crude through the contested months falls 75.0% (M26: 74.3%)
   and LNG keeps **10.128 of 28.431 Mt** where it used to keep almost
   nothing. **The strait TOTAL is 81.3273 Mt at a spread of 0.00e+00**
   across the binding storage worlds — the same figure M26 and M31
   measured, now pinned by value.
3. **The ceiling identity's PRECONDITION bit for the first time.**
   Under the IEA-wide release, Europe's much larger stocks give Europe
   so large an Atlantic-basin draw that it stops pulling cargo through
   Hormuz at all: the strait falls to **14.6% used** in its slackest
   month and the total drops below the ceiling. That is not the
   identity failing but its condition failing, and it is M26's
   geography finding from the other side. `strait_mix` now takes the
   spread over binding cases and names the rest.
4. **M40's window-INsensitivity is OVERTURNED.** M40 measured the
   implied fear as moving with the rent near one-for-one and with the
   event's length **not at all**, and read that as the seam pricing the
   event's onset. Measured now: base **0.17437**, window −1 month
   **0.23628**, window +1 month **0.13169**. The direction is coherent
   — a shorter event does less damage, so it takes more fear to justify
   the same stock — and the cause is that the pre-build is no longer
   capped by logistics against a gap, because there is no gap. The
   carry sensitivity is unchanged in direction. The implied fear itself
   moved **0.10229 → 0.17437**: a world with a fifth less European
   crude demand needs a bigger fright to justify holding the same LNG.

Two further moves, both explicable and both re-pinned with their
reasoning at the pin: the **2022 release now displaces kuwait** rather
than iraq (iraq −17.87 → −1.53, kuwait −0.19 → −11.16 — with Europe no
longer straining for barrels, the marginal producer changed; the
identity that displaced equals drawn is untouched), and the **value of
foresight** fell 38.0910 → **31.5939** Mt.

### Two identities GENERALISED, not weakened

M26's "each channel erases exactly its own volume" and M36's release
identity were both measured in worlds whose gap always exceeded the
authorisation, so a release could always spend itself in full. With the
gap now 0.2393 Mt against a 23.4652 Mt authorisation it plainly cannot
— there is not that much left to serve. The identity's content is that
a released tonne is neither wasted nor double-counted, which is what
`min(authorised, gap)` states, and it reduces to the original form
exactly whenever the gap binds. Changed in both tools, with the note on
the stored scorecards.

And one **test bug fixed rather than re-pinned**: the fear direction
test compared the **LNG-only** seam gain against the **all-commodity**
unmet erased. That matched only while crude contributed nothing over
the sampled p range. M40's identity is all-commodity on both sides —
its own words — and measured that way it is exact: **15.4024 stored
against 15.4024 erased, residual 6.0e-14.**


## M58 — the re-run: what the data moved (2026-09-06)

Every instrument this project has built was measured on the world
before Phase 12. `tools/m58_rerun.py` reads each one's pre-M57
scorecard, archived under `snapshots/pre_m57/`, against the regenerated
one beside it, and writes `snapshots/hardening_scorecard.json`.

**THE EXPECTATION IS WRITTEN PER ROW, BEFORE THE NUMBER IS READ, and
that is the whole design.** A data phase is not licensed to move every
figure it touches. Most of these instruments measure things a European
re-curation has no business changing, and for those the row says
`unmoved` and the run checks it. Two rows disagreed with their
expectation on the first pass; both are below, because a caught
expectation is worth more than a quiet one.

### The headline table: 12 held, 9 moved as predicted, 0 unexplained

**Held** — the rows a crude re-curation must not touch, and did not:
the 2022 release still draws 100% of its authorisation and still peaks
in month 3 (it is carry-driven, and the carry did not move); the
reserve still draws in exactly 4 months; **the US grain cycle still
troughs in month 8 with an amplitude ratio of 1.0878**, unchanged to
the digit, because a harvest is not European crude; 2022 is still
knowledge-insensitive at exactly 0.0; korea's mandate is still 1.1281
Mt and still binds in exactly 11 months; the mandate's shadow-price
referee still closes to 1.5e-08; and the rolling hazard's arithmetic
prediction is still 0.056945.

**Moved as predicted**, each with the sentence written in advance:

| instrument | figure | before | after |
|---|---|---:|---:|
| hormuz_2026 | storage erases the twin's gap | 0.9004 | **1.0000** |
| hormuz_2026 | LNG through the strait, in window | −1.0000 | **−0.6438** |
| foresight | value of foresight, unmet | 38.0910 | **31.5939** |
| fear | implied fear | 0.10229 | **0.17437** |
| fear | japan's own unmet under foresight | 1.9790 | **0** |
| seasons | window sweep spread | 44.777 | **48.316** |
| spr_2022 | centre of mass | 3.3478 | **3.6913** |

### THE TWO ROWS THAT CAUGHT ME OUT

**(1) Crude through the strait moved when I said it would not, and the
reason is a lesson about the figure itself.** I wrote `unmoved`,
reasoning that the depth of crude's fall is set by the throttle rather
than by Europe. Wrong: this is a **percentage of baseline**, and both
of its ends move. The baseline fell 279.944 → 247.593 Mt because Europe
buys less Gulf crude, and the shocked level fell 71.944 → 61.816
because the ceiling is fixed and LNG took berth space crude used to
have — 61.816 + 10.128 + 9.383 = 81.327, the ceiling exactly. A ratio
of two moving things is not a measurement of the throttle. That is
M26's like-with-like rule wearing a new costume, and it is now written
at the row.

**(2) The mandate's cost did NOT move, and the measurement is stronger
than my guess.** I wrote `moves`, reasoning that the mandate's price is
paid in a world whose freight bill shifted by 2,096.60. It did not
move: **89.8595 before and after, difference exactly 0.00e+00**. M54
measured the mandate's footprint as "perfectly local" *within* one
world; this measures the same claim *across* two, and a re-curation
that moved a fifth of European crude demand left korea's gas mandate
costing the same to the tenth decimal. That is what local means.

### THE ROW THE SPEC NAMED IN ADVANCE — the IEA-wide split

The alliance case splits 400 Mbbl pro-rata by what each member store
HOLDS, so Europe's 5.5× re-curation hands Europe far more of it. This
is the sharpest available test of M26's geography finding, and the spec
named it before the data landed as the row that *should* move.

| | before | after |
|---|---:|---:|
| strait total, contested window | 81.3273 | **55.6581** |
| slackest month's utilisation | 1.0000 | **0.1460** |
| crude in window | 61.8162 | 36.1471 |
| LNG in window | 10.1277 | 10.1277 |
| European draw | 12.9582 | **27.4499** |
| Asian draw | 52.1135 | 37.8438 |

**Europe's draw more than doubles and the strait then EMPTIES rather
than re-mixing.** The total falls below the ceiling and the slackest
month drops to 14.6% used. This is M26's geography finding arriving
from the other side: Atlantic-basin stock serves its own region, and
enough of it removes Europe's pull through Hormuz altogether. The split
**stays DERIVED** — no source gives the alliance's own country
allocation, and the M56 hunt found none.

### A STORED IDENTITY FOUND EXPIRED, and nothing was checking it

Two standing identities were re-verified live rather than trusted from
a file. The **price referee holds**: worst gap 1.406e-09 over 73
prices, 0 disagreeing, 0 kinks — perturb-and-resolve against the
solver's own duals, the check that has needed no change since M17.

**Clock neutrality has EXPIRED, and the re-run is what noticed.** M24
measured the static and twelve-month worlds giving the same freight
answer, on the precondition it stated in as many words: *no store may
move*. That was true of the M24 dataset. It has not been true since
Phase 6, which added three CYCLE stores — the US grain silo, japan's
and south_korea's LNG tanks — whose entire purpose is to move stock
across months, and `World.collapsed()` strips the seasonal profiles as
well. Measured: the freight gap is 182.3; with seasons removed from
both sides it is still 249.8, which is the cycle stores; the seasons'
own freight contribution is −67.5. `snapshots/clock_neutrality.json`
remains M24's honest record of a property the dataset has since
outgrown. It has no direction test, so nothing would ever have failed.

### THE NEXT HUNT — and the naive reading of the census is wrong

The M56 leverage census, re-run on the hardened world:

| figure | rank | leverage now | was |
|---|---:|---:|---:|
| north_africa.production.lng | 1 (was 8) | 373.31 | 724.20 |
| turkey.consumption.lng | 2 (was 9) | 322.54 | 615.38 |
| norway.production.crude_oil | 3 (was 1) | **213.23** | **6,829.48** |
| united_kingdom.production.crude_oil | 5 (was 3) | 85.99 | 2,661.13 |
| argentina.production.crude_oil | 13 (was 2) | 20.71 | 2,954.51 |

**Almost everything got LESS load-bearing — norway by a factor of 32 —
and that is NOT the data getting better.** The census ranks each leaf
on the larger of its effect in two worlds, and the 2026 shock no longer
goes short. **Shortage is what priced those perturbations**: with the
gap gone, a wrong production figure moves freight instead of moving
penalty-priced unserved tonnes, and freight is two orders of magnitude
cheaper. The four LNG switchable stop-prices went fully inert for the
same reason — they only bite when someone is short. Inert leaves rose
47 → 51; **nothing became load-bearing**.

So the numbers are not less wrong. **This pair of worlds has stopped
exposing them**, which is a fact about the instrument, not the dataset.

**The next hunt, unchanged in substance and now aimed:**

1. **`russia__china__pipe`** — SATURATED in the baseline at a
   recollection ceiling M56 measured as **2.7× too high**. The single
   most urgent unsourced number in the dataset, promoted by M57's own
   demand correction.
2. **Crude production by country on a crude-only measure** — still the
   biggest unsourced block (norway, the UK, argentina, india, qatar,
   australia). Its one known route, EIA's international series, changed
   shape and is a recorded failed hunt.
3. **The census's own shocked world** must be a scenario that still
   produces a gap, or the instrument will keep under-ranking everything
   that only bites under scarcity.

### The console, driven live

`europe_nw`'s panel now shows **two store layers** where it showed one:
`emergency` 67.1 Mt with its mandate line — "90 days of net imports =
52.05 Mt · eurlex_2009_119 · data", the M55 format on a European store
for the first time — and `commercial` 27.9 Mt beside it. **Months of
cover read 3.3 where M24 measured 0.5**, which is the strategic-layer
caveat closed on screen. The 2026 timed scenario through `/api/shock`
returns the engine's own figures: bill 36,296.6 → 38,648.9, shortage
after **0**. Zero console errors.


## M58.5 — the ESPO ceiling: the recollection was the wrong pipe (2026-09-07)

M58 left one item at the top of its hunt list: `russia__china__pipe` ran
SATURATED in the baseline at a `recollection` ceiling of 1.6 Mb/d
(79.6726 Mt/yr), and the M56 hunt had measured the real figure at
roughly a third of that but reached it only at search-summary tier, so
it was not carried. This closes it.

### WHY THE REMEMBERED NUMBER WAS SO FAR OUT — it was a different pipe

79.67 Mt/yr is almost exactly **80 mtpa, the ESPO TRUNK line's phase-I
capacity** (Tayshet to Skovorodino, entirely inside Russia). That trunk
feeds two things: the spur into China, and the Pacific port at Kozmino,
from which crude leaves **by sea**. The recollection took the trunk's
throughput and labelled it "ESPO-scale overland crude capacity", which
let the whole ESPO system reach China overland.

The pipeline that actually crosses into China is the **Skovorodino–Mohe
spur: 30 mtpa, 63 km, owner Transneft, operator Transneft-Vostok,
status Operating** (`gem_espo_2026`, fetched and read directly). Its
companion page gives the structure that corroborates it: the trunk at
80 mtpa phase I and 50 mtpa phase II, and the two Chinese-side lines at
15 mtpa (2011) + 15 mtpa (2018), summing to the same 30.

**Sourcing tier, stated plainly**: Global Energy Monitor is a
documented secondary database, retrieved and read this session, citing
energybase.ru and S&P Global Commodity Insights for the capacity.
Transneft's own pages were not retrieved. That is materially better
than the search-summary tier which kept this figure out at M56 — a
named database entry with named citations, consulted directly — and it
is labelled for exactly what it is rather than dressed as the operator.

### WHY 30 AND NOT 40 — the transit route rides a line already capped

Russia also pipes roughly 10 Mt/yr to China **in transit through
Kazakhstan**, which is real Russia-to-China pipeline flow and would
argue for ~40. It is deliberately not carried, for a reason about the
graph rather than the geology: that crude physically rides the
Atasu–Alashankou line, which this model caps separately at 17.5
(`caspian__china__pipe`, M57), and there is no `russia → caspian` edge
to carry it. Folding it in here would invent capacity the ground does
not have — **30 + 17.5 = 47.5 matches reality's direct-plus-shared
total, where 40 + 17.5 would overstate it by ten million tonnes a
year.** The transit route is out of scope, said on the face of the
entry rather than absorbed into the wrong asset.

### WHAT IT MOVED

| | before | after |
|---|---:|---:|
| bill | 36,296.5862 | **36,327.3832** (+30.7970, +0.085%) |
| carrying charge | 24,048.1100 | 24,048.1100 (**+0.0000**) |
| freight | 12,248.4762 | **12,279.2732** (+30.7970) |
| unmet demand | 0.000000 | 0.000000 |

Eight lanes moved, and they tell one story:

| lane | before | after |
|---|---:|---:|
| russia__china__pipe | 79.673 | **30.000** |
| russia__europe_nw__pipe | 18.042 | **67.714** |
| west_africa__europe_nw | 50.093 | 0.420 |
| iraq__europe_med | 12.453 | 62.126 |
| qatar__china | 7.390 | 53.400 |
| qatar__europe_med | 46.010 | 0.000 |
| oman__china | 0.000 | 3.663 |
| oman__europe_med | 38.342 | 34.679 |

**The 49.673 Mt that can no longer reach China overland goes WEST
instead** — Russian crude to Europe by pipe rises by exactly that
figure — and the West African and Qatari cargoes it displaces in Europe
sail east to serve China. Every quantity in the chain is 49.673 or its
partner, because the ceiling is what moved and the LP simply re-sorted
around it. The whole cost of that re-sorting is **30.80, all freight**:
the alternatives existed and were barely dearer, which is why a ceiling
this wrong went unnoticed for so long.

### THE MODEL'S BINDING PIPELINES ARE NOW BOTH SOURCED

| lane | flow / ceiling | tier |
|---|---:|---|
| caspian__china__pipe | 17.500 / 17.500 (SATURATED) | `kaztransoil_2026` |
| russia__china__pipe | 30.000 / 30.000 (SATURATED) | `gem_espo_2026` |
| russia__europe_nw__pipe | 67.714 / 74.693 (90.7%) | **`recollection`** |
| caspian__turkey__pipe | 36.578 / 59.754 (61.2%) | `recollection` |
| canada__united_states__pipe | 70.804 / 199.181 (35.6%) | `recollection` |
| russia__ukraine__pipe | 5.066 / 14.939 (33.9%) | `recollection` |

M58's warning is discharged: no remembered ceiling binds the baseline
any more. **The new top of the hunt is `russia__europe_nw__pipe`**,
which this very reroute pushed from 24% to **90.7%** of a recollection
ceiling — the residual Druzhba/Baltic figure. Fixing one wrong pipe
moved the load onto the next unsourced one, which is what a hunt list
is for.

### What did NOT move

**No direction test failed.** Every backtest's finding survived: the
strait's ceiling identity, the grain cycle, the mandate's cost and
floor, the value of foresight, the implied fear, the rolling hazard.
Four pins moved and all four are the same arithmetic — the freight half
of the bill rose by 30.80 and the documentary dual split moved with it
(the invariant sum is **983.2133 for the sixth dataset running**). The
baseline still feeds itself, nothing saturates among chokepoints, and
the carrying charge did not move by a single unit, because no store was
touched.


## M58.6 — the Druzhba ceilings: the same trap, a second time (2026-09-07)

M58.5 discharged one saturated recollection and immediately promoted
the next: `russia__europe_nw__pipe` went from 24% to **90.7%** of a
remembered ceiling of 1.5 Mb/d (74.693 Mt/yr) whose note read "residual
Druzhba/**Baltic** crude capacity". That note turned out to be a
confession.

### THE BALTIC SYSTEM RUNS TO TANKER TERMINALS, NOT INTO EUROPE

The Baltic Pipeline System terminates at **maritime terminals** —
Primorsk (BPS-1) and Ust-Luga (BPS-2) — where crude is loaded onto
ships. Folding its throughput into a pipeline-to-Europe ceiling is
**exactly the error M58.5 found in the ESPO figure**, wearing different
geography: a pipeline-to-PORT counted as a pipeline-to-DESTINATION. In
both cases the model let crude reach a customer overland that reality
sends by sea, and in both cases the model already had an uncapped SEA
lane to that same customer, sitting right beside the inflated pipe.

**Two independent remembered ceilings, the same mistake, found by the
same diagnostic**: a recollection that saturates under a corrected
baseline. That is now a pattern worth naming, not a coincidence — and
it is the argument for the leverage census as a standing instrument
rather than a one-off.

### What actually pipes west

`gem_druzhba_2026`, fetched and read directly: Druzhba's **northern
branch (Belarus → Poland → Germany) at 49.8 mtpa** and its **southern
branch (Belarus → Ukraine → Hungary, Slovakia, Czechia) at 16.7 mtpa**,
against 1.2–1.4 million b/d for the system as a whole. 49.8 + 16.7 =
66.5 mtpa, which sits inside that band and is the internal check.

**Both branches were taken, from one sourced sentence.** The user asked
for the Europe pipe; the Ukraine pipe came from the same line of the
same page, and sourcing one branch of a pipeline while leaving the
other on a remembered number would have made the system internally
inconsistent for no reason. `russia__ukraine__pipe` therefore moves
14.9386 → 16.7 as well — a *relaxation*, and it binds nothing.

Tier, stated as at M58.5: a documented secondary database, consulted
directly, citing an Izvestia article of October 2022 for the branch
split. Transneft's own pages were not retrieved.

### What it moved

| | before | after |
|---|---:|---:|
| bill | 36,327.3832 | **36,335.4518** (+8.0686, +0.022%) |
| carrying charge | 24,048.1100 | 24,048.1100 (**−0.0000**) |
| freight | 12,279.2732 | **12,287.3418** (+8.0686) |
| unmet demand | 0.000000 | 0.000000 |

Nine lanes moved, 17.914 Mt of them:

| lane | before | after |
|---|---:|---:|
| russia__europe_nw__pipe | 67.714 | **49.800** |
| russia__japan | 212.323 | 230.237 |
| west_africa__europe_nw | 0.420 | 18.334 |
| china__japan | 0.000 | 17.914 |
| iraq__europe_med | 62.126 | 44.212 |
| qatar__china | 53.400 | 39.149 |
| qatar__europe_med | 0.000 | 14.251 |

**The Russian crude that can no longer pipe west sails east to Japan
instead**, and West African cargo returns to serving northwest Europe —
the reverse of the swap M58.5 produced, because the two corrections
push in opposite directions on the same customer. Cost: 8.07, all
freight, carrying charge unmoved to the fourth decimal because no store
was touched.

### EVERY BINDING PIPELINE IN THE MODEL IS NOW SOURCED

| lane | flow / ceiling | tier |
|---|---:|---|
| caspian__china__pipe | 17.500 / 17.500 SATURATED | `kaztransoil_2026` |
| russia__china__pipe | 30.000 / 30.000 SATURATED | `gem_espo_2026` |
| russia__europe_nw__pipe | 49.800 / 49.800 SATURATED | `gem_druzhba_2026` |
| russia__ukraine__pipe | 5.066 / 16.700 (30.3%) | `gem_druzhba_2026` |
| caspian__turkey__pipe | 36.578 / 59.754 (61.2%) | `recollection` |
| canada__united_states__pipe | 70.804 / 199.181 (35.6%) | `recollection` |
| uae__oman__pipe | 7.556 / 89.632 (8.4%) | `eia_hormuz` |

Three ceilings bind the baseline and **all three are now published
figures**. The two remaining recollections run at 61% and 36% and bind
nothing. M58's warning — "a remembered ceiling that binds" — is fully
discharged, and there is no successor to it: this is the first time
since the model gained pipelines that no unsourced ceiling constrains
the undisturbed world.

### A STORED FINDING RETIRED: M25's zero-carry timing was a tie-break

The 2022 scorecard's carry bisection stopped bracketing, and chasing
that turned out to retire a claim rather than fix an instrument.

The bisection asks at what carrying cost the reserve starts timing its
draw, bisecting between a zero-carry world and the sourced one. **But
at zero carry the US crude dual is 5.5500 in all twelve months — every
month-on-month step exactly +0.0000 — in the pre-M58.5 world and the
current one alike.** With no carry and a flat price path, holding a
tonne costs nothing and gains nothing, so every drawdown schedule is
exactly as cheap as every other and the peak month is whatever the
tie-break picks.

So M25's *"at zero carry the peak lands on month 6, the month reality
peaked — the timing mechanism is alive and swamped, not absent"* was
**the tie-break speaking**. M58.6's reroute shifted the column layout
and re-broke the tie to month 3. That is the M18 layout-shift warning
this project has carried since Phase 4, arriving for the first time
inside a stored FINDING rather than a flow list.

**M25's primary diagnosis is untouched**, and it is the one that
matters: waiting pays only when the month-on-month price rise covers
the carry; the carry is 1.8325/t-month and no month rises that far, so
the reserve empties as early as it is allowed to. That is a statement
about the SOURCED world, it is measured in `spread_diagnosis()`, and
its verdict string is identical before and after. What is retired is
the secondary zero-carry corroboration.

`carry_bisection()` now MEASURES the degeneracy — it reports
`zero_carry_price_path_flat` and refuses to read a flip off a tie — and
the test asserts the degeneracy rather than the flip, so a zero-carry
path that ever stops being flat is itself a finding.

### The honest limits of what was just done

**The uncapped overland lanes are untouched and still matter more.**
M56 measured the five of them as worth ~3.5× the six pipeline ceilings,
and no throughput figure has been retrieved for any of them. What
changed here is which numbers *bind*, not which numbers are *missing*.

**A ceiling at its own capacity is not a forecast of trade.** Druzhba's
northern branch runs at its sourced ceiling in this baseline because
the baseline is an unsanctioned world — the 2022 embargo is a scenario,
not the base case — so the model pipes far more Russian crude west than
reality has since 2022. That was true before this change and remains
true; the ceiling is now the right ceiling, which is a different claim.


## M58.7 — the BTC ceiling: this recollection was right (2026-09-07)

The third pipeline in three days, and the first where the remembered
number survives contact with a source.

`caspian__turkey__pipe` carried 1.2 million b/d on the `recollection`
tier, noted as "BTC-scale crude capacity to the Mediterranean".
**Azerbaijan's Ministry of Energy gives the Baku–Tbilisi–Ceyhan
pipeline's capacity as 1.2 million barrels per day**, 1,768 km through
three countries, in operation since 13 July 2006. The value does not
move. Only the provenance does, which is the whole job.

**Tier: a government primary source, fetched and read directly** — the
best of the M58.5–M58.7 sequence, better than the documented databases
the ESPO and Druzhba figures came from. bp operates the Azerbaijani and
Georgian sections and its own BTC page returned HTTP 403; the ministry
answered.

### It does NOT repeat the port error, and it is worth saying why

BTC terminates at the **Ceyhan marine terminal**, so the obvious worry
after M58.5 and M58.6 is a third pipeline-to-port counted as a
pipeline-to-destination. It is not. The ESPO and Baltic ceilings were
wrong because those pipes ran to ports **in the exporting country** —
Kozmino and Primorsk are Russian, and crude leaving them sails to a
customer the model was letting it reach overland. BTC genuinely
**crosses into Türkiye**: the destination node IS the country the pipe
arrives in. Crude that carries on from Ceyhan by sea leaves over
Türkiye's own sea lanes, which the model already has.

The test the next capacity hunt should apply is therefore not "does it
end at a port" but **"is the port in the destination country or the
origin's"**.

### The grade caveat, left in place deliberately

BTC carries Azeri Light and Shah Deniz condensate, both lighter than
the 7.33 barrels-per-tonne global factor this dataset converts with, so
59.7544 Mt/yr is roughly 3% high as a tonnage. Left on the standard
factor on purpose: the conversion note already documents that grade
spread (Brent 7.52, Dubai 7.20), and a bespoke factor for one lane
would break the consistency that makes every other figure in the
dataset comparable. The lane runs at 61% and binds nothing, so the 3%
changes no answer.

### What it moved: nothing, and that is the measurement

| | |
|---|---|
| total system cost | 36,335.4518 → 36,335.4518 (**+0.0000**) |
| flows, flows by month, prices, shortages, stock, capacities, utilizations | **no change** |
| provenance census | recollection 79 → **78**; `azmoe_btc_2026` 0 → 1 |

The snapshot diff reports "no change" in every category it compares.
The dataset's hash moved because the source label and note did; not one
number did.

### THE PIPELINE LEDGER, closed

| lane | flow / ceiling | tier |
|---|---:|---|
| russia__china__pipe | 30.000 / 30.000 SATURATED | `gem_espo_2026` |
| caspian__china__pipe | 17.500 / 17.500 SATURATED | `kaztransoil_2026` |
| russia__europe_nw__pipe | 49.800 / 49.800 SATURATED | `gem_druzhba_2026` |
| caspian__turkey__pipe | 36.578 / 59.754 (61.2%) | `azmoe_btc_2026` |
| canada__united_states__pipe | 70.804 / 199.181 (35.6%) | **`recollection`** |
| russia__ukraine__pipe | 5.066 / 16.700 (30.3%) | `gem_druzhba_2026` |
| uae__oman__pipe | 7.556 / 89.632 (8.4%) | `eia_hormuz` |

**Six of seven pipeline ceilings are now sourced.** The one that is not
is the aggregate Canada–US cross-border figure, running at 35.6% and
binding nothing.

### The base rate, which is the useful part

Three remembered ceilings examined in sequence, each promoted to the
top of the hunt list by the same diagnostic:

* **ESPO: badly wrong** (2.7× — the trunk's capacity, not the branch's)
* **Druzhba/Baltic: badly wrong** (1.5× — a tanker terminal folded into
  a pipeline to Europe)
* **BTC: right** (confirmed to the digit by a government source)

Two of three wrong, and **the two wrong ones failed the same way** —
a pipeline-to-port read as a pipeline-to-destination. That is not a
reason to distrust every remembered figure equally; it is a reason to
check ENDPOINTS first. The recollection tier is not uniformly bad, and
saying so when a figure checks out is part of keeping the tier
meaningful.


## M58.8 — the Canada–US ceiling, and the pipeline ledger closes (2026-09-07)

The last remembered pipeline ceiling. `canada__united_states__pipe`
carried 4.0 million b/d as "aggregate cross-border crude pipeline
capacity", running at 35.6% and binding nothing.

### THE ENDPOINT TEST PAID OFF A THIRD TIME — by saying what to LEAVE OUT

Canada's total takeaway capacity from the Western Canadian Sedimentary
Basin is **~5.22 million b/d** (Canada Energy Regulator), and reaching
for that number would have repeated M58.5 and M58.6's error in its
purest form. **Trans Mountain's 890 Mb/d runs to the BC coast** — the
Westridge **marine terminal** and the Burnaby refinery — so most of it
never crosses into the United States at all. A pipeline-to-port in the
ORIGIN country, exactly as Kozmino and Primorsk were.

So the ceiling is the sum of the regulator's own nameplate figures for
the lines that actually cross the border:

| line | CER nameplate | verbatim |
|---|---:|---|
| Enbridge Mainline, ex-Gretna | 3.220 MMb/d | "The nameplate capacity from Gretna (ex-Gretna) is 3.22 million barrels per day" |
| Keystone | 0.591 | "Keystone's nameplate capacity pipeline is 591 thousand barrels per day" |
| Express (Hardisty → Casper) | 0.310 | "approximately 310 thousand barrels per day" |
| **total** | **4.121 MMb/d** | = 205.2067 Mt/yr |

**Tier: a government regulator's own pipeline profiles**, one page per
pipeline, each fetched and read directly.

**Deliberately excluded**: Trans Mountain's Puget Sound spur to the
Washington refineries, which *does* cross the border and is worth
roughly 240 Mb/d. The CER does not publish that spur's capacity in
text, and the figure reached only search-summary tier — so the M56 rule
holds and it stays out. The omission makes this ceiling **conservative
by about 6%**, on a lane running at 35%, so it changes no answer.

### The recollection was roughly right, and its endpoints were right

4.0 against a sourced 4.121 — 3% low, and **it did not make the port
error**: 4.0 is well below the 5.22 total takeaway that the mistake
would have produced. That is now three remembered pipeline ceilings
in a row (BTC, and this) whose endpoints were sound.

### What it moved: nothing again

Total system cost **36,335.4518 → 36,335.4518 (+0.0000)**, and the
snapshot diff reports "no change" for flows, monthly flows, unmet,
stock, determinate prices, shortages, production used and utilizations.
Raising a ceiling on a lane at 35% cannot move anything. Only the
provenance census moved: recollection **78 → 77**.

**An instrument limitation observed while checking that**: the snapshot
diff's `capacities` map is built from the utilizations record, which
covers CHOKEPOINTS only — so an EDGE ceiling change is invisible to it
by construction and shows up only in the dataset hash and the census.
That is pre-existing scope, not a defect introduced here, and it did
not hide anything across M58.5–M58.8 because the *flow consequences* of
those ceilings were tracked in full. Recorded because three of the four
milestones in this sequence changed an edge ceiling, and someone
reading "capacities: no change" should know what it does and does not
cover.

### THE PIPELINE LEDGER, CLOSED

| lane | flow / ceiling | tier |
|---|---:|---|
| russia__china__pipe | 30.000 / 30.000 SATURATED | `gem_espo_2026` |
| caspian__china__pipe | 17.500 / 17.500 SATURATED | `kaztransoil_2026` |
| russia__europe_nw__pipe | 49.800 / 49.800 SATURATED | `gem_druzhba_2026` |
| caspian__turkey__pipe | 36.578 / 59.754 (61.2%) | `azmoe_btc_2026` |
| canada__united_states__pipe | 70.804 / 205.207 (34.5%) | `cer_pipelines_2026` |
| russia__ukraine__pipe | 5.066 / 16.700 (30.3%) | `gem_druzhba_2026` |
| uae__oman__pipe | 7.556 / 89.632 (8.4%) | `eia_hormuz` |

**Zero recollection pipeline ceilings remain.** Every ceiling in the
model's pipeline network is now a published figure, and the three that
bind the baseline are sourced from an operator, a research database and
a research database respectively. Recollection leaves across the
dataset: **83 at M56 → 77**.

### The sequence's base rate, and what it is actually evidence for

Four remembered ceilings examined, each promoted by the same
diagnostic:

| ceiling | verdict | error |
|---|---|---|
| ESPO (Russia→China) | **badly wrong** | 2.7× — the trunk, not the branch |
| Druzhba/Baltic (Russia→Europe) | **badly wrong** | 1.5× — a tanker terminal folded in |
| BTC (Caspian→Türkiye) | right | none |
| Canada→US aggregate | roughly right | 3% low |

**Two of four badly wrong, and both failed the same way**: a
pipeline-to-port counted as a pipeline-to-destination. The other two
had sound endpoints and needed only a tier.

The reusable rule is not "remembered figures are wrong". It is
**check the endpoint before the number**, and specifically: *is the
port at the end of this pipe in the DESTINATION country or the
ORIGIN's?* Kozmino and Primorsk are Russian, and both ceilings that
included them were inflated. Ceyhan is Turkish and BTC was fine.
Westridge is Canadian, and the recollection that correctly left it out
was fine too.

### What is still missing, unchanged by any of this

The five **uncapped overland lanes** are untouched and remain the
larger gap: M56 measured them at ~3.5× the pipeline ceilings' worth,
and no throughput figure has been retrieved for any of them. This
sequence changed which ceilings are *sourced*, not which are *missing*.


## M58.9 — the overland lanes: one capped of five, and what that taught (2026-09-07)

The five overland lanes have carried no capacity since M13, and M56's
absent-ceiling probe measured them at ~3.5× the six pipeline ceilings
put together. M58.5–M58.8 sourced every pipeline ceiling, which made
this gap **worse rather than better**: an uncapped rail corridor beside
a capped pipe is an infinite bypass around it.

**One of the five is now capped. The result is not the improvement the
job implied, and the reason is worth more than the cap.**

### THE ONE THAT LANDED

`caspian__china` (Kazakhstan → China, rail) is capped at **28.0 Mt/yr**
from `timesca_kz_rail_2026`, fetched and read directly: the
Dostyk–Alashankou junction has a "current capacity of 20 million tons
annually", and "Together with Dostyk, the two stations handle 28
million tons annually".

It binds immediately and exactly — the lane was carrying **48.5 Mt of
crude and grain alone**, against a corridor whose entire rail freight of
**all commodities** is 28 Mt. The model was moving more of two
commodities over that corridor than it physically moves of everything.

### AND THE CARGO WENT STRAIGHT ONTO THE NEXT UNCAPPED LANE

| lane | before | after |
|---|---:|---:|
| caspian__china (now capped) | 36.581 | **16.083** crude (28.000 with grain) |
| **caspian__europe_med (uncapped)** | **0.000** | **20.498** |
| qatar__china | 39.149 | 52.928 |
| qatar__europe_med | 14.251 | 0.472 |

Every tonne squeezed off the Kazakhstan–China corridor reappeared on the
Caspian → Mediterranean overland lane, which has no ceiling. The bill
moved 20.69, all freight.

**So the implausibility MOVED rather than reduced.** Before: 36.6 Mt of
crude on a corridor that moves 28 Mt of everything. After: 20.5 Mt of
crude on the Middle Corridor, which moved about 5 Mt of all cargo in
2025 and 1.7 Mt of oil. The model is not more accurate overall — it is
wrong in a different place, with a sourced ceiling where there was none
and the next problem made visible instead of latent.

**This is M56's finding one level up.** M56 established that you cannot
make a pipeline ceiling bite while its overland twin has none. M58.9
establishes the same about the overland lanes among themselves: **they
have to be capped as a SET or the uncapped ones absorb the overflow.**

### WHY ONLY ONE — the rule held, four times over

Corridor figures were found for all five. Only Kazakhstan–China's
survived a direct fetch. The rule this project has applied four times
running is that a ceiling is not set from a search summary, and it was
not relaxed here:

| lane | what was found | tier | carried? |
|---|---|---|---|
| caspian__china | Dostyk 20 Mt, +Altynkol 28 Mt | **direct fetch** | **yes** |
| caspian__europe_med | Middle Corridor ~5.2 Mt (2025), BTK rail 5 Mt | search summary | no |
| caspian__turkey | BTK railway 5 Mt | search summary | no |
| russia__china | Zabaikalsk ~8.6 Mt in 5 months, Grodekovo 3.7 Mt | search summary | no |
| canada__united_states | WCSB crude rail loading 1.2 MMb/d (CER, **direct**) | wrong subject | no |

The Canada–US case is the interesting refusal: the CER figure is a
**government primary source, fetched directly** — but it is the capacity
to load CRUDE onto rail, and that lane's traffic is **grain** (28.0 Mt
of it). A perfectly sourced number for the wrong commodity is not a
ceiling for this lane. No Canada–US grain-by-rail capacity was found.

Failed fetches recorded so they are not repeated: `railfreight.com`
(403, twice), `portseurope.com` (403), Kazakhstan Temir Zholy (403).

### THE SHARE PROBLEM, stated and not solved

A rail corridor's capacity covers **all** freight — containers, ore,
metals, coal — and this model carries three commodities. M8 met exactly
this at the chokepoints and answered it with `capacity_real ×
modelled_share`, the share argued per chokepoint in these notes.

**No sourced commodity split was found for any of these corridors**, so
the share here is **1.0**: the ceiling lets crude and grain use the
whole corridor. That **overstates** their access — reality moves Kazakh
crude to China by pipeline, not rail — and the overstatement is written
at the edge rather than hidden. It is still an enormous improvement on
infinity. Narrowing it is a curation decision for the human, exactly as
M8's shares were.

### Where this leaves the overland lanes

| lane | flow | ceiling |
|---|---:|---|
| caspian__china | 28.000 | **28.000 SATURATED** (`timesca_kz_rail_2026`) |
| canada__united_states | 27.997 | UNCAPPED |
| russia__china | 27.811 | UNCAPPED |
| caspian__europe_med | **20.498** | UNCAPPED |
| caspian__turkey | 0.000 | UNCAPPED |

**One of five. The system is not bounded, and the single ceiling
achieves less than it appears to** — which is the honest verdict on
this milestone and the reason the remaining four are logged as an open
problem rather than a deferral.


### M58.9 REVERTED (2026-09-08) — the human's call, and it was the right one

The cap above is **out of the dataset**. `caspian__china` is uncapped
again, `data/world.json` is byte-identical to its M58.8 state (zero
numeric leaves differing), the four pins are back to their M58.8 values,
and the fixture is re-frozen at **36,335.4518**.

**Why reverting beats keeping it.** M58.9 shipped the partial cap on the
argument that the 28 Mt figure is sourced and correct, so removing
correct information because other information is missing would be worse.
That argument was wrong, and the reason is that a ceiling is not a fact
sitting on its own — **it is a constraint whose effect is decided by
what sits beside it.** With four neighbours uncapped, the sourced
ceiling did not bound the system; it relocated 20.5 Mt of crude onto the
Middle Corridor, a route that moves about 5 Mt of everything. The
dataset then asserted a flow no source supports, in its own undisturbed
baseline, and every backtest measured against it.

A partial cap is not a partial fix. It is a different error, and one
this project would have had to carry through every scenario until the
set was completed.

**What survives the revert**, because it cost real work and is all still
true:

* the sourced figure — Dostyk-Alashankou 20 Mt/yr, with Khorgos-Altynkol
  28 Mt/yr combined — held in `OVERLAND_CAPACITY`'s comment in
  `tools/build_world.py`, wired into nothing, ready for the pass that
  completes the set;
* the measurement that made the case: `caspian__china` carries **48.5 Mt
  of crude and grain against a corridor that moves 28 Mt of
  everything** — the lane is physically impossible and remains so;
* **the structural finding**, which is the real deliverable and is
  unaffected by the revert: *the overland lanes must be capped as a SET,
  because an uncapped neighbour absorbs whatever a capped one sheds* —
  M56's pipeline-versus-overland-twin result, one level up;
* the share problem: a corridor capacity covers all freight, no sourced
  commodity split was found, and M8's `capacity_real × modelled_share`
  is the pattern that would answer it;
* the failed hunts, so they are not repeated — `railfreight.com` (403,
  twice), `portseurope.com` (403), Kazakhstan Temir Zholy (403) — and
  the near-miss worth remembering: the CER's directly-fetched 1.2 MMb/d
  is **crude** rail loading capacity, and `canada__united_states` carries
  **grain**, so a perfectly sourced number can still be the wrong
  number.

**The standing position on the overland lanes is therefore unchanged
from M56**: five uncapped lanes, measured at ~3.5× the pipeline
ceilings' worth, and the largest known gap in the dataset. What closes
it is one milestone that sources all five and re-baselines once — not
five milestones that each move the problem along by one lane.


## M59 — the overland lanes, capped as a set (2026-09-08)

M58.9 capped one overland lane of five and every displaced tonne went
onto an uncapped neighbour; the human reverted it with the instruction
*"until you can source the rest"*. This is the rest. **All five overland
lanes now carry a ceiling, every figure was fetched and read directly,
and the tier of each is stated on the edge.** Twelve ceilings — seven
pipelines and five overland corridors — now bound the model's overland
network, and not one of them is a recollection.

### What landed, lane by lane

| lane | ceiling | what it is | tier |
|---|---:|---|---|
| caspian__china | **28.0** | Dostyk–Alashankou (20) + Khorgos–Altynkol, all freight | named publication, direct (`timesca_kz_rail_2026`) |
| caspian__turkey | **5.0** | Baku–Tbilisi–Kars after the 2024 rebuild, all freight | **government**, direct (`aztransit_rail_2026`) |
| caspian__europe_med | **37.3** | Georgian Railway "around 30" + Baku–Supsa pipeline 7.3 | **government agency + ministry**, direct (`investingeorgia_2026`, `azmoe_supsa_2026`) |
| russia__china | **43.9** | rail through the Sino-Russian crossings and Mongolia, 2023 observed | trade press reporting RZD, direct (`intermodalnews_rzd_2024`) |
| canada__united_states | **98.65** | crude rail loading 59.75 + 2025 grain rail loadings 38.9 | **regulator + statistical agency**, direct (`cer_crude_rail_2018`, `statcan_rail_2025`) |

Three of five at government tier; the other two are named publications
consulted directly, not search summaries. The rule that kept four lanes
uncapped at M58.9 — a ceiling is not set from a search summary — held,
and the hunt simply went further this time.

### The port trap, in a rail costume — and the subject trap beside it

Two figures were found and **refused** on the way to these five, and
both are the kind of refusal the pipeline milestones taught.

**Russian Railways carried 174 Mt "on connections with China" in
2024** (Interfax, fetched directly). It is the operator's own figure and
it is the wrong one: RZD's own Q1 release says it counts traffic
"through our railway border crossings **and ports**" — so it includes
crude and coal railed to Kozmino, Vostochny and Nakhodka that then
**sail** to China. That is exactly the ESPO-trunk error of M58.5, wearing
a railway uniform. The figure carried is instead **43.9 Mt through the
border crossings** (2023), a quarter of it.

**The Canada Energy Regulator's 1.2 million b/d of crude rail loading
capacity** is a government primary source, fetched directly — and the
lane it would cap carries **grain**. M58.9 refused it for that reason.
M59 uses it correctly: as the crude half of a **commodity-matched**
ceiling, paired with Statistics Canada's 2025 grain rail loadings (wheat
31.1 + other cereals 7.8). This is the one lane where the ceiling is
built from the commodities the model actually carries, so the share
problem below does not arise on it.

### The share problem, stated on four edges and absent from one

A rail corridor's capacity covers all freight — containers, ore, coal —
and this model carries three commodities. M8 met exactly this at the
chokepoints and answered it with `capacity_real × modelled_share`, the
share argued per chokepoint. **No sourced commodity split was found for
any corridor**, so four of the five ceilings carry share 1.0: crude and
grain may use the entire corridor, which overstates their access, and
the edge note says so. Reality moves Kazakh crude to China by pipeline,
not rail; the model may now put 16 Mt of it on the rail beside the pipe,
because the ceiling permits it. Narrowing the shares is a curation
decision for the human, exactly as M8's were.

### What it moved

| | before | after |
|---|---:|---:|
| bill | 36,335.4518 | **36,356.2599** (+20.8081, +0.057%) |
| carrying charge | 24,048.1100 | 24,048.8945 (+0.7845) |
| freight | 12,287.3418 | 12,307.3654 (+20.0236) |
| unmet demand | 0 | 0 |
| chokepoints saturated | none | none |

Nine lanes moved, 41.3 Mt rerouted. The small carry move is the grain
silo's timing shifting by a tenth of a tonne as the Canada–China and
Caspian–China grain flows re-sort; it is real and it is negligible.

| overland lane | before | after | ceiling | used |
|---|---:|---:|---:|---:|
| caspian__china | 48.498 | **28.000** | 28.0 | **100.0% — binds** |
| caspian__europe_med | 0.000 | **20.598** | 37.3 | 55.2% |
| russia__china | 27.811 | 27.811 | 43.9 | 63.4% |
| canada__united_states | 24.718 | 24.618 | 98.65 | 25.0% |
| caspian__turkey | 0.000 | 0.000 | 5.0 | 0.0% |

### THE SAME FLOWS AS M58.9 — AND A DIFFERENT CLAIM

The honest reading starts with what did not change. The bill, the
reroute and the lane the overflow lands on are **the same as at
M58.9**: 20.6 Mt of Caspian crude leaves the Kazakhstan–China rail
corridor and goes west through Georgia to the Mediterranean instead.
Capping the set did not send the cargo somewhere new.

What changed is **what the dataset asserts about that flow**. At M58.9
it sat on a lane with no ceiling, so the dataset claimed a corridor
could carry anything at all, and the revert was right to call that a
different error rather than a partial fix. Now it sits at **55% of a
sourced 37.3 Mt** — Georgian Railway's stated capacity plus a ministry
figure for Baku–Supsa — and every lane it could have spilled onto
instead is bounded too. The system is bounded. Whether 20.6 Mt of
Caspian crude *would* transit Georgia is an economics question the LP
answers by cost; whether it *could* is a physics question the dataset
now answers with a source.

**The lane that binds is the one that was physically impossible.**
`caspian__china` wanted 48.5 Mt of crude and grain through a corridor
that moves 28 Mt of everything. It now moves 16.0 of crude and 12.0 of
grain, exactly at its ceiling — and the pipeline beside it
(`caspian__china__pipe`, 17.5) is saturated too, so the Kazakhstan–China
border is now a binding constraint in both of its modes, both sourced.

### The honest limits

* **`caspian__china` is likely stale on the low side.** The 28 Mt was
  fetched directly; reporting since puts 2025 volume at ~32 Mt and a
  December-2025 Dostyk upgrade at +40%, but neither of those survived a
  direct fetch (railfreight.com 403, Kazakhstan Temir Zholy 403). A
  ceiling that binds at 28 when the corridor may do 36 over-constrains
  the model by up to a quarter on that lane. It is the direction the
  rule forces — carry what was fetched — and it is written on the edge.
* **`russia__china` is conservative the other way.** 43.9 Mt is the
  2023 *observed* total, not a capacity; the Amur bridge alone is
  designed for 20 Mt/yr (TASS, fetched) and moved 3 Mt that year, and
  2024 traffic ran ~8% higher. The true ceiling is well above 43.9. The
  lane runs at 63%, so this changes no answer.
* **"Around 30" for Georgian Railway is approximate**, and a
  search-tier figure puts the binding rail section at 27. Baku–Supsa
  was reported idle from spring 2022 to June 2026 — for the baseline
  year it was physically present and commercially shut; the ceiling
  carries physical capacity and lets the LP decide.
* **Canada's grain figure is loadings to *all* destinations.** Most
  Canadian grain rails to Vancouver and Thunder Bay for export by sea;
  US imports of Canadian wheat run ~2–3 Mt/yr. The 38.9 Mt bounds the
  US-bound share very generously, and the lane runs at 25%.

### Failed hunts, recorded so they are not repeated

`railfreight.com` (403, twice); `portseurope.com` (403); Kazakhstan
Temir Zholy (403); Azerbaijan Railways' BTK page (403); International
Railway Journal (403, twice); the Bureau of Transportation Statistics —
newsroom, annual report, modal profiles and the data API (403, four
times); Transport Canada (403); Canada's Library of Parliament (403);
UNESCAP's Georgian Railway deck (403); the Logistics Cluster's Georgia
and Azerbaijan assessments (JavaScript-rendered, empty to a fetch); the
Caspian Policy Center's 2026 Middle Corridor PDF (404); China Railway's
Manzhouli page (connection reset, twice); Railway Gazette (403);
Georgian Railway's own site (reachable, carries no capacity figure).

### The pins that moved, and one that moved back

Six pins moved by the ceilings' own arithmetic (Suez freight +12.4, the
2022 bill +20.8, the M3.5 dual split with its sum still **983.2133 for
the seventh dataset**), plus the foresight test above. One documentary
pin moved *back*: at M58.5 the 2022 release displaced **kuwait** hardest
(−15.487), after the ESPO ceiling sent Russian crude west; now that
20.6 Mt of Caspian crude reaches europe_med through Georgia, the Gulf
suppliers re-sort at Europe's margin — iraq −1.527 → **−8.325**, kuwait
out of the top four, and **russia enters at −6.300**, its crude now
competing at that margin — so the barrel the release stands in for is
Iraq's once more, as it was at M25. Displaced equals drawn exactly,
24.5566, on both worlds. Which producer sits at the margin is the
documentary half of that test and moves whenever Europe's supply mix
does; the identity is the invariant, and it has not moved once.

### The endpoint test, now a rule with three confirmations

M58.5 found a pipeline-to-port counted as pipeline-to-destination
(ESPO to Kozmino). M58.6 found it again (Baltic system to Primorsk).
M58.8 avoided it (Trans Mountain to Westridge). M59 found it a third
time in a different mode — rail-to-port inside RZD's headline figure —
and avoided it. **Before taking a corridor's capacity, ask where the
corridor ends, and whether that endpoint is in the destination country
or a port in the origin's.** Three of the six remembered or headline
figures examined across M58.5–M59 failed that test, and every one of
them overstated capacity toward a customer reality serves by sea.

### A clean finding moved, and the probe says why: 2022's knowledge-insensitivity

M36's cleanest result was that the 2022 embargo is knowledge-insensitive
**to the digit** — a no-scarcity event gives the early months nothing
worth doing, and `value_of_foresight_cost` read 0.0000 at every
milestone since. At M59 it reads **0.0578**. Far above tie-break noise
(1e-10), so it was chased rather than waved through.

The probe (`m59_foresight_probe.py`) solves the 2022 scenario with full
foresight and with the sourced March announcement, on the pre-M59 and
M59 worlds:

| | pre-M59 | M59 |
|---|---:|---:|
| value of foresight, cost | **0.0000** | **0.0578** |
| overland lane-months at ceiling (either plan) | 0 | **33** |
| cells where the two plans differ | 0 | **3** |

Before the ceilings the two plans were *identical, cell for cell*.
After them, `caspian__china` binds in every month and
`canada__united_states` binds in month 1 — a seasonal grain spike hits
its 98.65 Mt/yr ceiling — and the plans differ in exactly three cells,
all grain: Canada–US in months 2 and 4 and Russia–China in month 2,
2.97 Mt annualised swapped between two near-tied grain routes. The
announcement date resolves that near-tie differently. 0.0578 on a
37,430 bill is what the difference costs.

**The substance of M36 survives, and the test now asserts it
directly**: unmet demand is zero under both calendars and the reserve
draws the identical volume on the identical schedule. A no-scarcity
event still gives foresight nothing to do *with the reserve*. What is
new is that a binding rail ceiling puts a tiny price on grain *timing*
— a fact about the ceilings, not about the embargo. The direction test
is re-pinned to the measured 0.0578 and gains three assertions that the
reserve's own behaviour is unmoved.

### What the instruments moved, pre-M59 → M59

| instrument / figure | before | after | |
|---|---:|---:|---|
| 2022: share of authorisation drawn | 1.0000 | 1.0000 | held |
| 2022: peak draw month | 3 | 3 | held |
| 2026: storage erases share of twin gap | 1.0000 | 1.0000 | held |
| 2026: strait total, contested window | 81.3273 | 81.3273 | held |
| 2026: LNG through strait, in window | -0.6438 | -0.6438 | held |
| 2026: months the reserve drew | 4 | 4 | held |
| seasons: grain trough month | 8 | 8 | held |
| seasons: amplitude ratio | 1.0878 | 1.0878 | held |
| seasons: window sweep spread | 48.3160 | 48.3160 | held |
| foresight: value of foresight, unmet | 31.5939 | 31.5939 | held |
| foresight: 2022 knowledge-sensitivity | 0.0000 | 0.0578 | **moved** |
| fear: implied p (midpoint) | 0.1736 | 0.1736 | held |
| fear: seam gain == unmet erased | 31.5940 | 31.5940 | held |
| mandate: korea's level | 1.1281 | 1.1281 | held |
| mandate: months at floor | 11 | 11 | held |
| mandate: cost of the mandate | 89.8595 | 89.8595 | held |
| rolling: hazard, arithmetic prediction | 0.0569 | 0.0569 | held |
| rolling: held Mt, month 2 | 4.3290 | 4.3290 | held |

**17 held, 1 moved.** The overland ceilings reroute 41 Mt of
crude between Kazakhstan, Georgia, Qatar and China and touch nothing
the backtests measure directly. Every identity, floor and trough held.
The one row that moved is 2022's knowledge-sensitivity, 0.0000 -> 0.0578,
chased and explained in the section above: a rail ceiling's price on
grain timing, with the reserve's own behaviour unmoved.

---

## M60 — the location failure on trial: four candidates, in ascending order of cost (2026-09-13)

`tools/m60_probe.py`, `snapshots/location_trial.json`. No new data
consulted and nothing in the dataset touched: this is instrumentation.
**Every expectation was written and committed before its number was
read** (the M58 rule), and two of the three were wrong — which is the
design working.

Phase 13 opened on a failure M40 recorded and M48 inherited: no
disruption probability makes the hedged model hold japan's observed
4.803 Mt of LNG (JODI, end-February). The scoping pass reframed it by
reading one figure off `data/world.json` — **japan's tank OPENS the
horizon at 5.313 Mt against a capacity of 8.391**, so the target is
*below* the opening and japan needs to build nothing at all. The
failure is that the tank DRAINS while the world's precaution sits
elsewhere. So the question became "what makes a tonne stay in the tank
that owns it", and four candidate answers went on trial cheapest-first.

### (a) INDETERMINACY — CONFIRMED, and both expectations were wrong

*Expected:* a clearly positive penalty (> 1 cost unit), eliminating (a)
and leaving the location an economic result. And no snap: an epsilon of
carry should move almost nothing, because what differs between these
tanks is freight and capacity, not carry.

*Measured:* **forcing japan to hold the observed 4.803 Mt through the
seam costs EXACTLY 0.0e+00.** Not small — zero. The free region was
bisected to **5.984 Mt** (costs from 5.986), so the observed target
sits **1.181 Mt inside it**. The world's LNG seam total is **12.537 Mt
under every pin, every level and every nation tried**: japan, china,
south_korea and india all price 1.5 Mt at 0.0e+00, europe_nw at 0.0197.
And a **0.01% carry bump moves china's entire 8.603 Mt holding to
zero** with that total unchanged — the signature of an exact tie, not a
preference.

Under the 4.803 pin japan's path is `[4.803, 4.803, 1.612, 0, ...]`: it
holds through both seam months and draws down in month 3, the event's
first shocked month. **It behaves exactly like a reserve, for nothing,
and the model simply never chooses to.**

Pinning japan's full 8.391 Mt is **INFEASIBLE** — the flat region ends
in physics as well as in cost, because japan opens at 5.313 and cannot
import that fast at any price.

### (b) CURATION ASYMMETRY — REAL BUT NOT BINDING

*Expected:* the quantity survives and the location moves to japan.

*Measured:* with the **ten unsourced empty LNG tanks REMOVED** (removed,
not zeroed — M26's arithmetic), leaving only the two stores the dataset
sourced an opening LEVEL for, the seam total is **12.537 against
12.537 — identical.** japan holds 7.185 of it and korea 5.352, for a
penalty of **20.78 on a 38,711 bill (0.05%)**. The 23.008 Mt of
obligation-free tankage decides WHICH tank, never HOW MUCH. That is (a)
again, from the data side.

The asymmetry itself is a real limit of this dataset and is stated as
one: a GIIGNL capacity was sourced for all twelve of the LNG stores
this dataset carries, and JODI opening LEVELS only for japan and korea
(M31), so
**23.008 Mt of tankage has no sourced opening level** and is free to
fill, free to leave empty, and under no year-end obligation.

### (c) FUNGIBILITY — the leak is 100.0%, so the home-discharge rule is INERT

*Expected:* >= 90% of the seam stock sits in tanks that can absorb their
entire holding locally inside the window.

*Measured:* **100.0%.** Every holder can discharge its whole holding
into its own market inside the four-month contested window — china 2.5x
over, india 5.5x, south_korea 13.5x, europe_med 15.4x, brazil 1.3x. A
"discharge only into your own market" rule would bind nothing that
matters. Measured as arithmetic on figures already in the dataset,
which is why it could be answered before a build rather than after one
— and it closed the per-store reload/send-out sourcing hunt the review
pass had attached to that rule **before the hunt was ever run.**

### (d) THE OBJECTIVE — NOT REACHED, by the protocol's own rule

(d) was reserved for the case where (a), (b) and (c) survive. (a) did
not, and its result removes the motive: a competitive equilibrium would
be machinery built to move stock that already moves for nothing.

### The instrument bug, and the rule that caught it

The node sweep first reported south_korea at **−21.64 — a NEGATIVE
penalty**. A pin is a restriction and a restriction cannot make the
world cheaper (the monotonicity invariant), so a negative number could
only be the instrument. It was: the pin OVERWROTE `obligation_level`,
which on korea's store replaced its M54 mandate of 1.1281 and then
released it from month 3 — **suspending national law for ten months and
selling the saving back as a finding.** Fixed by composing with max and
releasing only the added part. **A monotonicity violation inside a probe
is the probe.**

---

## M61 — the retirement, and the determinacy flag it leaves behind (2026-09-13)

`shock.verify_locations`, `tools/m61_locations.py`,
`snapshots/location_determinacy.json`. **No dataset change, no new op
(`VALID_OPS` stays 8), no scorecard regenerated** — M61 withdraws a
claim and arms an instrument, which is what M60's table recommended and
the human chose on 2026-09-13.

### THE WITHDRAWAL

**M40's and M48's "a cost-minimising WORLD planner insures COLLECTIVELY
at whichever tank is cheapest to fill" is WITHDRAWN.** It was never
measured. M60 measured it, and the planner is *indifferent* across the
whole range that matters: pinning japan to the observed level costs
0.0e+00, four separate nations price the same pin at 0.0e+00, and the
world's seam total is 12.537 Mt whichever tanks hold it. **The sentence
was describing M3.5's squared-index tie-break** — a device that makes
the answer reproducible, deliberately, and says nothing whatever about
economics.

What survives and what does not, stated separately because they are
different kinds of statement:

| | status |
|---|---|
| japan's own tanks hold 0.0 at the seam at every p | **SURVIVES** — an observation, re-measured at M57 and M60 |
| "no p can close what p = 1 leaves open" | **SURVIVES** — arithmetic on the curve |
| M40's implied fear, M36's value of foresight, M26's each-channel-erases-its-own-volume identity | **UNAFFECTED** — all are HOW MUCH is stored, and row (b) measured that as identical whichever tanks hold it |
| "…because a world planner insures collectively at the cheapest tank" | **WITHDRAWN** — the explanation, and only the explanation |
| "owned by the central-planner design" | **NARROWED** — the central-planner design is still why nothing forces stock to stay home, but it is not what put the stock where it is; the tie-break did |

The retraction is written into the two generators that produced the
sentence (`tools/m40_fear.py`, `tools/m48_rolling.py`) so a future run
cannot republish it. **The committed scorecards keep their original
wording**, deliberately: `snapshots/fear_scorecard.json` and
`snapshots/rolling_scorecard.json` are dated records of what was
measured and believed at M40 and M48, the way `BUILDLOG.md` is, and
nothing about their NUMBERS moved. Regenerating them would have
recorded a change that was only wording.

### THE FLAG — the M2 discipline, one level up

M2 gave every price a `determinate` flag, for a reason `CLAUDE.md`
states as a standing rule: *printing an indeterminate dual as a price is
exactly the plausible-but-wrong number this project keeps almost
producing.* M60 found the identical error one level up — **not in a
number on screen but in a published finding.** So a stock location now
carries the same discipline, with one difference: a price's cheap flag
asks a structural question, and this one is **measured**.

`shock.verify_locations(world, solution, through=N)` pins each store in
turn — M52's `obligation_level` as a floor through months 1..N, an
`authorize_drawdown` entry releasing it afterwards — and re-solves. Each
store gets a row saying **what kind of answer its level is**, the way a
chokepoint's `capacity_basis` says what kind of ceiling it has:

| basis | meaning | may it be quoted as a finding? |
|---|---|---|
| `physics` | no room to hold more: capacity IS the store's own floor, or the path already sits at the ceiling | **No** — it was never a choice |
| `cost` | there is room, and using it costs money | **Yes** — an economic result |
| `tie` | there is room, and using it is FREE | **No** — the tie-break chose it |

`determinate` is `basis != "tie"`. **A negative penalty RAISES** rather
than being reported: a restriction cannot make the world cheaper, so it
would be the instrument — the rule that caught both M60's bug and this
one's (below). Cost is one solve per store *with headroom* and none for
the rest: 35 stores in 14 s on the real world, cheap enough to run on a
scenario before believing its stock table. `--verify-locations` on the
shock CLI; `bisect=` adds the free-region width on the ties only.

### THE TABLE, and the finding nobody asked for

| world | physics | cost | **tie** |
|---|---|---|---|
| the undisturbed BASELINE, month 1 | 20 | 15 | **0** |
| the 2026 timed shock, at the seam | 20 | 5 | **10** |

Three things worth reading off it.

**1. TWENTY OF THIRTY-FIVE STORES NEVER HAD A CHOICE.** Capacity equals
the opening level on twenty stores, because M24 declined to invent tank
sizes where none was published. The fifteen with room are exactly the
ones a later milestone found a capacity for: the SPR (M24's sourced 714
Mbbl), the US grain silo (M31's observed Dec-1 peak), india's crude
strategic reserve, and all twelve LNG tanks (M31's GIIGNL capacities).
Everything else is forced by curation, and nothing about a planner's
preferences can be read off any of it. That is a limit of the dataset
stated as one — and it is the honest denominator for every stock claim
this project has made.

**2. THE UNDISTURBED BASELINE HAS NO TIES AT ALL.** Every one of the
fifteen stores with headroom reads `cost` there, and the reason is
M23's: in a flat world with perfect foresight and a positive carrying
cost, holding a tonne costs money, so every level is pinned from above.
**The indeterminacy is a property of the SHOCKED world** — where the
world wants to pre-build anyway and only the location is free. Which is
precisely the state M40's and M48's retired claim was made about.

**3. 17.008 Mt ACROSS TEN TANKS IS FREE TO SIT ANYWHERE IN ITS RANGE**
at the 2026 seam, all of it LNG, japan's and korea's included. The five
that are genuinely cost-pinned there are the US SPR, US grain, brazil's
LNG, india's crude and china's LNG — so M26's SPR-headroom pre-build
and M25's reserve behaviour are `cost`-basis results and stand as
findings. The LNG location never was one.

### The reduction proof, and the bug this one had of its own

The general instrument must reproduce the one-off probe it was built
from. On japan's tank at the seam it reads a free edge of **5.98377 Mt**
against M60's hand bisection's **5.98391** — a gap of **1.4e-04 Mt,
inside the instrument's own stated resolution of 2.0e-03**.

And it had the same class of bug M60 had, one step further out.
**M60's pin releases `level - obligation_level`, which is correct for a
CYCLE store — whose floor IS its obligation — and wrong for a FLOOR
store with a positive opening level**, because `Store.floor_in` composes
opening and obligation by MAX: the release hands back more than it took,
and the store spends the months after the window *below* its curated
opening. Measured on the US SPR, the naive pin priced that question at
**−1,068.51** — a restriction making the world a thousand units
cheaper. The corrected pin, which computes the release from the composed
floor, prices the same question at **+7.54**. M60 never hit it because
it only ever pinned cycle stores and floor stores opening at zero;
a sweep over all 35 hits it immediately.
`test_a_location_pin_restores_the_stores_composed_floor` checks the
floor month by month rather than the cost, so it says *why* rather than
only that something is wrong.

### A count this measurement corrected: TWELVE LNG stores, not thirteen

Sweeping every store meant counting them, and the count does not match
the record. **The dataset holds 12 LNG stores, and has since M31's own
commit** (checked against `8e3aa7d:data/world.json`). M31's section
above says "Thirteen importer nodes", `CLAUDE.md` said "13 importers",
and M60's probe describes "all thirteen LNG stores" — all three are off
by one, and the carry figure those sentences carry is right: **207.05/t-yr
identical across all 12.**

**The missing importer is `argentina`**, which consumes 0.7495 Mt/yr of
LNG and has NO tank at all — 13 LNG consumers, 12 LNG stores. Nothing in
the model is wrong: argentina simply cannot store LNG, exactly as
`north_africa` could not before M31. What was wrong is a published count,
which is the class of error this document exists to catch, so it is
corrected here and dated rather than quietly patched into the M31
section. `CLAUDE.md` is corrected because it is read every session;
M60's probe text is left as the dated record of what M60 believed, and
`BUILDLOG.md` likewise.

**Whether argentina should have a tank is a DATA question, not this
milestone's** — it needs a GIIGNL capacity and a stated opening level,
at the M50/M56 standard. Logged for the next data round.

### The rule this leaves behind

**A stock location may be quoted as a finding only when its basis is
`cost`.** `tie` means M3.5's tie-break chose it; `physics` means M24's
curation did. Neither is evidence about what a cost-minimising planner
prefers, and the flag exists so that the next such sentence has to
carry its penalty with it.

---

## M62 — japan's tank retried, and THE POOLING PREMIUM (2026-09-13)

`tools/m62_ownership.py`,
`snapshots/national_ownership_scorecard.json`. No new data consulted, no
dataset change, no new op. Every expectation was written and committed
before its number was read (the M58 rule) and **two of the six were
wrong**, one of them instructively.

**THE SPEC CHANGED SHAPE, and that is recorded rather than worked
around.** Phase 13's kickoff asks M62 for "M40's extraction re-run under
the surviving world". It was written before M60 measured the location as
a tie, and M61 was outcome (a) — a retirement and a flag — so it changed
NO world and a full re-run would return M58.6's numbers by construction.
M62 therefore does a cheap **spot confirmation** instead (one hedged
solve at the implied fear), and spends its solving on the number the
spec called the phase's quotable headline.

### THE CONFIRMATION, and a stale constant it turned up

At the implied fear **p = 0.17358** the world holds **4.4414 Mt** of LNG
at the seam against the committed scorecard's 4.441, and japan's own
tanks hold **0.0000** against its 0.0. Both agree. japan is still
**4.803 Mt short of its own observed level** — the failure Phase 8
recorded, which this phase explains rather than fixes.

Reading the implied p turned up a **stale hardcoded constant**:
`tools/m60_probe.py` carried `IMPLIED_P = 0.17437`, labelled as M57's
re-extraction, and M58.5 and M58.6 had since moved the scorecard to
0.17124 and then 0.17358 without touching it. M60's headline never used
it (the pin that matters is a FORESIGHT pin, measured at exactly
0.0e+00), so the finding is unaffected; its secondary hedged row was
measured at a fear 0.0008 too high. Fixed by **reading the value from
the scorecard instead of hardcoding it** — the same class of staleness
as `leverage_census.json`, and the structural answer is the same one:
state lives in the repo.

### THE POOLING PREMIUM: 514.76, AND IT IS A SUPPLY COST

**The twin, defined before it was measured.** "Every nation holds its
own reserve" means **equal months of cover**: nation *i* holds
`S × (its LNG demand / world LNG demand)`, with the world total `S` held
fixed so the measurement is of OWNERSHIP and not of quantity. Pro-rata
by consumption *is* equal cover, and `days_of_cover` is the shape M52's
obligations already have in this dataset, so the twin needed no new
data. A **seam-window pin** (M61's `_pin_store`, chained), so the
duration is held fixed too.

| term | premium |
|---|---|
| **SHORTAGE** | **+625.77** |
| carry | +118.58 |
| freight | −39.92 |
| relay | −189.68 |
| **total** | **+514.76**  (1.33% of the bill) |

The four terms reconstruct the objective to **6.8e-13**, and the closure
is asserted rather than trusted: a split that does not close is not the
solver's and is refused instead of published.

**So letting every nation hold its own reserve is CHEAPER TO MOVE.**
Freight and relay together fall by 229.60, and the saving is mostly
**relay** — transshipment drops from 2,268 to 2,078 Mt — because pooling
concentrates stock in china's spare tanks and then relays it out, while
equal cover stores it where it is consumed. My expectation said the
premium would be "low tens of cost units, the same order as M60 row
(b)'s 20.78". It is 25× that, and for a reason I did not predict.

**What national ownership costs is SUPPLY.** A national reserve
obligation is a FLOOR — `days_of_cover` says "hold at least", never
"hold exactly", which is what M52's `obligation` already is — so the
national world ends up holding **2.0652 Mt more** than the pool chose
to, and:

> **EXTRA STOCK HELD == DEMAND NOT SERVED, tonne for tonne** — gap
> **8.9e-16 Mt**. M26 measured that each storage channel erases exactly
> its own volume of unmet demand; on the ownership axis the same
> identity runs **backwards**. Stock forced into a tank nobody wanted it
> in is demand that is never met.

Those tonnes price at **303.01/t**, which is exactly the dataset's
`switchable` LNG tranche (india/china/japan/korea; the `captive core` is
613.76). So it is the **cheapest-to-lose buyers** who go without — M17's
mechanism choosing, not a flat penalty.

**THE HEADLINE IS A LOWER BOUND, BY CONSTRUCTION.** Holding the total
*exactly* would need each nation capped at its share as well as floored
at it, and floors-plus-caps is a subset of floors-only, so the
fixed-total premium can only be larger. It also cannot be solved here,
for a reason worth reporting on its own (below).

### THE FRONTIER: above 10.13 Mt, equal cover is IMPOSSIBLE, not dear

**S\* = 10.1286 Mt**, binding first on **europe_nw**, which takes 20.0%
of world LNG demand against a 2.029 Mt tank — because M31 could source
only Europe's STRATEGIC layer (the M24 caveat, half-closed). Above S\*
the pro-rata share of at least one nation exceeds its tankage, and the
twin stops being expensive and becomes infeasible.

The two totals this model actually produces sit on either side:

| world | seam LNG held | equal cover |
|---|---|---|
| the implied fear, p = 0.17358 | 4.441 Mt | **FEASIBLE** |
| perfect foresight of the event | 12.537 Mt | **IMPOSSIBLE** |

**At the stock a frightened world chooses to hold, every nation can
carry its own share; at the stock a world with foresight holds, it
cannot.** World LNG tankage (37.665 Mt) is distributed very unlike world
LNG demand. This was the one expectation written as a prediction with a
band — "S\* between 8 and 12, below the plateau and above the implied
fear's total" — and it landed.

### WHY THE FIXED-TOTAL TWIN CANNOT BE BUILT, and what that reveals

Capping japan and korea at their equal-cover shares is **infeasible**:
both are CYCLE stores that must close the year at their sourced JODI
openings, and those openings exceed their shares.

| node | closes the year at | equal-cover share | ratio |
|---|---|---|---|
| japan | 5.313 Mt | 2.209 Mt | **2.41×** |
| south_korea | 4.903 Mt | 1.584 Mt | **3.10×** |

**The two nations whose opening levels this project actually SOURCED are
the two that already hold far MORE than equal cover, while the ten whose
levels were never sourced hold nothing.** That is the quantitative shape
of the curation asymmetry M60 row (b) found and called real-but-not-
binding — and it is why the exact twin is blocked by the dataset rather
than by the model.

### JAPAN'S TANK: THE RIGHT PLACE ON FREIGHT, THE WRONG PLACE ON RENT

M40 published a table of where the fear sits at the implied p. M62
re-read it by forcing **1.5 Mt** into each nation in turn — M60's own
node-sweep volume, so the foresight and fear axes compare — and the
result was not the one expected.

**The expectation was wrong in kind, not in degree.** It said every row
would read as a tie. But the hedged path only allows an **all-year**
floor (`shock._head_world` asserts the baseline world carries no
authorizations, and M61's pin releases its floor with an
`authorize_drawdown` entry), and an all-year floor buys eleven months of
rent nobody asked for: **carry is 90–100% of every penalty in the
table.** M60 measured the same swamping (459.84 of 498.43). This
instrument cannot deliver M61's tie/cost verdict, and saying so is the
honest result. **The clean flag verdict is the foresight one, already
committed at M61** in `snapshots/location_determinacy.json`: ten of
twelve LNG tanks tied at the seam, japan among them.

What the row DOES establish was not predicted. For **japan** the
non-carry remainder is **−9.09** and for **south_korea −3.71**: putting
stock in the tank that owns it **saves** freight and relay. Every other
nation's is positive.

> Put beside M60 (the location is a TIE, penalty 0.0e+00) and M61 (ten
> of twelve tanks indeterminate), **M40's observation finally has a
> mechanism under it.** The model leaves japan empty *not* because japan
> is a poor place to store — it is a good one — and *not* because some
> cheaper tank wins the cargo. It leaves japan empty because nothing in
> a riskless model will pay the cryogenic rent. **Fear buys the QUANTITY
> and never the ADDRESS.**

### Sensitivity

| case | premium | vs base |
|---|---|---|
| base | 514.76 | — |
| LNG carry +20% | 540.45 | +25.69 |
| LNG carry −20% | 489.08 | −25.69 |
| window −1 month | 517.41 | +2.65 |
| window +1 month | 506.64 | −8.12 |

Every case keeps the premium positive and the frontier at 10.129. The
carry sensitivity is **exactly its own carry component** — ±20% of
118.58 is ±23.7 against a measured ±25.7 — which is an internal
consistency check falling out for free. My expectation said the premium
"scales with carry"; it scales with the **quarter of it** that is carry,
because the rest is shortage, and shortage does not care what a tank
costs. Window ±1 month barely moves it, as predicted: the seam prices
the event's ONSET (M40's finding, holding on a new quantity).

**THE HONESTY CLAUSE, on every output.** The pooling premium is
**model- and event-conditional**, exactly as the implied fear is. It is
what equal national cover costs *this* 31-node world under *this* frozen
event at *this* implied p, with tank capacities sourced where they could
be and equal to the opening level where they could not. It is **not** an
estimate of what pooling would cost in the world, and it is never
written into the dataset as fact.

### What Phase 13 closed, and what it did not

**Closed.** The M40/M48 "held where tanks are cheapest" explanation,
withdrawn at M61 with the measurement that killed it and a direction
test armed so it cannot silently return. The location measured as a TIE
(M60). Stock locations now carrying a determinacy basis the way prices
carry `determinate` (M61). The home-discharge rule retired INERT before
it was built (M60 row (c): the leak is 100.0%). And the pooling premium,
which this project had never had, with its twin named and its band.

**Not closed, and stated as such.** japan's observed 4.803 Mt is still
not reproduced at any p — and the phase now says why it *cannot* be: the
location is free, freight even favours home, and only rent decides.
Holding stock where it is owned needs national ownership as a
**constraint** rather than as a preference, which is a different model.
The fixed-total premium stays blocked by the sourced cycle openings. The
rolling-fear gap (M40/M48) is untouched. And `argentina` still has
0.7495 Mt/yr of LNG consumption and no tank — a DATA item at the M50/M56
standard, logged at M61 and still open.

---

## M62.5 — the live drive, and the third stale figure (2026-09-13)

The browser drive M60's stop folded into M62's checkpoint when M63 was
struck. No new data, no dataset change, one correctness fix.

**THE DRIVE PASSED TO THE DIGIT.** `hormuz_2026_timed` loaded from the
console and hedged at the implied fear reported a bill of **37,091.2**
against `national_ownership_scorecard.json`'s `pooled_cost` of
**37091.2245**. The HEDGED stamp printed in the alarm second ink (a
shocked state, so the M42 protected spine is honoured), the
authorisation chip read *"authorise 23.5 Mt from United States "spr",
Mar+"* — M27's AUTHORISE-never-draw rule and M33's month names both
intact — and there were zero console errors across both drives.

**AND IT FOUND A THIRD STALE FIGURE, this one user-facing.** The
console's fear input carried `value="10.3"` with a title calling it *"the
implied fear M40 extracted from Japan's observed winter stocks"* —
hardcoded in the markup at M41, when M40 had just measured 0.10327. M53,
M57, M58.5 and M58.6 then moved it to 0.10229, 0.17437, 0.17124 and
0.17358 **without anyone updating the console**, so for four milestones
the page called 17.4% "10.3%". A **68% relative error** on a number the
page presents as a measurement.

**The fix is the one M49 had already written down and M41 had not
followed.** `mapview.py`'s comment beside `IMPLIED_HAZARD` says it lives
there "because every on-screen number starts life in this file (the M4
rule); M41 hardcoded its 10.3% in the markup, which is the older habit."
So `IMPLIED_FEAR` now sits beside the hazard, **reads
`snapshots/fear_scorecard.json`** rather than restating it, and the
template renders `vm.implied_fear_pct`. Driven again: the input shows
**17.36%** and a hedge at that default reproduces the engine's bill.

M49's own `IMPLIED_HAZARD = 0.05932` was checked against
`rolling_scorecard.json`'s [0.0592578, 0.0592969] and is stale **only in
the fifth decimal** — it displays as 5.93% either way, so it is left
alone and recorded rather than churned.

### THE RULE, and it is this session's most portable finding

> **A figure that was MEASURED belongs to the artifact that measured it,
> and every consumer reads it from there.**

Three occurrences in one session is a pattern, not bad luck:

| where | said | was | caught by |
|---|---|---|---|
| `tools/m60_probe.py` `IMPLIED_P` | 0.17437 | 0.17358 | reading it for M62 |
| `templates/map.html` fear input | 10.3% | 17.36% | the live drive |
| M31 notes / `CLAUDE.md` LNG count | thirteen | twelve | M61's store sweep |

`test_no_measured_figure_is_hardcoded_where_it_can_go_stale` arms the
class: it checks both live copies against the scorecard and **greps the
markup** for `vm.implied_fear_pct`, so a literal cannot creep back onto
the page. Proved to fire by putting M41's 10.3% back. Its message says
to make the consumer read the scorecard rather than re-pin the number —
the fix that stops it firing again.

**The fourth occurrence is logged and still open**:
`snapshots/leverage_census.json` was generated 2026-09-06 against a
baseline bill of 36,296.586 where today's world is 36,356.260, and M58
separately found its shocked world no longer produces a shortage, so it
under-ranks everything that only bites under scarcity. It must be
regenerated AND re-aimed before any data round reads it.


## M64 — the housekeeping, finally owned (2026-09-19)

Two items the build log had carried unowned since Phase 13, closed one
each way. The census was **regenerated AND re-aimed**; clock neutrality
was **armed rather than retired**, because the measurement said the
identity had been mis-stated, not that it had expired.

### (a) THE CENSUS WAS BLIND, AND ITS OWN FILE HAD SAID SO SINCE M58

`snapshots/leverage_census.json` ranks the figures this project
*remembers* by what they move, and so aims every sourcing round. It was
stale in three ways at once, and only the first was on the open-items
list:

| | recorded | today |
|---|---|---|
| baseline bill | 36,296.586 | **36,356.260** |
| recollection leaves | 82 | **77** |
| unmet in its shocked world | **0.0000 Mt** | — |

The third is the one that mattered. **41 of the 77 recollection leaves
are TRANCHE figures** — 31 crude stop-price values, 6 LNG shares, 4 LNG
values — and a stop-price moves nothing whatever unless its tranche sits
at its bound, which needs a world that goes short. M56 aimed the census
at `hormuz_2026_timed` precisely because that scenario went short; by
M58 the hardened dataset had closed its gap to **0.0000 Mt**, and **all
41 tranche leaves ranked at leverage EXACTLY 0.0** — inert by
construction, not by measurement. M58 saw it and wrote down the fix.
Three phases passed before anyone applied it.

**The aim is now measured, not asserted.** `python tools/m56_leverage.py
--survey` reprints the table the pick was made from, and the column that
decides it is *not* unmet tonnage but **biting tranche bounds**:

| scenario | unmet Mt | bounds biting | which |
|---|---|---|---|
| `hormuz_closed` | 411.5392 | **29** | crude 25 nodes, LNG 4 |
| `hormuz_2026` / `_contested` | 167.5574 | 14 | crude 10 nodes, LNG 4 |
| `europe_2022_gas` | 28.9172 | 4 | LNG 4 |
| `spr_release_example` | 6.6594 | 2 | LNG 2 |
| `iran_blockaded` | 10.5500 | **0** | — |
| everything else, incl. `hormuz_2026_timed`, `spr_2022` | 0.0000 | 0 | — |

`iran_blockaded` is the standing proof that the two columns are
different questions: it strands 10.55 Mt and bites nothing, because the
demand it strands is **untranched grain**.

**The pick is BOTH Hormuz shocks, and the census now measures every leaf
in three worlds** (baseline + `hormuz_2026` + `hormuz_closed`), ranked
on the largest move across them with each reported separately. Neither
was authored for the purpose; both are shipped frozen instruments.

**WHY BOTH, AND THIS IS THE MILESTONE'S REAL FINDING — a single-shock
re-aim would have left the census blind in exactly the way it was.**
Of the **29 of 41** tranche leaves that now rank above zero (archive: 0
of 41), only **four** are lit by `hormuz_2026`; **twenty-five are lit
only by `hormuz_closed`**. The group row — the one remembered decision
copied 31 times, the largest single class in the census — reads:

```
x31  crude stop-price 1,000/t  baseline 0.00  hormuz_2026 0.00      hormuz_closed 18,491.23
x4   LNG switchable   303.01   baseline 0.00  hormuz_2026 4,059.66  hormuz_closed  4,059.66
```

Note the LNG row is **identical** under both shocks, which is the
earlier measurement holding: LNG shortage is 66.9888 Mt in both worlds.
Severity buys nothing on that channel — it is the crude channel that
deepens, and only the crude channel that reaches a remembered figure.

**The mechanism, measured rather than reasoned.** Crude demand carries
TWO tranches: an `inelastic core` (93% of demand, at the *remembered*
1,000/t) and an `elastic margin` (7%, at a *sourced* 760.19). A 167.6 Mt
disruption strands only the elastic margins — china's inelastic core is
still **fully served, unmet 0.0000** — so the remembered figure prices
nothing at all. It takes `hormuz_closed`'s 411.5 Mt to cut **62.17 Mt**
into china's core, and only then does the number this project cannot
source begin to set a price:

| china, crude | `hormuz_2026` | `hormuz_closed` |
|---|---|---|
| inelastic core (93%, **1,000 recalled**) | unmet 0.0000 | unmet **62.1701** |
| elastic margin (7%, 760.19 sourced) | unmet 43.8474, at bound | unmet 43.8474, at bound |

**So a stop-price is load-bearing only in a shock deep enough to reach
its own tranche**, and the deepest shipped shock is the only place the
crude core is reachable. Ranking on the worst case across three worlds
is what makes that visible instead of averaging it away.

**The re-aimed hunt list.** Inert leaves fall **51 → 19**. Fifteen of
the top twenty are crude inelastic-core stop-prices at 17.5k–18.4k. The
highest *non*-tranche figure is **`norway.production.crude_oil` at
17,817.50**, and it is one of **21 leaves that rank in all three
worlds** — 128.45 baseline / 13,607.88 `hormuz_2026` / 17,817.50
`hormuz_closed`, climbing monotonically with severity, which is what a
genuinely load-bearing production figure looks like.

Two residuals worth their lines. **Six tranche leaves remain
unperturbable** (unchanged from the archive): the LNG shares, where the
loader rightly refuses a mutant whose shares no longer sum to 1 — a row,
never a crash. And **the six tranche leaves that are still inert are
exactly the six Gulf producers** — saudi_arabia, iraq, iran, kuwait,
uae, qatar. That is structural rather than a gap: they are the nations
*with* the crude, so closing their export route never leaves them short
and their own stop-price never prices anything. The census is not
failing to see them; there is nothing there to see.

**The honesty clause.** The census ranks what a ±20% error would move in
the regimes this model carries. `hormuz_closed` is a permanent total
closure and is used here as a *stress lens*, never as a forecast; a
figure that ranks only there is a figure that matters only in the severe
case, and the per-world columns are reported so that reading survives.

### (b) CLOCK NEUTRALITY WAS MIS-STATED, NOT EXPIRED

M24 measured that the static world and the twelve-month world give the
same freight answer, and stated its own precondition in as many words:
**"no store may move."** Phase 6 broke that precondition deliberately —
three CYCLE stores exist to move stock across months, and `collapsed()`
strips the seasons as well — so M58 re-read the identity, found a gap of
182.3, and wrote it up as **EXPIRED**. Nothing was checking it, which is
why it stood unexamined for three phases.

**Restore M24's precondition on BOTH sides and the clock still changes
nothing.** Strip the seasons, put every cycle store back under the floor
rule, and the twelve-month world reproduces the static world's freight
to **9.8e-11 on a 12,127 figure — a relative 8e-15**: double-precision
noise, and the same order as the agreements M24's own table reported as
neutrality. So what looked like one broken identity is **one exact
identity plus two named, quantified mechanisms**:

| | freight | term |
|---|---|---|
| static (`collapsed()`) | 12,126.840143 | — |
| twelve months, both removed | 12,126.840143 | **the clock alone: +9.8e-11** |
| + cycle stores | 12,376.649691 | cycle stores **+249.809548** |
| + seasons (= as shipped) | 12,307.365415 | seasons **−69.284275** |
| | | **total +180.525272** |

The decomposition closes to **0.0** exactly. The two mechanisms pull in
**opposite directions**, which is why the single 182.3 residual M58
reported read as decay rather than as structure: the cycle stores make
the twelve-month world dearer in freight (they move cargo the static
world never moves) and the seasons pull back the other way.

**And one row nobody had measured on the real dataset.** Freeze the
three cycle stores while the seasons still run — a seasonal world denied
its seasonal storage — and freight goes to **191,359.80, a penalty of
+179,052.43**, roughly fifteen times the entire undisturbed freight
bill. That is M30's per-store boundary decision ("a floor store cannot
do a silo's job") confirmed on the world instead of on the M29 toy, and
it is the reason `boundary` had to become per-store data.

**M24's per-scenario table was not wrong — it was measured in a world
that no longer exists**, so it is kept and restated on the FLATTENED
world where the claim still holds, across every shipped scenario rather
than M24's eleven. Worst freight gap **2.328e-10** over the eleven that
are comparable. **Three scenarios have no static twin at all** —
`hormuz_2026_timed`, `spr_2022` and `spr_release_example` name months,
and the engine rightly refuses to apply a month range to a single-period
world — so each is recorded with the engine's own refusal on its face
rather than silently dropped. That is a fact about the question, not a
gap in the measurement.

**Armed, which is the whole point.** `tools/m64_clock.py` regenerates
the record, and
`test_the_clock_neutrality_record_still_describes_this_world`
re-measures it live on every suite run: it asserts the identity, asserts
the record still matches the world, asserts the decomposition closes,
and refuses to let either mechanism go inert without someone noticing.
Proved to fire by moving a recorded term 5.0 off its measured value.

`test_the_leverage_census_still_sees_what_it_claims_to_rank` arms the
other half, and it needs no solve at all — because **the blindness was
legible in the file the whole time**. It asserts every aimed world
records `unmet > 0`, that the tranche class does not rank uniformly
zero, and that the recorded baseline bill still matches today's. Proved
to fire against the pre-M64 file.

> **The rule M62.5 left, extended by this milestone.** A figure that was
> measured belongs to the artifact that measured it — *and something has
> to check that the artifact still means what it says.* The census had
> no hardcoded copy anywhere; it went stale in place, in a file that
> recorded its own blindness in a field nobody read.


## M65 — the probe: has duration belief anything to move? (2026-09-20)

`tools/m65_probe.py`, `snapshots/duration_probe.json`. No new data
consulted, nothing in the dataset or the engine touched: instrumentation.
**Every expectation was written and GIT-COMMITTED (`2a32a4e`) before the
probe had ever been executed** — the M58 rule, kept more literally than
M60 kept it. Twelve expectations: **seven held, five were wrong**, and
the five are where the findings are. The scoping session had already
read five foresight rows (beliefs 4–8); the expectations say where they
lean on those. One command reproduces every number here (61 s).

**The honest denominator, fixed before anything was measured.** A
wrong-belief figure is compared ONLY against the foresight solve of the
**same TRUE window** (months 3–6) — never against the foresight solve of
the *believed* window, which is a different event. In row (d) the twin
also shares the announcement month. M26's 100% / 36.7% window figures
are the neighbouring measurement and are not used anywhere below. *(The
kickoff's phrase is "its own believed-duration twin", which can be read
either way; this is the reading that follows M36's same-window rule,
and it is flagged here so the human can overrule it.)*

**The instrument is one function, `chain()`**: a list of
`(from_month, believed scenario)` stages, each a pure foresight LP on
the remaining horizon built by the SHIPPED `shock._remaining_world`,
every store opening at the level the previous stage left. Single
re-learn is two stages, repeated discovery is more, composing with
`announced` puts a baseline stage in front. It refuses any stage that
would commit a month whose believed physics differs from the truth (the
Phase 7 rule). **When the world learns: the first month reality
contradicts the belief** — B+1 if it believed too short (the strait is
still shut), E+1 if too long (it reopened) — so `L = min(B, E) + 1`.

**The instrument validated itself four ways before any finding was
believed**: the toy matches hand arithmetic to the digit (760 /
20,540); M35's bracket is never broken (regret at B = E is −1.7e-10);
`chain(a, B=E)` reproduces the shipped `solve_surprise(a)` to
**1.7e-10** at a = 1, 2, 3; and a tail that starts INSIDE the window —
new territory, which `solve_surprise` forbids today — was inspected by
hand: the strait sits at its throttled ceiling (20.332 of 20.332, rent
742.91) in the caught-out month, so `_remaining_world`'s re-keying of
period state across a mid-window seam is right.

### (a) THE CHANNEL ASYMMETRY — confirmed, extended, and one framing corrected

Foresight under each believed end month (truth is 6):

| B | cost | unmet | LNG seam | crude seam | SPR month 2 |
|---|---|---|---|---|---|
| 3 | 36,215.336 | 0.0000 | **7.824** | 539.147 | 57.391 |
| 4 | 36,894.728 | 0.0000 | 12.537 | 549.921 | 68.165 |
| 5 | 37,856.733 | 0.0000 | 12.537 | 551.944 | 70.188 |
| **6** | 38,711.618 | 0.0000 | 12.537 | 555.938 | 74.182 |
| 7 | 39,988.647 | 0.0000 | 12.537 | 571.427 | 89.670 |
| 8 | 42,258.621 | 7.7508 | 12.537 | 579.164 | **97.408** |
| 9 | 46,193.001 | 23.2391 | 12.537 | 579.164 | 97.408 |
| 10 | 50,404.622 | 38.7275 | 12.537 | 579.164 | 97.408 |
| 11 | 59,183.029 | 54.2158 | 12.537 | 579.164 | 97.408 |
| 12 | 68,588.994 | 69.7042 | 12.537 | 579.164 | 97.408 |

The grain seam is 642.179 in every row.

- *a1, expected:* LNG seam flat at 12.537 for 4..12, and BELOW it at
  B = 3 (guess 4–9 Mt). **HELD**: flat to 1e-6, and **7.824** at B = 3.
  The LNG pre-build is not insensitive to duration; it saturates after
  ONE month of it.
- *a2, expected:* B\* = 8, every mover crude, the SPR carrying > 90%.
  **B\* = 8 HELD and the SPR carries 100.0%** of the crude seam's
  movement across 4..8. **"Every mover is crude" was WRONG**: four LNG
  tanks move — two only because of the B = 3 row, but `china` and
  `brazil` keep moving from B = 4 on **with the LNG total flat**. That
  is M61's location TIE seen from a new axis, and by M61's rule
  **nothing may be read off which LNG tank moved.**
- *a3, expected:* beyond B\*, unmet grows 12–15 Mt per believed month,
  55–70 at B = 12. **WRONG by half a tonne, and the miss is
  informative**: the step is **15.4883 Mt, identical to nine digits in
  every month** — and 15.4883 is *also* exactly what believing one month
  too long over-builds (B = 7's seam surplus). One number is the
  world's monthly crude gap with the strait throttled; my 13.96 came
  from dividing the PERMANENT shock's annual unmet by twelve, which
  blends in a year of adaptation — M26's like-with-like rule, broken in
  an expectation. B = 12 lands at 69.70, inside the band.
- **THE BELIEVED-DURATION CEILING is B\* = 8, and the capacity that
  causes it is the SPR's sourced 714 Mbbl = 97.408 Mt** — the only
  crude tank in the dataset with headroom above its opening (M24).
  Beyond it, believing harder builds nothing more.

### (b) THE COST OF BEING WRONG — asymmetric 23 to 1, and neither side is what I expected

Truth 6; foresight twin 38,711.618 with 0.0000 unmet.

| B | learns | regret | extra unmet | crude / LNG | SPR drawable on the eve |
|---|---|---|---|---|---|
| 3 | 4 | 21,608.10 | 39.98 | 25.14 / 14.84 | 0.000 |
| 4 | 5 | 14,075.94 | 26.07 | 16.76 / 9.31 | 0.000 |
| 5 | 6 | **6,869.99** | 12.31 | 8.38 / 3.93 | 0.000 |
| **6** | 7 | −1.7e-10 | 0 | — | 0.000 |
| 7 | 7 | **299.05** | 0 | — | 13.078 |
| 8 | 7 | 508.42 | 0.19 | 0 / 0.19 | 21.002 |
| 9 | 7 | 1,601.52 | 5.63 | 0 / 5.63 | 26.444 |
| 10 | 7 | 2,543.21 | 10.13 | 0 / 10.13 | 30.943 |
| 11 | 7 | 2,543.21 | 10.13 | 0 / 10.13 | 30.943 |
| 12 | 7 | 3,893.75 | 14.22 | 0 / 14.22 | 30.943 |

- *b1 (bracket), b3 (asymmetry > 10×):* **HELD.** One month too short
  costs **6,869.99 — 17.7% of the bill**; one month too long costs
  **299.05 — 0.8%**. Ratio **22.97**.
- *b2, expected:* extra unmet equals the seam deficit tonne for tonne
  (3.99 Mt at B = 5). **WRONG BY 3×, and I had named the right
  alternative and bet against it.** The SPR has **0.000 Mt drawable on
  the eve of learning at every short belief**: a believed plan empties
  its reserve by its believed end (M25's rent logic), so the caught-out
  months inherit nothing. **But even the alternative undercounts, and
  the probe found why — A SECOND CHANNEL.** In month 3 the
  believed-short plan draws 16.35 Mt from the SPR where the truth draws
  8.38, and **leaves 8.31 Mt of a THROTTLED strait unused** (12.017
  through a 20.332 ceiling): a world that thinks the shock is short has
  stock to burn avoiding the war-risk premium. Those berths are gone
  for good. **THE TWO-CHANNEL IDENTITY: extra unmet = stock not built +
  berths thrown away** — 3.9939 + 8.3148 = 12.3087 (residual −1.5e-10),
  6.0175 + 20.0550 = 26.0725 (−3.0e-10). At B = 3 it leaves **+1.116 Mt
  unexplained**, recorded rather than rounded away (that row is also
  the only one whose LNG seam differs). This is M26's
  each-channel-erases-its-own-volume identity surviving on the duration
  axis, with a channel M26 never had reason to see.
- **THE SCOPING FRAMING NEEDS ONE CORRECTION.** "The LNG channel has
  nothing whatever to say about duration" is true of the PRE-BUILD and
  false of the DAMAGE: **LNG is 32–37% of the tonnes a too-short belief
  strands**, because the LNG tanks drain on the believed schedule too.
  Regret runs **540–558 per stranded tonne** — between the LNG
  `switchable` value (303.01) and crude's sourced elastic margin
  (760.19), which is that mix priced. The kickoff is not rewritten; the
  correction lives here and in the build log.
- *b4, expected:* too-long regret plateaus from B = 8, because carry
  makes every plan use stock early and go short late. **WRONG, and it
  is the row I would least have guessed.** Believing too long is pure
  RENT only up to B\* (299 at B = 7). Beyond it the regret is a
  **SELF-INFLICTED LNG SHORTAGE in months 4–6**, 100% LNG, while
  **26–31 Mt sits unused in the SPR**. Measured through the strait
  inside the true window: **the total is 81.327 Mt at every belief ≥ 6
  — M26's figure to the digit — and belief only swaps the mix**, crude
  61.816 → 71.944 against LNG 10.128 → 0.000, an exact swap. A world
  that expects a long closure gives its berths to crude to conserve the
  reserve and drops its cheapest-to-lose LNG buyers at 303.01/t; when
  the strait reopens at month 7 the reserve was never needed and the
  shortage bought nothing. **M26: "the ceiling pins the total; storage
  only picks the mix." M65: so does BELIEF.** B = 10 and B = 11 are
  identical (LNG through the strait has already hit zero); B = 12 steps
  again, and WHY IS NOT MEASURED — my guess is that a closure believed
  to run to the year's end meets the cycle stores' closing bounds, and
  it is labelled a guess.
- A 0.19 Mt LNG shortfall in month 12 appears in most stitched rows —
  M36's recorded December spillover (the tail honouring a cycle store's
  year-end bound), not a duration effect.

### (c) SINGLE RE-LEARN vs REPEATED DISCOVERY — repetition buys NOTHING

- *c1, expected:* the toy to the digit, and repeated == single exactly.
  **HELD**: 760.0000 / 20,540.0000, repeated − single **0.00e+00**.
- *c2, expected:* ladder − single < 5% of single's regret. **HELD, and
  far more strongly than predicted**: the ladder ("it ends THIS month",
  caught out every month) costs **1.5e-10, 6.5e-11 and 0.0 more** than
  a single re-learn from first beliefs 3, 4 and 5. **The reason is
  measured, not argued: the reserve's drawable stock is 0.000 on the
  eve of every catch-out.** A plan that believes the shock ends at B
  has emptied its tanks by B; with the strait still shut there is no
  stock and no slack, so there is no intertemporal decision left for
  better news to improve. **All the damage is done by the FIRST belief,
  which sets the pre-build** — M36's "the value of foresight IS the
  pre-build" restated for duration. The ordering foresight ≤ single ≤
  ladder is a theorem and held throughout.
- *c3:* **HELD.** One canonical solve per stage, roughly 1–1.7 s on this
  machine (timings vary run to run), at most 4 stages; a finite stitch, nothing iterates to convergence.
- **What this row does NOT measure, stated plainly**: revisions that
  arrive BEFORE the believed end, while stock remains (news at month 4
  that a shock believed to end at 5 will run to 6). `chain()` can
  express it; no sourced revision calendar exists for 2026 to aim it
  with, so it was not invented. And the too-LONG direction cannot
  repeat at all — a reopened strait is observed once and is final.

### (d) COMPOSITION WITH `announced` — the machinery composes; the economics do NOT, and the interaction flips sign

Duration regret against its own same-announcement twin:

| announced | B=4 | B=5 | B=6 | B=7 | B=8 |
|---|---|---|---|---|---|
| 1 (full warning) | 14,075.94 | 6,869.99 | 0 | 299.05 | 508.42 |
| 2 | 12,689.38 | 5,517.22 | 0 | 1,691.72 | 2,473.62 |
| 3 (none) | 3,581.44 | **6.47** | 0 | 1,184.21 | 1,184.21 |

(Onset regret alone, for scale: 1,969.34 at a = 2 and 12,333.36 at
a = 3.)

- *d1:* **HELD** — `chain(a, B=E)` equals the shipped `solve_surprise`
  to 1.7e-10, so the two parameters compose mechanically with no
  collision.
- *d2, expected:* not orthogonal — onset ignorance GATES duration
  ignorance, shrinking both directions. **HALF RIGHT, AND WRONG IN SIGN
  ON THE OTHER HALF.** Too short: yes — at a = 3 one month too short
  costs **6.47 against 6,869.99 (0.09%)**, because with no warning
  there is no pre-build to fall short of (B = 4 keeps 25.4%, all of it
  a MIX swap: crude +6.70 Mt unmet, LNG −6.70, total unchanged). Too
  long: **the opposite — onset ignorance AMPLIFIES it, 4.0× at a = 3
  and 5.7× at a = 2**, because a world already short of stock that
  also expects a long closure rations what little it has against
  months that never come. **A single "cost of duration ignorance" does
  not exist; it depends on what the world knew about the onset, and in
  opposite directions for the two kinds of error.** M67's exchange rate
  must state the announcement month it is read at.

### The recommendation (the human decides at the stop)

**Build shape (a), the SINGLE RE-LEARN.** Repeated discovery costs at
most 1.5e-10 more on the real event and exactly zero on the toy, for a
measured reason (nothing is left to re-plan with at a catch-out). (b)
would be a larger mechanism whose answer is already known to equal
(a)'s.

**If (b) is ever built, it extends `solve_surprise`'s STITCH, not
`solve_rolling`** — the chain IS that stitch iterated and reproduces it
to 1.7e-10, where `solve_rolling` solves a HEDGED LP every month, which
is a different question. The relation that keeps Phase 10's mode from
becoming a second answer: a belief equal to the truth DELEGATES to
`solve_surprise(world, truth, announced)`, exactly as `solve_rolling`
at hazard 0 already does — the reductions are bit-exact for free.

**Two engineering facts M66 inherits, found here rather than there.**
(1) `solve_surprise`'s assembler cannot be reused verbatim: it ASSERTS
the committed head never goes short, and a believed head does (LNG in
months 4–6 at B ≥ 9); `solve_rolling`'s `_assemble_path` is the
assembler that already tolerates it, but it returns an empty
`shortage_detail`. (2) A tail may now start INSIDE the window, which
`solve_surprise`'s `announced <= first physical month` guard forbids;
the new entry point needs its own rule, and `_remaining_world` was
checked here and handles it.

**A console milestone (M68): recommended YES, minimal.** Unlike Phases
12 and 13, this phase produces a parameter a person can turn with a
consequence they can SEE — a throttled strait running a third empty in
month 3, an LNG shortage appearing in months 4–6 beside a full reserve.
`announced` and `contemplate` each got their control; this is the third
knowledge parameter and belongs beside them.

*A duration figure is model- and event-conditional, and none of these
is written into the dataset as fact.*


## M66 — the mechanism: solve_duration_surprise (2026-09-20)

No new data consulted and nothing in the dataset touched. The human
chose all three M65 recommendations: the SINGLE RE-LEARN, a console
milestone, and the same-true-window denominator.

`shock.solve_duration_surprise(world, scenario, believed_end=None,
announced=1)` is M65's `chain()` moved into the engine, and it
reproduces the probe's figures to **0.0e+00** (45,581.6054 at a=1 B=5;
40,313.1399 at a=1 B=9; 42,372.6708 at a=2 B=7, a three-stage stitch).

**What a figure from it means, and the only thing it may be compared
with.** It is the year as LIVED by a world that knew the shock was
coming (from month `announced`) and was wrong about its last month. Its
honest denominator is the same call WITHOUT `believed_end` — the same
true window, the same announcement month. It is never to be compared
with the foresight solve of the believed window, which is a different
event; and it is model- and event-conditional, never a dataset fact.

**Proved, not asserted** (`python tools/m66_reduction.py`): with no
belief, or a belief equal to the truth, the function IS the shipped
solve — 0 snapshot differences and an exact no-tolerance gap of
0.0e+00 on four pairs (bills 38,711.617913 / 40,680.952762 /
51,044.974214). The additive solver field it needed
(`period_shortage_detail`) moved nothing: pre/post snapshot, zero
differences above 1e-9.

**Prices stay the duals.** Identity `price == dual + bound dual` holds
to 9.3e-15 on the real dataset and the M17 share-weighted bound identity
to 1.4e-17, checked non-trivially. Months committed under a belief
carry that belief's duals and are marked as such; no corrected price is
invented for them.

**Stated limits**: one ENDING per scenario (starts may differ, so 2022's
phased embargo is accepted); a single re-learn (M65
measured why repetition buys nothing, and did NOT measure revisions
arriving before the believed end); no combination with the hedge or the
rolling fear.


## M67 — the backtest: what a wrong duration costs (2026-09-20)

`tools/m67_duration.py`, `snapshots/duration_scorecard.json`. No new
data consulted. Both events on one scorecard, through the ENGINE's
`shock.solve_duration_surprise` rather than M65's probe — and every
2026 figure at full warning reproduces the probe to the digit. Five
expectations git-committed (`61c65dc`) before the first run: **four
held, one wrong.** 172 s, one command.

**THE VERDICT, in one paragraph.** Being wrong about how long the 2026
closure lasts is **asymmetric 23 to 1**: believing it ends one month
early costs **6,869.99 — 17.7% of the bill** — because the world is
caught out with an empty reserve and 12.3 Mt goes unserved; believing it
ends one month late costs **299.05 — 0.8%** — which is rent on stock
that was never needed. The asymmetry survives every sensitivity (12.9×
to 41.5×) with **zero sign flips**. The 2022 embargo scores **zero**
(largest regret 3.85, unmet 0.0000 across 18 cells): an event with no
scarcity gives a wrong belief nothing to strand. And the two kinds of
ignorance — not knowing a shock will BEGIN, not knowing when it will
END — **do not admit a single exchange rate**, because their curves
have different shapes. *Every figure is model- and event-conditional
and none is written into the dataset as fact.*

**The honest denominator**, named as the kickoff requires: each figure
is compared only against its SAME-TRUE-WINDOW, SAME-ANNOUNCEMENT twin —
the same call without `believed_end`. **M26's 100% at half the window
and 36.7% at +2 months are a neighbouring measurement** (a shock whose
window really was that long, known from month 1) and nothing here is
scored against them.

### 2026 — regret by believed end (truth: month 6)

| B | announced 1 | announced 2 | announced 3 |
|---|---|---|---|
| 3 | 21,608.10 | 19,972.75 | 9,805.14 |
| 4 | 14,075.94 | 12,689.38 | 3,581.44 |
| 5 | **6,869.99** | 5,517.22 | 6.47 |
| 7 | **299.05** | 1,691.72 | 1,184.21 |
| 8 | 508.42 | 2,473.62 | 1,184.21 |
| 9 | 1,601.52 | 2,587.61 | 1,184.21 |
| 10 | 2,543.21 | | |
| 11 | 2,543.21 | | |
| 12 | 3,893.75 | | |

Twins: 38,711.62 / 40,680.95 / 51,044.97, going 0 / 7.3722 / 31.5939 Mt
short on their own. The bracket (never cheaper than the twin) holds in
all 39 cells across both events.

- M65's sign-flipping interaction is confirmed through the engine:
  onset ignorance SHRINKS the too-short penalty (6,870 → 6.47 at one
  month) and SWELLS the too-long one (299 → 1,184–1,692). New here: **at
  no warning the too-long penalty is FLAT at 1,184.21 for every belief
  7, 8, 9** — 1.573 Mt of crude stranded whatever is believed. With no
  pre-build there is only one mistake available, and the world makes it
  the moment it believes in any month 7 at all.
- *e3, expected:* at no warning, the SHORTEST belief (3) costs under
  8,000, because "the stock is the fixed authorisation and only the MIX
  can be got wrong". **WRONG: 9,805.14, and wrong for a reason this
  phase had already measured.** The extra unmet is **8.388 Mt** (crude
  +15.08, LNG −6.70) — a real loss, not a swap — and 8.38 is the same
  one-month crude gap that every caught-out month shows in M65's table.
  Stock dumped inside a believed window displaces production instead of
  waiting for demand, so it IS lost: M65's second channel, which the
  expectation forgot. At belief 4 the same cell IS a pure swap (extra
  unmet −0.000, crude +6.70, LNG −6.70), which is what the expectation
  had generalised from.

### 2022 — the third instrument to say nothing happens

*Expected (e1):* zero unmet everywhere, largest regret under 10. **HELD:
largest regret 3.8484, largest unmet 0.0000 Mt, over 18 cells** (beliefs
3–11 at full warning and at the sourced announcement, month 3 —
`doe_spr_history`, M36's calendar). That is **0.056% of 2026's
one-month-short regret.** Only under-belief is expressible (the window
runs to the year's end), and the scenario's PHASED shape — sea lanes
from month 3, pipelines from month 6 — is why M66's rule had to become
"one ending" rather than "one window" before this could run at all.
M25 found this embargo reroutes rather than removes; M36 found it
knowledge-insensitive; M67 finds it duration-insensitive. **The regrets
are not even monotone in the belief (3.85 at belief 4, 0.99 at 5, 2.56
at 6) — they are freight noise around a plan that barely changes, and
nothing should be read off their order.**

### THE EXCHANGE RATE between the two kinds of ignorance — and why it is two numbers

In M36's currency, M36's figures READ FROM ITS SCORECARD and
cross-checked against this run's own solves to 1e-3. *(The kickoff
quoted M36 as 28.76 / 52.58 / 67.98 Mt unmet at three / one / zero
months' warning. Those are from an older dataset: today's scorecard
reads 0 / 7.37 / 31.59. The spec is not rewritten; the scorecard is the
source — the M62.5 rule.)*

| months of warning lost | ONSET (M36) | CONTINUATION (M67) | ratio |
|---|---|---|---|
| 1 | 1,969.33 (7.37 Mt) | 6,869.99 (12.31 Mt) | **3.49** |
| 2 | 12,333.36 (31.59 Mt) | 14,075.94 (26.07 Mt) | **1.14** |
| 3 | — (the horizon has only two warning months) | 21,608.10 (39.98 Mt) | — |

*Expected (e2):* different shapes, so no single ratio. **HELD — spread
3.06×, `admits_one_number: False`.** Losing ONSET warning is CONVEX
(the second lost month costs 5.3× the first: the pre-build saturates on
two months' logistics, so the first month of warning lost still leaves
one). Losing CONTINUATION warning is NEAR-LINEAR (6,870 / 7,206 / 7,532
per month: each caught-out month strands about the same 12–14 Mt). So:

- **Read at one month: one month of warning that the shock will
  CONTINUE is worth 3.49 TIMES one month of warning that it will
  BEGIN.** Equivalently, one onset month = 0.29 continuation months.
- **Read at two months: they are worth about the same (1.14).** Two
  onset months = 1.76 continuation months.
- A single ratio would flatter whichever curve is steeper where it was
  read — exactly the guard the kickoff asked for. **The quotable
  headline is the SHAPE: warning that a shock is coming has
  increasing returns that then run out; warning that it will continue
  pays the same every month.**
- The second guard, from M65 row (d): the continuation curve is read at
  ANNOUNCED 1. At announced 3 its first point is 6.47, not 6,870 — the
  exchange rate is itself conditional on what was known about the onset.

### The like-with-like pair, recorded so the trap stays shut

At belief 7: against the honest twin **+299.05**; against the foresight
solve of the BELIEVED window **−977.98**. The second says being wrong is
cheaper than knowing the truth, which the theorem forbids of the first
— they are two events, not two estimates. `test_the_duration_backtest_
direction_holds` re-measures both live and requires them to stay on
opposite sides of zero and > 500 apart. **A tripwire firing is a
STOP-and-report, never a band to widen.**

### Sensitivity — carry ±20% and window ±1 month

| case | one month short | one month long | asymmetry |
|---|---|---|---|
| base (truth 6) | 6,869.99 | 299.05 | 22.97 |
| SPR carry +20% | 6,856.00 | 330.91 | 20.72 |
| SPR carry −20% | 6,884.55 | 262.66 | 26.21 |
| window −1 (truth 5) | 7,205.96 | 173.81 | 41.46 |
| window +1 (truth 7) | 7,106.78 | 551.58 | 12.88 |

- *e4:* **HELD.** Carry moves the too-short regret **−0.20% / +0.21%**
  (a shortage does not care what a tank costs — M62's finding on a new
  quantity) and the too-long regret **+10.7% / −12.2%** (mostly rent —
  but not one-for-one, and the remainder was NOT decomposed here).
- *e5:* **HELD, no sign flips.** The too-short side barely notices the
  window (6,870–7,206). The too-long side does — 174 / 299 / 552 —
  because a later true end pushes "one month too long" toward B\* = 8,
  where the SPR fills (M65).

### What this phase's backtest did NOT close

Revisions arriving BEFORE the believed end (M65's unmeasured case — no
sourced revision calendar exists to aim it). Why M65's belief-12 row
steps up again (still a labelled guess). Duration belief under a hedge
or a rolling fear (refused in plain English at M66). And 2022 can never
test over-belief at all.


## M68 — the console: the world's guess on screen (2026-09-21)

No data changed, and nothing here is a new measurement: M68 puts M66's
mechanism on the console and checks that what the page prints is what
the engine and M67's scorecard already say. One control — "the world
expects this to last: [as long as it does / until month N]" — POSTs
`believed_end` through the still-stateless `/api/shock`, which runs
`shock.solve_duration_surprise`. The MISJUDGED stamp follows the
SERVER's answer (`vm.believed`, the Solution's own `believed_end /
true_end / learned_at`), never the select: a belief equal to the truth
comes back with no stamp, because M66 makes it the ordinary solve.

### The console, driven live (`hormuz_2026_timed`; truth: shut Mar–Jun)

| the world expects | learns | console bill | CLI bill | scorecard | regret vs its twin | unmet on screen | scorecard unmet |
|---|---|---|---|---|---|---|---|
| as long as it does | at the start | 38,711.6 | 38,711.6 | 38,711.6179 (twin) | — | none | 0 |
| until month 5 (May) | at the start | 45,581.6 | 45,581.6 | 45,581.6054 | 6,869.9875 | 12.3 Mt/yr | 12.3087 |
| until month 6 (= truth) | at the start | 38,711.6 | — | — | 0: it IS the twin | none | — |
| until month 7 (Jul) | at the start | 39,010.7 | 39,010.7 | 39,010.6677 | 299.0498 | none | 0 |
| until month 7 (Jul) | at month 2 | 42,372.7 | 42,372.7 | 42,372.6708 | 1,691.7180 (twin 40,680.9528) | 15.8 Mt/yr | 15.7529 |

Every figure the console printed matches the CLI to its printed digit
and the scorecard to the console's rounding. The last row lights BOTH
stamps (SURPRISE and MISJUDGED): the two kinds of ignorance compose on
screen exactly as M65 measured they compose in the engine. A belief
before the shock starts (month 2) is refused with the engine's own
sentence on the status line; choosing a fear or a renewing fear switches
the belief off visibly, and choosing a belief switches them off —
the server refuses the pair in plain English either way.

**Payload, against M33's ceiling** (1.4 MB; M33 measured the page at
868 KB): duration-mode responses **940–957 KB** across the three beliefs
driven, the no-belief twin **929 KB**, the page itself **922 KB**. A
stitched year ships twelve layer sets like any other shocked world, and
no more.

### What the console does NOT show, and why that is stated rather than hidden

The console's bill has compared against the BASELINE since M5, and
under a belief that change contains the shocks themselves: "+2,654.4"
at a July belief is the shocks PLUS the mistake. **The cost of the
mistake alone is +299.05, against the same shocks with no belief** —
M66's same-true-window twin, which this console does not solve. That is
the phase's easiest arithmetic error (the spec said so, and M67 armed a
tripwire against its worst form), so the rule is carried in two places
a reader will meet: the stamp's hover slip ("the cost of the mistake is
this bill less the same shocks' bill with no belief …") and the shared
`FORESIGHT_EXPLAINER`, whose duration sentence now uses the CLI's own
term, *same-true-window twin*. Solving the twin inside the same request
(+~0.7 s, still stateless) would put the regret itself on screen; it is
not built, because the spec asked for the minimal control, and it is
offered to the human as a choice rather than slipped in.


## M69 — sourcing pass 7: the census confirmed, then the hunt (2026-10-21)

The Phase 15 opener. Nothing in `data/world.json` changed; everything
below is staged in `data/m69_staging/` (regenerable by
`python tools/m69_stage.py`), wired into nothing, and waits for the two
choices the M69 stop puts to the human. Every figure carries the document
actually read this session or the word recollection.

### (a) The census, re-confirmed to the digit

`python tools/m56_leverage.py --survey` reproduced M64's aim table
(`hormuz_closed` 411.5392 Mt unmet / 29 biting tranche bounds;
`hormuz_2026` 167.5574 / 14; `hormuz_2026_timed` 0.0000 / 0), and the
census regenerated in 549 s (M64: 729 s) compares leaf for leaf with the
committed file at a **worst leverage gap of 0.000e+00 over 77 leaves**;
the two groups (crude core ×31: 18,491.2296; LNG switchable ×4:
4,059.6553) are identical. The committed file was restored — only its
`generated` and `seconds` fields had changed — and stays the artifact of
record. M64's second rule, satisfied: the artifact still means what it
says.

### (b) The duplicate: the figure fit NEITHER country

`united_kingdom.production.crude_oil` and `india.production.crude_oil`
both carried **34.8568 Mt** (= 0.70 Mb/d). The UK's own statistics put
2025 crude at **28,826.73 kt** (DESNZ Energy Trends ET 3.10, September
2026 edition, downloaded directly; NGLs 2,353.17 kt reported separately)
and EIA's crude-only series at 616 kb/d (30.67 Mt at 7.33 bbl/t — the 6%
gap is a light North Sea barrel count, ~7.6 bbl/t, not a measure
difference); India's at **581 kb/d (28.93 Mt)**, with PPAC's November 2025
monthly report corroborating at 2.3 MMT a month. So the shared figure was
not one country's value copied to the other: it was a stale number
standing in both places. Both leaves are replaced from sources at M70.

### (c) The crude core: a sourced FLOOR, a derived CEILING, and a burden table

**The floor, re-read from the registry's own documents (not restated):**
`eia_tie_4550` (2012-01-12): *"the spot price of Brent averaged $111.26
per barrel ... overall global demand rose by 1.2% (1.1 million bbl/d)"*;
`eia_tie_9530`: 2012 *"averaged $111.67 per barrel, slightly above the
2011 average of $111.26"*; `eia_brent_annual` (re-read): 2011 111.26,
2012 111.63, 2013 108.56, 2022 100.93, 2025 69.14. **Floor = 111.26 ×
7.33 = 815.5 $/t** — OBSERVED: a price the whole world paid for three
years while buying more. The core did not stop there.

**The burden table** (world petroleum-and-other-liquids consumption ×
crude price ÷ world GDP), every input fetched this session — consumption
1980–2024 from EIA's International Energy Statistics (the route M56
recorded as changed, re-opened by capturing the page's own JSON call in
the browser and decoding its bitmaps against the server's echoed filter;
the same route yields the crude-only production block in (d)), 2025 from
STEO Table 3a (August 2026 edition, 104.40 Mb/d), prices from
`eia_brent_annual` with 1980 from EIA's imported refiner acquisition cost
($33.89 — no Brent series exists for 1980), GDP from the World Bank API
(NY.GDP.MKTP.CD, WLD, last updated 2026-10-08):

| year | consumption Mb/d | price $/bbl | world GDP $T | oil burden, % of GDP |
|---|---|---|---|---|
| 1980 | 63.14 | 33.89 (RAC) | 11.48 | **6.80** |
| 2008 | 86.89 | 96.94 | 64.38 | 4.78 |
| 2011 | 89.61 | 111.26 | 74.39 | 4.89 |
| 2012 | 90.92 | 111.63 | 76.06 | 4.87 |
| 2013 | 92.50 | 108.56 | 78.17 | 4.69 |
| 2024 | 103.11 | 80.52 | 111.67 | 2.71 |
| 2025 | 104.40 | 69.14 | 118.35 | 2.23 |

**The ceiling = 1,548.8 $/t** (211.3 $/bbl × 7.33): the 1980 burden —
the highest share of its income the world has ever spent on oil — applied
to 2025 consumption and GDP. DERIVED by precedent, never an observation
of the core stopping; what the precedent says is that 1980 was followed
by the only demand fall before 2008 (`eia_perf_profiles`: 2008–09 were
"the only decreases in world demand since 1983"). **An equal-burden
anchor = 1,096.6 $/t** (149.6 $/bbl): the 2011–13 regime's mean burden
(4.82%) at 2025 income — the floor re-expressed as a share of income. The
1,000/t placeholder is 136.4 $/bbl = **4.39% of 2025 GDP**, just under
that anchor.

**Per-nation differentiation: none found.** `eia_wp_elasticities`
carries country elasticities, not stop-prices; the core stays one global
block.

**What each candidate does to the shipped shocks** — the stop's own
table, all 31 core values set together, today's world, tie-broken:

| core $/t | baseline bill | `hormuz_closed` bill | its unmet Mt | `hormuz_2026` bill | its unmet | `hormuz_2026_timed` bill |
|---|---|---|---|---|---|---|
| 815.5 (floor) | 36,356.26 | 328,424.0 | 411.539 | 132,581.2 | 167.557 | 38,711.6 |
| 1,000.0 (carried) | 36,356.26 | 345,482.2 | 411.539 | 132,581.2 | 167.557 | 38,711.6 |
| 1,096.6 (anchor) | 36,356.26 | 354,413.4 | 411.539 | 132,581.2 | 167.557 | 38,711.6 |
| 1,548.8 (ceiling) | 36,356.26 | 396,222.1 | 411.539 | 132,581.2 | 167.557 | 38,711.6 |

The value moves **nothing** in the baseline (the spec's prediction (i),
confirmed before M70), nothing in `hormuz_2026` or the timed 2026 event
(the core never binds there — M64's depth rule), and only the **bill** of
`hormuz_closed`, whose unmet tonnage is 411.539 Mt at every value: the
number prices a fixed shortfall and does not change it. **M67's 23-to-1
asymmetry, M62's pooling premium and M40's implied fear therefore cannot
move with the core value at all** — the M71 sweep will show them flat
across the band by construction, and the band's whole effect is on the
severe-case bill: 328k to 396k, a spread of 20%, where the carried
placeholder sits at 345k.

### (d) The production block, on the crude-only measure

One route for the block — EIA IES, "crude oil including lease
condensate", 2025 annual, kb/d — with the national regulators as
cross-checks where they could be read:

| node | EIA 2025 kb/d | Mt at 7.33 | carried today (recollection) | national cross-check |
|---|---|---|---|---|
| norway | 1,858 | 92.53 | 89.63 | Sodir, Production figures December 2025 (20/01/2026): oil **106.8 MSm³** in 2025, NGL+condensate 11.9, gas 121.8 (total 240.5 MSm³ o.e.); 106.8 MSm³ × 6.2898 ÷ 365 = 1,840.6 kb/d of oil + ~19 condensate ≈ 1,860 — **0.1% from EIA**. Read in the browser; the fetcher gets 403 |
| united_kingdom | 616 | 30.67 | 34.86 | DESNZ ET 3.10: crude **28,826.73 kt** — carried as NATIVE tonnes (`oil_annual_mt()`) |
| india | 581 | 28.93 | 34.86 | PPAC monthly, Nov 2025: 2.3 MMT/month crude+condensate (tables are images) |
| argentina | 794 | 39.54 | 39.84 | IAPG Estadísticas Anuales 2025 (SE data): **46,983,347 m³** (p.4; 46,972,143 on p.6), "incluye gasolina" — 809.6 kb/d, 2% above EIA |
| australia | 246 | 12.25 | 14.94 | the APS December 2025 workbook timed out twice (0 bytes/150 s); retry at M70 |
| turkey | 125 | 6.22 | 4.98 | Ministry via Alomaliye (7 Jan 2026): **47.9 million barrels** in 2025 (2024: 38.0) = 131 kb/d; MAPEG's page renders empty |
| ukraine | 31 | 1.54 | 2.49 | no national figure since 2017 (Derzhstat confidentiality); Ukrnafta +3.77% |
| europe_med | 94.5 (Italy 84, Croatia 9, Greece 1.5, Spain (s), Portugal 0) | 4.71 | 9.96 | the M28 tank map's membership; France is europe_nw's (M57) |
| qatar | 1,297 | 64.59 | 64.73 | already matched to the digit — a source upgrade, no move |

The measure is written down before use: crude oil INCLUDING lease
condensate, EXCLUDING NGLs. The Energy Institute workbook (crude+NGL) was
not used and was unreachable anyway (403).

### (e) The LNG set

- **Four consumption figures from GIIGNL 2026's import table** (p.9,
  "LNG imports in 2025", Source GIIGNL/Kpler; world total 427.9 Mt):
  turkey **12.0** (carried 11.24), brazil **1.9** (1.499), mexico **0.4**
  (1.499), argentina **1.0** (0.7495). Net +0.31 Mt on a 427.9 world; M70
  re-runs the 0.5% reconciliation against `eia_lng_2025` before carrying.
- **Argentina's tank LANDED, and the M28 parser had missed it.** GIIGNL's
  terminal table (p.28, AMERICAS): *Escobar — Excelerate Expedient (FSRU),
  Offshore, total capacity 125,000 liq m³, 6 vaporizers, 6.1 MTPA,
  start-up 2011, charterer UTE Escobar (50% Enarsa, 50% YPF)*; p.27: the
  terminal lease "now extended until January 2029". **0.0525 Mt at 0.42
  t/m³** — a STORAGE figure, never the send-out. The row's country and
  site sit on their own line above the vessel row in the PDF text, which
  the M28 regex did not expect; its coverage counter saw three wrapped
  rows and not this one — a gap in the instrument, logged. Bahía Blanca
  is on the map list only, no table row, not staged.
- **The ten openings: two landed, two candidates, six refused with
  reasons.** The European route is GIE's ALSI inventory (daily LNG in
  tank by country, 10³ m³ LNG, read through the site's own JSON endpoint
  from the page): gas day **2025-12-31** — BE 421.59, DE 240.1, FR 484.11,
  FI 37, LT 42.66, NL 371.34, PL 131, ES 1,872.07, IT 621.36 (estimated),
  GR 193.86, HR 89.2, PT 354.82 (all confirmed but IT); the twelve sum to
  4,859.11 against the EU row's 4,859.1. By the M28 node map:
  **europe_nw 1,727.80 ×10³ m³ = 0.7257 Mt**, **europe_med 3,131.31 =
  1.3152 Mt**, both under their GIIGNL capacities (2.0286, 2.1813). The UK
  reports no data in ALSI for those days (pre- and post-Brexit series
  both N). India: JODI's last closing stock is **2024-09, 278.54 Mm³ =
  0.202 Mt** — tank LNG (no underground storage) but fifteen months
  stale; a candidate with the gap on its face, not recommended.
  southeast_asia: Thailand 308 + Philippines 62 Mm³ at 2025-12 = 0.268 Mt,
  partial (Singapore and Malaysia report nothing); a candidate, partial on
  its face. China, Brazil, Mexico, Egypt/Algeria: no stock series. Türkiye
  reports 5,276 Mm³ but that is underground storage plus tanks — the
  measure trap, refused. M60's reading travels with all of these: an
  opening decides WHICH tank, never HOW MUCH.
- **The switching price: failed, with a reference point.** Wood Mackenzie
  (20 March 2023, fetched): "coal will struggle below a price of US$80 per
  tonne ... gas switching prices of around US$10/mmbtu" — Europe, 2023,
  coal-to-gas, silent on Asia. The four Asian switchable tranches keep
  M16's fallback (iii), 303.01/t, now with a documented 2023 European
  figure above it.

### (f) The overland splits — what actually crosses, against what the model routes

| corridor | ceiling (M59) | the model routes | what the sources say crosses |
|---|---|---|---|
| caspian__china | 28.0 | 16.0 crude + 12.0 grain, at the ceiling | KTZ (05-12-2025): Jan–Nov 17.8 Mt through Dostyk, exports 9.2; **oil cargo 322,800 t**; KTZ (24-06-2025): Jan–May grain to China **328 kt** (Altynkol 155, Dostyk 173). Crude and grain ≈ 1.2 Mt/yr of ~30: **3–4%** |
| caspian__europe_med | 37.3 | 20.6 Mt of crude west through Georgia | GeoStat (04.03.2026): the whole railway carried **13.3 Mt** in 2025; "coke and refined petroleum products" 36.4% of it (38.2% of transit, 7.65 Mt); **crude petroleum is not a reported category**. The model's crude on this lane exceeds the railway's entire traffic |
| caspian__turkey | 5.0 | — | Georgian transit to Türkiye 10.8% of 7.65 Mt ≈ 0.83 Mt of ALL goods |
| russia__china | 43.9 | crude + grain | RZD via SeaNews (28-11-2025): 33.6 Mt in ten months, coal 13.7; oil and products reported only at Kamyshovaya, **192 kt**; **grain not reported** — a failed hunt |
| canada__united_states | 98.65 | — | commodity-matched at M59; nothing hunted |

No source publishes a capacity SHARE by commodity; what exists is
throughput by commodity, above. Narrowing `modelled_share` is curation
(M8's pattern) and moves as a set (M58.9) or not at all — the human's
second choice at the stop.

### Failed hunts, recorded so they are not repeated

Australia's APS workbook (timed out twice; data.gov.au down until
2026-10-22; retry at M70); Ukraine's national figure (not published since
2017); Türkiye's ministry page and MAPEG (empty); PPAC's FY total (image
tables; OCR would be needed); a 2025 Asian switching price (only the 2023
European figure readable); JODI openings for CN/BR/MX/EG/DZ (no series)
and TR (underground storage); the UK in ALSI (no data); the Energy
Institute workbook (403); the Russia–China grain split (RZD omits grain);
Sodir and the Energy Institute through the fetch tool (403 — Sodir was
read in the browser).

### THE STOP — two choices for the human

1. **The crude core's carried value.** Keep 1,000 (recollection, now
   bracketed by a sourced band 815.5–1,548.8 and said so), or move to a
   sourced anchor: the observed floor 815.5, or the equal-burden anchor
   1,096.6 (derived). Whatever is chosen, the band rides on the leaf and
   M71 sweeps every headline across it — which the stop table already
   shows will move only `hormuz_closed`'s bill.
2. **The overland shares.** Leave the four corridors at 1.0 with the
   measured throughput on each edge's face, or narrow them as a set off
   the table in (f) — e.g. caspian__china at the 3–4% the operator's own
   commodity figures imply — and re-baseline once at M70.

Reported, not asked: the duplicate was a stale figure in both places;
every production figure in the block landed on the crude-only measure
(Australia from EIA only); two European openings landed and the UK's did
not; argentina gets a 0.0525 Mt tank; all failed hunts above.


## M70 — the data: the figures enter the world (2026-10-21)

The human's two M69 choices applied, the M69 haul carried, the baseline
re-frozen once. `data/world.json` is rebuilt by `tools/build_world.py`;
every figure below is in the registry with the document it came from.
**Recollection leaves 77 → 33; sources consulted 72 → 85.** Nothing in
the engine's formulation changed; the loader gained two optional fields.

### What changed, leaf by leaf (50 changed, 12 added, 0 removed)

| leaf | before | after | source |
|---|---|---|---|
| crude `inelastic core` value, ×31 | 1,000.0 (recollection) | **1,096.6** (derived — the equal-burden anchor) with the band 815.5–1,548.8 ON the leaf | M69 (c); the human's choice |
| norway production crude | 89.6317 | **92.5198** (1,858 kb/d) | eia_ies_2026; Sodir cross-check 0.1% |
| united_kingdom production crude | 34.8568 | **28.8267** (native kt) | desnz_et310_sep26 |
| india production crude | 34.8568 | **28.9311** (581 kb/d) | eia_ies_2026; PPAC monthly corroborates |
| argentina production crude | 39.8363 | **39.5375** (794 kb/d) | eia_ies_2026; IAPG/SE 2% above |
| australia production crude | 14.9386 | **12.2497** (246 kb/d) | eia_ies_2026 (APS workbook: retry) |
| turkey production crude | 4.9795 | **6.2244** (125 kb/d) | eia_ies_2026; ministry via press 131 |
| ukraine production crude | 2.4898 | **1.5437** (31 kb/d) | eia_ies_2026 |
| qatar production crude | 64.734 | **64.5846** (1,297 kb/d) | eia_ies_2026 — the same figure, now sourced |
| europe_med production crude | 9.9591 | **4.7057** (94.5 kb/d: Italy, Croatia, Greece) | eia_ies_2026 |
| turkey / brazil / mexico / argentina consumption LNG | 11.24 / 1.499 / 1.499 / 0.7495 | **12.0 / 1.9 / 0.4 / 1.0** | giignl_2026 imports table |
| argentina LNG store (NEW) | — | capacity **0.0525** Mt (125,000 m³ Escobar FSRU), opening 0 | giignl_2026, the M28 parser's headerless-row fix |
| europe_nw LNG opening | 0.0 | **0.7257** Mt (1,727.80 ×10³ m³) | gie_alsi, gas day 2025-12-31 |
| europe_med LNG opening | 0.0 | **1.3152** Mt (3,131.31 ×10³ m³) | gie_alsi |
| caspian__china capacity | 28.0 | **1.12** = 28.0 × 0.04 | share derived: KTZ oil + grain |
| caspian__europe_med capacity | 37.3 | **19.2841** = 37.3 × 0.517 | share derived: GeoStat, upper bound |
| caspian__turkey capacity | 5.0 | **1.9** = 5.0 × 0.38 | share derived: GeoStat transit |
| russia__china capacity | 43.9 | **5.268** = 43.9 × 0.12 | share derived: RZD, upper bound |

The four corridors now carry the M8 product on the edge —
`capacity_real × modelled_share` — and the loader checks it exactly as
it checks a chokepoint's; `test_an_overland_ceiling_is_a_real_capacity_
times_a_modelled_share` pins the set. The band is loader-carried,
solver-ignored, and `test_a_banded_value_sits_inside_its_band` pins it.

### The baseline, before and after

| | pre-M70 | M70 | move |
|---|---|---|---|
| bill | 36,356.2599 | **37,116.5441** | +760.2842 |
| carrying charge | 24,048.8945 | 24,517.3563 | +468.4618 |
| freight (bill − carry) | 12,307.3654 | 12,599.1878 | +291.8224 |
| unmet demand | 0.0 | **0.0** | — |
| chokepoint saturating | none (max 0.572) | **none (max 0.592)** | — |
| edges at their ceiling | caspian__china__pipe, russia__china__pipe, russia__europe_nw__pipe | the same three **plus caspian__china (1.12) and caspian__europe_med (19.28)** | the narrowed corridors bind |
| flow drift vs month 1 (seasonal world) | 8.221 Mt | 8.221 Mt | unchanged |
| LNG balance | reconciled | reconciled (the invariant test passes) | +0.31 Mt net demand |

**The two predictions, measured.** (i) *A changed core VALUE moves
nothing in the baseline*: the new world solved with every core reset to
1,000 gives bill 37,116.544081 against 37,116.544081 and a maximum flow
gap of **0.000e+00** — exact. (ii) *Each sourced LNG opening raises the
bill by opening × carry*: true to the tonne where the store was idle —
**europe_nw 0 → 150.256 = 0.7257 × 207.05** — and modified where the
store was already in seasonal use: europe_med's carry went 60.42 →
311.49 (+251.07), its frozen floor costing 272.31 while the stock it
used to build above zero now builds above 1.32 (39.18 of seasonal
carry remains). The carry delta decomposes exactly: europe_med +251.07,
europe_nw +150.26, the US grain silo +36.53, china's spare LNG tank
+23.96, argentina's new tank +4.53, brazil +2.12 = **+468.46**; the last
four are cycle stores and spare tanks moving under the new grain and
LNG flows, not frozen stock. (The dataset's LNG carry is 207.05 $/t-yr;
the notes have rounded it to 207.06 since M31 — the data is right.)

### What rerouted — 165.5 Mt gross, and the corridor finding on screen

The narrowed Kazakhstan–China corridor (28 → 1.12 Mt) stops carrying
Caspian crude (15.98 → 0.19) and grain (12.02 → 0.93). **The crude goes
where it goes in reality: by the BTC pipeline to Ceyhan (+19.05, to
55.6 of its 59.75 ceiling) and on by tanker to Mediterranean Europe —
Türkiye relays 20.61 Mt** (inflow 55.94, consumption 41.56, outflow
20.61 to europe_med, by month 1.45–2.19). The Georgian corridor still
binds at its narrowed 19.28 (crude 17.03 + grain 2.25). Russian grain
leaves the China rail lane (27.81 → 4.93, at 94% of the 5.27 ceiling)
and the world's grain re-sorts: canada → china +15.6, ukraine →
southeast_asia +14.9, russia → north_africa +14.9, ukraine →
north_africa −14.9, southeast_asia → china −9.5. Gulf crude swaps
destinations at a freight tie (oman → europe_med −25.1 / oman → china
+25.1, saudi → india +8.6 / → china −8.6). Norway's extra 2.9 Mt goes
to the UK (+6.0) rather than europe_nw (−3.1, made up by West Africa).

### What the data said back

- **The 2022 backtest's cargo moved for the first time in seven data
  milestones**: the Asian LNG shortage reads **29.2**, not 28.9 Mt, and
  japan's switchable slice goes 8.77 unserved, not 8.55. M70 added 0.31
  Mt of net LNG demand and froze 2.04 Mt of European tankage at sourced
  openings; consistent with +0.3, not decomposed — recorded as such in
  the re-pin.
- **The Suez detour costs more freight on the hardened world** (381.6
  against 262.6; freight_pct 2.08 → 3.02): with less Caspian crude
  reaching the Mediterranean by land, more of what Suez carried sails
  round when it closes.
- **The duration console at a May belief reads 47,507.4** against the
  pre-M70 45,581.6 (unmet 13.9 against 12.3) — the figure the
  regenerated `duration_scorecard.json` must match to the digit (M71
  checks).
- **europe_med's 2009/119 obligation level 37.154 → 38.450**: 90 days of
  NET imports, and the node's sourced production fell 5.25 Mt — the
  arithmetic, still met by the 44.76 opening.
- **A cut-off crude node now prices at 1,073.0513** = 0.93 × 1,096.6 +
  0.07 × 760.19 (dual 1,096.6, bound −23.5487): the M17 identity with a
  sourced core. 983.2133 had survived seven datasets because none
  touched the core value; this one did, on purpose.

### Driven live

Mediterranean Europe's panel: store `terminal_tanks` **"1.3 Mt opening,
2.2 Mt capacity (0.9 Mt of room to build)"**, stock 1–2 Mt by month,
months of cover 0.4–0.7. Norway's panel: **"produces 92.5 of 92.5 Mt
capacity"** where a recalled 89.6 stood. `hormuz_2026_timed` under a May
belief: **47,507.4**, unmet 13.9 Mt, the MISJUDGED stamp, zero console
messages. (Regions were selected through the page's own `selectNode`,
the click handler's target, because the pane rendered the SVG labels
off-canvas.)

### The scorecards

Every scorecard a direction test reads was archived under
`snapshots/pre_m70/` and **the expectation for each was written in
`snapshots/pre_m70/EXPECTATIONS.md` and committed (`4018a15`) before any
was regenerated**; the regeneration ran after. M71 scores the table.

### What the hardened world does NOT represent (the M8 treatment)

A corridor's commodity share is observed throughput, not a published
capacity split — an upper bound on two edges, the operator's own mix on
one, an extension on the fourth. A sourced LNG opening is a gas-day
reading frozen as a floor; no seasonal argument was made for it, so
these two stores hold, they do not cycle. A band on a stop-price is the
honest width of what was never observed; the carried value inside it is
a precedent-based anchor the human chose, never a measurement of where
demand stops.

### The regeneration, scored — and four tripwires that fired on one cause

Thirteen tools regenerated every scorecard a direction test reads, after
`snapshots/pre_m70/EXPECTATIONS.md` was committed (`4018a15`). Nine
expectations held: 2022 still draws 100% at month 3 with zero unmet; the
81.3273 Mt strait identity is exact in every storage row; japan's pin
still costs 0.0 (the tie survives; ties 10 → 11 with argentina's tank);
the clock identity holds at 1.1e-10 with both terms' signs kept (cycle
+286.84, seasons −131.07); the US grain trough stays in month 8
(amplitude 1.0878 → 1.0725); 2022 scores zero on duration (largest regret
2.18) and, on foresight, **exactly 0.0** where M59 had 0.0578 — the
russia__china grain lane that made the near-tie is capped at 5.27 now;
the duration console's 47,507.4 is the regenerated scorecard's to the
digit; the census falls to 33 leaves (inert 14) with the LNG switchable
group (4,078.5) on top and every production leaf gone. **Four were wrong,
all on the LNG channel, and they share a mechanism visible in the files:**
the value of foresight **31.59 → 37.52 Mt**; the implied fear **0.17358 →
0.05945**; the implied hazard **0.0593 → 0.0463**; the 2026 event's unmet
with no release **0.24 → 8.18 Mt**. `fear_scorecard.where_the_fear_sits`
now lists europe_med 1.315 and europe_nw 0.726 — **the two FROZEN
openings are counted as stock held at the seam**, so a far smaller fear
reaches the extraction's target; and the same frozen floors took 2.04 Mt
out of the free European tankage the world used to pre-build in. The
crude side is the sourced production block: ~17 Mt/yr less world crude
surplus, so the 2026 twin's crude gap widens 24.1 → 31.2.

**Four direction tests fired, and they are STOP-and-report, not re-pins**
(the Phase 15 spec's own rule). `test_the_implied_fear_extraction_
direction_holds` (the window-sensitivity rows moved with the implied p);
`test_the_implied_hazard_extraction_direction_holds` ("the fearless
baseline holds 3.1690 Mt in month 1, where M58 measured korea's mandated
floor of 1.1281" — 3.169 = 1.128 + 1.315 + 0.726, the mandate plus the
two frozen floors: the test's premise that only the mandate is held
without fear is exactly what a frozen opening breaks);
`test_the_pooling_premium_scorecard_direction_holds` (japan's seam stock
0.0 → 0.041 under the hedge — the tie landing differently with 2.04 Mt
less spare tankage elsewhere); and `test_the_location_determinacy_table_
is_committed` (M61's instrument reads japan's free edge at 6.111 where
the M60 probe's bisection reads 5.984 — the two agreed to 1.4e-4 on the
old world; one of them is answering a different question now, and the
only new thing in the LNG system is the frozen floors).

**THE QUESTION FOR THE HUMAN: FLOOR or CYCLE for the two European
openings.** The spec and M70 wrote them as FLOOR stores — the stock
held, the baseline paying its carry, the spec's own prediction (ii)
measured exactly. But ALSI is a daily series showing the same seasonal
swing that JODI's monthly series showed for japan and korea, which is
M30/M31's argument for the CYCLE rule: working stock with a seasonal job
draws by the seam and rebuilds by autumn, and is not counted as
precaution. Frozen, 2.04 Mt of observed stock sits in the tanks the
world pre-built in and the fear extraction counts it as fear. The choice
is per store and the human's (M30); it is proposed as **M70.5**. Until it
is made, M70 is STOPPED with those four tests red and the reason on
their faces; the three failures that were plain consequences of the data
(2022's foresight value, M62's argentina exclusion, the regenerated
severity sweep) were re-pinned or regenerated with their reasons.


## M70.5 — the European openings cycle (2026-10-21)

The human's choice at M70's stop: the two European LNG openings sourced
from GIE ALSI (europe_nw 0.7257 Mt, europe_med 1.3152 Mt; gas day
2025-12-31) are CYCLE stores, not FLOOR stores. The argument is M30/M31's,
applied per store: ALSI is a daily series showing the same seasonal
swing JODI's monthly series showed for japan and korea — working stock
with a seasonal job, drawn through winter and rebuilt by autumn, closing
>= opening. One builder line per store (`boundary: "cycle"`) and the
note rewritten; nothing else in the dataset moved. Five cycle stores now
(the US grain silo, japan, korea, and the two European tanks).

### The baseline, before and after the flip

| | M70 (floor) | M70.5 (cycle) | move |
|---|---|---|---|
| bill | 37,116.5441 | **36,942.4004** | −174.1437 |
| carrying charge | 24,517.3563 | 24,341.2861 | −176.0701 |
| freight (bill − carry) | 12,599.1878 | 12,601.1143 | +1.9264 |
| unmet demand | 0.0 | **0.0** | — |
| chokepoint saturating | none (max 0.592) | **none (max 0.594)** | — |
| determinate prices | — | **unchanged** (the snapshot diff reports none) | — |

**The carry saved is NOT the two openings' frozen rent.** M70 measured
the frozen floors at 422.6 of rent (europe_med 311.49, europe_nw
150.26); cycling them saves 176.07, because the LP re-sites seasonal
stock rather than abolishing it: europe_med −169.11, europe_nw −127.06,
**china +108.59, brazil +11.52**. The two European tanks do what japan's
and korea's do — europe_nw drains to zero in month 1 and rebuilds in
months 10–12; europe_med drains to zero by month 7, rebuilds from
August and touches its 2.18 Mt capacity in October–November — and the
seasonal LNG stock the world still wants to hold moves into china's and
brazil's spare tanks. In the annual production mix 1.3152 Mt of US LNG
displaces Qatari LNG one for one (qatar 76.446 → 75.131, US 99.428 →
100.743).

### The sensitivity record gets its producer

`tools/m70_tranche_sensitivity.py` is the committed tool
`snapshots/tranche_sensitivity.json` never had (the M70 open bug):
24 cases on both Phase 4 backtests, the fear-only ladder, the reference
row solved in the same run, on the COLLAPSED world (M24's rule). First
honest run: **24 of 24 cases hold every conclusion on both backtests**
(LNG through Hormuz 0, crude 215.83, grain 28.15, unmet 184.88, every
captive core fed; 2022: Europe served, cores fed, shed price-sensitive
only, unmet 29.23) — and the 2022 shed's GEOGRAPHY moves in four cases,
reported in the record's diagnosis column, never as a flip: a buyer's
switchable value ×0.8 makes that buyer the cheapest to drop (india or
china joins japan), and japan's or korea's ×1.2 hands its place to
china. The ladder reproduces M19's peel: Qatar's sales 79.45 → 61.45 at
severity 1.0, flat to 2.5, and between premiums 260.42 and 312.50/t
(against the 303.01 stop-price) all 67.299 Mt of switchable demand stops
buying at once.

### The regeneration, scored — fifteen tools, all exit 0 (driver 1 h 25 min under a shared CPU)

Every row below was written in `snapshots/pre_m70_5/EXPECTATIONS.md`
and committed (`c060bc7`) before the first tool ran. **Ten held, five
wrong** — and the five wrong share a cause that M70 had not seen,
stated after the table.

| instrument | expectation | measured | verdict |
|---|---|---|---|
| fear (M40) | implied p back to 0.17358 ± 0.02 | **0.15171** (M70 0.05945; pre-M70 0.17358); carry ±20% → 0.227 / 0.080; window −1/+1 → 0.196 / 0.104 | **wrong by 0.002**, in the predicted direction |
| rolling (M48) | fearless baseline = korea's 1.1281 mandate; hazard 0.0593 ± 0.005 | fearless **1.128** in every reading month; hazard **0.0587** (M70 0.0463; pre-M70 0.0593); ratio to the arithmetic 1.031; held 5.49 / 4.95 / 5.13 Mt | **held** — the M70 tripwire clears |
| foresight (M36) | identity holds; value falls back toward 31.59 ± 2.5 | identity holds (39.5633 == 39.5633); value **37.52 → 39.56**, UP by **2.0409** — exactly the two openings (0.7257 + 1.3152) | **wrong in direction**; see the cause |
| hormuz 2026 | 81.327 identity; twin's LNG gap closes back toward 0.24 | 81.3273 identity exact; no-authorisation unmet **8.1776 → 8.1776, identical to the digit** (only its months move: 4.17/3.61/0.34 → 3.05/2.74/2.38); crude twin 31.18 unchanged | **wrong**: the gap was never the floors' doing |
| duration (M67) | 2022 zero; asymmetry > 10:1; too-short < 10%; too-long < 15% | 2022 zero (2.18); asymmetry **22.2 → 16.9**; too-short 7,918.95 → 8,078.39 (+2.0%); too-long 355.96 → **476.78 (+33.9%)**, extra unmet 0.34 → 1.62 Mt; bracket holds everywhere | **wrong on the too-long side** (same cause) |
| ownership (M62) | japan seam 0.0; premium ±10% of 503; S* unchanged; binds europe_nw | japan **0.0000** (M70 0.041); premium **508.99** (+1.1%); S* **10.1569**, identical; binds europe_nw; confirmation agrees with the new fear file (5.162 / 5.162) | **held** — the M70 tripwire clears |
| location (M61) | agrees with M60 within resolution again | **gap 1.6e-04 Mt, agrees** — once run in order; the 0.127 at M70 was the driver running M61 BEFORE M60 (two worlds compared); baseline no ties, seam ties 11 | **held**, and the M70 firing explained |
| M60 trial | row (a) 0.0; free seam total ~12.5 ± 0.3 | row (a) 7.3e-12; free seam total **14.5258, identical to M70** — europe_nw leaves the free list, china 8.68 → 9.81 and brazil 0.43 → 0.67 take exactly its place | **wrong on the total; the invariance is the finding** |
| clock (M64) | identity < 1e-9; cycle term + and larger; seasons − | identity **0.0**; cycle +286.84 → **+288.77** (five stores listed); seasons −131.07 → −131.08 | held |
| census (M56) | 33 leaves, same top group | 33 leaves, 20 inert, top group 4,078.5 — identical | held |
| seasons (M32) | trough 8; amplitude ±1% | trough 8; the whole closing path identical to the hundredth | held |
| 2022 reserve (M25) | unchanged in kind | draws 100% at month 3, unmet 0.0 | held |
| national (M54) | korea's mandate cost unchanged to 0.01 | binds in 11 months, shadow price 80.0296 identical; cost **89.8595 → 86.9129** | **wrong**: not gas-local once Europe's tanks swing |
| severity sweep | LNG tipping within ±5% | no flip on the tranched grid in either world (LNG at 0 from severity 0, as M19 recorded) | held, trivially |
| tranche sensitivity | first committed run; replays by construction | 24/24 hold on both backtests; the 2022 shed geography moves in 4 (diagnosis column) | the instrument exists |

**The cause the five wrong rows share, and it is M62's identity wearing
a cycle store.** A cycle store must CLOSE at its opening (M30's rule),
so every tonne it draws is a tonne it owes back by December — and in a
shocked year that rebuild is DEMAND, tonne for tonne, exactly as the
national obligation was at M62 ("extra stock held == demand not
served"). Frozen as floors, the two openings were a 2.04 Mt pre-build
the dataset had done for free: the surprise world inherited it, the
foresight world did not need to build it, and the too-long believer
never owed it. Cycled, they are a decision: foresight pre-builds the
2.04 (value of foresight +2.0409, to the fourth decimal), the surprise
world finds the tanks empty and owing, and a belief that runs too long
drains them past the truth and rebuilds them dear (too-long +120.8, its
extra unmet +1.28 Mt). The fear extraction is the same arithmetic from
the other side: with nothing frozen at the seam the fear buys the whole
target again, and the implied p returns most of the way. None of this
was visible at M70, because a floor store never owes anything.

**And two things the cycle world is INDIFFERENT to, each a finding.**
(1) The Hormuz twin's no-authorisation gap is 8.1776 Mt under floors
and 8.1776 under cycles — the digit does not move, only the months do.
M70 blamed the frozen floors for it; the flip proves it is the sourced
crude production block's doing, via M26's mix rule (less crude surplus
means crude takes more of the throttled strait and LNG is what goes
short), and the SPR release erases it by VACATING the strait. (2) The
world's foresight LNG seam total is 14.5258 Mt whether the European
tanks hold 2.68 of it (floors) or 1.26 (cycles): china and brazil take
up exactly the difference. The quantity is determinate and the
location is a tie — M60's finding on a third instrument.

### Two tripwires the full suite fired AFTER the scoring — one a classifier bug, one a finding

The first full run read **346 passed, 2 failed**. Neither was among
M70's four; both are the cycle world's doing.

**`test_the_implied_hazard_extraction_direction_holds` — "the FEARLESS
baseline grew fear-held plateaus, which is a contradiction in terms —
the classifier is wrong".** It was. The plateau classifier in
`tools/m48_rolling.py` (M48, amended at M58 to set mandate-held months
apart) counted six store-months in the fearless baseline as held by
dread: argentina's 0.0525 Mt tank full through months 8–11, brazil's
full in month 8, europe_med's full in month 11 — every one of them
**flat AT CAPACITY**, held by its wall (M61's `physics` basis), not by
fear. The same mis-attribution M58 fixed one bound down. Capacity-held
months are now a third class, recorded apart
(`capacity_held_store_months_*`); the corrected classifier reads the
fearless baseline at **0 fear-held, 10 mandate-held, 6 capacity-held**,
and the rolling scorecard was regenerated with it. The test gained one
line: the record must carry the class.

**`test_the_national_backtest_direction_holds` — "the korea gas mandate
moved a determinate price somewhere else — its footprint stopped being
local".** It has, and this one is a finding, OVERTURNED deliberately
and pinned as the measured thing it is (M57's precedent). On the
floor world no determinate price moved away from korea; on the cycle
world korea's 1.128 Mt floor shifts the WORLD's seasonal LNG build by
one month (china's tank starts filling in month 6 instead of 5), and
because every importer's LNG forward curve is the carry staircase
anchored at that build, **each annual LNG price moves by exactly 7/12
of the monthly cryo rent — 10.0649/t at 8 of 12 importers (china
10.81, the tank holder's own kink) — while no crude or grain price
moves at all** (largest non-LNG move 0.0). The mandate's QUANTITY
effect is still local; its PRICE footprint travels through the
calendar. The test now pins the LNG-only, one-carry-step shape; the
tool's "the footprint is local" sentence is conditional on its own
number. The mandate's cost moving 89.86 → 86.91 (my wrong expectation
above) is the same mechanism seen from the bill.

### The M70 tripwires, re-read against the chosen world

| test | at M70 | at M70.5 | what was done |
|---|---|---|---|
| `test_the_implied_fear_extraction_direction_holds` | window −1 month 0.06013 vs 0.23628 pinned | window −1/+1 **0.19585 / 0.10396**, base 0.15171 | re-pinned with the reason (the only tripwire the chosen world still moved) |
| `test_the_implied_hazard_extraction_direction_holds` | fearless baseline 3.169 vs korea's 1.1281 mandate | fearless **1.128** in every reading month; hazard 0.0587 | cleared itself — nothing touched |
| `test_the_pooling_premium_scorecard_direction_holds` | japan seam 0.041 vs 0.0 | japan **0.0000** | cleared itself — nothing touched |
| `test_the_location_determinacy_table_is_committed` | M61 free_to 6.111 vs M60 edge 5.984 | gap **1.6e-04** once run in ORDER | explained: a driver-ordering artifact; the tool records `trial_predates_world`, the test fails by name on it |
| `test_the_sensitivity_records_exist_and_one_replays_live` | stale, no producer | replays by construction | `tools/m70_tranche_sensitivity.py` |

Nothing was widened. The console's **hazard** default was the one
figure still hardcoded in `mapview.py` (0.05932, M49; M62.5 left it
"stale only in the fifth decimal") — this round's hazard is 0.0587 and
the page would have shown 5.93; `IMPLIED_HAZARD` now reads
`rolling_scorecard.json` as `IMPLIED_FEAR` reads the fear file, and the
guard test checks both.

### Driven live

The console's fear input reads **15.17** from the regenerated
scorecard (no literal, no restart drift). Mediterranean Europe's panel:
store `terminal_tanks` "1.3 Mt opening, 2.2 Mt capacity (0.9 Mt of room
to build)", stock by month **0 0 0 0 0 0 0 1 2 2 2 1** — the cycle on
screen. `hormuz_2026_timed` loaded with "the world fears: these shocks"
at the implied p: **37,775.1** against the scorecard's insurance table
at p = 0.1517 (0.8483 × 37,326.27 + 0.1517 × 40,285.21 = 37,775.14),
unmet 0.4 Mt (= 0.1517 × 2.383); the HEDGED stamp in the alarm ink;
three chips naming their months; zero console messages.

### What the cycle world does NOT represent (the M8 treatment)

A cycle store returns to its opening by December because the rule says
so, not because anyone refills European tanks on a schedule; the
rebuild obligation that drives this round's five wrong rows is the
periodic boundary doing its job, and a model with a longer horizon would
spread it. The two tanks drain first-chance for the same reason japan's
and korea's do (M25's rule: a riskless model holds stock only for
arbitrage or a bound) — ALSI's real winter path is not reproduced, and
is not claimed. The implied p, the hazard and the pooling premium
remain model- and event-conditional readings, never estimates of the
world's.


## M71 — the re-run and the sweep: what the data moved, and how much of each headline is data (2026-10-21)

Two data products, both regenerable by one command and both guarded:
`tools/m71_rerun.py` → `snapshots/hardening_scorecard.json` (M58's
pattern extended to every instrument Phases 13 and 14 added — 37 rows,
before / floor world / after, the expectation per row written before
the number was read) and `tools/m71_sweep.py` →
`snapshots/stop_price_sweep.json` (twelve headlines at the band's floor,
the carried value and the ceiling, the band read from the dataset leaf,
the carried column cross-checked against the committed scorecards).

### (a) The headline table — 37 rows: 18 held, 19 moved as predicted, 0 unexpected

The quotable rows (the full table is the record):

| instrument | headline | before (pre-M70) | floor world (M70) | after (M70.5) | verdict |
|---|---|---|---|---|---|
| baseline | bill | 36,356.26 | 37,116.54 | **36,942.40** | moved as predicted |
| M26 | the strait's total in the window | 81.3273 | 81.3273 | **81.3273** | held |
| M26 | twin's gap (no tanks) | 253.64 | 260.81 | 260.81 | moved as predicted |
| M26 | gap with tanks, no release | 0.2393 | 8.1776 | 8.1776 | moved as predicted |
| M32 | US grain trough month | 8 | 8 | 8 | held |
| M36 | value of foresight (Mt) | 31.594 | 37.522 | **39.563** | moved as predicted |
| M36 | 2022 knowledge-sensitivity | 0.0578 | 0.0000 | 0.0000 | moved as predicted |
| M40 | implied fear | 0.17358 | 0.05945 | **0.15171** | moved as predicted |
| M40 | japan's seam at the implied p | 0.0 | 0.0 | 0.0 | held |
| M54 | months korea sits at its floor | 11 | 11 | 11 | held |
| M54 | cost of the mandate | 89.86 | 89.86 | 86.91 | moved as predicted |
| M54 | the mandate's far price footprint | 0.0 | 0.0 | **10.81** | moved as predicted (overturned at M70.5) |
| M48 | implied hazard | 0.0593 | 0.0462 | **0.0587** | moved as predicted |
| M48 | fearless holding, month 1 | 1.128 | 3.169 | 1.128 | held |
| M62 | pooling premium | 514.76 | 503.41 | **508.99** | moved as predicted |
| M62 | the frontier S* / binds first | 10.1286 / europe_nw | 10.1569 | 10.1569 / europe_nw | moved / held |
| M61 | M61 vs M60 free-edge gap | 1.4e-04 | 0.1269 | **1.6e-04** | held |
| M60 | cost of pinning japan | 0.0 | 0.0 | 0.0 | held |
| M60 | foresight LNG seam total | 12.537 | 14.526 | 14.526 | moved as predicted |
| M64 | clock alone | 0.0 | 0.0 | 0.0 | held |
| M67 | one month too short / too long | 6,869.99 / 299.05 | 7,918.95 / 355.96 | **8,078.39 / 476.78** | moved as predicted |
| M67 | asymmetry | 23.0 | 22.2 | **16.9** | moved as predicted |
| M67 | 2022 largest unmet under any belief | 0 | 0 | 0 | held |

The no-scarcity rows did not move at all — 2022's zeros on three
instruments (M25, M36, M67) — exactly as the spec required. The
standing identities, re-read from this round's own records: the strait
total's spread across the three binding storage rows 0.0 (the IEA-wide
release row has sat BELOW the ceiling since M57's split, min
utilisation 0.18, and is listed apart rather than averaged in); the
release identity residual 0.0; value of foresight minus the pre-build
0.0; M62's closure gap 0.0 and extra-stock-equals-unmet gap 0.0; the
clock alone 0.0 and the decomposition closing to 0.0; the M61/M60 gap
1.6e-04 with the trial measured AFTER the world it is checked against.

### (c) The sweep — eleven headlines robust, one bracketed

| headline | floor 815.5 | recollection 1,000 | carried 1,096.6 | ceiling 1,548.8 | reading |
|---|---|---|---|---|---|
| baseline bill | 36,942.40 | 36,942.40 | 36,942.40 | 36,942.40 | robust |
| hormuz_2026 bill / unmet | 146,263.47 / 184.88 | same | same | same | robust |
| **hormuz_closed bill** | **342,986.92** | 363,183.43 | **373,757.86** | **423,258.45** | **BRACKETED** |
| hormuz_closed unmet (Mt) | 428.8594 | 428.8594 | 428.8594 | 428.8594 | robust |
| M67 one month too short / too long | 8,078.39 / 476.78 | same | same | same | robust |
| M67 asymmetry | 16.94 | same | same | same | robust |
| M62 pooling premium | 508.99 | same | same | same | robust |
| M40 world LNG seam at the implied p / event unmet | 5.162 / 2.383 | same | same | same | robust |
| M64 census top group (LNG switchable ×4) | 4,078.45 | same | same | same | robust |

Every carried value agrees with the committed scorecard that measured
it (worst gap 2.1e-04 on the fear seam, rounding in the record). **The
one bracketed headline moves by arithmetic: 109.466 Mt per dollar on
either side of the carried value** — the crude core tonnes a permanent
Hormuz closure strands — so the bill is the value times a FIXED
shortfall, and the unmet does not move by a tonne. Read beside M69's
preview on the pre-M70 world (328k–396k, unmet 411.539): the sourced
production block raised the stranded core from 411.5 to 428.9 Mt and
the band's width in bill terms from 68k to 80k, and the shape is the
same line. **Everything the kickoff named — M67's regrets and
asymmetry, M62's premium, M40's implied fear — is robust across the
band by construction**: the core never binds in a world that is not
short of crude (M64's depth rule), and the 2026 event, timed or
permanent-throttled, strands only the margins. The implied fear is
swept through its seam and event unmet at the carried p: identical to
the fourth decimal at every value, so the extraction would land on the
same p — stated as the construction it is rather than re-run four
times.

### (d) The census compared — 77 → 33 leaves, same aim, one question asked twice

Inert 19 → 14. **Everything that was load-bearing and got sourced has
LEFT the list**: 44 leaves — the crude core ×31 (the top fifteen of
twenty before the round), norway's crude production (the highest
non-tranche leaf), the UK's, india's and the rest of the production
block, the four LNG consumptions, the two openings. Nothing became
load-bearing that was inert; `caspian.consumption.grain` became inert.
**What is still load-bearing and unsourced — the next round's hunt
list, in rank order:**

| rank | leaf | value | leverage | the document that would retire it |
|---|---|---|---|---|
| 1–3, 6 | china / india / south_korea / japan `switchable` LNG stop-price | 303.01 | 1,510.7 / 1,091.5 / 1,076.8 / 752.4 (group 4,078.5) | a gas-to-coal parity document (M16's fallback iii was never retrieved) |
| 4 | north_africa production LNG | 13.49 | 1,042.3 | GIIGNL 2026 exports table — the document is already in hand (`giignl_2026`), a quick win |
| 5 | iraq consumption grain | 5.0 | 1,000.0 | USDA PSD / FAO balance sheet |
| 7 | uae consumption grain | 2.0 | 400.0 | the same |
| 8 | norway production LNG | 4.50 | 340.2 | GIIGNL 2026 exports table, the same quick win |
| 9–10 | kuwait / qatar consumption grain | 1.0 / 0.8 | 200.0 / 160.0 | USDA PSD |

The reading is the one M64 left: a stop-price is load-bearing only in a
shock deep enough to reach its own tranche, and the LNG `switchable`
value is now the top of the list because `hormuz_2026` strands exactly
those slices. It was M16's fallback (iii), "$6/MMBtu, the recalled
middle", and it prices the Phase 4 overshoot, M19's peel, M62's induced
shortage (303.01/t to the digit) and the top of this census.

### (e) Direction tests re-armed

Every direction test is green against the regenerated scorecards, and
the sweep has its own guard,
`test_the_stop_price_sweep_still_brackets_the_scorecards`: the sweep's
band must be the dataset's; the carried column must agree with the
committed scorecards; `hormuz_closed`'s bill must stay monotone in the
value and its unmet must not move; the kickoff's headlines must stay
robust. A firing is a STOP-and-report — "band" is the sourced interval
on a value, never a tolerance on a test.

### Driven live

`hormuz_2026_timed` under "the world expects this to last: until month
5" (one month short): **47,630.1**, unmet 16 Mt, against the
regenerated duration scorecard's 47,630.1184 / 15.948; the MISJUDGED
stamp ("expected to end in May; it ran on to Jun: caught out"); zero
console messages.

### What the sweep does NOT represent (the M8 treatment)

A band on a stop-price is the honest width of what was never observed,
and sweeping it tells you which headlines a wrong guess could move —
not where demand actually stops, not a forecast, not a per-nation
preference. "Robust across the band" means the core never bound in
that world; it is a statement about the SHOCK's depth, and a deeper
shock than any shipped here could bring the core into play on every
instrument at once. The bracketed bill is a line through a fixed
shortfall, and the shortfall itself (428.86 Mt) is the dataset's
production and demand figures, which this phase sourced but did not
make true.

**PHASE 15 IS COMPLETE.** The build STOPS here for the human's
confirmation before Phase 16.


## M72 — the probe: what risk aversion does to a hedge, measured before anything was built (2026-10-26)

`tools/m72_probe.py`, `snapshots/risk_probe.json`; thirteen expectations
git-committed (`6a2bedf`) BEFORE the first number was read, scored by
the probe from its own run: **12 held, 1 wrong** — and the wrong one is
the phase's headline, wrong in its letter and confirmed in its
substance. Four runs to get here: the first mis-stated the effective
weight by a factor of the risk weight (the CVaR rows' multipliers sum
to λ, not to 1, because the threshold column η carries cost λ — so
`w_s = (1 − λ) p_s + μ_s`, with the NORMALISED tail composition μ_s/λ
summing to 1), the second crashed on the head block's inequality duals,
the third hit the shipped hedge's refusal of a zero-probability branch
at the λ = 1 corner. Each fix is in the tool; the expectations were not
touched.

### The theorem, exact: with two branches risk aversion relabels the fear

| | toy (27 cells: p ∈ {0.05, 0.2, 0.5} × λ ∈ {0.25, 0.5, 1} × α ∈ {0.5, 0.9, 0.99}) | the real 2026 question at p = 0.15171, α = 0.9, λ ∈ {0.25, 0.5, 0.9} |
|---|---|---|
| CVaR objective vs the plain hedge at p′ | worst gap **0.00e+00** | worst relative gap **4.5e-15** |
| seam stock | worst gap **0.00e+00** | world LNG seam gap **1.3e-08 Mt** |
| the closed form | `p′ = p + λ(1 − p)` (tail inside the event, α ≥ 1 − p); `p′ = p(1 + λα/(1 − α))` (tail straddling both) | the first regime (1 − p = 0.848 > 0.1) |

Both regimes exact. **M40's implied fear has always been a
risk-adjusted probability.** The minimax corner (λ = 1, α = 0.99)
reproduces a hand-built min-max LP to 0.00e+00.

### CVaR is a hedge at endogenous risk-adjusted weights — and that is all it is

With three branches the effective weights `w_s = (1 − λ) p_s + μ_s`
sum to 1 (gap 1.1e-16 on the toy), every w_s ≥ 0, and **the plain hedge
AT THOSE WEIGHTS reproduces the CVaR objective** — toy 2.3e-13, the
real four-branch question ≤ 1.0e-14 relative at every λ. So a risk
weight never produces a plan a reweighted hedge could not; what it adds
is the RULE for the reweighting: the tail is whatever the plan makes
dear, and the weight moves from the quiet and the SHORT branches to the
truth and the LONG one. On the real three-duration question at λ = 0.25:
quiet 0.848 → **0.636**, ends-month-5 0.0506 → **0.038**, ends-month-6
0.0506 → **0.162**, ends-month-7 0.0506 → **0.164**. The two monotone
theorems hold on both worlds (E[plan] non-decreasing, CVaR
non-increasing in λ, tolerance 1e-9 toy / 1e-6 real).

### The duals under effective weights

Each branch's conditional price — the raw IN-row dual plus the
shortage-bound term, both divided by w_s — agrees with the plain hedge
at w to **0.00e+00** in every cell tried (three branches × two months).
The toy's branch-month duals all sit at KINKS: the objective is
piecewise linear in the right-hand side and the raw dual is one end of
the range between the two one-sided derivatives — 6 of 6 inside their
ranges, the M2/M3 kink kinds wearing a branch. `verify_prices` stays
the referee, as it has since M3.

### The three-duration question — the dread buys the foresight pre-build

Branches: quiet (0.84829), the strait shut months 3–5 / 3–6 / 3–7 at
0.05057 each (the event mass split equally); branch month 3; α = 0.9.

| λ | E[bill] | CVaR₀.₉ | world LNG seam (Mt) | all-commodity seam | japan's own tanks | tail identity residual |
|---|---|---|---|---|---|---|
| 0 (risk-neutral) | 37,916.20 | 42,346.02 | 5.162 | 1,213.71 | 0.000 | — |
| 0.10 | 38,023.37 | 40,616.98 | 11.777 | 1,227.56 | 3.442 | 1.4e-13 |
| 0.25 | 38,078.09 | 40,369.40 | **14.526** | 1,230.31 | 3.113 | 6.4e-14 |
| 0.50 | 38,093.91 | 40,335.31 | 14.526 | 1,231.38 | 3.113 | 6.8e-14 |
| 0.75 | 38,096.63 | 40,333.79 | 14.526 | 1,231.38 | 3.362 | 5.0e-14 |
| 1.00 (minimax, α = 0.99) | 39,713.18 | 40,333.76 | 14.526 | 1,231.38 | 5.493 | 6.5e-10 |

**By λ = 0.25 the dreading planner holds exactly the FORESIGHT
pre-build — 14.5258 Mt of LNG at the seam, M60's figure to the fourth
decimal — for an expected bill 162 dearer (0.43%) and a tail bill 1,977
cheaper (4.7%).** Beyond it the LNG seam is flat and only the mix and
the crude seam move; the minimax corner pays 1,797 of expected bill for
the last 1.5 of CVaR. The tail identity holds at every λ: the
all-commodity seam stock bought equals the fall in the month-7 branch's
unmet demand tonne for tonne (residual ≤ 6.5e-10 Mt) — M26's identity
stated for a TAIL rather than an expectation, and it held. Solve time
8–11 s per four-branch solve (first solve plus the canonical tie-break),
against the 30 s bar.

### The address — the prediction was wrong in its letter and M61 is confirmed in its substance

Decision 5 predicted japan's own LNG tanks would hold < 0.05 Mt at the
seam at every λ. They do not: **3.44 Mt at λ = 0.1, 3.11 at 0.25–0.5,
3.36 at 0.75, 5.49 at the corner**, where the risk-neutral hedge holds
0.000. The kickoff said a fill is a STOP with M61's retirement on trial,
so the probe put the question the only way it can be put: **cap japan's
tanks at zero through the seam and re-solve the same CVaR programme.
The penalty is 0.0 at every λ** (|penalty| ≤ 1.0e-10; corner 0.0), the
world's LNG seam is unchanged to the digit (11.777 / 14.526), and the
stock japan held moves to south_korea (3.69 → 5.48), europe_med and
china. **The location is a TIE, exactly as M60 measured under
foresight** — a different column set (the CVaR columns appended last
change the LP the tie-break canonicalises) landed the squared-index
tie-break on a different equally-cheap plan, and the plain hedge at the
same effective weights (no extra columns) puts japan back at 0.000 for
λ ≤ 0.5 with the identical objective. Nothing about a risk-averse
objective chooses the address; M61's "quantity determinate, location a
tie" survives a third instrument, and the stronger for it: the SAME
objective value with japan at 3.1 Mt or at 0.0. The committed
expectation stays as written, scored WRONG, with this paragraph beside
it.

### What this means for the build (the STOP)

The two-branch theorem makes one half of the phase a relabelling, and
the probe has measured exactly where the other half has content: a
dreading planner facing three durations holds the full foresight
pre-build at a λ a reweighted single p cannot reach (the risk-neutral
curve over p keeps the three durations EQUAL; the dread tilts them). The
build as probed is M73 (the `risk` parameter, columns last, duals by
effective weight, delegation at λ = 0), M74 (the identification curve
against the unchanged JODI target, with the address reported as the tie
it is) and M75 (the console row, its live drive proving the relabelling
on screen). The honest alternatives the kickoff named — minimax only;
stop at the theorem — are weaker on this evidence: α does work the
ladder shows (0.9 against the 0.99 corner differ in E by 1,617), and the
three-duration row is not a reweighting over p.

### What the probe does NOT represent (the M8 treatment)

A risk weight is a parameter of the question, not a measured
preference of any planner; the planner is still the world; the
three-duration split is a choice (equal thirds) stated on every output;
and the address finding is about THIS model's objective — a national
constraint (Phase 17's question) is a different model, not refuted here.


## M73 — the mechanism: `risk` on the hedge, built as probed (2026-10-27)

`shock.solve_hedged(world, branches, branch_month, risk=None)`; `risk =
{"measure": "cvar", "alpha": a, "weight": l}`, validated in plain
English (alpha in (0, 1), weight in [0, 1], never clamped), weight 0
DELEGATING to the plain hedge before any CVaR column exists. The
assembly in `_hedge_blocks` appends eta and one u_s per branch AFTER
every block column and one row per branch LAST in A_ub, so every
block's slices of the plan and its duals are untouched; the tail duals
are divided by the EFFECTIVE weight `w_s = (1 − l) p_s + mu_s`. A
branch the planner weighs at zero (the minimax corner's quiet future)
has 0/0 duals and is marked indeterminate rather than divided into
NaN.

**The shapes.** `total_cost` is the OBJECTIVE the planner minimised
(the expected bill at l = 0, the blend at l > 0 — M38's convention that
total_cost is the LP's own value, kept); `expected_cost` (under the
true probabilities), `cvar` and `eta` ride beside it; each branch
carries `effective_weight`, `tail_weight` (mu_s / l, summing to 1) and
`in_tail`. Period and annual records stay expected under the true
probabilities. CLI: `--risk-weight L [--risk-alpha A]` with
`--contemplate`, refused with the surprise, belief and rolling modes;
the hedged report prints each branch's w and a RISK-AVERSE line that
takes the objective apart and names the risk-adjusted probability.

**Proofs** (`tools/m73_reduction.py`, `snapshots/pre_m73_hedge.json` —
the shipped engine's hedge recorded BEFORE the refactor): the plain
hedge is IDENTICAL after it — total cost, every period flow, every
price and every stock level hashed, at p* and at p′ — and the
risk-averse hedge at (p*, 0.25, 0.9) reaches the plain hedge's objective
at p′ to 2.7e-15 relative with the world LNG seam to 1.3e-08 Mt, the
effective weights landing on p′ to six decimals. Eight invariant tests:
delegation at weight 0 (bit-exact flows); the two-branch theorem on the
real world; the minimax corner equals the worst branch; E rises and
CVaR falls; effective and tail weights are probabilities; branch prices
obey M17's identity and equal the reweighted hedge's to 1e-6;
validation in plain English; the parameter lives on the question
(`solve()` one argument, VALID_OPS 8, `risk=None` default).

The probe's hand assembly (`assemble()` in `tools/m72_probe.py`) is
left as the probe's own record; the engine's `_hedge_blocks` is the one
matrix, and the reduction tool is the check that the two agree.


## M74 — the backtest: the identification curve, and what the tail buys (2026-10-27)

`tools/m74_risk.py`, `snapshots/risk_scorecard.json` — seven
expectations committed before the run (`0d74990`, the pre-run
commit), scored by the run: **6 held, 1 wrong**,
the wrong one in three parts below. 17 min 25 s. The fear scorecard
was regenerated with its generator's new clause: every number
identical, only `event_definition` changed — the cross-check that the
world and the two-branch hedge are untouched by Phase 16.

### (a) The relabelling, through the engine

| λ | p′ = p* + λ(1 − p*) | objective gap vs the plain hedge at p′ | seam gap (Mt) |
|---|---|---|---|
| 0.10 | 0.23654 | 2.7e-15 | 1.6e-10 |
| 0.25 | 0.36378 | 2.7e-15 | 1.3e-08 |
| 0.50 | 0.57586 | 4.5e-15 | 0.0 |
| 0.75 | 0.78793 | 3.7e-16 | 1.8e-15 |
| 0.90 | 0.91517 | 0.0 | 1.8e-15 |

**M40's implied fear, 0.15171, is a risk-adjusted probability** — the
λ = 0 end of a curve — and the fear scorecard now says so in its own
clause.

### (b) The same-set denominator

The three-duration risk-neutral hedge at p* (quiet 0.84829; ends 5 / 6
/ 7 at 0.05057 each; branch month 3): E 37,916.20, CVaR₀.₉ 42,346.02,
world LNG seam **5.1622 Mt — the two-branch hedge's 5.162 to the
third decimal.** The seam responds to the event MASS, not to how the
mass is split across durations; every λ row below is a delta from this
row.

### (c) The ladder (α = 0.9)

| λ | E | CVaR₀.₉ | LNG seam | all-commodity seam | japan's tanks | tail identity |
|---|---|---|---|---|---|---|
| 0 | 37,916.20 | 42,346.02 | 5.162 | 1,213.71 | 0.000 | — |
| 0.10 | 38,023.37 | 40,616.98 | 11.777 | 1,227.56 | 3.442 | 1.4e-13 |
| 0.25 | 38,078.09 | 40,369.40 | **14.526** | 1,230.31 | 3.113 | 6.4e-14 |
| 0.50 | 38,093.91 | 40,335.31 | 14.526 | 1,231.38 | 3.113 | 6.8e-14 |
| 0.75 | 38,096.63 | 40,333.79 | 14.526 | 1,231.38 | 3.362 | 5.0e-14 |
| 1.00 (minimax) | 39,713.18 | 40,333.76 | 14.526 | 1,231.38 | 5.493 | 6.5e-10 |

The probe's ladder reproduced through the shipped engine to the digit.
**By λ = 0.25 the dread holds the full foresight pre-build (M60's
14.5258) for +162 of expected bill (0.43%) and −1,977 of tail bill
(4.7%).** Monotone throughout; the tail identity (all-commodity seam
bought == month-7 unmet erased) at every row.

### (d) The identification curve — one stock level never identified both

Against the unchanged JODI target (4.803 Mt of world LNG at the seam):

| event mass p | implied λ (interval) | | risk weight λ | implied p (interval) |
|---|---|---|---|---|
| 0.02 | 0.7246–0.7256 | | 0.10 | 0.07915–0.07930 |
| 0.05 | 0.2227–0.2236 | | 0.25 | 0.04633–0.04648 |
| 0.08 | 0.0977–0.0986 | | 0.50 | 0.02734–0.02749 |
| **0.10** | **0.0557–0.0566** | | 0.75 | 0.01940–0.01954 |
| 0.12 | 0.0342–0.0352 | | | |
| 0.15 | 0.0000–0.0010 | | | |
| p* = 0.15171 | **0 by construction** (the fear alone holds 5.162 ≥ 4.803) | | | |

**The two quoted rows: λ = 0.056 at p = 0.10** ("a planner who fears a
10% chance must weight the worst tenth of futures at 5.6% to hold what
japan held") and **p = 0.027 at λ = 0.5** ("a planner who weights the
worst tenth at one half needs only a 2.7% fear"). The curve is
downward-sloping in both directions; the fear scorecard's p* sits at
its λ = 0 end. Every pair on it holds the observed stock, which is the
honest shape of a one-number extraction done twice.

### (e) The insurance table at (p = 0.10, λ = 0.056)

Premium in quiet years **375.94**; loss avoided in the loud branches
**8,077.9 / 15,996.3 / 21,393.7** (ends 5 / 6 / 7); CVaR bought
41,259.56; expected hedged 37,712.46 against a fearless expected
38,889.71 on the same split; **break-even p = 0.0242 < 0.10** — the
fearless plan is feasible for the risk-averse programme, so the
inequality is a theorem wearing a number.

### (f) The address — a tie, reported as one

japan's own tanks under the CVaR columns: 3.44 / 3.11 / 3.11 / 3.36 /
5.49 Mt at λ = 0.1 … 1.0. The plain hedge at the SAME effective weights:
**0.0 / 0.0 / 0.0 / 0.76** (λ ≤ 0.75; at the corner one weight is zero
and the plain hedge is not defined). M72's cap penalties at every λ:
0.0 (≤ 1e-10). The quantity is determinate; the address is the
tie-break's — M60, M61, M72 and now M74. Never a finding.

### (g) Sensitivity — the expectation scored WRONG in three parts, two of them findings

| case | risk-neutral (E / CVaR / seam) | λ = 0.25 (E / CVaR / seam) |
|---|---|---|
| base | 37,916.20 / 42,346.02 / 5.162 | 38,078.09 / 40,369.40 / 14.526 |
| LNG carry +20% | 38,180.97 / 42,697.14 / 3.167 | 38,359.77 / 40,871.98 / **12.535** |
| LNG carry −20% | 37,627.40 / 41,410.07 / 10.416 | 37,733.14 / 40,008.13 / 14.526 |
| split long-heavy (¼ ¼ ½) | 38,029.32 / 42,949.44 / 5.914 | 38,141.91 / 40,680.07 / 14.526 (ΔCVaR **−2,269**) |
| split short-heavy (½ ¼ ¼) | 37,831.10 / 42,156.75 / 4.416 | 37,997.47 / 40,002.72 / 14.526 (ΔCVaR −2,154) |
| α = 0.8 | — | 38,043.72 / 39,326.65 / 14.255 |
| α = 0.95 | — | 38,093.91 / 41,009.30 / 14.526 |

1. **The λ = 0.25 plateau is carry-sensitive at the top** (I predicted
   the seam would not move): at +20% cryo rent the dread holds 12.535
   Mt, not the full 14.526 — the last two megatonnes are exactly the
   ones a fifth more rent makes not worth dreading at this weight. At
   −20% the plateau is intact. The expected bill moved 0.74% / 0.91%,
   inside the 2% I expected; the seam did not sit still.
2. **A long-heavy split RAISES the dread's gain, it does not lower it**
   (I had the sign backwards): with half the event mass on the
   month-7 ending the risk-neutral tail is dearer (42,949 vs 42,346) AND
   λ = 0.25 buys more of it back (−2,269 vs −1,977). A heavier tail is
   both more to fear and more to insure.
3. **α brackets held in substance and failed on tolerance**: at λ = 0.25
   E rises 38,043.7 → 38,078.1 → 38,093.9 across α = 0.8 / 0.9 / 0.95;
   at λ = 0.75 the three agree to the fourth decimal (38,094.4 /
   38,096.63 / 38,096.63) and α = 0.9's figure sits above α = 0.95's by
   less than a hundredth — tie-break noise, not a reversal. The check
   asked for 1e-6 and should have asked for the solver's noise floor;
   the expectation stays as written and scored.

`test_the_risk_scorecard_direction_holds` pins the earned parts: the
relabelling exact, the same-set denominator, the two monotone
theorems and the foresight plateau from λ = 0.25, the curve's slope
and its p* end, break-even below p, and the address as a tie with
M72's cap penalties at zero — a positive cap penalty is a
STOP-and-report naming M61's retirement.

### What the backtest does NOT represent (the M8 treatment)

A risk weight is a parameter of the question; the planner is the
world; the split is a choice; the curve is model- and event-conditional
and says how an implied number decomposes, never what any planner
feels. The address finding is about this model's objective; a national
constraint is Phase 17's question and is not refuted here.


## M75 — the console: the worst case on screen — PHASE 16 COMPLETE (2026-10-27)

**"and dreads the worst case: [not at all / at a weight]"**, inside the
fear row's parameters — a risk preference is a property of the hedge's
question, so it goes with the fear and comes down with it. The weight
input defaults to the M74 scorecard's quoted row (5.6%, the weight at
which a planner who fears a 10% chance holds what japan held) and the
tail's size to the scorecard's α (the worst 10% of futures), both read
through `mapview.IMPLIED_RISK_WEIGHT` / `RISK_ALPHA` from
`snapshots/risk_scorecard.json` — never a literal in the markup (the
M62.5 rule, applied on the day the figure was born; the guard test
checks it beside the fear and the hazard). `POST /api/shock` takes
`risk` beside `contemplate` and STAYS a pure stateless pipe; a risk
preference outside the hedge is refused in plain English.

**The stamp is a second caption line INSIDE the hedged stamp**:
"HEDGED — every figure is an EXPECTED value over the futures ·
RISK-AVERSE — the worst 10% of futures weighted 0.50", the text built in
`mapview` (the JS reveals it), the hover slip carrying the
decomposition ("the bill is the planner's OBJECTIVE: (1 − 0.50) ×
expected 37,949.4 + 0.50 × tail 39,552.8. With two futures this is the
plain hedge at a risk-adjusted probability of 0.6000"). Because it lives
inside the hedged stamp, M68.5's takedown rule needs no new updater:
`updateHedgedBadge(null)` takes both lines down, and the guard test
that reads the template's stamps is satisfied as it stands.

### Driven live — M72's theorem on screen

`hormuz_2026_timed` loaded with "the world fears: these shocks" at **20%**
and "dreads the worst case at **50%**": bill **38,751.1**, both stamp
lines lit, the slip naming the risk-adjusted probability 0.6000. Dread
off and the fear set to **60%**: bill **38,751.1 — identical to the
digit**, the risk line taken down. CLEAR ALL: both lines down, the bill
back to the baseline's 36,942.4, zero console messages throughout. The
same equality is pinned without a browser in
`test_the_shock_pipe_takes_a_risk_preference` (the bill at (0.15, 0.25)
against the plain hedge at 0.3625, to 0.1).

### What the console does NOT do, stated

The three-duration question needs a branch set the console cannot
author (it has one shock list and one fear), so on screen a risk weight
is always the two-branch case — exactly the relabelling — and the stamp
says so. The three-duration backtest and its identification curve stay
a CLI and scorecard instrument; a console branch-set editor is Phase
17's if it is anyone's.

**PHASE 16 IS COMPLETE.** The build STOPS here for the human's
confirmation before Phase 17.


## M76 — Sourcing pass 8: the switchable stop-price, and the sweep across its band (2026-10-28)

The LNG `switchable` tranche's value — 303.01/t, ~$6/MMBtu × 50.50 —
was M16's fallback (iii), "the recalled middle of the pre-2021 Asian
spot range", never retrieved, carried by four nodes, the top of the M71
census, and the number that prices the Phase 4 overshoot, M19's peel,
M62's induced shortage and (the project believed) M40's implied fear.
This pass sourced the switching range it stands for and swept every
headline that rests on it across that range. Staged in
`data/m76_staging/` (`tools/m76_stage.py`: the band, the arithmetic,
the sources, the expectations, the failed hunts); wired into nothing.

### The measure, written down before use

A gas-to-coal switching price is the gas price at which a gas-fired
plant's fuel cost per MWh equals a coal-fired plant's, so it is a RANGE
between the plant efficiencies compared. **The IEA's own convention
(Gas Market Report Q3-2026, "Spotlight on gas-to-coal switching",
pp. 46–53, fetched as a PDF and parsed) is a 50%-efficient gas plant
against coal plants of 35–42%** — "the least efficient coal-fired power
plants (around 35% of efficiency rate)" on p. 48, the chart's
"Coal-fired power generation cost (35–42% efficiency range)" on p. 49,
and Japan's 42% regulatory threshold on p. 50. Per MMBtu of gas at zero
carbon price, `P_gas = P_coal × η_gas/η_coal`; with a carbon price the
emission factors enter (EIA's 95.99 kg/MMBtu coal, 52.91 gas).

### The inputs, each from a fetched document

| input | figure | document |
|---|---|---|
| Newcastle FOB 6 000 kcal/kg, 2025 average | **USD 104/t** (−22% y-o-y) | IEA Coal 2025, p. 76 (the IEA page is behind a bot check; the report PDF was read from a mirror, cover verified, 128 pp.) |
| ARA CIF 6 000 kcal/kg, 2025 average | USD 101/t | the same, p. 76 — the European marker, cross-check only |
| the IEA's own energy conversion | "USD 19/MWh (USD 134/t) in 2024 to USD 15/MWh (USD 104/t) in 2025" | the same, p. 81 — reproduces 6.978 MWh/t = 23.811 MMBtu/t for 6 000 kcal/kg |
| plant efficiencies | gas 50%; coal 35–42% | IEA GMR Q3-2026, pp. 48–50 |
| US fleet cross-check | coal 10,647 Btu/kWh (32.0%), gas CCGT tested 7,535 (45.3%) | EIA Electric Power Annual Tables 8.1 / 8.2, 2025 |
| emission factors | coal 95.99, gas 52.91 kg CO₂/MMBtu | EIA CO₂ coefficients |
| carbon prices (sensitivity only) | China CEA 2025 average CNY 62.36; Korea KAU25 KRW 8,580–12,750 (USD 5.9–9.6) | LSEG H1 2026 China ETS update; Eco-Business quoting KRX (secondary) |

### The band

Newcastle USD 104/t ÷ 23.811 MMBtu/t = **$4.368/MMBtu of coal**.
Against the IEA's range: gas 50% vs coal 42% → **$5.200/MMBtu →
262.61 $/t LNG (the floor)**; gas 50% vs coal 35% → **$6.240/MMBtu →
315.13 $/t (the ceiling)**. Both DERIVED from fetched inputs and the
definitions of the units; neither is an observation of a buyer
stopping. **The carried 303.01 sits inside the band, at an implied coal
efficiency of 36.4%.** A USD 10/t carbon price (China's and Korea's
order of magnitude) would lift the ends to 293.7–357.6; Japan and India
have no comparable price, so the band is quoted at zero carbon and the
carbon term is a stated sensitivity. ARA at zero carbon gives
255.0–306.0. **The formula reproduces the IEA's own March–June 2026
European comparison**: TTF $16/MBtu, coal $120/t and EUA $86/t give a
50% gas plant $140/MWh (the IEA: "over USD 140/MWh") against $130/MWh
for 35% coal (the IEA: gas "standing above the generation costs of the
least efficient coal-fired power plants") — the cross-check that the
arithmetic is the IEA's. Wood Mackenzie's 2023 "around US$10/mmbtu" for
Europe (fetched at M69) is the carbon-inclusive European case and sits
above, as it should.

### The sweep (`tools/m76_sweep.py` → `snapshots/switchable_sweep.json`), scored against the committed expectations

| headline | floor 262.61 | carried 303.01 | ceiling 315.13 | reading |
|---|---|---|---|---|
| 2026 contested: LNG through Hormuz (Mt) | 0.0000 | 0.0000 | 0.0000 | robust |
| 2026 contested: unmet (Mt) | 184.8776 | 184.8776 | 184.8776 | robust — the ceiling pins the total |
| M19 peel severity | 2.5028 | 2.8906 | 3.0070 | **bracketed**: value ÷ 104.17/t per severity point, as predicted (2.52 / 2.91 / 3.03) |
| hormuz_2026 bill | 143,544.6 | 146,263.5 | 147,079.1 | **bracketed**: 67.3 Mt per dollar — exactly the 67.299 Mt of switchable demand the event strands |
| hormuz_closed bill | 371,039.0 | 373,757.9 | 374,573.5 | moves by the same 67.3 Mt per dollar (0.9% of the bill, so the 1% rule calls it robust) |
| hormuz_2026 / hormuz_closed unmet | 184.8776 / 428.8594 | same | same | robust |
| M62 pooling premium | 426.6050 | 508.9946 | 533.7115 | **bracketed**: 2.04 Mt per dollar — exactly M62's induced tonnes, as predicted |
| M62 induced shortage price | 262.6100 | 303.0100 | 315.1300 | equals the value in every column, as predicted |
| **M40 implied fear** | **0.1517** | **0.1517** | **0.1517** | **ROBUST — the expectation was wrong, see below** |
| M74 risk weight at p = 0.10 | 0.0562 | 0.0562 | 0.0552 | robust (falls 1.8% across the band) |
| M74 event mass at λ = 0.5 | 0.0274 | 0.0274 | 0.0271 | robust |
| M64 census top group leverage | 3,534.7 | 4,078.5 | 4,241.6 | bracketed — the perturbation is ±20% of the value itself |
| baseline bill | 36,942.40 | 36,942.40 | 36,942.40 | robust — no tranche at its bound undisturbed |

Every carried value agrees with its committed scorecard. The
expectations held on nine rows and were wrong on three, and **the
wrong one that matters is the implied fear: it is 0.1517 at the floor,
the carried value and the ceiling — re-extracted at each, bisection
intervals identical to the fourth decimal.** M40 explained its number
"first-order by arithmetic: two months' cryo rent over the switchable
tranche value, 34.51/303.01 = 0.114", and M48 repeated the form for the
hazard (0.05695, "within 25%"). The sweep shows the explanation is a
coincidence: the value moves 17% across the band and the implied p does
not move at all. Whatever pins the seam's staircase at 0.1517, it is not
the switchable stop-price — the marginal tonne the hedge insures is
priced at something else (the captive core, the crude channel, or the
strait's physics), and that is a question for M80's extraction under
the rule to read off its own duals. The M48 hazard was not swept (26
minutes an extraction); if the value moves at M77, its regeneration is
the test. The M74 rows were predicted bracketed and came back robust
(the risk weight falls 1.8%), a classification miss in the same
direction.

### The choice for the human (the M69 precedent)

The band is data; the carried value is a decision inside it, and the
sweep says what each choice does: the shocked bills and the pooling
premium move linearly (67.3 and 2.04 Mt per dollar), the peel moves
with it, the throttled unmet and the implied fear do not move at all.

| option | value | what it is |
|---|---|---|
| keep | 303.01 | recollection, now BRACKETED by a sourced band — inside it, coal at 36.4% |
| the midpoint | 288.87 | derived — gas 50% vs coal 38.5% |
| the ceiling | 315.13 | derived — the least efficient coal (35%) |
| the floor | 262.61 | derived — the most efficient coal the IEA range admits (42%, Japan's regulatory line) |

### What the band does NOT represent (the M8 treatment)

An observation of any buyer stopping; a forecast; a per-nation figure
(no document differentiates the four nodes); the interruptible
industrial and spot-exposed South Asian buyers inside the switchable
slice, whose alternatives are not coal plants. It is the coal-capable
power buyer's switching range at the 2025 Asian coal marker and the
IEA's efficiency convention, at zero carbon price.

### Failed hunts, recorded so they are not repeated

The IEA Coal 2025 web page (bot check; the PDF mirror was read
instead); the World Bank Pink Sheet at its documented URL (both the
annual and monthly files served are the January 2025 edition — 2024 is
the last year present); an official full-year 2025 EUA auction average
(Instrat's volume-weighted EUR 73.43 kept as a secondary cross-check);
a 2025 K-ETS annual average (KRX spot levels via Eco-Business kept for
the sensitivity); a per-nation Asian switching price (none); EIA
Today-in-Energy fuel-switching breakevens for 2024–2025 (none).


## M77 — the data: the switchable band enters the world; the value stays (2026-11-01)

The human kept 303.01 at the M76 stop, so this milestone is what the
kickoff said it would be in that case: **the band on the four leaves,
the guard, and a short entry — nothing regenerates.** `tools/build_world.py`
writes `band: {floor 262.61, ceiling 315.13, floor_src / ceiling_src
"derived:iea_coal_2025+iea_gmr_q3_2026+units", note}` on every LNG
`switchable` tranche; the value is still `recollection` and its note now
says "bracketed" with the date of the choice. Eight registry entries
landed with the band (IEA Coal 2025; IEA Gas Market Report Q3-2026; EIA
Electric Power Annual Tables 8.1 and 8.2; EIA CO₂ coefficients; LSEG's
China ETS update; Eco-Business quoting KRX; Instrat's EU ETS summary —
the last three marked for the carbon sensitivity and the European
cross-check only). The recollection census is unchanged at 33 leaves,
because the value did not move.

**Measured, not assumed**: `tools/snapshot.py diff` against the frozen
baseline reports ZERO differences above 1e-9 — the band is
loader-carried and solver-ignored, so the world solves identically.
`test_a_banded_value_sits_inside_its_band` now knows both bands (the
crude core's sourced 2011 floor; the switchable's derived ends) and
counts four switchable leaves beside the 31 cores;
`test_the_switchable_sweep_still_brackets_the_scorecards` reads the
band off the leaf from here on.

**On the panel**: a tranche row whose value the record brackets shows
its band beside the value — "worth 303/t [263–315]", the band's
sources on the hover — read off the leaf by `mapview._tranche_band`,
formatted by the JS. Driven live under the 2022 gas squeeze: japan's
switchable row shows the band and its unmet; the captive core row,
which carries no band, shows none.

**What did not happen, said plainly**: no scorecard was regenerated and
no pin moved, because the value every scorecard was measured at is the
value the dataset still carries. The rolling hazard's sensitivity to
the switchable value stays unmeasured (M76 swept the one-shot fear and
found it robust; the hazard would take 26 minutes an extraction and is
deferred to a round in which the value moves).


## M78 — the probe: drawn stock stays home — and a rule about tanks cannot pin an address in a fungible market (2026-11-01; STOPPED)

`tools/m78_probe.py`, `snapshots/ownership_probe.json`; nine
expectations committed (`681232d`) BEFORE the first number was read,
scored by the run: **7 held, 2 wrong** — and the two that held on the
address are the ones the kickoff said would be a STOP. 77 seconds.

### The rule, and the leak the toy's own logic predicted

Kickoff decision 1 wrote the rule as one row per node-month at a home
node, `transit ≤ inflow`: the relay may carry what arrived from abroad,
never a tank's draw (variant A). Writing the toy exposed the hole before
the run: a home nation can re-export its FRESH imports and eat its own
stock, so the stock "stays home" while the supply it was holding leaks
to the neighbour through the relay anyway. The probe therefore also
measured the stronger form the scoping did not name — no relay at all
from a home node, `transit ≤ 0` (variant B) — and committed the
reversed prediction (B2/B3): a tie under both.

**The toy** (exporter X; importers A and B with tanks; X→B closed in
month 3; A can relay to B): without any rule, A imports 20 in month 3
and relays 10 to B — no stock is needed at all, because A's import lane
has the room. Variant A changes nothing (objective 75.0 → 75.0, no row
binds, no dual to check — expectation A3 was vacuous, scored wrong). Variant
B bans the relay: B goes short 10 Mt, the objective goes 75 → 1,050, and
the row's dual is 97.5/t — the penalty less the lane cost, the price of
the ban, not a rent on being national. The ban does not move stock to
B's tank; it strands B.

### The real world — three curations × two variants, foresight and the hedge at p* = 0.15171

| curation / variant | undisturbed bill Δ (rows binding) | foresight premium vs pooled | hedge E Δ vs pooled | japan's tank (hedge) | cap penalty on japan | address |
|---|---|---|---|---|---|---|
| all 12 LNG tanks / A | 0.000 (0) | 0.000 | 0.000 | 0.000 | 0.0 | tie |
| all 12 LNG tanks / B | **+7,893.66 (41)** | **+7,326.83** | **+7,737.57** | 0.000 | 0.0 | tie |
| the four sourced-opening tanks / A | 0.000 (0) | 0.000 | 0.000 | 0.000 | 0.0 | tie |
| the four sourced-opening tanks / B | +7,883.70 (17) | +7,314.75 | +7,727.40 | 0.000 | 0.0 | tie |
| none | 0 | 0 | 0 | 0.000 | 0.0 | tie |

**Variant A is INERT on the real world**: not one row binds in the
undisturbed baseline, under foresight on the 2026 event, or under the
hedge; every bill is identical to the pooled world's to the digit; the
seam by node is identical; japan's tank holds 0.000 and capping it
costs 0.0. The relay at a home node always carries fresh imports, and
the stock is always eaten at home — exactly the toy.

**Variant B is DESTRUCTIVE and still does not pin the address.** It
binds UNDISTURBED (41 node-months of rent with every tank home, 17 with
the four): the baseline bill rises 7,893.66 — 21% — because the model's
LNG moves through relays in the ordinary year (brazil's rent 12.50/t
every month; europe_nw's 884–962/t, the price of the UK and Türkiye
losing their relayed cargoes). Under foresight the premium of 7,326.83
decomposes (closure 0.0) as **shortage +8,169.4**, relay −609.0, carry
−148.1, freight −85.4: the ban strands demand that the relays fed, and
saves the relay charge on cargo that no longer moves. Under the hedge
the QUIET branch goes 6.8 Mt short — the ban hurts the world whether or
not the strait closes. And japan's tank still holds 0.000 at the seam
under every curation, with a cap penalty of exactly 0.0: **the stock
that stays home is not japan's, and the pre-build for japan's shortfall
still sits in korea, Europe and south-east Asia, because a nation that
eats its own stock imports less and the cargoes it releases reach japan
on the water, not through a relay.** The seam totals barely move (5.162
→ 5.294 / 5.127 Mt); the address does not move at all.

**Decision 4's prediction — that the rule makes the address determinate
— was wrong, and the probe committed the reversal before the run.** The
failure clause said what that means: *pooling was never the reason
either, and M61's retirement extends to the constraint side.* A
cost-minimising world planner does not choose where its precaution sits
because the tie-break picks; a rule that pins a tank's draw to its
nation does not choose either, because the market pins nothing — supply
is fungible at the IN row and on the water. The two-branch relabelling
holds on the ruled world (2.7e-15) and a ruled hedge solves in under
6 s; the frontier is unchanged by construction. The things that WOULD
put stock in japan's tank are a FLOOR on japan's tank (M62's
instrument — the price of which is known: 514.76 on the whole world as
equal cover, a supply cost) or a rule on IMPORTS in the shocked months
(no nation may draw more from the water in a shock than before — a
market-access constraint, not a tank's), and neither is this phase's
rule.

### The STOP (kickoff M78, the failure clause)

M79–M81 as specified would build a `discharge` field whose variant A
changes nothing a test could detect and whose variant B wrecks the
baseline without moving the address. Neither is worth an engine
milestone. The build STOPS here for the human's re-scoping choice;
M76 and M77 stand (the switchable band is sourced, on the leaves and
swept).

### What the probe does NOT represent (the M8 treatment)

A rule about tanks in this model is a rule about the transit arc at a
node; reality's national reserves are national because of law and
ownership, not because the molecules cannot be re-exported, and the
probe says only that THIS form of the constraint has no address to
offer. The toy is a three-node sketch; the real-world numbers are the
instrument.

## M84 — Sourcing pass 9: every LNG exporter from one table (2026-12-26)

**The source.** GIIGNL Annual Report 2026 Edition, the spread "LNG imports
in 2025" / "Source of LNG imports in 2025" (PDF page 9, Source
GIIGNL/Kpler), 2025 exports in MT. The PDF was fetched this session from
the mirror the registry already names (sha256 `cf3acf5b…451c5d`, 5,066,910
bytes, 41 pages) and its text extracted locally with pypdf. The 82 table
rows are staged verbatim in `data/m84_staging/giignl_exports.json` beside
the node map, and a test checks that every figure the map uses appears in
those rows.

**What was asked for and what happened.** The hunt was for two figures that
had stayed recollections since M1 because EIA's gas series cannot separate
piped gas from LNG: north_africa (13.49 Mt) and norway (4.50 Mt). The table
gives Algeria 9.4 + Egypt 0.5 = **9.9** and Norway **3.2**. 2025 was a bad
year for both (Algeria −19%, Norway −40% on 2024, per the same table).

Putting those two in alone broke the export side of the LNG identity:
393.6 modelled + 29.7 omitted = 423.3 Mt against the table's 427.9, **1.1%
under**, where the limit is 0.5%. The cause was not the two new figures.
The other nine exporters came from EIA documents of mixed years and were
off in both directions, and the two recollections had been covering the
difference. This is the M9 failure mode exactly: a balance that held by
luck, tipped by one honest correction. The build stopped twice and the
human chose to take all eleven from the one table.

| node | was (source) | GIIGNL 2025 | countries |
|---|---:|---:|---|
| united_states | 113.17 (eia_lng_2025) | **109.1** | USA |
| australia | 73.45 (derived) | **78.8** | Australia |
| qatar | 79.45 (eia_lng_2025) | **80.5** | Qatar |
| southeast_asia | 47.97 (eia_ies) | **48.2** | Malaysia 27.3, Indonesia 15.9, Brunei 5.0 |
| russia | 29.98 (eia_lng_2024) | **30.7** | Russia Europe 20.9, Russia Asia 9.8 |
| west_africa | 16.79 (eia_ies) | **19.1** | Nigeria 14.2, Angola 4.9 |
| oman | 11.62 (eia_ies) | **11.5** | Oman |
| north_africa | 13.49 (recollection) | **9.9** | Algeria 9.4, Egypt 0.5 |
| uae | 5.85 (eia_ies) | **5.1** | UAE |
| norway | 4.50 (recollection) | **3.2** | Norway |
| canada | 2.25 (eia_lng_2025) | **2.0** | Canada |
| **modelled** | **398.50** | **398.1** | |

*Omitted exporters* (29.7 Mt): Papua New Guinea 8.7, Trinidad & Tobago 6.7,
Mozambique 3.6, Peru 3.5, Equatorial Guinea 2.8, Cameroon 1.4, Mauritania
1.2, Mexico 1.1, Congo 0.7. Modelled 398.1 + omitted 29.7 = 427.8 against
the table's 427.9; the 0.1 is the table's own rounding. The export side now
closes **by construction**, and `test_lng_exports_reconcile_to_the_giignl_table`
holds it there. That test is new: the 0.5% rule had been prose since M9.5.

**What these figures are and are not.** They are 2025 EXPORTS, used as the
model's production ceiling, as the EIA figures were. They are not nameplate
capacity. Norway at 3.2 is a year with an outage, not what Hammerfest can
do; a scenario about a normal year would want more. Egypt's 0.5 is gross
exports from a country that imported 9.2 the same year; its imports stay on
north_africa's consumption side.

**Judgement calls, flagged.**
- west_africa carries Nigeria + Angola only, matching the scope its LNG
  note has had since M9.5. Its CRUDE figure also counts Congo and
  Equatorial Guinea, so there is a case for adding their 3.5 Mt of LNG to
  the node. Not done; they are on the omitted list.
- Mexico exported 1.1 Mt (US gas liquefied on the Pacific coast). The
  model's mexico node has no LNG production; omitted.
- Libya is not in the table and adds nothing.

**Open, not resolved here: the two world totals disagree.** GIIGNL's is
427.9 Mt; `eia_lng_2025`'s 56.3 Bcf/d is about 422 Mt. That 1.4% gap is
larger than the 0.5% band. The export side is now checked against GIIGNL
and the import side (unchanged this round) is still argued against EIA in
M9.5's table. One source for both sides is the obvious next data step; the
same GIIGNL spread carries the import table.

**What moved** (`snapshots/hardening_m84.json`, expectations committed
first in `snapshots/pre_m84/EXPECTATIONS.md`; 13 of 14 predictions held):

| headline | before | after |
|---|---:|---:|
| baseline bill | 36,942.40 | 36,955.34 |
| implied fear | 0.1517 | 0.1311 |
| value of foresight (Mt) | 39.56 | 40.00 |
| duration asymmetry | 16.9 | 15.7 |
| pooling premium | 509.0 | 501.5 |
| foresight LNG pre-build (Mt) | 14.5258 | 14.4588 |
| hormuz_closed unmet (Mt) | 428.86 | 429.57 |
| 2022 gas backtest, LNG shed (Mt) | 29.23 | 29.63 |
| implied rolling hazard | 0.0587 | 0.0587 |
| census leaves | 33 | 31 |

Every identity held: the strait total across the binding storage cases
(spread 1.4e-14), value of foresight == pre-build, M62's four-way closure,
the location tie (pinning japan costs 7e-12).

**The one wrong prediction: prices.** I expected LNG to get dearer in
Europe and a little cheaper in Asia. No determinate baseline price moved at
all. Supply was redistributed, not removed, and the marginal supplier at
every importer is the same as before.

**The rolling hazard did not move, and that is real.** The tool re-ran on
the new world (its bills and stock paths changed). The hazard is a
threshold set by the tank's rent against the switchable value, and this
round touched neither.

**The address is still a tie, and a verdict that was reading the tie was
fixed.** In the new world the plain hedge at the risk scorecard's
effective weights leaves 0.175 Mt in japan's own tank where it left 0.0
before. Capping that tank at zero costs 3e-11 under both objectives and the
seam total is unchanged, so it is a tie-break outcome and means nothing
(M61's rule). The scorecard's `f_address` verdict had been scoring "holds
under 0.05 Mt", which is a level read off a tie, with its cap penalty taken
from M72's dated probe file. It now scores the cap, re-measured on the
current world by M72's own imported instrument.

**Two more hardcoded measurements found (the M62.5 rule, sixth and
seventh sightings).** `tools/m74_risk.py` and its test both compared the
dread's plateau against the literal 14.5258, M60's foresight pre-build for
the previous world. Both now read `snapshots/location_trial.json`.

**Staged for M85, not used yet.** The same document says 35% of 2025
trade was imported "on a spot basis" (PDF p.3), and its p.12 table gives
spot and short-term deliveries (contracts of four years or less) as 182.6
MT. Those are two different definitions; M85 picks one and says which.


## M85 — two parameters for a probe (nothing written into the dataset)

Staged in `data/m85_staging/sources.json`; neither figure is in
`data/world.json`.

- **A basis for a japanese LNG floor: none found in law.** S&P Global
  (2023-11-28, read in full via Hellenic Shipping News' republication):
  japan "to date has only had commercial stocks for LNG". The one
  government instrument is the Strategic Buffer LNG programme: one cargo of
  about 70,000 t a month, year-round from 2026 (Reuters 2025-11-06, read in
  full via BOE Report), held by JERA "until 18 days before port arrival"
  and resold if unused. It is cargoes in the commercial flow, not a tank
  level; 0.07 Mt is carried in the probe as `derived` and as an upper
  reading. The same Reuters piece quotes the IEA on japan's storage:
  "around 12 billion cubic meters, or about 9 million tons".
- **The spot share**: GIIGNL 2026, "35 % of total trade imported on a spot
  basis" (p. 3) and 182.6 of 427.9 MT on contracts of four years or less
  (p. 12). Japan's row: 7.1 Mt from the Middle East of 65.9 (p. 11), 18.7
  Mt spot and short-term (p. 12). Blank cells are lost in the PDF's text
  extraction, so only subtotals that add up are used.
- **Not retrieved**: METI's weekly LNG inventory survey of the main power
  utilities. The Argus page refused the fetch. Nothing from it is used.


## M86 / M86.5 — Sourcing pass 10: one table for both sides of the LNG ledger, netted (2026-12-27)

**What was consulted.** GIIGNL, *The LNG Industry: GIIGNL Annual Report
2026*, the PDF fetched at M84 and staged as text. Three things were read
from it this round, all by position and all checked against the report's
own row and column sums: the trade matrix "Quantities (in MT) received in
2025 by the importing countries from the exporting countries"
(`data/m86_staging/giignl_matrix.json`, built by `tools/m86_matrix.py`
from the per-glyph positions in `giignl_tokens.json`); the 2024 export
figures printed beside the 2025 ones; and the liquefaction plant list
with each train's nominal capacity and start year
(`data/m86_staging/giignl_capacity.json`). Nothing here is recollection.

**Why a second cut (M86.5).** M86's first cut moved the thirteen import
figures onto the matrix and left the M84 production figures alone. That
left 26.2 Mt of supply slack that no source described: each exporter's
figure still included what it sells to countries the model leaves out,
while each importer's figure included what it buys from exporters the
model leaves out. The two omissions did not cancel. Ten of fifteen
committed predictions held and fifteen tests failed; that cut's record is
kept at `snapshots/pre_m86/naive_ledger_hardening.json`. The human chose
to fix the supply side properly.

**The netting (`tools/m86_net.py` -> `data/m86_staging/giignl_net.json`).**
The modelled LNG world is CLOSED, cell by cell from the one table:

    demand(importer)     = its 2025 imports - what it bought from omitted exporters
    production(exporter) = what it sold to modelled importers + its spare
    slack                = the sourced spare, and nothing else

Supply 374.9 Mt, demand 347.9 Mt, slack 27.0, of which sourced spare 26.2
and 0.8 is reloads plus 0.1 of cell rounding. Two tests hold the ledger to
the staged table and a third requires the slack to BE the spare.

**The ceiling rule, one rule for every exporter.**

    ceiling = max( best of 2024 and 2025 exports               [observed_peak]
                 , 2025 exports + nominal capacity of trains
                   that started in 2025, capped at the nominal
                   capacity in service at end 2025              [nominal] )
    spare   = ceiling - 2025 exports

Nameplate alone was REJECTED as a measure of spare: Algeria's plants are
rated 25.3 MTPA and exported 9.4, Egypt's 12.2 and exported 0.5, and the
report itself blames feedgas. Qatar exported 80.5 against a 77.0
nameplate. So nameplate enters only for trains that started during 2025
(United States: Corpus Christi Stage III T1-T4 and Plaquemines; Canada:
LNG Canada T1 and T2; Australia: Darwin), where 2025 exports understate
what the plant can now do. Spare by exporter: canada 12.3, australia 3.7,
russia 2.6, north_africa 2.5, norway 2.1, united_states 1.1,
southeast_asia 1.0, uae 0.9, qatar / oman / west_africa 0.0.
**This rule is the builder's and the human can overrule it.** Canada's
12.3 Mt is the largest single judgement in it: two trains that started in
mid and late 2025 are credited at full nameplate.

**That the sourced spare (26.2) equals the first cut's accidental slack
(26.2) is a coincidence.** The two are sums of different things.

**Stated limits.**
- A nation's modelled LNG demand is now its purchases from MODELLED
  exporters, not its whole use. Every days-of-cover figure scales with
  it: south_korea's nine-day mandate is 1.097 Mt (was 1.128). JODI's
  observed stock levels are NOT rescaled.
- Qatar's modelled production is 56.6 Mt against 80.5 exported, because
  24.1 Mt went to importers the model omits. A Hormuz event therefore
  threatens less LNG than the real one did, and the model's LNG falls
  100.0% through the strait against an observed 93.2%.
- The model's japan still buys no Gulf LNG (australia, canada, russia);
  the matrix has the real one taking 7.1 Mt. That is Phase 19's subject
  and is untouched here.
- The world-total disagreement M84 left open (GIIGNL 427.9, EIA about
  422) is CLOSED for LNG: both sides now read GIIGNL.

## M87 — a contract table for a probe (nothing written into the dataset)

`data/m87_staging/contracts.json`, built by `tools/m87_contracts.py` from
the two GIIGNL 2026 tables staged at M86 (PDF p. 11, quantities received in
2025; p. 12, spot and short-term quantities, "contracts of a duration of 4
years or less"). No new document was consulted.

- **Contract = received minus spot-and-short-term**, per country cell,
  summed to model nodes. It is the long-term part by the report's own
  four-year line; it is a DERIVED figure, not one GIIGNL prints.
- **Seven importers have no row in the spot table** (Indonesia is the only
  modelled one). They are read as zero spot, because the spot table's own
  row and column totals close without them. That is an inference from the
  totals, stated as one.
- **Placed: 168.2 Mt of contract on 43 exporter-to-importer pairs** the
  model has a direct LNG lane for (292.8 Mt received). **Unplaced: 20.0 Mt
  on 27 pairs with no direct lane** (russia to china 3.2, russia to
  europe_med 2.7, north_africa to turkey 2.3, united_states to
  united_kingdom 2.0, oman to japan 1.6 lead the list). Unplaced tonnes are
  reported and not used.
- **Japan's exposure to the strait is 4.2 Mt received, 2.9 on contract**
  (qatar 3.4 / 2.7, uae 0.8 / 0.2). The 7.1 Mt this project quoted at M85
  is GIIGNL's "Middle East" subtotal and includes 3.0 Mt from Oman, whose
  lanes in this model do not pass Hormuz.
- The probe applies a contract as a twelfth a month. GIIGNL gives no
  monthly schedule; ratable delivery is an assumption.

## M91 — The grain hunt: harvest months, silo readings, eight small figures

Staged in `data/m91_staging/`, wired into nothing. Retrieved 2026-12-27.
Every level is the CLOSE of the named month; a figure published "as of
1 April" is the close of March.

- **Official and read directly**: Statistics Canada 32-10-0007-01 (farm and
  commercial, three readings a year), SAGIS (South African maize, monthly,
  with deliveries from farms), USDA PSD December 2026, USDA World
  Agricultural Production September to December 2026, the AMIS-GEOGLAM
  calendar (months read off its coloured bars).
- **Official, read through a page that reprints it**: Rosstat (zerno.ru,
  finmarket.ru), Ukraine's State Statistics Service (trade press),
  Kazakhstan's Bureau of National Statistics (trade press), IBGE's 30 June
  readings (trade press; the December one is IBGE's own file), Argentina's
  MAGyP and India's DFPD (through the search service's copy of the page).
- **What the series leave out**: Russia, small private farms; Argentina,
  all farmers; India, everyone but the government, and corn; Brazil,
  stores under 1,200 t, and both readings miss the peak.
- **`pile_needed` in `growers.json` is DERIVED on two assumptions**: the
  crop arrives evenly across its sourced months (AMIS peak months count
  double) and leaves at an even rate all year. It screens; it is not a
  profile.
- Russia's level adds ALL grain at processors to farm wheat and corn, so
  barley inflates it.
- Two sources disagree on Argentine corn: USDA says end of March to August,
  AMIS paints February to April as the peak. USDA's is newer and is used.
- PSD's December figures and the carried August circular are different
  vintages.

## M92 — How much spare grain the world has (a probe input; nothing in the dataset)

Consulted: USDA PSD grains file, December 2026 release
(https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip,
fetched 2026-12-27), wheat + corn summed over every country listed.
Production less consumption: -16.2 Mt (2024/25), +54.5 (2025/26), -17.6
(2026/27). The model carries 1,864.6 against 1,740.1: +124.5. Stored in
`data/m92_staging/world_balance.json`.

Assumptions in the probe, none sourced: the seasonal share of the four partly
counted growers (counted pile over needed pile), ukraine's 1 January level
(18.7, inferred between two readings), and silo room above the last reading
for canada and kazakhstan. World D's silos are invented, for diagnosis only.

## M93 — The grain ledger, netted

Consulted: the USDA PSD grains file, December 2026 release (address in the
M92 section), marketing year 2025/26, wheat + corn. `tools/m93_net.py` builds
`data/m93_staging/psd_net.json`. Supply 1,972.0, demand 1,912.4, spare 59.7
Mt, which equals the stock built by the modelled countries that built stock.
Derived, not read: the proportional split of sales to omitted countries, and
the seasonal shares and two silo rooms described under M92.

**In the dataset since step 2 (2026-12-27)**, read by `tools/build_world.py`
from the staged files, never retyped. All 31 grain uses and every crop come
from this one table (sources `usda_psd_dec2026` and `m91_grain_stocks`).
Russia's and india's frozen `carryover` stores are replaced by their counted
silos, not added to. A grain price of zero in this model is the farm price of
spare grain, because growing the crop is not charged for; a price below zero
is storage rent still owed on stock held before the harvest.

## M94 — The silos against their own readings

Nothing new was consulted. The readings are M91's (`data/m91_staging/
stocks.json`). Months are matched to the 2026 reading, or 2025's where there
is none. Two series are not read whole: Russia's processors publish all grain
together, so their wheat and corn is DERIVED at its 31 December share (14.67
of 18.18); Kazakhstan's March reading has no corn (0.1 to 0.3 Mt in other
months). For russia, ukraine, argentina and india the seasonal share was set
from the size of the same series' swing, so a matching swing there proves
nothing; the timing and the levels in between do count.

`black_sea_grain_closed.json` is a stylized closure. Its four months are the
length M32 used, not a sourced event.

## M95 — The oil hunt (staged only; nothing in the dataset)

`tools/m95_oil_tables.py` reads the files and writes
`data/m95_staging/oil_tables.json`, with addresses and file hashes. All
figures are 2025. Fetched 2026-12-27:

- **EIA international bulk file** (dated 2026-12-18): crude including lease
  condensate, by country. World 84,675 thousand barrels a day, 4,216 Mt.
- **EIA Short-Term Energy Outlook bulk file** (2026-12-08): spare capacity.
  Saudi Arabia 2.265, Iraq 0.573, Kuwait 0.521, Algeria 0.067 million barrels
  a day. World stocks grew 1.68 (crude AND products together).
- **JODI Oil, 2025 file** (2026-12-21): refinery intake, imports, exports and
  crude burned directly, in tonnes, where all twelve months are reported.
- **OPEC Annual Statistical Bulletin 2026**, tables 3.5, 4.3, 5.2, 5.6, for
  countries that do not report to JODI. Each table is checked against its own
  regional and world totals. Its throughput includes some gas liquids.
- **China's statistics bureau**: 737.59 Mt refined in 2025, plants above its
  size threshold (read in the search service's copy). JODI's 790.1 for China
  is production plus net imports, so it counts oil put into tanks; not used.
- **OQ**, Oman: 93 million barrels refined (search service's copy).
- **EIA Today in Energy, 23 June 2026**: UAE capacity 4.2 and output 3.4
  million barrels a day (search service's copy). The UAE left OPEC and is not
  in the capacity series. Both are rounded, so the 0.8 spare is too.
- **IEA Oil Market Report, January 2026**: spare capacity as a cross-check
  only (search service's copy): UAE 0.64, Saudi Arabia 2.41 in December 2025.

Definitions: OPEC's production leaves out condensate and Canada's oil sands,
so it is NOT used. Barrels become tonnes at 7.33 for every country.

Not found or refused is listed in the file itself (`not_found`): Duqm's
refinery runs, Sudan's intake, the Energy Institute workbook, and a free
table of who buys whose crude. The world's reported crude imports exceed its
reported exports by 92 Mt, and no source says where that oil came from.

Sorting European countries into the northwest and Mediterranean nodes is this
project's judgement.

## M96 — The oil ledger, netted (a probe input; nothing in the dataset)

Nothing new was consulted; the inputs are M95's. DERIVED, not read: the 42.3
Mt the left-out countries are taken to buy (what is left after the EIA's
stock growth of 83.7), and its split over net exporters in proportion to their
net exports. The EIA's stock figure covers products as well as crude. Legal
stock obligations were held at today's tonnes.

## M97 — The oil ledger in the dataset

Nothing new was consulted; the inputs are M95's tables and M96's netting, read
by `tools/build_world.py` from the staged files and never retyped. Every crude
output and demand figure now comes from that one ledger: supply 4,246.8 Mt,
demand 3,952.5, spare 294.2, all of it named (210.5 spare capacity as the EIA
reports it, 83.7 stored in 2025). A test holds it closed.

Two things are DERIVED or missing, not read. east_africa's refinery intake was
not found and is counted as 0. The split of the left-out countries' purchases
is M96's.

**Legal stock requirements count fuel used at home** (the human's choice). Each
crude obligation carries its own `home_use` figure and source. Crude demand
now means refinery intake, and days of cover on that would have asked
south_korea to hold 15.3 Mt in 10.8 Mt of tank.

M76's finding that the implied fear is the same at every value in the gas
stop-price band no longer holds: 0.114 at the floor, 0.098 carried, 0.094 at
the ceiling.

## M99 — the pipes and rails hunt (staged, in the dataset nowhere)

Read on 2026-12-28 and staged in `data/m99_staging/pipes.json` with each
address. Pages fetched whole: EIA "Strait of Hormuz remains critical oil
chokepoint" (2025-06-16), the IEA's Strait of Hormuz facts page, BOTAS's
crude oil page, Argus "Yanbu gives Aramco limited option" (2026-03-10),
Reuters on Yanbu exports (2026-03-30). Eleven more were read only as the
excerpt a search returned (TASS and KazTransOil on CPC, SOCAR on Baku-Supsa,
Georgian Railway's 2025 report, Trans Mountain, three Canada Energy Regulator
pages, EIA and Egypt Oil & Gas on SUMED, Forbes Middle East on Kirkuk); the
record marks them `search_excerpt` and they must be fetched whole before any
figure is used. Barrels a day are converted at the dataset's 49.7954.
Not found: a capacity for the Kurdistan-region feeder line, any year-long
tested export rate for Yanbu, the Puget Sound spur's capacity. Not hunted
again: Druzhba, Skovorodino-Mohe, the Canada-US pipes, three rail lanes.

## M100 — the pipes probe (in memory, in the dataset nowhere)

No new source was read. Every ceiling the probe used is read from
`data/m99_staging/pipes.json`. Three kinds of number in it are NOT sourced
and must be before M101 writes anything: Yanbu's position (38.06 E, 24.09 N,
a map coordinate; the port is not in searoute's list), the lengths of the
four new pipes (1,500, 700, 970 and 1,000 km, map estimates, as the eight
existing pipes' lengths are), and SUMED's cost (set equal to the canal lane
beside it). Sea distances from Yanbu are searoute 1.6.0's.

## M101 — the pipes, the Red Sea ending and the canal tolls (in the dataset)

**Sources.** Every ceiling is read by `tools/build_world.py` from
`data/m99_staging/pipes.json`; every toll from `data/m101_staging/tolls.json`
(worked out by `tools/m101_tolls.py` from the Suez Canal Authority's Circular
7/2023 and the Panama Canal Authority's 2025 tariff, both fetched). The
eleven M99 sources first read as search excerpts were fetched whole at M100.5
(`data/m101_staging/hunt.json`). Yanbu's position (24.0894 N, 38.0619 E) was
fetched from Wikipedia's Yanbu article on 2026-12-31. Pipe lengths: Saudi
East-West 1,200 km, SUMED 320, CPC 1,511, Iraq-Turkey 986, Goreh-Jask "more
than 1,000" (carried as 1,000), all fetched. **Atyrau-Samara's 700 km is NOT
sourced**: the page did not load, and the figure stays labelled recollection.

**The rule for a ceiling** (the human's, M99): the usable figure where a
source gives one below the rated figure, else the rated one. So the Saudi
line is Yanbu's loading capacity (4.5 million b/d), not the pipe's 5 to 7;
Iraq-Turkey is the best year it ever carried; Goreh-Jask is the EIA's
effective capacity.

**Three things here are assumptions, and say so in the file.**
1. SUMED is charged the canal's crude toll. Its real tariff is not public.
   With no charge it carried 124 Mt in the probe, as the free way round a
   tolled canal.
2. LNG pays no canal toll. The published toll works out at 11.67 a tonne at
   Suez and 9.01 at Panama and is staged, not charged, because the model
   charges every cargo one freight rate per kilometre and that rate is too
   cheap for LNG. Charged, it took all 12.4 Mt of Qatari gas out of the canal.
3. The toll is for a loaded ship of one stated size per cargo. Pilotage,
   tugs, the empty return and the 2026 surcharge rises are not charged.

**The model against 2025, ordinary year (Mt).** These are gaps, reported and
not tuned.

| route | model | real 2025 | ceiling |
|---|---|---|---|
| Yanbu exports | 25.2 | 37.8 | 224.1 |
| CPC | 38.6 | 64.8 | 72.5 |
| Baku-Ceyhan | 11.2 | 28.2 | 50.0 |
| Iraq-Turkey | 26.5 | 2.7 | 26.5 |
| Atyrau-Samara | 17.5 | 11.1 | 17.5 |
| Georgian corridor | 19.0 | about 0 | 19.3 |
| Westridge | 31.4 | 22.9 | 31.4 |

Iraq-Turkey, Atyrau-Samara and Westridge run full with no shock applied.
Westridge is held as a shared ceiling of kind `terminal`, and the tests that
forbid a full strait in the ordinary year look at straits only.

**Not found or not done**: an LNG freight rate; SUMED's tariff; why Panama
carries nothing in the ordinary year; a source for Atyrau-Samara's length.

## M103 — the freight hunt (staged, in no lane yet)

Every figure is in `data/m103_staging/freight.json` with its address; all
thirteen sources were fetched on 2027-01-01. Distances are this dataset's own
lane distances where the quoted route is a lane the model has, and the
source's own distance where it states one.

| cargo | route | $/t, 2025 | km | per 1,000 km | source |
|---|---|---|---|---|---|
| crude | Middle East to East | 17.19 | 10,832 | 1.59 | OPEC bulletin 2026 |
| crude | West Africa to East | 25.73 | 18,719 | 1.38 | OPEC |
| crude | West Africa to US Gulf | 21.27 | 11,729 | 1.81 | OPEC |
| grain | US Gulf to Japan (Panama toll out) | 50.83 | 17,339 | 2.74 | USDA |
| grain | US Gulf to Rotterdam | 23.69 | 9,376 | 2.53 | USDA |
| grain | Santos to Shanghai | 37.73 | 20,346 | 1.85 | USDA / ESALQ |
| grain | Santos to Hamburg | 35.40 | 10,181 | 3.48 | USDA / ESALQ |
| gas | US Gulf to SW Europe, spot 2Q25 | 30.30 | 10,146 | 2.99 | GECF |
| gas | US Gulf to NE Asia by the Cape, spot 2Q25 | 90.90 | 29,449 | 3.09 | GECF |
| gas | Gladstone to Tokyo, modelled 2025 | 43.43 | 6,945 | 6.25 | FTI for the ACCC |
| gas | US Gulf to Asia, new ship, long-run | 119.69 | 17,224 | 5.98 | Gaffney Cline for the ACCC |
| pipe | CPC | 38.00 | 1,511 | 25.2 | KazMunayGas report 2025 |
| pipe | KazTransOil export lines | 21.68 | 1,000 | 21.7 | KazMunayGas report 2025 |
| pipe | Trans Mountain to Westridge | 56 to 73 | 1,150 | 49 to 63 | Trans Mountain tariff 120 |

**Conversions.** Gas: dollars per MMBtu times 50.5019 MMBtu a tonne (the
dataset's own chain). Tenge at 521.31 to the dollar (KazMunayGas, 2025
average). Canadian dollars at 1.3978 (Bank of Canada, 2025 average); 6.289
barrels a cubic metre and 7.33 barrels a tonne (the dataset's own).

**What these figures are not.** OPEC's routes have no stated ports or ship
sizes, so each was matched to the model's nearest lane by the builder. The
two spot gas figures cover one quarter, not the year. The US Pacific
Northwest row uses the model's Vancouver distance as a stand-in. Trans
Mountain's length is a recollection. The full not-found list is in the file.

## M105 — freight by cargo (in the dataset)

**What each lane charges.** Every sea lane charges its measured distance
times one rate per cargo, per tonne per 1,000 km. The rates are the ones
the human chose at M103's and M104's stops, read by the builder from
`data/m103_staging/freight.json` (`chosen.per_1000km`):

| cargo | rate | what it is | sources (all fetched) |
|---|---|---|---|
| crude oil | 1.5917 | mean of three 2025 dirty-tanker routes | `opec_asb_2026_dirty_costs` |
| grain | 2.6094 | mean of four 2025 bulk routes, the Panama toll taken out of one | `usda_gtor_2025q4`, `usda_brazil_2025` |
| gas | 3.037 | mean of two 2Q25 spot routes; boil-off not counted as freight | `gecf_feature_2026_07` |
| pipeline | 0.6 | UNSOURCED, a recollection, unchanged since M2 | none |
| rail | 1.0 | UNSOURCED, a recollection, unchanged since M2 | none |

The old single `cost` stays on each lane, marked superseded. A pipeline
that ends in a sea leg charges the sea leg at the oil rate.

**Canal tolls.** Charged for both passages (the loaded ship and its empty
return), and gas now pays: Suez oil 7.11, grain 8.32, gas 21.59; Panama oil
7.59, grain 6.05, gas 16.66 a tonne (`data/m101_staging/tolls.json`,
`round_trip_per_tonne`). M101 charged the loaded passage only and held gas
out; the human reversed both at M104's stop. SUMED pays the canal's crude
toll both ways and that is still an assumption.

**What these figures are not.** The freight rates are one year (2025) and,
for gas, one quarter of a record-low spot market. Published pipeline
tariffs (22 to 63 per 1,000 km) are not used: they repay the pipe and are
not the cost of one more tonne. A freight quote is a round voyage and the
toll is now counted the same way.

**A known inconsistency.** The staged grain rate took the LOADED Panama
toll (3.27) out of the US Gulf to Japan quote before dividing by distance;
the dataset now charges 6.05 for both passages. Redone with 6.05 the route
would read about 2.58 instead of 2.74 and the grain rate about 1.5% lower.
Not changed: the human chose the rates as staged.

**What the ordinary year looks like now.** Bill 53,881 (from 40,813).
Suez carries 47.5 Mt, 14% of its ceiling: grain and Yanbu crude, no gas.
Panama carries nothing (real: it carries all three). Yanbu ships 25.2 Mt
(real 37.8). Russia's pipe to China runs full (30.0 Mt), as do Iraq-Turkey,
Atyrau-Samara and Caspian-China; none of the Russian or Chinese pipes has
been re-hunted. Prices: oil up a median 1.5 a tonne, gas 20.3, grain 18.5;
two grain exporters' prices fell (argentina, brazil), because an
exporter's price is its buyer's less freight.

**The implied fear fell, 0.099 to 0.075**, against a committed prediction
that it would rise. It is still an implied volatility, not a hazard rate,
and the cause of the fall is not measured.
