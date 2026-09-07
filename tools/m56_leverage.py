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

**Every leaf is measured in TWO WORLDS, and the second one is not
optional.** A demand stop-price cannot move an undisturbed world: no
tranche sits at its bound when nobody is short, so the whole Phase 4
sourcing effort would rank at exactly zero and the census would aim the
hunt away from the numbers a shock makes load-bearing. So each leaf is
perturbed in the BASELINE and in the frozen 2026 Hormuz scenario — the
project's headline instrument, and one that produces real shortage —
and ranked on the larger of the two moves, with both reported. A figure
that is inert in both is inert in the sense this project cares about.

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
# The shocked world every leaf is ALSO measured in: the frozen 2026
# backtest, chosen because it is this project's headline instrument and
# because it goes short, which is the only regime where a demand
# stop-price can move anything at all.
SHOCK = ROOT / "scenarios" / "hormuz_2026_timed.json"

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


def measure(raw, scenario=None):
    """Solve a mutated dataset, undisturbed and shocked. Or a rejection.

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
        if scenario is not None:
            out["shocked"] = _read(solve(apply(world, scenario)))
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
    """Both worlds, side by side. `moved` is the larger bill move of the
    two — the number the ranking uses — so a figure that only bites
    under a shock cannot be ranked inert."""
    if "rejected" in case:
        return {"rejected": case["rejected"]}
    out = {"baseline": _compare_one(base["baseline"], case["baseline"])}
    if "shocked" in case and "shocked" in base:
        out["shocked"] = _compare_one(base["shocked"], case["shocked"])
    out["moved"] = max(abs(v["bill_delta"]) for v in out.values()
                       if isinstance(v, dict))
    return out


# ===================================================================== #
#  The census
# ===================================================================== #

def census(verbose=True):
    raw = json.loads(WORLD.read_text(encoding="utf-8"))
    leaves = recollection_leaves(raw)
    scenario = load_scenario(SHOCK)
    if verbose:
        print(f"M56(a) leverage census — {len(leaves)} recollection leaves, "
              f"each in two worlds (baseline + {SHOCK.stem})")
        print("=" * 72)

    base = measure(copy.deepcopy(raw), scenario)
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
                                                 measure(mutant, scenario))
        row["unperturbable"] = any("rejected" in c
                                   for c in row["cases"].values())
        row["leverage"] = 0.0 if row["unperturbable"] else max(
            c["moved"] for c in row["cases"].values())
        row["leverage_baseline"] = 0.0 if row["unperturbable"] else max(
            abs(c["baseline"]["bill_delta"]) for c in row["cases"].values())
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
                                                 measure(mutant, scenario))
        row["unperturbable"] = any("rejected" in c
                                   for c in row["cases"].values())
        row["leverage"] = 0.0 if row["unperturbable"] else max(
            c["moved"] for c in row["cases"].values())
        row["leverage_baseline"] = 0.0 if row["unperturbable"] else max(
            abs(c["baseline"]["bill_delta"]) for c in row["cases"].values())
        group_rows.append(row)
        if verbose:
            print(f"  [group x{row['members']:2d}] {note[:44]:44s} "
                  f"{row['leverage']:12,.2f}")

    rows.sort(key=lambda r: -r["leverage"])
    group_rows.sort(key=lambda r: -r["leverage"])
    return {
        "what": "M56(a): every recollection figure perturbed +/-20%, the "
                "world re-solved, ranked by what moved. Aims the M56 hunt "
                "and is re-run at M58 on the hardened world.",
        "generated": time.strftime("%Y-%m-%d"),
        "world": str(WORLD.relative_to(ROOT)).replace("\\", "/"),
        "factors": list(FACTORS),
        "shock": str(SHOCK.relative_to(ROOT)).replace("\\", "/"),
        "baseline": {
            k: {"bill": v["bill"], "carry": v["carry"],
                "saturated": v["saturated"], "unmet": v["unmet"],
                "determinate_prices": len(v["prices"])}
            for k, v in base.items()},
        "seconds": round(time.time() - started, 1),
        "leaves": rows,
        "groups": group_rows,
    }


def report(data, top):
    print()
    print(f"THE HUNT LIST — top {top} by absolute bill move (of "
          f"{len(data['leaves'])} leaves)")
    print("-" * 72)
    print(f"  {'figure':<42} {'value':>10} {'worst':>11} {'baseline':>11}")
    for row in data["leaves"][:top]:
        mark = "  REJECTED" if row["unperturbable"] else \
            f"{row['leverage']:11,.2f}"
        print(f"  {row['name'][:42]:<42} {row['value']:>10,.2f} {mark:>11} "
              f"{row.get('leverage_baseline', 0.0):11,.2f}")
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    data = census(verbose=not args.quiet)
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    report(data, args.top)
    print()
    print(f"wrote {OUT.relative_to(ROOT)} in {data['seconds']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
