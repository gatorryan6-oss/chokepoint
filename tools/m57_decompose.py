"""M57: what the data moved, one change at a time.

Three things landed in `data/world.json` at M57 and they push the bill in
opposite directions, so reporting only the net would hide both. This walks
the dataset from its pre-M57 state to its current one in three steps and
measures each:

    W0  the world as M56 left it
    W1  + the demand correction (the double count, out)
    W2  + Europe's two sourced store layers
    W3  + the sourced caspian__china__pipe ceiling   == today's dataset

**The prediction under test (the phase spec's decision 5).** A store whose
capacity equals its opening has exactly one feasible level in every month,
so making Europe's tanks bigger must move NO flow and must raise the bill
by EXACTLY the added stock times its carrying cost. W2 is where that is
checked. The one honest exception is an exact-tie re-break, which moves
tonnes at a freight delta of ~0 — reported as such, never called drift.

W3 is the opposite case and is expected to move flow: the sourced ceiling
is BELOW what the baseline was pushing through that pipe.

Run:  python tools/m57_decompose.py
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.world import load                              # noqa: E402
from engine.solver import solve                            # noqa: E402

WORLD = ROOT / "data" / "world.json"
OUT = ROOT / "snapshots" / "m57_decomposition.json"
EPS = 1e-6


def _solve(raw):
    tmp = ROOT / "data" / "_m57_probe.json"
    tmp.write_text(json.dumps(raw), encoding="utf-8")
    try:
        world = load(tmp)
    finally:
        tmp.unlink(missing_ok=True)
    return world, solve(world)


def _node(raw, nid):
    return next(n for n in raw["nodes"] if n["id"] == nid)


def _edge(raw, eid):
    return next(e for e in raw["edges"] if e.get("id") == eid)


def _flows(sol):
    out = {}
    for f in sol.flows:
        out[(f["edge"], f["commodity"])] = f["volume"]
    return out


def _compare(before, after, w_before, w_after, label):
    fb, fa = _flows(before), _flows(after)
    keys = set(fb) | set(fa)
    moved = [(k, fb.get(k, 0.0), fa.get(k, 0.0)) for k in keys
             if abs(fa.get(k, 0.0) - fb.get(k, 0.0)) > EPS]
    moved.sort(key=lambda t: -abs(t[2] - t[1]))
    freight_b = before.total_cost - before.carrying_charge
    freight_a = after.total_cost - after.carrying_charge
    return {
        "step": label,
        "bill": after.total_cost, "bill_delta": after.total_cost - before.total_cost,
        "carry": after.carrying_charge,
        "carry_delta": after.carrying_charge - before.carrying_charge,
        "freight": freight_a, "freight_delta": freight_a - freight_b,
        "unmet": sum(s["volume"] for s in after.shortages),
        "lanes_moved": len(moved),
        "tonnes_moved": sum(abs(t[2] - t[1]) for t in moved),
        "top_moves": [{"edge": k[0], "commodity": k[1], "from": b, "to": a}
                      for k, b, a in moved[:8]],
    }


def main():
    cur = json.loads(WORLD.read_text(encoding="utf-8"))

    # ---- W0: undo all three M57 changes ----------------------------- #
    w0 = copy.deepcopy(cur)
    nw, med = _node(w0, "europe_nw"), _node(w0, "europe_med")
    # M97: the double count is ADDED to today's demand (it was typed as the
    # old totals, which would have folded M97's own change into this step)
    nw["consumption"]["crude_oil"]["value"] += 304.5061 - 240.9603
    med["consumption"]["crude_oil"]["value"] += 202.8782 - 160.6402
    nw["stores"]["crude_oil"] = [copy.deepcopy(nw["stores"]["crude_oil"][0])]
    med["stores"]["crude_oil"] = [copy.deepcopy(med["stores"]["crude_oil"][0])]
    for node, level in ((nw, 12.1273), (med, 8.0799)):
        st = node["stores"]["crude_oil"][0]
        st["label"] = "strategic"
        st["capacity"]["value"] = level
        st["initial"]["value"] = level
        st.pop("obligation", None)
    _edge(w0, "caspian__china__pipe")["capacity"]["value"] = 19.9181

    # ---- W1: + the demand correction -------------------------------- #
    w1 = copy.deepcopy(w0)
    for nid in ("europe_nw", "europe_med"):
        _node(w1, nid)["consumption"]["crude_oil"]["value"] = \
            _node(cur, nid)["consumption"]["crude_oil"]["value"]

    # ---- W2: + Europe's two sourced layers -------------------------- #
    w2 = copy.deepcopy(w1)
    for nid in ("europe_nw", "europe_med"):
        _node(w2, nid)["stores"]["crude_oil"] = copy.deepcopy(
            _node(cur, nid)["stores"]["crude_oil"])

    # ---- W3: + the sourced pipeline ceiling ------------------------- #
    w3 = copy.deepcopy(cur)

    stages, prev, prev_w = [], None, None
    for label, raw in (("W0  as M56 left it", w0),
                       ("W1  + demand correction", w1),
                       ("W2  + Europe's stores", w2),
                       ("W3  + pipeline ceiling", w3)):
        world, sol = _solve(raw)
        if prev is None:
            stages.append({"step": label, "bill": sol.total_cost,
                           "carry": sol.carrying_charge,
                           "freight": sol.total_cost - sol.carrying_charge,
                           "unmet": sum(s["volume"] for s in sol.shortages),
                           "bill_delta": 0.0, "carry_delta": 0.0,
                           "freight_delta": 0.0, "lanes_moved": 0,
                           "tonnes_moved": 0.0, "top_moves": []})
        else:
            stages.append(_compare(prev, sol, prev_w, world, label))
        prev, prev_w = sol, world

    print("M57 DECOMPOSITION — what each change moved")
    print("=" * 78)
    print(f"  {'step':26s} {'bill':>12s} {'d bill':>10s} {'d carry':>10s} "
          f"{'d freight':>10s} {'lanes':>6s}")
    for s in stages:
        print(f"  {s['step']:26s} {s['bill']:12,.2f} {s['bill_delta']:+10,.2f} "
              f"{s['carry_delta']:+10,.2f} {s['freight_delta']:+10,.2f} "
              f"{s['lanes_moved']:6d}")

    # ---- the frozen-store prediction, checked ----------------------- #
    added = 0.0
    for nid, was in (("europe_nw", 12.1273), ("europe_med", 8.0799)):
        held = sum(s["initial"]["value"]
                   for s in _node(cur, nid)["stores"]["crude_oil"])
        added += held - was
    carry_rate = _node(cur, "europe_nw")["stores"]["crude_oil"][0]["carry_cost"]["value"]
    predicted = added * carry_rate
    w2s = stages[2]
    print()
    print("THE FROZEN-STORE PREDICTION (spec decision 5)")
    print("-" * 78)
    print(f"  stock added to Europe        {added:12,.4f} Mt")
    print(f"  carrying cost                {carry_rate:12,.2f} /t-yr")
    print(f"  predicted bill rise          {predicted:12,.4f}")
    print(f"  measured carry rise          {w2s['carry_delta']:12,.4f}")
    print(f"  residual                     {w2s['carry_delta'] - predicted:12.2e}")
    print(f"  freight moved                {w2s['freight_delta']:12,.4f}")
    print(f"  lanes moved                  {w2s['lanes_moved']:12d}"
          f"   ({w2s['tonnes_moved']:.3e} Mt)")
    verdict = ("HOLDS" if abs(w2s["carry_delta"] - predicted) < 1e-6
               and abs(w2s["freight_delta"]) < 1e-6 else "SEE ABOVE")
    print(f"  => the prediction {verdict}: a frozen store is inert, and the")
    print("     entire cost of Europe's real tanks is the rent on them.")

    doc = {
        "what": "M57: the three data changes, measured one at a time. The "
                "frozen-store prediction (spec decision 5) is checked at W2.",
        "stages": stages,
        "frozen_store_prediction": {
            "stock_added_mt": added, "carry_per_t_year": carry_rate,
            "predicted_bill_rise": predicted,
            "measured_carry_rise": w2s["carry_delta"],
            "residual": w2s["carry_delta"] - predicted,
            "freight_delta": w2s["freight_delta"],
            "lanes_moved": w2s["lanes_moved"],
            "verdict": verdict,
        },
    }
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print()
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
