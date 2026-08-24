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

Three caveats matter more than everything else here.

**1. Chokepoint capacities are derived, not engineering figures.** This is
the single weakest number in the dataset, and it is load-bearing — the whole
project is about what happens when a chokepoint saturates. EIA publishes
*observed transit volumes*, not capacity. A canal's real ceiling is set by
lock cycles, draft, beam and traffic management, and none of the sources
retrieved state one. So each capacity is: the highest observed quarterly oil
transit in 2025, converted to Mt/yr, multiplied by a factor for the non-oil
cargo sharing the same water, times 1.15 headroom. **Replace these with real
engineering capacities before believing any specific saturation claim.** The
model's *structure* is sound; these particular ceilings are assumptions.

**2. Route distances are unverified recollection.** All 96 lane distances
were estimated from a world map, not measured with a routing service. They
are good enough to get the *ordering* of routes right — Gulf-to-Asia via
Malacca really is shorter than via the Cape — which is what drives routing.
They are not good enough to quote.

**3. Two different measures of "oil" appear in the sources.** EIA STEO Table
3d reports **crude oil only** (78.89 million b/d worldwide, 2025). The EIA
FAQ reports **total petroleum and other liquids** (US 21.91 in 2023). These
are different quantities. Where a country appears only in the FAQ (Canada,
Brazil, UAE), its figure is tagged `eia_faq_709:total_liquids` and the
loader raises a warning naming those nodes. Do not compare them with
crude-only nodes as though they were the same measure.

---

## Provenance tiers

Every quantity in `world.json` carries a `src` tag. This is the working
agreement's rule about never fabricating provenance, made mechanical:

| Tier | Meaning |
|---|---|
| a source id (e.g. `eia_steo_3d`) | Taken from a document **actually retrieved on 2026-08-24**, listed below. |
| `derived` | Arithmetic on sourced figures — unit conversions, residuals, regional splits. Traceable, but no source states this number. |
| `recollection` | From model training. **NOT verified this session.** Treat as a placeholder with roughly the right magnitude. |

As built, the 400 quantities in the dataset break down as:

- **72 sourced** — the spine: oil production by country, chokepoint transit
  volumes, LNG exporter volumes, and the entire grain table.
- **193 derived** — mostly per-lane costs (computed from distance) and the
  crude demand reconciliation.
- **135 unverified recollection** — mostly the 96 lane distances, plus
  smaller producer/consumer figures for countries the sources aggregate away.

Run `python -m engine sources` to print this census from the data itself
rather than trusting this document to stay current.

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
| million barrels/day (crude) | Mt/yr | × 49.80 | `recollection` — 365 days ÷ 7.33 barrels per tonne |
| Bcf/day (LNG) | Mt/yr | × 7.60 | `recollection` — 365 days ÷ 48.0 Bcf per Mt LNG |
| thousand tonnes (grain) | Mt/yr | ÷ 1,000 | exact |

The two conversion constants are standard industry figures but were **not
retrieved this session**, so they are tagged `recollection`. They are worth
five minutes of verification before publication.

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

1. **Real chokepoint engineering capacities.** Everything about saturation
   depends on them and they are currently derived from transit volumes.
2. **Measured sea distances** for the 96 lanes, replacing map estimates.
3. **The two unit conversion constants**, which are five minutes of work.
4. **Country-level LNG import volumes** for the big Asian buyers.
5. **UAE, Canada and Brazil crude-only production**, to retire the
   total-liquids mismatch entirely.

Two items promoted onto this list by the M3 backtest above, both about the
model rather than the data — see `BUILDLOG.md` for their status:

6. **How a contested chokepoint rations its remaining capacity.** The LP
   allocates it to the highest-value cargo. The 2026 data says reality
   allocated it by war-risk insurance and willingness to sail, which cut
   LNG first. Per-commodity chokepoint claims are not trustworthy until
   this is represented.
7. ~~**Distances that do not satisfy the triangle inequality** create exact
   cost ties, and the solver breaks a tie arbitrarily, so a diff shows lanes
   "rerouting" that were never affected by the shock.~~ **Handled at M3.5**
   by breaking ties canonically in the solver: the same probe that showed
   73.7 Mt of phantom rerouting now shows 7.8e-11 Mt. Measured distances are
   still worth having (item 2), but no longer for this reason.
