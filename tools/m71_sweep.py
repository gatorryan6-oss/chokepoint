"""m71_sweep.py — every published headline that rests on the crude
stop-price, re-measured across its sourced BAND.

Run:
    python tools/m71_sweep.py            sweep and write the record
    python tools/m71_sweep.py --show     ... and print the table

WHY THIS EXISTS (Phase 15, decision 7). The crude `inelastic core`
stop-price was the census's top leaf fifteen times over — one recalled
1,000/t copied to 31 nodes — and M69 found it has NEVER been observed:
the sourced record is a FLOOR (2011–2013, the first $100+ years, demand
still rising) and a CEILING by precedent (the 1980 burden, the most the
world has ever spent on oil as a share of income). M70 wrote the band
ON the leaf (`band` on a tranche value: loader-carried, solver-ignored)
and the human chose the carried value inside it. A band is only honest
if the headlines are read across it, so this re-measures each one at
the band's floor, the carried value and the ceiling — plus the retired
1,000 recollection as a dated reference — and says, per headline,
whether it is ROBUST across the band or BRACKETED by it. Nothing is
re-tuned to land inside a band.

THE BAND IS READ FROM THE DATASET, never from a constant here: the
sweep and its guard (`test_the_stop_price_sweep_still_brackets_the_
scorecards`) read the same record the world carries.

THE CARRIED COLUMN IS CROSS-CHECKED against the committed scorecard
that measured each headline, to the digit, so the sweep cannot quietly
describe a world that is gone (M64's lesson, applied before it is
needed). The headline generators are IMPORTED from their own tools —
`m67_duration.headline_of`, `m62_ownership.premium_foresight`,
`m40_fear.seam_at` / `extract_implied_p`, `m56_leverage.measure` —
so a figure is measured by the instrument that published it.

WHAT THE SWEEP EXPECTS, written before it was run (M69's preview at
the two ends): the baseline and every world with no crude shortage are
IDENTICAL at every value (the core never binds — M64's depth rule), so
M67's regrets, M62's premium and M40's implied fear should be robust by
construction; `hormuz_closed` is the one world deep enough to cut into
the core, and its bill should move with the value by arithmetic while
its unmet does not move at all (the number prices a fixed shortfall).

This is a CONSUMER of the engine, never a part of it.
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                     # noqa: E402
from engine.solver import solve              # noqa: E402
from engine.world import load                # noqa: E402
import m40_fear as m40                       # noqa: E402
import m56_leverage as m56                   # noqa: E402
import m62_ownership as m62                  # noqa: E402
import m67_duration as m67                   # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
OUT_FILE = ROOT / "snapshots" / "stop_price_sweep.json"
SNAP = ROOT / "snapshots"
CORE = "inelastic core"
RECOLLECTION = 1000.0        # the value carried M19.5–M69, kept as a dated column
# A headline whose spread across the band is below this share of its
# carried value is ROBUST; otherwise it is BRACKETED. One percent: well
# above tie-break drift (~1e-10 relative) and below any move a reader
# would quote.
ROBUST_SHARE = 0.01


def band_of(world):
    """The band every crude core carries — one band, checked identical on
    all of them, read from the leaf (never a tool constant)."""
    bands, values = [], []
    for n in world.nodes:
        for t in (n.tranches or {}).get("crude_oil", []):
            if t["label"] == CORE:
                bands.append(t.get("band"))
                values.append(t["value"])
    if not bands or any(b is None for b in bands):
        raise SystemExit("no banded crude core on the dataset — nothing to sweep")
    first = json.dumps(bands[0], sort_keys=True)
    if any(json.dumps(b, sort_keys=True) != first for b in bands):
        raise SystemExit("the crude cores carry DIFFERENT bands — one decision, "
                         "copied 31 times, must stay one band")
    if len(set(round(v, 6) for v in values)) != 1:
        raise SystemExit("the crude cores carry different values")
    return bands[0], values[0], len(values)


def at_value(world, value):
    """A copy of the world with every crude core set to `value`. Tranche
    dicts are copied, never edited in place."""
    w2 = copy.copy(world)
    w2.nodes = [copy.copy(n) for n in world.nodes]
    for n in w2.nodes:
        if not n.tranches:
            continue
        n.tranches = {c: [dict(t) for t in ts] for c, ts in n.tranches.items()}
        for t in n.tranches.get("crude_oil", []):
            if t["label"] == CORE:
                t["value"] = value
    return w2


def raw_at_value(raw, value):
    raw2 = copy.deepcopy(raw)
    for n in raw2["nodes"]:
        for t in (n.get("tranches") or {}).get("crude_oil", []):
            if t["label"] == CORE:
                t["value"] = value
    return raw2


def unmet(sol):
    return sum(s["volume"] for s in sol.shortages)


# ---------------------------------------------------------------- headlines
def h_worlds(world, scns):
    """Bills and unmet in the baseline and the two census shocks."""
    out = {"baseline bill": solve(world).total_cost}
    for label, scn in scns.items():
        sol = solve(shock.apply(world, scn))
        out[f"{label} bill"] = sol.total_cost
        out[f"{label} unmet_mt"] = unmet(sol)
    return out


def h_duration(world, scn_timed):
    h = m67.headline_of(world, scn_timed)
    return {"M67 one_month_short regret": h["one_month_short"],
            "M67 one_month_long regret": h["one_month_long"],
            "M67 asymmetry": h["asymmetry"]}


def h_premium(world, scn_timed):
    p = m62.premium_foresight(world, scn_timed)
    return {"M62 pooling premium": p.get("premium")}


def h_fear_seam(world, scn_timed, p_star):
    lng, jp, allc, ev = m40.seam_at(world, scn_timed, p_star)
    return {"M40 world LNG seam at the implied p": lng,
            "M40 event-branch unmet at the implied p": ev}


def h_census_top(raw_value, scns, group_names):
    """The census's top group (the four LNG switchable values) measured
    by the census's own instrument on a raw dataset whose cores sit at
    one value: the LARGEST bill move across the three worlds at ×0.8 /
    ×1.2, the number the ranking uses."""
    leaves = {m56.describe(raw_value, path): (path, val)
              for path, val, _ in m56.recollection_leaves(raw_value)}
    if any(n not in leaves for n in group_names) or not group_names:
        return {"M64 census top group leverage": None}
    base = m56.measure(raw_value, scns)
    worst = 0.0
    for f in m56.FACTORS:
        raw2 = copy.deepcopy(raw_value)
        for n in group_names:
            path, val = leaves[n]
            m56.set_at(raw2, path, val * f)
        cmp_ = m56.compare(base, m56.measure(raw2, scns))
        if "rejected" not in cmp_:
            worst = max(worst, cmp_["moved"])
    return {"M64 census top group leverage": worst}


# ---------------------------------------------------------------- the sweep
def committed():
    """The carried column's cross-check targets, read from the artifacts
    that measured them."""
    def rd(name):
        p = SNAP / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    cen, dur, own, fear, cur = (rd("leverage_census.json"),
                                rd("duration_scorecard.json"),
                                rd("national_ownership_scorecard.json"),
                                rd("fear_scorecard.json"), rd("current.json"))
    w = cen.get("worlds", {})
    hd = dur.get("hormuz_2026", {}).get("headline", {})
    groups = cen.get("groups", [])
    return {
        "baseline bill": ("snapshots/current.json", cur.get("total_cost")),
        "hormuz_2026 bill": ("snapshots/leverage_census.json",
                             w.get("hormuz_2026", {}).get("bill")),
        "hormuz_2026 unmet_mt": ("snapshots/leverage_census.json",
                                 w.get("hormuz_2026", {}).get("unmet")),
        "hormuz_closed bill": ("snapshots/leverage_census.json",
                               w.get("hormuz_closed", {}).get("bill")),
        "hormuz_closed unmet_mt": ("snapshots/leverage_census.json",
                                   w.get("hormuz_closed", {}).get("unmet")),
        "M67 one_month_short regret": ("snapshots/duration_scorecard.json",
                                       hd.get("one_month_short")),
        "M67 one_month_long regret": ("snapshots/duration_scorecard.json",
                                      hd.get("one_month_long")),
        "M67 asymmetry": ("snapshots/duration_scorecard.json",
                          hd.get("asymmetry")),
        "M62 pooling premium": ("snapshots/national_ownership_scorecard.json",
                                own.get("rows", {}).get("premium_foresight", {})
                                .get("premium")),
        "M40 world LNG seam at the implied p": (
            "snapshots/fear_scorecard.json",
            fear.get("rescore_at_implied_p", {}).get("world_seam_mt")),
        "M40 event-branch unmet at the implied p": (
            "snapshots/fear_scorecard.json",
            fear.get("insurance_table", {}).get("unmet_hedged_event_mt")),
        "M64 census top group leverage": (
            "snapshots/leverage_census.json",
            groups[0]["leverage"] if groups else None),
    }, (fear.get("implied_p_midpoint"),
        groups[0]["names"] if groups else [])


def sweep(show=False):
    t0 = time.perf_counter()
    world = load(str(WORLD_FILE))
    raw = json.loads(WORLD_FILE.read_text(encoding="utf-8"))
    band, carried, n_cores = band_of(world)
    columns = {"floor": band["floor"], "recollection": RECOLLECTION,
               "carried": carried, "ceiling": band["ceiling"]}
    scns = {label: shock.load_scenario(p) for label, p in m56.SHOCKS.items()}
    scn_timed = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_timed.json")
    targets, (p_star, group_names) = committed()

    values = {}
    for col, v in columns.items():
        w = at_value(world, v)
        row = {}
        row.update(h_worlds(w, scns))
        row.update(h_duration(w, scn_timed))
        row.update(h_premium(w, scn_timed))
        if p_star is not None:
            row.update(h_fear_seam(w, scn_timed, p_star))
        row.update(h_census_top(raw_at_value(raw, v), scns, group_names))
        values[col] = row
        if show:
            print(f"  {col:12s} ({v:8.1f}/t): " + ", ".join(
                f"{k.split(' ', 1)[-1][:22]}={row[k]:.4f}"
                for k in ("baseline bill", "hormuz_closed bill",
                          "hormuz_closed unmet_mt")))

    headlines = []
    for name in values["carried"]:
        vals = {c: values[c][name] for c in columns}
        band_vals = [vals["floor"], vals["carried"], vals["ceiling"]]
        if any(v is None for v in band_vals):
            headlines.append({"headline": name, "values": vals,
                              "reading": "not measured"})
            continue
        spread = max(band_vals) - min(band_vals)
        scale = max(1.0, abs(vals["carried"]))
        robust = spread <= ROBUST_SHARE * scale
        gen, target = targets.get(name, (None, None))
        check = {"generator_record": gen, "committed": target,
                 "gap": (None if target is None
                         else abs(vals["carried"] - target)),
                 # M86.5: a committed figure stored ROUNDED (the fear
                 # scorecard keeps its seam to three decimals) can sit up
                 # to half its last digit from the full-precision solve,
                 # so the tolerance is never tighter than that half digit.
                 "agrees": (None if target is None else
                            abs(vals["carried"] - target)
                            <= max(1e-4 * max(1.0, abs(target)),
                                   _half_last_digit(target)))}
        reading = (
            f"ROBUST across the band: {vals['floor']:,.4f} at the floor, "
            f"{vals['ceiling']:,.4f} at the ceiling, against "
            f"{vals['carried']:,.4f} carried (spread {spread:.2e})"
            if robust else
            f"BRACKETED by the band: {vals['floor']:,.4f} at the floor and "
            f"{vals['ceiling']:,.4f} at the ceiling, against "
            f"{vals['carried']:,.4f} carried — the band is the honest "
            "width of this figure, not a falsification of it")
        headlines.append({
            "headline": name, "values": vals, "spread_across_band": spread,
            "robust": robust, "carried_cross_check": check,
            "reading": reading,
            "monotone_in_value": (vals["floor"] <= vals["carried"] <= vals["ceiling"]
                                  or vals["floor"] >= vals["carried"] >= vals["ceiling"]),
        })

    return {
        "what": ("M71: every published headline that rests on the crude "
                 "`inelastic core` stop-price, re-measured at the band's "
                 "floor, the carried value and the ceiling (plus the retired "
                 "1,000 recollection as a dated column). The band is read "
                 "from the dataset leaf; the carried column is cross-checked "
                 "against the committed scorecard that measured it."),
        "built_with": {"tool": "tools/m71_sweep.py",
                       "world": "data/world.json",
                       "generators": ["tools/m67_duration.py",
                                      "tools/m62_ownership.py",
                                      "tools/m40_fear.py",
                                      "tools/m56_leverage.py"],
                       "seconds": round(time.perf_counter() - t0, 1)},
        "band": {"floor": band["floor"], "floor_src": band.get("floor_src"),
                 "ceiling": band["ceiling"],
                 "ceiling_src": band.get("ceiling_src"),
                 "carried": carried, "cores_banded": n_cores,
                 "recollection_column": RECOLLECTION},
        "columns": columns,
        "implied_p_used": p_star,
        "robust_share": ROBUST_SHARE,
        "headlines": headlines,
        "honesty_clause": (
            "Neither end of the band is an observation of the core "
            "stopping; a headline bracketed by it is bracketed, not "
            "falsified, and nothing here was tuned to land inside it. "
            "The implied fear is swept through its seam at the carried "
            "implied p: an identical seam and event unmet at every value "
            "means the extraction would land on the same p by "
            "construction (the core never binds in that event)."),
    }


def show(data):
    cols = list(data["columns"])
    print(f"\n{'headline':44s} " + " ".join(f"{c:>13s}" for c in cols)
          + "   reading")
    for h in data["headlines"]:
        v = h["values"]
        print(f"{h['headline']:44s} "
              + " ".join(f"{v[c]:13,.4f}" if isinstance(v[c], (int, float))
                         else f"{'-':>13s}" for c in cols)
              + f"   {'ROBUST' if h.get('robust') else 'BRACKETED'}"
              + ("" if h.get("carried_cross_check", {}).get("agrees") is not False
                 else "  [carried column DISAGREES with the scorecard]"))



def _half_last_digit(x):
    """Half a unit in the last decimal place x was written with, or 0.0
    for a figure carried at full precision (more than six decimals)."""
    text = repr(float(x))
    if "e" in text or "." not in text:
        return 0.0
    places = len(text.split(".")[1])
    return 0.5 * 10 ** -places if places <= 6 else 0.0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args(argv)
    data = sweep(show=args.show)
    args.out.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"wrote {args.out} ({len(data['headlines'])} headlines, "
          f"{data['built_with']['seconds']} s)")
    if args.show:
        show(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
