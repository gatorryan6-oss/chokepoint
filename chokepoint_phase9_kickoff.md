# Chokepoint — Phase 9 kickoff: the visual redesign (the atlas)

> **Decisions taken with the human, 2026-08-29, before this document:**
> 1. **Audience: one analyst at his desk.** Density and long-session
>    legibility outrank presentation drama. The tool runs offline on
>    this one Windows 11 machine, port 5087.
> 2. **Everything visual is on the table.** The incumbent look (dark
>    navy ocean, orange/teal/gold) is evidence of what the subject is,
>    not authority over what it becomes. Only data and behaviour are
>    sacred.
> 3. **Full scope: chrome AND cartography.** The map's own drawing —
>    arcs, marks, badges, labels — is in scope, not just the panels
>    around it.
> 4. **The visual world: THE STATISTICAL ATLAS**, chosen by the human
>    from a structured hand (assigned by the impeccable skill's
>    direction roll, seed key baff7a22; alternates and the category
>    standard were offered and declined). Minard's engraved flow maps
>    and the mid-century statistical atlas: the map as a printed
>    plate. This is not retro decoration — flow bands whose width IS
>    the quantity are Minard's grammar, and this model already speaks
>    it (√volume arc widths since M4).
> 5. **Code-led build.** No image generation exists in this session;
>    the ambition lives in the direction contract below and is audited
>    at the finish review.

## 0 — Working agreement (read this first)

The full working agreement lives in `~/.claude/CLAUDE.md` and loads
automatically — follow it. Build in small runnable increments; STOP at
the phase checkpoint; commit at every milestone; patch gaps with
decimal milestones (M42.5), never regenerate this document mid-build.
Append a `BUILDLOG.md` entry at the end of every milestone.

**This is a redesign phase, so the invariants are the spec.** Read
`BUILDLOG.md` end to end and confirm Phase 8's state first (M38–M41
committed, suite green, verify PASS). The behavioural surface the
tests pin — element ids, view-model shapes, arc-width semantics
(√volume; drawn months annualized ×T), DISPLAY_NUDGE applying to dots
and endpoints alike, the offline grep, port 5087, the JS computing
nothing, every on-screen number starting life in `mapview.py` — is
LOAD-BEARING and survives the redesign untouched. A test may be
amended only deliberately, with reasoning in its docstring, and
restyling is never such a reason. `PRODUCT.md` (new, committed with
this kickoff) records the product truth the design serves.

## 1 — The direction contract

This contract is the build's law; the finish review audits against it.
It also goes, abridged, into the opening comment of `templates/
map.html`.

- **THESIS.** The world's plumbing drawn as an atlas plate: flow bands
  whose width is the tonnage, engraved on paper, annotated like
  evidence. The category default this refuses: the dark glowing
  control room (the incumbent, and every dashboard like it).
- **OWN-WORLD.** Aged plate-paper ground (warm, light); near-black
  engraving ink; three spot inks for the commodities (an engraved
  vermilion for crude, a Prussian teal for LNG, an ochre for grain);
  one ALARM second ink (red) that only shocked states may print.
  Hairline rules (0.5–0.75px), letterpress-flavoured numerals
  (tabular, from locally-installed faces — probed at M42, never
  assumed), condensed caps for marginalia labels, generous plate
  margins. Every control is printed marginalia: chips, selects,
  buttons and badges drawn in the plate's grammar — no modern widget
  survives. Absence is drawn: closed lanes as dashed ghost bands,
  zero-flow lanes as ghost hairlines.
- **STORY.** The analyst reads the plate the way Minard's readers
  did — width is quantity, ink is commodity — then shocks the world
  from the margins and watches the plate reprint: deltas in the
  second ink, plate-wide, with the title block's headline figures
  (the bill, unmet demand) restating the damage at a glance.
- **FIRST VIEWPORT.** One full-bleed plate. Top: a letterpress title
  block — the plate's name, the solve's headline figures set LARGE,
  the commodity legend as an ink-swatch key. The map is the page:
  hairline display-only coastline geometry (or a graticule, decided
  at M43 by what the craft supports), spot-ink flow bands squeezing
  through six named straits, engraved place marks with letterpress
  labels. Right margin: the report as plate annotations. Bottom
  margin: the console as the plate's printed apparatus.
- **FINISH.** Unreviewed and undocumented is unfinished; this phase
  ends with the finish review, the verdict, DESIGN.md, and a green
  suite.

## 2 — Locked-in constraints (inherited, non-negotiable)

- Fully offline (test-enforced): no web fonts, no CDN, no external
  URLs anywhere in templates/ or static/. Typography comes from
  locally-INSTALLED faces, verified against this machine at M42 (the
  M0 rule: never guess what is installed — probe), with honest
  fallback stacks.
- The engine, the view model, and the API do not change. This phase
  touches `static/style.css`, `templates/`, `mapview.py`'s drawing
  geometry (never its numbers), and `static/map.js` only where
  display demands. Any new on-screen number still starts life in
  `mapview.py`.
- Coastline or graticule geometry, if added, is DISPLAY-ONLY (like
  DISPLAY_NUDGE): hand-authored simplified paths in the template,
  never presented as sourced geography, never consulted by anything.
- The M27 rendering rules stand: drawn months annualized ×T, levels
  never; one vmax shared between baseline and shocked widths.

## 3 — Milestones

- **M42 — The plate's materials (tokens, type, chrome).** Probe the
  machine's installed faces (registry/font dir — the M0 rule applied
  to fonts) and choose the plate's stacks; replace the token palette
  (paper/ink/spot inks/second ink); restyle the header into the title
  block with headline-scale figures, and every console row, chip,
  select, badge and button into printed marginalia. The map SVG stays
  temporarily as-is on the new ground. ✅ *Checkpoint: suite green,
  live drive, the chrome fully in the plate's grammar — no modern
  widget left above or below the map.*
- **M43 — The cartography (the plate itself).** `mapview.py` +
  `templates/_layers.html`: flow bands (butt caps, junction
  discipline), engraved place marks and letterpress labels,
  chokepoints as named strait callouts with utilization gauges,
  ghost bands for closed lanes and ghost hairlines for idle ones;
  the display-only coast/graticule decision, made by building both
  ways cheaply and keeping the one that holds at plate quality.
  ✅ *Checkpoint: suite green (label-collision measurement rerun, the
  M4 discipline), the annualized-month identity still pinned, live
  drive.*
- **M44 — The annotations (report, panels, timeline, months).** The
  impact report and node/chokepoint panels as plate annotations; the
  second-ink register across the whole plate for shocked worlds
  (delta arcs, changed figures, badges); the scrubber and timeline
  in the plate's apparatus; SURPRISE/HEDGED badges as printed stamps.
  ✅ *Checkpoint: suite green; drive every mode live — shock, surprise,
  hedge, months — zero console errors.*
- **M45 — The finish.** The mechanical detector over the changed
  surface; the impeccable finish review (fresh reviewer, screenshots
  desktop-width and the pane's width, fix rounds within its budget);
  DESIGN.md written from the built world by the documenter;
  BUILDLOG current-state update; PHASE 9 COMPLETE.
  ✅ *Checkpoint: reviewer's verdict reported at its actual scope;
  `verify.py --restart` PASS; full suite green.*

**STOP at the end of this phase and wait for my confirmation.**

## 4 — What this phase deliberately does NOT touch

The engine and its Solutions; the view-model's numbers; the CLI; the
scenario files; the tests' behavioural pins (amendments only with
docstring reasoning); the deferred list (multistage/rolling fear, risk
aversion, floating storage, per-buyer stop-prices, recollection
pipeline capacities, uncapped overland lanes) — all live to Phase 10.
