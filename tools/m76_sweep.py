"""m76_sweep.py — every published headline that rests on the LNG
`switchable` stop-price, re-measured across its sourced BAND.

Run:
    python tools/m76_sweep.py --band data/m76_staging/switchable_band.json
    python tools/m76_sweep.py --band ... --skip-extraction   (no M40 re-runs)
    python tools/m76_sweep.py --band ... --show

WHY THIS EXISTS (Phase 17, decision 5). The switchable LNG tranche's
value — 303.01/t, ~$6/MMBtu x 50.50 — is M16's fallback (iii), never
retrieved, the top of the M71 census, and the number that prices the
Phase 4 overshoot, M19's peel, M62's induced shortage, M40's arithmetic
and so M74's curve. M76 hunted a gas-to-coal switching range and landed
a BAND (the staging file this tool reads); a band is only honest if the
headlines are read across it, so this is M71's instrument pointed at the
switchable leaf: floor / carried / ceiling columns, the generators
imported from the tools that published each headline, the carried
column cross-checked against the committed scorecards.

THE HEADLINES AND THEIR GENERATORS:
  * the 2026 contested strait (collapsed world, M19's instrument):
    LNG / crude / grain through Hormuz, unmet, cores fed —
    tools/m70_tranche_sensitivity.conclusions_2026
  * M19's PEEL: the contest severity (no throttle, collapsed world) at
    which the switchable slices stop buying — bisected, since the
    ladder's step sits AT the value by construction
  * the three census worlds' bills and unmet (full world)
  * M40's implied fear, RE-EXTRACTED at the band's ends (two detached
    extractions of ~15 min each; the arithmetic predicts it moves
    inversely with the value) — tools/m40_fear.extract_implied_p
  * M74's two quoted rows — the risk weight at p = 0.10 and the event
    mass at l = 0.5 — tools/m74_risk's bisections
  * M62's pooling premium and its induced price —
    tools/m62_ownership.premium_foresight
  * the census top group's leverage — the four switchable values
    themselves, perturbed x0.8 / x1.2 around each column's value

The band is READ FROM THE STAGING FILE (and, after M77, from the leaf);
nothing about it lives in a constant here. Readings per headline:
ROBUST (spread under 1% of the carried value) or BRACKETED.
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
import m70_tranche_sensitivity as m70        # noqa: E402
import m74_risk as m74                       # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
OUT_FILE = ROOT / "snapshots" / "switchable_sweep.json"
SNAP = ROOT / "snapshots"
LABEL = "switchable"
ROBUST_SHARE = 0.01
GONE = 1e-6


def band_from(path):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    b = doc["band"] if "band" in doc else doc
    return {"floor": float(b["floor"]), "ceiling": float(b["ceiling"]),
            "floor_src": b.get("floor_src"), "ceiling_src": b.get("ceiling_src"),
            "note": b.get("note")}


def carried_value(world):
    vals = {round(t["value"], 6) for n in world.nodes
            for t in (n.tranches or {}).get("lng", []) if t["label"] == LABEL}
    if len(vals) != 1:
        raise SystemExit(f"the switchable values differ across nodes: {vals}")
    return vals.pop()


def at_value(world, value):
    w2 = copy.copy(world)
    w2.nodes = [copy.copy(n) for n in world.nodes]
    for n in w2.nodes:
        if not n.tranches:
            continue
        n.tranches = {c: [dict(t) for t in ts] for c, ts in n.tranches.items()}
        for t in n.tranches.get("lng", []):
            if t["label"] == LABEL:
                t["value"] = value
    return w2


def raw_at_value(raw, value):
    raw2 = copy.deepcopy(raw)
    for n in raw2["nodes"]:
        for t in (n.get("tranches") or {}).get("lng", []):
            if t["label"] == LABEL:
                t["value"]["value"] = value if isinstance(t["value"], dict) else value
                if not isinstance(t["value"], dict):
                    t["value"] = value
    return raw2


# ---------------------------------------------------------------- headlines
def h_contested(world_c, scn_c):
    c = m70.conclusions_2026(world_c, scn_c)
    return {"2026 contested: LNG through Hormuz (Mt)": c["lng_through_hormuz"],
            "2026 contested: unmet (Mt)": c["unmet_total"],
            "2026 contested: captive cores fed": float(c["all_captive_cores_fed"])}


def peel_severity(world_c, lo=0.5, hi=8.0, steps=24):
    """The contest severity at which LNG stops crossing Hormuz with NO
    throttle — M19's peel, bisected on the collapsed world."""
    def thru(sev):
        shocked = shock.apply(world_c, {"name": f"peel {sev}", "modifications": [
            {"op": "contest_chokepoint", "chokepoint": "hormuz", "severity": sev}]})
        sol = solve(shocked)
        ids = {e.id for e in shocked.edges_through("hormuz")}
        return sum(f["volume"] for f in sol.flows
                   if f["edge"] in ids and f["commodity"] == "lng")
    if thru(hi) > GONE:
        return None
    if thru(lo) <= GONE:
        return lo
    for _ in range(steps):
        mid = (lo + hi) / 2
        if thru(mid) > GONE:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def h_worlds(world, scns):
    out = {"baseline bill": solve(world).total_cost}
    for label, scn in scns.items():
        sol = solve(shock.apply(world, scn))
        out[f"{label} bill"] = sol.total_cost
        out[f"{label} unmet (Mt)"] = sum(s["volume"] for s in sol.shortages)
    return out


def h_premium(world, scn_timed):
    p = m62.premium_foresight(world, scn_timed)
    return {"M62 pooling premium": p.get("premium"),
            "M62 induced shortage price (/t)": p.get("induced", {}).get("price_per_tonne")}


def h_m74_rows(world, scn_timed):
    ends, scns = m74.three_durations(world, scn_timed)
    lo, hi = m74.bisect(lambda l: m74.seam3(world, scns, 0.10, l), 0.0, 1.0, m74.TARGET)
    l_at = None if lo is None else (lo + hi) / 2
    # the same bracket M74 bisected (0.001 .. p*), so the carried column
    # reproduces the committed row to its own resolution rather than a
    # different grid's
    p_star = json.loads((SNAP / "fear_scorecard.json").read_text(encoding="utf-8"))["implied_p_midpoint"]
    plo, phi = m74.bisect(lambda p: m74.seam3(world, scns, p, 0.5), 0.001, p_star, m74.TARGET)
    p_at = None if plo is None else (plo + phi) / 2
    return {"M74 risk weight at p = 0.10": l_at, "M74 event mass at l = 0.5": p_at}


def h_fear(world, scn_timed):
    curve, lo, hi = m40.extract_implied_p(world, scn_timed, m40.TARGET, m40.GRID, steps=10)
    return {"M40 implied fear": None if lo is None else (lo + hi) / 2}


def h_census_top(raw_value, scns):
    leaves = {m56.describe(raw_value, path): (path, val)
              for path, val, _ in m56.recollection_leaves(raw_value)}
    names = [n for n in leaves if n.endswith(f"tranches.lng.{LABEL}.value")]
    if not names:
        return {"M64 census top group leverage": None,
                "_note": "the switchable values are no longer recollection leaves"}
    base = m56.measure(raw_value, scns)
    worst = 0.0
    for f in m56.FACTORS:
        raw2 = copy.deepcopy(raw_value)
        for n in names:
            path, val = leaves[n]
            m56.set_at(raw2, path, val * f)
        cmp_ = m56.compare(base, m56.measure(raw2, scns))
        if "rejected" not in cmp_:
            worst = max(worst, cmp_["moved"])
    return {"M64 census top group leverage": worst}


def committed():
    def rd(name):
        p = SNAP / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    cen, own, fear, risk, sens = (rd("leverage_census.json"),
                                  rd("national_ownership_scorecard.json"),
                                  rd("fear_scorecard.json"), rd("risk_scorecard.json"),
                                  rd("tranche_sensitivity.json"))
    w = cen.get("worlds", {})
    groups = cen.get("groups", [])
    q = risk.get("d_curve", {}).get("quoted", {})
    ref = sens.get("reference_conclusions", {})
    return {
        "baseline bill": ("snapshots/leverage_census.json", w.get("baseline", {}).get("bill")),
        "hormuz_2026 bill": ("snapshots/leverage_census.json", w.get("hormuz_2026", {}).get("bill")),
        "hormuz_2026 unmet (Mt)": ("snapshots/leverage_census.json", w.get("hormuz_2026", {}).get("unmet")),
        "hormuz_closed bill": ("snapshots/leverage_census.json", w.get("hormuz_closed", {}).get("bill")),
        "hormuz_closed unmet (Mt)": ("snapshots/leverage_census.json", w.get("hormuz_closed", {}).get("unmet")),
        "2026 contested: LNG through Hormuz (Mt)": ("snapshots/tranche_sensitivity.json", ref.get("lng_through_hormuz")),
        "2026 contested: unmet (Mt)": ("snapshots/tranche_sensitivity.json", ref.get("unmet_total")),
        "M62 pooling premium": ("snapshots/national_ownership_scorecard.json",
                                own.get("rows", {}).get("premium_foresight", {}).get("premium")),
        "M62 induced shortage price (/t)": ("snapshots/national_ownership_scorecard.json",
                                            own.get("rows", {}).get("premium_foresight", {})
                                            .get("induced", {}).get("price_per_tonne")),
        "M40 implied fear": ("snapshots/fear_scorecard.json", fear.get("implied_p_midpoint")),
        "M74 risk weight at p = 0.10": ("snapshots/risk_scorecard.json",
                                        (q.get("l_at_p_0.10") or {}).get("implied_l")),
        "M74 event mass at l = 0.5": ("snapshots/risk_scorecard.json",
                                      (q.get("p_at_l_0.5") or {}).get("implied_p")),
        "M64 census top group leverage": ("snapshots/leverage_census.json",
                                          groups[0]["leverage"] if groups else None),
    }


def sweep(band, skip_extraction=False, show=False):
    t0 = time.perf_counter()
    world = load(str(WORLD_FILE))
    raw = json.loads(WORLD_FILE.read_text(encoding="utf-8"))
    carried = carried_value(world)
    columns = {"floor": band["floor"], "carried": carried, "ceiling": band["ceiling"]}
    scns = {label: shock.load_scenario(p) for label, p in m56.SHOCKS.items()}
    scn_c = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_contested.json")
    scn_timed = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_timed.json")
    targets = committed()
    values = {}
    for col, v in columns.items():
        w = at_value(world, v)
        wc = w.collapsed()
        row = {}
        row.update(h_contested(wc, scn_c))
        row["M19 peel severity"] = peel_severity(wc)
        row.update(h_worlds(w, scns))
        row.update(h_premium(w, scn_timed))
        row.update(h_m74_rows(w, scn_timed))
        if not skip_extraction:
            if col == "carried":
                row["M40 implied fear"] = targets["M40 implied fear"][1]
                row["_fear_note"] = "carried column read from the committed scorecard (unchanged world)"
            else:
                row.update(h_fear(w, scn_timed))
        row.update(h_census_top(raw_at_value(raw, v), scns))
        values[col] = row
        if show:
            print(f"  {col:8s} ({v:7.2f}/t): " + ", ".join(
                f"{k[:26]}={row[k]:.4f}" for k in ("2026 contested: unmet (Mt)", "M19 peel severity",
                                                  "M62 pooling premium") if row.get(k) is not None))
    headlines = []
    for name in values["carried"]:
        if name.startswith("_"):
            continue
        vals = {c: values[c].get(name) for c in columns}
        bv = [vals["floor"], vals["carried"], vals["ceiling"]]
        if any(v is None for v in bv):
            headlines.append({"headline": name, "values": vals, "reading": "not measured"})
            continue
        spread = max(bv) - min(bv)
        robust = spread <= ROBUST_SHARE * max(1.0, abs(vals["carried"]))
        gen, target = targets.get(name, (None, None))
        check = {"generator_record": gen, "committed": target,
                 "gap": None if target is None else abs(vals["carried"] - target),
                 "agrees": None if target is None else
                 abs(vals["carried"] - target) <= 1e-4 * max(1.0, abs(target))}
        headlines.append({
            "headline": name, "values": vals, "spread_across_band": spread,
            "robust": robust, "carried_cross_check": check,
            "monotone_in_value": (vals["floor"] <= vals["carried"] <= vals["ceiling"]
                                  or vals["floor"] >= vals["carried"] >= vals["ceiling"]),
            "reading": (f"ROBUST across the band: {vals['floor']:,.4f} at the floor, "
                        f"{vals['ceiling']:,.4f} at the ceiling, {vals['carried']:,.4f} carried"
                        if robust else
                        f"BRACKETED by the band: {vals['floor']:,.4f} at the floor and "
                        f"{vals['ceiling']:,.4f} at the ceiling, against {vals['carried']:,.4f} "
                        "carried — the honest width of this figure, not a falsification"),
        })
    return {
        "what": ("M76: every published headline that rests on the LNG `switchable` "
                 "stop-price, re-measured at the sourced band's floor, the carried "
                 "value and the ceiling. The band is read from the staging file "
                 "(after M77, the leaf); the carried column is cross-checked against "
                 "the committed scorecard that measured each headline."),
        "built_with": {"tool": "tools/m76_sweep.py", "world": "data/world.json",
                       "generators": ["tools/m70_tranche_sensitivity.py", "tools/m40_fear.py",
                                      "tools/m74_risk.py", "tools/m62_ownership.py",
                                      "tools/m56_leverage.py"],
                       "extraction_skipped": skip_extraction,
                       "seconds": round(time.perf_counter() - t0, 1)},
        "band": {**band, "carried": carried},
        "columns": columns, "robust_share": ROBUST_SHARE, "headlines": headlines,
        "honesty_clause": (
            "Neither end of the band is an observation of a buyer stopping; the "
            "range is the gas-to-coal switching range at the sourced coal price "
            "between the plant efficiencies the IEA's own convention uses. A "
            "headline bracketed by it is bracketed, not falsified, and nothing "
            "was tuned to land inside it."),
    }


def show(data):
    cols = list(data["columns"])
    print(f"\n{'headline':44s} " + " ".join(f"{c:>12s}" for c in cols) + "   reading")
    for h in data["headlines"]:
        v = h["values"]
        print(f"{h['headline'][:44]:44s} "
              + " ".join(f"{v[c]:12,.4f}" if isinstance(v.get(c), (int, float))
                         else f"{'-':>12s}" for c in cols)
              + f"   {'ROBUST' if h.get('robust') else 'BRACKETED' if h.get('robust') is False else '-'}"
              + ("" if h.get("carried_cross_check", {}).get("agrees") is not False
                 else "  [carried DISAGREES]"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--band", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    ap.add_argument("--skip-extraction", action="store_true")
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args(argv)
    data = sweep(band_from(args.band), args.skip_extraction, show=args.show)
    args.out.write_text(json.dumps(data, indent=1, default=float), encoding="utf-8")
    print(f"wrote {args.out} ({len(data['headlines'])} headlines, "
          f"{data['built_with']['seconds']} s)")
    if args.show:
        show(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
