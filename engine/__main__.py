"""engine/__main__.py — inspect the world from the command line.

The whole point of M1 is that the dataset is interrogable before any of it
is drawn. Everything here reads; nothing writes.

    python -m engine check
    python -m engine nodes
    python -m engine producers crude_oil
    python -m engine consumers grain
    python -m engine node saudi_arabia
    python -m engine routes saudi_arabia japan
    python -m engine chokepoint malacca
    python -m engine sources
"""
import argparse
import sys
from pathlib import Path

from engine.world import WorldIntegrityError, load

# The console rule: print ASCII or force UTF-8 stdout.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORLD = ROOT / "data" / "world.json"


def _world(args):
    return load(args.world)


def _mt(x):
    return f"{x:,.1f}"


# ---------------------------------------------------------------- commands
def cmd_check(args):
    """Load the dataset and report what the integrity checks found."""
    world = _world(args)
    print(f"OK — {args.world}")
    print(f"  {len(world.nodes)} nodes, {len(world.edges)} edges, "
          f"{len(world.chokepoints)} chokepoints")
    print(f"  commodities: {', '.join(world.commodities)}")
    print(f"  baseline year: {world.raw.get('baseline_year')} "
          f"(unit: {world.raw.get('unit')})")
    print()
    print("  world balance, Mt/yr:")
    for c in world.commodities:
        p, x = world.balance(c)
        gap = (p - x) / x if x else 0.0
        print(f"    {c:<10} production {_mt(p):>10}   "
              f"consumption {_mt(x):>10}   ({gap:+.1%})")
    print()
    census = _provenance_census(world.raw)
    total = sum(census.values())
    sourced = sum(n for s, n in census.items()
                  if s.split(":")[0] in world.raw.get("sources", {}))
    print(f"  provenance: {total} quantities — {sourced} from consulted "
          f"sources, {census.get('derived', 0)} derived, "
          f"{census.get('recollection', 0)} unverified recollection")
    # M101: every pipe, where it really ends, its ceiling and whose figure
    # that is. A pipe's ending decides which strait its oil still has to
    # pass, so it is printed, not left in the file.
    pipes = [e for e in world.raw.get("edges", []) if e.get("mode") == "pipeline"]
    if pipes:
        print()
        print("  pipelines (crude only), Mt/yr:")
        for e in pipes:
            cap = e.get("capacity") or {}
            via = (" via " + ", ".join(e["chokepoints"])
                   if e.get("chokepoints") else "")
            print(f"    {e['from']:<14} -> {e['to'] + via:<24} "
                  f"{cap.get('value', 0):>7.1f}  [{cap.get('src', '?')}]")
    tolls = world.raw.get("canal_tolls") or {}
    for canal, by_c in tolls.items():
        if canal == "note":
            continue
        print(f"  {canal} toll, per tonne, both passages: " + ", ".join(
            f"{c} {rec['value']:.2f}" for c, rec in by_c.items()))
    freight = world.raw.get("freight") or {}
    if freight:
        print()
        print("  freight, dollars a tonne per 1,000 km:")
        for c, rec in freight.get("sea_per_1000km", {}).items():
            print(f"    sea, {c:<10} {rec['value']:>6.3f}  "
                  f"[{', '.join(rec.get('sources', [rec['src']]))}]")
        for key in ("pipeline_per_1000km", "overland_per_1000km"):
            if key in freight:
                print(f"    {key.split('_')[0] + ',':<15} "
                      f"{freight[key]['value']:>6.3f}  "
                      f"[{freight[key]['src']}: unsourced]")
    if world.warnings:
        print()
        print(f"  {len(world.warnings)} warning(s):")
        for w in world.warnings:
            print(f"    ! {w}")
    return 0


def cmd_nodes(args):
    world = _world(args)
    print(f"{'id':<20} {'name':<40} {'x':>4} {'y':>4}")
    for n in sorted(world.nodes, key=lambda n: n.id):
        print(f"{n.id:<20} {n.name:<40} {n.xy[0]:>4} {n.xy[1]:>4}")
    return 0


def cmd_producers(args):
    world = _world(args)
    _require_commodity(world, args.commodity)
    rows = world.producers(args.commodity)
    total = sum(n.production[args.commodity] for n in rows)
    print(f"Producers of {args.commodity} (Mt/yr), largest first:")
    for n in rows:
        v = n.production[args.commodity]
        print(f"  {_mt(v):>10}  {v / total:>6.1%}  {n.name}")
    print(f"  {'-' * 10}")
    print(f"  {_mt(total):>10}  total")
    return 0


def cmd_consumers(args):
    world = _world(args)
    _require_commodity(world, args.commodity)
    rows = world.consumers(args.commodity)
    total = sum(n.consumption[args.commodity] for n in rows)
    print(f"Consumers of {args.commodity} (Mt/yr), largest first:")
    for n in rows:
        v = n.consumption[args.commodity]
        print(f"  {_mt(v):>10}  {v / total:>6.1%}  {n.name}")
    print(f"  {'-' * 10}")
    print(f"  {_mt(total):>10}  total")
    return 0


def cmd_node(args):
    """One region's balance sheet: what it makes, what it needs, where it
    can ship."""
    world = _world(args)
    try:
        n = world.node(args.node)
    except KeyError:
        print(f"no node {args.node!r}. Try: python -m engine nodes",
              file=sys.stderr)
        return 2
    print(f"{n.name}  ({n.id})")
    print(f"  map position: {n.xy}")
    print()
    print(f"  {'commodity':<12} {'produces':>12} {'consumes':>12} "
          f"{'net':>12}")
    for c in world.commodities:
        p = n.production.get(c, 0.0)
        x = n.consumption.get(c, 0.0)
        print(f"  {c:<12} {_mt(p):>12} {_mt(x):>12} {_mt(p - x):>12}")
    print()
    lanes = [e for e in world.edges if n.id in (e.frm, e.to)]
    print(f"  {len(lanes)} lane(s):")
    for e in sorted(lanes, key=lambda e: e.distance_km):
        other = e.to if e.frm == n.id else e.frm
        cps = ", ".join(e.chokepoints) or "—"
        cap = f"{_mt(e.capacity)} Mt/yr" if e.capacity else "uncapped"
        print(f"    {other:<20} {e.distance_km:>7,.0f} km  cost "
              f"{_costs(world, e):<34}"
              f"  {e.mode:<9} {cap:<16} via {cps}")
    return 0


def _costs(world, e):
    """A lane's freight for each cargo it carries, tolls not included."""
    from .solver import lane_cost
    short = {"crude_oil": "oil", "lng": "gas", "grain": "grain"}
    return ", ".join(f"{short.get(c, c)} {lane_cost(world, e, c):.2f}"
                     for c in e.commodities)


def cmd_routes(args):
    """Every route from A to B up to --max-hops, cheapest first, with the
    chokepoints each one depends on. This is the question the whole project
    exists to answer: what happens to these when one closes?"""
    world = _world(args)
    for nid in (args.frm, args.to):
        try:
            world.node(nid)
        except KeyError:
            print(f"no node {nid!r}. Try: python -m engine nodes",
                  file=sys.stderr)
            return 2

    commodity = args.commodity
    if commodity:
        _require_commodity(world, commodity)
    usable = world.edges_for(commodity) if commodity else world.edges

    adj = {}
    for e in usable:
        adj.setdefault(e.frm, []).append((e.to, e))
        adj.setdefault(e.to, []).append((e.frm, e))     # lanes are undirected

    routes = []
    # M105: a route's cost is the cargo's own freight plus its canal tolls.
    # With no --commodity, the dearest cargo the lane carries, and the
    # header says so.
    from .solver import lane_cost, lane_toll

    def _price(e):
        cs = [commodity] if commodity else e.commodities
        return max(lane_cost(world, e, c) + lane_toll(world, e, c)
                   for c in cs)

    def walk(at, path_nodes, path_edges, cost):
        if len(path_edges) > args.max_hops:
            return
        if at == args.to and path_edges:
            routes.append((cost, list(path_nodes), list(path_edges)))
            return
        for nxt, e in adj.get(at, ()):
            if nxt in path_nodes:
                continue
            path_nodes.append(nxt)
            path_edges.append(e)
            walk(nxt, path_nodes, path_edges, cost + _price(e))
            path_nodes.pop()
            path_edges.pop()

    walk(args.frm, [args.frm], [], 0.0)
    routes.sort(key=lambda r: r[0])

    what = (f" carrying {commodity}" if commodity
            else " (each lane at its dearest cargo; use --commodity)")
    print(f"Routes {args.frm} -> {args.to}{what}, "
          f"up to {args.max_hops} hop(s), cheapest first:")
    if not routes:
        print("  none.")
        return 0
    for cost, nodes_path, edges_path in routes[:args.limit]:
        cps = []
        for e in edges_path:
            for c in e.chokepoints:
                if c not in cps:
                    cps.append(c)
        km = sum(e.distance_km for e in edges_path)
        caps = [e.capacity for e in edges_path if e.capacity is not None]
        limit = f"  capped at {_mt(min(caps))} Mt/yr" if caps else ""
        print()
        print(f"  cost {cost:>6.2f}   {km:>7,.0f} km   "
              f"{' -> '.join(nodes_path)}")
        print(f"    chokepoints: {', '.join(cps) if cps else 'NONE — this '
              'route depends on no chokepoint'}{limit}")
    if len(routes) > args.limit:
        print()
        print(f"  ... and {len(routes) - args.limit} more "
              f"(raise --limit to see them)")
    return 0


def cmd_chokepoint(args):
    world = _world(args)
    try:
        cp = world.chokepoint(args.chokepoint)
    except KeyError:
        ids = ", ".join(c.id for c in world.chokepoints)
        print(f"no chokepoint {args.chokepoint!r}. Known: {ids}",
              file=sys.stderr)
        return 2
    raw = next(c for c in world.raw["chokepoints"] if c["id"] == cp.id)
    print(f"{cp.name}  ({cp.id})")
    print(f"  capacity: {_mt(cp.capacity)} Mt/yr")
    print(f"    basis: {raw['capacity'].get('note', '(none recorded)')}")
    print(f"    provenance: {raw['capacity'].get('src')}")
    obs = raw.get("observed_oil_transit")
    if obs:
        print(f"  observed oil transit: {_mt(obs['value'])} Mt/yr "
              f"({obs.get('note', '')}, src {obs.get('src')})")
    lanes = world.edges_through(cp.id)
    print()
    print(f"  {len(lanes)} lane(s) squeeze through it:")
    for e in sorted(lanes, key=lambda e: e.distance_km):
        others = ", ".join(c for c in e.chokepoints if c != cp.id) or "—"
        print(f"    {e.frm:<16} -> {e.to:<16} cost {_costs(world, e):<34}  "
              f"also via: {others}")
    return 0


def cmd_sources(args):
    world = _world(args)
    srcs = world.raw.get("sources", {})
    print(f"{len(srcs)} source(s) consulted when this dataset was built:")
    for sid, s in srcs.items():
        print()
        print(f"  [{sid}] {s['title']}")
        print(f"    {s['url']}")
        print(f"    published {s['published']} | retrieved {s['retrieved']}")
        print(f"    used for: {s['used_for']}")
    print()
    census = _provenance_census(world.raw)
    print("  quantities by provenance tier:")
    for src, n in sorted(census.items(), key=lambda kv: -kv[1]):
        tier = ("SOURCED" if src.split(":")[0] in srcs else src.upper())
        print(f"    {n:>5}  {src:<32} {tier}")
    return 0


# ---------------------------------------------------------------- helpers
def _require_commodity(world, commodity):
    if commodity not in world.commodities:
        raise SystemExit(
            f"unknown commodity {commodity!r}; this world has "
            f"{', '.join(world.commodities)}"
        )


def _provenance_census(raw):
    tiers = {}

    def walk(obj):
        if isinstance(obj, dict):
            if "src" in obj and "value" in obj:
                tiers[obj["src"]] = tiers.get(obj["src"], 0) + 1
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(raw)
    return tiers


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python -m engine",
        description="Inspect the Chokepoint world dataset.")
    p.add_argument("--world", default=str(DEFAULT_WORLD),
                   help="path to world.json")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="load the dataset and report its health"
                   ).set_defaults(func=cmd_check)
    sub.add_parser("nodes", help="list every node"
                   ).set_defaults(func=cmd_nodes)
    sub.add_parser("sources", help="list the sources the data came from"
                   ).set_defaults(func=cmd_sources)

    sp = sub.add_parser("producers", help="who produces a commodity")
    sp.add_argument("commodity")
    sp.set_defaults(func=cmd_producers)

    sc = sub.add_parser("consumers", help="who consumes a commodity")
    sc.add_argument("commodity")
    sc.set_defaults(func=cmd_consumers)

    sn = sub.add_parser("node", help="one region's balance sheet and lanes")
    sn.add_argument("node")
    sn.set_defaults(func=cmd_node)

    sr = sub.add_parser("routes", help="routes between two nodes")
    sr.add_argument("frm")
    sr.add_argument("to")
    sr.add_argument("--commodity", default=None,
                    help="only lanes that carry this commodity")
    sr.add_argument("--max-hops", type=int, default=2)
    sr.add_argument("--limit", type=int, default=8)
    sr.set_defaults(func=cmd_routes)

    scp = sub.add_parser("chokepoint", help="a chokepoint and what uses it")
    scp.add_argument("chokepoint")
    scp.set_defaults(func=cmd_chokepoint)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except WorldIntegrityError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
