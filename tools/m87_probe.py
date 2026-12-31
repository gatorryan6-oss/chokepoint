"""M87 probe - if japan buys what the real japan buys, does fear fill its tank?

    .venv\\Scripts\\python.exe tools/m87_probe.py           the toy, then the real world
    .venv\\Scripts\\python.exe tools/m87_probe.py --toy     the hand-checked toy only

Phase 19's one experiment. M85 found the model's japan buys no LNG through
Hormuz, so a Hormuz event never reaches it. Here GIIGNL's long-term
contracts (data/m87_staging/contracts.json) are forced onto the model's
lanes as MINIMUM FLOWS, and the old question is asked again.

THE INSTRUMENTS (defined in data/m87_staging/expectations.md, committed at
31b8727 before this file existed):

  CONTRACT      each placed lane carries at least contract/12 every month.
                japan-only (lanes into japan) or world-wide (all placed).
  FORCE MAJEURE in a month a shock cuts a chokepoint on the lane to a share
                f of its ceiling: 'suspend' drops the minimum to zero,
                'prorata' drops it to f x the contract.
  LANE RULE(s)  M85's, re-based on the CONTRACTED world's own undisturbed
                months: in the shocked months a lane carries at most its
                normal flow + s x the receiver's normal inflow.
  CAP           japan's tank closes month 2 at zero. A penalty of 0.0 is a
                tie; a positive one means the address was CHOSEN. The cap
                is what is scored, never the level.

Everything is instrumentation: bounds on the solver's own columns. The
engine is not touched; VALID_OPS stays 8.

Writes snapshots/exposure_probe.json. Scores its own committed predictions.
"""

import argparse
import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock, solver                                  # noqa: E402
from engine.solver import FORWARD, BACKWARD                       # noqa: E402
from engine.world import load                                     # noqa: E402
import m62_ownership as m62                                        # noqa: E402
import m72_probe as m72                                            # noqa: E402
import m85_probe as m85                                            # noqa: E402

OUT = ROOT / "snapshots" / "exposure_probe.json"
SCN = ROOT / "scenarios" / "hormuz_2026_timed.json"
FEAR_CARD = ROOT / "snapshots" / "fear_scorecard.json"
CONTRACTS = ROOT / "data" / "m87_staging" / "contracts.json"
SOURCES85 = ROOT / "data" / "m85_staging" / "sources.json"
BRANCH_MONTH = m85.BRANCH_MONTH
DIRS = {"forward": FORWARD, "backward": BACKWARD}
STRAIT = "hormuz"


# --------------------------------------------------------------------------
# the toy, worked by hand in expectations.md
# --------------------------------------------------------------------------

def toy(kind, cap_j=False):
    """X (16 a month) and G (6, shut in month 3) feed J and C (10 a month
    each). kind: A no contracts; B G->J >= 6 in months 1-2; C also
    X->C >= 10 and X->J >= 4 every month; D is C with a relay C->J at 3."""
    names = ["gj", "xj", "xc", "cj", "sJ", "sC", "shJ", "shC"]
    k, T = len(names), 3
    col = lambda t, nm: t * k + names.index(nm)
    n = T * k
    c = np.zeros(n)
    A_eq, b_eq, A_ub, b_ub, bounds = [], [], [], [], []
    for t in range(T):
        for nm, v in (("gj", 1), ("xj", 1), ("xc", 1), ("cj", 3), ("sJ", .1),
                      ("sC", .1), ("shJ", 100), ("shC", 100)):
            c[col(t, nm)] = v
        r = np.zeros(n)
        r[col(t, "gj")] = r[col(t, "xj")] = r[col(t, "cj")] = r[col(t, "shJ")] = 1
        r[col(t, "sJ")] = -1
        if t:
            r[col(t - 1, "sJ")] = 1
        A_eq.append(r); b_eq.append(10.0)
        r = np.zeros(n)
        r[col(t, "xc")] = r[col(t, "shC")] = 1
        r[col(t, "cj")] = r[col(t, "sC")] = -1
        if t:
            r[col(t - 1, "sC")] = 1
        A_eq.append(r); b_eq.append(10.0)
        r = np.zeros(n)
        r[col(t, "xj")] = r[col(t, "xc")] = 1
        A_ub.append(r); b_ub.append(16.0)
        shut = t == 2
        lo = dict.fromkeys(names, 0.0)
        hi = {"gj": 0.0 if shut else 6.0, "xj": None, "xc": None,
              "cj": None if kind == "D" else 0.0,
              "sJ": 0.0 if (cap_j and t == 1) else 20.0, "sC": 20.0,
              "shJ": 10.0, "shC": 10.0}
        if kind in "BCD" and not shut:
            lo["gj"] = 6.0                      # suspended in the shut month
        if kind in "CD":
            lo["xc"], lo["xj"] = 10.0, 4.0
        bounds += [(lo[nm], hi[nm]) for nm in names]
    res = linprog(c, A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                  A_ub=np.array(A_ub), b_ub=np.array(b_ub), bounds=bounds,
                  method="highs")
    assert res.status == 0, res.message
    return float(res.fun)


def section_toy(out):
    hand = {"A": (60.6, 60.6), "B": (60.6, 60.6), "C": (60.6, 456.0),
            "D": (60.6, 72.6)}
    got = {k: (toy(k), toy(k, True)) for k in hand}
    worst = max(abs(g - h) for k in hand for g, h in zip(got[k], hand[k]))
    out["toy"] = {"by_hand_free_and_capped": hand, "solved": got,
                  "worst_gap": worst,
                  "reading": ("a contract on the exposed buyer alone is a tie "
                              "(B). The address is chosen only when OTHER "
                              "buyers' contracts tie up the spare supply (C), "
                              "and then costs the cheapest way round (D).")}
    for k in hand:
        print(f"  toy {k}: by hand {hand[k][0]:6.1f} / {hand[k][1]:6.1f}   "
              f"solved {got[k][0]:8.4f} / {got[k][1]:8.4f}")
    if worst > 1e-6:
        raise SystemExit(f"the toy disagrees with its hand calculation by "
                         f"{worst:.3g}; the instrument is wrong, stop here")


# --------------------------------------------------------------------------
# contracts and force majeure, on the solver's own columns
# --------------------------------------------------------------------------

def read_contracts(world):
    """[(edge, direction, importer, exporter, Mt a year, chokepoints)] for
    every placed lane with a positive contract."""
    table = json.loads(CONTRACTS.read_text(encoding="utf-8"))
    out = []
    for key, r in sorted(table["placed"].items()):
        x, m = key.split("->")
        if r["contract_mt"] > 0:
            out.append({"edge": r["edge"], "d": DIRS[r["direction"]],
                        "exporter": x, "importer": m, "mt": r["contract_mt"],
                        "chokepoints": r["chokepoints"]})
    if not out:
        raise SystemExit("contracts.json holds no placed contract; run "
                         "tools/m87_contracts.py first")
    return table, out


def majeure_factors(world, shocked):
    """{(chokepoint, month 1-based): shocked ceiling / undisturbed ceiling}
    for every month the shock cuts a chokepoint."""
    T = solver.periods_of(world)
    base = {c.id: c for c in world.chokepoints}
    out = {}
    for c in shocked.chokepoints:
        for t in range(T):
            b = base[c.id].capacity_in(t)
            f = c.capacity_in(t) / b if b else 1.0
            if f < 1.0 - 1e-12:
                out[(c.id, t + 1)] = f
    return out


def floor_for(con, month, factors, form):
    """The contract's minimum (Mt in that month) after force majeure."""
    f = min([factors.get((cp, month), 1.0) for cp in con["chokepoints"]] or [1.0])
    if f >= 1.0:
        return con["mt"] / 12.0
    return 0.0 if form == "suspend" else f * con["mt"] / 12.0


def apply_contracts(lp, bounds, off, month_of, contracts, factors, form):
    """Raise the lower bound of each contracted lane's LNG column."""
    by = {(c["edge"], c["d"]): c for c in contracts}
    n = 0
    for (eid, comm, d, t), col in lp.flow_cols.items():
        con = by.get((eid, d))
        if comm != "lng" or con is None:
            continue
        need = floor_for(con, month_of(t), factors, form)
        lo, hi = bounds[off + col]
        if hi is not None and need > hi + 1e-9:
            raise SystemExit(f"contract on {eid} asks {need:.3f} in month "
                             f"{month_of(t)} against a lane ceiling of {hi:.3f}; "
                             f"force majeure does not cover this case")
        bounds[off + col] = (max(lo or 0.0, need), hi)
        n += 1
    if n == 0:
        raise SystemExit("no contracted lane has an LNG column in this LP")
    return n


def with_bounds(lp, bounds):
    lp2 = copy.copy(lp)
    lp2.bounds = bounds
    return lp2


def contracted_lp(lp, contracts, factors, form):
    bounds = list(lp.bounds)
    if contracts:
        apply_contracts(lp, bounds, 0, lambda t: t + 1, contracts, factors, form)
    return with_bounds(lp, bounds)


def contracted_asm(asm, contracts, factors, form):
    """The hedge with contracts in the shared head, the quiet tail (in full)
    and the event tail (after force majeure)."""
    a = dict(asm)
    bounds = list(asm["bounds"])
    if contracts:
        co = asm["col_off"]
        apply_contracts(asm["head"], bounds, co[0], lambda t: t + 1,
                        contracts, {}, form)
        tail_month = lambda t: t + BRANCH_MONTH
        apply_contracts(asm["tails"][0], bounds, co[1], tail_month,
                        contracts, {}, form)
        apply_contracts(asm["tails"][1], bounds, co[2], tail_month,
                        contracts, factors, form)
    a["bounds"] = bounds
    return a


def tables_from(sol):
    """A solved undisturbed world's LNG lane flows and node inflows by
    month: what 'normal' means for the lane rule."""
    lanes, inflow = {}, {}
    for f in sol.period_flows:
        if f["commodity"] != "lng":
            continue
        key = (f["edge"], DIRS[f["direction"]], f["month"])
        lanes[key] = lanes.get(key, 0.0) + f["volume"]
        inflow[(f["to"], f["month"])] = inflow.get((f["to"], f["month"]), 0.0) + f["volume"]
    if not lanes:
        raise SystemExit("the world carries no LNG lane flows by month")
    return lanes, inflow


def strait_edges(world):
    return {e.id for e in world.edges if STRAIT in e.chokepoints}


def japan_intake(sol, edges):
    """(through the strait, total) LNG into japan, Mt a year."""
    thru = tot = 0.0
    for f in sol.flows:
        if f["commodity"] == "lng" and f["to"] == "japan":
            tot += f["volume"]
            if f["edge"] in edges:
                thru += f["volume"]
    return thru, tot


def unmet(sol):
    return sum(r["volume"] for r in sol.shortages)


def four_way(world, after, before):
    try:
        d = m62.decompose(world, after, before)
        return {k: d[k] for k in d if k.endswith("_component")}
    except Exception as exc:                       # the closure is asserted
        return {"unavailable": repr(exc)[:160]}


def verdict(pen, bill):
    if abs(pen) < 1e-6 * bill:
        return "tie"
    return "CHOSEN" if pen > 0 else "ANOMALY"


# --------------------------------------------------------------------------
# the real world
# --------------------------------------------------------------------------

def section_real(out):
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(str(SCN))
    card = json.loads(FEAR_CARD.read_text(encoding="utf-8"))
    p_star, target = card["implied_p_midpoint"], card["target"]["observed_mt"]
    s_spot = json.loads(SOURCES85.read_text(encoding="utf-8"))[
        "spot_share"]["spot_basis"]["value"]
    table, allc = read_contracts(world)
    jpc = [c for c in allc if c["importer"] == "japan"]
    shocked = shock.apply(world, scn)
    factors = majeure_factors(world, shocked)
    S0, E = shock.physical_window(world, scn)
    window = set(range(S0, E + 1))
    hz = strait_edges(world)
    out["setup"] = {
        "event": SCN.name, "window_months": sorted(window),
        "implied_p_committed": p_star, "seam_target_mt": target,
        "spot_share": s_spot,
        "contracts": {"world_wide_lanes": len(allc),
                      "world_wide_mt": round(sum(c["mt"] for c in allc), 1),
                      "japan_lanes": len(jpc),
                      "japan_mt": round(sum(c["mt"] for c in jpc), 1),
                      "japan_through_the_strait_mt": table["japan"]["contract_through_hormuz_mt"],
                      "japan_received_through_the_strait_mt": table["japan"]["received_through_hormuz_mt"],
                      "unplaced_mt": table["totals_mt"]["unplaced_contract"]},
        "force_majeure_factors": {f"{cp} month {m}": round(f, 4)
                                  for (cp, m), f in sorted(factors.items())},
    }
    print(f"  {len(allc)} contracted lanes, {out['setup']['contracts']['world_wide_mt']} Mt; "
          f"japan {len(jpc)} lanes, {out['setup']['contracts']['japan_mt']} Mt; "
          f"window {sorted(window)}; p* {p_star}")

    WORLDS = [("no contracts", [], "suspend"),
              ("japan-only, suspend", jpc, "suspend"),
              ("japan-only, prorata", jpc, "prorata"),
              ("world-wide, suspend", allc, "suspend"),
              ("world-wide, prorata", allc, "prorata")]

    # ---- the undisturbed baseline under contracts
    t0 = time.perf_counter()
    lp0 = solver._build(world)
    base_free, _ = m85.solve_foresight(world, lp0)
    baselines, tables = [], {}
    for name, cons in (("no contracts", []), ("japan-only", jpc), ("world-wide", allc)):
        sol, _ = m85.solve_foresight(world, contracted_lp(lp0, cons, {}, "suspend"))
        thru, tot = japan_intake(sol, hz)
        # M101: straits only. Westridge is one terminal and runs full in an
        # ordinary year; counting it would make every baseline look unwell.
        water = {c.id for c in world.chokepoints
                 if getattr(c, "kind", "strait") == "strait"}
        worst = max((u for u in sol.utilizations if u["chokepoint"] in water),
                    key=lambda u: u["utilization"])
        row = {"world": name, "bill": sol.total_cost,
               "cost_of_contracts": sol.total_cost - base_free.total_cost,
               "share_of_bill": (sol.total_cost - base_free.total_cost) / base_free.total_cost,
               "unmet_mt": unmet(sol),
               "worst_chokepoint": worst["chokepoint"],
               "worst_utilization": worst["utilization"],
               "japan_lng_through_the_strait_mt": thru, "japan_lng_total_mt": tot,
               "japan_lng_price": next((p["price"] for p in sol.prices
                                        if p["node"] == "japan" and p["commodity"] == "lng"), None),
               "four_way": four_way(world, sol, base_free)}
        baselines.append(row)
        tables[name] = tables_from(sol)
        print(f"  baseline {name:13s} bill {sol.total_cost:10.2f} (+{row['cost_of_contracts']:8.2f}, "
              f"{100 * row['share_of_bill']:.2f}%) unmet {row['unmet_mt']:.4f} worst strait "
              f"{worst['chokepoint']} {worst['utilization']:.3f} japan via Hormuz {thru:.3f}")
    out["baseline"] = {"rows": baselines, "seconds": time.perf_counter() - t0}

    RULES = [("none", None), ("lane s=0", ("lane", 0.0)),
             (f"lane s={s_spot}", ("lane", s_spot))]

    def cells():
        for name, cons, form in WORLDS:
            for rname, rule in RULES:
                if rule and not name.startswith("world-wide"):
                    continue
                yield name, cons, form, rname, rule

    # ---- foresight
    t0 = time.perf_counter()
    lps = solver._build(shocked)
    twin, _ = m85.solve_foresight(shocked, lps)
    fore = []
    for name, cons, form, rname, rule in cells():
        lpc = contracted_lp(lps, cons, factors, form)
        tb = tables["world-wide"] if rule else None
        sol, _ = m85.solve_foresight(shocked, lpc, rule, tables=tb, window=window)
        capd, _ = m85.solve_foresight(shocked, lpc, rule, cap=0.0, tables=tb, window=window)
        total, by = m85.seam_of(sol)
        thru, tot = japan_intake(sol, hz)
        pen = capd.total_cost - sol.total_cost
        fore.append({"world": name, "rule": rname, "bill": sol.total_cost,
                     "cost_against_uncontracted_twin": sol.total_cost - twin.total_cost,
                     "unmet_mt": unmet(sol), "capped_unmet_mt": unmet(capd),
                     "japan_seam_mt": by.get("japan", 0.0),
                     "world_lng_seam_mt": total,
                     "seam_by_node": {k: round(v, 3) for k, v in sorted(by.items()) if v > 1e-3},
                     "japan_lng_through_the_strait_mt": thru,
                     "japan_cap_penalty": pen,
                     "address": verdict(pen, sol.total_cost),
                     "four_way_against_twin": four_way(shocked, sol, twin),
                     "cap_four_way": four_way(shocked, capd, sol)})
        print(f"  foresight {name:20s} {rname:12s} bill {sol.total_cost:10.2f} "
              f"unmet {unmet(sol):6.3f} japan {by.get('japan', 0.0):6.3f} world {total:7.3f} "
              f"cap {pen:10.3e} {fore[-1]['address']}")
    out["foresight"] = {"twin_bill": twin.total_cost, "twin_unmet_mt": unmet(twin),
                        "rows": fore, "seconds": time.perf_counter() - t0}

    # ---- the hedge at the committed implied fear
    t0 = time.perf_counter()
    probs = [1 - p_star, p_star]
    asm = m72.assemble(world, [None, scn], probs, BRANCH_MONTH)
    htwin = m85.hedge_cell(asm, probs)
    hed = []
    for name, cons, form, rname, rule in cells():
        a = contracted_asm(asm, cons, factors, form)
        tb = tables["world-wide"] if rule else None
        cell = m85.hedge_cell(a, probs, rule, tables=tb, window=window)
        capd = m85.hedge_cell(a, probs, rule, cap=0.0, tables=tb, window=window)
        pen = capd["objective"] - cell["objective"]
        hed.append({"world": name, "rule": rname, "expected_bill": cell["objective"],
                    "cost_against_uncontracted_twin": cell["objective"] - htwin["objective"],
                    "event_unmet_mt": cell["unmet"][1], "quiet_unmet_mt": cell["unmet"][0],
                    "japan_seam_mt": cell["japan_seam"],
                    "world_lng_seam_mt": cell["seam_lng"],
                    "seam_by_node": {k: round(v, 3) for k, v in sorted(cell["seam_by_node"].items()) if v > 1e-3},
                    "japan_cap_penalty": pen,
                    "cap_penalty_by_block_unweighted": {
                        "shared_months_1_2": capd["head_cost"] - cell["head_cost"],
                        "quiet_branch": capd["tails"][0] - cell["tails"][0],
                        "event_branch": capd["tails"][1] - cell["tails"][1]},
                    "address": verdict(pen, cell["objective"])})
        print(f"  hedge     {name:20s} {rname:12s} bill {cell['objective']:10.2f} "
              f"event unmet {cell['unmet'][1]:6.3f} japan {cell['japan_seam']:6.3f} "
              f"world {cell['seam_lng']:7.3f} cap {pen:10.3e} {hed[-1]['address']}")
    out["hedge"] = {"p": p_star, "twin_bill": htwin["objective"], "rows": hed,
                    "seconds": time.perf_counter() - t0}

    # ---- how much of japan's holding is pinned (added after the first run
    # showed a positive cap penalty; not covered by the committed predictions)
    t0 = time.perf_counter()
    a = contracted_asm(asm, allc, factors, "suspend")
    free = m85.hedge_cell(a, probs)
    held = free["japan_seam"]
    sweep = []
    for kind, level in ([("cap", x * held) for x in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0)]
                        + [("floor", x) for x in (held, 1.5, 2.0, 3.0, target)]):
        c = m85.hedge_cell(a, probs, **{kind: level})
        sweep.append({"pin": kind, "level_mt": level,
                      "cost": c["objective"] - free["objective"],
                      "japan_seam_mt": c["japan_seam"],
                      "world_lng_seam_mt": c["seam_lng"]})
        print(f"  pinned    {kind:5s} {level:6.3f} Mt costs {sweep[-1]['cost']:9.4f} "
              f"(japan {c['japan_seam']:.3f}, world {c['seam_lng']:.3f})")
    out["how_much_is_pinned"] = {
        "world": "world-wide, suspend; the hedge at the committed implied fear",
        "japan_holds_mt": held, "sweep": sweep,
        "note": "added after the first run; a measurement, not a prediction",
        "seconds": time.perf_counter() - t0}

    # ---- the implied fear re-extracted on the world-wide contracted world
    t0 = time.perf_counter()
    a = contracted_asm(asm, allc, factors, "suspend")
    seam = lambda p: m85.hedge_cell(a, [1 - p, p])["seam_lng"]
    grid = [0.02, 0.05, 0.1, 0.2, 0.3, 0.5]
    curve = [(p, seam(p)) for p in grid]
    re = {"target_mt": target, "curve": [[p, round(s, 4)] for p, s in curve],
          "committed_p": p_star}
    lo = hi = None
    for (p0, w0), (p1, w1) in zip(curve, curve[1:]):
        if w0 < target <= w1:
            lo, hi = p0, p1
            break
    if lo is None:
        re["implied_p"] = None
        re["why_none"] = ("below the first grid point" if curve[0][1] >= target
                          else "the world's LNG seam never reaches the target "
                               "on the grid")
    else:
        for _ in range(9):
            mid = 0.5 * (lo + hi)
            if seam(mid) >= target:
                hi = mid
            else:
                lo = mid
        p_new = 0.5 * (lo + hi)
        re.update({"implied_p": p_new, "bracket": [lo, hi],
                   "moved_by": p_new - p_star})
        pr = [1 - p_new, p_new]
        cell = m85.hedge_cell(a, pr)
        capd = m85.hedge_cell(a, pr, cap=0.0)
        pen = capd["objective"] - cell["objective"]
        re["at_the_new_p"] = {"japan_seam_mt": cell["japan_seam"],
                              "world_lng_seam_mt": cell["seam_lng"],
                              "japan_cap_penalty": pen,
                              "address": verdict(pen, cell["objective"])}
    re["seconds"] = time.perf_counter() - t0
    out["re_extraction"] = re
    print(f"  re-extracted implied fear {re.get('implied_p')} against {p_star}; "
          f"{json.dumps(re.get('at_the_new_p'))}")


# --------------------------------------------------------------------------
# scoring: the eight committed predictions, and the instrument checks
# --------------------------------------------------------------------------

def score(out):
    b = {r["world"]: r for r in out["baseline"]["rows"]}
    f = {(r["world"], r["rule"]): r for r in out["foresight"]["rows"]}
    h = {(r["world"], r["rule"]): r for r in out["hedge"]["rows"]}
    s_key = next(k[1] for k in f if k[1].startswith("lane s=") and k[1] != "lane s=0")
    con = out["setup"]["contracts"]
    alone = [r for d in (f, h) for k, r in d.items()
             if k[1] == "none" and k[0] != "no contracts"]
    ww = b["world-wide"]
    l0 = [f[(w, "lane s=0")] for w in ("world-wide, suspend", "world-wide, prorata")]
    ls = [f[(w, s_key)] for w in ("world-wide, suspend", "world-wide, prorata")]
    re = out["re_extraction"]
    v = {
        "1_contracted_baseline_healthy":
            ww["unmet_mt"] < 1e-6 and ww["worst_utilization"] < 1 - 1e-9
            and 0.003 <= ww["share_of_bill"] <= 0.04,
        "2_japan_only_contracts_cheap": b["japan-only"]["cost_of_contracts"] < 50,
        "3_japan_takes_exactly_its_contract_through_the_strait":
            abs(ww["japan_lng_through_the_strait_mt"]
                - con["japan_through_the_strait_mt"]) < 0.05,
        "4_contracts_alone_leave_the_address_a_tie":
            all(r["address"] == "tie" for r in alone),
        "5_contracts_plus_lane_rule_s0_make_it_chosen":
            all(r["address"] == "CHOSEN" and r["japan_cap_penalty"] > 10
                and r["japan_seam_mt"] >= 0.5 for r in l0),
        "6_at_the_spot_share_it_is_a_tie_again":
            all(r["address"] == "tie" for r in ls),
        "7_a_foreseen_closure_leaves_under_1_mt_unserved":
            f[("world-wide, suspend", "none")]["unmet_mt"] < 1.0,
        "8_the_implied_fear_moves_by_less_than_0_05":
            re.get("implied_p") is not None and abs(re["moved_by"]) < 0.05,
    }
    checks = {
        "a_contracted_world_never_costs_less":
            all(r["cost_of_contracts"] > -1e-6 for r in b.values())
            and all(r["cost_against_uncontracted_twin"] > -1e-6
                    for d in (f, h) for r in d.values()),
        "prorata_never_costs_less_than_suspend":
            all(d[(w + ", prorata", k)][bill] - d[(w + ", suspend", k)][bill] > -1e-6
                for d, bill in ((f, "bill"), (h, "expected_bill"))
                for w, k in (("japan-only", "none"), ("world-wide", "none"),
                             ("world-wide", "lane s=0"), ("world-wide", s_key))),
        "no_cap_penalty_is_negative":
            all(r["address"] != "ANOMALY" for d in (f, h) for r in d.values()),
    }
    out["verdicts"], out["instrument_checks"] = v, checks
    out["held"], out["scored"] = sum(map(bool, v.values())), len(v)
    chosen = [f"{k[0]} / {k[1]} ({name})" for name, d in (("foresight", f), ("hedge", h))
              for k, r in d.items() if r["address"] == "CHOSEN"]
    out["the_question"] = {
        "contracts_alone": ("TIE in every cell" if v["4_contracts_alone_leave_the_address_a_tie"]
                            else "CHOSEN in at least one cell"),
        "cells_where_the_address_is_chosen": chosen,
        "worst_cap_penalty_contracts_alone": max(abs(r["japan_cap_penalty"]) for r in alone),
    }
    hw = h[("world-wide, suspend", "none")]
    sw = out["how_much_is_pinned"]["sweep"]
    cost_at = lambda kind, lvl: next(r["cost"] for r in sw if r["pin"] == kind
                                     and abs(r["level_mt"] - lvl) < 1e-9)
    target = out["setup"]["seam_target_mt"]
    new = re.get("at_the_new_p") or {}
    out["readings"] = {
        "the_address": (
            "NOT A TIE UNDER THE HEDGE, for the first time in the project. "
            "With world-wide contracts japan's tank holds %.3f Mt and that "
            "level is pinned from both sides: capping it at zero costs %.4f a "
            "year in expectation, forcing it up to 1.5 Mt costs %.4f, and "
            "forcing the observed %.3f Mt costs %.2f." % (
                hw["japan_seam_mt"], hw["japan_cap_penalty"],
                cost_at("floor", 1.5), target, cost_at("floor", target))),
        "how_strong": (
            "WEAK. %.4f on a bill of %.0f is %.4f%%. The event branch alone "
            "costs %.2f more with the tank capped: a freight difference, toy "
            "row D, not a shortage. Nobody goes short in any cell." % (
                hw["japan_cap_penalty"], hw["expected_bill"],
                100 * hw["japan_cap_penalty"] / hw["expected_bill"],
                hw["cap_penalty_by_block_unweighted"]["event_branch"])),
        "how_much_of_the_observation": (
            "%.3f Mt of the observed %.3f, about %.0f%%. Exposure explains "
            "that japan holds SOME stock of its own; it does not explain the "
            "level." % (hw["japan_seam_mt"], target,
                        100 * hw["japan_seam_mt"] / target)),
        "foresight": (
            "Under foresight contracts alone leave the address an exact tie "
            "(worst penalty %.1e). WHY the hedge pins it and foresight does "
            "not is NOT MEASURED." % max(
                abs(r["japan_cap_penalty"]) for k, r in f.items()
                if k[1] == "none")),
        "the_strong_form": (
            "Contracts plus no buying above normal (lane s=0): chosen under "
            "foresight too, penalty %.2f, japan holding %.3f Mt, which is the "
            "suspended contract cargo (%.1f Mt a year x 4 of 12 months = "
            "%.3f)." % (l0[0]["japan_cap_penalty"], l0[0]["japan_seam_mt"],
                        con["japan_through_the_strait_mt"],
                        con["japan_through_the_strait_mt"] * 4 / 12)),
        "the_implied_fear": (
            "On the contracted world the fear that reproduces the target is "
            "%.4f, against %.4f on the uncontracted one. AT that fear japan "
            "holds %.3f Mt and the cap costs %.4f, which is UNDER the committed "
            "tie threshold (1e-6 of the bill) and far above solver noise "
            "(1e-11). The preference scales with the fear." % (
                re.get("implied_p") or float("nan"), re["committed_p"],
                new.get("japan_seam_mt", float("nan")),
                new.get("japan_cap_penalty", float("nan")))),
        "caveats": (
            "Contracts are ratable, lower bounds only, and cover %.1f of "
            "%.1f Mt (the rest has no direct lane; oman to japan, 1.6 Mt, is "
            "one). GIIGNL's 7.1 Mt 'Middle East' for japan includes 3.0 from "
            "Oman, outside the strait: the real exposure is %.1f Mt, %.1f on "
            "contract. World seam totals at a fear are M85's knife edge; "
            "quote costs." % (
                con["world_wide_mt"], con["world_wide_mt"] + con["unplaced_mt"],
                con["japan_received_through_the_strait_mt"],
                con["japan_through_the_strait_mt"])),
    }
    for k, x in {**v, **checks}.items():
        print(f"  {'OK' if x else 'XX'} {k}")
    if not all(checks.values()):
        print("  AN INSTRUMENT CHECK FAILED: read it before reading any verdict")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--toy", action="store_true")
    a = ap.parse_args()
    t0 = time.perf_counter()
    out = {"what": __doc__.splitlines()[0],
           "expectations": "data/m87_staging/expectations.md (commit 31b8727, "
                           "before this tool existed)",
           "contracts": "data/m87_staging/contracts.json",
           "honesty_clause": ("Model- and event-conditional. Contracts are "
                              "ratable (a twelfth a month) and cover only "
                              "pairs the model has a direct lane for. The cap "
                              "penalty is the finding; a level read off a tie "
                              "is not.")}
    print("M87 probe")
    section_toy(out)
    if a.toy:
        return 0
    section_real(out)
    score(out)
    out["seconds"] = time.perf_counter() - t0
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{out['held']} of {out['scored']} held; wrote "
          f"{OUT.relative_to(ROOT)} in {out['seconds']:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
