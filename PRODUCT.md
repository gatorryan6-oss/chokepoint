# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

One user: a PhD scientist at his desk, on this Windows 11 machine only,
in long analysis sessions — building scenarios, reading prices, and
interrogating the model's honesty for hours at a stretch. He built the
engine (vibecoding with Claude Code) and knows every number's
provenance; the screen is his working instrument, not a demo.
Confirmed 2026-08-29: solo desk use; not designed for presentation.

## Product Purpose

A simulator of the world's physical trade plumbing: 31 country nodes,
109 lanes, 6 maritime chokepoints, three commodities (crude oil, LNG,
grain), solved as one minimum-cost-flow LP with a 12-month clock,
seasons, storage, surprise (late knowledge) and hedge (contemplated
risk) modes. You shock the network — close Suez, sanction a producer,
halve a harvest, fear a closure at a probability — it re-solves and
reports the delta. Fault injection at planetary scale. Success is the
user trusting every number on screen enough to reason from it.

## Positioning

The economics is not bolted on: the congestion prices ARE the solver's
dual values, carried with the raw duals they came from so every figure
is traceable. Honesty is the product's spine — sourced data with
provenance notes, explicit shortage, measured (never asserted)
identities, explainers that state what the model does NOT represent.

## Operating Context

Fully offline, single machine, dedicated port 5087 (Flask serving
server-rendered SVG; `run.bat` or `python app.py`). A headless CLI
sibling (`python -m engine.shock ...`) prints the same figures — the
console and terminal share explainer text and must never drift. The
console builds modification lists, POSTs them to the stateless
`/api/shock` pipe, and swaps server-rendered layers; scenario files on
disk work identically from browser and CLI.

## Capabilities and Constraints

- **Fully offline, test-enforced**: no web fonts, no CDN, no tile
  services, no external URLs anywhere in templates/ or static/ (the
  invariant greps for `http`). Typography must come from
  locally-installed stacks — legitimately including Windows-shipped
  faces (single-machine tool), e.g. Bahnschrift, Cascadia Code/Mono,
  Segoe UI Variable, Sitka, Consolas, Georgia.
- **The engine is headless; the map is a consumer.** Every number on
  screen starts life in `mapview.py` (tests read it there); the JS
  formats and reveals, computing nothing.
- **The SVG is server-generated** in every state (Jinja macros in
  `templates/_layers.html`); the browser swaps whole layers.
- Behavioural surface pinned by tests (`tests/test_app.py`,
  `tests/test_invariants.py`): element ids (`learns-select`,
  `fears-select`, `hedged-badge`, ...), the view-model shapes, the
  no-external-URL grep, arc-width semantics (√volume; annualized
  months), DISPLAY_NUDGE, port 5087. A redesign may restyle anything
  but must keep the suite green or amend tests deliberately with
  reasoning.
- Three commodities by decision; month names only because the dataset
  carries `calendar_origin`; badges (SURPRISE, HEDGED) follow the
  server's answer, never the inputs.

## Brand Commitments

Chosen by the human 2026-12-23 (M83) from three captures of the real page:
navy field, white crude, sky LNG, yellow grain, red reserved for trouble;
solid blocks and Franklin Gothic lettering. DESIGN.md is the authority. The
standing complaint it answers: "washed out", "hard to read", "not very
distinctive". Any later visual change is judged against those three first.

## Evidence on Hand

`data/world.json` (sourced dataset), `DATA_NOTES.md` (provenance),
`snapshots/*.json` (scorecards: seasons, foresight, fear),
`BUILDLOG.md` (the full build history, including the recorded M5-era
design diagnosis: no type hierarchy, uniform geometry, no contrast
steps, chrome crowding the map).

## Product Principles

1. Correct LP > honest data > structured data products > map UI — the
   UI never outranks what it displays.
2. Every on-screen number is traceable to the solver or the dataset;
   nothing is invented in the view layer.
3. Plausible-but-wrong is the enemy: indeterminate prices are flagged,
   caveats are shown, explainers say what the model does not claim.
4. The console and the CLI are two views of one engine and may not
   disagree.

## Accessibility & Inclusion

No product-specific requirement established (single known user, no
stated needs), but legibility is a stated preference (M83): lettering and cargo
colours clear their ground at 4.5 to 1, test-enforced.
