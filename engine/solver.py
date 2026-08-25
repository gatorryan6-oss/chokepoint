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

PRICES ARE DUALS — BUT DEMAND TOUCHES TWO OF THEM (corrected at M3.5)
A price answers: "if this node needed one more tonne, how much more would
the whole world have to spend?" That is the marginal delivered cost, and it
is read off the solver's duals rather than calculated separately.

M2 read the dual on the node's IN row and stopped there. That is right only
while the node is actually receiving something. Demand appears in the LP
TWICE — as the right-hand side of the IN row, and as the upper bound on that
node's shortage variable, since you cannot fail to deliver more than was
wanted — so the price is the sum of both duals:

    price = res.eqlin.marginals[IN row] + res.upper.marginals[shortage col]

The second term is zero unless the shortage sits at that bound, which means
the region is receiving nothing at all. When it does, the two sum to exactly
SHORTAGE_PENALTY. Measured with Hormuz shut: south_africa came back with an
IN-row dual of 1,003.50, a bound dual of -3.50, and a true marginal cost —
found by adding a tonne of demand and re-solving — of exactly 1,000.00.

Both terms are the solver's own output, so the rule that a price is never an
invented calculation still holds; the Solution carries `dual` and
`shortage_bound_dual` on every price record so the sum can be checked.
Congestion rents on the chokepoints come from `res.ineqlin.marginals` the
same way: HiGHS reports them negative, so the rent is the magnitude.

TRANCHED DEMAND (M17) — the same identity, generalised, and re-probed
A node's demand may carry a value structure: tranches, each a SHARE of the
demand with a per-tonne VALUE — what an unserved tonne costs that slice's
buyer. Each tranche gets its own shortage column, bounded by share x demand
and costed at its value, so the LP drops the cheapest-to-lose buyers first
and "some paid, most did not" is something it can choose. Demand absent a
tranche block gets ONE implicit tranche at SHORTAGE_PENALTY — bit-exact the
pre-M17 LP, test-pinned.

The price identity becomes (probed at M17 against scipy 1.18.1, all five
regimes — slack, interior, at-bound, cut-off, exactly-at-a-boundary —
agreeing with perturb-and-resolve to 1e-6):

    price = dual(IN row) + sum_k share_k * upper_dual(tranche_k)

because demand's second appearance is now SEVERAL bounds, and one more
tonne of demand raises each by its share. That pro-rata tonne is exactly
the question `shock.verify_prices` already asks (it perturbs via
scale_demand, which scales every tranche with the demand), so the referee
needed no change. `shortage_bound_dual` on a price record is the weighted
SUM, keeping the M3.5 record shape; the per-tranche duals are in
`shortage_detail`. At a cut-off tranched node the price lands on
sum_k share_k * value_k — the demand-weighted average of what its buyers
would have paid — instead of a flat penalty. The probe also found the
engineered tranche-boundary case is NOT a kink for the pro-rata question
(the bounds move WITH demand); the old kinds of kink are unchanged and
verify_prices remains the referee.
"""
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix, vstack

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
#
# RAISED 1e-9 -> 1e-6 AT M7, by the human's decision. This is a REPORTING
# threshold, not part of the LP: the optimum, the duals and the total cost are
# untouched — it only decides what is small enough to be called nothing.
#
# 1e-9 Mt is one kilogram, and M7's measured distances made the LP return a
# uae->india crude flow of 5.97e-08 Mt — 60 kg a year. That is residue from
# the simplex, not cargo, and it reached solution.flows, the CLI and the map,
# where it drew an arc whose volume rounded to 0.0.
#
# 1e-6 Mt is one tonne per year, still 100x finer than the 4-decimal
# precision the dataset itself stores (1e-4 Mt = 100 t), so no quantity the
# data can express is at risk of being dropped.
EPS = 1e-6

# How far the canonical plan is allowed to drift from the true optimum
# before we treat it as a real problem rather than floating-point dust.
# Measured across all seven shipped scenarios: 1e-12 to 1e-10.
TIE_BREAK_TOL = 1e-6

FORWARD, BACKWARD = 0, 1


def tranches_of(node, commodity):
    """The demand tranches of (node, commodity) — explicit if the dataset
    states them, otherwise ONE implicit tranche covering all demand at
    SHORTAGE_PENALTY, which is exactly the pre-M17 model. Every consumer of
    tranche structure goes through here so the default lives in one place.
    """
    explicit = node.tranches.get(commodity) if node.tranches else None
    if explicit:
        return explicit
    return [{"label": "demand", "share": 1.0, "value": SHORTAGE_PENALTY}]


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
    # M17: per-tranche shortage records, ADDED beside the aggregate —
    # `shortages` keeps its locked M0 shape (the sum over tranches) so every
    # existing consumer survives; this carries the composition. A test pins
    # aggregate == sum of detail.
    shortage_detail: list = field(default_factory=list)
    status: str = ""
    tie_broken: bool = True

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

    def shortage_detail_at(self, node_id, commodity):
        """The per-tranche records for (node, commodity), in canonical
        (descending-value) order. Empty for untranched demand that is fully
        served — the aggregate is the record there."""
        return [s for s in self.shortage_detail
                if s["node"] == node_id and s["commodity"] == commodity]

    def utilization_of(self, chokepoint_id):
        for u in self.utilizations:
            if u["chokepoint"] == chokepoint_id:
                return u
        raise KeyError(f"no utilization for {chokepoint_id!r}")


class SolverError(Exception):
    """The LP did not produce a usable answer, and here is why."""


def _break_ties(cost, A_eq, b_eq, A_ub, b_ub, bounds, res):
    """Pick ONE canonical plan out of the many that cost the same (M3.5).

    THE BUG THIS FIXES. Several routes in the dataset cost exactly the same
    amount — australia->china plus canada->japan is 16.0, and so is
    australia->japan plus canada->china — because the lane distances are
    hand-estimated round numbers. The LP is genuinely indifferent, so HiGHS
    returns whichever it happened to land on. That is fine for one solve and
    ruinous for a diff: measured at M3, closing a lane that carries NOTHING
    left total cost unchanged to twelve decimal places and moved zero
    prices, yet still shuffled 73.7 Mt between those tied routes. The report
    then presented that as cargo "rerouting" because of the shock.

    THE FIX. Solve twice. The first solve finds the cheapest cost. The
    second re-solves with that cost as a hard ceiling and a different
    objective: minimise a fixed weighted sum of the columns. The weights are
    arbitrary, and that is the point. They are not meant to mean anything;
    they are meant to be the SAME arbitrary preference every time, so a tie
    resolves the same way in the baseline and in the shocked world, and the
    diff shows only cargo that actually moved.

    WHY THE WEIGHTS ARE SQUARES AND NOT JUST THE COLUMN NUMBER. The obvious
    choice, weight = column index, does not work, and the australia/canada
    swap above is exactly what it fails on. Swapping an outer pair of
    columns a < d for an inner pair b < c leaves an index-weighted sum
    unchanged whenever a + d == b + c, which happens by coincidence often
    enough to matter: it still left 2 of the 52 idle-lane probes shuffling
    57.8 Mt. Squaring removes it. A swap would then need a + d == b + c AND
    a^2 + d^2 == b^2 + c^2 at once, and those two together force {a,d} to be
    {b,c} — impossible for distinct columns. Measured with squares: all 52
    probes move 0.0 Mt (worst residual 1.6e-10). The weights are scaled into
    (1, 2] so the second objective stays well conditioned.

    The ceiling is the first plan's own computed cost rather than `res.fun`,
    so the first plan is always feasible for the second solve and the
    second can never return anything dearer. Measured drift across all seven
    shipped scenarios: 1e-12 to 1e-10, i.e. nothing.

    Costs one extra HiGHS call — about 12 ms on the full world, taking a
    solve from roughly 12 ms to 25 ms.

    Returns (x, tie_broken). If the second solve fails for any reason the
    first plan is returned unchanged with tie_broken False, so a solve never
    fails over a cosmetic stage — but `Solution.tie_broken` says so, rather
    than the nondeterminism creeping back in silently.
    """
    n = len(cost)
    ceiling = float(cost @ res.x)
    cost_row = csr_matrix(np.asarray(cost, dtype=float).reshape(1, -1))
    if A_ub is None:
        A2, b2 = cost_row, np.array([ceiling])
    else:
        A2 = vstack([A_ub, cost_row]).tocsr()
        b2 = np.concatenate([np.asarray(b_ub, dtype=float), [ceiling]])

    weights = 1.0 + (np.arange(1, n + 1, dtype=float) / (n + 1)) ** 2
    canonical = linprog(c=weights, A_eq=A_eq, b_eq=b_eq, A_ub=A2, b_ub=b2,
                        bounds=bounds, method="highs")
    if not canonical.success:
        return res.x, False

    drift = float(cost @ canonical.x) - float(res.fun)
    if drift > TIE_BREAK_TOL + 1e-9 * abs(float(res.fun)):
        raise SolverError(
            f"the tie-breaking solve returned a plan costing {drift:g} more "
            "than the optimum, which means the cost ceiling is not holding. "
            "The plan would look canonical while being wrong; refusing it."
        )
    return canonical.x, True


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
    # M17: one shortage column PER TRANCHE, in the dataset's canonical
    # (descending-value) order. Untranched demand emits exactly one column
    # here, in exactly the pre-M17 position — which is what makes the
    # absent-tranches world bit-identical, and it is test-pinned. Note the
    # layout SHIFTS when tranches are added: the M3.5 tie-break weighs
    # columns by index, so exact ties may re-break into a different equally
    # cheap plan when data gains tranches. That is expected and harmless
    # (freight_delta 0); the M18 write-up says so.
    for n in nodes:
        for c in commodities:
            short_cols[(n.id, c)] = [col + k
                                     for k in range(len(tranches_of(n, c)))]
            col += len(tranches_of(n, c))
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
    # M17: an unserved tonne costs its TRANCHE's value — the willingness to
    # pay of the buyer who goes without. Untranched demand pays the uniform
    # SHORTAGE_PENALTY via the implicit single tranche, unchanged.
    for (nid, c), cols in short_cols.items():
        for t, col in zip(tranches_of(node_by_id[nid], c), cols):
            cost[col] = t["value"]
    for col in transit_cols.values():
        cost[col] = TRANSSHIPMENT_COST

    # ---- war-risk premium on CONTESTED chokepoints (M12) -------------
    # A contested strait does not narrow; it frightens, and the market
    # prices the fear per transit. Each (edge, commodity) column whose edge
    # transits a contested chokepoint pays the world's per-tonne premium
    # for that commodity, times the severity — once per contested passage,
    # because a voyage through two contested straits buys two premiums.
    # The premium lands in the SAME cost vector the tie-break reuses for
    # its ceiling row, so both HiGHS calls see identical economics (probed
    # at M12). When nothing is contested this whole block adds nothing and
    # the LP is bit-identical to the pre-M12 one — the baseline is never
    # contested, so severity 0 being an exact no-op is load-bearing.
    contested = {cp.id: cp.contested_severity for cp in world.chokepoints
                 if cp.contested_severity > 0.0}
    war_extra = {}
    if contested:
        premium = world.war_risk_premium
        for (eid, c, _d), col in flow_cols.items():
            sev = sum(contested.get(cpid, 0.0)
                      for cpid in edge_by_id[eid].chokepoints)
            if sev > 0.0:
                extra = sev * premium.get(c, 0.0)
                if extra:
                    cost[col] += extra
                    war_extra[(eid, c)] = extra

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
            # M17: each tranche is bounded by ITS slice, share x demand —
            # shares of demand, so a scaled demand scales every tranche and
            # the bounds still sum to the whole demand.
            dem = n.consumption.get(c, 0.0)
            for t, col in zip(tranches_of(n, c), short_cols[(n.id, c)]):
                bounds[col] = (0.0, t["share"] * dem)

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
    for (nid, c), cols in short_cols.items():
        for col in cols:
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

    # Among all the plans that cost the optimum, take a canonical one, so
    # that comparing two worlds shows cargo that MOVED rather than cargo the
    # solver was indifferent about. `total_cost` stays the first solve's
    # exact optimum and the duals stay the first solve's duals — for a given
    # LP, any optimal primal pairs correctly with any optimal dual.
    x, tie_broken = _break_ties(cost, A_eq, b_eq, A_ub, b_ub, bounds, res)

    # ---- read the answer back out ------------------------------------
    flows = []
    for (eid, c, d), col in sorted(flow_cols.items()):
        v = float(x[col])
        if v <= EPS:
            continue
        e = edge_by_id[eid]
        frm, to = (e.frm, e.to) if d == FORWARD else (e.to, e.frm)
        # The reported cost is what the OBJECTIVE charged this flow — freight
        # plus any war-risk premium — so diff.freight_delta stays the honest
        # measure of a reroute under a contest scenario too. war_extra is
        # empty unless something is contested, so the baseline is unchanged.
        flows.append({
            "edge": eid, "commodity": c, "volume": v,
            "from": frm, "to": to,
            "direction": "forward" if d == FORWARD else "backward",
            "chokepoints": list(e.chokepoints),
            "cost": (e.cost + war_extra.get((eid, c), 0.0)) * v,
        })

    # Aggregate shortages keep their locked M0 shape — the sum over
    # tranches — so every existing consumer reads exactly what it always
    # read. The composition lives in shortage_detail beside it.
    shortages = [
        {"node": nid, "commodity": c,
         "volume": float(sum(x[col] for col in cols))}
        for (nid, c), cols in sorted(short_cols.items())
        if sum(x[col] for col in cols) > EPS
    ]

    # M17: the per-tranche story. Every EXPLICITLY tranched demand gets all
    # its tranche rows (served rows included — "the captive core was fed" is
    # half the story); untranched demand appears only where it actually goes
    # short, mirroring the aggregate list's economy.
    bound_marginals_all = np.asarray(res.upper.marginals, dtype=float)
    shortage_detail = []
    for (nid, c), cols in sorted(short_cols.items()):
        node = node_by_id[nid]
        ts = tranches_of(node, c)
        explicit = bool(node.tranches.get(c)) if node.tranches else False
        dem = node.consumption.get(c, 0.0)
        for t, col in zip(ts, cols):
            unmet = float(x[col])
            if not explicit and unmet <= EPS:
                continue
            bound = t["share"] * dem
            shortage_detail.append({
                "node": nid, "commodity": c, "tranche": t["label"],
                "share": t["share"], "value": t["value"],
                "demand": bound, "unmet": unmet,
                "served": max(0.0, bound - unmet),
                "bound_dual": float(bound_marginals_all[col]),
            })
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
    # DEMAND APPEARS TWICE IN THIS LP, AND M2 READ ONLY ONE OF THEM (fixed
    # at M3.5). A node's demand sets the right-hand side of its IN row, and
    # it ALSO sets the upper bound on that node's shortage variable, because
    # you cannot fail to deliver more than was wanted. So the derivative of
    # total cost with respect to demand has two terms:
    #
    #     d(cost)/d(demand) = (dual on the IN row)
    #                       + (dual on the shortage variable's upper bound)
    #
    # The second term is zero unless the shortage is AT that bound — which
    # means the node receives nothing at all. When it is, the two terms sum
    # to exactly SHORTAGE_PENALTY, which is right: a region that is cut off
    # pays the penalty for the next tonne, no more and no less.
    #
    # Measured on the real world with Hormuz shut, south_africa returned an
    # IN-row dual of 1,003.50 and a bound dual of -3.50. M2 printed 1,003.50
    # as the price; perturbing demand and re-solving says the true figure is
    # 1,000.00. Both numbers are still the solver's own duals — this is not
    # a separate invented calculation, it is the same calculation finished.
    # M17: demand's second appearance is now SEVERAL bounds — one per
    # tranche — and one more tonne of demand raises each by its share, so
    # the second term is the SHARE-WEIGHTED SUM of the tranche bound duals.
    # With one implicit tranche (share 1.0) this is literally the M3.5
    # number, so the record shape and its consumers are unchanged. Probed
    # at M17 against perturb-and-resolve in every regime; the per-tranche
    # duals are in shortage_detail so this sum can be taken apart.
    marginals = np.asarray(res.eqlin.marginals, dtype=float)
    duals, prices = [], []
    for i, (nid, c) in enumerate(in_rows):
        value = float(marginals[i])
        node = node_by_id[nid]
        bound = float(sum(
            t["share"] * bound_marginals_all[col]
            for t, col in zip(tranches_of(node, c), short_cols[(nid, c)])))
        demand = node.consumption.get(c, 0.0)
        short = float(sum(x[col] for col in short_cols[(nid, c)]))
        duals.append({"node": nid, "commodity": c, "value": value,
                      "shortage_bound": bound})
        prices.append({"node": nid, "commodity": c, "price": value + bound,
                       "dual": value, "shortage_bound_dual": bound,
                       "demand": demand, "determinate": demand > EPS,
                       "cut_off": demand > EPS and short >= demand - EPS})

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
        shortage_detail=shortage_detail,
        status=str(res.message),
        tie_broken=tie_broken,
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
