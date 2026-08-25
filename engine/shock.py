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
from dataclasses import dataclass, field
from heapq import heappop, heappush
from pathlib import Path

from engine import solver
from engine.solve import DUAL_EXPLAINER, RENT_EXPLAINER, TRANCHE_EXPLAINER
from engine.world import (Chokepoint, Edge, Node, World, WorldIntegrityError,
                          load)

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
             "contest_chokepoint")

# Operations that cannot CUT total system cost. A scenario built purely
# from these carries the monotonicity guarantee, by one of two arguments:
# the closures and down-scalings SHRINK the feasible set (a smaller
# feasible set cannot hold a cheaper optimum), and a contest RAISES cost
# coefficients (raising a coefficient cannot lower the optimum of a
# minimisation over non-negative variables). `scale_demand` is deliberately
# absent — changing demand changes the problem rather than restricting it,
# and cutting demand legitimately makes the world cheaper.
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


def plan(world, scenario):
    """Work out exactly what a scenario would change, without changing it.

    Returns a list of concrete actions, each carrying the value BEFORE and
    the value AFTER, so the report can say precisely what happened and the
    caller can see it before committing. This is also where every id is
    checked against the world, so a mistyped chokepoint fails here with a
    helpful message rather than silently doing nothing.
    """
    where = scenario.get("source_file") or scenario.get("name") or "scenario"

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
    edge_cap = {e.id: e.capacity for e in world.edges}
    # M13: what each lane still carries, so a per-commodity closure stacks
    # honestly — banning Russian crude twice is one ban, and the second
    # modification should say it changed nothing rather than repeat itself.
    edge_comms = {e.id: list(e.commodities) for e in world.edges}
    cp_cap = {c.id: c.capacity for c in world.chokepoints}
    cp_sev = {c.id: c.contested_severity for c in world.chokepoints}
    prod = {(n.id, c): n.production.get(c, 0.0)
            for n in world.nodes for c in world.commodities}
    dem = {(n.id, c): n.consumption.get(c, 0.0)
           for n in world.nodes for c in world.commodities}

    actions = []

    def close_edge(eid, origin):
        was = edge_cap[eid]
        edge_cap[eid] = 0.0
        actions.append({"kind": "edge_capacity", "target": eid,
                        "was": was, "value": 0.0, "op": origin})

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
                close_edge(eid, op)
            else:
                if comm not in world.commodities:
                    raise ScenarioError(
                        f"{w}: unknown commodity {comm!r}. This world "
                        f"carries {', '.join(sorted(world.commodities))}."
                    )
                if comm not in edge_comms[eid]:
                    carried = edge_comms[eid]
                    raise ScenarioError(
                        f"{w}: lane {eid!r} does not carry {comm!r}, so "
                        f"closing it to {comm!r} would change nothing while "
                        f"reading like a sanction that bit. This lane "
                        + (f"carries {', '.join(sorted(carried))}."
                           if carried
                           else "already carries nothing at all.")
                    )
                edge_comms[eid].remove(comm)
                # `was`/`value` are 1.0/0.0 — carried, then not carried — so
                # the non-event filter below and every numeric consumer of an
                # action keep working without a special case.
                actions.append({"kind": "edge_commodity", "target": eid,
                                "commodity": comm, "was": 1.0, "value": 0.0,
                                "op": op})

        # ---- close_chokepoint -------------------------------------------
        elif op == "close_chokepoint":
            cid = mod.get("chokepoint")
            if cid not in cp_ids:
                raise ScenarioError(
                    f"{w}: no chokepoint {cid!r} in this world."
                    + _did_you_mean(cid, sorted(cp_ids)))
            was = cp_cap[cid]
            cp_cap[cid] = 0.0
            actions.append({"kind": "chokepoint_capacity", "target": cid,
                            "was": was, "value": 0.0, "op": op})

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
                close_edge(eid, op)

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
                was = cp_cap[cid]
                cp_cap[cid] = was * f
                actions.append({"kind": "chokepoint_capacity", "target": cid,
                                "was": was, "value": cp_cap[cid], "op": op,
                                "factor": f})
            else:
                if eid not in edge_ids:
                    raise ScenarioError(
                        f"{w}: no lane {eid!r} in this world."
                        + _did_you_mean(eid, sorted(edge_ids)))
                if edge_cap[eid] is None:
                    raise ScenarioError(
                        f"{w}: lane {eid!r} is an uncapped sea lane — the "
                        "ocean is not the constraint, the chokepoint is — so "
                        "there is no capacity to scale. Use close_edge to "
                        "shut it, or scale the chokepoint it passes through."
                    )
                was = edge_cap[eid]
                edge_cap[eid] = was * f
                actions.append({"kind": "edge_capacity", "target": eid,
                                "was": was, "value": edge_cap[eid], "op": op,
                                "factor": f})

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
            was = cp_sev[cid]
            cp_sev[cid] = was + sev
            # The action carries the resulting per-tonne premiums so every
            # consumer of the plan — the CLI report, the console panel —
            # can show real numbers without re-deriving them from the world.
            actions.append({
                "kind": "chokepoint_contest", "target": cid,
                "was": was, "value": cp_sev[cid], "op": op, "severity": sev,
                "premiums_per_tonne": {
                    c: round(world.war_risk_premium.get(c, 0.0) * cp_sev[cid],
                             4)
                    for c in sorted(world.commodities)
                },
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
                was = book[(nid, c)]
                book[(nid, c)] = was * f
                actions.append({"kind": kind, "target": nid, "commodity": c,
                                "was": was, "value": book[(nid, c)],
                                "op": op, "factor": f})

    # Drop actions that change nothing — scaling a zero, or closing a lane a
    # previous modification already closed. They are not errors (a blanket
    # "scale all of Ukraine's production" legitimately touches commodities it
    # produces none of), but printing them as impacts would pad the report
    # with non-events.
    return [a for a in actions
            if a["was"] is None or abs(a["was"] - a["value"]) > EPS]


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
    """
    actions = plan(world, scenario)

    edge_cap, cp_cap, cp_sev, prod, dem = {}, {}, {}, {}, {}
    banned = {}          # M13: edge id -> set of commodities barred from it
    for a in actions:
        if a["kind"] == "edge_capacity":
            edge_cap[a["target"]] = a["value"]
        elif a["kind"] == "edge_commodity":
            banned.setdefault(a["target"], set()).add(a["commodity"])
        elif a["kind"] == "chokepoint_capacity":
            cp_cap[a["target"]] = a["value"]
        elif a["kind"] == "chokepoint_contest":
            cp_sev[a["target"]] = a["value"]
        elif a["kind"] == "production":
            prod[(a["target"], a["commodity"])] = a["value"]
        else:
            dem[(a["target"], a["commodity"])] = a["value"]

    nodes = []
    for n in world.nodes:
        p, c = dict(n.production), dict(n.consumption)
        for comm in world.commodities:
            if (n.id, comm) in prod:
                p[comm] = prod[(n.id, comm)]
            if (n.id, comm) in dem:
                c[comm] = dem[(n.id, comm)]
        # Tranches ride through by reference, like `raw`: read-only data
        # nothing in the engine mutates. They are SHARES of demand, so a
        # scaled demand scales every tranche with it and no op needs to
        # touch them — a bigger appetite, the same willingness to pay (M17).
        nodes.append(Node(id=n.id, name=n.name, xy=tuple(n.xy),
                          production=p, consumption=c,
                          tranches=n.tranches))

    # A banned commodity is REMOVED from the lane's list, which is exactly
    # what the solver reads: `build_columns` skips any commodity a lane does
    # not carry, so the ban costs the LP its columns rather than pricing them
    # out. No new schema, no new variables, and `world.edges_for(commodity)`
    # stays true for everything downstream.
    edges = [Edge(id=e.id, frm=e.frm, to=e.to, cost=e.cost,
                  capacity=edge_cap.get(e.id, e.capacity),
                  chokepoints=list(e.chokepoints),
                  commodities=[c for c in e.commodities
                               if c not in banned.get(e.id, ())],
                  mode=e.mode, distance_km=e.distance_km)
             for e in world.edges]

    # `capacity` is the EFFECTIVE ceiling and a scenario may throttle it.
    # `capacity_real` and `modelled_share` are carried through untouched:
    # a blockade does not change how wide the strait is or what mix of cargo
    # uses it, it changes how much of that ceiling is usable. So after a
    # scale_capacity op the product no longer equals `capacity`, on purpose —
    # the loader's product check runs on the DATASET, not on a shocked world.
    chokepoints = [Chokepoint(id=c.id, name=c.name, xy=tuple(c.xy),
                              capacity=cp_cap.get(c.id, c.capacity),
                              capacity_real=c.capacity_real,
                              modelled_share=c.modelled_share,
                              capacity_basis=c.capacity_basis,
                              contested_severity=cp_sev.get(
                                  c.id, c.contested_severity))
                   for c in world.chokepoints]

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
                 war_risk_premium=world.war_risk_premium)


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
        })
        extra = (rec["demand_after"] * rec["delta"]
                 if rec["comparable"] and rec["delta"] is not None else 0.0)
        sbv = short_b.get((nid, comm), 0.0)
        sav = short_a.get((nid, comm), 0.0)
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
        entry["worst_price_pct"] = worst["price_pct"] if worst else None
    d.impact = sorted(by_node.values(),
                      key=lambda e: (-e["extra_cost"], e["node"]))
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
        cost = e.cost + prem * sum(sev.get(cp, 0.0) for cp in e.chokepoints)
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


def verify_prices(world, solution=None, step=0.01, tolerance=1e-4):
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
    """
    if solution is None:
        solution = solver.solve(world)
    out = []
    for p in solution.prices:
        if not p["determinate"]:
            continue
        nid, comm, dem = p["node"], p["commodity"], p["demand"]
        costs = {}
        for label, delta in (("up", step), ("down", -step)):
            bumped = apply(world, {"name": f"verify {nid}", "modifications": [
                {"op": "scale_demand", "node": nid, "commodity": comm,
                 "factor": (dem + delta) / dem}]})
            costs[label] = solver.solve(bumped).total_cost
        up = (costs["up"] - solution.total_cost) / step
        down = (solution.total_cost - costs["down"]) / step
        out.append({
            "node": nid, "commodity": comm,
            "reported": p["price"],
            "measured_up": up, "measured_down": down,
            "kink": abs(up - down) > tolerance,
            "agrees": abs(up - p["price"]) <= tolerance,
        })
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


def _describe(action):
    k, t = action["kind"], action["target"]
    was, now = action["was"], action["value"]
    if k == "chokepoint_contest":
        prem = ", ".join(f"{c} +{v:,.1f}/t"
                         for c, v in action["premiums_per_tonne"].items())
        return (f"{t:<26} CONTESTED severity {was:.2f} -> {now:.2f} "
                f"(war-risk premium: {prem})")
    if k == "chokepoint_capacity":
        tail = "CLOSED" if now <= EPS else f"{now:,.1f} Mt/yr"
        return f"{t:<26} capacity {was:>10,.1f} -> {tail}"
    if k == "edge_capacity":
        head = "  uncapped" if was is None else f"{was:>10,.1f}"
        tail = "CLOSED" if now <= EPS else f"{now:,.1f} Mt/yr"
        return f"{t:<26} capacity {head} -> {tail}"
    if k == "edge_commodity":
        return (f"{t:<26} CLOSED to {action['commodity']} "
                f"(the lane stays open to everything else it carries)")
    label = f"{t} {action['commodity']}"
    return f"{label:<26} {k:<10} {was:>10,.1f} -> {now:,.1f} Mt/yr"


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
    if is_restriction(scenario):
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

    edge_cost = {e.id: e.cost for e in world.edges}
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
    p.add_argument("--verify-prices", action="store_true",
                   help="measure every price in the shocked world by adding "
                        "a tonne of demand and re-solving (slow, exact)")
    args = p.parse_args(argv)

    if args.list:
        return _list_scenarios()
    if not args.scenario:
        p.error("give at least one scenario file, or --list to see them")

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
        "name": " + ".join(s.get("name", "?") for s in scenarios),
        "description": "  ".join(s.get("description", "")
                                 for s in scenarios).strip(),
        "source_file": ", ".join(s["source_file"] for s in scenarios),
        "modifications": [m for s in scenarios for m in s["modifications"]],
    }

    t0 = time.perf_counter()
    try:
        base = solver.solve(world)
        shot = solver.solve(shocked)
    except solver.SolverError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2
    elapsed = time.perf_counter() - t0

    if args.json:
        out = diff(base, shot).as_dict()
        out["scenario"] = combined
        out["actions"] = actions
        json.dump(out, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    report(world, shocked, base, shot, combined, actions, top=args.top)

    if args.verify_prices:
        print()
        print("PRICE VERIFICATION — every price measured, not trusted")
        checks = verify_prices(shocked, shot)
        bad = [c for c in checks if not c["agrees"]]
        kinks = [c for c in checks if c["kink"]]
        print(f"  {len(checks)} determinate prices checked by adding a tonne "
              "of demand and re-solving")
        for c in bad[:10]:
            print(f"  ** {c['node']:<16} {c['commodity']:<10} reports "
                  f"{c['reported']:,.2f}, actually costs "
                  f"{c['measured_up']:,.2f}")
        for c in kinks[:10]:
            print(f"  ~~ {c['node']:<16} {c['commodity']:<10} sits on a "
                  f"kink: one more tonne costs {c['measured_up']:,.2f}, one "
                  f"fewer saves {c['measured_down']:,.2f} — the price is a "
                  "range, not a number")
        if not bad and not kinks:
            print("  all agree, and none sits on a kink.")

    print()
    print(f"two solves in {elapsed * 1000:.0f} ms")
    worst = max(abs(r["residual"])
                for r in solver.conservation_residuals(shocked, shot))
    print(f"worst flow-conservation residual after the shock: {worst:.2e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
