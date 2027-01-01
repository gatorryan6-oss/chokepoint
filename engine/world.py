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
class Store:
    """Somewhere a tonne can wait (M23). Per (node, commodity) the dataset
    may list several — the US carries an `spr` and a `commercial` store with
    different provenance and different rules — so this is a LIST, shaped
    like the M17 tranche schedule.

    UNITS: the dataset is ANNUAL and dividing by T is the solver's job, so
    `carry_cost` is per tonne per YEAR and `loss_rate` is the fraction of
    held stock lost per YEAR. The solver charges `carry_cost / T` per period
    and retains `(1 - loss_rate) ** (1/T)` across one — exact compounding,
    not a linear approximation, so twelve monthly periods reproduce the
    annual figure to the last bit.

    `capacity` and `initial` are levels in Mt, not rates.
    """
    label: str
    capacity: float           # Mt the store can hold
    initial: float            # Mt held when the horizon opens — DATA
    carry_cost: float         # cost units per tonne per year, strictly > 0
    loss_rate: float          # fraction of held stock lost per year, [0, 1)
    src: str = ""
    # M30: THE BOUNDARY RULE IS PER-STORE DATA, chosen by the human off the
    # M29 probe's measured table. "floor" is M23's rule and the DEFAULT, so
    # every store written before Phase 6 keeps its exact meaning. "cycle"
    # is the periodic rule — the store must only END the year at its
    # opening level (closing >= opening, enforced by the solver as month
    # T's lower bound) and may swing freely inside the year. The probe
    # measured why NEITHER can be universal: a floor store cannot do a
    # silo's seasonal job (80 of 120 short in the harvest toy), and a
    # cycle store in a FLAT world end-dumps (drains in month 1, refills in
    # month 12, pocketing the avoided carry in the undisturbed baseline).
    # So `cycle` is CURATION, argued per store in DATA_NOTES.md, never a
    # default — and `authorize_drawdown` is rejected on cycle stores,
    # because a seasonal store needs no permission to do its seasonal job.
    boundary: str = "floor"
    # SCENARIO state, never dataset state — the same rule as a chokepoint's
    # contested_severity. Each entry is (from_period, volume): from that
    # 1-indexed month to the end of the horizon the store may sit `volume`
    # below its opening level. Volumes ADD, so two authorizations stack the
    # way two contests do. `load()` never reads this from a file; only the
    # `authorize_drawdown` op sets it.
    authorizations: tuple = ()
    # M35 INSTRUMENTATION state, never dataset state: the YEAR's opening
    # level, where that differs from `initial`. On a normal world it is
    # None and everything reads `initial`, bit-exact. The surprise stitch
    # (shock.solve_surprise) sets it on its remaining-horizon worlds,
    # where `initial` must hold the SEAM level (what the believed path
    # left in the tank) while two rules still need the original opening:
    # a cycle store's closing bound is the YEAR's opening, not the
    # seam's, and a floor store's floor is likewise the year's opening —
    # a spare-capacity tank holding transient stock at the seam must not
    # have that stock frozen into a floor. The loader never reads this
    # from a file.
    year_opening: float | None = None
    # M52: THE NATIONAL RESERVE OBLIGATION — sourced DATA, per store.
    # `obligation` is the raw sourced dict ({"kind": "days_of_cover",
    # "days": D, "basis": "net_imports"|"consumption", "src": ...});
    # `obligation_level` is the Mt figure the LOADER computed from it
    # (days x the node's annual basis figure / 365), stored here so the
    # number every bound and every screen uses is inspectable and
    # traceable — never re-derived at solve time in two places. Both
    # default to nothing, and an unobligated store is BIT-EXACT today's
    # (the M17/M23/M30 absent-means-identical pattern). The level is a
    # LEVEL in Mt, not a rate: remaining-horizon and head worlds carry
    # it UNSCALED, exactly as they carry `initial` and `capacity`.
    # M97: a stock law counts fuel used AT HOME, and since M97 crude demand
    # is refinery intake, which includes fuel refined for export. So the
    # record may carry `home_use` ({"value": Mt/yr, "src": ...}) and the
    # days then count against that instead of the node's demand.
    obligation: dict | None = None
    obligation_level: float = 0.0

    def obligation_floor_in(self, period):
        """The mandate's own floor in `period` (0-indexed): the loader's
        computed level, less whatever an `authorize_drawdown` has
        released by then — a real release IS a temporary suspension of
        the mandate, which is what the US and the IEA actually did in
        2022 and 2026, so the op lowers this floor exactly as it lowers
        a curated one (probed at M51, `from` month biting)."""
        if self.obligation_level <= 0.0:
            return 0.0
        allowance = sum(vol for frm, vol in self.authorizations
                        if period + 1 >= frm)
        return max(0.0, self.obligation_level - allowance)

    def opening_of_year(self):
        """The year's opening level — `initial` except on a stitched
        remaining-horizon world, where `initial` is the seam."""
        return self.initial if self.year_opening is None else \
            self.year_opening

    def floor_in(self, period):
        """The lowest level this store may sit at in `period` (0-indexed).

        THE BOUNDARY RULE, probed at M23 and chosen deliberately: a store's
        opening level is a FLOOR IN EVERY PERIOD, not just at the horizon's
        end. The reason is measured, not stylistic. In a flat world with
        perfect foresight and a positive carrying cost, stock that may be
        drawn freely is worth draining at the first opportunity and buying
        back at the last — so a closing-only floor drains every tank on
        earth in month 1 and refills it in month 12, IN THE BASELINE. The
        probe measured exactly that: stock path [0, 0, 10] against an
        opening level of 10.

        Freezing the opening level says the honest thing instead: this
        model has no risk and no surprise, so it cannot explain why anyone
        holds stock — the reason lives outside it, and drawing on that
        stock takes an explicit decision. `authorize_drawdown` is that
        decision, and it is the only thing that lowers this floor.

        A store curated to open EMPTY has a floor of zero everywhere and is
        therefore freely usable — which is how the dataset says "this is
        spare capacity" rather than "this is somebody's reserve".

        M30: a `cycle` store has NO per-period floor — its one obligation
        is the closing bound (level >= opening in the LAST month), which
        the solver applies where it builds the store's bounds, because it
        needs to know which month is last and this object does not.
        Authorizations never reach a cycle store; plan() rejects them.
        """
        if self.boundary == "cycle":
            # M52: a cycle store still has no CURATED floor — but a
            # sourced obligation gives it one, which is the mechanism by
            # which japan's and korea's first-chance-draining tanks stop
            # draining. Unobligated cycle stores return 0.0, bit-exact.
            return self.obligation_floor_in(period)
        allowance = sum(vol for frm, vol in self.authorizations
                        if period + 1 >= frm)
        # M52: the mandate composes with the curated floor BY MAX (the
        # M51 probe measured both ways round), and the allowance
        # releases the composed floor — one release, whichever term it
        # relieves.
        return max(0.0,
                   max(self.opening_of_year(), self.obligation_level)
                   - allowance)

    def retain_per_period(self, periods):
        """The fraction of held stock that survives one period."""
        if self.loss_rate <= 0.0:
            return 1.0
        return (1.0 - self.loss_rate) ** (1.0 / periods)


@dataclass
class Node:
    id: str
    name: str
    xy: tuple
    production: dict          # commodity id -> Mt/yr (float)
    consumption: dict         # commodity id -> Mt/yr (float)
    # M17: the demand-side value structure. commodity id -> list of
    # {"label": str, "share": float, "value": float}, canonically ordered by
    # DESCENDING value (the loader refuses any other order, so the LP's
    # column layout is deterministic). A tranche's volume is share x this
    # node's consumption of that commodity — shares, not tonnes, so
    # scale_demand scales every tranche with the demand it belongs to and
    # needs no special case. ABSENT means the M2 behaviour exactly: one
    # implicit tranche covering all demand at SHORTAGE_PENALTY (bit-exact,
    # test-pinned). Empty dict is the default so every hand-built toy world
    # keeps working unchanged.
    tranches: dict = field(default_factory=dict)
    # M23: commodity id -> list[Store]. Absent means this node holds nothing
    # of that commodity, which is the pre-M23 world exactly.
    stores: dict = field(default_factory=dict)
    # M23 SCENARIO state: a modification carrying a `periods` range changes
    # only those months, so the scalar above keeps its whole-horizon meaning
    # and every pre-M23 consumer reads what it always read. {t: {c: value}}.
    production_by_period: dict | None = None
    consumption_by_period: dict | None = None
    # M30: THE SEASONS ARE DATASET STATE. commodity id -> a list of
    # `periods` non-negative weights whose mean the loader REQUIRES to be
    # exactly 1 — the annual figure keeps its sourced meaning and the
    # profile only distributes it across the year. Absent means flat
    # (weight 1 every month), which is the pre-M30 world BIT-EXACT: the
    # accessors below return the unmultiplied value on the exact code path
    # they always ran. Profiles multiply ON TOP of scenario state — a shock
    # that halves a month halves that month's SEASONAL quantity — which is
    # why the `*_base_in` accessors exist: they are what scenario books
    # read and write, so a stacked shock composes with the season instead
    # of silently erasing it (the M23 `_evolve` trap, pre-empted).
    production_profile: dict = field(default_factory=dict)
    consumption_profile: dict = field(default_factory=dict)

    def production_base_in(self, commodity, period):
        """Production capacity in `period` BEFORE the seasonal weight —
        the scenario-facing value (scalar, or a shock's override). This is
        what `_evolve`'s books read and what its overrides mean."""
        if self.production_by_period is not None:
            over = self.production_by_period.get(period)
            if over is not None and commodity in over:
                return over[commodity]
        return self.production.get(commodity, 0.0)

    def consumption_base_in(self, commodity, period):
        """Demand in `period` before the seasonal weight — see above."""
        if self.consumption_by_period is not None:
            over = self.consumption_by_period.get(period)
            if over is not None and commodity in over:
                return over[commodity]
        return self.consumption.get(commodity, 0.0)

    def production_in(self, commodity, period):
        """Production capacity in `period`, as an ANNUAL rate. The solver
        divides by T; the dataset never stops being annual. M30: a profiled
        commodity's rate is the base rate times that month's weight."""
        base = self.production_base_in(commodity, period)
        prof = self.production_profile.get(commodity) if \
            self.production_profile else None
        if prof is None:
            return base
        return base * prof[period]

    def consumption_in(self, commodity, period):
        """Demand in `period`, as an ANNUAL rate — seasonal where profiled."""
        base = self.consumption_base_in(commodity, period)
        prof = self.consumption_profile.get(commodity) if \
            self.consumption_profile else None
        if prof is None:
            return base
        return base * prof[period]

    def stores_of(self, commodity):
        return (self.stores or {}).get(commodity, [])


@dataclass
class Edge:
    id: str
    frm: str
    to: str
    cost: float               # cost units per tonne
    capacity: float | None    # Mt/yr, or None for an uncapped sea lane
    chokepoints: list
    commodities: list
    mode: str                 # one of TRANSPORT_MODES
    distance_km: float
    # M70: an OVERLAND corridor's ceiling is the M8 product too —
    # `capacity_real x modelled_share` — once a commodity split is argued
    # at the edge (M59 left all five at share 1.0 by construction; the
    # human narrowed four as a set at M69's stop). Optional on the file:
    # a lane that states neither keeps capacity_real == capacity and
    # share 1.0, so every pre-M70 edge is bit-exact. The loader checks
    # the product where both are stated, exactly as for a chokepoint.
    capacity_real: float | None = None
    modelled_share: float = 1.0
    # M23 SCENARIO state, as on Node — see the note there.
    capacity_by_period: dict | None = None
    commodities_by_period: dict | None = None

    def capacity_in(self, period):
        if self.capacity_by_period is not None:
            if period in self.capacity_by_period:
                return self.capacity_by_period[period]
        return self.capacity

    def commodities_in(self, period):
        if self.commodities_by_period is not None:
            if period in self.commodities_by_period:
                return self.commodities_by_period[period]
        return self.commodities


# The three kinds of ceiling a chokepoint can rest on (M8). This is the
# allowed set; `tests/test_invariants.py` checks the dataset against it.
CAPACITY_BASES = ("authority", "study", "observed_peak")

# How a lane physically moves cargo (M13). `sea` is a ship, `pipeline` is a
# steel tube, and `overland` is rail, road or pipe across a land border —
# the five lanes the dataset's own notes describe as landlocked or overland,
# which until M13 were all mislabelled `sea`. The mode is not decoration: it
# is the reason a lane's commodity list is what it is, and the loader
# refuses a mode it does not recognise so a typo cannot quietly become a
# fourth kind of transport.
TRANSPORT_MODES = ("sea", "pipeline", "overland")


@dataclass
class Chokepoint:
    id: str
    name: str
    xy: tuple
    capacity: float           # Mt/yr, shared across every commodity
    # M8: capacity is not one number any more, it is a product. `capacity`
    # is what the solver consumes; these two say where it came from, so a
    # saturation claim on screen can always name the evidence under it.
    # Defaults exist for hand-built worlds (tests, probes), NOT for the
    # dataset — `load()` requires all three and refuses a file without them.
    # The default basis is deliberately the WEAKEST tier: a chokepoint
    # conjured in a test has no authority behind its ceiling, and defaulting
    # to the strong label would let a toy world make a claim it cannot back.
    capacity_real: float | None = None   # the all-cargo ceiling, Mt/yr
    modelled_share: float = 1.0          # the fraction crude/LNG/grain claim
    capacity_basis: str = "observed_peak"
    # M12: SCENARIO state, never dataset state. A contested chokepoint
    # charges the world's war-risk premium per tonne, times this severity,
    # on every lane that transits it. The baseline is never contested — the
    # loader does not read this field from a file; only a scenario's
    # `contest_chokepoint` op (engine/shock.py) sets it, which is why it
    # defaults to 0.0 here and why the solver adds nothing when it is 0.
    contested_severity: float = 0.0
    # M101: "strait" (a passage of water) or "terminal" (a loading
    # terminal held as a shared ceiling, e.g. Canada's Westridge). The
    # solver treats both alike. The undisturbed-world health checks do not:
    # a strait running full with no shock means its ceiling is wrong, while
    # a single export terminal running full is an ordinary state.
    kind: str = "strait"
    # M23 SCENARIO state, as on Node and Edge — see the note there.
    capacity_by_period: dict | None = None
    severity_by_period: dict | None = None

    def capacity_in(self, period):
        if self.capacity_by_period is not None:
            if period in self.capacity_by_period:
                return self.capacity_by_period[period]
        return self.capacity

    def severity_in(self, period):
        if self.severity_by_period is not None:
            if period in self.severity_by_period:
                return self.severity_by_period[period]
        return self.contested_severity

    def __post_init__(self):
        # Keep the product identity true by construction. A hand-built
        # chokepoint states one ceiling; that ceiling IS its real one, with
        # the whole of it available to the three commodities.
        if self.capacity_real is None:
            self.capacity_real = self.capacity


@dataclass
class World:
    commodities: list         # list of commodity id strings
    nodes: list               # list[Node]
    edges: list               # list[Edge]
    chokepoints: list         # list[Chokepoint]
    raw: dict                 # the annotated JSON, provenance intact
    warnings: list = field(default_factory=list)
    # M12: the war-risk premium schedule — commodity id -> cost units per
    # tonne per transit of a CONTESTED chokepoint, at severity 1.0. Dormant
    # until a scenario contests something. Empty means this world has no
    # schedule (hand-built toys); the real dataset must carry one, and
    # `load()` refuses a file without it.
    war_risk_premium: dict = field(default_factory=dict)
    # M101: what a CANAL charges a tonne of each cargo that passes it —
    # chokepoint id -> commodity id -> cost units per tonne. Unlike the
    # war-risk premium this is DATASET state and always on: a toll is part
    # of what the route costs in an ordinary year. Empty means no toll
    # anywhere, which is every world before M101 bit for bit. It rides
    # through apply(), collapsed() and the stitched worlds by reference.
    canal_tolls: dict = field(default_factory=dict)
    # M105: what a LANE charges a tonne of each cargo, where cargoes pay
    # different freight — edge id -> commodity id -> cost units per tonne.
    # A lane or cargo absent here pays the lane's one `cost`, so an empty
    # dict is every world before M105 bit for bit. Read it ONLY through
    # `solver.lane_cost`. Rides by reference wherever canal_tolls does.
    lane_costs: dict = field(default_factory=dict)
    # M23: how many periods the horizon is cut into. The dataset stays
    # ANNUAL whatever this is — dividing by T is the solver's job — so
    # `periods = 1` means the period IS the year, which is the pre-M23
    # model bit-for-bit (at T=1 no store emits a column: there is no second
    # period to carry a tonne into). Time lives HERE, in the World, which
    # is why `solve()` still takes no time argument and the invariant test
    # that forbids one survives verbatim.
    periods: int = 1
    # M30: which calendar month period 1 is — "YYYY-MM", or None for a
    # dataset that makes no calendar claim. The loader REQUIRES it the
    # moment any profile or any `cycle` store exists, because both are
    # phase-sensitive: a harvest profile's month 9 and a store's opening
    # reading must describe the same real months or the whole cycle starts
    # misaligned (the M29 probe measured both failure directions). M27
    # refused month names because the dataset made no calendar claim; this
    # field is the dataset making one, with provenance in `raw`.
    calendar_origin: str | None = None

    def collapsed(self):
        """This same world with its clock removed — ONE period, which IS
        the year (M24).

        Not an approximation and not a conversion: the dataset is annual
        whatever `periods` says, and at T=1 a store emits no column at all
        (there is no second period to carry a tonne into), so this returns
        the pre-clock static world bit for bit. Solving it gives the
        answers this project produced from M2 to M22.

        It exists because some instruments are measurements OF the static
        engine — the severity sweeps and the tranche-sensitivity records —
        and their live-agreement tests must keep asking the question they
        were built to ask, rather than quietly becoming measurements of
        whatever the dynamic world does next.

        Everything is shared by reference except the period count: nodes,
        edges and chokepoints are read-only to the solver, and copying 31
        provenance-tagged nodes per call would be waste.

        M30: PROFILES ARE STRIPPED, because a T-long weight list is
        meaningless at T=1 and indexing it with the single period would
        silently apply one month's season to the whole year. Stripping is
        exact, not approximate: a profile's mean is 1 by loader guarantee,
        so the annual total IS the unprofiled figure and the static world
        keeps meaning what it has meant since M2. Nodes with no profile
        ride through by reference exactly as before.
        """
        nodes = self.nodes
        if any(n.production_profile or n.consumption_profile
               for n in self.nodes):
            nodes = [
                Node(id=n.id, name=n.name, xy=tuple(n.xy),
                     production=n.production, consumption=n.consumption,
                     tranches=n.tranches, stores=n.stores,
                     production_by_period=n.production_by_period,
                     consumption_by_period=n.consumption_by_period)
                if (n.production_profile or n.consumption_profile) else n
                for n in self.nodes]
        return World(commodities=self.commodities, nodes=nodes,
                     edges=self.edges, chokepoints=self.chokepoints,
                     raw=self.raw, warnings=self.warnings,
                     war_risk_premium=self.war_risk_premium,
                     canal_tolls=self.canal_tolls,
                     lane_costs=self.lane_costs, periods=1,
                     calendar_origin=self.calendar_origin)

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

    # ---- the clock (M23) ---------------------------------------------
    # How many periods the horizon is cut into. Absent means 1, which is
    # the pre-M23 world exactly — so every dataset written before the clock
    # existed keeps its meaning without being touched.
    periods = raw.get("periods", 1)
    try:
        periods = int(periods)
    except (TypeError, ValueError):
        problems.append(f"'periods' is {raw.get('periods')!r}, not a whole "
                        "number of periods")
        periods = 1
    if periods < 1:
        problems.append(
            f"'periods' is {periods}; the horizon must have at least one "
            "period. One period means the period IS the year, which is the "
            "single-period model this project started as."
        )
        periods = 1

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

        # ---- M17: demand tranches ------------------------------------
        # Optional. Where present, this is the node's willingness-to-pay
        # structure: what each slice of its demand is worth to the buyer
        # who would go without. The loader validates the SHAPE here; the
        # revealed-preference floor (every value above the node's baseline
        # delivered price) needs a solve, so it lives in the invariants
        # suite, not in the loader.
        tranches = {}
        for c, tlist in (n.get("tranches") or {}).items():
            twhere = f"node {nid!r} tranches[{c!r}]"
            if c not in commodities:
                problems.append(f"{twhere}: unknown commodity {c!r}")
                continue
            if cons.get(c, 0.0) <= 0.0:
                problems.append(
                    f"{twhere}: this node consumes no {c}, so splitting its "
                    "demand into tranches would be a value structure on "
                    "nothing — either the demand figure or the tranche "
                    "block is wrong."
                )
                continue
            if not isinstance(tlist, list) or not tlist:
                problems.append(
                    f"{twhere}: must be a non-empty list of tranches, got "
                    f"{tlist!r}"
                )
                continue
            parsed, labels = [], set()
            for j, t in enumerate(tlist, 1):
                label = (t or {}).get("label")
                if not label or not isinstance(label, str):
                    problems.append(
                        f"{twhere} #{j}: every tranche needs a 'label' — the "
                        "panel and the report name who went unserved by it."
                    )
                    label = f"#{j}"
                if label in labels:
                    problems.append(f"{twhere}: duplicate label {label!r}")
                labels.add(label)
                share = _value((t or {}).get("share"),
                               f"{twhere} #{j} share")
                value = _value((t or {}).get("value"),
                               f"{twhere} #{j} value")
                if share is None or not (0.0 < share <= 1.0):
                    problems.append(
                        f"{twhere} #{j}: share {share!r} must be a fraction "
                        "of this node's demand in (0, 1]."
                    )
                    share = 0.0
                if value is None or value <= 0.0:
                    problems.append(
                        f"{twhere} #{j}: value {value!r} must be positive — "
                        "it is what an unserved tonne costs this tranche's "
                        "buyer, and zero would mean demand nobody minds "
                        "losing, which is not demand."
                    )
                    value = 0.0
                rec = {"label": label, "share": share, "value": value}
                # M70: a value may carry a BAND — the sourced interval it
                # was argued inside (floor, ceiling, their sources). The
                # loader carries it, the solver ignores it, and the
                # invariants suite checks the value sits inside it; the
                # sweep (M71) reads it from here, never from a constant.
                band = (t or {}).get("band")
                if band is not None:
                    if not isinstance(band, dict) or not {"floor", "ceiling"} <= set(band):
                        problems.append(
                            f"{twhere} #{j}: band must be a mapping with "
                            f"'floor' and 'ceiling', got {band!r}"
                        )
                    else:
                        rec["band"] = band
                parsed.append(rec)
            total = sum(t["share"] for t in parsed)
            if abs(total - 1.0) > 1e-6:
                problems.append(
                    f"{twhere}: shares sum to {total:.6f}, not 1. The "
                    "tranches partition this node's demand; a gap would be "
                    "demand with no value and an overlap would be demand "
                    "counted twice."
                )
            values = [t["value"] for t in parsed]
            if any(a <= b for a, b in zip(values, values[1:])):
                problems.append(
                    f"{twhere}: values must be strictly DESCENDING "
                    f"(got {values}). The order is canonical — the captive "
                    "core first — so the LP's column layout is deterministic "
                    "and two datasets stating the same structure produce the "
                    "same plan."
                )
            tranches[c] = parsed

        # ---- M23: stores ---------------------------------------------
        # Optional. Where present, this is what the node can hold back and
        # release later. The loader validates the SHAPE and the arithmetic;
        # the boundary rule that decides when a store may be drawn lives in
        # the solver, because it is a statement about the LP, not the data.
        stores = {}
        for c, slist in (n.get("stores") or {}).items():
            swhere = f"node {nid!r} stores[{c!r}]"
            if c not in commodities:
                problems.append(f"{swhere}: unknown commodity {c!r}")
                continue
            if not isinstance(slist, list) or not slist:
                problems.append(
                    f"{swhere}: must be a non-empty list of stores, got "
                    f"{slist!r}"
                )
                continue
            parsed, labels = [], set()
            for j, st in enumerate(slist, 1):
                st = st or {}
                label = st.get("label")
                if not label or not isinstance(label, str):
                    problems.append(
                        f"{swhere} #{j}: every store needs a 'label' — the "
                        "panel names which tank was drawn, and 'spr' and "
                        "'commercial' are different claims about the same "
                        "barrels."
                    )
                    label = f"#{j}"
                if label in labels:
                    problems.append(f"{swhere}: duplicate label {label!r}")
                labels.add(label)
                cap = _value(st.get("capacity"), f"{swhere} #{j} capacity")
                init = _value(st.get("initial"), f"{swhere} #{j} initial")
                carry = _value(st.get("carry_cost"),
                               f"{swhere} #{j} carry_cost")
                loss = _value(st.get("loss_rate"), f"{swhere} #{j} loss_rate")
                if loss is None:
                    loss = 0.0
                src = st.get("src")
                if cap is None or cap <= 0.0:
                    problems.append(
                        f"{swhere} #{j}: capacity {cap!r} must be positive — "
                        "a store that can hold nothing is not a store, it is "
                        "an honesty note, and belongs in DATA_NOTES.md."
                    )
                    cap = 0.0
                if init is None or init < 0.0:
                    problems.append(
                        f"{swhere} #{j}: initial {init!r} must be zero or "
                        "more. It is the level when the horizon opens, and "
                        "it is DATA."
                    )
                    init = 0.0
                if cap and init > cap + 1e-9:
                    problems.append(
                        f"{swhere} #{j}: initial {init} exceeds capacity "
                        f"{cap}. A tank cannot open fuller than it is."
                    )
                if carry is None or carry <= 0.0:
                    problems.append(
                        f"{swhere} #{j}: carry_cost {carry!r} must be "
                        "strictly positive. A zero carrying cost is free "
                        "time travel: holding and not holding become a "
                        "knife-edge tie everywhere, and the solver would "
                        "break it arbitrarily."
                    )
                    carry = 0.0
                if not (0.0 <= loss < 1.0):
                    problems.append(
                        f"{swhere} #{j}: loss_rate {loss!r} must be in "
                        "[0, 1) — a fraction of held stock lost per YEAR. "
                        "At 1.0 nothing survives a period and the store is "
                        "a hole, not a tank."
                    )
                    loss = 0.0
                if not src:
                    problems.append(
                        f"{swhere} #{j}: no 'src'. A store is a quantity "
                        "like any other and `python -m engine sources` "
                        "counts it; an unprovenanced tank is exactly the "
                        "figure this project refuses to print."
                    )
                if init > 0.0 and loss > 0.0:
                    warnings.append(
                        f"{swhere} #{j} ({label}): opens with {init:g} Mt "
                        f"AND loses {loss:.1%} a year. Boil-off applies to "
                        "HELD stock, so this store bleeds every month and "
                        "the floor forces make-up cargo to be bought in the "
                        "UNDISTURBED baseline. Lossy stores model spare "
                        "capacity and should open EMPTY."
                    )
                # M30: the boundary rule is per-store DATA. "floor" is the
                # default so every pre-Phase-6 store keeps its meaning;
                # "cycle" is a curated claim and the M29 probe measured why
                # it must never be defaulted (a cycle store in a flat world
                # end-dumps in the undisturbed baseline).
                boundary = st.get("boundary", "floor")
                if boundary not in ("floor", "cycle"):
                    problems.append(
                        f"{swhere} #{j}: boundary {boundary!r} is not a "
                        "rule this model knows. 'floor' means the opening "
                        "level may never be dipped below (a reserve); "
                        "'cycle' means the year must only END at the "
                        "opening level (working stock with a seasonal "
                        "job). Anything else would be a boundary rule "
                        "nobody argued for."
                    )
                    boundary = "floor"
                if boundary == "cycle" and init > 0.0 and cap and \
                        cap <= init + 1e-9:
                    warnings.append(
                        f"{swhere} #{j} ({label}): a cycle store whose "
                        f"capacity ({cap:g}) equals its opening level "
                        f"({init:g}) can draw down but never build above "
                        "its opening — it admits no harvest bulge, which "
                        "is usually not what 'cycle' was curated to say."
                    )
                # M52: the sourced reserve obligation. ONE shape in v1
                # (days_of_cover, per the Phase 11 review's cut); the
                # loader computes the LEVEL here so the number the
                # solver bounds with is traceable, and REJECTS what it
                # cannot mean rather than guessing.
                ob = st.get("obligation")
                ob_level = 0.0
                if ob is not None:
                    owhere = f"{swhere} #{j} ({label}) obligation"
                    kind = ob.get("kind")
                    if kind != "days_of_cover":
                        problems.append(
                            f"{owhere}: kind {kind!r} is not a shape this "
                            "model knows. v1 carries 'days_of_cover' (a "
                            "statutory reserve in days against an annual "
                            "basis); a filling-deadline shape would be "
                            "M52.5, which the M50 haul did not need."
                        )
                        ob = None
                    else:
                        basis = ob.get("basis")
                        days = ob.get("days")
                        if basis not in ("net_imports", "consumption"):
                            problems.append(
                                f"{owhere}: basis {basis!r} is not one "
                                "this model knows — 'net_imports' (the "
                                "IEA/EU shape) or 'consumption' (the "
                                "korea/japan-private shape). The basis "
                                "changes the number, so it is never "
                                "defaulted."
                            )
                            ob = None
                        elif not isinstance(days, (int, float)) or                                 days <= 0:
                            problems.append(
                                f"{owhere}: days {days!r} must be a "
                                "positive number of days."
                            )
                            ob = None
                        elif not ob.get("src"):
                            problems.append(
                                f"{owhere}: no 'src'. An obligation is a "
                                "quantity like any other, and an "
                                "unprovenanced mandate is exactly the "
                                "figure this project refuses to print."
                            )
                            ob = None
                        elif "home_use" in ob and not (
                                isinstance(ob["home_use"], dict)
                                and isinstance(ob["home_use"].get("value"),
                                               (int, float))
                                and ob["home_use"]["value"] > 0
                                and ob["home_use"].get("src")):
                            problems.append(
                                f"{owhere}: 'home_use' must be a positive "
                                "Mt-a-year figure with its own 'src'. It "
                                "replaces the node's demand in a legal "
                                "requirement, so it needs a source as much "
                                "as that demand does."
                            )
                            ob = None
                        else:
                            # M97: the law's own base where the record names
                            # one; the node's demand otherwise, as before
                            annual = (float(ob["home_use"]["value"])
                                      if "home_use" in ob
                                      else cons.get(c, 0.0))
                            if basis == "net_imports":
                                annual = max(0.0,
                                             annual - prod.get(c, 0.0))
                            ob_level = annual * float(days) / 365.0
                            if cap is not None and ob_level > cap + 1e-9:
                                problems.append(
                                    f"{owhere}: {days:g} days of {basis} "
                                    f"is {ob_level:.2f} Mt against a "
                                    f"capacity of {cap:g}. An obligation "
                                    "the tank cannot hold is not data — "
                                    "carry the store WITHOUT the "
                                    "obligation and say which cause "
                                    "(physical or curatorial) in "
                                    "DATA_NOTES.md; never shrink the "
                                    "obligation until it fits (the M50 "
                                    "feasibility-screen rule)."
                                )
                                ob = None
                                ob_level = 0.0
                parsed.append(Store(label=label, capacity=cap, initial=init,
                                    carry_cost=carry, loss_rate=loss,
                                    src=str(src or ""), boundary=boundary,
                                    obligation=ob,
                                    obligation_level=ob_level))
            stores[c] = parsed

        # ---- M30: seasonal profiles ----------------------------------
        # Optional. Twelve (or T) weights distributing an ANNUAL figure
        # across the year. The loader REJECTS a wrong mean rather than
        # renormalising it — a wrong sum is a data bug, and quiet fixing
        # is how it survives to become a result.
        profiles = {}
        for pkey, target_qty in (("production_profile", prod),
                                 ("consumption_profile", cons)):
            got = {}
            for c, block in (n.get(pkey) or {}).items():
                pwhere = f"node {nid!r} {pkey}[{c!r}]"
                if c not in commodities:
                    problems.append(f"{pwhere}: unknown commodity {c!r}")
                    continue
                if target_qty.get(c, 0.0) <= 0.0:
                    problems.append(
                        f"{pwhere}: this node's annual figure is zero, so "
                        "a seasonal shape on it is a shape on nothing — "
                        "either the figure or the profile is wrong."
                    )
                    continue
                block = block or {}
                weights = block.get("weights")
                if not isinstance(weights, list) or \
                        not all(isinstance(w, (int, float)) for w in
                                (weights or [])):
                    problems.append(
                        f"{pwhere}: needs 'weights', a list of numbers, "
                        f"got {weights!r}"
                    )
                    continue
                if len(weights) != periods:
                    problems.append(
                        f"{pwhere}: {len(weights)} weights for a horizon "
                        f"of {periods} periods. A profile says what each "
                        "month gets, so it must name every month exactly "
                        "once."
                    )
                    continue
                if any(w < 0 for w in weights):
                    problems.append(
                        f"{pwhere}: weights must be non-negative — a "
                        "negative month would be production or demand "
                        "running backwards."
                    )
                    continue
                mean = sum(float(w) for w in weights) / periods
                if abs(mean - 1.0) > 1e-9:
                    problems.append(
                        f"{pwhere}: weights average {mean:.12f}, not 1. "
                        "The annual figure is sourced and the profile "
                        "only distributes it; a mean away from 1 would "
                        "quietly rescale a provenanced number. REJECTED, "
                        "not renormalised — fix the weights."
                    )
                    continue
                if not block.get("src"):
                    problems.append(
                        f"{pwhere}: no 'src'. A seasonal shape is a "
                        "sourced claim like any other quantity."
                    )
                got[c] = [float(w) for w in weights]
            profiles[pkey] = got

        nodes.append(Node(id=nid, name=n.get("name", nid),
                          xy=tuple(n.get("xy", (0, 0))),
                          production=prod, consumption=cons,
                          tranches=tranches, stores=stores,
                          production_profile=profiles["production_profile"],
                          consumption_profile=profiles["consumption_profile"]))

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
        # ---- M8: a ceiling is capacity_real x modelled_share -------------
        real = _value(c.get("capacity_real"),
                      f"chokepoint {cid!r} capacity_real")
        share = _value(c.get("modelled_share"),
                       f"chokepoint {cid!r} modelled_share")
        basis = c.get("capacity_basis")
        if real is None or real <= 0:
            problems.append(
                f"chokepoint {cid!r} has capacity_real {real!r}. Since M8 a "
                "ceiling is a real all-cargo capacity times the share of it "
                "this model's three commodities can claim; both halves must "
                "be present so the number on screen can be taken apart."
            )
        if share is None or not (0.0 < share <= 1.0):
            problems.append(
                f"chokepoint {cid!r} has modelled_share {share!r}. It is a "
                "FRACTION of capacity_real — above 1.0 it would be a "
                "gross-up wearing a share's clothes, which is exactly the "
                "confusion M8 removed."
            )
        if basis not in CAPACITY_BASES:
            problems.append(
                f"chokepoint {cid!r} has capacity_basis {basis!r}; it must be "
                f"one of {', '.join(CAPACITY_BASES)}. A saturation claim has "
                "to name what kind of ceiling it rests on."
            )
        # The product is the whole point. If `capacity` has drifted from its
        # two halves, the screen would show a ceiling whose stated derivation
        # does not produce it — a plausible-but-wrong number of exactly the
        # kind this project keeps catching.
        # Tolerance is 1e-3 Mt/yr — a thousand tonnes a year against ceilings
        # of hundreds of millions. That is not slack for a wrong number, it is
        # room for the dataset's own 4-decimal rounding: `capacity` is stored
        # rounded, and so are the two halves it is the product of.
        if None not in (cap, real, share) and abs(cap - real * share) > 1e-3:
            problems.append(
                f"chokepoint {cid!r} has capacity {cap} but capacity_real "
                f"{real} x modelled_share {share} = {real * share}. The "
                "solver consumes the product, so the two must agree."
            )
        kind = c.get("kind", "strait")
        if kind not in ("strait", "terminal"):
            problems.append(
                f"chokepoint {cid!r} has kind {kind!r}; it must be "
                "'strait' or 'terminal'.")
        chokepoints.append(Chokepoint(id=cid, name=c.get("name", cid),
                                      xy=tuple(c.get("xy", (0, 0))),
                                      capacity=cap,
                                      capacity_real=real,
                                      modelled_share=share,
                                      capacity_basis=basis,
                                      kind=kind))

    # ---- edges -------------------------------------------------------
    edges = []
    lane_costs = {}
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

        mode = e.get("mode", "sea")
        if mode not in TRANSPORT_MODES:
            problems.append(
                f"edge {eid!r} has mode {mode!r}; this model knows "
                f"{', '.join(TRANSPORT_MODES)}. The mode says how the cargo "
                "physically moves, which is what decides the commodities the "
                "lane may carry — an unrecognised one would be silently "
                "treated as a sea lane."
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
        # ---- M70: an overland ceiling may be capacity_real x share ----
        real = _value(e.get("capacity_real"), f"edge {eid!r} capacity_real")
        share = _value(e.get("modelled_share"),
                       f"edge {eid!r} modelled_share")
        if share is None:
            share = 1.0
        elif not (0.0 < share <= 1.0):
            problems.append(
                f"edge {eid!r}: modelled_share {share} must be a fraction "
                "of the corridor in (0, 1] — the slice crude and grain may "
                "claim of an all-freight capacity."
            )
        if real is not None:
            if cap is None:
                problems.append(
                    f"edge {eid!r} states capacity_real but no capacity; "
                    "the dataset must carry the product it claims."
                )
            elif abs(cap - real * share) > 1e-6 * max(1.0, real):
                problems.append(
                    f"edge {eid!r}: capacity {cap} != capacity_real {real} "
                    f"x modelled_share {share} = {real * share}. The M8 "
                    "identity holds on an overland corridor exactly as on "
                    "a chokepoint; regenerate with tools/build_world.py."
                )
        # ---- M105: a lane may charge each cargo its own freight -------
        for c, fobj in (e.get("cost_by_cargo") or {}).items():
            v = _value(fobj, f"edge {eid!r} cost_by_cargo[{c!r}]")
            if c not in ecomms:
                problems.append(
                    f"edge {eid!r} prices {c!r} in cost_by_cargo, but the "
                    "lane does not carry it.")
            elif v is None or v < 0:
                problems.append(
                    f"edge {eid!r} cost_by_cargo[{c!r}] is {v!r}; must be "
                    ">= 0")
            else:
                lane_costs.setdefault(eid, {})[c] = v
        edges.append(Edge(id=eid, frm=frm, to=to, cost=cost, capacity=cap,
                          chokepoints=list(e.get("chokepoints", [])),
                          commodities=list(ecomms),
                          mode=mode,
                          distance_km=_value(e.get("distance_km"),
                                             f"edge {eid!r} distance_km"),
                          capacity_real=real if real is not None else cap,
                          modelled_share=share))

    # ---- war risk (M12) ----------------------------------------------
    # The premium a CONTESTED chokepoint charges per tonne, by commodity.
    # Required of a real dataset for the same reason capacity_real is: a
    # scenario op (`contest_chokepoint`) consumes it, and a dataset that
    # silently lacked it would make every contest scenario a no-op that
    # LOOKS like a finding ("fear changes nothing") while actually being a
    # missing number. The block also carries its own derivation
    # (rate x hull / cargo), and the product is checked here exactly as a
    # chokepoint's capacity = capacity_real x modelled_share is.
    war_risk_premium = {}
    wr = raw.get("war_risk")
    if not isinstance(wr, dict):
        problems.append(
            "the dataset has no 'war_risk' block. Since M12 a real dataset "
            "must state what a contested chokepoint charges per tonne — "
            "regenerate with python tools/build_world.py."
        )
    else:
        rate = _value(wr.get("rate_of_hull_value"), "war_risk rate")
        prem = wr.get("premium_per_tonne") or {}
        hulls = wr.get("hull_value_usd") or {}
        cargos = wr.get("cargo_per_transit_t") or {}
        for c in commodities:
            v = _value(prem.get(c), f"war_risk premium_per_tonne[{c!r}]")
            if v is None or v < 0:
                problems.append(
                    f"war_risk premium_per_tonne[{c!r}] is {v!r}; every "
                    "commodity needs a non-negative premium, even if zero, "
                    "so a gap can never be mistaken for a zero."
                )
                continue
            hull = _value(hulls.get(c), f"war_risk hull_value_usd[{c!r}]")
            cargo = _value(cargos.get(c),
                           f"war_risk cargo_per_transit_t[{c!r}]")
            if None in (rate, hull, cargo) or not cargo:
                problems.append(
                    f"war_risk for {c!r} is missing its derivation — rate, "
                    "hull_value_usd and cargo_per_transit_t must all be "
                    "present so the premium on screen can be taken apart."
                )
            elif abs(v - rate * hull / cargo) > 1e-3:
                problems.append(
                    f"war_risk premium_per_tonne[{c!r}] is {v} but rate "
                    f"{rate} x hull {hull} / cargo {cargo} = "
                    f"{rate * hull / cargo:.4f}. The solver consumes the "
                    "premium, so a stated derivation that does not produce "
                    "the stated number is a plausible-but-wrong figure."
                )
            war_risk_premium[c] = v

    # ---- canal tolls (M101) ------------------------------------------
    # Optional: a dataset with no block charges no toll. Where it is
    # present every figure must name a real chokepoint and a real
    # commodity and be non-negative — a negative toll is a subsidy, and a
    # misspelt strait would be a toll nobody pays that LOOKS like a finding.
    canal_tolls = {}
    cp_ids = {c.id for c in chokepoints}
    for cid, by_c in (raw.get("canal_tolls") or {}).items():
        if cid == "note":
            continue
        if cid not in cp_ids:
            problems.append(
                f"canal_tolls names {cid!r}, which is not a chokepoint in "
                "this dataset.")
            continue
        for c, fobj in by_c.items():
            v = _value(fobj, f"canal_tolls[{cid!r}][{c!r}]")
            if c not in commodities:
                problems.append(
                    f"canal_tolls[{cid!r}] names {c!r}, which is not a "
                    "commodity in this dataset.")
            elif v is None or v < 0:
                problems.append(
                    f"canal_tolls[{cid!r}][{c!r}] is {v!r}; a toll is a "
                    "non-negative charge per tonne.")
            elif v > 0:
                canal_tolls.setdefault(cid, {})[c] = v

    # ---- M30: the calendar origin ------------------------------------
    # Which real month period 1 is, "YYYY-MM". Required the moment the
    # dataset makes any phase-sensitive claim — a profile or a cycle
    # store — because the M29 probe measured both misalignment directions:
    # an opening curated for the wrong month produces phantom shortage one
    # way and negative baseline prices the other.
    calendar_origin = raw.get("calendar_origin")
    if calendar_origin is not None:
        co = str(calendar_origin)
        ok = (len(co) == 7 and co[4] == "-" and co[:4].isdigit()
              and co[5:7].isdigit() and 1 <= int(co[5:7]) <= 12)
        if not ok:
            problems.append(
                f"calendar_origin {calendar_origin!r} is not 'YYYY-MM'. "
                "It names which real month period 1 is, so every profile "
                "and every store opening can be checked against the same "
                "clock."
            )
            calendar_origin = None
        else:
            calendar_origin = co
    any_profile = any(n.production_profile or n.consumption_profile
                      for n in nodes)
    any_cycle = any(st.boundary == "cycle"
                    for n in nodes for held in (n.stores or {}).values()
                    for st in held)
    if (any_profile or any_cycle) and calendar_origin is None:
        what = ("seasonal profiles" if any_profile else "") + \
               (" and " if any_profile and any_cycle else "") + \
               ("cycle stores" if any_cycle else "")
        problems.append(
            f"this dataset carries {what} but no 'calendar_origin'. Both "
            "are phase-sensitive: month 9 of a harvest profile and a "
            "store's dated opening reading must describe the same real "
            "months, and without an origin nobody can check that they do."
        )

    if problems:
        raise WorldIntegrityError(
            f"{path} failed {len(problems)} integrity check(s):\n  - "
            + "\n  - ".join(problems)
        )

    world = World(commodities=commodities, nodes=nodes, edges=edges,
                  chokepoints=chokepoints, raw=raw, warnings=warnings,
                  war_risk_premium=war_risk_premium,
                  canal_tolls=canal_tolls, lane_costs=lane_costs,
                  periods=periods,
                  calendar_origin=calendar_origin)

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
