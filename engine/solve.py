"""engine/solve.py — print the baseline world.

    python -m engine.solve
    python -m engine.solve --commodity crude_oil
    python -m engine.solve --json          (the whole Solution as data)

The report is the M2 checkpoint: top flows, chokepoint utilisations, and
prices, with a plain-English note wherever a dual is shown.
"""
import argparse
import json
import sys
import time
from pathlib import Path

from engine import solver
from engine.world import WorldIntegrityError, load

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORLD = ROOT / "data" / "world.json"

# Shown wherever a dual appears, because a number nobody can interpret is
# not a result. Kickoff §2: the interface explains what a dual is in one
# sentence wherever one is shown.
DUAL_EXPLAINER = (
    "A price here is a DUAL VALUE: what one more tonne delivered to that "
    "region would cost the whole system. It is not assumed — it falls out "
    "of the same solve that produced the flows."
)
RENT_EXPLAINER = (
    "A congestion rent is the dual on a chokepoint's capacity: what the "
    "world would save if that chokepoint could pass one more tonne. Zero "
    "means it is not the binding constraint — nobody is queuing."
)
# M15. The two halves of what a tonne pays to cross a contested strait are
# different KINDS of number, and the panel has to say so or they read as one
# figure split in two. The rent is an output — the solver's dual, discovered
# by solving. The premium is an input — a curated figure with provenance,
# handed to the solver before it starts. Confusing them would undo the
# project's central claim that a price on screen is traceable to what
# produced it.
PREMIUM_EXPLAINER = (
    "A war-risk premium is DATA, not a dual: the insurance a hull pays to "
    "cross a contested strait, derived from sourced components (rate x hull "
    "value / cargo per transit) and scaled by the scenario's severity. The "
    "rent above is what SCARCITY costs and the solver discovers it; this is "
    "what FEAR costs and the solver is told it."
)
# M21. Where demand carries a value structure, the number at a node that
# goes short stops being a flat penalty and becomes a statement about WHO
# went without. One sentence, shared by the CLI and the console so the two
# cannot drift — the same reason the other explainers live here.
# M23. A horizon with more than one period carries an assumption that is
# easy to miss and changes how every number on it should be read, so it
# travels with them — printed by the CLI, served in both view models, so
# the browser and the terminal cannot drift.
FORESIGHT_EXPLAINER = (
    "This world is solved as ONE programme over its whole horizon, with "
    "PERFECT FORESIGHT inside it: everyone in the model knows the whole "
    "year — including any trouble ahead — from month 1, and plans "
    "optimally, pre-building stocks in the clear months before a foreseen "
    "shock. Reality does not work that way — nobody knew in March 2022 "
    "how long the war would run. THE SURPRISE MODE (M35) prices that "
    "difference: the world plans against the seasonal year it believes "
    "in and learns a scenario's truth only at its announcement month, "
    "re-planning from the stocks it actually has. Full warning is "
    "exactly this perfect-foresight solve; either way, opening stocks "
    "are data. THE HEDGE MODE (M39) prices fear itself: one shared "
    "present planned against contemplated futures at stated "
    "probabilities — precautionary stock appears when a feared future "
    "is likely enough to pay the rent on the tank, and every figure "
    "it reports is an EXPECTED value over those futures. THE ROLLING "
    "MODE (M47) prices a fear that RENEWS: every month the world "
    "dreads the same event beginning next month, plans against that, "
    "executes one month and rolls forward, where it dreads it again. "
    "That is the difference between insuring once and staying insured "
    "— a one-shot hedge spends its fear at the branch month and dumps "
    "what it held, while a rolling one keeps holding, because next "
    "month is still coming. Its figures are the REALIZED path: what "
    "the world actually did and paid, month by month. Inside any one "
    "roll the quiet future is still believed to be quiet forever; the "
    "renewal comes from the roll, not from the LP. THE DURATION MODE "
    "(M66) prices being wrong about how long a shock LASTS: the world "
    "knows it is coming, believes it ends in a stated month, plans for "
    "that, and learns the truth the first month reality contradicts the "
    "belief — caught out with the shock still running, or prepared for "
    "months that never came. Compare such a figure only with the same "
    "shock solved WITHOUT the belief: its same-true-window twin."
)
# M23. A store is DATA with provenance, and the rule about when it may be
# drawn is a statement about the LP rather than about the tank — so the
# panel has to say which is which, exactly as the rent/premium pair does.
STORE_EXPLAINER = (
    "A store's opening level is a FLOOR in every month, not just at the "
    "horizon's end. This model has no risk and no surprise, so it cannot "
    "explain why anyone holds stock — the reason lives outside it, and "
    "drawing on that stock takes an explicit decision. A scenario's "
    "`authorize_drawdown` is that decision, and it is the only thing that "
    "lowers the floor. A store curated to open EMPTY has a floor of zero "
    "and is freely usable, which is how the dataset says 'spare capacity' "
    "rather than 'somebody's reserve'. A store may also carry a sourced "
    "NATIONAL RESERVE OBLIGATION (M52) — a statutory days-of-cover "
    "mandate that raises its floor in every month, composing with the "
    "curated floor by max. Where the mandate is the binding term, its "
    "shadow price is the marginal cost per tonne of the last unit of "
    "mandated cover, read off the solver's own dual (attributed to the "
    "GOVERNING bound, never the raw column dual — the M51 rule); an "
    "authorize_drawdown suspends a mandate exactly as it lowers a "
    "curated floor, which is what a real release is."
)
TRANCHE_EXPLAINER = (
    "A tranche value is DATA, not a dual: what an unserved tonne costs "
    "that slice of a region's demand — its buyers' willingness to pay, "
    "curated with provenance. The solver drops the cheapest-to-lose "
    "buyers first, so a node that goes short prices at the value of its "
    "marginal unserved buyer, not at a flat penalty."
)

# M93. Farmers' costs are not in the model, so a grain price is a distance
# from the farm price, and a small negative one is a real answer.
RANGE_EXPLAINER = (
    "Two figures mean the price is a range: one tonne fewer would save the "
    "first, one tonne more would cost the second. It happens where some "
    "months were settled before the news came, so there is no slack left to "
    "make the two agree."
)

GRAIN_PRICE_LABEL = "above or below the farm price"
GRAIN_PRICE_EXPLAINER = (
    "Grain prices are measured from the farm price: the model charges "
    "nothing for growing the crop, so 0 means a tonne costs exactly what "
    "the farmer was paid. A small minus early in the year is real. There "
    "is grain to spare then, and whoever holds it still owes storage rent."
)


def _bar(fraction, width=28):
    filled = max(0, min(width, round(fraction * width)))
    return "#" * filled + "." * (width - filled)


def month_block(world, sol, indent="  "):
    """The compact per-month block (M23). Printed only where there is more
    than one month, so a single-period world's report is unchanged."""
    T = getattr(sol, "periods", 1)
    if T < 2:
        return
    moved = {}
    for f in sol.period_flows:
        moved[f["month"]] = moved.get(f["month"], 0.0) + f["volume"]
    short = {}
    for s in sol.period_shortages:
        short[s["month"]] = short.get(s["month"], 0.0) + s["volume"]
    stock = {}
    for s in sol.stock_levels:
        stock[s["month"]] = stock.get(s["month"], 0.0) + s["closing"]
    drawn = {}
    for s in sol.stock_levels:
        drawn[s["month"]] = drawn.get(s["month"], 0.0) + s["draw"]

    print()
    print(f"{indent}THE HORIZON — {T} periods, solved as ONE programme")
    head = (f"{indent}  month   moved Mt    unmet Mt   stock Mt    drawn Mt"
            if stock else
            f"{indent}  month   moved Mt    unmet Mt")
    print(head)
    for m in range(1, T + 1):
        row = (f"{indent}  {m:>5}  {moved.get(m, 0.0):>9,.1f}  "
               f"{short.get(m, 0.0):>10,.1f}")
        if stock:
            row += (f"  {stock.get(m, 0.0):>9,.1f}  "
                    f"{drawn.get(m, 0.0):>10,.1f}")
        print(row)
    print()
    print(f"{indent}  {FORESIGHT_EXPLAINER}")
    if stock:
        print()
        print(f"{indent}  {STORE_EXPLAINER}")


def report(world, sol, commodity=None, top=12):
    commodities = [commodity] if commodity else sorted(world.commodities)
    print(f"CHOKEPOINT — baseline world, {world.raw.get('baseline_year')}")
    print(f"  {len(world.nodes)} regions, {len(world.edges)} lanes, "
          f"{len(world.chokepoints)} chokepoints, unit {world.raw.get('unit')}")
    if getattr(world, "periods", 1) > 1:
        print(f"  horizon: {world.periods} periods (the dataset stays "
              "ANNUAL; the solver divides by the period count)")
    print(f"  total system cost: {sol.total_cost:,.1f}")
    print(f"  solver: {sol.status}")
    month_block(world, sol)

    # ---- shortages first: who simply cannot be supplied ---------------
    print()
    if sol.shortages:
        total = sum(s["volume"] for s in sol.shortages)
        print(f"UNMET DEMAND — {total:,.1f} Mt/yr goes short")
        for s in sorted(sol.shortages, key=lambda s: -s["volume"]):
            print(f"  {s['volume']:>9,.1f} Mt  {s['node']:<20} {s['commodity']}")
            # M17: where the demand carries a value structure, name which
            # tranche of buyers went unserved rather than only the total.
            detail = sol.shortage_detail_at(s["node"], s["commodity"])
            if len(detail) > 1:
                for t in detail:
                    state = (f"unmet {t['unmet']:,.1f} of {t['demand']:,.1f}"
                             if t["unmet"] > 1e-9
                             else f"served in full ({t['demand']:,.1f} Mt)")
                    print(f"      {'':<5}  {t['tranche']:<18} {state}  "
                          f"(worth {t['value']:,.0f}/t)")
    else:
        print("UNMET DEMAND — none. Every region's demand is met in full.")

    # ---- chokepoints ---------------------------------------------------
    print()
    print("CHOKEPOINTS — how full, and what the squeeze is worth")
    for u in sorted(sol.utilizations, key=lambda u: -u["utilization"]):
        print(f"  {u['name']:<30} {_bar(u['utilization'])} "
              f"{u['utilization']:>6.1%}   "
              f"{u['used']:>8,.0f} / {u['capacity']:,.0f} Mt/yr")
        if u["congestion_rent"] > 0:
            print(f"  {'':<30} congestion rent {u['congestion_rent']:.2f} "
                  f"per tonne — this one is binding")
    print()
    print(f"  {RENT_EXPLAINER}")

    # ---- flows ----------------------------------------------------------
    for c in commodities:
        flows = sorted([f for f in sol.flows if f["commodity"] == c],
                       key=lambda f: -f["volume"])
        moved = sum(f["volume"] for f in flows)
        print()
        print(f"{c.upper()} — {moved:,.0f} Mt/yr moving on "
              f"{len(flows)} lanes")
        for f in flows[:top]:
            cps = ", ".join(f["chokepoints"]) or "no chokepoint"
            print(f"  {f['volume']:>8,.1f} Mt  {f['from']:<16} -> "
                  f"{f['to']:<16} via {cps}")
        if len(flows) > top:
            print(f"  ... and {len(flows) - top} smaller lanes")

    # ---- prices ---------------------------------------------------------
    for c in commodities:
        # Only determinate prices. At a node with no demand for a commodity
        # the dual is pinned to a range rather than a value, so the solver
        # returns an arbitrary point in it — a number that would read as a
        # price and mean nothing.
        prices = sorted([p for p in sol.prices
                         if p["commodity"] == c and p["determinate"]],
                        key=lambda p: -p["price"])
        priced = [p for p in prices if abs(p["price"]) > 1e-9]
        skipped = sum(1 for p in sol.prices
                      if p["commodity"] == c and not p["determinate"])
        print()
        print(f"{c.upper()} PRICES — "
              + (GRAIN_PRICE_LABEL + ", per tonne" if c == "grain"
                 else "marginal delivered cost per tonne"))
        if c == "grain":
            print(f"  {GRAIN_PRICE_EXPLAINER}")
        if skipped:
            print(f"  ({skipped} region(s) omitted: they consume no {c}, so "
                  "'one more tonne here' has no determinate answer)")
        print("  most expensive:")
        for p in priced[:6]:
            short = sol.shortage_at(p["node"], c)
            flag = "  <- going short" if short > 1e-9 else ""
            print(f"    {p['price']:>8.2f}  {p['node']}{flag}")
        print("  cheapest (at or near a wellhead):")
        for p in priced[-4:]:
            print(f"    {p['price']:>8.2f}  {p['node']}")
    print()
    print(f"  {DUAL_EXPLAINER}")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python -m engine.solve",
        description="Solve and print the baseline world.")
    p.add_argument("--world", default=str(DEFAULT_WORLD))
    p.add_argument("--commodity", default=None,
                   help="report only this commodity")
    p.add_argument("--top", type=int, default=12,
                   help="how many lanes to list per commodity")
    p.add_argument("--json", action="store_true",
                   help="dump the whole Solution as JSON instead")
    args = p.parse_args(argv)

    try:
        world = load(args.world)
    except WorldIntegrityError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2

    t0 = time.perf_counter()
    try:
        sol = solver.solve(world)
    except solver.SolverError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2
    elapsed = time.perf_counter() - t0

    if args.json:
        json.dump({
            "total_cost": sol.total_cost,
            "flows": sol.flows,
            "shortages": sol.shortages,
            "shortage_detail": sol.shortage_detail,
            "prices": sol.prices,
            "duals": sol.duals,
            "utilizations": sol.utilizations,
            "production_used": sol.production_used,
        }, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    if args.commodity and args.commodity not in world.commodities:
        print(f"unknown commodity {args.commodity!r}; this world has "
              f"{', '.join(world.commodities)}", file=sys.stderr)
        return 2

    report(world, sol, commodity=args.commodity, top=args.top)

    # The checkpoint bar: a solve has to be instant, or nobody will explore.
    print()
    print(f"solved in {elapsed * 1000:.0f} ms")
    worst = max(abs(r["residual"])
                for r in solver.conservation_residuals(world, sol))
    print(f"worst flow-conservation residual: {worst:.2e} "
          f"(anything above 1e-6 would mean volume is being created or "
          f"destroyed)")
    for w in world.warnings:
        print(f"! {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
