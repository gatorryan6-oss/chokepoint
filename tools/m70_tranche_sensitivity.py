"""m70_tranche_sensitivity.py — the producer `tranche_sensitivity.json`
never had.

Run:
    python tools/m70_tranche_sensitivity.py            regenerate the record
    python tools/m70_tranche_sensitivity.py --show     ... and print the table
    python tools/m70_tranche_sensitivity.py --out PATH write somewhere else

WHY THIS EXISTS (M70.5). `snapshots/tranche_sensitivity.json` was written
at M19, re-scored at M19.5 and M20 (24 cases, both Phase 4 backtests) and
regenerated at M57 — every time by a session script that was never
committed. No tool in `tools/`, no commit in the history, carried its
`fear_only_ladder` key. The guard existed
(`test_the_sensitivity_records_exist_and_one_replays_live` re-solves the
"ALL LNG cores x0.8" case on every run); the instrument did not — the
M64 lesson's mirror image: a figure that was measured belongs to the
artifact that measured it, and here the artifact was a memory. M70's
data round found the record stale (unmet 167.56 stored against 184.88
live) and had nothing to re-run. This is that tool, reproducing the
committed record's schema key for key so every consumer is untouched.

WHAT IT MEASURES (M19's scoping decision 4, M20's extension): does the
Phase 4 verdict hang on the weakest numbers? Each sourced tranche VALUE
is moved ±20% one at a time — per node for the four LNG buyers, globally
for the crude block — and both backtests are re-solved under it:

  * `hormuz_2026_contested.json` — the throttled, contested strait. The
    conclusions: what crosses (LNG / crude / grain through Hormuz), the
    unmet total (pinned by the ceiling, so a perturbation must not move
    it) and whether every captive LNG core is fed.
  * `europe_2022_gas.json` — the pure rationing test, no chokepoint
    touched. The conclusions: Europe served, every core fed, the shed
    price-sensitive-only (every unmet tonne in a `switchable` slice),
    the unmet total, and WHO shed — the geography M20 recorded as a
    diagnosis rather than a pin.

A "flip" is a conclusion that changed: a boolean or a list that differs,
or a volume that moves by more than FLIP_TOL_MT. The reference row is the
unperturbed world under the same two scenarios, solved by the same code
in the same run — never a remembered number.

THE FEAR-ONLY LADDER (M19's "demand curve of fear"): the contest with NO
throttle, at a ladder of severities, recording the LNG premium per tonne,
Qatar's LNG sales, LNG through the strait, which tranches go unserved and
the bill. The peel the phase found — all four switchable slices stopping
at once between the premiums that bracket the 303.01/t stop-price — is
read off this table.

THE WORLD IS THE COLLAPSED ONE. These are measurements OF THE STATIC
ENGINE (M24's rule for the severity sweeps and the sensitivity records):
`World.collapsed()` strips the clock, the stores and the seasons, so the
record replays against what Phase 4 measured rather than whatever the
dynamic world does next. The live-replay test collapses the world the
same way.

This is a CONSUMER of the engine, never a part of it — the same side of
the boundary as severity_sweep.py, and for the same reason.
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver          # noqa: E402
from engine.world import load             # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
OUT_FILE = ROOT / "snapshots" / "tranche_sensitivity.json"
HORMUZ_SCN = ROOT / "scenarios" / "hormuz_2026_contested.json"
EUROPE_SCN = ROOT / "scenarios" / "europe_2022_gas.json"

CHOKEPOINT = "hormuz"
# The four LNG buyers whose tranche values M16-M18 sourced per node.
LNG_NODES = ["india", "china", "japan", "south_korea"]
LNG_LABELS = ["captive core", "switchable"]
# The crude block is one value structure applied to every crude consumer
# (M19.5), so it is perturbed globally, by label.
CRUDE_LABELS = {"core": "inelastic core", "margin": "elastic margin"}
FACTORS = [0.8, 1.2]
# The 2022 scenario scales three European LNG demands; "Europe served"
# means these three.
EUROPE = ["europe_nw", "europe_med", "united_kingdom"]
# The committed record's ladder, unchanged: dense through the peel.
LADDER = [0.0, 1.0, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0]
# A conclusion that is a volume "flips" when it moves by more than this.
# Half a megatonne: the live-replay test's own tolerance on the unmet
# total, and far above the ~1e-6 Mt the tie-break leaves between
# equally-cheap plans.
FLIP_TOL_MT = 0.5
# An unmet tonne below this is solver noise, not a buyer going short.
GONE = 1e-6


def _perturbed(world, picks, factor):
    """A copy of `world` with the value of every (node, commodity, label)
    in `picks` multiplied by `factor`. Tranches are copied, never edited in
    place — `collapsed()` shares them with the world it came from."""
    w2 = copy.copy(world)
    w2.nodes = [copy.copy(n) for n in world.nodes]
    for n in w2.nodes:
        if not n.tranches:
            continue
        n.tranches = {c: [dict(t) for t in ts] for c, ts in n.tranches.items()}
        for c, ts in n.tranches.items():
            for t in ts:
                if (n.id, c, t["label"]) in picks:
                    t["value"] = t["value"] * factor
    return w2


def _through(world, sol, commodity):
    ids = {e.id for e in world.edges_through(CHOKEPOINT)}
    return sum(f["volume"] for f in sol.flows
               if f["edge"] in ids and f["commodity"] == commodity)


def _unmet_by_label(sol, commodity, label):
    return sum(s["unmet"] for s in sol.shortage_detail
               if s["commodity"] == commodity and s["tranche"] == label)


def _solve(world, scenario):
    shocked = shock.apply(world, scenario)
    return shocked, solver.solve(shocked)


def conclusions_2026(world, scenario):
    shocked, sol = _solve(world, scenario)
    return {
        "lng_through_hormuz": round(_through(shocked, sol, "lng"), 4),
        "crude_through_hormuz": round(_through(shocked, sol, "crude_oil"), 4),
        "grain_through_hormuz": round(_through(shocked, sol, "grain"), 4),
        "unmet_total": round(sum(s["volume"] for s in sol.shortages), 4),
        "all_captive_cores_fed":
            _unmet_by_label(sol, "lng", "captive core") <= GONE,
    }


def conclusions_2022(world, scenario):
    shocked, sol = _solve(world, scenario)
    unmet_lng = {}
    for s in sol.shortages:
        if s["commodity"] == "lng" and s["volume"] > GONE:
            unmet_lng[s["node"]] = unmet_lng.get(s["node"], 0.0) + s["volume"]
    core_unmet = sum(s["unmet"] for s in sol.shortage_detail
                     if "core" in s["tranche"])
    non_switchable_unmet = sum(s["unmet"] for s in sol.shortage_detail
                               if s["tranche"] != "switchable")
    # Untranched demand going short would not appear in shortage_detail
    # as a tranche at all, so the aggregate is checked beside it.
    tranched_unmet = sum(s["unmet"] for s in sol.shortage_detail)
    total_unmet = sum(s["volume"] for s in sol.shortages)
    return {
        "europe_unmet": round(sum(unmet_lng.get(n, 0.0) for n in EUROPE), 4),
        "all_cores_fed": core_unmet <= GONE,
        "shed_is_price_sensitive_only":
            non_switchable_unmet <= GONE
            and abs(total_unmet - tranched_unmet) <= GONE,
        "unmet_total": round(total_unmet, 4),
        "who_shed_lng": sorted(unmet_lng),
    }


def flips(ref, got):
    """The conclusions that changed. `who_shed_lng` is deliberately NOT a
    conclusion here: M20 recorded the shed's geography as a DIAGNOSIS
    (the backtest's direction test does not assert it either), so a move
    in WHO sheds is reported in `shed_geography_moved_2022`, beside the
    flips, never as one."""
    out = {}
    for k, v in ref.items():
        if k == "who_shed_lng":
            continue
        g = got[k]
        if isinstance(v, bool) or isinstance(v, list):
            if g != v:
                out[k] = {"reference": v, "perturbed": g}
        elif abs(g - v) > FLIP_TOL_MT:
            out[k] = {"reference": v, "perturbed": g}
    return out


def cases():
    """The committed record's 24 cases, in its order."""
    out = []
    for node in LNG_NODES:
        for label in LNG_LABELS:
            for f in FACTORS:
                out.append((f"{node}/{label} x{f}",
                            {(node, "lng", label)}, f))
    for label, word in (("captive core", "cores"), ("switchable", "switchable")):
        for f in FACTORS:
            out.append((f"ALL LNG {word} x{f}",
                        {(n, "lng", label) for n in LNG_NODES}, f))
    return out


def crude_cases(world):
    out = []
    crude_nodes = [n.id for n in world.nodes
                   if n.tranches and "crude_oil" in n.tranches]
    for word, label in CRUDE_LABELS.items():
        for f in FACTORS:
            out.append((f"CRUDE {word} x{f}",
                        {(n, "crude_oil", label) for n in crude_nodes}, f))
    return out


def fear_only_ladder(world):
    rows = []
    premium = world.war_risk_premium.get("lng", 0.0)
    for sev in LADDER:
        if sev > 0:
            shocked, sol = _solve(world, {
                "name": f"fear only, severity {sev}",
                "modifications": [{"op": "contest_chokepoint",
                                   "chokepoint": CHOKEPOINT,
                                   "severity": sev}]})
        else:
            # Severity 0 IS the undisturbed world; `apply` rightly refuses
            # an empty modification list, so the ladder's foot is the
            # baseline solve.
            shocked, sol = world, solver.solve(world)
        qatar = sum(p["volume"] for p in sol.production_used
                    if p["node"] == "qatar" and p["commodity"] == "lng")
        by_tranche = {}
        for s in sol.shortage_detail:
            if s["commodity"] == "lng" and s["unmet"] > GONE:
                by_tranche[s["tranche"]] = round(
                    by_tranche.get(s["tranche"], 0.0) + s["unmet"], 4)
        rows.append({
            "severity": sev,
            "lng_premium_per_tonne": round(premium * sev, 2),
            "qatar_lng_sold": round(qatar, 4),
            "lng_through_hormuz": round(_through(shocked, sol, "lng"), 4),
            "lng_unmet_by_tranche": by_tranche,
            "total_cost": round(sol.total_cost, 4),
        })
    return rows


def build(world):
    t0 = time.perf_counter()
    scn26 = shock.load_scenario(HORMUZ_SCN)
    scn22 = shock.load_scenario(EUROPE_SCN)
    ref26 = conclusions_2026(world, scn26)
    ref22 = conclusions_2022(world, scn22)
    records = []
    for case, picks, f in cases() + crude_cases(world):
        w2 = _perturbed(world, picks, f)
        c26 = conclusions_2026(w2, scn26)
        c22 = conclusions_2022(w2, scn22)
        records.append({
            "case": case,
            "conclusions": c26,
            "conclusions_2022": c22,
            "flips_vs_reference": flips(ref26, c26),
            "flips_vs_reference_2022": flips(ref22, c22),
            "shed_geography_moved_2022":
                c22["who_shed_lng"] != ref22["who_shed_lng"],
        })
    ladder = fear_only_ladder(world)
    return {
        "what": ("M19/M19.5/M20 tranche-value sensitivity on BOTH backtests "
                 "(+/-20% per value; per-node for the LNG buyers, global for "
                 "the crude block) and the fear-only peel ladder (contest "
                 "with no throttle). REGENERATED BY tools/"
                 "m70_tranche_sensitivity.py on the COLLAPSED world (M24's "
                 "rule: a measurement of the static engine); the reference "
                 "row is solved in the same run, never remembered."),
        "built_with": {
            "tool": "tools/m70_tranche_sensitivity.py",
            "world": str(WORLD_FILE.relative_to(ROOT)).replace("\\", "/"),
            "scenarios": [str(HORMUZ_SCN.relative_to(ROOT)).replace("\\", "/"),
                          str(EUROPE_SCN.relative_to(ROOT)).replace("\\", "/")],
            "flip_tolerance_mt": FLIP_TOL_MT,
            "seconds": round(time.perf_counter() - t0, 1),
        },
        "reference_conclusions": ref26,
        "reference_conclusions_2022": ref22,
        "sensitivity": records,
        "fear_only_ladder": ladder,
    }


def show(data):
    r26, r22 = data["reference_conclusions"], data["reference_conclusions_2022"]
    print("reference 2026:", json.dumps(r26))
    print("reference 2022:", json.dumps(r22))
    n_flip = n_geo = 0
    print(f"\n{'case':32} {'LNG thru':>9} {'unmet26':>9} {'unmet22':>9} "
          f"{'cores':>6} flips")
    for r in data["sensitivity"]:
        fl = list(r["flips_vs_reference"]) + [
            k + "(2022)" for k in r["flips_vs_reference_2022"]]
        if r["shed_geography_moved_2022"]:
            fl.append("[2022 shed geography moved: "
                      + ",".join(r["conclusions_2022"]["who_shed_lng"]) + "]")
            n_geo += 1
        n_flip += bool(r["flips_vs_reference"] or r["flips_vs_reference_2022"])
        print(f"{r['case']:32} {r['conclusions']['lng_through_hormuz']:9.3f} "
              f"{r['conclusions']['unmet_total']:9.3f} "
              f"{r['conclusions_2022']['unmet_total']:9.3f} "
              f"{str(r['conclusions']['all_captive_cores_fed']):>6} "
              f"{', '.join(fl) or '-'}")
    print(f"\n{len(data['sensitivity']) - n_flip} of {len(data['sensitivity'])} "
          "cases hold every conclusion on both backtests; the 2022 shed's "
          f"geography moved in {n_geo} (a diagnosis, not a conclusion)")
    print(f"\n{'sev':>5} {'LNG $/t':>8} {'qatar':>7} {'thru':>7} "
          f"{'bill':>12} unmet by tranche")
    for row in data["fear_only_ladder"]:
        print(f"{row['severity']:5.1f} {row['lng_premium_per_tonne']:8.2f} "
              f"{row['qatar_lng_sold']:7.2f} {row['lng_through_hormuz']:7.2f} "
              f"{row['total_cost']:12.1f} {row['lng_unmet_by_tranche']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args(argv)
    world = load(str(WORLD_FILE)).collapsed()
    data = build(world)
    args.out.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"wrote {args.out} ({len(data['sensitivity'])} cases, "
          f"{len(data['fear_only_ladder'])} ladder rows, "
          f"{data['built_with']['seconds']} s)")
    if args.show:
        show(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
