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


def periods_of(world):
    """How many periods this world's horizon is cut into. Every hand-built
    toy world and every pre-M23 dataset answers 1, which is the single-
    period model bit-for-bit."""
    return max(1, int(getattr(world, "periods", 1) or 1))


def stores_of(node, commodity):
    """The stores at (node, commodity), in the dataset's own order. Empty
    for a node that holds nothing — the pre-M23 world exactly."""
    stores = getattr(node, "stores", None)
    if not stores:
        return []
    return stores.get(commodity, [])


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
    # M23: the per-period detail, ADDED beside the locked shapes above,
    # which keep their meaning as ANNUAL figures — sums over the months for
    # quantities, MEANS over the months for prices and rents (one more
    # annual tonne arrives as 1/T per month, so its price is the mean of
    # the monthly ones; probed). Tests pin aggregate == sum (or mean) of
    # detail. A T=1 world emits period detail identical to its annual view
    # and no stock rows at all.
    period_flows: list = field(default_factory=list)
    period_prices: list = field(default_factory=list)
    period_shortages: list = field(default_factory=list)
    period_utilizations: list = field(default_factory=list)
    period_production: list = field(default_factory=list)
    stock_levels: list = field(default_factory=list)
    # M54: the mandate's shadow prices, attributed by the M51 rule
    # (column dual vs mandate dual, with the governing-bound flag).
    # Empty on solves that do not pass lower marginals.
    store_floor_duals: list = field(default_factory=list)
    # M35: the objective, taken apart BY MONTH — every column group is
    # period-indexed, so each month's own freight + penalty + relay +
    # carry is the solver's number, not a reconstruction. Sums to
    # total_cost exactly (test-pinned; the tie-broken primal can differ
    # from the first solve's by tie tolerance, so the pin uses the
    # canonical x for both). The surprise stitch (shock.solve_surprise)
    # needs it to price a committed month honestly; the timeline could
    # use it too.
    period_costs: list = field(default_factory=list)
    # M66: the tranche story BY MONTH — {node, commodity, tranche, month,
    # unmet, bound_dual}, one row per tranche-month that went short or
    # whose bound priced, ADDED beside `shortage_detail`, which keeps its
    # annual meaning. `bound_dual` here is the month's RAW upper marginal;
    # the annual figure in `shortage_detail` is its demand-share-weighted
    # mean. A stitch that commits only SOME of a stage's months
    # (shock.solve_duration_surprise) cannot take the tranche story from
    # the stage-wide aggregate, because a believed plan may go short in a
    # month it commits — so it needs the solver's own per-month numbers
    # rather than a reconstruction.
    period_shortage_detail: list = field(default_factory=list)
    # M24: how much of `total_cost` is rent on stock rather than freight on
    # cargo. With the world's tanks curated, this is the majority of the
    # bill and it is CONSTANT unless a scenario authorises a release — so a
    # report that shows the total without it invites the reader to think a
    # shock moved something it did not. Derived from the solve's own stock
    # levels, never a separate calculation.
    carrying_charge: float = 0.0
    periods: int = 1
    # M35: which month the world learned the scenario's truth, for a
    # Solution built by shock.solve_surprise — None for every ordinary
    # (perfect-foresight) solve. 1 means full warning, which IS perfect
    # foresight, bit-exact (test-pinned).
    announced: int | None = None
    # M94.5: the solved programmes this view's prices came from, for a view
    # that locks in months (surprise, duration, hedge, roll). None for an
    # ordinary solve. Read only by engine/ranges.py, which needs them to say
    # whether a price is a number or one end of a range.
    pricing_stages: list | None = field(default=None, repr=False,
                                        compare=False)
    # M39: the hedge's futures, for a Solution built by
    # shock.solve_hedged — None for every ordinary solve. Each entry:
    # {name, probability, branch_month, realized_cost, unmet_mt}. The
    # ANNUAL aggregates and period records of a hedged Solution are
    # EXPECTED values (stated in every consumer); the per-branch
    # conditional detail lives in branch_detail, ADDED beside the
    # locked shapes, never substituted for them.
    branches: list | None = None
    branch_detail: dict | None = None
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

    # ---- M23: the per-period views, by accessor rather than by hand ----
    def price_curve(self, node_id, commodity):
        """The forward curve at a node: one price per month, in order."""
        rows = sorted((p for p in self.period_prices
                       if p["node"] == node_id and p["commodity"] == commodity),
                      key=lambda p: p["month"])
        if not rows:
            raise KeyError(f"no price curve for {node_id!r}/{commodity!r}")
        return [r["price"] for r in rows]

    def stock_curve(self, node_id, commodity, store=None):
        """A store's level month by month, closing stock in order. With
        `store` omitted, every store at (node, commodity) summed."""
        rows = [s for s in self.stock_levels
                if s["node"] == node_id and s["commodity"] == commodity
                and (store is None or s["store"] == store)]
        by_month = {}
        for r in rows:
            by_month[r["month"]] = by_month.get(r["month"], 0.0) + r["closing"]
        return [by_month[m] for m in sorted(by_month)]

    def shortage_in(self, month, node_id=None, commodity=None):
        """Unmet demand in one month, optionally narrowed to a node and
        commodity. Months are 1-indexed, as everywhere on screen."""
        return sum(s["volume"] for s in self.period_shortages
                   if s["month"] == month
                   and (node_id is None or s["node"] == node_id)
                   and (commodity is None or s["commodity"] == commodity))


def lane_toll(world, edge, commodity):
    """What the canals on this lane charge one tonne of this cargo (M101).

    The sum over every tolled chokepoint the lane passes. Zero on a world
    with no tolls. The ONE place the rule lives: the solver, the route
    hand-check and every tool that takes a bill apart read it from here.
    """
    tolls = getattr(world, "canal_tolls", None)
    if not tolls:
        return 0.0
    return sum(tolls.get(cp, {}).get(commodity, 0.0)
               for cp in edge.chokepoints)


def lane_cost(world, edge, commodity):
    """What this lane's FREIGHT charges one tonne of this cargo (M105).

    The lane's own figure for that cargo where the dataset gives one, and
    the lane's single `cost` otherwise, which is every lane of every world
    before M105. Tolls and war-risk premiums are NOT in it: add
    `lane_toll`. The ONE place the rule lives; nothing outside this
    function may read `edge.cost` to price a tonne.
    """
    by_cargo = getattr(world, "lane_costs", None)
    if not by_cargo:
        return edge.cost
    return by_cargo.get(edge.id, {}).get(commodity, edge.cost)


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


def _index(world, as_block=False):
    """Lay out the LP's columns in a fixed, sorted order.

    The order is deterministic on purpose: identical input must produce
    identical output, bit for bit, or every before/after comparison the
    project makes becomes meaningless.

    M23 — THE PERIOD INDEX IS INNERMOST, EVERYWHERE, AND THAT IS
    LOAD-BEARING. Every group below runs ... for t in range(T) as its last
    loop, so at T=1 the layout collapses to exactly the pre-M23 one, column
    for column. That is what makes the single-period reduction bit-exact
    rather than merely equal (the M17 pattern), and it is test-pinned.
    Stores emit NO columns at T=1: with no second period there is nowhere
    to carry a tonne to, so a store cannot change the answer and must not
    change the LP.

    M46/M47 — THAT RULE IS ABOUT STANDALONE WORLDS, AND `as_block` IS THE
    EXCEPTION IT ALWAYS NEEDED. A one-period BLOCK of a larger programme
    is a different object: a seam feeds it from the block before, and a
    cycle store's year-end bound can land on it, so it MUST carry its
    store columns. M39 met this at the head of a hedge and fenced it off
    with `branch_month >= 3`; the M46 probe met it again at the tail,
    where the omission is not a wrong answer but an INFEASIBLE one — the
    seam pours the previous block's whole closing stock into a month
    with no column to hold it. One rule, both ends. The flag defaults
    False, so every standalone solve is bit-exact unchanged.
    """
    T = periods_of(world)
    commodities = sorted(world.commodities)
    edges = sorted(world.edges, key=lambda e: e.id)
    nodes = sorted(world.nodes, key=lambda n: n.id)

    flow_cols, prod_cols, short_cols = {}, {}, {}
    transit_cols, domestic_cols, stock_cols = {}, {}, {}
    col = 0
    for e in edges:
        for c in commodities:
            # The scalar list is the lane's whole-horizon cargo. A
            # per-period ban only ever REMOVES from it, so this is the
            # widest set any month can carry; the banned months get a
            # column bounded to zero rather than a ragged layout.
            if c not in e.commodities:
                continue
            for d in (FORWARD, BACKWARD):
                for t in range(T):
                    flow_cols[(e.id, c, d, t)] = col
                    col += 1
    for n in nodes:
        for c in commodities:
            for t in range(T):
                prod_cols[(n.id, c, t)] = col
                col += 1
    # M17: one shortage column PER TRANCHE, in the dataset's canonical
    # (descending-value) order. Untranched demand emits exactly one column
    # here, in exactly the pre-M17 position — which is what makes the
    # absent-tranches world bit-identical, and it is test-pinned. Note the
    # layout SHIFTS when tranches are added: the M3.5 tie-break weighs
    # columns by index, so exact ties may re-break into a different equally
    # cheap plan when data gains tranches. That is expected and harmless
    # (freight_delta 0); the M18 write-up says so. M23 shifts it again, by
    # T, for the same reason and with the same consequence.
    for n in nodes:
        for c in commodities:
            ts = tranches_of(n, c)
            per_period = {t: [0] * len(ts) for t in range(T)}
            for k in range(len(ts)):
                for t in range(T):
                    per_period[t][k] = col
                    col += 1
            for t in range(T):
                short_cols[(n.id, c, t)] = per_period[t]
    for n in nodes:
        for c in commodities:
            for t in range(T):
                transit_cols[(n.id, c, t)] = col
                col += 1
    for n in nodes:
        for c in commodities:
            for t in range(T):
                domestic_cols[(n.id, c, t)] = col
                col += 1
    if T >= 2 or as_block:
        for n in nodes:
            for c in commodities:
                for j, _store in enumerate(stores_of(n, c)):
                    for t in range(T):
                        stock_cols[(n.id, c, j, t)] = col
                        col += 1
    return (commodities, edges, nodes, flow_cols, prod_cols, short_cols,
            transit_cols, domestic_cols, stock_cols, col)


class _LP:
    """Everything _build produced: the matrices linprog consumes and the
    index metadata _extract reads them back with. A plain namespace so
    solve_hedged (engine/shock.py, M39) can assemble several worlds'
    blocks into one joint LP through the SAME builder — one formulation,
    zero duplication."""
    def __init__(self, **kw):
        self.__dict__.update(kw)


def _build(world, as_block=False):
    """The LP for one world: everything solve() constructs before the
    HiGHS call, returned instead of solved. Split out at M39 so the
    hedged solve can reuse the builder block-wise; the composition
    `solve() == _extract(linprog(_build()))` is bit-exact by snapshot.

    `as_block=True` says this world is one BLOCK of a joint programme,
    which changes exactly one thing: stores emit their level columns
    even at T=1 (see `_index`). Default False — every standalone solve
    is untouched, bit for bit.

    ONE LP OVER THE WHOLE HORIZON, WITH PERFECT FORESIGHT INSIDE IT
    (M23). All T periods solve together, so a tonne bought in a cheap
    month can serve a dear one and the duals come back as a FORWARD
    CURVE — one price per month at every node.

    THE DATASET STAYS ANNUAL AND DIVIDING BY T IS THIS FUNCTION'S JOB.
    Demand, production capacity and every ceiling are Mt/yr in the file
    and are divided by T here; a store's carry cost is per tonne-year
    and is divided by T; its loss rate is per year and compounds. So
    T=1 means the period IS the year and nothing needs converting —
    which is why the single-period reduction is bit-exact for free
    instead of engineered.
    """
    T = periods_of(world)
    (commodities, edges, nodes, flow_cols, prod_cols, short_cols,
     transit_cols, domestic_cols, stock_cols, n_cols) = _index(
        world, as_block=as_block)

    edge_by_id = {e.id: e for e in edges}
    node_by_id = {n.id: n for n in nodes}
    store_of = {(n.id, c, j): st
                for n in nodes for c in commodities
                for j, st in enumerate(stores_of(n, c))}

    # ---- objective ---------------------------------------------------
    cost = np.zeros(n_cols)
    for (eid, c, _d, _t), col in flow_cols.items():
        cost[col] = lane_cost(world, edge_by_id[eid], c)
    # Production itself is free here: the dataset carries transport costs,
    # not wellhead costs, so "delivered cost" means the cost of moving it.
    # M17: an unserved tonne costs its TRANCHE's value — the willingness to
    # pay of the buyer who goes without. Untranched demand pays the uniform
    # SHORTAGE_PENALTY via the implicit single tranche, unchanged.
    for (nid, c, _t), cols in short_cols.items():
        for tr, col in zip(tranches_of(node_by_id[nid], c), cols):
            cost[col] = tr["value"]
    for col in transit_cols.values():
        cost[col] = TRANSSHIPMENT_COST
    # M23: holding a tonne for one period costs a twelfth of the annual
    # carrying charge, and it must be strictly positive (the loader
    # refuses zero). A free store would make holding-versus-not a
    # knife-edge tie in every month of every node — exactly the degeneracy
    # this project keeps refusing to print.
    for (nid, c, j, _t), col in stock_cols.items():
        cost[col] = store_of[(nid, c, j)].carry_cost / T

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
    # M23: severity is per PERIOD, so a contest can start and end inside
    # the horizon; a whole-horizon contest reads exactly as it did.
    contested = {}
    for cp in world.chokepoints:
        for t in range(T):
            sev = cp.severity_in(t)
            if sev > 0.0:
                contested[(cp.id, t)] = sev
    war_extra = {}
    if contested:
        premium = world.war_risk_premium
        for (eid, c, _d, t), col in flow_cols.items():
            sev = sum(contested.get((cpid, t), 0.0)
                      for cpid in edge_by_id[eid].chokepoints)
            if sev > 0.0:
                extra = sev * premium.get(c, 0.0)
                if extra:
                    cost[col] += extra
                    war_extra[(eid, c, t)] = extra

    # ---- canal tolls (M101) ------------------------------------------
    # A canal charges every tonne that passes it, in every month, shock or
    # no shock. Same cost vector as the premium above, for the same reason:
    # both HiGHS calls must see identical economics. A world with no tolls
    # adds nothing here and its LP is bit-identical to the pre-M101 one.
    toll_extra = {}
    if world.canal_tolls:
        for (eid, c, _d, t), col in flow_cols.items():
            extra = lane_toll(world, edge_by_id[eid], c)
            if extra:
                cost[col] += extra
                toll_extra[(eid, c, t)] = extra

    # ---- bounds ------------------------------------------------------
    bounds = [(0.0, None)] * n_cols
    # M23: a lane banned from carrying one commodity for SOME months keeps
    # its column and loses its room. A whole-horizon ban still removes the
    # commodity from the lane's list upstream, so the column never exists
    # and the pre-M23 behaviour is untouched.
    for (eid, c, d, t), col in flow_cols.items():
        if c not in edge_by_id[eid].commodities_in(t):
            bounds[col] = (0.0, 0.0)
    for n in nodes:
        for c in commodities:
            for t in range(T):
                # Production is a CEILING, not a quota. This is one of the
                # two columns that make the duals well-posed.
                bounds[prod_cols[(n.id, c, t)]] = (
                    0.0, n.production_in(c, t) / T)
                # Shortage can never exceed the demand it fails to meet.
                # Beyond keeping the number meaningful, this bound closes a
                # loophole: a node with no demand gets shortage forced to
                # zero, so unmet demand can never be laundered into
                # exportable supply.
                # M17: each tranche is bounded by ITS slice, share x demand.
                dem = n.consumption_in(c, t) / T
                for tr, col in zip(tranches_of(n, c),
                                   short_cols[(n.id, c, t)]):
                    bounds[col] = (0.0, tr["share"] * dem)
    # M23: a store's level sits between its floor for that period and its
    # capacity. The floor is the boundary rule, and it lives on the Store —
    # see Store.floor_in() for why the opening level is a floor in EVERY
    # period rather than only at the horizon's end. Measured, not assumed.
    # M30: a `cycle` store's floor is zero all year (Store.floor_in says
    # so) and its ONE obligation lands here, on the LAST month: closing >=
    # opening, the periodic boundary condition standing in for the
    # wrap-around a one-year horizon cannot have. Chosen by the human off
    # the M29 probe's table; `floor` stores run the M23 path unchanged.
    for (nid, c, j, t), col in stock_cols.items():
        st = store_of[(nid, c, j)]
        lo = st.floor_in(t)
        if getattr(st, "boundary", "floor") == "cycle" and t == T - 1:
            # the closing bound is the YEAR's opening — on a stitched
            # remaining-horizon world (M35) that differs from `initial`,
            # which there holds the seam level the believed path left
            lo = max(lo, st.opening_of_year()
                     if hasattr(st, "opening_of_year") else st.initial)
        bounds[col] = (lo, st.capacity)

    # ---- balance equalities, TWO rows per (node, commodity, period) ---
    # The node is split so that passing THROUGH it costs something, while
    # producing, consuming, importing and exporting stay free:
    #   IN  : sum(inflow) + shortage + domestic - transit
    #                     + sum_stores(retain*S[t-1] - S[t]) = consumption/T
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
    #
    # M23 — A STORE ADDS NO ROWS. Its level column appears with -1 in the
    # IN row of its own month (filling the tank draws on what arrived) and
    # with +retain in the IN row of the NEXT month (what survives comes
    # back out). The opening level is a constant and lands on month 1's
    # right-hand side. Attaching stores to the IN row rather than the OUT
    # row is deliberate: importing into a tank should not pay the relay
    # charge, while drawing a tank to EXPORT should, and this gets both.
    in_rows = [(n.id, c, t)
               for n in nodes for c in commodities for t in range(T)]
    out_rows = list(in_rows)
    in_of = {key: i for i, key in enumerate(in_rows)}
    out_of = {key: len(in_rows) + i for i, key in enumerate(out_rows)}

    r, cix, val = [], [], []
    for (eid, c, d, t), col in flow_cols.items():
        e = edge_by_id[eid]
        leaves, arrives = (e.frm, e.to) if d == FORWARD else (e.to, e.frm)
        # leaving draws on the origin's OUT row; arriving fills the
        # destination's IN row
        r.append(out_of[(leaves, c, t)]);  cix.append(col); val.append(-1.0)
        r.append(in_of[(arrives, c, t)]);  cix.append(col); val.append(+1.0)
    for (nid, c, t), col in prod_cols.items():
        r.append(out_of[(nid, c, t)]); cix.append(col); val.append(+1.0)
    for (nid, c, t), cols in short_cols.items():
        for col in cols:
            r.append(in_of[(nid, c, t)]); cix.append(col); val.append(+1.0)
    for (nid, c, t), col in transit_cols.items():
        r.append(in_of[(nid, c, t)]);  cix.append(col); val.append(-1.0)
        r.append(out_of[(nid, c, t)]); cix.append(col); val.append(+1.0)
    for (nid, c, t), col in domestic_cols.items():
        r.append(in_of[(nid, c, t)]);  cix.append(col); val.append(+1.0)
        r.append(out_of[(nid, c, t)]); cix.append(col); val.append(-1.0)
    for (nid, c, j, t), col in stock_cols.items():
        retain = store_of[(nid, c, j)].retain_per_period(T)
        r.append(in_of[(nid, c, t)]); cix.append(col); val.append(-1.0)
        if t + 1 < T:
            r.append(in_of[(nid, c, t + 1)])
            cix.append(col); val.append(+retain)

    n_eq = len(in_rows) + len(out_rows)
    A_eq = coo_matrix((val, (r, cix)), shape=(n_eq, n_cols)).tocsr()
    b_eq = np.concatenate([
        np.array([node_by_id[nid].consumption_in(c, t) / T
                  for nid, c, t in in_rows]),
        np.zeros(len(out_rows)),
    ])
    # The opening stock is DATA, so it is a constant on the left-hand side
    # of month 1's balance and belongs on the right-hand side instead.
    for (nid, c, j, t), _col in stock_cols.items():
        if t == 0:
            st = store_of[(nid, c, j)]
            b_eq[in_of[(nid, c, 0)]] -= st.retain_per_period(T) * st.initial

    # ---- capacity inequalities --------------------------------------
    # Chokepoints first, then capped lanes. Both are shared ceilings: every
    # commodity and both directions count against the same number — and
    # since M23, one row PER PERIOD, because a month's ceiling is the
    # annual one divided by T and a scenario may throttle only some months.
    ub_rows = []          # (kind, id, period) so duals can be attributed
    r2, c2, v2, b_ub = [], [], [], []

    for cp in sorted(world.chokepoints, key=lambda c: c.id):
        for t in range(T):
            row = len(ub_rows)
            touched = False
            for e in world.edges_through(cp.id):
                for c in commodities:
                    for d in (FORWARD, BACKWARD):
                        col = flow_cols.get((e.id, c, d, t))
                        if col is not None:
                            r2.append(row); c2.append(col); v2.append(1.0)
                            touched = True
            if touched:
                ub_rows.append(("chokepoint", cp.id, t))
                b_ub.append(cp.capacity_in(t) / T)

    for e in edges:
        for t in range(T):
            cap = e.capacity_in(t)
            if cap is None:
                continue
            row = len(ub_rows)
            touched = False
            for c in commodities:
                for d in (FORWARD, BACKWARD):
                    col = flow_cols.get((e.id, c, d, t))
                    if col is not None:
                        r2.append(row); c2.append(col); v2.append(1.0)
                        touched = True
            if touched:
                ub_rows.append(("edge", e.id, t))
                b_ub.append(cap / T)

    if ub_rows:
        A_ub = coo_matrix((v2, (r2, c2)),
                          shape=(len(ub_rows), n_cols)).tocsr()
        b_ub = np.array(b_ub)
    else:
        A_ub, b_ub = None, None

    return _LP(T=T, commodities=commodities, edges=edges, nodes=nodes,
               flow_cols=flow_cols, prod_cols=prod_cols,
               short_cols=short_cols, transit_cols=transit_cols,
               domestic_cols=domestic_cols, stock_cols=stock_cols,
               n_cols=n_cols, edge_by_id=edge_by_id, node_by_id=node_by_id,
               store_of=store_of, cost=cost, war_extra=war_extra,
               toll_extra=toll_extra,
               bounds=bounds, in_of=in_of, out_of=out_of, A_eq=A_eq,
               b_eq=b_eq, ub_rows=ub_rows, A_ub=A_ub, b_ub=b_ub)


def solve(world):
    """Solve the world's equilibrium. One programme, however many periods.

    Deliberately takes no time/period/step argument, and the invariants
    test enforces that it stays that way (see _build for the formulation
    story, which lived here until the M39 split). This function is now
    the composition build -> linprog -> canonical tie-break -> extract,
    and the snapshot suite pins that the split changed nothing."""
    return _solve_world(world)


def solve_block(world):
    """`solve()` for a world that is ONE BLOCK of a larger programme.

    Identical in every respect but one: its stores keep their level
    columns at T=1 (see `_index`'s `as_block`). A block's last month
    still holds stock that can be drawn and can carry a cycle store's
    year-end obligation, which a standalone one-period WORLD cannot.
    Used by `solve_rolling`'s final roll (M47); `solve()` itself is
    untouched, its one-argument signature included."""
    return _solve_world(world, as_block=True)


def _solve_world(world, as_block=False):
    lp = _build(world, as_block=as_block)
    res = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=lp.A_ub,
                  b_ub=lp.b_ub, bounds=lp.bounds, method="highs")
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
    x, tie_broken = _break_ties(lp.cost, lp.A_eq, lp.b_eq, lp.A_ub,
                                lp.b_ub, lp.bounds, res)
    return _extract(
        world, lp, x,
        eq_marginals=np.asarray(res.eqlin.marginals, dtype=float),
        upper_marginals=np.asarray(res.upper.marginals, dtype=float),
        ineq_marginals=(np.asarray(res.ineqlin.marginals, dtype=float)
                        if lp.ub_rows else None),
        fun=float(res.fun), message=str(res.message),
        tie_broken=tie_broken,
        lower_marginals=np.asarray(res.lower.marginals, dtype=float))


def _extract(world, lp, x, eq_marginals, upper_marginals, ineq_marginals,
             fun, message, tie_broken, dual_scale=1.0,
             lower_marginals=None):
    """Read a solved LP back out as a Solution (the second half of the
    old solve(), split at M39). `dual_scale` divides every dual — the
    hedged solve passes a branch's probability so its prices come back
    CONDITIONAL (the LP prices an expected tonne; the report prices a
    tonne in that future, labelled)."""
    T = lp.T
    commodities, edges, nodes = lp.commodities, lp.edges, lp.nodes
    flow_cols, prod_cols = lp.flow_cols, lp.prod_cols
    short_cols, stock_cols = lp.short_cols, lp.stock_cols
    transit_cols, domestic_cols = lp.transit_cols, lp.domestic_cols
    edge_by_id, node_by_id = lp.edge_by_id, lp.node_by_id
    store_of, cost, war_extra = lp.store_of, lp.cost, lp.war_extra
    toll_extra = lp.toll_extra
    in_of, ub_rows = lp.in_of, lp.ub_rows
    if dual_scale != 1.0:
        eq_marginals = eq_marginals / dual_scale
        upper_marginals = upper_marginals / dual_scale
        if ineq_marginals is not None:
            ineq_marginals = ineq_marginals / dual_scale
        if lower_marginals is not None:
            lower_marginals = lower_marginals / dual_scale

    # ---- read the answer back out ------------------------------------
    # QUANTITIES SUM OVER THE MONTHS; PRICES AND RENTS AVERAGE OVER THEM.
    # That is the whole conversion rule between the period detail and the
    # locked annual shapes, and it is not a convention: one more tonne of
    # ANNUAL demand arrives as 1/T in each month, so what it costs is the
    # mean of what a tonne costs in each month. Probed at M23 against
    # perturb-and-resolve, agreeing to 4e-11.
    period_flows = []
    agg_flows = {}
    for (eid, c, d, t), col in sorted(flow_cols.items()):
        v = float(x[col])
        e = edge_by_id[eid]
        frm, to = (e.frm, e.to) if d == FORWARD else (e.to, e.frm)
        # The reported cost is what the OBJECTIVE charged this flow —
        # freight plus any war-risk premium — so diff.freight_delta stays
        # the honest measure of a reroute under a contest scenario too.
        unit = (lane_cost(world, e, c) + war_extra.get((eid, c, t), 0.0)
                + toll_extra.get((eid, c, t), 0.0))
        rec = agg_flows.setdefault((eid, c, d), {"volume": 0.0, "cost": 0.0})
        rec["volume"] += v
        rec["cost"] += unit * v
        if v > EPS:
            period_flows.append({
                "edge": eid, "commodity": c, "month": t + 1, "volume": v,
                "from": frm, "to": to,
                "direction": "forward" if d == FORWARD else "backward",
                "chokepoints": list(e.chokepoints), "cost": unit * v,
            })
    flows = []
    for (eid, c, d), rec in sorted(agg_flows.items()):
        if rec["volume"] <= EPS:
            continue
        e = edge_by_id[eid]
        frm, to = (e.frm, e.to) if d == FORWARD else (e.to, e.frm)
        flows.append({
            "edge": eid, "commodity": c, "volume": rec["volume"],
            "from": frm, "to": to,
            "direction": "forward" if d == FORWARD else "backward",
            "chokepoints": list(e.chokepoints), "cost": rec["cost"],
        })

    # Aggregate shortages keep their locked M0 shape — the sum over
    # tranches, and since M23 over the months too — so every existing
    # consumer reads exactly what it always read. The composition lives in
    # shortage_detail beside it and the timing in period_shortages.
    # M30 — THE ANNUAL PRICE'S WEIGHTS. One more tonne of ANNUAL demand
    # arrives in month t in proportion to that month's share of the year's
    # demand (that is literally what scale_demand does, and scale_demand is
    # how verify_prices asks the question). With demand uniform across the
    # months — every world before profiles, and every whole-horizon shock —
    # the share is exactly 1/T and the M23 plain mean survives ON ITS OLD
    # CODE PATH, bit for bit. Where a profile or a per-month shock makes
    # the months differ, the honest annual figure is the demand-share-
    # weighted mean; the M29 probe confirmed it against perturb-and-resolve
    # to 1.7e-8 in five regimes, and measured the plain mean simply WRONG
    # there. `None` in this map means "uniform — use the /T path".
    dem_weights = {}
    for n in nodes:
        for c in commodities:
            dems = [n.consumption_in(c, t) / T for t in range(T)]
            total = sum(dems)
            if total > EPS and any(d != dems[0] for d in dems):
                dem_weights[(n.id, c)] = [d / total for d in dems]
            else:
                dem_weights[(n.id, c)] = None

    bound_marginals_all = upper_marginals
    period_shortages, annual_short, tranche_unmet, tranche_dual = [], {}, {}, {}
    period_shortage_detail = []
    for (nid, c, t), cols in sorted(short_cols.items()):
        node = node_by_id[nid]
        wts = dem_weights[(nid, c)]
        month_total = 0.0
        for k, col in enumerate(cols):
            unmet = float(x[col])
            month_total += unmet
            tranche_unmet[(nid, c, k)] = tranche_unmet.get((nid, c, k),
                                                           0.0) + unmet
            ub = float(bound_marginals_all[col])
            if unmet > EPS or ub != 0.0:
                period_shortage_detail.append({
                    "node": nid, "commodity": c, "tranche": k,
                    "month": t + 1, "unmet": unmet, "bound_dual": ub})
            tranche_dual[(nid, c, k)] = (tranche_dual.get((nid, c, k), 0.0)
                                         + (ub * wts[t] if wts else ub / T))
        annual_short[(nid, c)] = annual_short.get((nid, c), 0.0) + month_total
        if month_total > EPS:
            period_shortages.append({"node": nid, "commodity": c,
                                     "month": t + 1, "volume": month_total})
    shortages = [{"node": nid, "commodity": c, "volume": v}
                 for (nid, c), v in sorted(annual_short.items()) if v > EPS]

    # M17: the per-tranche story. Every EXPLICITLY tranched demand gets all
    # its tranche rows (served rows included — "the captive core was fed" is
    # half the story); untranched demand appears only where it actually goes
    # short, mirroring the aggregate list's economy. The bound dual is the
    # MEAN over the months, which is what keeps the price identity below
    # true term by term.
    shortage_detail = []
    for n in nodes:
        for c in commodities:
            ts = tranches_of(n, c)
            explicit = bool(n.tranches.get(c)) if n.tranches else False
            dem = sum(n.consumption_in(c, t) / T for t in range(T))
            for k, tr in enumerate(ts):
                unmet = tranche_unmet.get((n.id, c, k), 0.0)
                if not explicit and unmet <= EPS:
                    continue
                bound = tr["share"] * dem
                shortage_detail.append({
                    "node": n.id, "commodity": c, "tranche": tr["label"],
                    "share": tr["share"], "value": tr["value"],
                    "demand": bound, "unmet": unmet,
                    "served": max(0.0, bound - unmet),
                    "bound_dual": tranche_dual.get((n.id, c, k), 0.0),
                })

    production_used, period_production = [], []
    for n in nodes:
        for c in commodities:
            v = 0.0
            for t in range(T):
                vt = float(x[prod_cols[(n.id, c, t)]])
                v += vt
                if vt > EPS:
                    period_production.append({
                        "node": n.id, "commodity": c, "month": t + 1,
                        "volume": vt,
                        "capacity": n.production_in(c, t) / T})
            if v <= EPS:
                continue
            production_used.append({
                "node": n.id, "commodity": c, "volume": v,
                "capacity": sum(n.production_in(c, t) / T
                                for t in range(T))})

    # M23: what every tank did, month by month. `opening` is the level
    # carried IN before boil-off; `loss` is what evaporated on the way;
    # `draw` and `fill` are the two signs of what is left over once the
    # month's level is set, so exactly one of them is ever positive.
    # M54: THE SHADOW PRICE OF THE MANDATE, attributed by the M51 rule.
    # A store column's floor is max(curated floor, obligation) — with
    # the year-end closing bound joining the max on a cycle store's
    # last month — and the LP's lower-bound dual prices WHICHEVER TERM
    # GOVERNS. The M51 probe measured the wrong attribution being off
    # by the other bound's whole price (9.000/t where the mandate cost
    # nothing), so `mandate_dual` is the column dual ONLY where the
    # obligation strictly governs, and zero elsewhere — the number
    # M54's scorecard and the M55 panel quote. Emitted only when the
    # caller passes `lower_marginals` (the ordinary solve does; the
    # hedged block extraction does not yet, and says so where it
    # calls).
    store_floor_duals = []
    if lower_marginals is not None:
        for (nid, c, j, t), col in sorted(stock_cols.items()):
            st = store_of[(nid, c, j)]
            ob = getattr(st, "obligation_level", 0.0)
            if ob <= 0.0:
                continue
            other = (st.opening_of_year()
                     if getattr(st, "boundary", "floor") == "floor"
                     else 0.0)
            if getattr(st, "boundary", "floor") == "cycle" and t == T - 1:
                other = max(other, st.opening_of_year())
            governs = ob > other + 1e-12
            col_dual = float(lower_marginals[col])
            store_floor_duals.append({
                "node": nid, "commodity": c, "store": st.label,
                "month": t + 1, "column_dual": col_dual,
                "mandate_dual": (col_dual if governs else 0.0),
                "governs": bool(governs)})

    stock_levels = []
    for (nid, c, j, t), col in sorted(stock_cols.items()):
        st = store_of[(nid, c, j)]
        retain = st.retain_per_period(T)
        opening = (st.initial if t == 0
                   else float(x[stock_cols[(nid, c, j, t - 1)]]))
        available = opening * retain
        closing = float(x[col])
        floor = st.floor_in(t)
        if getattr(st, "boundary", "floor") == "cycle" and t == T - 1:
            floor = max(floor, st.opening_of_year()
                        if hasattr(st, "opening_of_year")
                        else st.initial)     # the closing bound, reported
        stock_levels.append({
            "node": nid, "commodity": c, "store": st.label, "month": t + 1,
            "opening": opening, "closing": closing,
            "draw": max(0.0, available - closing),
            "fill": max(0.0, closing - available),
            "loss": opening - available,
            "capacity": st.capacity, "floor": floor,
            "boundary": getattr(st, "boundary", "floor"),
        })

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
    # M17: demand's second appearance is now SEVERAL bounds — one per
    # tranche — and one more tonne of demand raises each by its share, so
    # the second term is the SHARE-WEIGHTED SUM of the tranche bound duals.
    #
    # M23: BOTH TERMS ARE NOW MEANS OVER THE MONTHS, and nothing else
    # changes. Per month the M17 identity holds exactly (probed in seven
    # regimes, agreeing to 1.8e-10); the reported ANNUAL price is the mean
    # of the monthly ones, because one more tonne of annual demand arrives
    # pro-rata. Since a mean of sums is the sum of the means,
    # `price == dual + shortage_bound_dual` survives verbatim and every
    # M3.5 and M17 consumer is untouched. The monthly figures are in
    # period_prices with their own duals attached.
    #
    # A node whose demand is ZERO in even one month has an indeterminate
    # dual that month, and averaging it in would launder an arbitrary
    # number into an annual price — so `determinate` asks about every
    # month, not the annual total.
    marginals = eq_marginals
    duals, prices, period_prices = [], [], []
    for n in nodes:
        for c in commodities:
            ts = tranches_of(n, c)
            monthly = []
            for t in range(T):
                dual = float(marginals[in_of[(n.id, c, t)]])
                bound = float(sum(
                    tr["share"] * bound_marginals_all[col]
                    for tr, col in zip(ts, short_cols[(n.id, c, t)])))
                dem_t = n.consumption_in(c, t) / T
                short_t = float(sum(x[col]
                                    for col in short_cols[(n.id, c, t)]))
                monthly.append((dual, bound, dem_t, short_t))
                period_prices.append({
                    "node": n.id, "commodity": c, "month": t + 1,
                    "price": dual + bound, "dual": dual,
                    "shortage_bound_dual": bound, "demand": dem_t,
                    "determinate": dem_t > EPS,
                    "cut_off": dem_t > EPS and short_t >= dem_t - EPS,
                })
            # M30: the demand-share-weighted mean where the months differ,
            # the M23 plain mean — on its exact old code path — where they
            # do not. See the dem_weights comment above for why this is
            # the same question verify_prices asks, in both cases.
            wts = dem_weights[(n.id, c)]
            if wts:
                value = sum(w * m[0] for w, m in zip(wts, monthly))
                bound = sum(w * m[1] for w, m in zip(wts, monthly))
            else:
                value = sum(m[0] for m in monthly) / T
                bound = sum(m[1] for m in monthly) / T
            demand = sum(m[2] for m in monthly)
            short = sum(m[3] for m in monthly)
            duals.append({"node": n.id, "commodity": c, "value": value,
                          "shortage_bound": bound})
            prices.append({
                "node": n.id, "commodity": c, "price": value + bound,
                "dual": value, "shortage_bound_dual": bound,
                "demand": demand,
                "determinate": all(m[2] > EPS for m in monthly),
                "cut_off": demand > EPS and short >= demand - EPS})

    # Congestion rents. HiGHS reports bound marginals negative; the rent a
    # chokepoint earns per tonne is the magnitude. M23: one rent per period,
    # and the annual figure is their MEAN — an extra tonne of annual
    # capacity is an extra 1/T of capacity in every month.
    rents = {}
    if ub_rows:
        ub_marg = ineq_marginals
        for i, key in enumerate(ub_rows):
            rents[key] = abs(float(ub_marg[i]))

    used_by_period = {}
    for f in period_flows:
        for cpid in f["chokepoints"]:
            key = (cpid, f["month"])
            used_by_period[key] = used_by_period.get(key, 0.0) + f["volume"]

    utilizations, period_utilizations = [], []
    for cp in sorted(world.chokepoints, key=lambda c: c.id):
        annual_used = 0.0
        annual_cap = 0.0
        annual_rent = 0.0
        for t in range(T):
            used = used_by_period.get((cp.id, t + 1), 0.0)
            cap = cp.capacity_in(t) / T
            rent = rents.get(("chokepoint", cp.id, t), 0.0)
            annual_used += used
            annual_cap += cap
            annual_rent += rent / T
            period_utilizations.append({
                "chokepoint": cp.id, "name": cp.name, "month": t + 1,
                "used": used, "capacity": cap,
                "utilization": used / cap if cap else 0.0,
                "congestion_rent": rent,
            })
        utilizations.append({
            "chokepoint": cp.id,
            "name": cp.name,
            "used": annual_used,
            "capacity": annual_cap,
            "utilization": annual_used / annual_cap if annual_cap else 0.0,
            "congestion_rent": annual_rent,
        })

    carrying_charge = 0.0
    for (nid, c, j, _t), col in stock_cols.items():
        carrying_charge += (float(x[col])
                            * store_of[(nid, c, j)].carry_cost / T)

    # M35: the bill by month — every column group's period index is its
    # key's last element, so the decomposition is mechanical.
    period_costs = [0.0] * T
    for groups in (flow_cols, prod_cols, transit_cols, domestic_cols):
        for key, col in groups.items():
            period_costs[key[-1]] += float(cost[col] * x[col])
    for (nid, c, t), cols in short_cols.items():
        for col in cols:
            period_costs[t] += float(cost[col] * x[col])
    for (nid, c, j, t), col in stock_cols.items():
        period_costs[t] += float(cost[col] * x[col])

    return Solution(
        total_cost=fun,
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
        period_utilizations=period_utilizations,
        period_production=period_production,
        stock_levels=stock_levels,
        store_floor_duals=store_floor_duals,
        period_costs=period_costs,
        period_shortage_detail=period_shortage_detail,
        carrying_charge=carrying_charge,
        periods=T,
        status=message,
        tie_broken=tie_broken,
    )


def conservation_residuals(world, solution):
    """Re-derive every node's balance from the REPORTED flows and report the
    error. This deliberately recomputes from `solution.flows` rather than
    trusting the LP: it checks that what the solver did and what the
    Solution says are the same thing. A silent mismatch between them would
    make every downstream number a fiction.

    residual = (production + inflow + shortage + net draw)
             - (consumption + outflow)

    M23 EXTENDS IT TO THE TANKS, in both views. A store is the one thing
    that can legitimately make a node's inflows and outflows disagree
    within a period — cargo arrives in March and leaves in July — so
    without the stock term this check would fire on every honest bridge.
    The `net draw` term is (what survived the carry) minus (what is left at
    the end of the month), summed over the node's stores: positive when the
    tank is being emptied, negative when it is being filled. Boil-off is
    NOT in the term, which is the point — evaporated stock is destroyed on
    purpose, and it shows up as `loss` on the stock record rather than as a
    conservation error.

    The annual records keep their exact pre-M23 shape and are what
    `test_flow_is_conserved_at_every_node` reads; per-month records are
    added beside them when the world has more than one period, so a
    horizon that balances on the year but not in March cannot hide.
    """
    T = periods_of(world)

    def net_draw(rows):
        """(what came out of the tanks) - (what went into them)."""
        return sum(s["draw"] - s["fill"] for s in rows)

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
            stock = [s for s in solution.stock_levels
                     if s["node"] == n.id and s["commodity"] == c]
            consumed = sum(n.consumption_in(c, t) / T for t in range(T))
            residual = (produced + inflow + short + net_draw(stock)
                        - (consumed + outflow))
            out.append({"node": n.id, "commodity": c, "month": None,
                        "residual": float(residual)})
            if T < 2:
                continue
            for t in range(T):
                m = t + 1
                produced_m = sum(p["volume"] for p in
                                 solution.period_production
                                 if p["month"] == m and p["node"] == n.id
                                 and p["commodity"] == c)
                inflow_m = sum(f["volume"] for f in solution.period_flows
                               if f["month"] == m and f["to"] == n.id
                               and f["commodity"] == c)
                outflow_m = sum(f["volume"] for f in solution.period_flows
                                if f["month"] == m and f["from"] == n.id
                                and f["commodity"] == c)
                short_m = solution.shortage_in(m, n.id, c)
                stock_m = [s for s in stock if s["month"] == m]
                residual_m = (produced_m + inflow_m + short_m
                              + net_draw(stock_m)
                              - (n.consumption_in(c, t) / T + outflow_m))
                out.append({"node": n.id, "commodity": c, "month": m,
                            "residual": float(residual_m)})
    return out
