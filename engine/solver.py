"""engine/solver.py — solve the world's cheapest shipping plan.

WHAT THIS DOES, IN PLAIN ENGLISH
Given a world (who produces what, who needs what, which lanes exist and what
they cost), find the cheapest way to move everything so that demand is met
wherever it can be. What comes back is not just a total: it is who ships to
whom through where, who goes short, how full each chokepoint is, and what one
more tonne would cost at every node.

That last number — the price — is not calculated separately. It falls out of
the optimisation as a by-product, and the whole economics story of the
project rests on that. See "PRICES ARE DUALS" below.

ONE JOINT LP, NOT THREE SEPARATE ONES
The kickoff says "minimum-cost flow per commodity". Taken literally that
would mean three independent solves. It cannot be done that way, because a
chokepoint is ONE ceiling shared by oil, LNG and grain — Suez does not have
a separate canal for wheat. If the three were solved independently, each
would have to be handed its own private slice of Hormuz, and the slice would
have to be guessed in advance. That guess would then determine the answer,
which defeats the point.

So this is a single multi-commodity min-cost flow: three commodities sharing
one network and one set of chokepoint ceilings. It is still a minimum-cost
flow and still one call to HiGHS (a few hundred variables, milliseconds),
but the commodities now compete for the squeeze, which is the behaviour the
project exists to study.

THE FORMULATION — and the trap it is built to avoid
Variables:
    f[edge, commodity, direction]   tonnes moved along a lane, per year
    p[node, commodity]              production actually USED (0 .. capacity)
    s[node, commodity]              unmet demand, at a painful penalty

Constraints:
    balance, per node and commodity (EQUALITY):
        inflow - outflow + production + shortage = consumption
    chokepoint capacity, per chokepoint (INEQUALITY):
        everything squeezing through it, summed across all commodities <= cap
    edge capacity, per capped lane (INEQUALITY):
        both directions and all commodities on that lane <= cap

Production is a CAPACITY and shortage is an explicit variable. That is not
decoration — it is what makes the prices mean anything. Probed at M0 against
the scipy installed here: if production is instead fixed exactly equal to
consumption, the balance equalities become linearly dependent (they must sum
to zero), the dual vector is defined only up to an additive constant, and
HiGHS returns an arbitrary level — in the probe, a price of ZERO at the
consuming node. Both variables add columns that break the dependency. The
full probe is written up in CLAUDE.md.

PRICES ARE DUALS
The dual value on a node's balance constraint answers: "if this node needed
one more tonne, how much more would the whole world have to spend?" That is
the marginal delivered cost — the price proxy. It is read straight from
`res.eqlin.marginals` and passed through unchanged, and the Solution carries
the raw duals alongside the prices so any number on screen can be traced
back. Congestion rents on the chokepoints come from `res.ineqlin.marginals`
the same way: HiGHS reports them negative, so the rent is the magnitude.
"""
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

# What it costs to leave one tonne of demand unmet. It has to be far above
# the most expensive way to actually deliver a tonne, or the solver will
# discover that starving a region is cheaper than shipping to it — a
# perfectly optimal answer to the wrong question. The most expensive single
# lane in the dataset is about 20; a worst-case multi-hop path is well under
# 100. 1000 leaves a wide margin and keeps shortage prices readable.
SHORTAGE_PENALTY = 1000.0

# What it costs to move one tonne THROUGH a node without producing or
# consuming it there — port fees, lightering, demurrage, re-loading.
#
# This is not decoration either. Without it, a min-cost flow treats every
# intermediate port as a free relay, and the first build did exactly that:
# 536 Mt of crude "exported" by India, because Gulf -> India -> Southeast
# Asia -> China summed to slightly fewer kilometres than the direct lane.
# Hand-estimated distances do not perfectly satisfy the triangle inequality
# (DATA_NOTES.md, fix #2), so near-ties like that are everywhere, and
# without a handling charge the solver breaks them arbitrarily — producing
# node balance sheets that are nonsense even when the total cost is right.
#
# At 1.0 per tonne it is about a tenth of a long-haul voyage, which is the
# right order for real transshipment, and it makes direct shipping win the
# near-ties it should win.
TRANSSHIPMENT_COST = 1.0

# Anything below this is solver noise, not a shipment.
EPS = 1e-9

FORWARD, BACKWARD = 0, 1


@dataclass
class Solution:
    """Everything the solve produced, as data. Never a drawing."""
    total_cost: float
    flows: list = field(default_factory=list)
    shortages: list = field(default_factory=list)
    prices: list = field(default_factory=list)
    duals: list = field(default_factory=list)
    utilizations: list = field(default_factory=list)
    production_used: list = field(default_factory=list)
    status: str = ""

    def flow_on(self, edge_id, commodity=None):
        """Total tonnes moved along a lane, optionally for one commodity."""
        return sum(f["volume"] for f in self.flows
                   if f["edge"] == edge_id
                   and (commodity is None or f["commodity"] == commodity))

    def price_at(self, node_id, commodity):
        for p in self.prices:
            if p["node"] == node_id and p["commodity"] == commodity:
                return p["price"]
        raise KeyError(f"no price for {node_id!r}/{commodity!r}")

    def shortage_at(self, node_id, commodity):
        for s in self.shortages:
            if s["node"] == node_id and s["commodity"] == commodity:
                return s["volume"]
        return 0.0

    def utilization_of(self, chokepoint_id):
        for u in self.utilizations:
            if u["chokepoint"] == chokepoint_id:
                return u
        raise KeyError(f"no utilization for {chokepoint_id!r}")


class SolverError(Exception):
    """The LP did not produce a usable answer, and here is why."""


def _index(world):
    """Lay out the LP's columns in a fixed, sorted order.

    The order is deterministic on purpose: identical input must produce
    identical output, bit for bit, or every before/after comparison the
    project makes becomes meaningless.
    """
    commodities = sorted(world.commodities)
    edges = sorted(world.edges, key=lambda e: e.id)
    nodes = sorted(world.nodes, key=lambda n: n.id)

    flow_cols, prod_cols, short_cols = {}, {}, {}
    transit_cols, domestic_cols = {}, {}
    col = 0
    for e in edges:
        for c in commodities:
            if c not in e.commodities:
                continue
            for d in (FORWARD, BACKWARD):
                flow_cols[(e.id, c, d)] = col
                col += 1
    for n in nodes:
        for c in commodities:
            prod_cols[(n.id, c)] = col
            col += 1
    for n in nodes:
        for c in commodities:
            short_cols[(n.id, c)] = col
            col += 1
    for n in nodes:
        for c in commodities:
            transit_cols[(n.id, c)] = col
            col += 1
    for n in nodes:
        for c in commodities:
            domestic_cols[(n.id, c)] = col
            col += 1
    return (commodities, edges, nodes, flow_cols, prod_cols, short_cols,
            transit_cols, domestic_cols, col)


def solve(world):
    """Solve the world's equilibrium. One snapshot, no time steps.

    Deliberately takes no time/period argument: Phase 1 is a single-period
    static model by decision (kickoff §2), and the invariants test enforces
    that this signature stays that way.
    """
    (commodities, edges, nodes, flow_cols, prod_cols, short_cols,
     transit_cols, domestic_cols, n_cols) = _index(world)

    edge_by_id = {e.id: e for e in edges}
    node_by_id = {n.id: n for n in nodes}

    # ---- objective ---------------------------------------------------
    cost = np.zeros(n_cols)
    for (eid, _c, _d), col in flow_cols.items():
        cost[col] = edge_by_id[eid].cost
    # Production itself is free here: the dataset carries transport costs,
    # not wellhead costs, so "delivered cost" means the cost of moving it.
    for col in short_cols.values():
        cost[col] = SHORTAGE_PENALTY
    for col in transit_cols.values():
        cost[col] = TRANSSHIPMENT_COST

    # ---- bounds ------------------------------------------------------
    bounds = [(0.0, None)] * n_cols
    for n in nodes:
        for c in commodities:
            # Production is a CEILING, not a quota. This is one of the two
            # columns that make the duals well-posed.
            bounds[prod_cols[(n.id, c)]] = (0.0, n.production.get(c, 0.0))
            # Shortage can never exceed the demand it fails to meet. Beyond
            # keeping the number meaningful, this bound closes a loophole:
            # a node with no demand gets shortage forced to zero, so unmet
            # demand can never be laundered into exportable supply.
            bounds[short_cols[(n.id, c)]] = (0.0, n.consumption.get(c, 0.0))

    # ---- balance equalities, TWO rows per (node, commodity) ----------
    # The node is split so that passing THROUGH it costs something, while
    # producing, consuming, importing and exporting stay free:
    #   IN  : sum(inflow) + shortage + domestic - transit = consumption
    #   OUT : production + transit - domestic - sum(outflow) = 0
    #
    # Two internal arcs connect the halves:
    #   transit   IN -> OUT, costs TRANSSHIPMENT_COST. Only cargo that
    #             ARRIVES and then LEAVES pays it — that is the relay.
    #   domestic  OUT -> IN, free. This is how local production reaches
    #             local demand.
    #
    # The `domestic` arc is not optional, and leaving it out is a subtle
    # disaster. Without it, production enters at OUT and consumption is
    # drawn at IN with no path between them, so a country cannot consume
    # what it produces. The first build did exactly that, and the US was
    # forced to export 468 Mt of its own crude to Canada and buy 461 Mt
    # straight back — a perfectly balanced, perfectly optimal, physically
    # absurd answer. Nothing in the totals looked wrong; only the lane
    # list gave it away.
    #
    # Cargo cannot dodge the transit charge through `domestic`, because
    # `domestic` runs the wrong way (OUT -> IN): reaching OUT from an
    # inflow still requires the priced transit arc.
    in_rows = [(n.id, c) for n in nodes for c in commodities]
    out_rows = [(n.id, c) for n in nodes for c in commodities]
    in_of = {key: i for i, key in enumerate(in_rows)}
    out_of = {key: len(in_rows) + i for i, key in enumerate(out_rows)}

    r, cix, val = [], [], []
    for (eid, c, d), col in flow_cols.items():
        e = edge_by_id[eid]
        leaves, arrives = (e.frm, e.to) if d == FORWARD else (e.to, e.frm)
        # leaving draws on the origin's OUT row; arriving fills the
        # destination's IN row
        r.append(out_of[(leaves, c)]);  cix.append(col); val.append(-1.0)
        r.append(in_of[(arrives, c)]);  cix.append(col); val.append(+1.0)
    for (nid, c), col in prod_cols.items():
        r.append(out_of[(nid, c)]); cix.append(col); val.append(+1.0)
    for (nid, c), col in short_cols.items():
        r.append(in_of[(nid, c)]); cix.append(col); val.append(+1.0)
    for (nid, c), col in transit_cols.items():
        r.append(in_of[(nid, c)]);  cix.append(col); val.append(-1.0)
        r.append(out_of[(nid, c)]); cix.append(col); val.append(+1.0)
    for (nid, c), col in domestic_cols.items():
        r.append(in_of[(nid, c)]);  cix.append(col); val.append(+1.0)
        r.append(out_of[(nid, c)]); cix.append(col); val.append(-1.0)

    n_eq = len(in_rows) + len(out_rows)
    A_eq = coo_matrix((val, (r, cix)), shape=(n_eq, n_cols)).tocsr()
    b_eq = np.concatenate([
        np.array([node_by_id[nid].consumption.get(c, 0.0)
                  for nid, c in in_rows]),
        np.zeros(len(out_rows)),
    ])

    # ---- capacity inequalities --------------------------------------
    # Chokepoints first, then capped lanes. Both are shared ceilings: every
    # commodity and both directions count against the same number.
    ub_rows = []          # (kind, id) so the duals can be attributed later
    r2, c2, v2, b_ub = [], [], [], []

    for cp in sorted(world.chokepoints, key=lambda c: c.id):
        row = len(ub_rows)
        touched = False
        for e in world.edges_through(cp.id):
            for c in commodities:
                for d in (FORWARD, BACKWARD):
                    col = flow_cols.get((e.id, c, d))
                    if col is not None:
                        r2.append(row); c2.append(col); v2.append(1.0)
                        touched = True
        if touched:
            ub_rows.append(("chokepoint", cp.id))
            b_ub.append(cp.capacity)

    for e in edges:
        if e.capacity is None:
            continue
        row = len(ub_rows)
        touched = False
        for c in commodities:
            for d in (FORWARD, BACKWARD):
                col = flow_cols.get((e.id, c, d))
                if col is not None:
                    r2.append(row); c2.append(col); v2.append(1.0)
                    touched = True
        if touched:
            ub_rows.append(("edge", e.id))
            b_ub.append(e.capacity)

    if ub_rows:
        A_ub = coo_matrix((v2, (r2, c2)),
                          shape=(len(ub_rows), n_cols)).tocsr()
        b_ub = np.array(b_ub)
    else:
        A_ub, b_ub = None, None

    # ---- solve --------------------------------------------------------
    res = linprog(c=cost, A_eq=A_eq, b_eq=b_eq, A_ub=A_ub, b_ub=b_ub,
                  bounds=bounds, method="highs")
    if not res.success:
        raise SolverError(
            f"the LP did not solve: {res.message} (status {res.status}). "
            "With shortage variables present the problem should always be "
            "feasible, so this usually means the world data is malformed "
            "rather than the world being impossible."
        )

    x = res.x

    # ---- read the answer back out ------------------------------------
    flows = []
    for (eid, c, d), col in sorted(flow_cols.items()):
        v = float(x[col])
        if v <= EPS:
            continue
        e = edge_by_id[eid]
        frm, to = (e.frm, e.to) if d == FORWARD else (e.to, e.frm)
        flows.append({
            "edge": eid, "commodity": c, "volume": v,
            "from": frm, "to": to,
            "direction": "forward" if d == FORWARD else "backward",
            "chokepoints": list(e.chokepoints),
            "cost": e.cost * v,
        })

    shortages = [
        {"node": nid, "commodity": c, "volume": float(x[col])}
        for (nid, c), col in sorted(short_cols.items())
        if x[col] > EPS
    ]
    production_used = [
        {"node": nid, "commodity": c, "volume": float(x[col]),
         "capacity": node_by_id[nid].production.get(c, 0.0)}
        for (nid, c), col in sorted(prod_cols.items())
        if x[col] > EPS
    ]

    # PRICES ARE DUALS — read straight off the balance constraints and
    # passed through unchanged. `duals` keeps the raw number so the price
    # on screen can always be traced back to the solve that produced it.
    # The IN row is the one that answers "what would one more tonne of
    # demand HERE cost the world?", so its dual is the delivered price.
    #
    # DETERMINACY: the dual answers "what would one more tonne of demand
    # HERE cost?". Where a node has no demand for a commodity, that question
    # has no determinate answer — the dual is pinned only to a range by the
    # node's internal arcs, and HiGHS returns an arbitrary point in it. In a
    # test, a node producing 10 and consuming 0 came back at -1.0, which is
    # simply the bottom of its feasible range and means nothing.
    #
    # Such a number must never be printed as "the price of crude there". So
    # each price is marked `determinate`, and the report shows only those.
    marginals = np.asarray(res.eqlin.marginals, dtype=float)
    duals, prices = [], []
    for i, (nid, c) in enumerate(in_rows):
        value = float(marginals[i])
        demand = node_by_id[nid].consumption.get(c, 0.0)
        duals.append({"node": nid, "commodity": c, "value": value})
        prices.append({"node": nid, "commodity": c, "price": value,
                       "demand": demand, "determinate": demand > EPS})

    # Congestion rents. HiGHS reports bound marginals negative; the rent a
    # chokepoint earns per tonne is the magnitude.
    rents = {}
    if ub_rows:
        ub_marg = np.asarray(res.ineqlin.marginals, dtype=float)
        for i, (kind, ident) in enumerate(ub_rows):
            rents[(kind, ident)] = abs(float(ub_marg[i]))

    utilizations = []
    for cp in sorted(world.chokepoints, key=lambda c: c.id):
        used = sum(f["volume"] for f in flows if cp.id in f["chokepoints"])
        utilizations.append({
            "chokepoint": cp.id,
            "name": cp.name,
            "used": used,
            "capacity": cp.capacity,
            "utilization": used / cp.capacity if cp.capacity else 0.0,
            "congestion_rent": rents.get(("chokepoint", cp.id), 0.0),
        })

    return Solution(
        total_cost=float(res.fun),
        flows=flows,
        shortages=shortages,
        prices=prices,
        duals=duals,
        utilizations=utilizations,
        production_used=production_used,
        status=str(res.message),
    )


def conservation_residuals(world, solution):
    """Re-derive every node's balance from the REPORTED flows and report the
    error. This deliberately recomputes from `solution.flows` rather than
    trusting the LP: it checks that what the solver did and what the
    Solution says are the same thing. A silent mismatch between them would
    make every downstream number a fiction.

    residual = (production + inflow) - (consumption + outflow + shortage)
    """
    out = []
    for n in sorted(world.nodes, key=lambda n: n.id):
        for c in sorted(world.commodities):
            produced = sum(p["volume"] for p in solution.production_used
                           if p["node"] == n.id and p["commodity"] == c)
            inflow = sum(f["volume"] for f in solution.flows
                         if f["to"] == n.id and f["commodity"] == c)
            outflow = sum(f["volume"] for f in solution.flows
                          if f["from"] == n.id and f["commodity"] == c)
            short = solution.shortage_at(n.id, c)
            consumed = n.consumption.get(c, 0.0)
            residual = (produced + inflow + short) - (consumed + outflow)
            out.append({"node": n.id, "commodity": c,
                        "residual": float(residual)})
    return out
