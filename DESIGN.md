---
name: Chokepoint
description: The world's trade plumbing in ship's paint. Colour is cargo, width is tonnage, red is trouble.
colors:
  field: "#0b2c4d"
  deep: "#061d35"
  lift: "#1d4a75"
  lift-hover: "#2a6299"
  rule: "#6d91b5"
  rule-soft: "#2c5379"
  ink: "#f7fafc"
  ink-soft: "#bfd2e4"
  crude: "#ffffff"
  lng: "#38c6f4"
  grain: "#ffc926"
  alarm: "#ff5a45"
  sound: "#5fe08f"
  rev: "#d59bff"
typography:
  heavy:
    fontFamily: "Franklin Gothic Heavy, Arial Black, Segoe UI, sans-serif"
    fontSize: "34px"
    fontWeight: 400
    lineHeight: 1
  medium:
    fontFamily: "Franklin Gothic Medium, Segoe UI Semibold, Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 400
  book:
    fontFamily: "Franklin Gothic Book, Segoe UI, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  mono:
    fontFamily: "Consolas, Cascadia Mono, monospace"
    fontSize: "13.5px"
rounded:
  none: "0px"
spacing:
  gutter: "22px"
  panel-y: "20px"
components:
  button-block:
    backgroundColor: "{colors.lift}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "4px 11px"
  button-block-active:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.deep}"
    rounded: "{rounded.none}"
  chip-shock:
    backgroundColor: "{colors.alarm}"
    textColor: "{colors.deep}"
    rounded: "{rounded.none}"
    padding: "0 0 0 11px"
  tooltip:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.deep}"
    rounded: "{rounded.none}"
    padding: "9px 13px"
---

# Design System: Chokepoint

## Overview

**Creative North Star: "Hull Paint"**

A navy field with four flat colours on it, legible at a glance the way
ship's markings and signal flags are. Chosen by the human on 2026-12-23
from three captures of the real page: the colours of one, the layout and
lettering of another. It replaced the "statistical atlas" (Phase 9), which
he found washed out, hard to read and not distinctive. He was right on
measured grounds: the grain band stood at 3.1 to 1 against its paper, many
labels were 9 to 12 pixels, the map used the middle half of its frame, and
the crude ink and the alarm ink were nearly the same red-brown.

**Key Characteristics:**
- Colour is cargo: white crude, sky LNG, yellow grain. Nothing else on the
  map uses those colours to mean something different.
- Red is trouble and only trouble.
- Solid square blocks for controls, the colour key and shocks. No
  hairline boxes, no paper, no italics.
- Bands are opaque and run side by side. They never blend.
- One type family in three weights.
- Fully offline: installed faces only, test-enforced (no `http` anywhere in
  templates/ or static/).

## Colors

### Primary
- **Crude White** (`--crude`, #ffffff): crude oil bands, key block, swatch.
- **LNG Sky** (`--lng`, #38c6f4): LNG bands, key block; links in the report.
- **Grain Yellow** (`--grain`, #ffc926): grain bands, key block. Also the
  "contested" verdict and the focus ring, which are never on the map.

### Secondary
- **Trouble Red** (`--alarm`, #ff5a45): shut straits, regions going short,
  rising costs, shrunk lanes, active shocks, the knowledge stamps, errors.
- **Relief Green** (`--sound`, #5fe08f): nothing unmet, falling costs, grown
  lanes, a check that passed.
- **Reversal Violet** (`--rev`, #d59bff): reversed lanes in "changes only".

### Neutral
- **Field** (`--field`, #0b2c4d): map and report.
- **Deep** (`--deep`, #061d35): title bar and console; also the lettering on
  every coloured block.
- **Lift** (`--lift`, #1d4a75): controls.
- **Ink** (`--ink`, #f7fafc) and **Soft Ink** (`--ink-soft`, #bfd2e4):
  lettering, primary and secondary.
- **Rule** (`--rule`, #6d91b5) and **Soft Rule** (`--rule-soft`, #2c5379):
  the 3px lines between regions of the page; table rows.

### Named Rules
**The Red Rule.** Red is never a cargo colour and never appears on the
undisturbed world. A contested strait (open but expensive) is yellow, never
red. A weak data source is a caveat (dashed underline), never red.

**The Contrast Rule.** Every lettering and cargo colour clears both grounds
at 4.5 to 1 or better. `tests/test_app.py` computes it from the stylesheet.

**The Side By Side Rule.** Bands are opaque. The three cargoes sit next to
each other through a strait (`LANE_OFFSET`, `STRAIT_SIDE` in `mapview.py`)
so none hides another. Crude is drawn first, then LNG, then grain, and all
of a cargo's casings go down before any of its bands, so a casing can never
slice a trunk and make it look thinner than it is.

## Typography

**Franklin Gothic**, three weights: Heavy for the name and report titles;
Medium for headings, figures, place names and buttons; Book for reading
text and labels. All three were confirmed by rendering them on this machine
on 2026-12-23. "Franklin Gothic Demi" is installed but the browser does not
find it by that name, so it is not used. Other machines fall back to Segoe
UI or Arial.

### Hierarchy
- **Name** (Heavy, 34px): the H1 only.
- **Report title** (Heavy, 23px); **section** (Medium, 17px, 2px rule).
- **Headline figures** (Medium, 28px); key tonnage 20px.
- **Body** (Book, 16px / 1.5); report tables and console 15px.
- **Map**: places 14.5, strait names 13, strait figures 14 (canvas units).
- **Small** (14px): notes, table headers, stat labels.
- **Month strips** 13px: twelve columns have to fit.
- **Timeline** (Consolas, 13.5px): the CLI's block; must match it to the
  digit.

Sentence case throughout. No tracked capitals.

## Layout

Title bar (name, bill, unmet demand, solve time, and the colour key as
solid blocks flush to the right edge); map and a 410px report side by side;
console across the bottom. 3px rules separate the regions.

The map fills its canvas: `mapview._px` maps the extents the dataset's
places actually occupy, not the whole 0 to 100 square. There is no
coastline, on purpose: positions are schematic, so real coasts would put
countries off their shores.

Steps: at 1420px the report narrows and figures step down; at 1240px the
colour key becomes a full-width row; at 1000px the report stacks under the
map; at 520px the key becomes two by two. This is a desk instrument; the
narrow layouts are a working column.

## Elevation & Depth

Flat. Depth is tone: deep bars, field, lifted controls. The tooltip is the
only thing with a shadow.

## Shapes

Square corners everywhere. Bands end flat. Pipelines and overland lanes dash
`4 4`; **a dash always means pipeline**, so selecting a region dims the
other lanes and leaves its own exactly as drawn. A lane the shock emptied is
dotted `2 6` along its old route at its old width.

## Components

### Buttons and fields
Solid lift block, no border, at least 30px tall. Hover brightens. Active is
white with deep lettering. A closed chokepoint's button turns red and is
struck through.

### The colour key
Four fused blocks that are both legend and filter. The selected one carries
a 7px bar along its foot.

### Strait tags
A deep box with a white edge: the percentage, and a bar along the foot that
fills from the left as the strait does. 80% and over turns red. Closed is a
solid red box reading SHUT.

### Places
A field-coloured dot in a white ring, sized by tonnage; red when the region
goes short.

### Chips (active shocks)
Red block, deep lettering, dismiss cross.

### Verdicts
A check that passed is a quiet green outline. A failure is a solid red
block. Contested is solid yellow.

### Stamps (knowledge modes)
Solid red caption (SURPRISE, MISJUDGED, HEDGED, ROLLED), following the
SERVER's answer, never the inputs. **A stamp is a caption, not a
paragraph**: about 60 characters, 90 at most; the hover slip carries the
detail.

## Do's and Don'ts

### Do:
- **Do** keep width tied to the square root of tonnage.
- **Do** give any new strait a direction in `STRAIT_SIDE`; a test fails by
  name without one.
- **Do** keep `[hidden] { display: none !important; }`: several containers
  carry `display: flex`, which would otherwise silently defeat it.
- **Do** start any new on-screen number in `mapview.py`; the JS formats and
  reveals, computing nothing.
- **Do** regenerate the README's pictures with `tools/make_screenshots.py`
  after any visual change.

### Don't:
- **Don't** reference any external URL; the invariant test greps for `http`.
- **Don't** use red for a caveat, an emphasis or a cargo.
- **Don't** blend bands or thin them with casings inside one cargo.
- **Don't** dash anything that is not a pipeline or overland lane.
- **Don't** draw coastlines.
- **Don't** set text under 13px.
- **Don't** restyle the timeline table out of Consolas.
