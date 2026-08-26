"""snapshot.py — freeze a solved world, then diff any two freezes.

Run:
    python tools/snapshot.py               freeze if there is no baseline yet,
                                           otherwise diff the current world against it
    python tools/snapshot.py freeze        write the baseline fixture
    python tools/snapshot.py diff          solve the CURRENT world, diff vs the fixture
    python tools/snapshot.py compare A B   diff two saved snapshot files

WHY THIS EXISTS (Phase 2, M6)
Phase 2 replaces the dataset's weakest numbers, and every milestone in it
ends with "document the diff". Written by hand four times that is slow, and
quietly wrong the first time somebody eyeballs 78 flows and misses one. So
the Phase 1 solution is frozen BEFORE any number changes, and each later
milestone's diff is COMPUTED against that fixture rather than remembered.

This is a CONSUMER of the engine, never a part of it. It imports load() and
solve() and adds no modelling of its own — the same side of the boundary as
mapview.py, and for the same reason.

WHY A TOLERANCE, AND WHY 1e-9
M3.5 made the solve canonical by solving twice: the second pass picks one
plan from among the equally cheap ones. Measured drift from that pass is
1e-12 to 1e-10 Mt. Reporting those as "changes" would bury real signal under
dozens of lines of noise, so anything below TOL is not a difference. Anything
at 1e-8 or above is the data genuinely moving.

WHY THE WORLD FILE IS HASHED
"Did the dataset change?" should be a fact, not something inferred from
whether the numbers moved. Each snapshot carries the sha256 of the world.json
it was taken from, so a diff can state plainly whether it is comparing two
solves of the SAME data (a solver-determinism check) or two different
datasets (a data change).

WHY THERE IS NO TIMESTAMP IN THE FILE
A timestamp would make every re-freeze a git change even when nothing moved,
and the commit date already records when a fixture was frozen — better
provenance, and it keeps the fixture deterministic.

INDETERMINATE PRICES ARE NOT DIFFED
At a node with no demand for a commodity the dual is pinned only to a range
and HiGHS returns an arbitrary point in it (see CLAUDE.md). Diffing those
would invent movement out of solver arbitrariness, which is exactly the class
of plausible-but-meaningless number this project keeps almost shipping. They
are counted and named as skipped, never silently dropped.
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:                 # so `python tools/snapshot.py` can import engine
    sys.path.insert(0, ROOT)

from engine import solver                                       # noqa: E402
from engine.world import load                                   # noqa: E402
from engine.__main__ import _provenance_census                  # noqa: E402
# ^ imported rather than re-implemented on purpose: the census must have ONE
#   definition, or `python -m engine sources` and this tool could disagree
#   about the very number Phase 2 exists to move. __main__.py is guarded by
#   `if __name__ == "__main__"`, so importing it runs no CLI.

DEFAULT_WORLD = os.path.join(ROOT, "data", "world.json")

# Snapshots live at repo root, NOT under data/ — deliberately.
# verify.py's SERVED_SOURCES globs `data/**/*.json` because the world dataset
# is read-only input the server loads at startup, so editing it really does
# make a running server stale. A snapshot is an OUTPUT that the app never
# reads, so filing it under data/ would mark the server stale every time a
# milestone froze one and cost a restart for nothing. Same reasoning M0 used
# to keep scenarios/ out of that list, and the same place in the tree.
SNAP_DIR = os.path.join(ROOT, "snapshots")

# TWO FIXTURES, DOING TWO DIFFERENT JOBS (the second added at M7).
#   phase1_baseline.json — frozen once, before Phase 2 touched a number, and
#       never rewritten. Diffing against it answers "what has this whole
#       phase done so far", which is the question DATA_NOTES documents.
#   current.json — re-frozen at the END of each milestone. Diffing against it
#       answers "has anything moved since the last milestone signed off",
#       which is the question a regression test should ask.
# M6 had only the first and used it for both jobs, so the regression test was
# guaranteed to fail the moment M7 legitimately changed the data.
DEFAULT_FIXTURE = os.path.join(SNAP_DIR, "phase1_baseline.json")
CURRENT_FIXTURE = os.path.join(SNAP_DIR, "current.json")

TOL = 1e-9


# ------------------------------------------------------------------ taking
def _tidy_path(path):
    """Repo-relative when the file is inside the repo, absolute when it is not.
    A bare relpath on an out-of-tree file produces ../../AppData/... which is
    unreadable in a report and hides which file was actually solved."""
    rel = os.path.relpath(path, ROOT)
    return path if rel.startswith("..") else rel.replace("\\", "/")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def take(world_path=DEFAULT_WORLD, label=""):
    """Solve the world at `world_path` and return the snapshot as plain data."""
    world = load(world_path)
    sol = solver.solve(world)

    prices = {}
    for p in sol.prices:
        prices["%s|%s" % (p["node"], p["commodity"])] = {
            "price": p["price"],
            "determinate": bool(p.get("determinate", False)),
        }

    return {
        "meta": {
            "label": label or "unlabelled",
            "world": _tidy_path(world_path),
            "world_sha256": _sha256(world_path),
            "status": sol.status,
            "tie_broken": sol.tie_broken,
            "nodes": len(world.nodes),
            "edges": len(world.edges),
            "chokepoints": len(world.chokepoints),
        },
        "total_cost": sol.total_cost,
        "flows": {"%s|%s" % (f["edge"], f["commodity"]): f["volume"]
                  for f in sol.flows},
        "prices": prices,
        "shortages": {"%s|%s" % (s["node"], s["commodity"]): s["volume"]
                      for s in sol.shortages},
        "production_used": {"%s|%s" % (p["node"], p["commodity"]): p["volume"]
                            for p in sol.production_used},
        "utilizations": {u["chokepoint"]: {"used": u["used"],
                                           "capacity": u["capacity"],
                                           "utilization": u["utilization"]}
                         for u in sol.utilizations},
        # M24: the period detail, ADDED beside the annual figures above,
        # which keep every meaning they had. Everything above is a YEAR;
        # everything here is a MONTH, and the two views must never be read
        # as the same number. A one-period world writes these anyway, and
        # they are simply the annual figures again — which is what made
        # M23's zero-diff proof work on a tool that had never heard of a
        # clock.
        "periods": getattr(sol, "periods", 1),
        "carrying_charge": getattr(sol, "carrying_charge", 0.0),
        "period_flows": {"%s|%s|%d" % (f["edge"], f["commodity"], f["month"]):
                         f["volume"] for f in getattr(sol, "period_flows", [])},
        "period_shortages": {"%s|%s|%d" % (s["node"], s["commodity"],
                                           s["month"]): s["volume"]
                             for s in getattr(sol, "period_shortages", [])},
        "stock_levels": {"%s|%s|%s|%d" % (r["node"], r["commodity"],
                                          r["store"], r["month"]):
                         r["closing"]
                         for r in getattr(sol, "stock_levels", [])},
        "census": _provenance_census(world.raw),
    }


def write(snap, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return path


def read(path):
    if not os.path.exists(path):
        raise SystemExit(
            "FAIL: no snapshot at %s\n"
            "      Freeze one first:  python tools/snapshot.py freeze" % path)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# ----------------------------------------------------------------- diffing
def _diff_map(a, b, tol=TOL):
    """Compare two {key: number} maps. A key missing on one side counts as
    zero — a lane that stops carrying anything is a change from X to 0, not
    a vanished row. Same convention scenarios use for a closed edge (capacity
    goes to 0, the row is not deleted)."""
    out = {"added": [], "removed": [], "changed": []}
    for k in sorted(set(a) | set(b)):
        va, vb = a.get(k), b.get(k)
        if va is None:
            if abs(vb) > tol:
                out["added"].append({"key": k, "to": vb, "delta": vb})
        elif vb is None:
            if abs(va) > tol:
                out["removed"].append({"key": k, "from": va, "delta": -va})
        elif abs(vb - va) > tol:
            out["changed"].append({"key": k, "from": va, "to": vb,
                                   "delta": vb - va})
    for v in out.values():
        v.sort(key=lambda r: -abs(r["delta"]))
    return out


def _count(d):
    return len(d["added"]) + len(d["removed"]) + len(d["changed"])


def compare(before, after, tol=TOL):
    """The structured difference between two snapshots. Data, not a report."""
    # Prices: only where BOTH sides are determinate. An indeterminate dual is
    # an arbitrary point in a range, so a "change" in one means nothing.
    det_before, det_after, skipped = {}, {}, []
    for k in sorted(set(before["prices"]) | set(after["prices"])):
        pa, pb = before["prices"].get(k), after["prices"].get(k)
        if pa and pb and pa["determinate"] and pb["determinate"]:
            det_before[k], det_after[k] = pa["price"], pb["price"]
        else:
            skipped.append(k)

    util_before = {k: v["utilization"] for k, v in before["utilizations"].items()}
    util_after = {k: v["utilization"] for k, v in after["utilizations"].items()}
    cap_before = {k: v["capacity"] for k, v in before["utilizations"].items()}
    cap_after = {k: v["capacity"] for k, v in after["utilizations"].items()}

    cost_delta = after["total_cost"] - before["total_cost"]
    return {
        "same_dataset": (before["meta"]["world_sha256"]
                         == after["meta"]["world_sha256"]),
        "total_cost": {"from": before["total_cost"], "to": after["total_cost"],
                       "delta": cost_delta,
                       "pct": (100.0 * cost_delta / before["total_cost"]
                               if before["total_cost"] else 0.0)},
        "flows": _diff_map(before["flows"], after["flows"], tol),
        "prices": _diff_map(det_before, det_after, tol),
        "prices_skipped": skipped,
        "shortages": _diff_map(before["shortages"], after["shortages"], tol),
        "production_used": _diff_map(before["production_used"],
                                     after["production_used"], tol),
        "capacities": _diff_map(cap_before, cap_after, tol),
        "utilizations": _diff_map(util_before, util_after, tol),
        # M24: a horizon that balances on the YEAR can still have moved
        # inside it — a tank drawn in March and refilled in July leaves
        # every annual figure above untouched. These are what catch that.
        "carrying_charge": {
            "from": before.get("carrying_charge", 0.0),
            "to": after.get("carrying_charge", 0.0),
            "delta": (after.get("carrying_charge", 0.0)
                      - before.get("carrying_charge", 0.0))},
        "period_flows": _diff_map(before.get("period_flows", {}),
                                  after.get("period_flows", {}), tol),
        "period_shortages": _diff_map(before.get("period_shortages", {}),
                                      after.get("period_shortages", {}), tol),
        "stock_levels": _diff_map(before.get("stock_levels", {}),
                                  after.get("stock_levels", {}), tol),
        # Census counts are integers; half a unit is the only sane tolerance.
        "census": _diff_map({k: float(v) for k, v in before["census"].items()},
                            {k: float(v) for k, v in after["census"].items()},
                            tol=0.5),
    }


def total_changes(d):
    """Differences in the SOLVED world. The census is deliberately excluded:
    relabelling a figure's provenance is the point of Phase 2 and is not a
    change in the answer."""
    return sum(_count(d[k]) for k in ("flows", "prices", "shortages",
                                      "production_used", "capacities",
                                      "utilizations", "period_flows",
                                      "period_shortages", "stock_levels"))


# ---------------------------------------------------------------- reporting
def _section(lines, title, d, unit="", limit=15):
    n = _count(d)
    if not n:
        lines.append("  %s: no change" % title)
        return
    lines.append("  %s: %d changed" % (title, n))
    rows = ([("opened", r) for r in d["added"]]
            + [("closed", r) for r in d["removed"]]
            + [("moved", r) for r in d["changed"]])
    rows.sort(key=lambda kr: -abs(kr[1]["delta"]))
    for kind, r in rows[:limit]:
        frm, to = r.get("from"), r.get("to")
        if frm is not None and to is not None:
            span = "{:,.4f} -> {:,.4f}".format(frm, to)
        elif frm is None:
            span = "0 -> {:,.4f}".format(to)
        else:
            span = "{:,.4f} -> 0".format(frm)
        lines.append("    {:>6}  {:<44} {}{} ({:+,.4f})".format(
            kind, r["key"], span, unit, r["delta"]))
    if len(rows) > limit:
        lines.append("    ... and %d more" % (len(rows) - limit))


def report(before, after, d):
    L = []
    L.append("BEFORE  %s  (%s, sha %s)" % (
        before["meta"]["label"], before["meta"]["world"],
        before["meta"]["world_sha256"][:12]))
    L.append("AFTER   %s  (%s, sha %s)" % (
        after["meta"]["label"], after["meta"]["world"],
        after["meta"]["world_sha256"][:12]))
    L.append("")
    if d["same_dataset"]:
        L.append("  dataset: IDENTICAL (same world.json bytes) — so any "
                 "difference below is the solver, not the data")
    else:
        L.append("  dataset: CHANGED")
    c = d["total_cost"]
    L.append("  total system cost: {:,.4f} -> {:,.4f} ({:+,.4f}, {:+.3f}%)".format(
        c["from"], c["to"], c["delta"], c["pct"]))
    L.append("")
    _section(L, "flows          ", d["flows"], " Mt")
    if d.get("period_flows") is not None:
        _section(L, "flows by month ", d["period_flows"], " Mt")
        _section(L, "unmet by month ", d["period_shortages"], " Mt")
        _section(L, "stock by month ", d["stock_levels"], " Mt")
        cc = d.get("carrying_charge") or {}
        if abs(cc.get("delta", 0.0)) > TOL:
            L.append("  carrying charge: {:,.4f} -> {:,.4f} ({:+,.4f})"
                     .format(cc["from"], cc["to"], cc["delta"]))
    _section(L, "prices (det.)  ", d["prices"], "/t")
    _section(L, "shortages      ", d["shortages"], " Mt")
    _section(L, "production used", d["production_used"], " Mt")
    _section(L, "capacities     ", d["capacities"], " Mt")
    _section(L, "utilizations   ", d["utilizations"])
    if d["prices_skipped"]:
        L.append("  prices not compared (indeterminate on one or both sides): %d"
                 % len(d["prices_skipped"]))
    L.append("")
    cens = d["census"]
    if _count(cens):
        L.append("  provenance census:")
        rows = cens["added"] + cens["removed"] + cens["changed"]
        rows.sort(key=lambda r: -abs(r["delta"]))
        for r in rows:
            L.append("    {:<34} {:>5} -> {:>5} ({:+d})".format(
                r["key"], int(r.get("from", 0.0)), int(r.get("to", 0.0)),
                int(r["delta"])))
    else:
        L.append("  provenance census: no change")
    L.append("")
    n = total_changes(d)
    L.append("  %d difference(s) above tolerance %g." % (n, TOL) if n
             else "  ZERO differences above tolerance %g." % TOL)
    return "\n".join(L)


# --------------------------------------------------------------------- CLI
def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python tools/snapshot.py",
        description="Freeze a solved world, and diff two freezes. "
                    "With no arguments: freeze if no fixture exists, else diff.")
    p.add_argument("--world", default=DEFAULT_WORLD, help="path to world.json")
    p.add_argument("--fixture", default=DEFAULT_FIXTURE,
                   help="the stored snapshot to freeze into / compare against")
    p.add_argument("--exit-code", action="store_true",
                   help="exit 1 if there are any differences (for scripts)")
    sub = p.add_subparsers(dest="cmd")

    f = sub.add_parser("freeze", help="write the fixture from the current world")
    f.add_argument("--label", default="", help="a name for this snapshot")
    f.add_argument("--force", action="store_true",
                   help="overwrite an existing fixture")

    sub.add_parser("diff", help="solve the current world and diff vs the fixture")

    c = sub.add_parser("compare", help="diff two saved snapshot files")
    c.add_argument("a")
    c.add_argument("b")

    args = p.parse_args(argv)

    if args.cmd == "compare":
        before, after = read(args.a), read(args.b)
        d = compare(before, after)
        print(report(before, after, d))
        return 1 if (args.exit_code and total_changes(d)) else 0

    if args.cmd == "freeze":
        if os.path.exists(args.fixture) and not args.force:
            raise SystemExit(
                "FAIL: %s already exists.\n"
                "      A fixture is the frozen reference every later milestone\n"
                "      diffs against, so overwriting it silently would destroy\n"
                "      the very baseline it exists to preserve. Pass --force if\n"
                "      you really mean to replace it." % args.fixture)
        snap = take(args.world, args.label)
        write(snap, args.fixture)
        print("froze %s -> %s" % (snap["meta"]["label"],
                                  _tidy_path(args.fixture)))
        print("  world %s (sha %s)" % (snap["meta"]["world"],
                                       snap["meta"]["world_sha256"][:12]))
        print("  total cost {:,.4f}, {} flows, {} prices, {} quantities".format(
            snap["total_cost"], len(snap["flows"]), len(snap["prices"]),
            sum(snap["census"].values())))
        return 0

    # bare invocation, and explicit `diff`
    if not os.path.exists(args.fixture):
        if args.cmd is None:
            print("no fixture at %s yet — freezing the current world as the "
                  "baseline.\n" % _tidy_path(args.fixture))
            # Global options must precede the subcommand for argparse.
            return main(["--world", args.world, "--fixture", args.fixture,
                         "freeze", "--label", "phase1-baseline"])
        read(args.fixture)          # raises, with the freeze instruction

    before = read(args.fixture)
    after = take(args.world, "current")
    d = compare(before, after)
    print(report(before, after, d))
    return 1 if (args.exit_code and total_changes(d)) else 0


if __name__ == "__main__":
    sys.exit(main())
