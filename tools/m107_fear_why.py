"""M107: why the implied fear fell when freight got dearer.

Phase 24, question (A). The implied fear went from 0.0994 to 0.0745 at M105,
where the committed prediction was a rise. This tool takes the fall apart,
one change at a time, and reads the two sides of the threshold from the
solver's own duals. Predictions were committed first
(data/m107_staging/expectations.md, 68e41e4).

NOTHING HERE TOUCHES THE DATASET OR THE ENGINE. The old and new datasets
differ only in what a lane charges each cargo (`World.lane_costs`) and in
the canal tolls (`World.canal_tolls`); `check_only_freight_moved` proves
that on every run. So each rung is today's world with those two fields
replaced, in memory.

THE TWO SIDES. For a tank that could hold one more tonne over the end of
February (the seam):

    N = dual(February) + one month's rent - dual(March, nothing happens)
    D = dual(March, the event)           - dual(March, nothing happens)

and the tank is worth filling when the fear is at least N / D. That is the
optimality condition on the store's own column, so every term is the
solver's IN-row dual. The branch duals are conditional (the engine divides
the probability back out).

THE KNIFE-EDGE RULE (M85). Nothing is read AT the implied fear. Duals are
read at 0.9 times it (before the jump) and stock at 0.9, 1.1 and 1.3 times.

    python tools/m107_fear_why.py            all three parts (about 25 min)
    python tools/m107_fear_why.py --jump     only the jump, read both sides
    python tools/m107_fear_why.py --stairs   only the fine staircase

WHAT IT FOUND (the record is snapshots/fear_why.json). All of the fall is
gas freight: the gas rate alone takes the fear from 0.0994 to 0.0662 and
the gas toll gives 0.008 back; oil, grain and their tolls move nothing.
The fear needed for a stored tonne is

    what the tonne costs if nothing happens / what the event gains over that

read as differences of whole bills across the jump, and that reproduces
every rung's fear to 2e-5. The bottom line FELL (284 to 256 a tonne), which
alone raises the fear, as M105 predicted. The top line fell further (28.3
to 19.1): the tonnes that reach the target are made in JANUARY, cost two
months' rent, and save freight elsewhere while they wait; that saving grew
from 6.2 to 15.4 a tonne. WHY a January tonne saves freight is NOT
confirmed here (the committed test of it, prediction 9, was void). M107.5
(tools/m107_5_flat.py) then ruled the seasonal explanation OUT: with gas
demand flat in every month the saving and the fall are both still there.

THE FIRST READING WAS AN IDENTITY, and the record keeps it as a warning.
N / D from the duals at a tank with room equals the fear the hedge was
solved at, on every rung: February's price is bid up by the fear itself.
Read a threshold from BILL DIFFERENCES across the jump, never from duals
on one side of it.
"""
import dataclasses
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock                                   # noqa: E402
from engine.solver import solve                            # noqa: E402
from engine.world import load                              # noqa: E402
from tools.m40_fear import (BRANCH_MONTH, GRID, TARGET,    # noqa: E402
                            extract_implied_p, hedge, world_seam)

OUT = ROOT / "snapshots" / "fear_why.json"
OLD_REV = "cfa4f96^"                    # the commit before M105's dataset
PRE = ROOT / "snapshots" / "pre_m105" / "fear_scorecard.json"
NOW = ROOT / "snapshots" / "fear_scorecard.json"
OIL, GAS, GRAIN = "crude_oil", "lng", "grain"
SUMED = "saudi_red_sea__europe_med__pipe"
SEAM = BRANCH_MONTH - 1                 # end of February
SINGLES = ("gas_rate", "grain_rate", "oil_rate", "tolls_both_ways",
           "gas_toll")
PATH = ("gas_rate", "gas_toll", "grain_rate", "oil_rate", "tolls_both_ways")
HONESTY = ("The implied fear is model- and event-conditional: an implied "
           "volatility, NOT a hazard rate. It is the fear at which this "
           "model, contemplating this one event, holds the observed stock.")


# --------------------------------------------------------------------- #
#  The worlds
# --------------------------------------------------------------------- #
def old_dataset():
    out = subprocess.run(
        ["git", "show", f"{OLD_REV}:data/world.json"], cwd=ROOT,
        capture_output=True, check=True)
    return json.loads(out.stdout.decode("utf-8"))


def _strip(x):
    """Drop prose (notes) and fields M105 added, so what is left is the
    figures the solver reads."""
    if isinstance(x, dict):
        return {k: _strip(v) for k, v in x.items()
                if k not in ("note", "cost_by_cargo", "sources", "title",
                             "used_for", "retrieved", "published", "url")}
    if isinstance(x, list):
        return [_strip(v) for v in x]
    return x


def check_only_freight_moved(old, new):
    """Every figure outside `freight`, `canal_tolls` and the lanes' own
    per-cargo costs must be identical, or a rung is not what it says.

    ONE lane's single cost moved as well, and is allowed by name: SUMED is
    priced as the canal lane beside it, so the canal's crude toll sits
    INSIDE its cost and rose with it. `rung_world` prices it per rung."""
    rise = (new["canal_tolls"]["suez"][OIL]["value"]
            - old["canal_tolls"]["suez"][OIL]["value"])
    by_id = {e["id"]: e for e in old["edges"]}
    got = by_id[SUMED]["cost"]["value"] + rise
    now = next(e for e in new["edges"] if e["id"] == SUMED)["cost"]["value"]
    if abs(got - now) > 1e-3:
        raise SystemExit(
            f"M107: SUMED's cost moved by {now - got + rise:.4f}, not by "
            f"the canal toll's rise of {rise:.4f}. Stop and read it.")
    for key in new:
        if key in ("freight", "canal_tolls", "sources", "baseline_note"):
            continue
        a, b = _strip(old.get(key)), _strip(new[key])
        if key == "edges":
            a = [e for e in a if e["id"] != SUMED]
            b = [e for e in b if e["id"] != SUMED]
        if a != b:
            raise SystemExit(
                f"M107: the old and new datasets differ in {key!r}, which "
                "is not freight or a toll. The ladder would be measuring "
                "something else as well. Stop and read the difference.")


def tolls_of(dataset):
    return {cp: {c: v["value"] for c, v in by.items()}
            for cp, by in dataset["canal_tolls"].items() if cp != "note"}


def rung_world(world, old_tolls, changes, sumed_old):
    """Today's world with only `changes` applied on top of the OLD one."""
    sumed = next(e for e in world.edges if e.id == SUMED)
    toll_rise = world.canal_tolls["suez"][OIL] - old_tolls["suez"][OIL]
    rate_rise = world.lane_costs[SUMED][OIL] - sumed.cost
    costs = {}
    for cargo, name in ((GAS, "gas_rate"), (GRAIN, "grain_rate"),
                        (OIL, "oil_rate")):
        if name in changes:
            for eid, by in world.lane_costs.items():
                if cargo in by:
                    costs.setdefault(eid, {})[cargo] = by[cargo]
    # SUMED carries the canal toll inside its own cost: price it by rung
    costs[SUMED] = {OIL: sumed_old
                    + (rate_rise if "oil_rate" in changes else 0.0)
                    + (toll_rise if "tolls_both_ways" in changes else 0.0)}
    tolls = {cp: dict(by) for cp, by in old_tolls.items()}
    for cp, by in world.canal_tolls.items():
        if "tolls_both_ways" in changes:
            tolls[cp][OIL], tolls[cp][GRAIN] = by[OIL], by[GRAIN]
        if "gas_toll" in changes:
            tolls[cp][GAS] = by[GAS]
    return dataclasses.replace(world, lane_costs=costs, canal_tolls=tolls)


# --------------------------------------------------------------------- #
#  Reading one rung
# --------------------------------------------------------------------- #
def _dual(sol, node, month):
    for r in sol.period_prices:
        if (r["node"] == node and r["commodity"] == GAS
                and r["month"] == month):
            return r["dual"]
    raise KeyError((node, month))


def two_sides(world, scn, p):
    """N and D at every gas tank, from a hedge solved at fear p."""
    h = hedge(world, scn, p)
    quiet, event = list(h.branch_detail.values())
    level = {(r["node"], r["store"]): r["closing"] for r in h.stock_levels
             if r["commodity"] == GAS and r["month"] == SEAM}
    rows = []
    for n in world.nodes:
        for st in n.stores_of(GAS):
            rent = st.carry_cost / world.periods
            feb = _dual(h, n.id, SEAM)
            # a branch's own months are numbered from 1 at the branch month
            mq = _dual(quiet, n.id, 1)
            me = _dual(event, n.id, 1)
            N, D = feb + rent - mq, me - mq
            held = level.get((n.id, st.label), 0.0)
            rows.append({
                "node": n.id, "boundary": st.boundary,
                "held": held, "room": st.capacity - held,
                "feb": feb, "rent": rent, "march_quiet": mq,
                "march_event": me, "N": N, "D": D,
                "threshold": N / D if D > 1e-9 else None})
    unmet = {}
    for r in event.shortages:
        unmet[r["commodity"]] = unmet.get(r["commodity"], 0.0) + r["volume"]
    return {"fear": p, "tanks": rows, "event_unmet": unmet,
            "seam": world_seam(h)[0]}


def next_to_fill(sides):
    """The ordinary tank with room whose threshold is lowest: the one the
    formula says fills next. Cycle stores and obligated ones are left out
    (their column carries a year-end bound as well)."""
    best = None
    for t in sides["tanks"]:
        if (t["boundary"] == "floor" and t["room"] > 1e-6
                and t["threshold"] is not None and t["threshold"] > 0):
            if best is None or t["threshold"] < best["threshold"]:
                best = t
    return best


def measure(name, world, scn):
    t0 = time.time()
    fearless = solve(world)
    zero = world_seam(fearless)[0]
    curve, lo, hi = extract_implied_p(world, scn, TARGET, GRID)
    if lo is None:
        raise SystemExit(f"M107: rung {name!r}: the grid does not bracket "
                         f"the target {TARGET}. Curve: {curve}")
    mid = (lo + hi) / 2
    stock = {str(k): two_sides(world, scn, k * mid)["seam"]
             for k in (1.1, 1.3)}
    before = two_sides(world, scn, 0.9 * mid)
    stock["0.9"] = before["seam"]
    nxt = next_to_fill(before)
    rec = {"bill": fearless.total_cost, "zero_fear_gas_mt": zero,
           "implied_fear": [lo, hi], "implied_fear_mid": mid,
           "gas_stock_at_multiples_of_fear": stock,
           "curve": [[p, w] for p, w, *_ in curve],
           "before_the_jump": before, "next_to_fill": nxt,
           "seconds": round(time.time() - t0, 1)}
    print(f"{name:34s} fear {mid:.5f}  zero-fear {zero:.4f}  "
          f"next {nxt['node'] if nxt else None} "
          f"N {nxt['N']:.3f} D {nxt['D']:.3f} N/D {nxt['threshold']:.5f}  "
          f"{rec['seconds']}s", flush=True)
    return rec


# --------------------------------------------------------------------- #
#  The toy (worked by hand in the expectations file)
# --------------------------------------------------------------------- #
def toy_stock(case, f, p, r=2.0, V=100.0):
    """Two months, one buyer, one tank. Returns the stock carried."""
    near = 1.0
    if case == "S":
        d1, d2, cap_a, far, far_q, far_e = 10, 10, 1e3, 1.0, 0.0, 0.0
    elif case == "R":
        d1, d2, cap_a, far, far_q, far_e = 10, 10, 1e3, 4.0, 1e3, 1e3
    else:                                   # "G"
        d1, d2, cap_a, far, far_q, far_e = 10, 14, 12, 1.5, 1e3, 5.0
    # columns: A1 F1 short1 S | A2q F2q short2q | A2e F2e short2e
    c = np.array([f * near, f * far, V, r,
                  (1 - p) * f * near, (1 - p) * f * far, (1 - p) * V,
                  p * f * near, p * f * far, p * V])
    A = np.array([[1, 1, 1, -1, 0, 0, 0, 0, 0, 0],
                  [0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
                  [0, 0, 0, 1, 0, 0, 0, 1, 1, 1]], dtype=float)
    bounds = [(0, cap_a), (0, far_q), (0, d1), (0, None),
              (0, cap_a), (0, far_q), (0, d2),
              (0, 0.0), (0, far_e), (0, d2)]
    res = linprog(c, A_eq=A, b_eq=[d1, d2, d2], bounds=bounds,
                  method="highs")
    if res.status != 0:
        raise SystemExit(f"M107 toy {case}: {res.message}")
    return float(res.x[3])


def toy_threshold(case, f, above=1e-6):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if toy_stock(case, f, mid) > above:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def toy():
    hand = {("S", 1): 2 / 99, ("S", 3): 2 / 97,
            ("R", 1): 2 / 3, ("R", 3): 2 / 9,
            ("G", 1): 1.5 / 98.5, ("G", 3): 0.5 / 95.5,
            # CORRECTED AFTER THE FIRST RUN. The committed file says
            # r / (V - 1.5f): it valued the third stored tonne against
            # supplier G in a quiet month 2. But two stored tonnes already
            # push G out of that month, so the third displaces a tonne from
            # A: N = r + 1.5f - f, D = V - f. The hand was wrong, the LP
            # was right, and the committed figures ride along below.
            ("G2", 1): 2.5 / 99, ("G2", 3): 3.5 / 97}
    committed = {("G2", 1): 2 / 98.5, ("G2", 3): 2 / 95.5}
    rows = []
    for (case, f), want in hand.items():
        got = (toy_threshold("G", f, above=2 + 1e-6) if case == "G2"
               else toy_threshold(case, f))
        first = committed.get((case, f), want)
        rows.append({"case": case, "freight": f, "by_hand": want,
                     "by_hand_as_committed": first,
                     "committed_hand_was_right": abs(first - want) < 1e-9,
                     "solved": got, "match": abs(got - want) < 1e-4})
        print(f"toy {case:2s} f={f}: by hand {want:.5f}  solved {got:.5f}")
    if not all(r["match"] for r in rows):
        raise SystemExit("M107: the toy does not match its hand-worked "
                         "thresholds. The reading of N and D is wrong; "
                         "nothing below may be trusted.")
    return rows


# --------------------------------------------------------------------- #
#  Scoring
# --------------------------------------------------------------------- #
def score(r, toy_rows):
    old, whole = r["old"], r["whole"]
    fall = whole["implied_fear_mid"] - old["implied_fear_mid"]
    move = {s: r[s]["implied_fear_mid"] - old["implied_fear_mid"]
            for s in SINGLES}
    rows = []

    def row(n, text, held, measured):
        rows.append({"row": n, "prediction": text,
                     "held": None if held is None else bool(held),
                     "measured": measured})

    zf = {k: round(v["zero_fear_gas_mt"], 4) for k, v in r.items()}
    row(2, "zero-fear gas stock is 1.0973 Mt on every rung (A4 out)",
        all(abs(v - 1.0973) < 1e-3 for v in zf.values()), zf)
    for n, s in ((3, "oil_rate"), (4, "grain_rate"), (5, "tolls_both_ways")):
        row(n, f"{s} alone moves the fear by less than 0.002",
            abs(move[s]) < 0.002, move[s])
    row(6, "gas_toll alone moves the fear by less than 0.005",
        abs(move["gas_toll"]) < 0.005, move["gas_toll"])
    g = r["gas_rate"]["implied_fear_mid"]
    row(7, "gas_rate alone gives a fear between 0.065 and 0.085",
        0.065 <= g <= 0.085, g)
    total = sum(move.values())
    row(8, "the five single changes add up to the whole fall within 0.005",
        abs(total - fall) < 0.005,
        {"sum_of_singles": total, "whole": fall,
         "interaction": fall - total})
    fits = {k: (r[k]["next_to_fill"]["threshold"] - r[k]["implied_fear_mid"]
                if r[k]["next_to_fill"] else None)
            for k in ("old", "whole")}
    fit_ok = all(v is not None and abs(v) < 0.003 for v in fits.values())
    a, b = old["next_to_fill"], r["gas_rate"]["next_to_fill"]
    sides = {k: {"node": t["node"], "N": t["N"], "D": t["D"],
                 "feb": t["feb"], "rent": t["rent"],
                 "march_quiet": t["march_quiet"],
                 "march_event": t["march_event"]}
             for k, t in (("old", a), ("gas_rate", b))}
    held9 = (b["D"] < a["D"] and b["N"] / a["N"] < b["D"] / a["D"]
             and (b["march_quiet"] - b["feb"]) > (a["march_quiet"] - a["feb"]))
    row(9, "on gas_rate D is smaller than on old, N falls by a larger "
           "share, and the quiet Feb-to-March rise is larger (A1 out, A5 in)",
        held9 if fit_ok else None, sides)
    row(10, "the lowest N/D among tanks with room, read at 0.9 x the fear, "
            "is within 0.003 of the implied fear on old and on whole",
        fit_ok, fits)
    row(11, "the toy's eight thresholds match the hand-worked ones to 1e-4",
        all(t["committed_hand_was_right"] for t in toy_rows),
        "six of eight: the two second-step figures of case G were worked "
        "wrongly by hand (see the toy rows); the LP matches the corrected "
        "formula")
    return rows, move, fall


# --------------------------------------------------------------------- #
#  The follow-up: each jump read from both sides (addendum, f.)
# --------------------------------------------------------------------- #
def _side(world, scn, p):
    h = hedge(world, scn, p)
    quiet, event = list(h.branch_detail.values())
    seam = {r["node"]: r["closing"] for r in h.stock_levels
            if r["commodity"] == GAS and r["month"] == SEAM}
    made = {}
    for r in h.period_production:
        if r["commodity"] == GAS and r["month"] <= SEAM:
            made[(r["node"], r["month"])] = (r["volume"], r["capacity"])
    short = sum(r["volume"] for r in h.period_shortages
                if r["commodity"] == GAS and r["month"] <= SEAM)
    prem = []
    for n in world.nodes:
        for st in n.stores_of(GAS):
            held = seam.get(n.id, 0.0)
            if st.boundary != "floor" or held < 1e-6:
                continue
            rent = st.carry_cost / world.periods
            feb, mq, me = (_dual(h, n.id, SEAM), _dual(quiet, n.id, 1),
                           _dual(event, n.id, 1))
            prem.append({"node": n.id, "february_over_march": feb - mq,
                         "D": me - mq, "rent": rent,
                         "fear_x_D_less_rent": p * (me - mq) - rent,
                         "at_capacity": st.capacity - held < 1e-6})
    full = sorted({r["chokepoint"] for r in h.period_utilizations
                   if r["month"] <= SEAM and r["utilization"] > 1 - 1e-9})
    return {"fear": p, "seam": seam, "made": made, "short_shared": short,
            "full_in_shared_months": full,
            "head_bill": sum(h.period_costs[:SEAM]),
            "quiet_bill": sum(quiet.period_costs),
            "event_bill": sum(event.period_costs), "premium": prem}


def jump(world, scn, lo, hi):
    return jump_between(_side(world, scn, lo), _side(world, scn, hi),
                        lo, hi)


def jump_between(a, b, lo, hi):
    """The per-tonne bills of the stock added between two solved sides
    (split out at M107.6 so a staircase scan can reuse its solves)."""
    stock = sum(b["seam"].values()) - sum(a["seam"].values())
    extra = {}
    for key in set(a["made"]) | set(b["made"]):
        d = b["made"].get(key, (0, 0))[0] - a["made"].get(key, (0, 0))[0]
        if abs(d) > 1e-4:
            cap = b["made"].get(key, a["made"].get(key))[1]
            extra[f"{key[0]}|month {key[1]}"] = {
                "extra_mt": d, "spare_left_mt": cap - b["made"][key][0]}
    moved = {n: b["seam"].get(n, 0) - a["seam"].get(n, 0)
             for n in set(a["seam"]) | set(b["seam"])
             if abs(b["seam"].get(n, 0) - a["seam"].get(n, 0)) > 1e-4}
    spend = (b["head_bill"] - a["head_bill"]) / stock
    back_q = (a["quiet_bill"] - b["quiet_bill"]) / stock
    back_e = (a["event_bill"] - b["event_bill"]) / stock
    mid = (lo + hi) / 2
    return {
        "fear_below": lo, "fear_above": hi,
        "stock_below_mt": sum(a["seam"].values()),
        "stock_above_mt": sum(b["seam"].values()), "jump_mt": stock,
        "extra_production_mt": sum(x["extra_mt"] for x in extra.values()),
        "extra_production_by_exporter_month": extra,
        "unmet_in_shared_months": [a["short_shared"], b["short_shared"]],
        "where_the_jump_sits": moved,
        # the bills, a tonne of the jump: what is spent in January and
        # February, what comes back in each future
        "spent_in_shared_months_per_t": spend,
        "saved_if_nothing_happens_per_t": back_q,
        "saved_if_the_event_happens_per_t": back_e,
        "net_cost_if_nothing_happens_per_t": spend - back_q,
        "gain_of_the_event_over_quiet_per_t": back_e - back_q,
        "fear_from_the_bills": (spend - back_q) / (back_e - back_q),
        "fear_extracted": mid,
        "premium_below": a["premium"], "premium_above": b["premium"]}


def follow_up():
    rec = json.loads(OUT.read_text(encoding="utf-8"))
    old_ds = old_dataset()
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    out = {}
    for name, ch in (("old", ()), ("gas_rate", ("gas_rate",)),
                     ("gas_toll", ("gas_toll",)), ("whole", PATH)):
        lo, hi = rec["rungs"][name]["implied_fear"]
        j = jump(rung_world(world, old_tolls, ch, sumed_old), scn, lo, hi)
        out[name] = j
        print(f"\n{name}: jump {j['stock_below_mt']:.3f} -> "
              f"{j['stock_above_mt']:.3f} Mt at fear {j['fear_extracted']:.5f}"
              f" (from the bills {j['fear_from_the_bills']:.5f})")
        print(f"  a tonne: spent Jan-Feb {j['spent_in_shared_months_per_t']:.2f}"
              f", back if quiet {j['saved_if_nothing_happens_per_t']:.2f}"
              f", back if event {j['saved_if_the_event_happens_per_t']:.2f}"
              f" | net cost if quiet {j['net_cost_if_nothing_happens_per_t']:.2f}"
              f", event over quiet {j['gain_of_the_event_over_quiet_per_t']:.2f}")
        print("  made by:", {k: round(v["extra_mt"], 3) for k, v in
                             j["extra_production_by_exporter_month"].items()},
              "| unmet", j["unmet_in_shared_months"])
        print("  sits in:", {k: round(v, 3)
                             for k, v in j["where_the_jump_sits"].items()})
        for side in ("premium_below", "premium_above"):
            print(" ", side, [(t["node"], round(t["february_over_march"], 2),
                               round(t["fear_x_D_less_rent"], 2),
                               round(t["D"], 1)) for t in j[side]])
    rec["jump"] = out
    rec["jump_note"] = (
        "ADDED AFTER THE FIRST RUN (addendum in the expectations file). "
        "Each rung's jump read at the two ends of its implied-fear "
        "bracket. The per-tonne bills are differences of whole bills "
        "across the jump, so they do not depend on which tank holds the "
        "stock.")
    OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")


def stairs():
    """Gas stock against the fear on a fine grid, three rungs. ADDED AFTER
    THE FOLLOW-UP, unpredicted: the old world's jump at the target is 0.05
    Mt wide, so the steps around it have to be seen whole."""
    rec = json.loads(OUT.read_text(encoding="utf-8"))
    old_ds = old_dataset()
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    grid = [round(0.050 + 0.002 * i, 3) for i in range(41)]
    out = {}
    for name, ch in (("old", ()), ("gas_rate", ("gas_rate",)),
                     ("whole", PATH)):
        w = rung_world(world, old_tolls, ch, sumed_old)
        pts = [[p, round(world_seam(hedge(w, scn, p))[0], 3)] for p in grid]
        steps = [[a[0], b[0], a[1], b[1]] for a, b in zip(pts, pts[1:])
                 if abs(b[1] - a[1]) > 2e-3]
        out[name] = {"points": pts, "steps_between": steps}
        print(name)
        for lo, hi, a, b in steps:
            print(f"   between fear {lo:.3f} and {hi:.3f}: {a:.3f} -> {b:.3f}")
    rec["staircase"] = out
    rec["staircase_note"] = (
        "ADDED AFTER THE FOLLOW-UP, unpredicted. Grid of 0.002 in the fear; "
        "a step is located only to that width. Levels between steps are "
        "plateaus, so they are not knife-edge readings.")
    OUT.write_text(json.dumps(rec, indent=1), encoding="utf-8")


def main():
    if "--jump" in sys.argv:
        return follow_up()
    if "--stairs" in sys.argv:
        return stairs()
    t0 = time.time()
    new_ds = json.loads((ROOT / "data" / "world.json")
                        .read_text(encoding="utf-8"))
    old_ds = old_dataset()
    check_only_freight_moved(old_ds, new_ds)
    old_tolls = tolls_of(old_ds)
    sumed_old = next(e for e in old_ds["edges"]
                     if e["id"] == SUMED)["cost"]["value"]
    world = load(ROOT / "data" / "world.json")
    scn = json.loads((ROOT / "scenarios" / "hormuz_2026_timed.json")
                     .read_text(encoding="utf-8"))
    toy_rows = toy()

    plan = {"old": ()}
    plan.update({s: (s,) for s in SINGLES})
    for i in range(2, len(PATH)):
        plan["path_" + "+".join(PATH[:i])] = PATH[:i]
    plan["whole"] = PATH
    rungs = {name: measure(name, rung_world(world, old_tolls, ch, sumed_old), scn)
             for name, ch in plan.items()}

    # prediction 1 is a CHECK: the two ends must reproduce the records
    want = {"old": json.loads(PRE.read_text())["implied_p_interval"],
            "whole": json.loads(NOW.read_text())["implied_p_interval"]}
    for k, iv in want.items():
        got = rungs[k]["implied_fear"]
        if max(abs(got[0] - iv[0]), abs(got[1] - iv[1])) > 1e-5:
            raise SystemExit(
                f"M107: rung {k!r} gives {got}, the committed record says "
                f"{iv}. The ladder does not start or end where the records "
                "do, so no rung in between means anything. Stop.")
    whole_direct = solve(world).total_cost
    if abs(whole_direct - rungs["whole"]["bill"]) > 1e-6:
        raise SystemExit("M107: the rebuilt whole world is not today's.")
    old_bill = json.loads(PRE.read_text())["insurance_table"][
        "fearless_no_event"]
    if abs(old_bill - rungs["old"]["bill"]) > 0.01:
        raise SystemExit("M107: the rebuilt old world is not the old one.")

    rows, move, fall = score(rungs, toy_rows)
    OUT.write_text(json.dumps({
        "what": "M107: why the implied fear fell when freight got dearer, "
                "one change at a time",
        "built_with": "tools/m107_fear_why.py",
        "expectations": "data/m107_staging/expectations.md (68e41e4)",
        "honesty": HONESTY,
        "knife_edge": "nothing is read AT the implied fear: duals at 0.9 "
                      "times it, stock at 0.9, 1.1 and 1.3 times",
        "target_mt": TARGET,
        "fall": fall, "single_moves": move,
        "rungs": rungs, "toy": toy_rows, "predictions": rows,
    }, indent=1), encoding="utf-8")
    print()
    for x in rows:
        print(f"{x['row']:>2} {'HELD' if x['held'] else 'VOID' if x['held'] is None else 'WRONG':5s} "
              f"{x['prediction']}")
    print(f"\nwrote {OUT.relative_to(ROOT)} in {time.time() - t0:.0f}s")
    follow_up()
    stairs()


if __name__ == "__main__":
    main()
