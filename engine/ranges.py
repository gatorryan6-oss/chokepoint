"""Is a price a number, or one end of a range? (M94.5)

A price is what one more tonne would cost, read from the solver's duals. When
several sets of duals are equally right, "one more tonne" and "one fewer tonne"
cost different amounts, the price is a RANGE, and the solver hands back one
end of it without saying so. Locking in months does this to every grain price
after a surprise (measured at M94.5: 30 of 30; no oil or gas price).

`mark_price_ranges(solution, world)` adds `low`, `high` and `firm` to every
determinate record in `solution.prices` and `solution.period_prices`:

    low   what one fewer tonne saves
    high  what one more tonne costs
    firm  they are the same number

HOW, without re-solving the world once per price. The optimal duals form a
convex set, described exactly by any one optimal plan (complementary
slackness): a lane in use fixes a price DIFFERENCE, an idle one only bounds
it. The highest and lowest price over that set are two small linear programmes.
Most conditions just tie two prices together, so those are substituted out
first, which leaves a problem small enough to do for every price on the map.
Checked against adding and removing a real tonne in tests/test_ranges.py.

This looks at an infinitesimal tonne, as a dual does. A price that would jump
after a hundredth of a tonne more is still reported as firm.
"""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components

from . import solver

TOUCH = 1e-7       # Mt: a plan this close to a limit is at it
FIRM = 1e-6        # cost units a tonne


class _Face:
    """Every set of duals that is right for one solved programme."""

    def __init__(self, cost, A_eq, A_ub, b_ub, bounds, x):
        cost, x = np.asarray(cost, float), np.asarray(x, float)
        lo = np.array([a for a, _ in bounds], float)
        hi = np.array([np.inf if b is None else b for _, b in bounds], float)
        at_lo, self.at_hi = x <= lo + TOUCH, x >= hi - TOUCH
        self.cost, self.n_eq = cost, A_eq.shape[0]
        G = A_eq.T.tocsr()
        if A_ub is not None:            # a limit with room to spare is worth 0
            tight = np.flatnonzero(b_ub - A_ub @ x <= TOUCH)
            G = csr_matrix(_hstack(G, A_ub.tocsr()[tight].T.tocsr()))
        self._reduce(G, cost, ~at_lo & ~self.at_hi, at_lo & ~self.at_hi,
                     self.at_hi & ~at_lo)

    def _reduce(self, G, c, equal, below, above):
        n = G.shape[1]
        parent, off = list(range(n + 1)), [0.0] * (n + 1)   # n is "zero"

        def find(i):                    # y[i] = y[root] + shift
            path, shift = [], 0.0
            while parent[i] != i:
                path.append(i)
                i = parent[i]
            for j in reversed(path):
                shift = off[j] = off[j] + (off[parent[j]]
                                           if parent[j] != i else 0.0)
                parent[j] = i
            return i, shift

        ptr, idx, val = G.indptr, G.indices, G.data
        left = []
        for r in np.flatnonzero(equal):
            i, v = idx[ptr[r]:ptr[r + 1]], val[ptr[r]:ptr[r + 1]]
            if len(i) == 1:
                a, b, gap = i[0], n, c[r] / v[0]
            elif len(i) == 2 and v[0] == -v[1]:
                a, b, gap = i[0], i[1], c[r] / v[0]
            else:
                left.append(r)
                continue
            (ra, sa), (rb, sb) = find(a), find(b)
            if ra != rb:                # y[a] - y[b] = gap
                parent[ra], off[ra] = rb, gap + sb - sa
        roots = [find(i) for i in range(n + 1)]
        ground, zero = roots[n]
        names = {}
        col = np.full(n, -1)
        self.shift = np.zeros(n)
        for i in range(n):
            r, s = roots[i]
            if r == ground:
                self.shift[i] = s - zero
            else:
                col[i] = names.setdefault(r, len(names))
                self.shift[i] = s
        self.col, self.k = col, len(names)
        keep = np.flatnonzero(col >= 0)
        S = csr_matrix((np.ones(len(keep)), (keep, col[keep])),
                       shape=(n, max(self.k, 1)))

        def rows(which, sign):
            M = sign * (G[which] @ S)
            return M.tocsr(), sign * (c[which] - G[which] @ self.shift)
        eq = rows(np.array(left, int), 1.0)
        ub = [rows(np.flatnonzero(below), 1.0), rows(np.flatnonzero(above), -1.0)]
        # A tight limit's own dual is never positive.
        limits = np.arange(self.n_eq, n)
        on = limits[col[limits] >= 0]
        ub.append((csr_matrix((np.ones(len(on)), (range(len(on)), col[on])),
                              shape=(len(on), max(self.k, 1))),
                   -self.shift[on]))
        self.eq = _tightest([eq], both=True)
        self.ub = _tightest(ub)
        pairs = [(cols[0], b) for (cols, _), _ in self.eq + self.ub
                 for b in cols]
        g = coo_matrix((np.ones(len(pairs)), tuple(zip(*pairs))),
                       shape=(self.k, self.k)) if pairs else None
        self.part = (connected_components(g, directed=False)[1]
                     if g is not None else np.arange(self.k))
        self.cache = {}

    def matrices(self, part):
        if part not in self.cache:
            here = np.flatnonzero(self.part == part)
            at = {int(v): i for i, v in enumerate(here)}
            out = [at]
            for kind in (self.eq, self.ub):
                r, i, v, b = [], [], [], []
                for (cols, vals), rhs in kind:
                    if cols[0] in at:
                        r += [len(b)] * len(cols)
                        i += [at[k] for k in cols]
                        v += vals
                        b.append(rhs)
                out += [csr_matrix((v, (r, i)), shape=(len(b), len(at)))
                        if b else None, b or None]
            self.cache[part] = out
        return self.cache[part]

    def extremes(self, weights):
        """(lowest, highest) value of sum(weight x dual) over the set."""
        fixed, d = 0.0, {}
        for i, w in weights.items():
            fixed += w * self.shift[i]
            if self.col[i] >= 0:
                d[int(self.col[i])] = d.get(int(self.col[i]), 0.0) + w
        ends = [fixed, fixed]
        for part in {self.part[k] for k, w in d.items() if abs(w) > 1e-14}:
            at, Ae, be, Au, bu = self.matrices(part)
            goal = np.zeros(len(at))
            for k, w in d.items():
                if k in at:
                    goal[at[k]] = w
            for e, sign in ((0, 1.0), (1, -1.0)):
                r = linprog(sign * goal, A_eq=Ae, b_eq=be, A_ub=Au, b_ub=bu,
                            bounds=(None, None), method="highs")
                if r.status == 3:       # nothing holds this end
                    ends[e] = -sign * np.inf
                elif not r.success:
                    raise solver.SolverError(
                        f"a price range could not be measured: {r.message}")
                else:
                    ends[e] += sign * r.fun
        return ends


def _hstack(a, b):
    from scipy.sparse import hstack
    return hstack([a, b])


def _tightest(groups, both=False):
    """Distinct conditions as [((columns, values), limit)], keeping only the
    tightest of any that say the same thing."""
    best = {}
    for M, rhs in groups:
        M = M.tocsr()
        M.sum_duplicates()
        for r in range(M.shape[0]):
            s = slice(M.indptr[r], M.indptr[r + 1])
            entry = [(int(i), float(v)) for i, v in
                     zip(M.indices[s], M.data[s]) if abs(v) > 1e-12]
            if not entry:
                continue                # says nothing about an open price
            key = (tuple(i for i, _ in entry), tuple(v for _, v in entry))
            if both:                    # an equality; repeats agree
                best.setdefault(key, float(rhs[r]))
            else:
                best[key] = min(best.get(key, np.inf), float(rhs[r]))
    return list(best.items())


class Stage:
    """One solved programme, and which calendar months it priced.

    `blocks` is [(lp, first row, first column, weight, months added)]: one for
    an ordinary plan, one per future for a hedge. A block's price in month t is
    its dual divided by `scale`; `weight` is what that price counts for in the
    figure reported (a hedge reports the expected price)."""

    def __init__(self, problem, blocks, months):
        self.problem, self.blocks, self.months = problem, blocks, months

    @classmethod
    def of(cls, world, months, offset=0, as_block=False):
        """A plan for one world: its month 1 is calendar month 1 + offset."""
        def problem():
            lp = solver._build(world, as_block=as_block)
            r = linprog(c=lp.cost, A_eq=lp.A_eq, b_eq=lp.b_eq, A_ub=lp.A_ub,
                        b_ub=lp.b_ub, bounds=lp.bounds, method="highs")
            if not r.success:
                raise solver.SolverError(r.message)
            return ((lp.cost, lp.A_eq, lp.A_ub, lp.b_ub, lp.bounds, r.x),
                    [(lp, 0, 0, 1.0, 1.0, offset)])
        return cls(problem, None, months)

    def open(self):
        problem, blocks = (self.problem() if callable(self.problem)
                           else (self.problem, self.blocks))
        return _Face(*problem), blocks


def _functional(face, blocks, node, commodity, months):
    """{dual index: weight} and a constant, for a weighted sum of months.

    A price is the balance dual plus each unmet tranche's bound dual (M17);
    where a tranche goes wholly unserved that bound dual is value - price."""
    d, fixed, priced = {}, 0.0, False
    for lp, row0, col0, scale, weight, offset in blocks:
        for month, w in months.items():
            t = month - 1 - offset
            row = lp.in_of.get((node, commodity, t))
            if row is None:
                continue
            priced = True
            w = w * weight / scale
            row += row0
            d[row] = d.get(row, 0.0) + w
            shares = solver.tranches_of(lp.node_by_id[node], commodity)
            for tr, c in zip(shares, lp.short_cols[(node, commodity, t)]):
                if face.at_hi[col0 + c]:
                    d[row] -= w * tr["share"]
                    fixed += w * tr["share"] * face.cost[col0 + c]
    if not priced:
        raise solver.SolverError(
            f"no plan priced {node} {commodity} in months {list(months)}")
    return d, fixed


def price_range(record):
    """(low, high) when a price is a range; None when it is one number, was
    never determinate, or has not been measured."""
    if not record or record.get("firm", True):
        return None
    return record["low"], record["high"]


def mark_price_ranges(solution, world=None):
    """Add `low`, `high`, `firm` to every determinate price, in place.

    `world` is needed for an ordinary solve; a view that locks in months
    carries its own stages. Raises if a reported price falls outside its own
    range, which would mean this module and the solver disagree."""
    T = solution.periods
    stages = solution.pricing_stages
    if stages is None:
        if world is None:
            raise ValueError("this solution carries no stages, so say which "
                             "world it solved")
        stages = [Stage.of(world, range(1, T + 1))]
    rows = {}
    for r in solution.period_prices:
        rows.setdefault((r["node"], r["commodity"]), []).append(r)
    annual = {(p["node"], p["commodity"]): p for p in solution.prices}
    ends = {id(r): [0.0, 0.0] for rs in rows.values() for r in rs}
    ends.update({id(p): [0.0, 0.0] for p in annual.values()})
    seen = set()
    for stage in stages:
        face, blocks = stage.open()
        mine, asks = set(stage.months), {}
        if seen & mine:
            raise ValueError("two plans claim the same month's price")
        seen |= mine

        def ask(record, key, months):
            d, fixed = _functional(face, blocks, *key, months)
            # Months whose prices move together share one measurement.
            net = {}
            base = fixed
            for i, w in d.items():
                base += w * face.shift[i]
                if face.col[i] >= 0:
                    k = int(face.col[i])
                    net[k] = net.get(k, 0.0) + w
            net = tuple(sorted((k, round(w, 12)) for k, w in net.items()
                               if abs(w) > 1e-12))
            asks.setdefault(net, [d, base, []])[2].append((record, base))

        for key, rs in rows.items():
            demand = {r["month"]: r["demand"] for r in rs}
            total = sum(demand.values())
            level = (total <= solver.EPS
                     or all(v == rs[0]["demand"] for v in demand.values()))
            for r in rs:
                if r["determinate"] and r["month"] in mine:
                    ask(r, key, {r["month"]: 1.0})
            p = annual.get(key)
            share = {m: 1.0 / len(rs) if level else v / total
                     for m, v in demand.items() if m in mine}
            if p is not None and p["determinate"] and share:
                ask(p, key, share)

        def measure(item):
            net, (d, base, who) = item
            if not net:
                return who, (0.0, 0.0)
            fixed = sum(w * face.shift[i] for i, w in d.items())
            a, b = face.extremes(d)
            return who, (a - fixed, b - fixed)
        # One at a time on purpose: solving in threads crashed Python once.
        for who, (a, b) in map(measure, asks.items()):
            for record, base in who:
                ends[id(record)][0] += base + a
                ends[id(record)][1] += base + b
    for r in solution.period_prices + solution.prices:
        if not r["determinate"]:
            continue
        low, high = ends[id(r)]
        if not (low - 1e-5 <= r["price"] <= high + 1e-5):
            raise solver.SolverError(
                f"{r['node']} {r['commodity']} month {r.get('month', 'all')}: "
                f"the reported price {r['price']:.6f} is outside its own "
                f"range {low:.6f} to {high:.6f}")
        r["firm"] = bool(high - low <= FIRM)
        r["low"], r["high"] = ((r["price"], r["price"]) if r["firm"]
                               else (float(low), float(high)))
    return solution
