"""engine/world.py — the schema, the loader, and the integrity checks.

WHAT THIS MODULE IS FOR
`data/world.json` is written for humans: every quantity carries its
provenance, so a figure looks like {"value": 464.2, "src": "eia_steo_3d"}
rather than a bare number. That is exactly right for a dataset someone has
to trust, and exactly wrong for a solver that wants to multiply things.

So load() does the translation. It returns a World whose numbers are plain
floats, while the annotated original stays available on `world.raw`. Nothing
downstream has to know about provenance to do arithmetic, and nothing loses
the provenance either.

EDGES ARE UNDIRECTED LANES. A shipping lane between two regions carries
cargo both ways; `from` and `to` are just its endpoints. The solver turns
each lane into two directed arcs at M2. Capacity, where it exists, is a
ceiling on the lane.

INTEGRITY CHECKS — make silent failures loud
A dataset that is subtly wrong is worse than one that fails to load, because
the wrongness comes back dressed as a result. So load() refuses to return a
World it cannot vouch for, and says why in plain English.
"""
import json
from dataclasses import dataclass, field
from pathlib import Path


class WorldIntegrityError(Exception):
    """The dataset is not fit to solve. The message says what and where."""


@dataclass
class Node:
    id: str
    name: str
    xy: tuple
    production: dict          # commodity id -> Mt/yr (float)
    consumption: dict         # commodity id -> Mt/yr (float)


@dataclass
class Edge:
    id: str
    frm: str
    to: str
    cost: float               # cost units per tonne
    capacity: float | None    # Mt/yr, or None for an uncapped sea lane
    chokepoints: list
    commodities: list
    mode: str                 # "sea" or "pipeline"
    distance_km: float


@dataclass
class Chokepoint:
    id: str
    name: str
    xy: tuple
    capacity: float           # Mt/yr, shared across every commodity


@dataclass
class World:
    commodities: list         # list of commodity id strings
    nodes: list               # list[Node]
    edges: list               # list[Edge]
    chokepoints: list         # list[Chokepoint]
    raw: dict                 # the annotated JSON, provenance intact
    warnings: list = field(default_factory=list)

    # -- lookups, so nothing downstream rebuilds these by hand ----------
    def node(self, node_id):
        for n in self.nodes:
            if n.id == node_id:
                return n
        raise KeyError(f"no node {node_id!r}")

    def edge(self, edge_id):
        for e in self.edges:
            if e.id == edge_id:
                return e
        raise KeyError(f"no edge {edge_id!r}")

    def chokepoint(self, cp_id):
        for c in self.chokepoints:
            if c.id == cp_id:
                return c
        raise KeyError(f"no chokepoint {cp_id!r}")

    def producers(self, commodity):
        """Nodes that produce `commodity`, biggest first."""
        out = [n for n in self.nodes if n.production.get(commodity, 0.0) > 0]
        return sorted(out, key=lambda n: -n.production[commodity])

    def consumers(self, commodity):
        """Nodes that consume `commodity`, biggest first."""
        out = [n for n in self.nodes if n.consumption.get(commodity, 0.0) > 0]
        return sorted(out, key=lambda n: -n.consumption[commodity])

    def edges_for(self, commodity):
        return [e for e in self.edges if commodity in e.commodities]

    def edges_through(self, chokepoint_id):
        return [e for e in self.edges if chokepoint_id in e.chokepoints]

    def balance(self, commodity):
        """(total production, total consumption) for a commodity, in Mt/yr.
        A large gap is not an error — demand is inelastic and shortage is
        reported explicitly — but it IS worth seeing before believing a
        result."""
        p = sum(n.production.get(commodity, 0.0) for n in self.nodes)
        c = sum(n.consumption.get(commodity, 0.0) for n in self.nodes)
        return p, c


def _value(field_obj, where):
    """Pull the float out of an annotated quantity {"value":..,"src":..}."""
    if field_obj is None:
        return None
    if isinstance(field_obj, (int, float)):
        return float(field_obj)
    if isinstance(field_obj, dict) and "value" in field_obj:
        return float(field_obj["value"])
    raise WorldIntegrityError(
        f"{where}: expected a number or an annotated quantity like "
        f'{{"value": 1.23, "src": "..."}}, got {field_obj!r}'
    )


def load(path):
    """Read, validate and return the World. Raises WorldIntegrityError with
    a plain-English message rather than returning something half-built."""
    path = Path(path)
    if not path.exists():
        raise WorldIntegrityError(
            f"world dataset not found at {path}. Build it with: "
            "python tools/build_world.py"
        )
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise WorldIntegrityError(f"{path} is not valid JSON: {e}") from e

    version = raw.get("schema_version")
    if version != 1:
        raise WorldIntegrityError(
            f"{path} has schema_version {version!r}; this loader understands "
            "version 1 only"
        )

    problems = []
    warnings = []

    # ---- commodities ------------------------------------------------
    commodities = [c["id"] for c in raw.get("commodities", [])]
    if not commodities:
        raise WorldIntegrityError("the dataset declares no commodities")
    if len(set(commodities)) != len(commodities):
        problems.append(f"duplicate commodity ids in {commodities}")
    units = {c.get("unit") for c in raw["commodities"]}
    if len(units) != 1:
        problems.append(
            f"commodities do not share one unit: {sorted(units)}. Every "
            "quantity must be in the same unit or the chokepoint ceilings "
            "are meaningless."
        )
    world_unit = raw.get("unit")
    if world_unit and units and world_unit not in units:
        problems.append(
            f"the dataset says its unit is {world_unit!r} but its "
            f"commodities say {sorted(units)}"
        )

    # ---- nodes ------------------------------------------------------
    nodes = []
    seen_nodes = set()
    for n in raw.get("nodes", []):
        nid = n.get("id")
        if not nid:
            problems.append(f"a node has no id: {n!r}")
            continue
        if nid in seen_nodes:
            problems.append(f"duplicate node id {nid!r}")
        seen_nodes.add(nid)

        prod, cons = {}, {}
        for label, target in (("production", prod), ("consumption", cons)):
            for c, qty in (n.get(label) or {}).items():
                if c not in commodities:
                    problems.append(
                        f"node {nid!r} declares {label} of unknown commodity "
                        f"{c!r}"
                    )
                    continue
                v = _value(qty, f"node {nid!r} {label}[{c!r}]")
                if v < 0:
                    problems.append(
                        f"node {nid!r} has negative {label} of {c!r}: {v}"
                    )
                target[c] = v
        missing = [c for c in commodities if c not in prod or c not in cons]
        if missing:
            problems.append(
                f"node {nid!r} is missing production/consumption entries for "
                f"{missing} — every node must state a figure for every "
                "commodity, even if it is zero, so a gap can never be "
                "mistaken for a zero"
            )
        nodes.append(Node(id=nid, name=n.get("name", nid),
                          xy=tuple(n.get("xy", (0, 0))),
                          production=prod, consumption=cons))

    # ---- chokepoints -------------------------------------------------
    chokepoints = []
    seen_cps = set()
    for c in raw.get("chokepoints", []):
        cid = c.get("id")
        if not cid:
            problems.append(f"a chokepoint has no id: {c!r}")
            continue
        if cid in seen_cps:
            problems.append(f"duplicate chokepoint id {cid!r}")
        seen_cps.add(cid)
        cap = _value(c.get("capacity"), f"chokepoint {cid!r} capacity")
        if cap is None or cap <= 0:
            problems.append(
                f"chokepoint {cid!r} has capacity {cap!r}; a chokepoint with "
                "no positive ceiling cannot constrain anything"
            )
        chokepoints.append(Chokepoint(id=cid, name=c.get("name", cid),
                                      xy=tuple(c.get("xy", (0, 0))),
                                      capacity=cap))

    # ---- edges -------------------------------------------------------
    edges = []
    seen_edges = set()
    for e in raw.get("edges", []):
        eid = e.get("id")
        if not eid:
            problems.append(f"an edge has no id: {e!r}")
            continue
        if eid in seen_edges:
            problems.append(f"duplicate edge id {eid!r}")
        seen_edges.add(eid)

        frm, to = e.get("from"), e.get("to")
        if frm not in seen_nodes:
            problems.append(f"edge {eid!r} starts at unknown node {frm!r}")
        if to not in seen_nodes:
            problems.append(f"edge {eid!r} ends at unknown node {to!r}")
        if frm == to:
            problems.append(f"edge {eid!r} is a self-loop at {frm!r}")

        for cp in e.get("chokepoints", []):
            if cp not in seen_cps:
                problems.append(
                    f"edge {eid!r} passes through unknown chokepoint {cp!r}"
                )
        ecomms = e.get("commodities", [])
        if not ecomms:
            problems.append(f"edge {eid!r} carries no commodities")
        for c in ecomms:
            if c not in commodities:
                problems.append(
                    f"edge {eid!r} carries unknown commodity {c!r}"
                )

        cost = _value(e.get("cost"), f"edge {eid!r} cost")
        if cost is None or cost < 0:
            problems.append(f"edge {eid!r} has cost {cost!r}; must be >= 0")
        cap = _value(e.get("capacity"), f"edge {eid!r} capacity")
        if cap is not None and cap <= 0:
            problems.append(
                f"edge {eid!r} has capacity {cap!r}. Use null for an uncapped "
                "sea lane; zero would mean a lane that exists but can carry "
                "nothing, which is a closure, not a capacity."
            )
        edges.append(Edge(id=eid, frm=frm, to=to, cost=cost, capacity=cap,
                          chokepoints=list(e.get("chokepoints", [])),
                          commodities=list(ecomms),
                          mode=e.get("mode", "sea"),
                          distance_km=_value(e.get("distance_km"),
                                             f"edge {eid!r} distance_km")))

    if problems:
        raise WorldIntegrityError(
            f"{path} failed {len(problems)} integrity check(s):\n  - "
            + "\n  - ".join(problems)
        )

    world = World(commodities=commodities, nodes=nodes, edges=edges,
                  chokepoints=chokepoints, raw=raw, warnings=warnings)

    # ---- reachability: can every consumer actually be supplied? ------
    # Checked per commodity, because a lane that carries grain may not carry
    # LNG. An unreachable consumer is not a crash — it is a guaranteed
    # shortage, and the solver would report it as one. But it almost always
    # means a missing edge rather than a real siege, so it is loud.
    for commodity in commodities:
        adj = {}
        for e in world.edges_for(commodity):
            adj.setdefault(e.frm, set()).add(e.to)
            adj.setdefault(e.to, set()).add(e.frm)   # lanes are undirected
        sources = {n.id for n in world.producers(commodity)}
        if not sources:
            problems.append(
                f"no node produces {commodity!r} — the whole commodity is "
                "unsupplied"
            )
            continue
        seen, stack = set(sources), list(sources)
        while stack:
            cur = stack.pop()
            for nxt in adj.get(cur, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        stranded = [n.id for n in world.consumers(commodity)
                    if n.id not in seen]
        if stranded:
            problems.append(
                f"these consumers of {commodity!r} cannot be reached from any "
                f"producer: {stranded}. Either a lane is missing or they are "
                "guaranteed to go short."
            )

    # ---- orphan nodes: connected to nothing at all -------------------
    touched = set()
    for e in edges:
        touched.add(e.frm)
        touched.add(e.to)
    orphans = sorted(seen_nodes - touched)
    if orphans:
        problems.append(f"these nodes have no edges at all: {orphans}")

    if problems:
        raise WorldIntegrityError(
            f"{path} failed {len(problems)} integrity check(s):\n  - "
            + "\n  - ".join(problems)
        )

    # ---- non-fatal notes ---------------------------------------------
    for commodity in commodities:
        p, c = world.balance(commodity)
        if c > 0 and abs(p - c) / c > 0.25:
            warnings.append(
                f"{commodity}: world production {p:,.0f} Mt/yr vs consumption "
                f"{c:,.0f} Mt/yr ({(p - c) / c:+.0%}). Demand is inelastic, "
                "so a deficit will surface as shortage rather than an error — "
                "but a gap this size usually means the curated figures are "
                "inconsistent, not that the world is starving."
            )

    # The measure trap, surfaced rather than buried: crude-only and
    # total-liquids figures must never be compared as if they were the same
    # quantity. build_world.py tags the mismatched ones; say so out loud.
    mixed = sorted({
        n["id"] for n in raw.get("nodes", [])
        for label in ("production", "consumption")
        for qty in (n.get(label) or {}).values()
        if isinstance(qty, dict)
        and str(qty.get("src", "")).endswith(":total_liquids")
    })
    if mixed:
        warnings.append(
            "these nodes carry at least one oil figure measured as TOTAL "
            f"PETROLEUM LIQUIDS rather than crude only: {mixed}. The two are "
            "different quantities from different source tables; treat "
            "cross-node oil comparisons involving them as approximate."
        )

    return world
