"""M65: has duration belief anything to move? — a TABLE, not a mechanism.

Phase 14 prices being wrong about how long a shock LASTS. The model solves
every window as if its last month were on the calendar from the start
(M26: "a reserve is a fixed quantity against a shock whose duration nobody
knows in advance, which is exactly what this model's perfect foresight
assumes away"). This probe measures whether a wrong belief about that
last month has anything to move, BEFORE a mechanism is built, and STOPS
for the human's choice.

  (a) THE CHANNEL ASYMMETRY — per commodity and per store, the seam stock
      (end of month 2) at every believed end month 3..12, and the believed
      duration beyond which believing harder buys nothing.
  (b) THE COST OF BEING WRONG, both directions — believe the window ends
      at B, commit to that plan, learn the truth (E = 6) the first month
      the world contradicts the belief, re-plan. M35's theorem brackets
      it: the stitched plan is feasible for the truth's foresight LP, so
      a regret below zero is the INSTRUMENT, never the model.
  (c) SINGLE RE-LEARN vs REPEATED DISCOVERY — on a hand-checkable toy
      (the instrument's own validation) and on the real event (the
      magnitude), with stage count and per-stage solve time measured.
  (d) DOES IT COMPOSE WITH `announced`? — onset surprise and duration
      surprise stitched together, reductions checked against the shipped
      `solve_surprise`, and the interaction term measured.

THE INSTRUMENT IS ONE FUNCTION, `chain()`: a list of (from_month,
believed scenario) stages, each a pure foresight LP on the remaining
horizon, every store opening at the level the previous stage left
behind. It is `solve_surprise`'s stitch iterated, built from the SHIPPED
`shock._remaining_world` — no engine change, no new op, `VALID_OPS`
untouched. Single re-learn is two stages; repeated discovery is more;
composing with `announced` puts a baseline stage in front. A stage may
only commit months whose BELIEVED physics equals the TRUE physics (the
Phase 7 rule: the physics binds whether or not anyone knows), and
`chain()` refuses a stage list that breaks it.

WHEN THE WORLD LEARNS, in rows (b)-(d): the first month reality
contradicts the belief. Believing too SHORT (B < E): month B+1, when the
strait is still shut. Believing too LONG (B > E): month E+1, when it
reopens. So L = min(B, E) + 1, and every committed month 1..L-1 has the
same physics under belief and truth by construction.

THE HONEST DENOMINATOR (the like-with-like rule on the duration axis):
a wrong-belief figure is compared ONLY against the foresight solve of
the SAME TRUE WINDOW — never against the foresight solve of the believed
window, which is a different event (M26's 100% / 36.7% are that
neighbouring measurement and are not used here). In row (d) the twin
also shares the ANNOUNCEMENT month: duration regret at onset-knowledge
`a` is chain(a, B) - chain(a, E).

THE M58 RULE APPLIES TO EVERY ROW: the expectation is written in EXPECT
below, and GIT-COMMITTED, before the number is read. The scoping session
(2026-09-13) had already read five foresight rows (beliefs 4-8: cost,
LNG seam, all-commodity seam, unmet, SPR month 2); EXPECT says where it
leans on those and predicts only what they do not show.

Instrumentation, never scenario vocabulary. 2022 is M67's, not this
probe's. Run:  python tools/m65_probe.py
"""
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver                          # noqa: E402
from engine.world import (Chokepoint, Edge, Node, Store,  # noqa: E402
                          World, load)

OUT = ROOT / "snapshots" / "duration_probe.json"
SCENARIO = ROOT / "scenarios" / "hormuz_2026_timed.json"
SEAM_MONTH = 2            # the window opens at month 3; the seam is end-Feb
BELIEFS = list(range(3, 13))
TOL = 1e-6                # tie-break drift allowance on a ~38,000 bill

# ---------------------------------------------------------------------
# EXPECTATIONS — written and committed BEFORE any number was read (M58).
# ---------------------------------------------------------------------
EXPECT = {
    "a1_lng_seam": (
        "FLAT AT 12.537 Mt FOR EVERY BELIEVED END 4..12. Scoping already "
        "read 4-8; the prediction is that 9-12 add nothing, because the "
        "LNG pre-build saturates on two months' logistics (M40, M36). "
        "THE ONE EXCEPTION I EXPECT IS B=3: a one-month closure strands "
        "roughly one month of Gulf LNG, less than the saturated seam, "
        "so the seam should come in BELOW 12.537 — my guess 4-9 Mt."),
    "a2_saturation": (
        "B* = 8. Scoping showed the SPR at its exact 97.408 capacity at "
        "belief 8. I expect the all-commodity seam to move < 0.5 Mt "
        "across beliefs 8..12, every store that moves to be CRUDE, and "
        "the US SPR to carry > 90% of the movement across 4..8 — only "
        "the SPR has sourced headroom above its opening (M24)."),
    "a3_unmet_beyond": (
        "BEYOND B*, FORESIGHT UNMET GROWS 12-15 Mt PER BELIEVED MONTH "
        "(the permanent contested shock strands 167.557 Mt/yr = 13.96 a "
        "month), reaching 55-70 Mt at belief 12 from 7.75 at belief 8."),
    "b1_bracket": (
        "REGRET >= 0 AT EVERY BELIEF (M35's theorem — a negative number "
        "is the instrument), and |regret| < 1e-5 at B = E = 6, where the "
        "stitch is time-consistency: the tail of an optimal plan is "
        "optimal for the tail problem."),
    "b2_too_short": (
        "THE EXTRA UNMET EQUALS THE SEAM DEFICIT, TONNE FOR TONNE (within "
        "25%) — M26's each-channel-erases-its-own-volume identity on the "
        "duration axis: believing 5 pre-builds 3.994 Mt less than the "
        "truth needs, so about 4 Mt goes unserved; believing 4, about 6. "
        "THE ALTERNATIVE I AM BETTING AGAINST: the believed plan dumps "
        "its whole authorised release inside its believed window (M25's "
        "rent logic), so the caught-out months inherit NO stock and the "
        "extra unmet is the truth plan's whole draw in those months "
        "(M26 read 9.11 for month 6) — roughly double. In money: regret "
        "~ extra unmet x 760 (crude's sourced elastic-margin value)."),
    "b3_asymmetry": (
        "STRONGLY ASYMMETRIC: too short costs a SHORTAGE, too long costs "
        "RENT. One month too long (B=7) over-builds 15.5 Mt and pays "
        "carry on it for a few months at 1.83/t-month — low hundreds — "
        "against thousands for one month too short. I expect "
        "regret(5) > 10 x regret(7)."),
    "b4_plateau": (
        "TOO-LONG REGRET PLATEAUS AT B >= 8 (within 10% of regret(8)), "
        "because the pre-build is identical once the SPR is full, and "
        "carry makes every believed plan use stock EARLY and go short "
        "LATE — so months 3-6 are served in full whatever is believed "
        "about months 7+."),
    "c1_toy": (
        "HAND ARITHMETIC, TO THE DIGIT. Toy: C needs 10 a month, A can "
        "ship 20 through a strait (freight 5), C's tank opens empty "
        "(carry 1/t-month), strait shut months 5-8. Foresight pre-builds "
        "10 a month for four months: freight 600 + carry 160 = 760. "
        "Believing 5-6 builds 20 in months 3-4; caught out at month 7 "
        "with an empty tank and a shut strait: 20 Mt short. Total "
        "340 + 20,000 + 200 = 20,540. AND REPEATED == SINGLE EXACTLY "
        "([6,7 -> 8] vs [6 -> 8]): once the window is open under a hard "
        "ceiling there is no intertemporal choice left for news to "
        "improve."),
    "c2_real": (
        "REPEATED DISCOVERY BUYS ALMOST NOTHING OVER SINGLE RE-LEARN ON "
        "THE REAL EVENT: ladder - single < 5% of single's regret, for "
        "the same first belief. The damage is done by the FIRST belief, "
        "which sets the pre-build; M26 says the ceiling pins the total "
        "and M36 says the value of knowledge is the pre-build tonne for "
        "tonne. The ordering foresight <= single <= ladder is a THEOREM "
        "(the ladder's path is feasible for single's tail LP from the "
        "same seam) and a violation is the instrument."),
    "c3_iterates": (
        "ONE CANONICAL SOLVE PER STAGE, 0.5-2 s each and shrinking with "
        "the remaining horizon; the stage count is bounded by the "
        "window length (at most E - F + 2 = 5 here). Nothing iterates "
        "to convergence — it is a finite stitch, not a fixed point."),
    "d1_reductions": (
        "chain(a, B=E) REPRODUCES THE SHIPPED solve_surprise(a) to "
        "< 1e-6, and chain(1, B) is row (b) by construction. If it does "
        "not, the instrument disagrees with Phase 7 and nothing in this "
        "probe may be believed."),
    "d2_orthogonality": (
        "NOT ORTHOGONAL — ONSET IGNORANCE GATES DURATION IGNORANCE. "
        "Duration belief acts through the PRE-BUILD, and at a=3 (no "
        "warning) there is no pre-build to get wrong. I expect duration "
        "regret at a=3 to be < 5% of its a=1 value for too-long beliefs "
        "and < 25% for too-short ones (the stock is the fixed 23.47 Mt "
        "authorisation, which erases its own volume whichever month it "
        "is drawn; only tranche ordering can make timing matter), with "
        "a=2 in between."),
}


# ---------------------------------------------------------------------
# the instrument
# ---------------------------------------------------------------------
def rewindow(scenario, end):
    """The same scenario believed to end at month `end`: every
    period-ranged op keeps its start and its values. The authorisation
    is news, not physics (shock.first_physical_month's rule), and
    travels unchanged."""
    out = copy.deepcopy(scenario)
    for mod in out["modifications"]:
        if "periods" in mod:
            mod["periods"] = [mod["periods"][0], end]
    out["name"] = f"{scenario.get('name', 'scenario')} [believed end {end}]"
    return out


def window(scenario):
    """(start, end) of the scenario's physical window, or None."""
    if scenario is None:
        return None
    spans = [tuple(m["periods"]) for m in scenario["modifications"]
             if "periods" in m]
    if not spans:
        return None
    assert len(set(spans)) == 1, "this probe assumes one shared window"
    return spans[0]


def _shut(scenario, month):
    w = window(scenario)
    return w is not None and w[0] <= month <= w[1]


_FULL = {}


def _full_solve(world, scenario):
    """A full-year foresight solve, cached — rows (a), (b) and (d) share
    them."""
    key = (id(world), json.dumps(scenario, sort_keys=True)
           if scenario else None)
    if key not in _FULL:
        t0 = time.perf_counter()
        w = shock.apply(world, scenario) if scenario else world
        _FULL[key] = (solver.solve(w), time.perf_counter() - t0)
    return _FULL[key]


def chain(world, stages, truth):
    """The year as it is LIVED under a sequence of beliefs.

    `stages` is [(from_month, believed scenario or None), ...], starting
    at month 1 and strictly increasing; the last stage must believe the
    truth. Stage k solves the remaining horizon from its month with
    foresight OF ITS OWN BELIEF, commits the months up to the next
    stage, and hands its closing stock across the seam."""
    T = solver.periods_of(world)
    assert stages[0][0] == 1, "the first stage starts the year"
    months = [m for m, _ in stages]
    assert months == sorted(set(months)), "stage months must increase"
    assert stages[-1][1] is truth or stages[-1][1] == truth, (
        "the world must end up knowing the truth")

    costs, stock, short, secs = [], [], {}, []
    short_by_month, strait = {}, {}
    seam = {}
    for k, (m, believed) in enumerate(stages):
        last = k == len(stages) - 1
        count = (T - m + 1) if last else (stages[k + 1][0] - m)
        for cal in range(m, m + count):
            assert _shut(believed, cal) == _shut(truth, cal), (
                f"stage {k} would COMMIT month {cal} under a belief whose "
                "physics differs from the truth there. The physics binds "
                "whether or not anyone knows about it (the Phase 7 rule).")
        t0 = time.perf_counter()
        if m == 1:
            sol, dt = _full_solve(world, believed)
        else:
            w = shock.apply(world, believed) if believed else world
            sol = solver.solve(shock._remaining_world(w, m, seam))
            dt = time.perf_counter() - t0
        secs.append(round(dt, 3))
        off = m - 1
        if last:
            # solve_surprise's own accounting: committed months by their
            # period costs, the final tail by its total
            costs.append(sol.total_cost - sum(sol.period_costs[count:]))
        else:
            costs.append(sum(sol.period_costs[:count]))
        for r in sol.stock_levels:
            if r["month"] <= count:
                stock.append({**r, "month": r["month"] + off})
        for r in sol.period_shortages:
            if r["month"] <= count:
                short[r["commodity"]] = (short.get(r["commodity"], 0.0)
                                         + r["volume"])
                cal = r["month"] + off
                by_c = short_by_month.setdefault(cal, {})
                by_c[r["commodity"]] = (by_c.get(r["commodity"], 0.0)
                                        + r["volume"])
        for f in sol.period_flows:
            if f["month"] <= count and "hormuz" in f["chokepoints"]:
                by_c = strait.setdefault(f["month"] + off, {})
                by_c[f["commodity"]] = (by_c.get(f["commodity"], 0.0)
                                        + f["volume"])
        seam = {(r["node"], r["commodity"], r["store"]): r["closing"]
                for r in sol.stock_levels if r["month"] == count}

    return {"hormuz_by_month": {m: strait[m] for m in sorted(strait)},
            "cost": sum(costs), "unmet": sum(short.values()),
            "unmet_by_commodity": short,
            "unmet_by_month": {m: short_by_month[m]
                               for m in sorted(short_by_month)},
            "stock": stock,
            "stage_seconds": secs, "stages": len(stages)}


def learn_month(believed_end, true_end):
    return min(believed_end, true_end) + 1


def single(world, truth, believed_end, announced=1):
    """Believe one end month, be contradicted once, learn everything."""
    E = window(truth)[1]
    stages = []
    if announced > 1:
        stages.append((1, None))
    if believed_end == E:
        stages.append((announced, truth))
        # a second truth stage at E+1 is time-consistency — run it, so
        # B = E is measured by the same instrument as its neighbours
        stages.append((E + 1, truth))
    else:
        stages.append((announced, rewindow(truth, believed_end)))
        stages.append((learn_month(believed_end, E), truth))
    return chain(world, stages, truth)


def ladder(world, truth, first_belief):
    """Repeated discovery at its most repetitive: 'it ends THIS month',
    caught out every month until the truth arrives."""
    E = window(truth)[1]
    stages = [(1, rewindow(truth, first_belief))]
    for b in range(first_belief + 1, E):
        stages.append((b, rewindow(truth, b)))
    stages.append((E, truth))
    return chain(world, stages, truth)


# ---------------------------------------------------------------------
# reading a solution
# ---------------------------------------------------------------------
def seam_by_commodity(stock_rows, month=SEAM_MONTH):
    out = {}
    for r in stock_rows:
        if r["month"] == month:
            out[r["commodity"]] = out.get(r["commodity"], 0.0) + r["closing"]
    return out


def seam_by_store(stock_rows, month=SEAM_MONTH):
    return {f'{r["node"]}.{r["commodity"]}.{r["store"]}': r["closing"]
            for r in stock_rows if r["month"] == month}


def unmet_of(sol):
    out = {}
    for r in sol.shortages:
        out[r["commodity"]] = out.get(r["commodity"], 0.0) + r["volume"]
    return out


# ---------------------------------------------------------------------
# the toy (row c1) — the instrument's own validation
# ---------------------------------------------------------------------
def toy_world():
    a = Node(id="A", name="A", xy=(0, 0), production={"crude_oil": 240.0},
             consumption={"crude_oil": 0.0})
    c = Node(id="C", name="C", xy=(1, 0), production={"crude_oil": 0.0},
             consumption={"crude_oil": 120.0},
             stores={"crude_oil": [Store(label="tank", capacity=60.0,
                                         initial=0.0, carry_cost=12.0,
                                         loss_rate=0.0, src="toy")]})
    e = Edge(id="AC", frm="A", to="C", cost=5.0, capacity=None,
             chokepoints=["strait"], commodities=["crude_oil"], mode="sea",
             distance_km=5000)
    cp = Chokepoint(id="strait", name="strait", xy=(0.5, 0), capacity=600.0)
    return World(commodities=["crude_oil"], nodes=[a, c], edges=[e],
                 chokepoints=[cp], raw={}, periods=12)


TOY_TRUTH = {"name": "toy closure 5-8", "modifications": [
    {"op": "close_chokepoint", "chokepoint": "strait", "periods": [5, 8]}]}


def row_c_toy():
    w = toy_world()
    E = 8
    fore, _ = _full_solve(w, TOY_TRUTH)
    one = chain(w, [(1, rewindow(TOY_TRUTH, 6)), (7, TOY_TRUTH)], TOY_TRUTH)
    rep = chain(w, [(1, rewindow(TOY_TRUTH, 6)),
                    (7, rewindow(TOY_TRUTH, 7)), (E, TOY_TRUTH)], TOY_TRUTH)
    return {"foresight_cost": fore.total_cost, "hand_foresight": 760.0,
            "single_cost": one["cost"], "hand_single": 20540.0,
            "single_unmet": one["unmet"], "hand_unmet": 20.0,
            "repeated_cost": rep["cost"], "repeated_unmet": rep["unmet"],
            "repeated_minus_single": rep["cost"] - one["cost"]}


# ---------------------------------------------------------------------
# the rows
# ---------------------------------------------------------------------
def main():
    t_start = time.perf_counter()
    world = load(shock.DEFAULT_WORLD)
    truth = shock.load_scenario(SCENARIO)
    S, E = window(truth)
    assert (S, E) == (3, 6), "the frozen 2026 window moved — re-read M26"
    result = {"generated": time.strftime("%Y-%m-%d"),
              "tool": "tools/m65_probe.py", "scenario": SCENARIO.name,
              "true_window": [S, E], "seam_month": SEAM_MONTH,
              "expectations": EXPECT,
              "honest_denominator": (
                  "every wrong-belief figure is compared against the "
                  "foresight solve of the SAME TRUE window (and, in row "
                  "d, the same announcement month) — never against the "
                  "foresight solve of the believed window")}

    base, _ = _full_solve(world, None)
    base_seam = seam_by_commodity(base.stock_levels)
    base_stores = seam_by_store(base.stock_levels)

    # ---- (a) the channel asymmetry ---------------------------------
    print("(a) foresight under each believed end month")
    print(f"{'B':>3} {'cost':>12} {'unmet':>9} {'LNG seam':>9} "
          f"{'crude seam':>11} {'grain seam':>11} {'SPR m2':>8}")
    rows_a, stores_by_b = [], {}
    for B in BELIEFS:
        sol, _ = _full_solve(world, rewindow(truth, B))
        seam = seam_by_commodity(sol.stock_levels)
        stores_by_b[B] = seam_by_store(sol.stock_levels)
        spr = stores_by_b[B]["united_states.crude_oil.spr"]
        um = unmet_of(sol)
        rows_a.append({"believed_end": B, "cost": sol.total_cost,
                       "unmet": sum(um.values()), "unmet_by_commodity": um,
                       "seam": seam, "seam_total": sum(seam.values()),
                       "prebuild": {c: seam.get(c, 0.0) - base_seam.get(c, 0.0)
                                    for c in seam},
                       "spr_month2": spr})
        print(f"{B:>3} {sol.total_cost:>12.3f} {sum(um.values()):>9.4f} "
              f"{seam.get('lng', 0):>9.3f} {seam.get('crude_oil', 0):>11.3f} "
              f"{seam.get('grain', 0):>11.3f} {spr:>8.3f}")
    spr_cap = next(st.capacity for n in world.nodes
                   if n.id == "united_states"
                   for st in n.stores["crude_oil"] if st.label == "spr")
    movers = {}
    for name in stores_by_b[E]:
        levels = [stores_by_b[B][name] for B in BELIEFS]
        if max(levels) - min(levels) > 1e-6:
            movers[name] = {"by_belief": dict(zip(BELIEFS, levels)),
                            "baseline": base_stores.get(name),
                            "range": max(levels) - min(levels)}
    totals = {r["believed_end"]: r["seam_total"] for r in rows_a}
    b_star = next(B for B in BELIEFS
                  if all(abs(totals[b2] - totals[B]) < 1e-6
                         for b2 in BELIEFS if b2 > B))
    result["a"] = {"rows": rows_a, "baseline_seam": base_seam,
                   "spr_capacity": spr_cap, "moving_stores": movers,
                   "saturation_belief": b_star}
    print(f"    SPR capacity {spr_cap:.3f}; seam total stops moving at "
          f"belief {b_star}; {len(movers)} store(s) move with belief:")
    for name, m in sorted(movers.items(), key=lambda kv: -kv[1]["range"]):
        print(f"      {name:<44} range {m['range']:.3f}")

    # ---- (b) the cost of being wrong --------------------------------
    fore, _ = _full_solve(world, truth)
    fore_seam = sum(seam_by_commodity(fore.stock_levels).values())
    fore_unmet = sum(unmet_of(fore).values())
    truth_draws = {r["month"]: r["draw"] for r in fore.stock_levels
                   if (r["node"], r["store"]) == ("united_states", "spr")}
    print(f"\n(b) believed end B, truth {E}; foresight twin "
          f"{fore.total_cost:.3f}, unmet {fore_unmet:.4f}")
    print(f"{'B':>3} {'learns':>6} {'cost':>12} {'regret':>11} "
          f"{'extra unmet':>11} {'seam deficit':>12}")
    rows_b = []
    for B in BELIEFS:
        r = single(world, truth, B)
        seam_B = sum(seam_by_commodity(r["stock"]).values())
        row = {"believed_end": B, "learns_at": learn_month(B, E),
               "cost": r["cost"], "regret": r["cost"] - fore.total_cost,
               "unmet": r["unmet"], "extra_unmet": r["unmet"] - fore_unmet,
               "unmet_by_commodity": r["unmet_by_commodity"],
               "seam_deficit": fore_seam - seam_B,
               "bracket_holds": r["cost"] - fore.total_cost >= -TOL,
               "stage_seconds": r["stage_seconds"],
               "unmet_by_month": r["unmet_by_month"]}
        # what is left in the tanks the month BEFORE the world learns:
        # the SPR against its own floor, and the world's LNG
        eve = row["learns_at"] - 1
        spr_eve = next(x for x in r["stock"] if x["month"] == eve
                       and (x["node"], x["store"]) == ("united_states",
                                                       "spr"))
        row["spr_on_the_eve"] = {"month": eve, "level": spr_eve["closing"],
                                 "floor": spr_eve["floor"],
                                 "drawable": spr_eve["closing"]
                                 - spr_eve["floor"]}
        win = [r["hormuz_by_month"].get(m, {}) for m in range(S, E + 1)]
        row["hormuz_in_true_window"] = {
            c: sum(w.get(c, 0.0) for w in win)
            for c in ("crude_oil", "lng", "grain")}
        row["strait_forgone"] = None      # filled once B = E is known
        row["lng_on_the_eve"] = sum(x["closing"] for x in r["stock"]
                                    if x["month"] == eve
                                    and x["commodity"] == "lng")
        rows_b.append(row)
        print(f"{B:>3} {row['learns_at']:>6} {row['cost']:>12.3f} "
              f"{row['regret']:>11.4f} {row['extra_unmet']:>11.4f} "
              f"{row['seam_deficit']:>12.4f}"
              + ("" if row["bracket_holds"] else "   <-- BRACKET BROKEN"))
    # THE TWO-CHANNEL IDENTITY (found by this probe, not predicted): a
    # too-short belief strands the stock it did not build PLUS the strait
    # berths it threw away while it thought it had stock to burn.
    full_strait = sum(next(r for r in rows_b if r["believed_end"] == E)
                      ["hormuz_in_true_window"].values())
    for row in rows_b:
        row["strait_forgone"] = full_strait - sum(
            row["hormuz_in_true_window"].values())
        row["two_channel_residual"] = (
            row["extra_unmet"] - max(0.0, row["seam_deficit"])
            - row["strait_forgone"])
    print("    too short: extra unmet = stock not built + berths forgone?")
    for row in rows_b:
        if row["believed_end"] < E:
            print(f"    B={row['believed_end']:>2}: {row['extra_unmet']:.4f}"
                  f" = {row['seam_deficit']:.4f} + "
                  f"{row['strait_forgone']:.4f}  residual "
                  f"{row['two_channel_residual']:+.4f}")
    result["b"] = {"foresight_cost": fore.total_cost,
                   "foresight_unmet": fore_unmet,
                   "truth_plan_spr_draw_by_month": truth_draws,
                   "rows": rows_b}
    print("    unmet by month (all commodities), and what was drawable "
          "in the SPR on the eve of learning:")
    for row in rows_b:
        months = " ".join(f"{m}:{sum(v.values()):.2f}"
                          for m, v in row["unmet_by_month"].items()
                          if sum(v.values()) > 1e-6) or "none"
        by_c = " ".join(f"{c} {v:.2f}" for c, v in
                        sorted(row["unmet_by_commodity"].items())
                        if v > 1e-6) or "-"
        print(f"    B={row['believed_end']:>2}: {months:<44} [{by_c}]  "
              f"SPR drawable {row['spr_on_the_eve']['drawable']:.3f}, "
              f"LNG held {row['lng_on_the_eve']:.3f}")
    print("    through hormuz inside the TRUE window (months "
          f"{S}-{E}), by what was believed:")
    for row in rows_b:
        h = row["hormuz_in_true_window"]
        print(f"    B={row['believed_end']:>2}: crude {h['crude_oil']:>7.3f}"
              f"  lng {h['lng']:>7.3f}  grain {h['grain']:>6.3f}  total "
              f"{sum(h.values()):>7.3f}")
    print("    truth plan's SPR draw by month: "
          + " ".join(f"{m}:{d:.2f}" for m, d in sorted(truth_draws.items())
                     if d > 1e-6))

    # ---- (c) single re-learn vs repeated discovery -------------------
    toy = row_c_toy()
    print("\n(c) toy — hand arithmetic against the instrument")
    for k in ("foresight", "single"):
        print(f"    {k:<10} {toy[k + '_cost']:>12.4f}   by hand "
              f"{toy['hand_' + k]:>10.1f}")
    print(f"    repeated   {toy['repeated_cost']:>12.4f}   minus single "
          f"{toy['repeated_minus_single']:.2e}")
    rows_c = []
    by_b = {r["believed_end"]: r for r in rows_b}
    print("    real event — the ladder ('it ends THIS month', every month)")
    for F in range(S, E):
        lad = ladder(world, truth, F)
        one = by_b[F]
        row = {"first_belief": F, "single_cost": one["cost"],
               "single_regret": one["regret"], "ladder_cost": lad["cost"],
               "ladder_regret": lad["cost"] - fore.total_cost,
               "ladder_minus_single": lad["cost"] - one["cost"],
               "ladder_unmet": lad["unmet"], "single_unmet": one["unmet"],
               "stages": lad["stages"],
               "stage_seconds": lad["stage_seconds"],
               "ordering_holds": (one["cost"] - fore.total_cost >= -TOL
                                  and lad["cost"] - one["cost"] >= -TOL)}
        rows_c.append(row)
        share = (row["ladder_minus_single"] / one["regret"]
                 if one["regret"] > TOL else 0.0)
        print(f"    first belief {F}: single {one['regret']:>11.4f}  "
              f"ladder {row['ladder_regret']:>11.4f}  extra "
              f"{row['ladder_minus_single']:>10.4f} ({share:+.2%})  "
              f"{lad['stages']} stages {lad['stage_seconds']}"
              + ("" if row["ordering_holds"] else "  <-- ORDER BROKEN"))
    result["c"] = {"toy": toy, "real": rows_c}

    # ---- (d) composition with `announced` ----------------------------
    print("\n(d) announced a x believed end B — duration regret against "
          "its own same-announcement twin")
    rows_d, reductions = [], []
    grid_b = [4, 5, 6, 7, 8]
    cost = {}
    for a in (1, 2, 3):
        for B in grid_b:
            cost[(a, B)] = (by_b[B] if a == 1
                            else single(world, truth, B, announced=a))
        shipped = shock.solve_surprise(world, truth, a)
        gap = cost[(a, E)]["cost"] - shipped.total_cost
        reductions.append({"announced": a, "chain": cost[(a, E)]["cost"],
                           "solve_surprise": shipped.total_cost, "gap": gap})
    print(f"{'a':>3} " + " ".join(f"{'B=' + str(B):>11}" for B in grid_b)
          + "   (duration regret)")
    for a in (1, 2, 3):
        cells = []
        for B in grid_b:
            dr = cost[(a, B)]["cost"] - cost[(a, E)]["cost"]
            rows_d.append({"announced": a, "believed_end": B,
                           "cost": cost[(a, B)]["cost"],
                           "unmet": cost[(a, B)]["unmet"],
                           "duration_regret": dr,
                           "extra_unmet_by_commodity": {
                               c: cost[(a, B)]["unmet_by_commodity"].get(c, 0)
                               - cost[(a, E)]["unmet_by_commodity"].get(c, 0)
                               for c in ("crude_oil", "lng", "grain")},
                           "onset_regret": (cost[(a, E)]["cost"]
                                            - cost[(1, E)]["cost"])})
            cells.append(f"{dr:>11.4f}")
        print(f"{a:>3} " + " ".join(cells))
    print("    extra unmet against the same-announcement twin "
          "(crude / lng):")
    for a in (1, 2, 3):
        cells = []
        for r in rows_d:
            if r["announced"] == a:
                x = r["extra_unmet_by_commodity"]
                cells.append(f"{x['crude_oil']:>5.2f}/{x['lng']:>5.2f}")
        print(f"{a:>3} " + " ".join(f"{c:>11}" for c in cells))
    for r in reductions:
        print(f"    a={r['announced']}: chain(B=E) {r['chain']:.4f} vs "
              f"shipped solve_surprise {r['solve_surprise']:.4f}  gap "
              f"{r['gap']:.2e}")
    result["d"] = {"rows": rows_d, "reductions": reductions}

    # ---- verdicts: every expectation scored FROM THE RUN --------------
    # No figure is typed in here (the M62.5 rule): a re-run on a changed
    # world re-scores itself.
    A = {r["believed_end"]: r for r in rows_a}
    lng = {B: A[B]["seam"].get("lng", 0.0) for B in BELIEFS}
    lng_movers_from_4 = [
        n for n, m in movers.items() if ".lng." in n
        and max(v for b, v in m["by_belief"].items() if b >= 4)
        - min(v for b, v in m["by_belief"].items() if b >= 4) > 1e-6]
    steps = [A[B + 1]["unmet"] - A[B]["unmet"] for B in range(b_star, 12)]
    short_rows = [r for r in rows_b if r["believed_end"] < E]
    long_rows = [r for r in rows_b if r["believed_end"] >= 8]
    D = {(r["announced"], r["believed_end"]): r["duration_regret"]
         for r in rows_d}
    verdicts = {
        "a1_lng_seam": {
            "held": (max(lng[B] for B in range(4, 13))
                     - min(lng[B] for B in range(4, 13)) < 1e-6
                     and 4.0 <= lng[3] <= 9.0),
            "lng_seam_at_3": lng[3], "lng_seam_4_to_12": lng[4]},
        "a2_saturation": {
            "held": b_star == 8 and not [n for n in movers
                                         if ".crude_oil." not in n],
            "saturation_belief": b_star,
            "non_crude_movers": sorted(n for n in movers
                                       if ".crude_oil." not in n),
            "lng_tanks_still_moving_from_belief_4": lng_movers_from_4,
            "spr_share_of_crude_seam_move_4_to_8": (
                (A[8]["spr_month2"] - A[4]["spr_month2"])
                / (A[8]["seam"]["crude_oil"] - A[4]["seam"]["crude_oil"]))},
        "a3_unmet_beyond": {
            "held": all(12.0 <= x <= 15.0 for x in steps)
            and 55.0 <= A[12]["unmet"] <= 70.0,
            "unmet_step_per_believed_month": steps,
            "unmet_at_12": A[12]["unmet"]},
        "b1_bracket": {
            "held": all(r["bracket_holds"] for r in rows_b)
            and abs(by_b[E]["regret"]) < 1e-5,
            "regret_at_truth": by_b[E]["regret"]},
        "b2_too_short": {
            "held": all(abs(r["extra_unmet"] / r["seam_deficit"] - 1) < 0.25
                        for r in short_rows),
            "extra_unmet_over_seam_deficit": {
                r["believed_end"]: r["extra_unmet"] / r["seam_deficit"]
                for r in short_rows},
            "spr_drawable_on_the_eve": {
                r["believed_end"]: r["spr_on_the_eve"]["drawable"]
                for r in short_rows},
            "two_channel_residual": {
                r["believed_end"]: r["two_channel_residual"]
                for r in short_rows},
            "regret_per_extra_tonne": {
                r["believed_end"]: r["regret"] / r["extra_unmet"]
                for r in short_rows}},
        "b3_asymmetry": {
            "held": by_b[5]["regret"] > 10 * by_b[7]["regret"],
            "regret_5_over_regret_7": by_b[5]["regret"] / by_b[7]["regret"]},
        "b4_plateau": {
            "held": all(abs(r["regret"] / by_b[8]["regret"] - 1) < 0.10
                        for r in long_rows),
            "regret_by_belief": {r["believed_end"]: r["regret"]
                                 for r in long_rows},
            "extra_unmet_by_commodity": {
                r["believed_end"]: r["unmet_by_commodity"]
                for r in long_rows},
            "spr_left_unused": {r["believed_end"]:
                                r["spr_on_the_eve"]["drawable"]
                                for r in long_rows},
            "strait_total_in_true_window": {
                r["believed_end"]: sum(r["hormuz_in_true_window"].values())
                for r in long_rows}},
        "c1_toy": {
            "held": (abs(toy["foresight_cost"] - toy["hand_foresight"]) < 1e-6
                     and abs(toy["single_cost"] - toy["hand_single"]) < 1e-6
                     and abs(toy["repeated_minus_single"]) < 1e-6)},
        "c2_real": {
            "held": all(r["ordering_holds"] and
                        r["ladder_minus_single"] < 0.05 * r["single_regret"]
                        for r in rows_c),
            "ladder_minus_single": {r["first_belief"]:
                                    r["ladder_minus_single"]
                                    for r in rows_c}},
        "c3_iterates": {
            "held": all(0.2 <= x <= 3.0 for r in rows_c
                        for x in r["stage_seconds"])
            and max(r["stages"] for r in rows_c) <= 5,
            "max_stages": max(r["stages"] for r in rows_c),
            "slowest_stage_seconds": max(x for r in rows_c
                                         for x in r["stage_seconds"])},
        "d1_reductions": {
            "held": all(abs(r["gap"]) < 1e-6 for r in reductions),
            "worst_gap": max(abs(r["gap"]) for r in reductions)},
        "d2_orthogonality": {
            "held": (all(D[(3, B)] < 0.05 * D[(1, B)] for B in (7, 8))
                     and all(D[(3, B)] < 0.25 * D[(1, B)] for B in (4, 5))),
            "ratio_a3_over_a1": {B: D[(3, B)] / D[(1, B)]
                                 for B in (4, 5, 7, 8)},
            "ratio_a2_over_a1": {B: D[(2, B)] / D[(1, B)]
                                 for B in (4, 5, 7, 8)}},
    }
    result["verdicts"] = verdicts
    print()
    print("expectations, scored from the run:")
    for k, v in verdicts.items():
        print(f"    {k:<20} {'HELD' if v['held'] else 'WRONG'}")

    result["seconds"] = round(time.perf_counter() - t_start, 1)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT.relative_to(ROOT)} in {result['seconds']} s")


if __name__ == "__main__":
    main()
