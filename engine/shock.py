"""engine/shock.py — break the world, then read the damage.

    python -m engine.shock scenarios/suez_closed.json
    python -m engine.shock scenarios/suez_closed.json scenarios/hormuz_closed.json
    python -m engine.shock scenarios/suez_closed.json --json
    python -m engine.shock --list

WHAT THIS MODULE IS FOR
M2 solved one world. This one takes that world, applies a scenario, solves
again, and reports the difference: what rerouted, whose delivered costs rose,
who went short, which chokepoint saturates next. Fault injection at planetary
scale — pull a fuse and read the diagnostics.

THE SCENARIO FORMAT
A scenario is a JSON file: a name, a description, and a list of
modifications applied in order. Six operations, four of them named in the
kickoff (§2) and two that are shorthand for the others:

    {"op": "close_edge",        "edge": "iraq__europe_med"}
    {"op": "close_chokepoint",  "chokepoint": "suez"}
    {"op": "close_node",        "node": "iran"}
    {"op": "scale_capacity",    "chokepoint": "hormuz", "factor": 0.23}
    {"op": "scale_capacity",    "edge": "saudi_arabia__oman__pipe", "factor": 0.5}
    {"op": "scale_production",  "node": "ukraine", "commodity": "grain", "factor": 0.5}
    {"op": "scale_demand",      "node": "china", "commodity": "crude_oil", "factor": 1.25}

`close_chokepoint` is `scale_capacity` at factor 0. `close_node` is a total
blockade: every lane touching that node closes, while its production and
demand stay put, so it must feed itself or go short. Omitting `commodity`
on a scale means all of them. Scenarios stack — the CLI takes several files
and applies them in sequence, which is the same thing as one file listing
all their modifications.

CLOSING IS ZERO CAPACITY, NOT DELETION
A closed lane stays in the world with `capacity = 0.0`. It has to: the map
at M4 wants to draw the Suez route greyed out rather than have it vanish,
and the diff wants to say "this lane went from 184 Mt to nothing" rather
than lose the row. `engine/world.py` rightly REJECTS a zero capacity in the
dataset — a curated world should not ship a closed lane — but a scenario is
exactly where a closure belongs.

TWO TRAPS THIS MODULE IS BUILT AROUND

1. `apply()` does NOT re-run the loader's integrity checks. Those checks
   ask "can every consumer be reached from some producer?" and a blockade
   is supposed to make the answer no. Re-validating a shocked world would
   turn every interesting scenario into a crash. The checks belong to the
   dataset; a scenario is allowed to break the world, because that is the
   entire point.

2. The "who got hurt" column does NOT add up to the change in total system
   cost, and it never will. A price is MARGINAL — what one more tonne would
   cost — while the bill is TOTAL. The gap between them is inframarginal
   rent: every tonne delivered more cheaply than the last one. Anyone who
   sums the column and finds it does not match has found economics, not a
   bug, so the report says so out loud.
"""
import argparse
import json
import sys
import time

import numpy as np
from dataclasses import dataclass, field, replace
from heapq import heappop, heappush
from pathlib import Path

from engine import solver
from engine.ranges import Stage, mark_price_ranges, price_range
from engine.solve import (DUAL_EXPLAINER, FORESIGHT_EXPLAINER,
                          RANGE_EXPLAINER, RENT_EXPLAINER, STORE_EXPLAINER,
                          TRANCHE_EXPLAINER)
from engine.world import (Chokepoint, Edge, Node, Store, World,
                          WorldIntegrityError, _value, load)

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORLD = ROOT / "data" / "world.json"
SCENARIO_DIR = ROOT / "scenarios"

EPS = solver.EPS

# The four operations kickoff §2 names, plus two shorthands for the ones a
# human actually wants to write, plus Phase 3's contested strait (M12).
VALID_OPS = ("close_edge", "close_chokepoint", "close_node",
             "scale_capacity", "scale_production", "scale_demand",
             "contest_chokepoint", "authorize_drawdown")

# Operations that cannot CUT total system cost. A scenario built purely
# from these carries the monotonicity guarantee, by one of two arguments:
# the closures and down-scalings SHRINK the feasible set (a smaller
# feasible set cannot hold a cheaper optimum), and a contest RAISES cost
# coefficients (raising a coefficient cannot lower the optimum of a
# minimisation over non-negative variables). `scale_demand` is deliberately
# absent — changing demand changes the problem rather than restricting it,
# and cutting demand legitimately makes the world cheaper.
# `authorize_drawdown` is deliberately absent for the opposite reason to
# `scale_demand`: it RELAXES a bound — a store that could not sit below its
# opening level now may — so it can only make the world cheaper, and a
# scenario carrying one is excused from the monotonicity verdict rather
# than judged by it (M23).
RESTRICTIVE_OPS = ("close_edge", "close_chokepoint", "close_node",
                   "scale_capacity", "scale_production",
                   "contest_chokepoint")


class ScenarioError(Exception):
    """The scenario is not fit to apply. The message says what and where."""


# ===================================================================== #
#  1. THE SCENARIO FORMAT — read it, and refuse it loudly if it is wrong
# ===================================================================== #

def load_scenario(path):
    """Read a scenario file. Raises ScenarioError with a plain-English
    message rather than returning something half-understood."""
    path = Path(path)
    if not path.exists():
        available = sorted(p.name for p in SCENARIO_DIR.glob("*.json"))
        raise ScenarioError(
            f"no scenario file at {path}. Scenarios shipped with the repo: "
            + (", ".join(available) if available else "(none)")
        )
    try:
        scenario = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ScenarioError(f"{path} is not valid JSON: {e}") from e
    if not isinstance(scenario, dict):
        raise ScenarioError(
            f"{path} should contain a JSON object with a 'modifications' "
            f"list, not a {type(scenario).__name__}"
        )
    scenario.setdefault("name", path.stem)
    scenario["source_file"] = str(path)
    return scenario


def _did_you_mean(wanted, candidates, limit=4):
    """A tiny hint for a mistyped id — most shared name-parts first."""
    wanted_parts = set(str(wanted or "").lower().split("_"))
    scored = []
    for c in candidates:
        shared = len(wanted_parts & set(c.lower().split("_")))
        if shared:
            scored.append((-shared, c))
    close = [c for _s, c in sorted(scored)][:limit]
    return f" Did you mean: {', '.join(close)}?" if close else ""


def _factor(mod, where):
    if "factor" not in mod:
        raise ScenarioError(f"{where}: '{mod['op']}' needs a 'factor'")
    try:
        f = float(mod["factor"])
    except (TypeError, ValueError):
        raise ScenarioError(
            f"{where}: factor {mod['factor']!r} is not a number") from None
    if f < 0:
        raise ScenarioError(
            f"{where}: factor {f} is negative. A factor multiplies the "
            "baseline figure, so 0 means gone, 0.5 means halved and 1.5 "
            "means half again as much. Negative production is not a shock, "
            "it is a typo."
        )
    return f


def _period_range(mod, periods, where):
    """Which months a modification applies to (M23).

    Returns (indices, span) where `indices` are 0-based periods and `span`
    is the 1-indexed inclusive [start, end] the file wrote, or None for a
    modification that names no range. Omitting `periods` means the WHOLE
    horizon, which is what every scenario written before the clock existed
    means and why they all keep their meaning unedited.
    """
    spec = mod.get("periods")
    if spec is None:
        return list(range(periods)), None
    if periods < 2:
        raise ScenarioError(
            f"{where}: this modification applies to months {spec}, but this "
            "world has a single period — the period IS the year. A month "
            "range here would read like a timed shock and behave like a "
            "permanent one. Load a world with a clock, or drop 'periods'."
        )
    if (not isinstance(spec, (list, tuple)) or len(spec) != 2):
        raise ScenarioError(
            f"{where}: 'periods' must be [start, end], two 1-indexed months, "
            f"inclusive — got {spec!r}."
        )
    try:
        start, end = int(spec[0]), int(spec[1])
    except (TypeError, ValueError):
        raise ScenarioError(
            f"{where}: 'periods' {spec!r} are not whole months") from None
    if start < 1 or end > periods or start > end:
        raise ScenarioError(
            f"{where}: months {start}-{end} fall outside this world's "
            f"horizon of {periods}. Months are 1-indexed and inclusive, so "
            f"the whole horizon is [1, {periods}]."
        )
    return list(range(start - 1, end)), [start, end]


def _evolve(world, scenario):
    """Work out what a scenario does, month by month.

    Returns (actions, state). `plan()` is the actions; `apply()` needs the
    state as well, so the two can never disagree about what a stacked,
    period-ranged scenario adds up to — there is one implementation and two
    consumers of it.

    Every book below is a LIST OF LENGTH T rather than a single value: a
    modification writes into the months it names and leaves the rest alone.
    A modification naming no months writes into all of them, which is what
    makes a pre-M23 scenario mean exactly what it always meant.
    """
    where = scenario.get("source_file") or scenario.get("name") or "scenario"
    T = solver.periods_of(world)

    version = scenario.get("schema_version", 1)
    if version != 1:
        raise ScenarioError(
            f"{where} has schema_version {version!r}; this engine "
            "understands version 1 only"
        )

    mods = scenario.get("modifications")
    if mods is None:
        raise ScenarioError(
            f"{where} has no 'modifications' list. A scenario is a name and "
            "a list of modifications; check the spelling of that key."
        )
    if not isinstance(mods, list):
        raise ScenarioError(
            f"{where}: 'modifications' must be a list, got "
            f"{type(mods).__name__}"
        )
    if not mods:
        raise ScenarioError(
            f"{where} has an empty 'modifications' list. That would solve "
            "an unshocked world and report 'no impact', which looks exactly "
            "like a scenario that did nothing rather than one that was "
            "never written."
        )

    node_ids = {n.id for n in world.nodes}
    edge_ids = {e.id for e in world.edges}
    cp_ids = {c.id for c in world.chokepoints}

    # Track the running value so stacked modifications report honestly:
    # halving Hormuz twice is a quarter, and the second action should say so.
    # Contest severities ADD for the same reason the halvings compound —
    # stacking means escalation, and addition is what keeps every contest
    # cost-monotone against any starting world.
    #
    # EVERY BOOK READS THE PER-PERIOD VALUE, NOT THE SCALAR. The world
    # handed in may ALREADY be a shocked one carrying a month-by-month
    # schedule — `verify_prices` perturbs a shocked world, and stacking is
    # applying one scenario on top of another — and reading `e.capacity`
    # here would silently reset those months to the baseline. On an
    # unshocked world the two are the same thing, which is why nothing
    # before M23 could tell the difference.
    rng = range(T)
    edge_cap = {e.id: [e.capacity_in(t) for t in rng] for e in world.edges}
    # M13: what each lane still carries, so a per-commodity closure stacks
    # honestly — banning Russian crude twice is one ban, and the second
    # modification should say it changed nothing rather than repeat itself.
    edge_comms = {e.id: [list(e.commodities_in(t)) for t in rng]
                  for e in world.edges}
    cp_cap = {c.id: [c.capacity_in(t) for t in rng]
              for c in world.chokepoints}
    cp_sev = {c.id: [c.severity_in(t) for t in rng]
              for c in world.chokepoints}
    # M30: the books read the BASE values — the scalar-or-override layer
    # UNDER the seasonal profile — because that is the layer scenario state
    # lives in. A shock that halves month 3 halves month 3's base; the
    # profile re-multiplies on top when the solver reads it, so the shocked
    # month stays seasonal instead of the shock silently flattening the
    # calendar (the M23 _evolve trap's seasonal twin). On an unprofiled
    # world base and seasonal values are the same numbers, bit for bit.
    prod = {(n.id, c): [n.production_base_in(c, t) for t in rng]
            for n in world.nodes for c in world.commodities}
    dem = {(n.id, c): [n.consumption_base_in(c, t) for t in rng]
           for n in world.nodes for c in world.commodities}
    # M23: (node, commodity, store label) -> list of (from_period, volume).
    # An authorization is not a quantity that stacks by multiplication; it
    # is a permission that accumulates, so volumes ADD exactly as contest
    # severities do — and any already on the store come along, for the same
    # reason the books above start from the per-period values.
    store_auth = {(n.id, c, st.label): list(st.authorizations)
                  for n in world.nodes for c in world.commodities
                  for st in n.stores_of(c) if st.authorizations}

    actions = []

    def uniform(values):
        return all(v == values[0] for v in values)

    def emit(kind, target, before, after, idx, span, **extra):
        """Record what changed, and drop it if nothing did.

        `was` and `value` describe the FIRST month of the range, which for
        a whole-horizon modification is the whole story and is exactly what
        every pre-M23 consumer reads. Where a range lands on months that
        did not all start from the same value — two stacked ranged
        modifications overlapping — `varied` says so rather than letting
        one number stand for twelve.
        """
        if all(before[t] == after[t] for t in idx):
            return
        rec = {"kind": kind, "target": target,
               "was": before[idx[0]], "value": after[idx[0]]}
        rec.update(extra)
        if span is not None:
            rec["periods"] = list(span)
        if not uniform([before[t] for t in idx]):
            rec["varied"] = True
        actions.append(rec)

    def close_edge(eid, origin, idx, span):
        before = list(edge_cap[eid])
        for t in idx:
            edge_cap[eid][t] = 0.0
        emit("edge_capacity", eid, before, edge_cap[eid], idx, span,
             op=origin)

    def commodities_of(mod, w):
        c = mod.get("commodity")
        if c in (None, "all", "*"):
            return sorted(world.commodities)
        if c not in world.commodities:
            raise ScenarioError(
                f"{w}: unknown commodity {c!r}. This world carries "
                f"{', '.join(sorted(world.commodities))}."
            )
        return [c]

    for i, mod in enumerate(mods, 1):
        w = f"{where}, modification {i}"
        if not isinstance(mod, dict):
            raise ScenarioError(
                f"{w}: each modification must be an object like "
                '{"op": "close_chokepoint", "chokepoint": "suez"}, got '
                f"{mod!r}"
            )
        op = mod.get("op")
        if op not in VALID_OPS:
            raise ScenarioError(
                f"{w}: unknown op {op!r}. Valid ops are "
                f"{', '.join(VALID_OPS)}."
            )
        idx, span = _period_range(mod, T, w)

        # ---- close_edge -------------------------------------------------
        if op == "close_edge":
            eid = mod.get("edge")
            if eid not in edge_ids:
                raise ScenarioError(
                    f"{w}: no lane {eid!r} in this world."
                    + _did_you_mean(eid, sorted(edge_ids)))
            # M13: an optional `commodity` bans ONE cargo from this lane and
            # leaves the rest sailing. Omitted means the whole lane shuts, so
            # every scenario written before M13 keeps its exact meaning. This
            # settles the deferral `russia_sanctioned.json` apologises for in
            # its own notes: a real oil embargo does not stop the wheat.
            comm = mod.get("commodity")
            if comm in (None, "all", "*"):
                close_edge(eid, op, idx, span)
            else:
                if comm not in world.commodities:
                    raise ScenarioError(
                        f"{w}: unknown commodity {comm!r}. This world "
                        f"carries {', '.join(sorted(world.commodities))}."
                    )
                carried_now = edge_comms[eid][idx[0]]
                if comm not in carried_now:
                    carried = carried_now
                    raise ScenarioError(
                        f"{w}: lane {eid!r} does not carry {comm!r}, so "
                        f"closing it to {comm!r} would change nothing while "
                        f"reading like a sanction that bit. This lane "
                        + (f"carries {', '.join(sorted(carried))}."
                           if carried
                           else "already carries nothing at all.")
                    )
                before = [1.0 if comm in edge_comms[eid][t] else 0.0
                          for t in range(T)]
                for t in idx:
                    if comm in edge_comms[eid][t]:
                        edge_comms[eid][t].remove(comm)
                after = [1.0 if comm in edge_comms[eid][t] else 0.0
                         for t in range(T)]
                # `was`/`value` are 1.0/0.0 — carried, then not carried — so
                # the non-event filter above and every numeric consumer of an
                # action keep working without a special case.
                emit("edge_commodity", eid, before, after, idx, span,
                     commodity=comm, op=op)

        # ---- close_chokepoint -------------------------------------------
        elif op == "close_chokepoint":
            cid = mod.get("chokepoint")
            if cid not in cp_ids:
                raise ScenarioError(
                    f"{w}: no chokepoint {cid!r} in this world."
                    + _did_you_mean(cid, sorted(cp_ids)))
            before = list(cp_cap[cid])
            for t in idx:
                cp_cap[cid][t] = 0.0
            emit("chokepoint_capacity", cid, before, cp_cap[cid], idx, span,
                 op=op)

        # ---- close_node: a total blockade -------------------------------
        elif op == "close_node":
            nid = mod.get("node")
            if nid not in node_ids:
                raise ScenarioError(
                    f"{w}: no region {nid!r} in this world."
                    + _did_you_mean(nid, sorted(node_ids)))
            touching = sorted(e.id for e in world.edges
                              if e.frm == nid or e.to == nid)
            if not touching:
                raise ScenarioError(
                    f"{w}: {nid!r} has no lanes to close, so blockading it "
                    "would do nothing")
            for eid in touching:
                close_edge(eid, op, idx, span)

        # ---- scale_capacity: a chokepoint OR a capped lane --------------
        elif op == "scale_capacity":
            f = _factor(mod, w)
            cid, eid = mod.get("chokepoint"), mod.get("edge")
            if (cid is None) == (eid is None):
                raise ScenarioError(
                    f"{w}: scale_capacity needs exactly one of 'chokepoint' "
                    "or 'edge' — a chokepoint ceiling and a lane ceiling are "
                    "different things")
            if cid is not None:
                if cid not in cp_ids:
                    raise ScenarioError(
                        f"{w}: no chokepoint {cid!r} in this world."
                        + _did_you_mean(cid, sorted(cp_ids)))
                before = list(cp_cap[cid])
                for t in idx:
                    cp_cap[cid][t] = cp_cap[cid][t] * f
                emit("chokepoint_capacity", cid, before, cp_cap[cid], idx,
                     span, op=op, factor=f)
            else:
                if eid not in edge_ids:
                    raise ScenarioError(
                        f"{w}: no lane {eid!r} in this world."
                        + _did_you_mean(eid, sorted(edge_ids)))
                if edge_cap[eid][idx[0]] is None:
                    raise ScenarioError(
                        f"{w}: lane {eid!r} is an uncapped sea lane — the "
                        "ocean is not the constraint, the chokepoint is — so "
                        "there is no capacity to scale. Use close_edge to "
                        "shut it, or scale the chokepoint it passes through."
                    )
                before = list(edge_cap[eid])
                for t in idx:
                    edge_cap[eid][t] = edge_cap[eid][t] * f
                emit("edge_capacity", eid, before, edge_cap[eid], idx, span,
                     op=op, factor=f)

        # ---- contest_chokepoint (M12): fear, priced ---------------------
        elif op == "contest_chokepoint":
            cid = mod.get("chokepoint")
            if cid not in cp_ids:
                raise ScenarioError(
                    f"{w}: no chokepoint {cid!r} in this world."
                    + _did_you_mean(cid, sorted(cp_ids)))
            sev = mod.get("severity", 1.0)
            try:
                sev = float(sev)
            except (TypeError, ValueError):
                raise ScenarioError(
                    f"{w}: severity {sev!r} is not a number") from None
            if sev < 0:
                raise ScenarioError(
                    f"{w}: severity {sev} is negative. Severity scales the "
                    "war-risk premium a contested strait charges — 1.0 is "
                    "the sourced 2Q26 Hormuz rate, 0 is peacetime, and a "
                    "NEGATIVE premium would pay ships to sail into a war "
                    "zone, which is a typo, not a scenario."
                )
            if not world.war_risk_premium:
                raise ScenarioError(
                    f"{w}: this world carries no war_risk premium schedule, "
                    "so contesting a chokepoint would change nothing while "
                    "looking like a finding. Hand-built worlds must set "
                    "World.war_risk_premium before they can be contested."
                )
            before = list(cp_sev[cid])
            for t in idx:
                cp_sev[cid][t] = cp_sev[cid][t] + sev
            # The action carries the resulting per-tonne premiums so every
            # consumer of the plan — the CLI report, the console panel —
            # can show real numbers without re-deriving them from the world.
            emit("chokepoint_contest", cid, before, cp_sev[cid], idx, span,
                 op=op, severity=sev,
                 premiums_per_tonne={
                     c: round(world.war_risk_premium.get(c, 0.0)
                              * cp_sev[cid][idx[0]], 4)
                     for c in sorted(world.commodities)})

        # ---- authorize_drawdown (M23): permission to draw a reserve -----
        # The one op that RELAXES rather than restricts, and the only thing
        # that can lower a store's floor. It is an authorization, not an
        # instruction: whether, when and how fast the LP actually draws
        # stays cost minimisation's choice, which is the whole question the
        # backtests put on trial.
        elif op == "authorize_drawdown":
            nid = mod.get("node")
            if nid not in node_ids:
                raise ScenarioError(
                    f"{w}: no region {nid!r} in this world."
                    + _did_you_mean(nid, sorted(node_ids)))
            if T < 2:
                raise ScenarioError(
                    f"{w}: this world has a single period, so no store is "
                    "in the LP at all — there is no second month to carry a "
                    "tonne into. Authorising a drawdown here would read "
                    "like a policy and change nothing. Load a world with a "
                    "clock."
                )
            node = world.node(nid)
            comm = mod.get("commodity")
            if comm not in world.commodities:
                raise ScenarioError(
                    f"{w}: authorize_drawdown needs a 'commodity' this "
                    f"world carries ({', '.join(sorted(world.commodities))}"
                    f"), got {comm!r}. A reserve holds one thing."
                )
            held = node.stores_of(comm)
            if not held:
                raise ScenarioError(
                    f"{w}: {nid!r} holds no {comm} at all, so there is "
                    "nothing to authorise the release of."
                )
            label = mod.get("store")
            labels = [s.label for s in held]
            if label not in labels:
                raise ScenarioError(
                    f"{w}: {nid!r} has no {comm} store called {label!r}. "
                    f"It holds: {', '.join(labels)}. Naming the store is "
                    "required — 'spr' and 'commercial' are different "
                    "barrels under different rules."
                )
            store = held[labels.index(label)]
            if getattr(store, "boundary", "floor") == "cycle" and \
                    getattr(store, "obligation_level", 0.0) <= 0.0:
                # M52 amends the M30 rejection's SCOPE, not its reason: a
                # cycle store with no floor still needs no permission to
                # do its seasonal job. But a cycle store carrying a
                # sourced OBLIGATION now has a floor — the mandate — and
                # a real release IS a temporary suspension of it (what
                # the US and the IEA did in 2022 and 2026), so the op
                # reaches it.
                raise ScenarioError(
                    f"{w}: {label!r} at {nid!r} is a CYCLE store with no "
                    "obligation — working stock whose only rule is to end "
                    "the year at its opening level. It needs no permission "
                    "to draw inside the year, so an authorization aimed at "
                    "it would read like a policy decision and change "
                    "nothing. authorize_drawdown is for stores with a "
                    "FLOOR — curated reserves, or mandated cycle stores."
                )
            vol = _value(mod.get("volume"), f"{w} volume")
            if vol is None or vol <= 0.0:
                raise ScenarioError(
                    f"{w}: volume {mod.get('volume')!r} must be positive — "
                    "it is how many tonnes need not be back in the tank "
                    "when the horizon closes, and it is an INPUT the world "
                    "published in advance, never the drawdown observed "
                    "afterwards."
                )
            releasable = max(store.initial,
                             getattr(store, "obligation_level", 0.0))
            if vol > releasable + EPS:
                raise ScenarioError(
                    f"{w}: authorising {vol:,.4f} Mt against "
                    f"{releasable:,.4f} Mt of releasable floor (the larger "
                    "of the opening stock and the mandated level). A "
                    "government cannot release barrels it does not have, "
                    "nor suspend more mandate than exists."
                )
            frm = mod.get("from", 1)
            try:
                frm = int(frm)
            except (TypeError, ValueError):
                raise ScenarioError(
                    f"{w}: 'from' {mod.get('from')!r} is not a month") from None
            if not (1 <= frm <= T):
                raise ScenarioError(
                    f"{w}: 'from' is month {frm}, outside this world's "
                    f"horizon of {T} months. Months are 1-indexed."
                )
            if span is not None:
                raise ScenarioError(
                    f"{w}: authorize_drawdown takes 'from', not 'periods'. "
                    "The permission is one-sided on purpose — it runs from "
                    "the month it starts to the end of the horizon, because "
                    "forcing a reserve to be refilled by a given month is a "
                    "policy claim no source makes."
                )
            key = (nid, comm, label)
            existing = store_auth.get(key, [])
            was = sum(v for f_, v in existing)
            store_auth[key] = existing + [(frm, vol)]
            now = sum(v for f_, v in store_auth[key])
            actions.append({
                "kind": "store_authorization", "target": nid,
                "commodity": comm, "store": label,
                "was": was, "value": now, "op": op,
                "volume": vol, "from": frm,
                "opening_stock": store.initial,
            })

        # ---- scale_production / scale_demand ----------------------------
        else:
            f = _factor(mod, w)
            nid = mod.get("node")
            if nid not in node_ids:
                raise ScenarioError(
                    f"{w}: no region {nid!r} in this world."
                    + _did_you_mean(nid, sorted(node_ids)))
            book = prod if op == "scale_production" else dem
            kind = "production" if op == "scale_production" else "demand"
            for c in commodities_of(mod, w):
                before = list(book[(nid, c)])
                for t in idx:
                    book[(nid, c)][t] = book[(nid, c)][t] * f
                emit(kind, nid, before, book[(nid, c)], idx, span,
                     commodity=c, op=op, factor=f)

    # Actions that change nothing were already dropped by emit(). What is
    # left is only what a report should print — with one exception kept
    # deliberately: `was` may be None for an uncapped lane being closed,
    # which IS a change.
    state = {"edge_cap": edge_cap, "edge_comms": edge_comms,
             "cp_cap": cp_cap, "cp_sev": cp_sev, "prod": prod, "dem": dem,
             "store_auth": store_auth, "periods": T}
    return actions, state


def plan(world, scenario):
    """Work out exactly what a scenario would change, without changing it.

    Returns a list of concrete actions, each carrying the value BEFORE and
    the value AFTER, so the report can say precisely what happened and the
    caller can see it before committing. This is also where every id is
    checked against the world, so a mistyped chokepoint fails here with a
    helpful message rather than silently doing nothing.

    M23: an action may carry `periods` — the 1-indexed inclusive months it
    applies to. Its absence means the whole horizon, which is what every
    scenario written before the clock existed says.
    """
    return _evolve(world, scenario)[0]


def is_restriction(scenario):
    """True if this scenario can only shrink what the world can do.

    Worth knowing, because the monotonicity invariant applies to exactly
    these: a smaller feasible set cannot hold a cheaper optimum, so total
    system cost must not fall. The report checks it every run — a free
    tripwire on the formulation, armed by every scenario anyone writes.
    """
    for mod in scenario.get("modifications") or []:
        if not isinstance(mod, dict):
            return False
        op = mod.get("op")
        if op not in RESTRICTIVE_OPS:
            return False
        if op in ("scale_capacity", "scale_production"):
            try:
                if float(mod.get("factor", 1.0)) > 1.0:
                    return False
            except (TypeError, ValueError):
                return False
        if op == "contest_chokepoint":
            # Severities are non-negative and stack ADDITIVELY, so any
            # contest can only raise cost coefficients above the baseline's
            # (which is never contested). A negative severity would break
            # that argument; plan() refuses it too, but this function is
            # syntactic and must not claim a guarantee it cannot see.
            try:
                if float(mod.get("severity", 1.0)) < 0.0:
                    return False
            except (TypeError, ValueError):
                return False
    return True


# ===================================================================== #
#  2. apply() — a NEW world, never the one you were given
# ===================================================================== #

def apply(world, scenario):
    """Return a shocked copy of `world`. The original is never touched.

    Purity is not fussiness here: the whole product is a before/after
    comparison, and if apply() edited the baseline in place then the
    "before" half of every comparison would quietly become the "after".

    M23 — A SHOCK THAT VARIES BY MONTH KEEPS THE SCALARS TRUE. Where a
    scenario changes something for the whole horizon, the scalar field is
    set exactly as it always was and no period detail is written, so all
    ten shipped scenarios and every consumer of `edge.capacity` are
    untouched, bit for bit. Where it changes something for SOME months, the
    scalar keeps its baseline value — the lane really is open for most of
    the year — and the exception rides in the `*_by_period` dict beside it,
    which is the only thing the solver reads per period.
    """
    actions, state = _evolve(world, scenario)
    T = state["periods"]

    def settle(values, baseline):
        """(scalar, per-period dict) for one quantity's twelve months."""
        if all(v == values[0] for v in values):
            return values[0], None
        return baseline, {t: values[t] for t in range(T)}

    nodes = []
    for n in world.nodes:
        p, c = dict(n.production), dict(n.consumption)
        p_by, c_by = {}, {}
        for comm in world.commodities:
            scalar, by = settle(state["prod"][(n.id, comm)],
                                n.production.get(comm, 0.0))
            p[comm] = scalar
            for t, v in (by or {}).items():
                p_by.setdefault(t, {})[comm] = v
            scalar, by = settle(state["dem"][(n.id, comm)],
                                n.consumption.get(comm, 0.0))
            c[comm] = scalar
            for t, v in (by or {}).items():
                c_by.setdefault(t, {})[comm] = v
        # M23: an authorised store is a NEW Store carrying the permission,
        # never the baseline's object with a field poked into it — the same
        # purity rule the rest of this function keeps.
        stores = {}
        for comm, held in (n.stores or {}).items():
            stores[comm] = [
                Store(label=st.label, capacity=st.capacity,
                      initial=st.initial, carry_cost=st.carry_cost,
                      loss_rate=st.loss_rate, src=st.src,
                      boundary=getattr(st, "boundary", "floor"),
                      authorizations=tuple(state["store_auth"].get(
                          (n.id, comm, st.label), st.authorizations)),
                      # M94.5: and so does the YEAR's opening, on a world
                      # cut or turned mid-year. Dropped, a floor store froze
                      # whatever it held at the cut (a false 1,800 at M94).
                      year_opening=st.year_opening,
                      # M52: the mandate survives apply() — the Phase 11
                      # review named the four construction sites as the
                      # phase's likeliest silent bug, and this is one
                      obligation=st.obligation,
                      obligation_level=st.obligation_level)
                for st in held]
        # Tranches ride through by reference, like `raw`: read-only data
        # nothing in the engine mutates. They are SHARES of demand, so a
        # scaled demand scales every tranche with it and no op needs to
        # touch them — a bigger appetite, the same willingness to pay (M17).
        # M30: profiles ride through by reference for the same reason — a
        # shock changes the base layer the books track; the season is
        # dataset state and dropping it here would silently deseasonalise
        # every shocked world (the trap the base accessors exist to close).
        nodes.append(Node(id=n.id, name=n.name, xy=tuple(n.xy),
                          production=p, consumption=c,
                          tranches=n.tranches, stores=stores,
                          production_by_period=p_by or None,
                          consumption_by_period=c_by or None,
                          production_profile=n.production_profile,
                          consumption_profile=n.consumption_profile))

    # A banned commodity is REMOVED from the lane's list, which is exactly
    # what the solver reads: the column layout skips any commodity a lane
    # does not carry, so a whole-horizon ban costs the LP its columns rather
    # than pricing them out. No new schema, no new variables, and
    # `world.edges_for(commodity)` stays true for everything downstream. A
    # ban lasting only some months cannot remove the column (the other
    # months need it), so it arrives as a per-period list and the solver
    # bounds those months to zero instead.
    edges = []
    for e in world.edges:
        cap, cap_by = settle(state["edge_cap"][e.id], e.capacity)
        comms = state["edge_comms"][e.id]
        if all(cl == comms[0] for cl in comms):
            comm_list, comm_by = comms[0], None
        else:
            comm_list, comm_by = list(e.commodities), {t: comms[t]
                                                       for t in range(T)}
        edges.append(Edge(id=e.id, frm=e.frm, to=e.to, cost=e.cost,
                          capacity=cap, chokepoints=list(e.chokepoints),
                          commodities=comm_list, mode=e.mode,
                          distance_km=e.distance_km,
                          capacity_by_period=cap_by,
                          commodities_by_period=comm_by))

    # `capacity` is the EFFECTIVE ceiling and a scenario may throttle it.
    # `capacity_real` and `modelled_share` are carried through untouched:
    # a blockade does not change how wide the strait is or what mix of cargo
    # uses it, it changes how much of that ceiling is usable. So after a
    # scale_capacity op the product no longer equals `capacity`, on purpose —
    # the loader's product check runs on the DATASET, not on a shocked world.
    chokepoints = []
    for c in world.chokepoints:
        cap, cap_by = settle(state["cp_cap"][c.id], c.capacity)
        sev, sev_by = settle(state["cp_sev"][c.id], c.contested_severity)
        chokepoints.append(Chokepoint(
            id=c.id, name=c.name, xy=tuple(c.xy), capacity=cap,
            capacity_real=c.capacity_real, modelled_share=c.modelled_share,
            capacity_basis=c.capacity_basis, kind=c.kind, contested_severity=sev,
            capacity_by_period=cap_by, severity_by_period=sev_by))

    warnings = list(world.warnings)
    warnings.append(
        f"scenario {scenario.get('name', '(unnamed)')!r} is applied to this "
        f"world: {len(actions)} change(s). `world.raw` still shows the "
        "UNSHOCKED dataset — it is the provenance record of the curated "
        "figures, not a description of this world's current state."
    )

    # `raw` is shared by reference on purpose. It is the annotated source
    # document — read-only input that nothing in the engine mutates — and
    # deep-copying 400 provenance-tagged quantities per solve would be waste.
    # The premium schedule rides through by reference, like `raw`: it is
    # read-only data nothing in the engine mutates, and the contest op
    # scales it by severity rather than editing it.
    return World(commodities=list(world.commodities), nodes=nodes,
                 edges=edges, chokepoints=chokepoints, raw=world.raw,
                 warnings=warnings,
                 war_risk_premium=world.war_risk_premium,
                 canal_tolls=world.canal_tolls,
                 lane_costs=world.lane_costs,
                 periods=world.periods,
                 calendar_origin=getattr(world, "calendar_origin", None))


# ===================================================================== #
#  3. diff() — the structured delta between two solves
# ===================================================================== #

@dataclass
class Diff:
    """The damage, as data. Never a drawing."""
    total_cost_before: float = 0.0
    total_cost_after: float = 0.0
    total_cost_delta: float = 0.0
    total_cost_pct: float = 0.0
    shortage_before: float = 0.0
    shortage_after: float = 0.0
    flow_changes: list = field(default_factory=list)
    price_changes: list = field(default_factory=list)
    shortage_changes: list = field(default_factory=list)
    # M17: the per-tranche view of the shortage delta, ADDED beside the
    # aggregate `shortage_changes` (which keeps its shape — the sum over
    # tranches — so every existing consumer survives).
    shortage_detail_changes: list = field(default_factory=list)
    chokepoint_changes: list = field(default_factory=list)
    production_changes: list = field(default_factory=list)
    impact: list = field(default_factory=list)
    volume_rerouted: float = 0.0
    freight_delta: float = 0.0
    # M23: the period views, ADDED beside the annual ones, which keep every
    # shape and meaning they had. Present only when both solves ran on the
    # same clock — differencing a three-month world against a twelve-month
    # one month by month would compare March with March and mean nothing,
    # so `periods_comparable` says whether the views below exist.
    periods: int = 1
    periods_comparable: bool = True
    period_flow_changes: list = field(default_factory=list)
    period_price_changes: list = field(default_factory=list)
    period_shortage_changes: list = field(default_factory=list)
    stock_changes: list = field(default_factory=list)

    def impact_for(self, node_id):
        for rec in self.impact:
            if rec["node"] == node_id:
                return rec
        raise KeyError(f"no impact record for {node_id!r}")

    def flow_change(self, edge_id, commodity):
        for rec in self.flow_changes:
            if rec["edge"] == edge_id and rec["commodity"] == commodity:
                return rec
        raise KeyError(f"no flow change for {edge_id!r}/{commodity!r}")

    def price_change(self, node_id, commodity):
        for rec in self.price_changes:
            if rec["node"] == node_id and rec["commodity"] == commodity:
                return rec
        raise KeyError(f"no price change for {node_id!r}/{commodity!r}")

    def chokepoint_change(self, cp_id):
        for rec in self.chokepoint_changes:
            if rec["chokepoint"] == cp_id:
                return rec
        raise KeyError(f"no chokepoint change for {cp_id!r}")

    # ---- M23: reading the timeline off the diff ------------------------
    def _shortage_by_month(self):
        by_month = {}
        for rec in self.period_shortage_changes:
            by_month[rec["month"]] = (by_month.get(rec["month"], 0.0)
                                      + rec["delta"])
        return by_month

    def worst_month(self):
        """The month that went shortest, and by how much. None if no month
        went shorter than it did before."""
        by_month = self._shortage_by_month()
        if not by_month:
            return None
        month = max(by_month, key=lambda m: (by_month[m], -m))
        if by_month[month] <= EPS:
            return None
        return {"month": month, "shortage_delta": by_month[month]}

    def months_in_shortage(self):
        """Which months went shorter than they did before, in order."""
        by_month = self._shortage_by_month()
        return [m for m in sorted(by_month) if by_month[m] > EPS]

    def stocks_drawn(self):
        """GROSS tonnes taken out of the world's tanks beyond what the
        baseline took, summed over every month and every store.

        Gross, not net, and the difference is real: a world with perfect
        foresight may BUILD stock in the cheap months before a shock it
        already knows about and draw it again during, so the months' draws
        can add to more than the tanks actually gave up over the year. For
        "how much lower did the tanks end up", use net_drawdown()."""
        return sum(max(0.0, rec["draw_delta"]) for rec in self.stock_changes)

    def net_drawdown(self):
        """How much lower the world's tanks CLOSED than they did in the
        baseline — the net annual drawdown, which is what a published
        release figure is a statement about and what a stock level series
        measures. Positive means the year ended with less in the tanks."""
        last = max((rec["month"] for rec in self.stock_changes), default=0)
        return sum(rec["closing_before"] - rec["closing_after"]
                   for rec in self.stock_changes if rec["month"] == last)

    def as_dict(self):
        return {
            "total_cost_before": self.total_cost_before,
            "total_cost_after": self.total_cost_after,
            "total_cost_delta": self.total_cost_delta,
            "total_cost_pct": self.total_cost_pct,
            "shortage_before": self.shortage_before,
            "shortage_after": self.shortage_after,
            "volume_rerouted": self.volume_rerouted,
            "freight_delta": self.freight_delta,
            "flow_changes": self.flow_changes,
            "price_changes": self.price_changes,
            "shortage_changes": self.shortage_changes,
            "shortage_detail_changes": self.shortage_detail_changes,
            "chokepoint_changes": self.chokepoint_changes,
            "production_changes": self.production_changes,
            "impact": self.impact,
            "periods": self.periods,
            "periods_comparable": self.periods_comparable,
            "period_flow_changes": self.period_flow_changes,
            "period_price_changes": self.period_price_changes,
            "period_shortage_changes": self.period_shortage_changes,
            "stock_changes": self.stock_changes,
        }


def _flow_index(solution):
    """One record per (lane, commodity). The solver never runs a lane both
    ways for one commodity at optimum — that would pay freight twice — so
    the direction is unambiguous."""
    return {(f["edge"], f["commodity"]): f for f in solution.flows}


def _classify(before, after, reversed_):
    if reversed_:
        return "reversed"
    if before <= EPS < after:
        return "opened"
    if after <= EPS < before:
        return "closed"
    if after > before + EPS:
        return "grew"
    if after < before - EPS:
        return "shrank"
    return "unchanged"


def diff(before, after):
    """The structured delta between two Solutions.

    Everything it needs is already on a Solution — including each node's
    demand, which the solver records alongside every price so that a price
    can never be read without the quantity it applies to.
    """
    d = Diff(
        total_cost_before=before.total_cost,
        total_cost_after=after.total_cost,
        total_cost_delta=after.total_cost - before.total_cost,
        shortage_before=sum(s["volume"] for s in before.shortages),
        shortage_after=sum(s["volume"] for s in after.shortages),
    )
    d.total_cost_pct = (d.total_cost_delta / before.total_cost
                        if abs(before.total_cost) > EPS else 0.0)

    # ---- flows ----------------------------------------------------------
    fb, fa = _flow_index(before), _flow_index(after)
    for key in sorted(set(fb) | set(fa)):
        eid, comm = key
        b, a = fb.get(key), fa.get(key)
        vb = b["volume"] if b else 0.0
        va = a["volume"] if a else 0.0
        rev = bool(b and a and (b["from"], b["to"]) != (a["from"], a["to"]))
        d.flow_changes.append({
            "edge": eid, "commodity": comm,
            "before": vb, "after": va, "delta": va - vb,
            "direction_before": f"{b['from']} -> {b['to']}" if b else None,
            "direction_after": f"{a['from']} -> {a['to']}" if a else None,
            "chokepoints": list((a or b)["chokepoints"]),
            "kind": _classify(vb, va, rev),
            "cost_before": b["cost"] if b else 0.0,
            "cost_after": a["cost"] if a else 0.0,
            "cost_delta": (a["cost"] if a else 0.0) - (b["cost"] if b else 0.0),
        })
    d.volume_rerouted = sum(max(0.0, r["delta"]) for r in d.flow_changes)
    # What the movement actually cost. Tonnage alone overstates a reroute:
    # the hand-estimated distances produce exact ties (australia/canada LNG
    # to china/japan is 16.0 either way), and the solver breaks a tie
    # arbitrarily. Cargo that swaps between two equally cheap routes moves
    # tonnes at a freight change of zero, so this number separates a real
    # reroute from a cosmetic one. Measured: closing a lane that carries
    # NOTHING still shuffles 73.7 Mt at a freight change of 0.0.
    d.freight_delta = sum(r["cost_delta"] for r in d.flow_changes)

    # ---- shortages -------------------------------------------------------
    sb = {(s["node"], s["commodity"]): s["volume"] for s in before.shortages}
    sa = {(s["node"], s["commodity"]): s["volume"] for s in after.shortages}
    for key in sorted(set(sb) | set(sa)):
        vb, va = sb.get(key, 0.0), sa.get(key, 0.0)
        d.shortage_changes.append({
            "node": key[0], "commodity": key[1],
            "before": vb, "after": va, "delta": va - vb,
            "new": vb <= EPS < va,
        })
    short_b = {(s["node"], s["commodity"]): s["before"]
               for s in d.shortage_changes}
    short_a = {(s["node"], s["commodity"]): s["after"]
               for s in d.shortage_changes}

    # ---- shortage detail (M17): which TRANCHE went unserved -------------
    db = {(s["node"], s["commodity"], s["tranche"]): s
          for s in before.shortage_detail}
    da = {(s["node"], s["commodity"], s["tranche"]): s
          for s in after.shortage_detail}
    for key in sorted(set(db) | set(da)):
        b, a = db.get(key), da.get(key)
        vb = b["unmet"] if b else 0.0
        va = a["unmet"] if a else 0.0
        rec = a or b
        d.shortage_detail_changes.append({
            "node": key[0], "commodity": key[1], "tranche": key[2],
            "share": rec["share"], "value": rec["value"],
            "before": vb, "after": va, "delta": va - vb,
            "demand_after": a["demand"] if a else 0.0,
            "served_after": a["served"] if a else 0.0,
        })

    # ---- prices ----------------------------------------------------------
    # A price is only comparable where BOTH solves gave a determinate one.
    # At a node with no demand for a commodity the dual is pinned to a range
    # and the solver returns an arbitrary point in it; subtracting two
    # arbitrary points would manufacture a price change out of nothing.
    pb = {(p["node"], p["commodity"]): p for p in before.prices}
    pa = {(p["node"], p["commodity"]): p for p in after.prices}
    for key in sorted(set(pb) | set(pa)):
        b, a = pb.get(key), pa.get(key)
        comparable = bool(b and a and b["determinate"] and a["determinate"])
        rec = {
            "node": key[0], "commodity": key[1],
            "before": b["price"] if b else None,
            "after": a["price"] if a else None,
            "demand_before": b["demand"] if b else 0.0,
            "demand_after": a["demand"] if a else 0.0,
            "comparable": comparable,
            "delta": None, "pct": None,
            # M94.5: (low, high) where that side's price is a range
            "before_range": price_range(b), "after_range": price_range(a),
        }
        if comparable:
            rec["delta"] = a["price"] - b["price"]
            rec["pct"] = (rec["delta"] / b["price"]
                          if abs(b["price"]) > EPS else None)
        d.price_changes.append(rec)

    # ---- chokepoints ------------------------------------------------------
    ub = {u["chokepoint"]: u for u in before.utilizations}
    ua = {u["chokepoint"]: u for u in after.utilizations}
    for cid in sorted(set(ub) | set(ua)):
        b, a = ub.get(cid), ua.get(cid)
        d.chokepoint_changes.append({
            "chokepoint": cid,
            "name": (a or b)["name"],
            "capacity_before": b["capacity"] if b else None,
            "capacity_after": a["capacity"] if a else None,
            "used_before": b["used"] if b else 0.0,
            "used_after": a["used"] if a else 0.0,
            "utilization_before": b["utilization"] if b else 0.0,
            "utilization_after": a["utilization"] if a else 0.0,
            "rent_before": b["congestion_rent"] if b else 0.0,
            "rent_after": a["congestion_rent"] if a else 0.0,
            "closed": bool(a and (a["capacity"] or 0.0) <= EPS),
            "binding_now": bool(a and a["congestion_rent"] > EPS),
        })

    # ---- production stranded ----------------------------------------------
    # A producer is hurt by not being able to SELL, which no price or
    # shortage figure captures: its wells are fine, its buyers are fine, and
    # the barrels simply cannot get out. Closing Hormuz strands Gulf crude
    # this way, and it is the number the 2026 backtest is scored on.
    qb = {(p["node"], p["commodity"]): p for p in before.production_used}
    qa = {(p["node"], p["commodity"]): p for p in after.production_used}
    for key in sorted(set(qb) | set(qa)):
        b, a = qb.get(key), qa.get(key)
        vb = b["volume"] if b else 0.0
        va = a["volume"] if a else 0.0
        cap = (a or b)["capacity"]
        if abs(va - vb) <= EPS:
            continue
        d.production_changes.append({
            "node": key[0], "commodity": key[1],
            "before": vb, "after": va, "delta": va - vb,
            "capacity": cap,
            "pct": (va - vb) / vb if vb > EPS else None,
            "idle_after": cap - va,
        })

    # ---- who got hurt -----------------------------------------------------
    # extra cost = what this region's CURRENT needs cost it extra, priced at
    # the marginal delivered cost the solver returned. Shortage needs no
    # special case: a node that goes short prices at what its marginal
    # unserved buyer would have paid — the uniform SHORTAGE_PENALTY for
    # untranched demand, the share-weighted tranche values where the demand
    # carries a value structure (M17) — so going short shows up here as a
    # very large number, which is right: it is the worst thing that can
    # happen to you.
    by_node = {}
    for rec in d.price_changes:
        nid, comm = rec["node"], rec["commodity"]
        entry = by_node.setdefault(nid, {
            "node": nid, "extra_cost": 0.0, "by_commodity": [],
            "shortage_before": 0.0, "shortage_after": 0.0,
            "extra_cost_range": None,
        })
        extra = (rec["demand_after"] * rec["delta"]
                 if rec["comparable"] and rec["delta"] is not None else 0.0)
        sbv = short_b.get((nid, comm), 0.0)
        sav = short_a.get((nid, comm), 0.0)
        # M94.5: where a price is a range, so is what it costs this region.
        was, now = rec["before_range"], rec["after_range"]
        extra_range = None
        if rec["comparable"] and (was or now):
            was = was or (rec["before"], rec["before"])
            now = now or (rec["after"], rec["after"])
            extra_range = (rec["demand_after"] * (now[0] - was[1]),
                           rec["demand_after"] * (now[1] - was[0]))
        so_far = entry["extra_cost_range"]
        if extra_range or so_far:
            a = so_far or (entry["extra_cost"],) * 2
            b = extra_range or (extra, extra)
            entry["extra_cost_range"] = (a[0] + b[0], a[1] + b[1])
        entry["extra_cost"] += extra
        entry["shortage_before"] += sbv
        entry["shortage_after"] += sav
        entry["by_commodity"].append({
            "commodity": comm,
            "demand_before": rec["demand_before"],
            "demand_after": rec["demand_after"],
            "price_before": rec["before"], "price_after": rec["after"],
            "price_delta": rec["delta"], "price_pct": rec["pct"],
            "comparable": rec["comparable"], "extra_cost": extra,
            "price_after_range": rec["after_range"],
            "shortage_before": sbv, "shortage_after": sav,
        })

    for entry in by_node.values():
        entry["shortage_delta"] = (entry["shortage_after"]
                                   - entry["shortage_before"])
        hurt = [c for c in entry["by_commodity"]
                if c["comparable"] and c["price_delta"] is not None]
        worst = max(hurt, key=lambda c: c["extra_cost"], default=None)
        entry["worst_commodity"] = worst["commodity"] if worst else None
        entry["worst_price_before"] = worst["price_before"] if worst else None
        entry["worst_price_after"] = worst["price_after"] if worst else None
        entry["worst_price_after_range"] = (worst["price_after_range"]
                                            if worst else None)
        entry["worst_price_pct"] = worst["price_pct"] if worst else None
    d.impact = sorted(by_node.values(),
                      key=lambda e: (-e["extra_cost"], e["node"]))

    # ---- M23: the same deltas, month by month -----------------------------
    # Everything above is the year. These are WHEN it happened, which is the
    # whole reason the world got a clock: "273 Mt goes unmet" and "273 Mt
    # goes unmet, all of it between March and June, while the tanks ran
    # down" are different findings.
    d.periods = getattr(after, "periods", 1)
    d.periods_comparable = (getattr(before, "periods", 1)
                            == getattr(after, "periods", 1))
    if d.periods_comparable:
        pfb = {(f["edge"], f["commodity"], f["month"]): f
               for f in before.period_flows}
        pfa = {(f["edge"], f["commodity"], f["month"]): f
               for f in after.period_flows}
        for key in sorted(set(pfb) | set(pfa)):
            b, a = pfb.get(key), pfa.get(key)
            vb = b["volume"] if b else 0.0
            va = a["volume"] if a else 0.0
            rev = bool(b and a and (b["from"], b["to"]) != (a["from"], a["to"]))
            d.period_flow_changes.append({
                "edge": key[0], "commodity": key[1], "month": key[2],
                "before": vb, "after": va, "delta": va - vb,
                "direction_before": f"{b['from']} -> {b['to']}" if b else None,
                "direction_after": f"{a['from']} -> {a['to']}" if a else None,
                "chokepoints": list((a or b)["chokepoints"]),
                "kind": _classify(vb, va, rev),
                "cost_before": b["cost"] if b else 0.0,
                "cost_after": a["cost"] if a else 0.0,
                "cost_delta": ((a["cost"] if a else 0.0)
                               - (b["cost"] if b else 0.0)),
            })

        psb = {(s["node"], s["commodity"], s["month"]): s["volume"]
               for s in before.period_shortages}
        psa = {(s["node"], s["commodity"], s["month"]): s["volume"]
               for s in after.period_shortages}
        for key in sorted(set(psb) | set(psa)):
            vb, va = psb.get(key, 0.0), psa.get(key, 0.0)
            d.period_shortage_changes.append({
                "node": key[0], "commodity": key[1], "month": key[2],
                "before": vb, "after": va, "delta": va - vb,
                "new": vb <= EPS < va,
            })

        # A month's price is comparable on exactly the same terms an annual
        # one is: both sides determinate, or the subtraction manufactures a
        # change out of two arbitrary points in a range.
        ppb = {(p["node"], p["commodity"], p["month"]): p
               for p in before.period_prices}
        ppa = {(p["node"], p["commodity"], p["month"]): p
               for p in after.period_prices}
        for key in sorted(set(ppb) | set(ppa)):
            b, a = ppb.get(key), ppa.get(key)
            comparable = bool(b and a and b["determinate"] and a["determinate"])
            rec = {"node": key[0], "commodity": key[1], "month": key[2],
                   "before": b["price"] if b else None,
                   "after": a["price"] if a else None,
                   "comparable": comparable, "delta": None, "pct": None,
                   "before_range": price_range(b),
                   "after_range": price_range(a)}
            if comparable:
                rec["delta"] = a["price"] - b["price"]
                rec["pct"] = (rec["delta"] / b["price"]
                              if abs(b["price"]) > EPS else None)
            d.period_price_changes.append(rec)

        # The tanks. `draw_delta` is the one to read: how much MORE came out
        # of this store this month than came out of it in the baseline. In a
        # stationary baseline nothing comes out at all, so it is simply the
        # drawdown — but subtracting keeps it honest against a baseline that
        # moves for its own reasons.
        slb = {(s["node"], s["commodity"], s["store"], s["month"]): s
               for s in before.stock_levels}
        sla = {(s["node"], s["commodity"], s["store"], s["month"]): s
               for s in after.stock_levels}
        for key in sorted(set(slb) | set(sla)):
            b, a = slb.get(key), sla.get(key)
            rec = a or b
            d.stock_changes.append({
                "node": key[0], "commodity": key[1], "store": key[2],
                "month": key[3],
                "closing_before": b["closing"] if b else 0.0,
                "closing_after": a["closing"] if a else 0.0,
                "closing_delta": ((a["closing"] if a else 0.0)
                                  - (b["closing"] if b else 0.0)),
                "draw_before": b["draw"] if b else 0.0,
                "draw_after": a["draw"] if a else 0.0,
                "draw_delta": ((a["draw"] if a else 0.0)
                               - (b["draw"] if b else 0.0)),
                "fill_after": a["fill"] if a else 0.0,
                "capacity": rec["capacity"], "floor_after":
                    a["floor"] if a else 0.0,
            })
    return d


# ===================================================================== #
#  4. An INDEPENDENT check on a price — computed outside the LP
# ===================================================================== #

def cheapest_route(world, destination, commodity, solution=None):
    """Cheapest physical path to `destination` from a producer that still
    has a spare tonne to sell, paying each lane's cost plus the
    transshipment charge at every intermediate stop. Closed lanes and closed
    chokepoints are excluded.

    `solution` is what makes this worth printing. Without it, every producer
    counts as a source — including the destination itself, which produces a
    little and is already selling all of it, so the answer comes back as
    "the cheapest route to europe_med is europe_med, 0.00/t". True, useless,
    and it would read as a claim that Mediterranean crude is free. With the
    solution in hand, only producers below their ceiling are sources, which
    is the same question the dual asks.

    THIS IS NOT A PRICE and must never be shown as one: it still ignores
    congestion. Its only job is to make a dual checkable by hand. If the
    dual matches this number, nothing is queuing and the price is pure
    freight; if the dual is higher, the gap is what congestion adds.

    Returns (cost, [path]) or (None, None) if nothing can reach it — which
    for a spare-capacity search also means every producer is maxed out, and
    the next tonne is worth the shortage penalty rather than any freight.
    """
    closed_cps = {c.id for c in world.chokepoints
                  if c.capacity is not None and c.capacity <= EPS}
    # A CONTESTED chokepoint is open but charges its war-risk premium, so
    # the hand-walk must pay it too — otherwise every contested-world dual
    # would sit above this check by exactly the premium and the gap would
    # be misread as congestion (M12).
    sev = {c.id: c.contested_severity for c in world.chokepoints
           if c.contested_severity > 0.0}
    prem = world.war_risk_premium.get(commodity, 0.0)
    adj = {}
    for e in world.edges:
        if commodity not in e.commodities:
            continue
        if e.capacity is not None and e.capacity <= EPS:
            continue
        if closed_cps & set(e.chokepoints):
            continue
        cost = (solver.lane_cost(world, e, commodity)
                + prem * sum(sev.get(cp, 0.0) for cp in e.chokepoints))
        # M101: and the canal toll, which every tonne through pays.
        cost += solver.lane_toll(world, e, commodity)
        adj.setdefault(e.frm, []).append((e.to, cost))
        adj.setdefault(e.to, []).append((e.frm, cost))

    if solution is None:
        spare = {n.id for n in world.nodes
                 if n.production.get(commodity, 0.0) > EPS}
    else:
        used = {(p["node"], p["commodity"]): p["volume"]
                for p in solution.production_used}
        spare = {n.id for n in world.nodes
                 if n.production.get(commodity, 0.0)
                 - used.get((n.id, commodity), 0.0) > EPS}

    heap, seen = [], set()
    for n in sorted(world.nodes, key=lambda n: n.id):
        if n.id in spare:
            heappush(heap, (0.0, [n.id]))
    while heap:
        dist, path = heappop(heap)
        here = path[-1]
        if here in seen:
            continue
        seen.add(here)
        if here == destination:
            return dist, path
        # Leaving the node you produced at is free; passing THROUGH any
        # other node pays the handling charge, exactly as the LP's internal
        # transit arc does.
        toll = 0.0 if len(path) == 1 else solver.TRANSSHIPMENT_COST
        for nxt, cost in adj.get(here, ()):
            if nxt not in seen:
                heappush(heap, (dist + cost + toll, path + [nxt]))
    return None, None


def verify_prices(world, solution=None, step=0.01, tolerance=1e-4,
                  months=None):
    """Check every price the report would show, by MEASURING it.

    For each determinate price, add `step` more tonnes of that region's
    demand, re-solve, and see what the world's bill actually does. That is
    the definition a price is supposed to satisfy, computed without going
    anywhere near a dual — so it catches any way the duals could be wrong,
    not just the ways anyone has thought of.

    Two things it is built to catch, both found at M3:
      * a price read from too few duals (fixed at M3.5), and
      * a KINK — a demand sitting exactly on a breakpoint, where one more
        tonne and one fewer tonne cost different amounts. There the price is
        not a number at all but a range, and the solver returns an arbitrary
        end of it. Measured on the shipped scenarios: zero kinks. It is a
        real possibility rather than a real problem, and this is how anyone
        writing a new scenario can find out which.

    Costs one solve per determinate price — a couple of seconds on the full
    world — so it is a check you run, not something `solve()` does.

    Returns a record per price: reported, measured_up, measured_down, and
    whether they agree.

    M23 — THE ANNUAL CHECK NEEDED NO CHANGE, FOR THE SECOND TIME. It
    perturbs via `scale_demand`, which with no `periods` range scales every
    month's demand by the same factor; so the tonne it adds arrives in
    each month IN PROPORTION TO THAT MONTH'S DEMAND, which is exactly the
    pro-rata tonne the reported annual price answers. The referee and the
    report ask the same question by construction — the same thing that
    happened at M17 with tranches. (Before M30 the months were always
    uniform and this read "arrives 1/T in each month"; the M30 seasonal
    profiles made the general phrasing load-bearing, and the report's
    annual price became the demand-share-weighted mean to keep the two
    asking the same question. Probed at M29; the referee itself needed no
    change for the THIRD time, because it perturbs multiplicatively at
    the base layer and profiles are multiplicative.)

    `months` adds the per-month check on top: for each month named (or
    "all"), scale ONLY that month's demand and measure what the year's bill
    does. That is the monthly dual's own definition. It is a solve per
    price PER MONTH, so it is exhaustive on a toy world and sampled on the
    real one — which is the caller's choice, not this function's.
    """
    if solution is None:
        solution = solver.solve(world)
    T = solver.periods_of(world)
    if months == "all":
        months = list(range(1, T + 1))
    months = list(months or [])
    for m in months:
        if not (1 <= m <= T):
            raise ScenarioError(
                f"verify_prices was asked about month {m}, outside this "
                f"world's horizon of {T}")

    def measure(nid, comm, dem, span):
        """d(total cost)/d(demand), both ways, by re-solving."""
        costs = {}
        for label, delta in (("up", step), ("down", -step)):
            mod = {"op": "scale_demand", "node": nid, "commodity": comm,
                   "factor": (dem + delta) / dem}
            if span is not None:
                mod["periods"] = span
            bumped = apply(world, {"name": f"verify {nid}",
                                   "modifications": [mod]})
            costs[label] = solver.solve(bumped).total_cost
        return ((costs["up"] - solution.total_cost) / step,
                (solution.total_cost - costs["down"]) / step)

    out = []
    for p in solution.prices:
        if not p["determinate"]:
            continue
        nid, comm, dem = p["node"], p["commodity"], p["demand"]
        up, down = measure(nid, comm, dem, None)
        out.append({
            "node": nid, "commodity": comm, "month": None,
            "reported": p["price"],
            "measured_up": up, "measured_down": down,
            "kink": abs(up - down) > tolerance,
            "agrees": abs(up - p["price"]) <= tolerance,
        })

    by_month = {(p["node"], p["commodity"], p["month"]): p
                for p in solution.period_prices}
    for p in solution.prices:
        if not p["determinate"]:
            continue
        nid, comm = p["node"], p["commodity"]
        for m in months:
            rec = by_month.get((nid, comm, m))
            if rec is None or not rec["determinate"]:
                continue
            # A month's demand is scaled by a factor, so the annual figure
            # to hand `scale_demand` is this month's own share of it.
            dem_annual = world.node(nid).consumption_in(comm, m - 1)
            if dem_annual <= solver.EPS:
                continue
            # One more tonne IN THIS MONTH is `step` tonnes of monthly
            # demand, and the month holds annual/T of it.
            up, down = measure(nid, comm, dem_annual / T,
                               [m, m])
            out.append({
                "node": nid, "commodity": comm, "month": m,
                "reported": rec["price"],
                "measured_up": up, "measured_down": down,
                "kink": abs(up - down) > tolerance,
                "agrees": abs(up - rec["price"]) <= tolerance,
            })
    return out


# ===================================================================== #
#  4.2  AN INDEPENDENT CHECK ON A LOCATION (M61) — the M2 discipline,
#       applied one level up
# ===================================================================== #

def _composed_floor(store):
    """The floor a store carries BEFORE any authorization releases it.

    Exactly the composition `Store.floor_in` performs, read without the
    allowance: a cycle store's floor is its mandate alone, a floor store's
    is its opening level composed by MAX with its mandate. It lives here
    rather than being re-derived per caller so the pin below and the
    headroom arithmetic cannot drift apart.
    """
    if getattr(store, "boundary", "floor") == "cycle":
        return store.obligation_level
    return max(store.opening_of_year(), store.obligation_level)


def _pin_store(world, node_id, commodity, label, level, through):
    """A copy of `world` where one store must hold at least `level` in
    months 1..`through`, and is back on its own floor from `through` + 1.

    THIS IS A RESTRICTION AND NOTHING ELSE, which took two goes to get
    right. It is built from shipped mechanisms so that it measures this
    model rather than a new one (M26's instrumentation-not-vocabulary
    rule): M52's `obligation_level` is a floor in every period, and an
    `authorize_drawdown` entry releases that floor from its `from` month
    onward. Setting the obligation to `level` and releasing the ADDED part
    from `through` + 1 floors the store at `level` through the window and
    leaves the rest of the year exactly as it was.

    THE RELEASE IS COMPUTED FROM THE COMPOSED FLOOR, NOT FROM THE
    OBLIGATION. M60's hand-built pin released `level - obligation_level`,
    which is right for a cycle store (whose floor IS its obligation) and
    wrong for a floor store with a positive opening level: it hands back
    more than it took, and the store then spends months `through`+1..T
    BELOW its curated opening. Measured on the US SPR, the naive pin
    priced that question at **-1,068.51** — a restriction making the world
    a thousand units cheaper. A pin cannot do that, so the number could
    only be the instrument; it is the same shape as the mandate-suspension
    bug M60 caught on korea, one step further out. The corrected pin
    prices the same question at +7.54.

    An authorization already inside the window would make the pin weaker
    than the level it names, so it RAISES rather than quietly measuring
    something else. Every shipped release starts at month 3, so no shipped
    scenario reaches that.
    """
    if through < 1:
        raise ScenarioError(
            "a location pin has to hold through at least month 1, not "
            f"month {through}")
    found = []

    def fresh(store):
        for frm, _vol in store.authorizations:
            if frm <= through:
                raise ScenarioError(
                    f"{node_id}/{commodity}/{label} is already authorised "
                    f"to draw from month {frm}, inside the pin's window of "
                    f"months 1-{through}. The pin would then be weaker "
                    "than the level it names, so it is refused rather than "
                    f"measured — pin through month {frm - 1} or earlier.")
        nat = _composed_floor(store)
        pinned = max(level, nat)
        found.append(pinned)
        return replace(
            store, obligation_level=pinned,
            authorizations=tuple(store.authorizations)
            + ((through + 1, pinned - nat),))

    def rebuilt(n):
        if n.id != node_id or not n.stores or commodity not in n.stores:
            return n
        stores = dict(n.stores)
        stores[commodity] = [fresh(s) if s.label == label else s
                             for s in stores[commodity]]
        return replace(n, stores=stores)

    out = replace(world, nodes=[rebuilt(n) for n in world.nodes])
    if not found:
        raise ScenarioError(
            f"no store {label!r} for {commodity!r} at {node_id!r} to pin")
    return out


def verify_locations(world, solution=None, through=1, step_share=0.05,
                     min_step=1e-3, tolerance=1e-6, bisect=0):
    """Ask of every store: is the level it holds a RESULT, or a TIE?

    M2 gave every price a `determinate` flag because a dual at a node with
    no demand is pinned only to a range, and printing HiGHS's arbitrary
    point in that range as a price is the plausible-but-wrong number this
    project keeps almost producing. M60 found the identical error one
    level up, in a published FINDING rather than in a number on screen:
    M40 and M48 reported that the world's precaution sits in whichever
    tank is cheapest, and the measurement says the planner is indifferent
    across the whole range that matters. The sentence was describing
    M3.5's squared-index tie-break. So a location gets the same discipline
    a price has — with the difference that a price's cheap flag asks a
    structural question, and this one is MEASURED.

    THE QUESTION, in one line: how much can this tank be FORCED to hold
    through month `through`, and does forcing it cost anything?

      * `held_floor` is the largest constant level the solved path already
        clears over the window — the MINIMUM of its closing levels, not
        one month's level, because a pin is a floor in every month of the
        window. Comparing a pin against a single month reads a pin the
        path never satisfied as a saving (measured: the US SPR holds 74.18
        at the seam over a month-1 level of 63.30),
      * `penalty` is what one more `step` of holding costs,
      * `basis` says WHAT KIND of answer that is, the way a chokepoint's
        `capacity_basis` does:
          "physics" — there is no room to hold more (capacity IS the
                      store's own floor, or the path already sits at the
                      ceiling). The level is FORCED. 20 of the real
                      world's 35 stores are here, because M24 set capacity
                      equal to the opening level wherever no tank size was
                      published — so most of this world's stock levels
                      were never a choice at all,
          "cost"    — there is room and using it costs money. The level is
                      an economic result and may be quoted as one,
          "tie"     — there is room and using it is FREE. The level is the
                      tie-break's, and nothing about the planner's
                      preferences may be read off it.
      * `determinate` is `basis != "tie"`.

    A NEGATIVE PENALTY RAISES. A pin is a restriction, and restricting the
    network can never reduce total system cost — the monotonicity
    invariant CLAUDE.md states as "if that test fires, the model is
    broken, full stop". Inside an instrument it means the instrument, and
    it is what caught both this pin's bug and M60's. It is never reported
    as a saving.

    COST: one solve per store WITH HEADROOM and none for the rest — 15
    solves on the real world, so it is cheap enough to run on a scenario
    before believing what its stock table says. `bisect` adds the depth
    measurement, and only on the ties: the largest level the store can be
    forced to for nothing, bisected in that many steps (12 puts the edge
    inside capacity/4096). That is the number M60 bisected by hand for
    japan — 5.984 Mt against an observed 4.803 — and this reproduces it.

    Returns a record per store, the `physics` ones included: a flag whose
    denominator nobody can see is the failure this instrument exists to
    stop.
    """
    if solution is None:
        solution = solver.solve(world)
    T = solver.periods_of(world)
    if not 1 <= through <= T:
        raise ScenarioError(
            f"verify_locations was asked to pin through month {through}, "
            f"outside this world's horizon of {T}")
    # THE REFERENCE AND THE PIN MUST BE THE SAME QUESTION. The penalty is
    # `solver.solve(pinned).total_cost - solution.total_cost`, so a
    # Solution built by solve_hedged (whose total is an EXPECTED value
    # over branches) or solve_surprise (a stitched one) would be
    # differenced against a plain foresight solve — two different
    # questions, with a penalty that means nothing and can come back
    # negative for a reason that is not a bug. Refused rather than
    # measured. A hedged world's locations can still be read, with an
    # all-year floor and the carry decomposed; `tools/m62_ownership.py`
    # does exactly that, and says why it has to.
    if getattr(solution, "branches", None) is not None:
        raise ScenarioError(
            "verify_locations was handed a HEDGED solution, whose total "
            "cost is an expected value over branches. Pinning re-solves "
            "with plain foresight, so the penalty would difference two "
            "different questions. Measure the foresight world, or use an "
            "all-year floor and decompose the carry (see "
            "tools/m62_ownership.py).")
    if getattr(solution, "announced", None) is not None:
        raise ScenarioError(
            "verify_locations was handed a SURPRISE solution (announced="
            f"{solution.announced}), whose total cost is a stitched one. "
            "Pinning re-solves with plain foresight, so the penalty would "
            "difference two different questions.")
    reference = solution.total_cost

    def price_of(nid, comm, label, level):
        """What forcing `level` through the window costs. None if the
        physics refuses it — a free region can end in a tank's fill rate
        rather than in cost (M60: japan's full 8.391 Mt is unreachable in
        month 1 at any price)."""
        try:
            pinned = solver.solve(
                _pin_store(world, nid, comm, label, level, through))
        except solver.SolverError:
            return None
        gap = pinned.total_cost - reference
        if gap < -abs(tolerance):
            raise ScenarioError(
                f"pinning {nid}/{comm}/{label} at {level:,.4f} Mt made the "
                f"world {-gap:,.4f} CHEAPER. A pin is a restriction and a "
                "restriction cannot reduce total system cost, so that is "
                "the instrument and not a finding — check that the release "
                "restores the store's composed floor and nothing more.")
        return gap

    out = []
    for node in world.nodes:
        for comm, stores in sorted((node.stores or {}).items()):
            for st in stores:
                nat = _composed_floor(st)
                headroom = st.capacity - nat
                path = solution.stock_curve(node.id, comm, st.label)
                window = path[:through] or [nat]
                held = min(window)
                rec = {
                    "node": node.id, "commodity": comm, "store": st.label,
                    "boundary": getattr(st, "boundary", "floor"),
                    "through": through, "capacity": st.capacity,
                    "natural_floor": nat, "headroom": headroom,
                    "held_floor": held,
                    "held_path": [round(v, 6) for v in window],
                    "step": None, "penalty": None,
                }
                room = min(headroom, st.capacity - held)
                if room <= max(min_step, abs(tolerance)):
                    rec.update(
                        determinate=True, basis="physics",
                        why=("capacity IS this store's floor — it cannot "
                             "hold more in any month"
                             if headroom <= min_step else
                             "the solved path already sits at capacity "
                             "through the window"))
                    out.append(rec)
                    continue
                step = max(min_step, step_share * headroom)
                level = min(st.capacity, held + step)
                rec["step"] = level - held
                gap = price_of(node.id, comm, st.label, level)
                tie = gap is not None and gap <= tolerance
                rec["penalty"] = gap
                rec.update(
                    determinate=not tie,
                    basis="tie" if tie else "cost",
                    why=("infeasible at that level — the physics, not the "
                         "cost, is what stops it" if gap is None else
                         f"holding {rec['step']:,.4f} Mt more is FREE, so "
                         "this level is the tie-break's, not a result"
                         if tie else
                         f"holding {rec['step']:,.4f} Mt more costs "
                         f"{gap:,.6f}"))
                if tie and bisect:
                    lo, hi = held, st.capacity
                    top = price_of(node.id, comm, st.label, hi)
                    if top is not None and top <= tolerance:
                        lo = hi
                    else:
                        for _ in range(bisect):
                            mid = (lo + hi) / 2
                            gap2 = price_of(node.id, comm, st.label, mid)
                            if gap2 is not None and gap2 <= tolerance:
                                lo = mid
                            else:
                                hi = mid
                    rec["free_to"] = lo
                    rec["free_slack"] = lo - held
                    rec["costs_from"] = hi if hi > lo else None
                    rec["resolution"] = (st.capacity - held) / 2 ** bisect
                out.append(rec)
    return out

# ===================================================================== #
#  4.5  THE SURPRISE (M35) — the same shock under less knowledge
# ===================================================================== #

def _shift_origin(origin, months):
    """'YYYY-MM' advanced by `months`, or None passed through."""
    if not origin:
        return origin
    y, m = int(origin[:4]), int(origin[5:7])
    m0 = (m - 1) + months
    return f"{y + m0 // 12:04d}-{m0 % 12 + 1:02d}"


def _remaining_world(world, announced, seam_levels):
    """The horizon from month `announced` on, as its own World (M35).

    THE REPRESENTATION RULE, probed at M34 to 0.0e+00: with T' = T-a+1
    periods, every ANNUAL RATE is scaled by T'/T so that each remaining
    month's quantity is numerically identical to the full LP's
    (annual*(T'/T)*w/T' == annual*w/T). Levels — store capacities and
    openings — are NOT rates and are not scaled. A store opens at the
    SEAM level the believed path left behind, its per-period carry and
    retain are preserved exactly (carry scales with the rate rule;
    loss_rate compounds, so l' = 1-(1-l)**(T'/T)), and `year_opening`
    carries the ORIGINAL opening so the cycle rule's closing bound and
    the floor rule's floor keep their YEAR-scale meaning across the
    seam. Profiles are sliced without rescaling (their mean-1 convention
    deliberately does not hold here — this world is built
    programmatically and never touches the loader). Period-ranged
    scenario state and authorizations are re-based by -(a-1).
    Instrumentation for solve_surprise, never a thing a dataset says."""
    T = solver.periods_of(world)
    a = announced
    Tp = T - a + 1
    scale = Tp / T

    def rekey(by_period, scaled):
        if by_period is None:
            return None
        out = {}
        for t, v in by_period.items():
            if t < a - 1:
                continue
            if not scaled or v is None:
                out[t - (a - 1)] = v
            elif isinstance(v, dict):
                out[t - (a - 1)] = {k: x * scale for k, x in v.items()}
            elif isinstance(v, list):
                out[t - (a - 1)] = list(v)
            else:
                out[t - (a - 1)] = v * scale
        return out or None

    nodes = []
    for n in world.nodes:
        stores = {}
        for comm, held in (n.stores or {}).items():
            copies = []
            for st in held:
                seam = seam_levels.get((n.id, comm, st.label))
                if seam is None:
                    seam = st.initial
                copies.append(Store(
                    label=st.label, capacity=st.capacity, initial=seam,
                    carry_cost=st.carry_cost * scale,
                    loss_rate=1.0 - (1.0 - st.loss_rate) ** scale,
                    src=st.src, boundary=st.boundary,
                    year_opening=st.opening_of_year(),
                    authorizations=tuple(
                        (max(1, frm - (a - 1)), vol)
                        for frm, vol in st.authorizations),
                    # M52: the mandate is a LEVEL in Mt (year-scale, like
                    # `initial` and the floors), so it crosses the seam
                    # UNSCALED — construction site two of four
                    obligation=st.obligation,
                    obligation_level=st.obligation_level,
                ))
            stores[comm] = copies
        nodes.append(Node(
            id=n.id, name=n.name, xy=tuple(n.xy),
            production={c: v * scale for c, v in n.production.items()},
            consumption={c: v * scale for c, v in n.consumption.items()},
            tranches=n.tranches, stores=stores,
            production_by_period=rekey(n.production_by_period, True),
            consumption_by_period=rekey(n.consumption_by_period, True),
            production_profile={c: list(p[a - 1:]) for c, p in
                                (n.production_profile or {}).items()},
            consumption_profile={c: list(p[a - 1:]) for c, p in
                                 (n.consumption_profile or {}).items()},
        ))

    edges = []
    for e in world.edges:
        edges.append(Edge(
            id=e.id, frm=e.frm, to=e.to, cost=e.cost,
            capacity=None if e.capacity is None else e.capacity * scale,
            chokepoints=list(e.chokepoints),
            commodities=list(e.commodities), mode=e.mode,
            distance_km=e.distance_km,
            capacity_by_period=rekey(e.capacity_by_period, True),
            commodities_by_period=rekey(e.commodities_by_period, False),
        ))

    chokepoints = []
    for c in world.chokepoints:
        chokepoints.append(Chokepoint(
            id=c.id, name=c.name, xy=tuple(c.xy),
            capacity=c.capacity * scale,
            capacity_real=c.capacity_real,
            modelled_share=c.modelled_share,
            capacity_basis=c.capacity_basis, kind=c.kind,
            contested_severity=c.contested_severity,
            capacity_by_period=rekey(c.capacity_by_period, True),
            severity_by_period=rekey(c.severity_by_period, False),
        ))

    return World(commodities=list(world.commodities), nodes=nodes,
                 edges=edges, chokepoints=chokepoints, raw=world.raw,
                 warnings=["remaining-horizon world built by "
                           "solve_surprise — instrumentation, never a "
                           "dataset"],
                 war_risk_premium=world.war_risk_premium,
                 canal_tolls=world.canal_tolls,
                 lane_costs=world.lane_costs, periods=Tp,
                 calendar_origin=_shift_origin(
                     getattr(world, "calendar_origin", None), a - 1))


def first_physical_month(world, scenario):
    """The earliest month any PHYSICAL change bites. Authorizations are
    news, not physics — a release can be part of the same announcement —
    so they do not count."""
    T = solver.periods_of(world)
    first = None
    for act in plan(world, scenario):
        if act["kind"] == "store_authorization":
            continue
        start = act.get("periods", [1, T])[0]
        first = start if first is None else min(first, start)
    return first


def solve_surprise(world, scenario, announced):
    """The same scenario, solved under LESS knowledge (M35, probed at
    M34 before a line of this existed).

    THE INFORMATION SPLIT the whole mode rests on: the CALENDAR is known
    to everyone — harvests and winters are what a calendar is — but the
    SHOCK is not. The world plans optimally against the seasonal year it
    believes in (stage 1: the baseline solve), commits those months, and
    learns the WHOLE truth — the shock, its duration, any authorization
    — at month `announced`. From there it re-plans optimally (stage 2: a
    remaining-horizon solve on the shocked world, every store opening at
    the level the believed path left behind). Both stages are pure cost
    minimisation; only the information set changes. No hand-written
    policy rule anywhere — the M23 rejection of myopic solves honoured.

    Two theorems fall out of the construction, and the invariants suite
    arms them on every scenario: the stitched plan is feasible for the
    full-foresight LP, so surprise can NEVER be cheaper than foresight;
    and earlier news never hurts (cost is monotone in `announced`). Two
    reductions are pinned: `announced=1` IS perfect foresight (this
    function literally returns the ordinary solve), and a scenario that
    changes nothing physical reproduces the baseline within tie-break
    tolerance (perfect-foresight plans are time-consistent).

    PRICES on a stitched Solution are STAGE-LOCAL duals. A month
    committed before the announcement carries the BELIEVED plan's dual,
    marked `pre_announcement: True` on its period_prices record — the
    realized marginal cost of such a month additionally moves the seam
    stock the tail inherits, and M34 measured that seam term to be
    exactly as vertex-unstable as the classic kinks, so it is labelled
    rather than 'corrected'. Post-announcement months' duals ARE the
    derivative (probed to 3e-08 in determinate regimes; the old kink
    kinds survive the stitch unchanged and perturb-and-resolve remains
    the referee at vertices).

    The believed stage is the BASELINE — and the periodic-baseline
    invariant (no month short) is what guarantees every stitched
    shortage lives in the tail, which the tranche bookkeeping below
    relies on and asserts."""
    T = solver.periods_of(world)
    where = scenario.get("name") or "scenario"
    if T < 2:
        raise ScenarioError(
            f"{where}: this world has a single period, so there is no "
            "month for news to arrive in — a surprise needs a clock. "
            "Load a world with periods >= 2.")
    try:
        a = int(announced)
    except (TypeError, ValueError):
        raise ScenarioError(
            f"announced={announced!r} is not a month") from None
    s = first_physical_month(world, scenario)
    if s is None:
        s = T
    if not (1 <= a <= s):
        raise ScenarioError(
            f"{where}: announced month {a} is outside [1, {s}]. The "
            f"first month this scenario physically changes is {s}, and "
            "the physics binds whether or not anyone knows about it — a "
            "shock discovered AFTER it starts would need the believed "
            "world to carry constraints it does not believe in "
            "(discovery lags are out of scope, per the Phase 7 spec). "
            "announced=1 is full warning, which IS perfect foresight.")

    if a == 1:
        sol = solver.solve(apply(world, scenario))
        sol.announced = 1
        return sol

    base = solver.solve(world)
    seam = {(r["node"], r["commodity"], r["store"]): r["closing"]
            for r in base.stock_levels if r["month"] == a - 1}
    shocked = apply(world, scenario)
    tail_world = _remaining_world(shocked, a, seam)
    tail = solver.solve(tail_world)

    def re_month(records):
        out = []
        for r in records:
            r2 = dict(r)
            r2["month"] = r["month"] + (a - 1)
            out.append(r2)
        return out

    head = lambda records: [dict(r) for r in records if r["month"] < a]

    period_flows = head(base.period_flows) + re_month(tail.period_flows)
    period_shortages = (head(base.period_shortages)
                        + re_month(tail.period_shortages))
    period_production = (head(base.period_production)
                         + re_month(tail.period_production))
    period_utils = (head(base.period_utilizations)
                    + re_month(tail.period_utilizations))
    stock_levels = head(base.stock_levels) + re_month(tail.stock_levels)

    period_prices = []
    for r in head(base.period_prices):
        r["pre_announcement"] = True
        period_prices.append(r)
    for r in re_month(tail.period_prices):
        r["pre_announcement"] = False
        period_prices.append(r)

    # annual aggregates, rebuilt from the stitched months under the
    # standing conversion rule: quantities SUM, prices demand-share-mean
    flows_agg = {}
    for f in period_flows:
        key = (f["edge"], f["commodity"], f["direction"])
        rec = flows_agg.setdefault(key, {
            "edge": f["edge"], "commodity": f["commodity"],
            "volume": 0.0, "from": f["from"], "to": f["to"],
            "direction": f["direction"],
            "chokepoints": list(f["chokepoints"]), "cost": 0.0})
        rec["volume"] += f["volume"]
        rec["cost"] += f["cost"]
    flows = [rec for _, rec in sorted(flows_agg.items())
             if rec["volume"] > solver.EPS]

    short_agg = {}
    for r in period_shortages:
        key = (r["node"], r["commodity"])
        short_agg[key] = short_agg.get(key, 0.0) + r["volume"]
    shortages = [{"node": n, "commodity": c, "volume": v}
                 for (n, c), v in sorted(short_agg.items())
                 if v > solver.EPS]

    head_short = sum(r["volume"] for r in base.period_shortages
                     if r["month"] < a)
    assert head_short <= solver.EPS, (
        "the believed baseline goes short before the announcement — the "
        "periodic-baseline invariant this stitch relies on has broken")

    prod_agg = {}
    for r in period_production:
        key = (r["node"], r["commodity"])
        rec = prod_agg.setdefault(key, {"volume": 0.0, "capacity": 0.0})
        rec["volume"] += r["volume"]
    for (nid, c), rec in prod_agg.items():
        n_before = world.node(nid)
        n_after = shocked.node(nid)
        rec["capacity"] = (
            sum(n_before.production_in(c, t) / T for t in range(a - 1))
            + sum(n_after.production_in(c, t) / T for t in range(a - 1, T)))
    production_used = [{"node": n, "commodity": c, **rec}
                       for (n, c), rec in sorted(prod_agg.items())
                       if rec["volume"] > solver.EPS]

    prices, duals = [], []
    by_nc = {}
    for r in period_prices:
        by_nc.setdefault((r["node"], r["commodity"]), []).append(r)
    for (nid, c), rows in sorted(by_nc.items()):
        rows.sort(key=lambda r: r["month"])
        dems = [r["demand"] for r in rows]
        total = sum(dems)
        if total > solver.EPS and any(d != dems[0] for d in dems):
            wts = [d / total for d in dems]
        else:
            wts = [1.0 / T] * len(rows)
        value = sum(w * r["dual"] for w, r in zip(wts, rows))
        bound = sum(w * r["shortage_bound_dual"]
                    for w, r in zip(wts, rows))
        short = short_agg.get((nid, c), 0.0)
        duals.append({"node": nid, "commodity": c, "value": value,
                      "shortage_bound": bound})
        prices.append({
            "node": nid, "commodity": c, "price": value + bound,
            "dual": value, "shortage_bound_dual": bound,
            "demand": total,
            "determinate": all(r["determinate"] for r in rows),
            "cut_off": total > solver.EPS and short >= total - solver.EPS})

    # tranche detail: every stitched shortage lives in the tail (asserted
    # above), so the tail's rows are the year's rows once their demand is
    # re-based to the full year and their bound duals re-weighted from
    # tail-demand shares to full-year shares (a scalar per (node,
    # commodity): tail demand / full demand).
    shortage_detail = []
    for r in tail.shortage_detail:
        rows = by_nc.get((r["node"], r["commodity"]), [])
        full_dem = sum(x["demand"] for x in rows)
        tail_dem = sum(x["demand"] for x in rows if x["month"] >= a)
        factor = (tail_dem / full_dem) if full_dem > solver.EPS else 1.0
        demand_full = (r["demand"] / factor) if factor > 0 else r["demand"]
        shortage_detail.append({
            **r, "demand": demand_full,
            "served": max(0.0, demand_full - r["unmet"]),
            "bound_dual": r["bound_dual"] * factor,
        })

    util_agg = {}
    for r in period_utils:
        rec = util_agg.setdefault(r["chokepoint"], {
            "chokepoint": r["chokepoint"], "name": r["name"],
            "used": 0.0, "capacity": 0.0, "congestion_rent": 0.0})
        rec["used"] += r["used"]
        rec["capacity"] += r["capacity"]
        rec["congestion_rent"] += r["congestion_rent"] / T
    utilizations = []
    for _, rec in sorted(util_agg.items()):
        rec["utilization"] = (rec["used"] / rec["capacity"]
                              if rec["capacity"] else 0.0)
        utilizations.append(rec)

    committed_cost = sum(base.period_costs[: a - 1])
    carry_by_store = {(n.id, comm, st.label): st.carry_cost
                      for n in world.nodes
                      for comm, held in (n.stores or {}).items()
                      for st in held}
    committed_carry = sum(
        r["closing"] * carry_by_store[(r["node"], r["commodity"],
                                       r["store"])] / T
        for r in base.stock_levels if r["month"] < a)

    return solver.Solution(
        total_cost=committed_cost + tail.total_cost,
        flows=flows,
        shortages=shortages,
        prices=prices,
        duals=duals,
        utilizations=utilizations,
        production_used=production_used,
        shortage_detail=shortage_detail,
        period_flows=period_flows,
        period_prices=period_prices,
        period_shortages=period_shortages,
        period_utilizations=period_utils,
        period_production=period_production,
        stock_levels=stock_levels,
        period_costs=list(base.period_costs[: a - 1]) + list(
            tail.period_costs),
        carrying_charge=committed_carry + tail.carrying_charge,
        periods=T,
        status=f"stitched at month {a}: [{base.status}] then "
               f"[{tail.status}]",
        tie_broken=base.tie_broken and tail.tie_broken,
        announced=a,
        pricing_stages=[Stage.of(world, range(1, a)),
                        Stage.of(tail_world, range(a, T + 1), a - 1)],
    )


# ===================================================================== #
#  4.6  THE HEDGE (M39) — the same world under a distribution of futures
# ===================================================================== #

def _head_world(world, branch_month):
    """Months 1..b-1 as their own world — the SHARED block of the hedge
    LP (M39, probed at M38). The front-slice twin of _remaining_world:
    every annual RATE scaled by (b-1)/T, profiles sliced from the front,
    period state re-keyed, loss rates compounding-exact. Stores keep
    their real openings (the year's opening IS the head's opening) and
    their floors — but a CYCLE store's closing bound must NOT bite at
    the head's last month (the year ends in the branches, not at the
    seam), so cycle stores get `year_opening=0.0`, which turns the
    solver's closing bound into `>= 0`, i.e. off. Floor stores keep
    `year_opening=None` (floor = initial, unchanged). The baseline
    world carries no authorizations, and the hedge validates that every
    branch's physics starts at or after the branch month, so the shared
    block is scenario-free by construction."""
    T = solver.periods_of(world)
    b = branch_month
    Th = b - 1
    scale = Th / T

    def rekey(by_period, scaled):
        if by_period is None:
            return None
        out = {}
        for t, v in by_period.items():
            if t >= Th:
                continue
            if not scaled or v is None:
                out[t] = v
            elif isinstance(v, dict):
                out[t] = {k: x * scale for k, x in v.items()}
            elif isinstance(v, list):
                out[t] = list(v)
            else:
                out[t] = v * scale
        return out or None

    nodes = []
    for n in world.nodes:
        stores = {}
        for comm, held in (n.stores or {}).items():
            copies = []
            for st in held:
                assert not st.authorizations, (
                    "the baseline world carries an authorization — the "
                    "hedge's shared block must be scenario-free")
                copies.append(Store(
                    label=st.label, capacity=st.capacity,
                    initial=st.initial,
                    carry_cost=st.carry_cost * scale,
                    loss_rate=1.0 - (1.0 - st.loss_rate) ** scale,
                    src=st.src, boundary=st.boundary,
                    year_opening=(0.0 if st.boundary == "cycle" else None),
                    # M52: the head's cycle stores disable their closing
                    # bound (the year ends in the branches) but the
                    # MANDATE binds in every month it exists, head months
                    # included — construction site three of four
                    obligation=st.obligation,
                    obligation_level=st.obligation_level,
                ))
            stores[comm] = copies
        nodes.append(Node(
            id=n.id, name=n.name, xy=tuple(n.xy),
            production={c: v * scale for c, v in n.production.items()},
            consumption={c: v * scale for c, v in n.consumption.items()},
            tranches=n.tranches, stores=stores,
            production_by_period=rekey(n.production_by_period, True),
            consumption_by_period=rekey(n.consumption_by_period, True),
            production_profile={c: list(p[:Th]) for c, p in
                                (n.production_profile or {}).items()},
            consumption_profile={c: list(p[:Th]) for c, p in
                                 (n.consumption_profile or {}).items()},
        ))

    edges = []
    for e in world.edges:
        edges.append(Edge(
            id=e.id, frm=e.frm, to=e.to, cost=e.cost,
            capacity=None if e.capacity is None else e.capacity * scale,
            chokepoints=list(e.chokepoints),
            commodities=list(e.commodities), mode=e.mode,
            distance_km=e.distance_km,
            capacity_by_period=rekey(e.capacity_by_period, True),
            commodities_by_period=rekey(e.commodities_by_period, False),
        ))

    chokepoints = []
    for c in world.chokepoints:
        chokepoints.append(Chokepoint(
            id=c.id, name=c.name, xy=tuple(c.xy),
            capacity=c.capacity * scale,
            capacity_real=c.capacity_real,
            modelled_share=c.modelled_share,
            capacity_basis=c.capacity_basis, kind=c.kind,
            contested_severity=c.contested_severity,
            capacity_by_period=rekey(c.capacity_by_period, True),
            severity_by_period=rekey(c.severity_by_period, False),
        ))

    return World(commodities=list(world.commodities), nodes=nodes,
                 edges=edges, chokepoints=chokepoints, raw=world.raw,
                 warnings=["shared-block world built by solve_hedged — "
                           "instrumentation, never a dataset"],
                 war_risk_premium=world.war_risk_premium,
                 canal_tolls=world.canal_tolls,
                 lane_costs=world.lane_costs, periods=Th,
                 calendar_origin=getattr(world, "calendar_origin", None))


def solve_hedged(world, branches, branch_month, risk=None):
    """The world under a DISTRIBUTION of futures (M39, probed at M38).

    M73 (Phase 16, probed at M72): `risk` gives the planner a RISK
    PREFERENCE — `{"measure": "cvar", "alpha": a, "weight": l}` makes it
    minimise `(1 - l) E[bill] + l CVaR_a[bill]`, the expected bill
    blended with the expected bill in the worst (1 - a) tail of futures,
    in Rockafellar-Uryasev's linear form: one free threshold column eta
    and one non-negative excess column u_s per branch, appended AFTER
    every block column (so the tie-break's squared-index weights over the
    old columns are untouched), one row per branch
    `tail_cost_s - eta <= u_s`. Still ONE HiGHS call. A risk weight is a
    parameter of the QUESTION, like the announcement, the fear and the
    belief: `solve()` keeps its one argument, VALID_OPS stays 8.

    WHAT THE PROBE PROVED (tools/m72_probe.py, snapshots/risk_probe.json):
    the risk-averse hedge IS the plain hedge at risk-adjusted weights
    `w_s = (1 - l) p_s + mu_s`, mu_s the LP's own multiplier on branch
    s's CVaR row (the multipliers sum to l; mu_s / l is the tail's
    normalised composition) — so with TWO branches it is a relabelling
    of the fear, `p' = p + l (1 - p)` (or `p (1 + l a / (1 - a))` where
    p < 1 - a), exact to the digit, and only with
    three or more does the weight do anything a single p cannot: tilt
    weight from the quiet and short branches onto the dear tail. The
    branch duals are therefore divided by w_s, never by p_s, so each
    branch's conditional prices still obey M17's identity.

    THE SHAPES: `total_cost` is the OBJECTIVE the planner minimised —
    the expected bill at l = 0, the blended bill at l > 0 — exactly as
    M38 set it to the LP's own value; `expected_cost` (under the TRUE
    probabilities) and `cvar` ride beside it, `eta` is the tail's
    threshold, and each `branches[s]` carries `effective_weight`,
    `tail_weight` and `in_tail`. The period and annual records stay
    EXPECTED under the true probabilities, as before. `risk` is None,
    or a weight of 0.0 (which DELEGATES to the plain hedge — the CVaR
    columns are never emitted, because a free eta with no cost would
    hand the tie-break an unbounded second LP).

    `branches` is a list of {"probability": p, "scenario": scn-or-None};
    at month `branch_month` reality picks one. Months before it are
    decided ONCE, shared across every future (non-anticipativity);
    months from it on get their own recourse per branch, the stores
    linking the shared block to every branch — and the seam level is a
    VARIABLE the LP chooses knowing every future pulls on it, which is
    the whole difference from solve_surprise's stitch. One LP, one
    HiGHS call, the M3.5 canonical tie-break over the joint columns.
    Expectation only: a small probability of shortage at tranche values
    dwarfs a carrying cost, which is how precautionary storage emerges
    with no policy rule anywhere (the M38 staircase).

    THE ANSWER'S SHAPES: annual aggregates and period records are
    EXPECTED values (the shared months plus the probability-weighted
    branches); every per-branch conditional Solution rides in
    `branch_detail`, ADDED beside the locked shapes. Branch prices are
    CONDITIONAL — the joint LP's duals come back probability-scaled
    (it prices an expected tonne) and are divided by p on extraction,
    labelled by their branch. The M38 identities: (dual+bound)/p equals
    the penalty at fully-cut branch months, exactly.

    REDUCTIONS AND THEOREMS (test-armed): a single certain future
    delegates literally to the ordinary solve (bit-exact — a
    block-assembled matrix cannot be column-identical to the monolith,
    so the reduction IS the delegation, the M35 a=1 pattern); knowing
    beats hedging beats not hedging (sum_s p_s x foresight_s <=
    E[hedged] <= E[the fearless plan]).

    v1 LIMITS, stated: `branch_month >= 3` — at 2 the shared block is a
    single-period world, and the M23 rule (one period emits no store
    columns) would sever the stock link to the branches; probabilities
    strictly positive and summing to 1 (rejected, never renormalised);
    every branch's PHYSICS must start at or after the branch month."""
    from scipy.optimize import linprog
    from scipy.sparse import block_diag, coo_matrix as _coo

    T = solver.periods_of(world)
    if T < 2:
        raise ScenarioError(
            "the hedge needs a clock: this world has a single period, "
            "so there is no month for a future to branch at.")
    try:
        b = int(branch_month)
    except (TypeError, ValueError):
        raise ScenarioError(
            f"branch_month={branch_month!r} is not a month") from None
    if not (3 <= b <= T):
        raise ScenarioError(
            f"branch_month {b} is outside [3, {T}]. Below 3 the shared "
            "block is a single-period world and the M23 rule (one period "
            "emits no store columns) would sever the stock link to the "
            "branches — a v1 limit, stated in the Phase 8 spec. For "
            "at-onset questions with no shared planning, solve_surprise "
            "already answers them.")
    if not branches:
        raise ScenarioError("the hedge needs at least one future")
    probs = []
    for i, br in enumerate(branches, 1):
        try:
            p = float(br["probability"])
        except (KeyError, TypeError, ValueError):
            raise ScenarioError(
                f"branch {i} has no usable 'probability'") from None
        if p <= 0.0:
            raise ScenarioError(
                f"branch {i} has probability {p:g}. A future that cannot "
                "happen is not a future — drop the branch rather than "
                "zero-weighting it, or the tie-break would quietly "
                "depend on a world nobody believes in.")
        probs.append(p)
    if abs(sum(probs) - 1.0) > 1e-9:
        raise ScenarioError(
            f"branch probabilities sum to {sum(probs):.12f}, not 1 — "
            "REJECTED, never renormalised (the M30 rule): a wrong sum is "
            "an input bug, and quiet fixing is how it survives.")
    for i, br in enumerate(branches, 1):
        scn = br.get("scenario")
        if scn is None:
            continue
        s = first_physical_month(world, scn)
        if s is not None and s < b:
            raise ScenarioError(
                f"branch {i} ({scn.get('name', '?')!r}) physically "
                f"changes month {s}, before the branch month {b}. The "
                "shared months are COMMON to every future — a branch "
                "that rewrites them is not a future, it is a different "
                "past.")

    risk_ = _validate_risk(risk)

    if len(branches) == 1:
        scn = branches[0].get("scenario")
        sol = solver.solve(apply(world, scn) if scn is not None else world)
        sol.branches = [{"name": (scn or {}).get("name", "certain"),
                         "probability": 1.0, "branch_month": b,
                         "realized_cost": sol.total_cost,
                         "unmet_mt": sum(x["volume"]
                                         for x in sol.shortages),
                         "effective_weight": 1.0, "tail_weight": 1.0,
                         "in_tail": True}]
        # a single certain future has no tail to dread: the CVaR of a
        # point is the point, so the risk preference changes nothing
        sol.risk = risk_
        sol.expected_cost = sol.total_cost
        sol.cvar = sol.total_cost
        sol.eta = None
        return sol

    scenarios = [br.get("scenario") for br in branches]
    names = [(scn or {}).get("name") or
             ("nothing happens" if scn is None else f"branch {i + 1}")
             for i, scn in enumerate(scenarios)]
    blk = _hedge_blocks(world, scenarios, probs, b, risk_)
    head_sol, tail_sols = blk["head_sol"], blk["tail_sols"]
    realized, tie_broken = blk["realized"], blk["tie_broken"]
    objective, message = blk["objective"], blk["message"]
    S = len(scenarios)
    sol = _merge_hedge(world, b, probs, names, head_sol, tail_sols,
                       realized, tie_broken, objective, message, S)
    sol.pricing_stages = [Stage(*blk["face"], range(
        1, solver.periods_of(world) + 1))]
    sol.risk = risk_
    sol.expected_cost = blk["expected_cost"]
    sol.cvar = blk["cvar"]
    sol.eta = blk["eta"]
    for s, bm in enumerate(sol.branches):
        bm["effective_weight"] = blk["effective_weights"][s]
        bm["tail_weight"] = blk["tail_weights"][s]
        bm["in_tail"] = blk["tail_weights"][s] > 1e-9
    return sol


def _validate_risk(risk):
    """None, or {"measure": "cvar", "alpha": a, "weight": l} with
    0 < a < 1 and 0 < l <= 1 — rejected in plain English otherwise,
    never clamped or renormalised (the M38 rule for probabilities). A
    weight of exactly 0 is the plain hedge and returns None: delegation,
    not a special case of the CVaR columns."""
    if risk is None:
        return None
    if not isinstance(risk, dict):
        raise ScenarioError(
            f"risk={risk!r} is not a mapping. A risk preference is "
            "{'measure': 'cvar', 'alpha': a, 'weight': l}.")
    measure = risk.get("measure", "cvar")
    if measure != "cvar":
        raise ScenarioError(
            f"risk measure {measure!r} is not one this engine knows. Only "
            "'cvar' (conditional value at risk) is built: it is the one "
            "form that stays a single linear programme and contains both "
            "the expected bill (weight 0) and the worst branch (weight 1, "
            "alpha near 1) as corners.")
    try:
        alpha = float(risk.get("alpha", 0.9))
        weight = float(risk.get("weight"))
    except (TypeError, ValueError):
        raise ScenarioError(
            f"risk={risk!r}: 'alpha' and 'weight' must be numbers") from None
    if not (0.0 < alpha < 1.0):
        raise ScenarioError(
            f"risk alpha {alpha:g} is outside (0, 1). alpha is the "
            "probability mass OUTSIDE the dreaded tail: 0.9 means the "
            "worst 10% of futures; 1 would be an empty tail and 0 the "
            "whole distribution, which is the expected bill again.")
    if not (0.0 <= weight <= 1.0):
        raise ScenarioError(
            f"risk weight {weight:g} is outside [0, 1]. The weight blends "
            "the expected bill (0) with the tail bill (1); it is never "
            "clamped, because a wrong value is an input bug.")
    if weight == 0.0:
        return None
    return {"measure": "cvar", "alpha": alpha, "weight": weight}


def _hedge_blocks(world, scenarios, probs, b, risk=None):
    """Assemble and solve ONE block-structured hedge LP, and hand back
    the per-block Solutions (M39's assembly, lifted out at M47).

    M73: with `risk` (validated by _validate_risk; None means the plain
    hedge) the objective becomes `(1-l) E + l CVaR_a` — the CVaR columns
    (eta, then one u_s per branch) are appended AFTER every block column
    and one row per branch `tail_cost_s - eta - u_s <= 0` goes LAST in
    A_ub, so every block's own slices of x, the equality duals and the
    inequality duals are untouched. The tail duals are divided by the
    EFFECTIVE weight `w_s = (1-l) p_s + mu_s` (mu_s the CVaR row's
    multiplier; the multipliers sum to l), which is p_s at l = 0.

    The head is months 1..b-1 of `world`; each entry of `scenarios`
    (a scenario dict, or None for "nothing happens") becomes a tail
    block over months b..T with its objective scaled by its
    probability, and every tail's first balance row reads the head's
    closing stock — a VARIABLE, which is what makes this a hedge.

    Lifted out of `solve_hedged` at M47 so that `solve_rolling` reaches
    the SAME formulation rather than a second copy of it — the M39
    discipline (`_build`/`_extract`) applied one level up. It is called
    with b=2 by the roll, which `solve_hedged`'s public API still
    refuses: the refusal is a v1 contract, not a property of the
    matrix, and it does not loosen as a side effect of this lift.

    EVERY BLOCK IS BUILT WITH `as_block=True`, which is the M46 finding
    in one keyword: a one-period block still needs its store columns,
    or the seam pours the head's closing stock into a month with
    nowhere to hold it and the LP is infeasible."""
    from scipy.optimize import linprog
    from scipy.sparse import block_diag, coo_matrix as _coo

    head_world = _head_world(world, b)
    head = solver._build(head_world, as_block=True)
    tails, tail_worlds = [], []
    zero_seam = {(n.id, comm, st.label): 0.0
                 for n in world.nodes
                 for comm, held in (n.stores or {}).items()
                 for st in held}
    for scn in scenarios:
        w = apply(world, scn) if scn is not None else world
        tw = _remaining_world(w, b, zero_seam)
        tails.append(solver._build(tw, as_block=True))
        tail_worlds.append(tw)

    blocks = [head] + tails
    col_off, row_off = [0], [0]
    for lp in blocks:
        col_off.append(col_off[-1] + lp.n_cols)
        row_off.append(row_off[-1] + lp.A_eq.shape[0])
    n_cols = col_off[-1]

    cost = np.concatenate(
        [head.cost] + [p * lp.cost for p, lp in zip(probs, tails)])
    bounds = list(head.bounds)
    for lp in tails:
        bounds.extend(lp.bounds)

    A_eq = block_diag([lp.A_eq for lp in blocks], format="csr")
    b_eq = np.concatenate([lp.b_eq for lp in blocks])
    # THE SEAM: each branch's month-1 balance reads the head's closing
    # stock — a variable, +retain, per store. This is the hedge.
    Th = b - 1
    rr, cc, vv = [], [], []
    for (nid, comm, j, t), col in head.stock_cols.items():
        if t != Th - 1:
            continue
        for s, lp in enumerate(tails):
            st = lp.store_of[(nid, comm, j)]
            retain = st.retain_per_period(lp.T)
            rr.append(row_off[1 + s] + lp.in_of[(nid, comm, 0)])
            cc.append(col)
            vv.append(retain)
    if rr:
        A_eq = (A_eq + _coo((vv, (rr, cc)),
                            shape=A_eq.shape).tocsr())

    ub_blocks = [lp for lp in blocks if lp.A_ub is not None]
    if ub_blocks:
        parts, b_parts, ub_row_meta = [], [], []
        for k, lp in enumerate(blocks):
            if lp.A_ub is None:
                continue
            m = lp.A_ub.shape[0]
            grown = _coo((lp.A_ub.tocoo().data,
                          (lp.A_ub.tocoo().row,
                           lp.A_ub.tocoo().col + col_off[k])),
                         shape=(m, n_cols)).tocsr()
            parts.append(grown)
            b_parts.append(lp.b_ub)
            ub_row_meta.append((k, m))
        from scipy.sparse import vstack as _vstack
        A_ub = _vstack(parts).tocsr()
        b_ub = np.concatenate(b_parts)
    else:
        A_ub, b_ub, ub_row_meta = None, None, []

    S = len(tails)
    weights = list(probs)
    tail_weights = [0.0] * S
    eta = None
    if risk is not None:
        lam, alpha = risk["weight"], risk["alpha"]
        from scipy.sparse import hstack as _hstack, csr_matrix as _csr
        # the objective over the plan's columns, tails at (1-l) p_s
        cost = np.concatenate(
            [head.cost] + [(1.0 - lam) * p * lp.cost
                           for p, lp in zip(probs, tails)]
            + [np.array([lam]),
               np.array([lam * p / (1.0 - alpha) for p in probs])])
        A_eq = _hstack([A_eq, _csr((A_eq.shape[0], 1 + S))]).tocsr()
        cv_rows = []
        for s, lp in enumerate(tails):
            r = np.zeros(n_cols + 1 + S)
            r[col_off[1 + s]:col_off[2 + s]] = lp.cost
            r[n_cols] = -1.0
            r[n_cols + 1 + s] = -1.0
            cv_rows.append(r)
        cv_ub = _csr(np.vstack(cv_rows))
        if A_ub is not None:
            A_ub = _vstack_sparse([_hstack([A_ub, _csr((A_ub.shape[0], 1 + S))]),
                                   cv_ub]).tocsr()
            b_ub = np.concatenate([b_ub, np.zeros(S)])
        else:
            A_ub, b_ub = cv_ub, np.zeros(S)
        bounds = bounds + [(None, None)] + [(0.0, None)] * S

    res = linprog(c=cost, A_eq=A_eq, b_eq=b_eq, A_ub=A_ub, b_ub=b_ub,
                  bounds=bounds, method="highs")
    if not res.success:
        # M46 found this line raising NameError instead of its own error:
        # `SolverError` lives in `solver` and was never bound here, so a
        # failed hedge lost its HiGHS message. Fixed at M47, disclosed.
        raise solver.SolverError(
            f"the hedge LP did not solve: {res.message}")
    x, tie_broken = solver._break_ties(cost, A_eq, b_eq, A_ub, b_ub,
                                       bounds, res)

    eq = np.asarray(res.eqlin.marginals, dtype=float)
    ubm = np.asarray(res.upper.marginals, dtype=float)
    ineq = (np.asarray(res.ineqlin.marginals, dtype=float)
            if A_ub is not None else None)
    if risk is not None:
        # the CVaR rows are the LAST S inequality rows; their multipliers
        # (non-negative, summing to l) are the tail's composition
        mu_raw = [float(v) for v in -ineq[-S:]]
        weights = [(1.0 - lam) * p + m for p, m in zip(probs, mu_raw)]
        tail_weights = [m / lam for m in mu_raw]
        eta = float(x[n_cols])

    def block_slice(arr, k, offsets):
        return arr[offsets[k]:offsets[k + 1]]

    ineq_by_block = {k: None for k in range(len(blocks))}
    if ineq is not None:
        pos = 0
        for k, m in ub_row_meta:
            ineq_by_block[k] = ineq[pos:pos + m]
            pos += m

    def extract_block(k, wrld, lp, dual_scale, fun):
        return solver._extract(
            wrld, lp, x[col_off[k]:col_off[k + 1]],
            eq_marginals=block_slice(eq, k, row_off),
            upper_marginals=ubm[col_off[k]:col_off[k + 1]],
            ineq_marginals=ineq_by_block[k],
            fun=fun, message=str(res.message), tie_broken=tie_broken,
            dual_scale=dual_scale)

    x_head = x[col_off[0]:col_off[1]]
    head_cost = float(head.cost @ x_head)
    head_sol = extract_block(0, head_world, head, 1.0, head_cost)
    tail_sols, realized = [], []
    for s, (lp, tw) in enumerate(zip(tails, tail_worlds)):
        xs = x[col_off[1 + s]:col_off[2 + s]]
        fun_s = float(lp.cost @ xs)          # UNscaled: the realized cost
        # a branch the planner weighs at ZERO (the minimax corner's quiet
        # future) prices nothing: its duals are 0/0, so they are left
        # unscaled and every price in it is marked indeterminate rather
        # than divided into NaN (M73)
        weightless = weights[s] <= 1e-15
        ts = extract_block(1 + s, tw, lp, 1.0 if weightless else weights[s],
                           fun_s)
        if weightless:
            for rec in ts.prices:
                rec["determinate"] = False
                rec["zero_effective_weight"] = True
            for rec in ts.period_prices:
                rec["determinate"] = False
                rec["zero_effective_weight"] = True
        tail_sols.append(ts)
        realized.append(head_cost + fun_s)
    expected_cost = head_cost + sum(p * (r - head_cost)
                                    for p, r in zip(probs, realized))
    cvar = (_cvar_of(realized, probs, risk["alpha"]) if risk is not None
            else None)
    # M94.5: what the prices were read from. With a risk preference the
    # hedge IS the plain hedge at its effective weights (M72's theorem), so
    # the ranges are read from that programme, at those weights.
    n_ub = 0 if not ub_blocks else sum(m for _, m in ub_row_meta)
    face = ((np.concatenate([head.cost] + [w * lp.cost for w, lp in
                                           zip(weights, tails)]),
             A_eq[:, :n_cols].tocsr(),
             A_ub[:n_ub, :n_cols].tocsr() if n_ub else None,
             b_ub[:n_ub] if n_ub else None, bounds[:n_cols],
             np.asarray(res.x[:n_cols])),
            [(lp, row_off[k], col_off[k], 1.0 if k == 0 else weights[k - 1],
              1.0 if k == 0 else probs[k - 1], 0 if k == 0 else b - 1)
             for k, lp in enumerate(blocks)])
    return {"face": face, "head_sol": head_sol, "tail_sols": tail_sols,
            "head_cost": head_cost, "realized": realized,
            "tie_broken": tie_broken, "objective": float(res.fun),
            "expected_cost": (float(res.fun) if risk is None
                              else expected_cost),
            "cvar": cvar, "eta": eta, "effective_weights": weights,
            "tail_weights": tail_weights,
            "message": str(res.message), "head_world": head_world,
            "tail_worlds": tail_worlds}


def _vstack_sparse(parts):
    from scipy.sparse import vstack as _vs
    return _vs(parts)


def _cvar_of(costs, probs, alpha):
    """CVaR_a of a finite distribution, computed directly: the mean of
    the worst (1 - a) of probability mass. At the LP's optimum it equals
    eta + sum_s p_s u_s / (1 - a); this is the reportable form."""
    order = sorted(range(len(costs)), key=lambda s: -costs[s])
    need, acc = 1.0 - alpha, 0.0
    for s in order:
        take = min(probs[s], need)
        acc += take * costs[s]
        need -= take
        if need <= 1e-15:
            break
    return acc / (1.0 - alpha)


def _merge_hedge(world, b, probs, names, head_sol, tail_sols, realized,
                 tie_broken, expected_cost, message, S):
    """The hedged Solution: EXPECTED values in the locked shapes, with
    every branch's conditional Solution added beside them (M39's merge,
    lifted out at M47 alongside the assembly it belongs to)."""
    T = solver.periods_of(world)

    # ---- merge: expected shapes + conditional detail ------------------
    def re_month(records):
        out = []
        for r in records:
            r2 = dict(r)
            r2["month"] = r["month"] + (b - 1)
            out.append(r2)
        return out

    def expected_period(records_by_branch, keys, fields):
        """Probability-weighted merge of per-branch period records."""
        agg = {}
        for p, records in zip(probs, records_by_branch):
            for r in records:
                key = tuple(r[k] for k in keys)
                rec = agg.setdefault(key, dict(r))
                if rec is not r and rec.get("_seen"):
                    for f in fields:
                        rec[f] += p * r[f]
                else:
                    rec = agg[key] = dict(r)
                    for f in fields:
                        rec[f] = p * r[f]
                    rec["_seen"] = True
        out = []
        for rec in agg.values():
            rec.pop("_seen", None)
            out.append(rec)
        return out

    period_flows = [dict(r) for r in head_sol.period_flows]
    period_flows += expected_period(
        [re_month(ts.period_flows) for ts in tail_sols],
        ("edge", "commodity", "direction", "month"), ("volume", "cost"))

    period_shortages = [dict(r) for r in head_sol.period_shortages]
    period_shortages += expected_period(
        [re_month(ts.period_shortages) for ts in tail_sols],
        ("node", "commodity", "month"), ("volume",))

    period_production = [dict(r) for r in head_sol.period_production]
    period_production += expected_period(
        [re_month(ts.period_production) for ts in tail_sols],
        ("node", "commodity", "month"), ("volume", "capacity"))

    period_utils = [dict(r) for r in head_sol.period_utilizations]
    period_utils += expected_period(
        [re_month(ts.period_utilizations) for ts in tail_sols],
        ("chokepoint", "month"),
        ("used", "capacity", "congestion_rent", "utilization"))

    stock_levels = [dict(r) for r in head_sol.stock_levels]
    stock_levels += expected_period(
        [re_month(ts.stock_levels) for ts in tail_sols],
        ("node", "commodity", "store", "month"),
        ("opening", "closing", "draw", "fill", "loss"))

    period_prices = []
    for r in head_sol.period_prices:
        r2 = dict(r)
        r2["branch"] = None
        period_prices.append(r2)
    exp_prices = expected_period(
        [re_month(ts.period_prices) for ts in tail_sols],
        ("node", "commodity", "month"),
        ("price", "dual", "shortage_bound_dual", "demand"))
    for r in exp_prices:
        r["determinate"] = all(
            rec["determinate"]
            for ts in tail_sols for rec in ts.period_prices
            if rec["node"] == r["node"] and rec["commodity"] == r["commodity"]
            and rec["month"] + (b - 1) == r["month"])
        r["branch"] = None
        period_prices.append(r)

    flows_agg = {}
    for f in period_flows:
        key = (f["edge"], f["commodity"], f["direction"])
        rec = flows_agg.setdefault(key, {
            "edge": f["edge"], "commodity": f["commodity"],
            "volume": 0.0, "from": f["from"], "to": f["to"],
            "direction": f["direction"],
            "chokepoints": list(f["chokepoints"]), "cost": 0.0})
        rec["volume"] += f["volume"]
        rec["cost"] += f["cost"]
    flows = [rec for _, rec in sorted(flows_agg.items())
             if rec["volume"] > solver.EPS]

    short_agg = {}
    for r in period_shortages:
        key = (r["node"], r["commodity"])
        short_agg[key] = short_agg.get(key, 0.0) + r["volume"]
    shortages = [{"node": n, "commodity": c, "volume": v}
                 for (n, c), v in sorted(short_agg.items())
                 if v > solver.EPS]

    prod_agg = {}
    for r in period_production:
        key = (r["node"], r["commodity"])
        rec = prod_agg.setdefault(key, {"volume": 0.0, "capacity": 0.0})
        rec["volume"] += r["volume"]
        rec["capacity"] += r["capacity"]
    production_used = [{"node": n, "commodity": c, **rec}
                       for (n, c), rec in sorted(prod_agg.items())
                       if rec["volume"] > solver.EPS]

    prices, duals = [], []
    by_nc = {}
    for r in period_prices:
        by_nc.setdefault((r["node"], r["commodity"]), []).append(r)
    for (nid, c), rows in sorted(by_nc.items()):
        rows.sort(key=lambda r: r["month"])
        dems = [r["demand"] for r in rows]
        total = sum(dems)
        if total > solver.EPS and any(d != dems[0] for d in dems):
            wts = [d / total for d in dems]
        else:
            wts = [1.0 / T] * len(rows)
        value = sum(w * r["dual"] for w, r in zip(wts, rows))
        bound = sum(w * r["shortage_bound_dual"] for w, r in zip(wts, rows))
        short = short_agg.get((nid, c), 0.0)
        duals.append({"node": nid, "commodity": c, "value": value,
                      "shortage_bound": bound})
        prices.append({
            "node": nid, "commodity": c, "price": value + bound,
            "dual": value, "shortage_bound_dual": bound, "demand": total,
            "determinate": all(r["determinate"] for r in rows),
            "cut_off": total > solver.EPS and short >= total - solver.EPS})

    util_agg = {}
    for r in period_utils:
        rec = util_agg.setdefault(r["chokepoint"], {
            "chokepoint": r["chokepoint"], "name": r["name"],
            "used": 0.0, "capacity": 0.0, "congestion_rent": 0.0})
        rec["used"] += r["used"]
        rec["capacity"] += r["capacity"]
        rec["congestion_rent"] += r["congestion_rent"] / T
    utilizations = []
    for _, rec in sorted(util_agg.items()):
        rec["utilization"] = (rec["used"] / rec["capacity"]
                              if rec["capacity"] else 0.0)
        utilizations.append(rec)

    shortage_detail = []
    for p, ts in zip(probs, tail_sols):
        for r in ts.shortage_detail:
            shortage_detail.append({**r, "unmet": p * r["unmet"],
                                    "served": p * r["served"],
                                    "bound_dual": p * r["bound_dual"]})

    period_costs = list(head_sol.period_costs) + [
        sum(p * ts.period_costs[i] for p, ts in zip(probs, tail_sols))
        for i in range(T - b + 1)]
    carrying = head_sol.carrying_charge + sum(
        p * ts.carrying_charge for p, ts in zip(probs, tail_sols))

    branch_meta = [{
        "name": names[s], "probability": probs[s], "branch_month": b,
        "realized_cost": realized[s],
        "unmet_mt": sum(xr["volume"] for xr in tail_sols[s].shortages),
    } for s in range(S)]

    return solver.Solution(
        total_cost=expected_cost,
        flows=flows, shortages=shortages, prices=prices, duals=duals,
        utilizations=utilizations, production_used=production_used,
        shortage_detail=shortage_detail,
        period_flows=period_flows, period_prices=period_prices,
        period_shortages=period_shortages,
        period_utilizations=period_utils,
        period_production=period_production,
        stock_levels=stock_levels, period_costs=period_costs,
        carrying_charge=carrying, periods=T,
        status=f"hedged over {S} futures at month {b}: [{message}]",
        tie_broken=tie_broken,
        branches=branch_meta,
        branch_detail={names[s]: tail_sols[s] for s in range(S)},
    )


# ===================================================================== #
#  4.7  THE ROLL (M47) — a dread that renews, month after month
# ===================================================================== #

def _rebase_feared(feared, shift, T):
    """The feared scenario with every month it names moved by `shift`
    and truncated at the horizon `T`.

    A roll's fear is always about what happens NEXT, so the same feared
    event slides forward one month at every roll. Where its window would
    run off the end of the horizon it is cut there — fear beyond the
    horizon is invisible to a T-period programme, a stated v1 limit
    rather than an accident. Modifications naming no months mean the
    whole horizon (the M23 reading), so they become "from the onset to
    the end"; an `authorize_drawdown` moves its `from` month, because
    the policy response travels with the event it answers."""
    out = {k: v for k, v in feared.items() if k != "modifications"}
    mods = []
    for mod in feared.get("modifications", []):
        m = dict(mod)
        if m.get("op") == "authorize_drawdown":
            frm = int(m.get("from", 1)) + shift
            if frm > T:
                continue
            m["from"] = max(1, frm)
        else:
            spec = m.get("periods")
            start, end = (1, T) if spec is None else (int(spec[0]),
                                                      int(spec[1]))
            start, end = start + shift, end + shift
            if start > T:
                continue
            m["periods"] = [max(1, start), min(T, end)]
            if m["periods"][1] < m["periods"][0]:
                continue
        mods.append(m)
    out["modifications"] = mods
    return out


def solve_rolling(world, feared, hazard, truth=None, announced=None):
    """The world under a fear that RENEWS (M47, probed at M46).

    Every month the world solves ONE hedged LP over the months it has
    left — "the feared event begins NEXT month at `hazard`, or it stays
    quiet" — EXECUTES that month, and rolls forward, where it asks the
    same question again about the month after. Nothing carries the fear
    between rolls but the calendar: the renewal IS the roll. That is the
    whole difference from Phase 8's one-shot hedge, which spends its
    fear at a single branch month and holds nothing afterwards (M40's
    recorded rolling-fear gap, which this closes).

    THE STATED APPROXIMATION, in the Phase 7 tradition of saying so:
    inside any single roll the quiet branch believes quiet FOREVER. It
    is wrong in exactly the way "believe the baseline" was wrong at M35,
    and it is labelled rather than hidden.

    `feared` is an ORDINARY scenario (fear is a parameter of the
    QUESTION, so `VALID_OPS` is untouched); `hazard` is the per-month
    probability that it begins next month given it has not yet; `truth`
    with `announced` is what ACTUALLY happens and when the world learns
    it — at that month the world learns the whole truth (shock, duration
    and any authorisation together) and re-plans the rest of the horizon
    with foresight, which is Phase 7's stitch reached by rolling.

    THE REDUCTIONS ARE DELEGATIONS (the M35 a=1 and M39 S=1 pattern, so
    they are bit-exact for free rather than engineered): hazard 0 with
    no truth IS `solve(world)` — time-consistency composed T times — and
    hazard 0 with a truth learned at `a` IS `solve_surprise(world,
    truth, a)`, parameter for parameter.

    THE ANSWER IS THE REALIZED PATH: what the rolled world actually did
    and paid, month by month, in the locked shapes (quantities summed,
    prices demand-share-weighted — the M23/M30 conversion rule).
    `hazard`, `feared_name` and per-roll detail ride BESIDE them.
    Committed months' prices are the duals of the roll that committed
    them, marked `rolled_belief`: M46 measured that a committed month's
    dual is its own roll's LEFT derivative (7.5e-10) while the realized
    derivative of the whole rolled year differs, because a demand bump
    is a fact about the KNOWN calendar that every earlier roll re-plans
    around. Measured and labelled, never invented — the M35
    `pre_announcement` precedent."""
    T = solver.periods_of(world)
    if T < 2:
        raise ScenarioError(
            "rolling fear needs a clock: this world has a single period, "
            "so there is no next month to dread. Load a world with "
            "periods >= 2.")
    try:
        h = float(hazard)
    except (TypeError, ValueError):
        raise ScenarioError(
            f"hazard={hazard!r} is not a number") from None
    if not (0.0 <= h <= 1.0):
        raise ScenarioError(
            f"hazard {h:g} is outside [0, 1]. It is the per-month "
            "probability that the feared event begins next month given "
            "it has not yet — a probability, not a rate or a count.")

    f0 = first_physical_month(world, feared)
    if f0 is None:
        raise ScenarioError(
            f"{feared.get('name') or 'the feared scenario'} changes "
            "nothing physical, so there is nothing to dread. A fear "
            "needs an event.")

    a = None
    if truth is not None:
        a = (int(announced) if announced is not None
             else first_physical_month(world, truth))
        if a is None:
            a = T

    # ---- the reductions, as delegations ------------------------------
    if h == 0.0:
        sol = (solver.solve(world) if truth is None
               else solve_surprise(world, truth, a))
        sol.hazard = 0.0
        sol.feared_name = feared.get("name")
        sol.rolls = []
        return sol
    if truth is not None:
        # the same relation solve_surprise enforces, by delegation to its
        # own rule rather than a second copy of it
        s = first_physical_month(world, truth)
        if s is None:
            s = T
        if not (1 <= a <= s):
            raise ScenarioError(
                f"the truth is learned at month {a}, outside [1, {s}]. "
                f"The first month it physically changes is {s}, and the "
                "physics binds whether or not anyone knows about it — "
                "discovery lags are out of scope (the Phase 7 rule, "
                "inherited).")

    # ---- the roll ----------------------------------------------------
    seam, rolls, priced = {}, [], []
    months = {"flows": [], "prices": [], "shortages": [], "utils": [],
              "production": [], "stock": []}
    costs, carrying, tie_ok, learned = [], 0.0, True, None

    def absorb(sol, first_month, count):
        """Take `count` months from `sol` starting at calendar month
        `first_month`, re-stamping its own month numbering onto the
        year's."""
        off = first_month - 1
        keep = range(1, count + 1)
        for key, recs in (("flows", sol.period_flows),
                          ("prices", sol.period_prices),
                          ("shortages", sol.period_shortages),
                          ("utils", sol.period_utilizations),
                          ("production", sol.period_production),
                          ("stock", sol.stock_levels)):
            for r in recs:
                if r["month"] in keep:
                    months[key].append({**r, "month": r["month"] + off})
        costs.extend(sol.period_costs[:count])

    for t in range(1, T + 1):
        if learned is not None:
            break
        rw = _remaining_world(world, t, seam) if t > 1 else world
        Tp = T - t + 1
        if truth is not None and t == a:
            # THE WORLD LEARNS EVERYTHING: Phase 7's stitch, reached by
            # rolling. Whatever the fear had already built is the stock
            # this plan opens on.
            tail = solver.solve_block(_remaining_world(
                apply(world, truth), t, seam))
            absorb(tail, t, Tp)
            priced.append(Stage.of(_remaining_world(
                apply(world, truth), t, seam), range(t, T + 1), t - 1,
                as_block=True))
            carrying += tail.carrying_charge
            tie_ok = tie_ok and tail.tie_broken
            learned = t
            rolls.append({"month": t, "learned": True,
                          "believed_cost": None, "hazard": 0.0})
            break
        if Tp >= 2:
            fear = _rebase_feared(feared, 2 - f0, Tp)
            blk = _hedge_blocks(rw, [None, fear], [1.0 - h, h], 2)
            committed = blk["head_sol"]
            believed = blk["expected_cost"]
            tie_ok = tie_ok and blk["tie_broken"]
        else:
            # the last month: no month left to dread, so nothing to hedge
            committed = solver.solve_block(rw)
            believed = committed.total_cost
            tie_ok = tie_ok and committed.tie_broken
        absorb(committed, t, 1)
        # A hedge's own month 1 is calendar month t.
        priced.append(
            Stage(blk["face"][0], [(*blk["face"][1][0][:5], t - 1)], [t])
            if Tp >= 2 else Stage.of(rw, [t], t - 1, as_block=True))
        carrying += committed.carrying_charge
        seam = {(r["node"], r["commodity"], r["store"]): r["closing"]
                for r in committed.stock_levels if r["month"] == 1}
        rolls.append({"month": t, "learned": False,
                      "believed_cost": believed, "hazard": h,
                      "seam_stock": sum(seam.values())})

    for r in months["prices"]:
        r["rolled_belief"] = not (learned is not None
                                  and r["month"] >= learned)

    sol = _assemble_path(world, months, costs, carrying, tie_ok, T)
    sol.pricing_stages = priced
    sol.hazard = h
    sol.feared_name = feared.get("name")
    sol.rolls = rolls
    sol.learned_at = learned
    sol.status = (f"rolled at hazard {h:g} over {T} months"
                  + (f", truth learned at month {learned}"
                     if learned else ""))
    return sol


def _assemble_path(world, months, costs, carrying, tie_ok, T):
    """The realized path as a Solution in the locked shapes: quantities
    SUM over the months, prices take the demand-share-weighted mean
    (M23's conversion rule as M30 amended it)."""
    period_flows = months["flows"]
    period_prices = months["prices"]

    flows_agg = {}
    for f in period_flows:
        key = (f["edge"], f["commodity"], f["direction"])
        rec = flows_agg.setdefault(key, {
            "edge": f["edge"], "commodity": f["commodity"], "volume": 0.0,
            "from": f["from"], "to": f["to"], "direction": f["direction"],
            "chokepoints": list(f["chokepoints"]), "cost": 0.0})
        rec["volume"] += f["volume"]
        rec["cost"] += f["cost"]
    flows = [rec for _, rec in sorted(flows_agg.items())
             if rec["volume"] > solver.EPS]

    short_agg = {}
    for r in months["shortages"]:
        key = (r["node"], r["commodity"])
        short_agg[key] = short_agg.get(key, 0.0) + r["volume"]
    shortages = [{"node": n, "commodity": c, "volume": v}
                 for (n, c), v in sorted(short_agg.items())
                 if v > solver.EPS]

    prod_agg = {}
    for r in months["production"]:
        key = (r["node"], r["commodity"])
        rec = prod_agg.setdefault(key, {"volume": 0.0, "capacity": 0.0})
        rec["volume"] += r["volume"]
        rec["capacity"] += r["capacity"]
    production_used = [{"node": n, "commodity": c, **rec}
                       for (n, c), rec in sorted(prod_agg.items())
                       if rec["volume"] > solver.EPS]

    prices, duals = [], []
    by_nc = {}
    for r in period_prices:
        by_nc.setdefault((r["node"], r["commodity"]), []).append(r)
    for (nid, c), rows in sorted(by_nc.items()):
        rows.sort(key=lambda r: r["month"])
        dems = [r["demand"] for r in rows]
        total = sum(dems)
        if total > solver.EPS and any(d != dems[0] for d in dems):
            wts = [d / total for d in dems]
        else:
            wts = [1.0 / len(rows)] * len(rows)
        value = sum(w * r["dual"] for w, r in zip(wts, rows))
        bound = sum(w * r["shortage_bound_dual"]
                    for w, r in zip(wts, rows))
        short = short_agg.get((nid, c), 0.0)
        duals.append({"node": nid, "commodity": c, "value": value,
                      "shortage_bound": bound})
        prices.append({
            "node": nid, "commodity": c, "price": value + bound,
            "dual": value, "shortage_bound_dual": bound, "demand": total,
            "determinate": all(r["determinate"] for r in rows),
            "cut_off": total > solver.EPS and short >= total - solver.EPS})

    util_agg = {}
    for r in months["utils"]:
        rec = util_agg.setdefault(r["chokepoint"], {
            "chokepoint": r["chokepoint"], "name": r["name"],
            "used": 0.0, "capacity": 0.0, "congestion_rent": 0.0})
        rec["used"] += r["used"]
        rec["capacity"] += r["capacity"]
        rec["congestion_rent"] += r["congestion_rent"] / T
    utilizations = []
    for _, rec in sorted(util_agg.items()):
        rec["utilization"] = (rec["used"] / rec["capacity"]
                              if rec["capacity"] else 0.0)
        utilizations.append(rec)

    return solver.Solution(
        total_cost=sum(costs), flows=flows, shortages=shortages,
        prices=prices, duals=duals, utilizations=utilizations,
        production_used=production_used, shortage_detail=[],
        period_flows=period_flows, period_prices=period_prices,
        period_shortages=months["shortages"],
        period_utilizations=months["utils"],
        period_production=months["production"],
        stock_levels=months["stock"], period_costs=costs,
        carrying_charge=carrying, periods=T, status="rolled",
        tie_broken=tie_ok)


# ===================================================================== #
#  4.8  THE DURATION SURPRISE (M66) — right that the shock comes, wrong
#       about how long it lasts
# ===================================================================== #

def physical_window(world, scenario):
    """(start, end): the months the scenario's PHYSICAL changes run over
    — the EARLIEST start and the SHARED end. Authorizations are news,
    not physics (first_physical_month's rule). A change naming no months
    means the whole horizon (M23).

    V1 LIMIT, stated rather than hidden: every physical change must END
    in the same month, because "the world believes it ends at month B"
    is one claim about one ending. STARTS may differ — a PHASED shock
    (2022's embargo: sea lanes from month 3, pipelines from month 6,
    both to the year's end) has one ending and is exactly the case the
    first cut of this rule wrongly refused."""
    T = solver.periods_of(world)
    spans = set()
    for act in plan(world, scenario):
        if act["kind"] == "store_authorization":
            continue
        spans.add(tuple(act.get("periods", [1, T])))
    where = scenario.get("name") or "scenario"
    if not spans:
        raise ScenarioError(
            f"{where} changes nothing physical, so it has no duration to "
            "be wrong about. A duration belief needs an event.")
    ends = {e for _, e in spans}
    if len(ends) > 1:
        listed = ", ".join(f"{s}-{e}" for s, e in sorted(spans))
        raise ScenarioError(
            f"{where} has physical changes that end in different months "
            f"({listed}). A believed END month is one claim about one "
            "ending, so every physical change must end in the same month "
            "(a stated v1 limit; their starts may differ). Split the "
            "scenario, or give its changes one ending.")
    return min(s for s, _ in spans), ends.pop()


def _believed(scenario, end, T):
    """The same scenario, believed to end at month `end`: every physical
    change keeps its start and its values and ends there instead. A
    PHASE that would only start after the believed end is not believed
    in at all, so it is dropped — the world learns of it with the rest
    of the truth. The authorization travels unchanged — it is part of
    the news."""
    out = {k: v for k, v in scenario.items() if k != "modifications"}
    mods = []
    for mod in scenario.get("modifications", []):
        m = dict(mod)
        if m.get("op") != "authorize_drawdown":
            start = int(m["periods"][0]) if m.get("periods") else 1
            if start > end:
                continue
            m["periods"] = [start, end]
        mods.append(m)
    out["modifications"] = mods
    out["name"] = (f"{scenario.get('name') or 'scenario'} "
                   f"[believed to end at month {end}]")
    return out


def _absorb(months, costs, sol, first_month, count):
    """Take `count` months from a stage's Solution, starting at calendar
    month `first_month`, re-stamping the stage's own month numbering onto
    the year's. (solve_rolling carries a private copy of this for its
    six record lists; this one also carries M66's tranche months, and
    solve_rolling is deliberately left untouched.)"""
    off = first_month - 1
    for key, recs in (("flows", sol.period_flows),
                      ("prices", sol.period_prices),
                      ("shortages", sol.period_shortages),
                      ("utils", sol.period_utilizations),
                      ("production", sol.period_production),
                      ("stock", sol.stock_levels),
                      ("tranches", sol.period_shortage_detail)):
        for r in recs:
            if r["month"] <= count:
                months[key].append({**r, "month": r["month"] + off})
    costs.extend(sol.period_costs[:count])


def solve_duration_surprise(world, scenario, believed_end=None,
                            announced=1):
    """The same scenario, solved by a world that is WRONG ABOUT HOW LONG
    IT LASTS (M66; probed at M65 before a line of this existed).

    Phase 7 priced not knowing a shock will BEGIN. This prices not
    knowing when it will END. The world learns of the shock at month
    `announced` (Phase 7's parameter, unchanged: 1 is full warning) and
    believes it ends at month `believed_end`. It plans optimally against
    that belief and commits to the plan until THE FIRST MONTH REALITY
    CONTRADICTS IT:

      believed too SHORT (B < E): month B+1, when the strait is still shut
      believed too LONG  (B > E): month E+1, when it reopens

    so it learns at L = min(B, E) + 1, where it learns the WHOLE truth
    and re-plans the rest of the year with foresight. Every committed
    month therefore has the same physics under belief and truth — the
    Phase 7 rule (the physics binds whether or not anyone knows) holds
    by construction, not by checking.

    A SINGLE RE-LEARN, by the human's choice at M65's stop. M65 measured
    repeated discovery ("it ends THIS month", caught out every month) at
    <= 1.5e-10 over a single re-learn on the real event and exactly 0 on
    a toy, for a measured reason: a believed plan has emptied its
    reserve by its believed end, so at a catch-out there is no stock and
    no slack, and nothing left for better news to improve.

    Up to three stages, each a pure cost minimisation on the remaining
    horizon (`_remaining_world`, the Phase 7 machinery): the BASELINE
    for months 1..a-1, the BELIEVED scenario for a..L-1, the TRUTH from
    L. No hand-written policy anywhere; only the information set moves.

    THE REDUCTIONS ARE DELEGATIONS (the M35 a=1 / M39 S=1 / M47 h=0
    pattern, so they are bit-exact for free): no belief, or a belief
    equal to the truth, IS `solve_surprise(world, scenario, announced)`
    — which at announced=1 IS the ordinary solve.

    THE THEOREM: the stitched plan is feasible for `solve_surprise`'s
    tail LP from the same seam, so a wrong belief can never be cheaper
    than its SAME-TRUE-WINDOW, SAME-ANNOUNCEMENT twin. That twin — never
    the foresight solve of the BELIEVED window, which is a different
    event — is the only honest denominator for any figure this returns
    (M65, confirmed by the human).

    PRICES are stage-local duals (M35's rule). A month committed under
    the baseline is marked `pre_announcement`; a month committed under
    the wrong belief is marked `believed_duration`; months from L on
    carry neither and their duals ARE the derivative. Nothing invents a
    corrected price for a committed month.

    `shortage_detail` is rebuilt from the solver's own per-month tranche
    records (`Solution.period_shortage_detail`), because a believed plan
    can go short in a month it commits — M65 measured exactly that, an
    LNG shortage in months 4-6 under a too-long belief — so the
    stage-wide aggregates cannot be used the way `solve_surprise` uses
    its tail's."""
    T = solver.periods_of(world)
    where = scenario.get("name") or "scenario"
    if T < 2:
        raise ScenarioError(
            f"{where}: this world has a single period, so a shock has no "
            "duration to be wrong about. Load a world with periods >= 2.")
    if believed_end is None:
        # THE ABSENT PARAMETER IS TODAY'S BEHAVIOUR, before anything else
        # can run — including the one-ending check below, which a
        # scenario that never asked a duration question must not meet.
        sol = solve_surprise(world, scenario, announced)
        sol.believed_end = None
        sol.true_end = None
        sol.learned_at = None
        return sol
    S, E = physical_window(world, scenario)
    try:
        a = int(announced)
    except (TypeError, ValueError):
        raise ScenarioError(
            f"announced={announced!r} is not a month") from None
    try:
        B = int(believed_end)
    except (TypeError, ValueError):
        raise ScenarioError(
            f"believed_end={believed_end!r} is not a month") from None
    if not (S <= B <= T):
        raise ScenarioError(
            f"{where}: believed end month {B} is outside [{S}, {T}]. The "
            f"shock starts at month {S}; believing it ends before it "
            "starts is believing there is no shock, which is `announced`'s "
            "question, not this one's.")

    if B == E:
        sol = solve_surprise(world, scenario, a)
        sol.believed_end = E
        sol.true_end = E
        sol.learned_at = None
        return sol

    if not (1 <= a <= S):
        raise ScenarioError(
            f"{where}: announced month {a} is outside [1, {S}] — the "
            "Phase 7 rule, inherited: a shock discovered after it starts "
            "would need the believed world to carry constraints it does "
            "not believe in.")

    L = min(B, E) + 1
    stages = ([(1, None)] if a > 1 else []) + [
        (a, _believed(scenario, B, T)), (L, scenario)]

    months = {"flows": [], "prices": [], "shortages": [], "utils": [],
              "production": [], "stock": [], "tranches": []}
    costs, tie_ok, seam, statuses, priced = [], True, {}, [], []
    tail_total = None
    for k, (m, scn) in enumerate(stages):
        last = k == len(stages) - 1
        count = (T - m + 1) if last else (stages[k + 1][0] - m)
        w = apply(world, scn) if scn is not None else world
        if m == 1:
            sol = solver.solve(w)
        else:
            rw = _remaining_world(w, m, seam)
            # a one-month tail keeps its tanks live (M47's solve_block)
            sol = (solver.solve_block(rw) if T - m + 1 == 1
                   else solver.solve(rw))
        _absorb(months, costs, sol, m, count)
        priced.append(Stage.of(w if m == 1 else rw, range(m, m + count),
                               m - 1, as_block=m > 1 and T - m + 1 == 1))
        tie_ok = tie_ok and sol.tie_broken
        statuses.append(sol.status)
        seam = {(r["node"], r["commodity"], r["store"]): r["closing"]
                for r in sol.stock_levels if r["month"] == count}
        if last:
            tail_total = sol.total_cost

    for r in months["prices"]:
        r["pre_announcement"] = r["month"] < a
        r["believed_duration"] = a <= r["month"] < L

    carry_by_store = {(n.id, comm, st.label): st.carry_cost
                      for n in world.nodes
                      for comm, held in (n.stores or {}).items()
                      for st in held}
    carrying = sum(r["closing"] * carry_by_store[(r["node"], r["commodity"],
                                                  r["store"])] / T
                   for r in months["stock"])

    out = _assemble_path(world, months, costs, carrying, tie_ok, T)
    # solve_surprise's accounting: committed months by their period
    # costs, the final tail by its own optimum
    out.total_cost = sum(costs[: L - 1]) + tail_total

    # ---- the tranche story, from the solver's own months --------------
    truth_world = apply(world, scenario)
    by_nc = {}
    for r in out.period_prices:
        by_nc.setdefault((r["node"], r["commodity"]), []).append(r)
    unmet_k, dual_t = {}, {}
    for r in months["tranches"]:
        key = (r["node"], r["commodity"], r["tranche"])
        unmet_k[key] = unmet_k.get(key, 0.0) + r["unmet"]
        dual_t[key + (r["month"],)] = r["bound_dual"]
    detail = []
    for n in truth_world.nodes:
        for c in truth_world.commodities:
            rows = sorted(by_nc.get((n.id, c), []),
                          key=lambda r: r["month"])
            dems = [r["demand"] for r in rows]
            total = sum(dems)
            if total > solver.EPS and any(d != dems[0] for d in dems):
                wts = [d / total for d in dems]
            else:
                wts = [1.0 / len(rows)] * len(rows) if rows else []
            explicit = bool(n.tranches.get(c)) if n.tranches else False
            for k, tr in enumerate(solver.tranches_of(n, c)):
                unmet = unmet_k.get((n.id, c, k), 0.0)
                if not explicit and unmet <= solver.EPS:
                    continue
                bound = tr["share"] * total
                detail.append({
                    "node": n.id, "commodity": c, "tranche": tr["label"],
                    "share": tr["share"], "value": tr["value"],
                    "demand": bound, "unmet": unmet,
                    "served": max(0.0, bound - unmet),
                    "bound_dual": sum(
                        w * dual_t.get((n.id, c, k, r["month"]), 0.0)
                        for w, r in zip(wts, rows)),
                })
    out.shortage_detail = detail
    out.period_shortage_detail = months["tranches"]

    out.announced = a
    out.pricing_stages = priced
    out.believed_end = B
    out.true_end = E
    out.learned_at = L
    out.status = (f"believed to end at month {B}, truly {E}; learned at "
                  f"month {L}: " + " then ".join(f"[{s}]" for s in statuses))
    return out


# ===================================================================== #
#  5. THE REPORT
# ===================================================================== #

def _bar(fraction, width=20):
    filled = max(0, min(width, round(fraction * width)))
    return "#" * filled + "." * (width - filled)


def _pct(x):
    return "    --" if x is None else f"{x:+6.0%}"


def _z(x):
    """Print a solver zero as 0.00, not -0.00. The minus sign is float
    noise from the dual, and it reads as a negative price."""
    return 0.0 if x is not None and abs(x) < 1e-9 else x


def _when(action):
    """The months a modification applies to, as a phrase. Empty for a
    whole-horizon change, which is what every pre-M23 scenario is."""
    span = action.get("periods")
    if not span:
        return ""
    start, end = span
    when = f" months {start}-{end}" if end > start else f" month {start}"
    return when + (" [was not uniform across them]"
                   if action.get("varied") else "")


def _describe(action):
    k, t = action["kind"], action["target"]
    was, now = action["was"], action["value"]
    if k == "store_authorization":
        return (f"{t + ' ' + action['store']:<26} RELEASE AUTHORISED "
                f"{action['volume']:,.1f} Mt of {action['commodity']} from "
                f"month {action['from']} (opening stock "
                f"{action['opening_stock']:,.1f} Mt; total authorised "
                f"{was:,.1f} -> {now:,.1f}). An authorisation is a "
                f"permission, not an instruction — whether and when to draw "
                f"stays the solver's choice.")
    when = _when(action)
    if k == "chokepoint_contest":
        prem = ", ".join(f"{c} +{v:,.1f}/t"
                         for c, v in action["premiums_per_tonne"].items())
        return (f"{t:<26} CONTESTED severity {was:.2f} -> {now:.2f}{when} "
                f"(war-risk premium: {prem})")
    if k == "chokepoint_capacity":
        tail = "CLOSED" if now <= EPS else f"{now:,.1f} Mt/yr"
        return f"{t:<26} capacity {was:>10,.1f} -> {tail}{when}"
    if k == "edge_capacity":
        head = "  uncapped" if was is None else f"{was:>10,.1f}"
        tail = "CLOSED" if now <= EPS else f"{now:,.1f} Mt/yr"
        return f"{t:<26} capacity {head} -> {tail}{when}"
    if k == "edge_commodity":
        return (f"{t:<26} CLOSED to {action['commodity']}{when} "
                f"(the lane stays open to everything else it carries)")
    label = f"{t} {action['commodity']}"
    return (f"{label:<26} {k:<10} {was:>10,.1f} -> {now:,.1f} Mt/yr"
            f"{when}")


def report(world, shocked, before, after, scenario, actions, top=10):
    """Print the impact report. Structured data first, prose second: every
    number here comes off the Diff, which the caller can have instead."""
    d = diff(before, after)
    print("CHOKEPOINT — impact report")
    print(f"  scenario: {scenario.get('name', '(unnamed)')}")
    if scenario.get("source_file"):
        print(f"  file:     {scenario['source_file']}")
    if scenario.get("description"):
        print(f"  {scenario['description'].strip()}")

    # ---- what the scenario actually did ---------------------------------
    print()
    print(f"WHAT THE SCENARIO DID — {len(actions)} change(s)")
    for a in actions[:top]:
        print(f"  {_describe(a)}")
    if len(actions) > top:
        print(f"  ... and {len(actions) - top} more")

    # ---- the bill ---------------------------------------------------------
    print()
    print("THE BILL — total system cost")
    print(f"  before   {d.total_cost_before:>12,.1f}")
    print(f"  after    {d.total_cost_after:>12,.1f}")
    print(f"  change   {d.total_cost_delta:>+12,.1f}   "
          f"({d.total_cost_pct:+.1%})")
    if getattr(after, "hazard", None):
        # A rolled world's bill is not a restricted world's bill. Nothing
        # physical need have changed at all: the difference is what the
        # DREAD cost — stock held against an event that may never come —
        # and running the monotonicity verdict over it would pass
        # trivially while reading as though something had been checked.
        print("  (rolled under a renewing fear, so this difference is the "
              "FEAR PREMIUM, not a restriction — the monotonicity verdict "
              "does not apply and is not claimed)")
    elif is_restriction(scenario):
        ok = d.total_cost_delta >= -1e-6
        print("  monotonicity check: this scenario only RESTRICTS or TAXES "
              f"the network, so cost cannot fall — {'OK' if ok else 'FAILED'}")
        if not ok:
            print("  *** the model is broken. A smaller feasible set cannot "
                  "hold a cheaper optimum, and raising a cost cannot lower "
                  "it. ***")
    else:
        print("  (not a pure restriction — it changes demand or adds "
              "capacity — so cost is free to move either way)")

    # ---- the timeline (M23) ----------------------------------------------
    # WHEN it happened, which is the whole reason the world got a clock.
    # Printed only where there is more than one month, so a single-period
    # report is exactly the one this project has always printed.
    if d.periods > 1 and d.periods_comparable:
        print()
        print(f"THE TIMELINE — {d.periods} periods, solved as ONE programme")
        worst = d.worst_month()
        months = d.months_in_shortage()
        drawn = d.stocks_drawn()
        print(f"  months in shortage : "
              + (", ".join(str(m) for m in months) if months else "none"))
        if worst:
            print(f"  worst month        : {worst['month']} "
                  f"({worst['shortage_delta']:+,.1f} Mt against the "
                  "baseline)")
        print(f"  stocks drawn       : {drawn:,.1f} Mt gross, over all "
              "months and stores")
        print(f"  net drawdown       : {d.net_drawdown():,.1f} Mt lower in "
              "the tanks than the baseline ended")
        moved_b, moved_a = {}, {}
        for rec in d.period_flow_changes:
            moved_b[rec["month"]] = moved_b.get(rec["month"], 0.0) + rec["before"]
            moved_a[rec["month"]] = moved_a.get(rec["month"], 0.0) + rec["after"]
        short_a = {}
        for rec in d.period_shortage_changes:
            short_a[rec["month"]] = short_a.get(rec["month"], 0.0) + rec["after"]
        stock_a, draw_a = {}, {}
        for rec in d.stock_changes:
            stock_a[rec["month"]] = (stock_a.get(rec["month"], 0.0)
                                     + rec["closing_after"])
            draw_a[rec["month"]] = (draw_a.get(rec["month"], 0.0)
                                    + rec["draw_after"])
        header = "  month   moved Mt    unmet Mt"
        if stock_a:
            header += "   stock Mt    drawn Mt"
        print()
        print(header)
        for m in range(1, d.periods + 1):
            row = (f"  {m:>5}  {moved_a.get(m, 0.0):>9,.1f}  "
                   f"{short_a.get(m, 0.0):>10,.1f}")
            if stock_a:
                row += (f"  {stock_a.get(m, 0.0):>9,.1f}  "
                        f"{draw_a.get(m, 0.0):>10,.1f}")
            print(row)
        print()
        print(f"  {FORESIGHT_EXPLAINER}")
        if stock_a:
            print()
            print(f"  {STORE_EXPLAINER}")

    # ---- unmet demand -----------------------------------------------------
    print()
    new_short = [s for s in d.shortage_changes if s["delta"] > EPS]
    showed_tranches = False
    if new_short:
        total = sum(s["delta"] for s in new_short)
        print(f"UNMET DEMAND — {total:,.1f} Mt/yr of demand can no longer be "
              "met")
        for s in sorted(new_short, key=lambda s: -s["delta"])[:top]:
            tag = "  <- new" if s["new"] else ""
            print(f"  {s['after']:>9,.1f} Mt  {s['node']:<18} "
                  f"{s['commodity']:<10} (was {s['before']:,.1f}){tag}")
            # M17: where this demand has a value structure, say WHICH
            # buyers went unserved — "some paid, most did not" is the
            # composition, not the total.
            detail = after.shortage_detail_at(s["node"], s["commodity"])
            if len(detail) > 1:
                showed_tranches = True
                for t in detail:
                    if t["unmet"] > EPS:
                        state = (f"unmet {t['unmet']:,.1f} of "
                                 f"{t['demand']:,.1f} Mt")
                    else:
                        state = f"served in full ({t['demand']:,.1f} Mt)"
                    print(f"      {'':<9}  {t['tranche']:<18} {state}  "
                          f"(worth {t['value']:,.0f}/t to this buyer)")
        if len(new_short) > top:
            print(f"  ... and {len(new_short) - top} more")
        if showed_tranches:
            print(f"  {TRANCHE_EXPLAINER}")
    elif d.shortage_after > EPS:
        print(f"UNMET DEMAND — unchanged at {d.shortage_after:,.1f} Mt/yr")
    else:
        print("UNMET DEMAND — none. Every region's demand is still met in "
              "full.")

    # ---- production stranded ----------------------------------------------
    stranded = sorted((q for q in d.production_changes if q["delta"] < -EPS),
                      key=lambda q: q["delta"])
    if stranded:
        total = -sum(q["delta"] for q in stranded)
        print()
        print(f"PRODUCTION STRANDED — {total:,.1f} Mt/yr that could be "
              "produced can no longer be sold")
        for q in stranded[:top]:
            print(f"  {q['delta']:>+9,.1f} Mt  {q['node']:<18} "
                  f"{q['commodity']:<10} {q['before']:,.1f} -> "
                  f"{q['after']:,.1f} of {q['capacity']:,.1f} capacity"
                  + (f"  ({q['pct']:+.0%})" if q["pct"] is not None else ""))
        if len(stranded) > top:
            print(f"  ... and {len(stranded) - top} more")

    # ---- chokepoints ------------------------------------------------------
    print()
    print("CHOKEPOINTS — before and after")
    for u in sorted(d.chokepoint_changes,
                    key=lambda u: -u["utilization_after"]):
        after_txt = ("CLOSED" if u["closed"]
                     else f"{u['utilization_after']:>6.1%}")
        print(f"  {u['name']:<30} {_bar(u['utilization_before'])} "
              f"{u['utilization_before']:>6.1%}  ->  "
              f"{_bar(u['utilization_after'])} {after_txt}")
        print(f"  {'':<30} {u['used_before']:>8,.0f} -> "
              f"{u['used_after']:,.0f} Mt/yr")
        if u["closed"] and u["rent_after"] > EPS:
            print(f"  {'':<30} reopening it for one tonne would save "
                  f"{u['rent_after']:,.2f} — the dual on its (now zero) "
                  "capacity")
        elif u["binding_now"]:
            print(f"  {'':<30} congestion rent {u['rent_after']:,.2f} per "
                  f"tonne (was {u['rent_before']:,.2f}) — this one is "
                  "binding now")
    print()
    print(f"  {RENT_EXPLAINER}")

    # ---- reroutes ---------------------------------------------------------
    print()
    print("REROUTES — what moved")
    for label, kind in (("lanes abandoned", "closed"),
                        ("lanes opened", "opened"),
                        ("lanes reversed", "reversed")):
        rows = sorted((r for r in d.flow_changes if r["kind"] == kind),
                      key=lambda r: -max(r["before"], r["after"]))
        if not rows:
            continue
        print(f"  {label} ({len(rows)}):")
        for r in rows[:top]:
            cps = ", ".join(r["chokepoints"]) or "no chokepoint"
            arrow = r["direction_before"] or r["direction_after"]
            vol = r["before"] if kind == "closed" else r["after"]
            print(f"    {vol:>8,.1f} Mt  {r['commodity']:<10} {arrow:<34} "
                  f"via {cps}")
        if len(rows) > top:
            print(f"    ... and {len(rows) - top} more")
    grew = sorted((r for r in d.flow_changes if r["kind"] == "grew"),
                  key=lambda r: -r["delta"])[:5]
    if grew:
        print("  biggest increases on lanes that already ran:")
        for r in grew:
            cps = ", ".join(r["chokepoints"]) or "no chokepoint"
            print(f"    {r['delta']:>+8,.1f} Mt  {r['commodity']:<10} "
                  f"{r['direction_after']:<34} via {cps}")
    print(f"  {d.volume_rerouted:,.1f} Mt/yr found a different way round, "
          f"changing the freight bill by {d.freight_delta:+,.1f}.")
    print("  Tonnage overstates this. Some lanes are exact ties in the "
          "hand-estimated distances,")
    print("  and the solver breaks a tie arbitrarily, so cargo swaps "
          "between equally cheap routes")
    print("  for no reason and at no cost. Trust the freight change over "
          "the tonnage.")

    # ---- who got hurt -----------------------------------------------------
    print()
    print("WHO GOT HURT — ranked by what the shock costs them")
    print(f"  {'#':<3} {'region':<16} {'extra cost':>12}  "
          f"{'commodity':<11} {'price before -> after':<26} {'short':>12}")
    hurt = [e for e in d.impact if e["extra_cost"] > EPS]
    for i, e in enumerate(hurt[:top], 1):
        if e["worst_commodity"]:
            px = (f"{_z(e['worst_price_before']):8,.2f} -> "
                  f"{_z(e['worst_price_after']):8,.2f} "
                  f"{_pct(e['worst_price_pct'])}")
        else:
            px = ""
        short = (f"{e['shortage_after']:,.1f} Mt"
                 if e["shortage_after"] > EPS else "-")
        print(f"  {i:<3} {e['node']:<16} {e['extra_cost']:>12,.1f}  "
              f"{e['worst_commodity'] or '-':<11} {px:<26} {short:>12}")
        if e["extra_cost_range"]:
            lo, hi = e["extra_cost_range"]
            at = e["worst_price_after_range"]
            print(f"      a range: extra cost {lo:,.1f} to {hi:,.1f}"
                  + (f", price now {at[0]:,.2f} to {at[1]:,.2f}"
                     if at else ""))
    if any(e["extra_cost_range"] for e in hurt[:top]):
        print(f"  {RANGE_EXPLAINER}")
    if not hurt:
        print("  nobody. No region's marginal delivered cost rose.")
    if len(hurt) > top:
        print(f"  ... and {len(hurt) - top} more regions paying more")
    helped = sorted((e for e in d.impact if e["extra_cost"] < -EPS),
                    key=lambda e: e["extra_cost"])
    if helped:
        print(f"  who came out ahead ({len(helped)}):")
        for e in helped[:5]:
            print(f"      {e['node']:<16} {e['extra_cost']:>12,.1f}  "
                  f"{e['worst_commodity'] or '-'}")
    print()
    print("  Extra cost = this region's demand x the rise in its marginal "
          "delivered cost.")
    print("  It does NOT sum to the change in the total bill above, and it "
          "is not meant to: a price")
    print("  is what the LAST tonne costs, while the bill is what ALL of "
          "them cost.")

    # ---- the hand check ---------------------------------------------------
    if hurt and hurt[0]["worst_commodity"]:
        _hand_check(world, shocked, before, after, hurt[0])
    print()
    print(f"  {DUAL_EXPLAINER}")


def _hand_check(world, shocked, before, after, worst):
    """Lay out the arithmetic behind the single biggest price move, so it
    can be checked with a pencil rather than taken on trust."""
    nid, comm = worst["node"], worst["worst_commodity"]
    print()
    print(f"HAND-CHECK — {nid}, {comm}")
    print(f"  marginal delivered cost {_z(worst['worst_price_before']):,.2f}"
          f" -> {_z(worst['worst_price_after']):,.2f} per tonne "
          f"({_pct(worst['worst_price_pct']).strip()})")

    edge_cost = {e.id: solver.lane_cost(world, e, comm)
                 + solver.lane_toll(world, e, comm)
                 for e in world.edges}
    for label, sol in (("supplied before", before), ("supplied now", after)):
        rows = sorted((f for f in sol.flows
                       if f["to"] == nid and f["commodity"] == comm),
                      key=lambda f: -f["volume"])
        print(f"  {label}:")
        if not rows:
            print("    nothing arrives")
        for f in rows[:6]:
            print(f"    {f['volume']:>8,.1f} Mt from {f['from']:<16} "
                  f"lane costs {edge_cost.get(f['edge'], 0.0):>5,.2f}/t  "
                  f"({f['edge']})")

    for label, w, sol, price in (
            ("before", world, before, _z(worst["worst_price_before"])),
            ("after", shocked, after, _z(worst["worst_price_after"]))):
        cost, path = cheapest_route(w, nid, comm, sol)
        if cost is None:
            print(f"  cheapest route {label} from a producer with a spare "
                  f"tonne: none — either nothing can reach {nid}, or every "
                  "producer is already at its ceiling, which is why the "
                  f"dual is {price:,.2f}")
            continue
        print(f"  cheapest route {label} from a producer with a spare "
              f"tonne: {' -> '.join(path)} = {cost:,.2f}/t")
        gap = price - cost
        if abs(gap) < 1e-6:
            print(f"      the dual is {price:,.2f} — the same number, so "
                  "nothing is queuing: the price is pure freight")
        elif gap > 0:
            print(f"      the dual is {price:,.2f}, {gap:+,.2f} ABOVE the "
                  "walk — that gap is congestion and scarcity, not freight")
        else:
            print(f"      the dual is {price:,.2f}, {gap:+,.2f} BELOW the "
                  "walk. Not an error: the solver does not have to")
            print("      ship the new tonne along one path — it can shuffle "
                  "cargo already at sea and")
            print("      let someone else's supplier cover the gap, which "
                  "a simple walk cannot do.")
    print("  (that route is walked independently of the solver, ignoring "
          "congestion — it is")
    print("   a check ON the dual, never a substitute FOR it)")


# ===================================================================== #
#  6. THE CLI
# ===================================================================== #

def _list_scenarios():
    files = sorted(SCENARIO_DIR.glob("*.json"))
    if not files:
        print(f"no scenario files in {SCENARIO_DIR}")
        return 1
    print(f"scenarios in {SCENARIO_DIR}:")
    for p in files:
        try:
            s = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"  {p.name:<30} ** unreadable: {e}")
            continue
        n = len(s.get("modifications") or [])
        print(f"  {p.name:<30} {n:>2} change(s)  "
              f"{s.get('description', '')[:64]}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python -m engine.shock",
        description="Apply a scenario to the world, re-solve, and report "
                    "the damage.")
    p.add_argument("scenario", nargs="*",
                   help="scenario JSON file(s); several are applied in "
                        "sequence, which stacks their shocks")
    p.add_argument("--world", default=str(DEFAULT_WORLD))
    p.add_argument("--top", type=int, default=10,
                   help="how many rows per section")
    p.add_argument("--list", action="store_true",
                   help="list the scenario files in scenarios/")
    p.add_argument("--json", action="store_true",
                   help="dump the whole Diff as JSON instead")
    p.add_argument("--contemplate", action="store_true",
                   help="the HEDGE mode (M39): treat the scenario "
                        "file(s) as a FEARED future contemplated at "
                        "--probability, branching at --branch-month; "
                        "the report shows the EXPECTED world and each "
                        "branch's realized cost.")
    p.add_argument("--probability", type=float, default=None, metavar="P",
                   help="with --contemplate: the feared future's "
                        "probability (0 < P < 1); the null future gets "
                        "1-P")
    p.add_argument("--branch-month", type=int, default=None, metavar="B",
                   help="with --contemplate: the month reality reveals "
                        "which future came (>= 3)")
    p.add_argument("--risk-weight", type=float, default=None, metavar="L",
                   help="with --contemplate: the planner's RISK AVERSION "
                        "(M73): minimise (1-L) x the expected bill + L x "
                        "the expected bill in the worst tail of futures "
                        "(CVaR). 0 is the plain hedge; 1 with --risk-alpha "
                        "near 1 is the worst branch alone.")
    p.add_argument("--risk-alpha", type=float, default=None, metavar="A",
                   help="with --risk-weight: the probability mass OUTSIDE "
                        "the dreaded tail (default 0.9 = the worst 10%% "
                        "of futures).")
    p.add_argument("--feared", default=None, metavar="FILE",
                   help="roll the year under a RENEWING fear of this "
                        "scenario: every month the world dreads it "
                        "beginning next month at --hazard, plans against "
                        "that, executes one month and rolls. Needs "
                        "--hazard. Any scenario files given positionally "
                        "become the TRUTH, learned at --announced.")
    p.add_argument("--hazard", type=float, default=None, metavar="H",
                   help="with --feared: the per-month probability the "
                        "feared event begins next month given it has "
                        "not yet. 0 is fearless (which IS the ordinary "
                        "solve, or the surprise when a truth is given).")
    p.add_argument("--announced", type=int, default=None, metavar="N",
                   help="the SURPRISE mode (M35): the world learns this "
                        "scenario's truth only at month N (1 = full "
                        "warning, which IS perfect foresight; the latest "
                        "allowed is the first month the scenario "
                        "physically changes). Prices before N are the "
                        "believed plan's, marked as such.")
    p.add_argument("--believed-end", type=int, default=None, metavar="B",
                   help="the month the world BELIEVES the shock ends "
                        "(M66). It plans for that, learns the truth the "
                        "first month reality contradicts it, and "
                        "re-plans. Composes with --announced. Compare the "
                        "result only against the same scenario WITHOUT "
                        "this flag — its same-true-window twin.")
    p.add_argument("--verify-prices", action="store_true",
                   help="measure every price in the shocked world by adding "
                        "a tonne of demand and re-solving (slow, exact)")
    p.add_argument("--verify-locations", action="store_true",
                   help="measure whether each tank's stock LEVEL is a "
                        "result or a TIE, by pinning it and re-solving "
                        "(M61). A `tie` row may not be quoted as a "
                        "preference of the planner's")
    p.add_argument("--verify-months", default=None,
                   help="with --verify-prices, ALSO measure each named "
                        "month's own price: 'all', or a comma-separated "
                        "list like 3,4,5. One re-solve per price per "
                        "month, so sample rather than sweep on the full "
                        "world (M23)")
    args = p.parse_args(argv)

    if args.list:
        return _list_scenarios()
    if not args.scenario and not args.feared:
        p.error("give at least one scenario file, or --list to see them")
    if args.feared and args.hazard is None:
        p.error("--feared needs --hazard (the per-month probability the "
                "feared event begins next month)")
    if args.hazard is not None and not args.feared:
        p.error("--hazard needs --feared (a hazard is the chance of "
                "something in particular)")

    try:
        world = load(args.world)
    except WorldIntegrityError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2

    try:
        scenarios = [load_scenario(s) for s in args.scenario]
        shocked, actions = world, []
        for s in scenarios:
            actions.extend(plan(shocked, s))
            shocked = apply(shocked, s)
    except ScenarioError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2

    # Stacked files present as one combined scenario, so the report and the
    # monotonicity check see everything that was done.
    combined = {
        "name": " + ".join(s.get("name", "?") for s in scenarios) or
                "nothing happened",
        "description": "  ".join(s.get("description", "")
                                 for s in scenarios).strip(),
        "source_file": ", ".join(s["source_file"] for s in scenarios),
        "modifications": [m for s in scenarios for m in s["modifications"]],
    }
    feared_scn = None
    if args.feared:
        try:
            feared_scn = load_scenario(args.feared)
        except ScenarioError as e:
            print(f"FAIL: {e}", file=sys.stderr)
            return 2

    risk = None
    if args.risk_weight is not None or args.risk_alpha is not None:
        if not args.contemplate:
            print("FAIL: --risk-weight / --risk-alpha need --contemplate. A "
                  "risk preference is about the futures a hedge weighs; "
                  "the surprise, the belief and the renewing fear each "
                  "take a different question, and none of them has a "
                  "tail of futures to dread at once.")
            return 2
        risk = {"measure": "cvar",
                "alpha": 0.9 if args.risk_alpha is None else args.risk_alpha,
                "weight": 0.0 if args.risk_weight is None else args.risk_weight}
    if args.believed_end is not None and (args.contemplate
                                          or feared_scn is not None):
        print("FAIL: --believed-end cannot be combined with --contemplate "
              "or --feared. A duration belief is about a shock the world "
              "KNOWS is coming; a hedge or a rolling fear is about one it "
              "only dreads. Wrong about the length of something merely "
              "feared is a different question, and nothing here answers "
              "it yet.", file=sys.stderr)
        return 2

    t0 = time.perf_counter()
    try:
        base = solver.solve(world)
        if feared_scn is not None:
            truth = combined if scenarios else None
            shot = solve_rolling(world, feared_scn, args.hazard,
                                 truth=truth, announced=args.announced)
            shocked = apply(world, combined) if scenarios else world
        elif args.contemplate:
            if args.probability is None or args.branch_month is None:
                print("FAIL: --contemplate needs --probability and "
                      "--branch-month", file=sys.stderr)
                return 2
            if not (0.0 < args.probability < 1.0):
                print("FAIL: --probability must be strictly between 0 "
                      "and 1 (a certain future is the ordinary solve; "
                      "an impossible one is not a future)",
                      file=sys.stderr)
                return 2
            shot = solve_hedged(world, [
                {"probability": 1.0 - args.probability, "scenario": None},
                {"probability": args.probability, "scenario": combined},
            ], args.branch_month, risk=risk)
            shocked = apply(world, combined)
        elif args.believed_end is not None:
            shot = solve_duration_surprise(world, combined,
                                           args.believed_end,
                                           args.announced or 1)
            shocked = apply(world, combined)
        elif args.announced is not None:
            shot = solve_surprise(world, combined, args.announced)
            shocked = apply(world, combined)
        else:
            shot = solver.solve(shocked)
        mark_price_ranges(base, world)
        mark_price_ranges(shot, shocked)
    except (solver.SolverError, ScenarioError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2
    elapsed = time.perf_counter() - t0

    if feared_scn is not None:
        print(f"ROLLED — every month the world dreads "
              f"{feared_scn.get('name', '?')[:44]!r} beginning NEXT month "
              f"at {args.hazard:.1%}, plans against that, executes one "
              f"month, and rolls. The fear RENEWS because the next roll "
              f"asks again; nothing carries it but the calendar.")
        if shot.learned_at:
            print(f"  The truth arrived and was learned at month "
                  f"{shot.learned_at}; from there the world re-planned "
                  f"with full knowledge (Phase 7's stitch, reached by "
                  f"rolling).")
        else:
            print("  The feared event never came: this is the QUIET "
                  "year, and every figure below is what the dread itself "
                  "cost and bought.")
        held = [(r["month"], sum(x["closing"] for x in shot.stock_levels
                                 if x["month"] == r["month"]))
                for r in shot.rolls]
        print("  stock held, by month: "
              + " ".join(f"{v:,.0f}" for _, v in held))
        print()

    if args.contemplate:
        print(f"HEDGED — the world plans against a {args.probability:.1%} "
              f"chance of this scenario, revealed at month "
              f"{args.branch_month}. Every figure below is an EXPECTED "
              "value over the two futures; the branches' realized costs:")
        for bm in shot.branches:
            print(f"  {bm['name'][:52]:<52} p={bm['probability']:.3f}  "
                  f"realized {bm['realized_cost']:12,.1f}  unmet "
                  f"{bm['unmet_mt']:8.3f} Mt"
                  + (f"  w={bm['effective_weight']:.4f}"
                     f"{' TAIL' if bm.get('in_tail') else ''}"
                     if getattr(shot, "risk", None) else ""))
        if getattr(shot, "risk", None):
            r = shot.risk
            print(f"  RISK-AVERSE — the worst {1 - r['alpha']:.0%} of "
                  f"futures weighted {r['weight']:.2f} (M73). The bill "
                  f"above is the OBJECTIVE the planner minimised: "
                  f"(1 - {r['weight']:.2f}) x expected {shot.expected_cost:,.1f} "
                  f"+ {r['weight']:.2f} x tail {shot.cvar:,.1f}. With two "
                  "futures this is the plain hedge at a risk-adjusted "
                  f"probability of {shot.branches[1]['effective_weight']:.4f} "
                  "(M72's theorem); each branch's prices are conditional "
                  "on its effective weight w.")
        print()

    if args.believed_end is not None:
        if shot.learned_at is None:
            print(f"DURATION — the world believes this shock ends at month "
                  f"{args.believed_end}, and it does. That is the ordinary "
                  "report, bit for bit.")
        else:
            way = ("too SHORT — it is caught out with the shock still "
                   "running" if shot.believed_end < shot.true_end else
                   "too LONG — it prepared for months that never came")
            print(f"DURATION SURPRISE — the world believes this shock ends "
                  f"at month {shot.believed_end}; it truly ends at month "
                  f"{shot.true_end} ({way}). It learns at month "
                  f"{shot.learned_at}, the first month reality contradicts "
                  "the belief, and re-plans from there. Earlier months are "
                  "the plan it believed in, and their prices are that "
                  "plan's duals. COMPARE ONLY against this scenario "
                  "WITHOUT --believed-end: its same-true-window twin.")
        print()

    if args.announced is not None and args.announced > 1:
        print("SURPRISE — the world learns this scenario's truth at "
              f"month {args.announced}. Months 1-{args.announced - 1} "
              "are the plan it believed in (their prices are the "
              "believed plan's duals); everything after is optimal "
              "under the news. Full warning (--announced 1) is exactly "
              "the perfect-foresight report.")
        print()

    if args.json:
        out = diff(base, shot).as_dict()
        out["scenario"] = combined
        out["actions"] = actions
        json.dump(out, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    report(world, shocked, base, shot, combined, actions, top=args.top)

    if args.verify_prices and shot.pricing_stages:
        # verify_prices re-solves the whole year as ONE plan, which is not
        # the question a world with locked-in months answers.
        loose = [p for p in shot.prices if price_range(p)]
        firm = sum(1 for p in shot.prices
                   if p["determinate"] and not price_range(p))
        print()
        print("PRICE VERIFICATION — measured on the plans these prices came "
              "from (engine/ranges.py)")
        print(f"  {firm} annual prices are one number; {len(loose)} are a "
              "range:")
        for p in loose:
            print(f"  ~~ {p['node']:<16} {p['commodity']:<10} one fewer tonne "
                  f"saves {p['low']:,.2f}, one more costs {p['high']:,.2f}")
    elif args.verify_prices:
        print()
        print("PRICE VERIFICATION — every price measured, not trusted")
        months = args.verify_months
        if months and months != "all":
            try:
                months = [int(m) for m in months.split(",") if m.strip()]
            except ValueError:
                print(f"--verify-months {args.verify_months!r} is not 'all' "
                      "or a comma-separated list of months", file=sys.stderr)
                return 2
        checks = verify_prices(shocked, shot, months=months)
        bad = [c for c in checks if not c["agrees"]]
        kinks = [c for c in checks if c["kink"]]
        per_month = sum(1 for c in checks if c["month"] is not None)
        print(f"  {len(checks) - per_month} determinate ANNUAL prices "
              "checked by adding a tonne of demand and re-solving"
              + (f", plus {per_month} single-month prices" if per_month
                 else ""))
        for c in bad[:10]:
            where = "" if c["month"] is None else f" (month {c['month']})"
            print(f"  ** {c['node']:<16} {c['commodity']:<10}{where} reports "
                  f"{c['reported']:,.2f}, actually costs "
                  f"{c['measured_up']:,.2f}")
        for c in kinks[:10]:
            where = "" if c["month"] is None else f" (month {c['month']})"
            print(f"  ~~ {c['node']:<16} {c['commodity']:<10}{where} sits on "
                  f"a kink: one more tonne costs {c['measured_up']:,.2f}, one "
                  f"fewer saves {c['measured_down']:,.2f} — the price is a "
                  "range, not a number")
        if not bad and not kinks:
            print("  all agree, and none sits on a kink.")

    if args.verify_locations:
        print()
        print("LOCATION VERIFICATION (M61) — is each tank's level a "
              "result or a tie?")
        try:
            places = verify_locations(shocked, shot, through=1)
        except ScenarioError as e:
            print(f"  cannot measure: {e}", file=sys.stderr)
            return 2
        kinds = {"physics": [], "cost": [], "tie": []}
        for r in places:
            kinds[r["basis"]].append(r)
        print(f"  {len(places)} stores measured by pinning each one and "
              f"re-solving: {len(kinds['cost'])} are economic RESULTS, "
              f"{len(kinds['tie'])} are TIES, {len(kinds['physics'])} are "
              "FORCED (capacity is the store's own floor — M24 curated "
              "most of this world that way)")
        for r in kinds["tie"]:
            print(f"  ~~ {r['node']:<16} {r['commodity']:<10}"
                  f"{r['store']:<14} holds {r['held_floor']:,.3f} Mt and "
                  f"could hold {r['step']:,.3f} more for NOTHING — this "
                  "level is the tie-break's, not a finding")
        if not kinds["tie"]:
            print("  no ties: every level with room to move is pinned by "
                  "cost, so each may be quoted as a result.")

    print()
    print(f"two solves in {elapsed * 1000:.0f} ms")
    worst = max(abs(r["residual"])
                for r in solver.conservation_residuals(shocked, shot))
    print(f"worst flow-conservation residual after the shock: {worst:.2e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
