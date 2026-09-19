"""M56(a): the leverage census — which remembered numbers actually
move the world.

The dataset carries 83 quantities on the `recollection` tier: figures
this project believes but never consulted a document for. A sourcing
pass cannot chase all of them, and should not chase the inert ones, so
this instrument aims the hunt. For every recollection leaf it perturbs
the value by ±20%, re-solves the whole world, and records what moved:
the bill, the worst determinate price, whether anything saturated,
whether the baseline went short.

Ranked by the largest absolute bill move, the top of the list IS the
hunt list. A figure that moves nothing at ±20% stays recollection with
its rank recorded, which is itself a finding: the next hardening round
knows where not to look.

**Every leaf is measured in SEVERAL WORLDS, and the shocked ones are
not optional.** A demand stop-price cannot move an undisturbed world: no
tranche sits at its bound when nobody is short, so the whole Phase 4
sourcing effort would rank at exactly zero and the census would aim the
hunt away from the numbers a shock makes load-bearing. So each leaf is
perturbed in the BASELINE and in each shocked world below, and ranked on
the LARGEST move across them, with every world reported separately. A
figure that is inert in all of them is inert in the sense this project
cares about.

**M64 RE-AIMED IT, because the shocked world had stopped going short.**
See `SHOCKS` below for the argument and the measured table; `--survey`
reprints that table, so the aim is checkable rather than remembered.

Two further things this deliberately does, both stated in the M56 spec:

* **A leaf the loader REJECTS is a row, never a crash.** Tranche shares
  must sum to 1, tranche values must descend, a profile's mean must be
  exactly 1 — so some leaves cannot move alone. Those are recorded as
  `unperturbable` carrying the loader's own plain-English message.
* **Leaves that share a value AND a note are ALSO perturbed as a
  GROUP.** 31 nodes carry the same remembered crude stop-price of
  1,000/t; that is ONE decision copied 31 times, and its leverage is
  what happens when it ALL moves, not what happens when Argentina's
  copy moves alone. Groups are reported beside the per-leaf rows and
  never mixed into their ranking.

Run:  python tools/m56_leverage.py            (writes the snapshot)
      python tools/m56_leverage.py --top 15   (and prints the top 15)
      python tools/m56_leverage.py --survey   (the aim, re-measured)
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.world import load, WorldIntegrityError          # noqa: E402
from engine.solver import solve                             # noqa: E402
from engine.shock import apply, load_scenario               # noqa: E402

WORLD = ROOT / "data" / "world.json"
OUT = ROOT / "snapshots" / "leverage_census.json"

# THE SHOCKED WORLDS EVERY LEAF IS ALSO MEASURED IN — re-aimed at M64.
#
# M56 aimed this at `hormuz_2026_timed`, because it was the project's
# headline instrument AND it went short. It no longer goes short: M58
# found its unmet demand had fallen to 0.0000 Mt as the dataset
# hardened, and a world with no gap cannot price a stop-price. Measured
# at M64 on today's world, that blinded 41 of the 77 recollection
# leaves — 31 crude stop-prices, 6 LNG tranche shares, 4 LNG tranche
# values — which then ranked at exactly zero by construction rather
# than by being inert. M58 saw the symptom and wrote down the fix:
# "the next census needs a shocked world that still produces a gap."
#
# The replacement is TWO shocked worlds, picked off `--survey`'s
# measured table (unmet Mt, and the tranche bounds that actually bite):
#
#   hormuz_2026    167.5574 Mt unmet — the headline instrument's
#                  permanent twin. Crude short at 10 of the 31 tranched
#                  nodes, LNG at all 4, Hormuz itself saturated.
#   hormuz_closed  411.5392 Mt unmet — the severe end. Crude short at
#                  25 of 31, LNG at all 4, and 28.15 Mt of GRAIN short:
#                  the only shipped regime that prices the eight
#                  grain-consumption leaves under scarcity at all.
#
# BOTH rather than either, and the reason is that they expose different
# halves of the blind class. A hunt list wants the worst case across the
# regimes this project actually models, and the two are reported
# separately so a figure that bites only in the severe world reads as
# exactly that rather than hiding inside one merged number.
#
# What was deliberately NOT done: no scenario was authored to make the
# census work. Both are shipped, frozen instruments.
SHOCKS = {
    "hormuz_2026": ROOT / "scenarios" / "hormuz_2026.json",
    "hormuz_closed": ROOT / "scenarios" / "hormuz_closed.json",
}
AIM = (
    "M64 re-aim: hormuz_2026_timed stopped going short (0.0000 Mt at "
    "M58), which blinded the 41 of 77 recollection leaves that are "
    "tranche figures \u2014 they can only move a world that has a gap. "
    "Re-aimed at hormuz_2026 (167.5574 Mt unmet; crude short at 10 of "
    "31 tranched nodes, LNG at 4 of 4) and hormuz_closed (411.5392 Mt; "
    "crude 25 of 31, LNG 4 of 4, and the only shipped regime with grain "
    "short). Ranked on the largest move across all three worlds, each "
    "reported separately. Re-derive the table with --survey."
)

FACTORS = (0.8, 1.2)
SATURATED = 0.999          # a chokepoint this full is saturated
EPS = 1e-9


# ===================================================================== #
#  Finding the leaves
# ===================================================================== #

def recollection_leaves(raw):
    """[(path, value, note)] for every {"value": v, "src": "recollection"}.

    The path is a list of keys/indices, which is how the perturbation
    finds its way back to the leaf in a deep copy.
    """
    found = []

    def walk(obj, path):
        if isinstance(obj, dict):
            if (obj.get("src") == "recollection"
                    and isinstance(obj.get("value"), (int, float))
                    and not isinstance(obj.get("value"), bool)):
                found.append((list(path), float(obj["value"]),
                              obj.get("note") or ""))
            for k, v in obj.items():
                walk(v, path + [k])
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, path + [i])

    walk(raw, [])
    return found


def describe(raw, path):
    """A human-readable name for a leaf, built from the objects it sits
    inside — 'russia__china__pipe.capacity' rather than 'edges/17/capacity'.
    """
    parts, node = [], raw
    for key in path:
        node = node[key]
        if isinstance(key, int):
            ident = None
            if isinstance(node, dict):
                ident = node.get("id") or node.get("label")
            parts.append(str(ident) if ident else f"[{key}]")
        else:
            parts.append(str(key))
    # 'nodes/united_states/production/crude_oil' reads better without the
    # container name, which the next part always implies.
    if parts and parts[0] in ("nodes", "edges", "chokepoints"):
        parts = parts[1:]
    return ".".join(parts)


def set_at(raw, path, value):
    node = raw
    for key in path[:-1]:
        node = node[key]
    node[path[-1]]["value"] = value


# ===================================================================== #
#  Measuring one world
# ===================================================================== #

def _read(sol):
    return {
        "bill": sol.total_cost,
        "carry": sol.carrying_charge,
        "prices": {(p["node"], p["commodity"]): p["price"]
                   for p in sol.prices if p["determinate"]},
        "saturated": sorted(u["chokepoint"] for u in sol.utilizations
                            if u["utilization"] >= SATURATED),
        "unmet": sum(s["volume"] for s in sol.shortages),
    }


def measure(raw, scenarios=None):
    """Solve a mutated dataset, undisturbed and in each shocked world.
    Or a rejection.

    The loader is the referee: a perturbation that breaks a documented
    invariant (shares summing to 1, descending values, a profile's mean)
    comes back as a WorldIntegrityError, and that is a row in the census
    rather than a crash.
    """
    tmp = ROOT / "data" / "_m56_probe.json"
    tmp.write_text(json.dumps(raw), encoding="utf-8")
    try:
        world = load(tmp)
    except WorldIntegrityError as exc:
        return {"rejected": str(exc)}
    finally:
        tmp.unlink(missing_ok=True)

    # A perturbation the loader accepts can still produce a world the
    # solver cannot solve (an infeasible mutant, most plausibly a
    # capacity cut below a floor). That is a row too, not a crash.
    try:
        out = {"baseline": _read(solve(world))}
        for label, scenario in (scenarios or {}).items():
            out[label] = _read(solve(apply(world, scenario)))
    except Exception as exc:                       # noqa: BLE001
        return {"rejected": f"{type(exc).__name__}: {exc}"}
    return out


def _compare_one(base, case):
    moved, where = 0.0, None
    for key, val in case["prices"].items():
        if key in base["prices"]:
            gap = abs(val - base["prices"][key])
            if gap > moved:
                moved, where = gap, key
    return {
        "bill_delta": case["bill"] - base["bill"],
        "carry_delta": case["carry"] - base["carry"],
        "worst_price_delta": moved,
        "worst_price_at": "/".join(where) if where else None,
        "prices_lost": sorted(
            "/".join(k) for k in set(base["prices"]) - set(case["prices"])),
        "new_saturation": sorted(set(case["saturated"])
                                 - set(base["saturated"])),
        "unmet_delta": case["unmet"] - base["unmet"],
    }


def compare(base, case):
    """Every world, side by side. `moved` is the LARGEST bill move across
    them — the number the ranking uses — so a figure that only bites
    under a shock cannot be ranked inert."""
    if "rejected" in case:
        return {"rejected": case["rejected"]}
    out = {label: _compare_one(base[label], case[label])
           for label in base if label in case}
    out["moved"] = max(abs(v["bill_delta"]) for v in out.values()
                       if isinstance(v, dict))
    return out


# ===================================================================== #
#  The census
# ===================================================================== #

def census(verbose=True):
    raw = json.loads(WORLD.read_text(encoding="utf-8"))
    leaves = recollection_leaves(raw)
    scenarios = {label: load_scenario(p) for label, p in SHOCKS.items()}
    if verbose:
        print(f"M56(a) leverage census — {len(leaves)} recollection leaves, "
              f"each in {len(scenarios) + 1} worlds (baseline + "
              f"{' + '.join(scenarios)})")
        print("=" * 72)

    base = measure(copy.deepcopy(raw), scenarios)
    assert "rejected" not in base, "the real dataset must load"

    rows, started = [], time.time()
    for i, (path, value, note) in enumerate(leaves, 1):
        row = {"path": "/".join(str(p) for p in path),
               "name": describe(raw, path), "value": value,
               "note": note[:200], "cases": {}}
        for factor in FACTORS:
            mutant = copy.deepcopy(raw)
            set_at(mutant, path, value * factor)
            row["cases"][f"x{factor}"] = compare(base,
                                                 measure(mutant, scenarios))
        row["unperturbable"] = any("rejected" in c
                                   for c in row["cases"].values())
        row["leverage"] = 0.0 if row["unperturbable"] else max(
            c["moved"] for c in row["cases"].values())
        row["leverage_baseline"] = 0.0 if row["unperturbable"] else max(
            abs(c["baseline"]["bill_delta"]) for c in row["cases"].values())
        for label in SHOCKS:
            row[f"leverage_{label}"] = 0.0 if row["unperturbable"] else max(
                abs(c[label]["bill_delta"]) for c in row["cases"].values())
        rows.append(row)
        if verbose:
            mark = "REJECTED" if row["unperturbable"] else \
                f"{row['leverage']:12,.2f}"
            print(f"  [{i:3d}/{len(leaves)}] {row['name'][:52]:52s} {mark}")

    # --- the group pass: one remembered decision copied many times ----
    groups = {}
    for path, value, note in leaves:
        if note:
            groups.setdefault((round(value, 6), note), []).append(path)
    group_rows = []
    for (value, note), paths in sorted(groups.items(),
                                       key=lambda kv: -len(kv[1])):
        if len(paths) < 2:
            continue
        row = {"members": len(paths), "value": value, "note": note[:200],
               "names": [describe(raw, p) for p in paths], "cases": {}}
        for factor in FACTORS:
            mutant = copy.deepcopy(raw)
            for path in paths:
                set_at(mutant, path, value * factor)
            row["cases"][f"x{factor}"] = compare(base,
                                                 measure(mutant, scenarios))
        row["unperturbable"] = any("rejected" in c
                                   for c in row["cases"].values())
        row["leverage"] = 0.0 if row["unperturbable"] else max(
            c["moved"] for c in row["cases"].values())
        row["leverage_baseline"] = 0.0 if row["unperturbable"] else max(
            abs(c["baseline"]["bill_delta"]) for c in row["cases"].values())
        for label in SHOCKS:
            row[f"leverage_{label}"] = 0.0 if row["unperturbable"] else max(
                abs(c[label]["bill_delta"]) for c in row["cases"].values())
        group_rows.append(row)
        if verbose:
            print(f"  [group x{row['members']:2d}] {note[:44]:44s} "
                  f"{row['leverage']:12,.2f}")

    rows.sort(key=lambda r: -r["leverage"])
    group_rows.sort(key=lambda r: -r["leverage"])
    return {
        "what": "M56(a): every recollection figure perturbed +/-20%, the "
                "world re-solved, ranked by what moved. Aims the data "
                "hunt. Re-run and RE-AIMED at M64.",
        "generated": time.strftime("%Y-%m-%d"),
        "world": str(WORLD.relative_to(ROOT)).replace("\\", "/"),
        "factors": list(FACTORS),
        "shocks": {label: str(p.relative_to(ROOT)).replace("\\", "/")
                   for label, p in SHOCKS.items()},
        "aim": AIM,
        "worlds": {
            k: {"bill": v["bill"], "carry": v["carry"],
                "saturated": v["saturated"], "unmet": v["unmet"],
                "determinate_prices": len(v["prices"])}
            for k, v in base.items()},
        "seconds": round(time.time() - started, 1),
        "leaves": rows,
        "groups": group_rows,
    }


def report(data, top):
    worlds = [k for k in data["worlds"] if k != "baseline"]
    print()
    print(f"THE HUNT LIST — top {top} by absolute bill move (of "
          f"{len(data['leaves'])} leaves)")
    print("-" * 96)
    head = f"  {'figure':<36} {'value':>10} {'worst':>11} {'baseline':>11}"
    for w in worlds:
        head += f" {w[:13]:>13}"
    print(head)
    for row in data["leaves"][:top]:
        mark = "  REJECTED" if row["unperturbable"] else \
            f"{row['leverage']:11,.2f}"
        line = (f"  {row['name'][:36]:<36} {row['value']:>10,.2f} "
                f"{mark:>11} {row.get('leverage_baseline', 0.0):11,.2f}")
        for w in worlds:
            line += f" {row.get(f'leverage_{w}', 0.0):13,.2f}"
        print(line)
    inert = [r for r in data["leaves"]
             if not r["unperturbable"] and r["leverage"] < 1e-6]
    print()
    print(f"  {len(inert)} leaves move the bill by less than 1e-6 at "
          f"±20% — recorded, not hunted.")
    bad = [r for r in data["leaves"] if r["unperturbable"]]
    if bad:
        print(f"  {len(bad)} leaves are UNPERTURBABLE (the loader refuses "
              f"the mutant): " + ", ".join(r["name"] for r in bad[:6]))
    if data["groups"]:
        print()
        print("GROUPS — one remembered decision copied many times")
        print("-" * 72)
        for row in data["groups"]:
            print(f"  x{row['members']:<3d} {row['note'][:44]:44s} "
                  f"{row['leverage']:12,.2f}")


# ===================================================================== #
#  The aim, measured
# ===================================================================== #

def survey():
    """THE AIM, re-derived: every shipped scenario ranked by the property
    the census actually needs from a shocked world.

    NOT "how big is this shock". The census exists to rank remembered
    figures, and 41 of the 77 recollection leaves are TRANCHE figures —
    stop-prices and shares — which cannot move anything at all unless a
    tranche sits at its bound. So the column that decides the aim is the
    count of BITING tranche bounds, and `iran_blockaded` is the standing
    proof that it is not the same thing as unmet tonnage: it strands
    10.55 Mt and bites nothing, because the demand it strands is
    untranched grain.

    This is what M64 picked the aim off. Re-run it before re-aiming
    again; the last aim went blind precisely because nobody did.
    """
    world = load(WORLD)
    paths = [None] + sorted((ROOT / "scenarios").glob("*.json"))
    rows = []
    for path in paths:
        if path is None:
            label, sol = "(baseline)", solve(world)
        else:
            label = path.stem
            sol = solve(apply(world, load_scenario(path)))
        bite = [d for d in sol.shortage_detail
                if abs(d.get("bound_dual") or 0.0) > EPS]
        tranched = [d for d in bite if d.get("tranche")]
        by_c = {}
        for s in sol.shortages:
            by_c[s["commodity"]] = by_c.get(s["commodity"], 0.0) + s["volume"]
        nodes_c = {}
        for d in tranched:
            nodes_c.setdefault(d["commodity"], set()).add(d["node"])
        rows.append({
            "scenario": label,
            "bill": sol.total_cost,
            "unmet": sum(s["volume"] for s in sol.shortages),
            "unmet_by_commodity": {k: round(v, 4)
                                   for k, v in sorted(by_c.items())},
            "biting_bounds": len(bite),
            "biting_tranche_bounds": len(tranched),
            "biting_nodes": {c: len(v) for c, v in sorted(nodes_c.items())},
            "saturated": sorted(u["chokepoint"] for u in sol.utilizations
                                if u["utilization"] >= SATURATED),
        })
    return rows


def print_survey(rows):
    print()
    print("THE AIM — what each shipped scenario exposes, measured today")
    print("-" * 96)
    print(f"  {'scenario':<24} {'bill':>12} {'unmet Mt':>10} {'bite':>5}  "
          f"{'tranched nodes biting':<28} saturated")
    for r in rows:
        nodes = ", ".join(f"{c} {n}" for c, n in r["biting_nodes"].items())
        print(f"  {r['scenario']:<24} {r['bill']:>12,.1f} "
              f"{r['unmet']:>10.4f} {r['biting_tranche_bounds']:>5d}  "
              f"{nodes or '-':<28} {', '.join(r['saturated']) or '-'}")
    print()
    print("  `bite` is the count of demand tranches sitting at their bound:")
    print("  the only regime in which a remembered stop-price can move the")
    print("  bill at all. A scenario with unmet tonnage but no bite (see")
    print("  iran_blockaded) strands UNTRANCHED demand and aims nothing.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--survey", action="store_true",
                    help="re-measure the aim and stop: what each shipped "
                         "scenario exposes, without running the census")
    args = ap.parse_args(argv)

    if args.survey:
        print_survey(survey())
        return 0

    data = census(verbose=not args.quiet)
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    report(data, args.top)
    print()
    print(f"wrote {OUT.relative_to(ROOT)} in {data['seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
