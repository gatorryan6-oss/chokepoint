"""m73_reduction.py — the reduction proof for the `risk` parameter.

Run:  python tools/m73_reduction.py

Two claims, each measured rather than trusted:

  1. THE PLAIN HEDGE IS UNTOUCHED. `solve_hedged` with no risk weight
     reproduces the pre-M73 hedge bit for bit — total cost, every
     period flow, every price and every stock level hashed and compared
     against `snapshots/pre_m73_hedge.json`, which was written by the
     SHIPPED engine on the real 2026 question before the refactor.
  2. THE TWO-BRANCH THEOREM, BY SNAPSHOT. The risk-averse hedge at
     (p*, l = 0.25, a = 0.9) reaches the SAME objective and the SAME
     world LNG seam as the plain hedge at p' = p* + 0.25 (1 - p*), to
     the digit. (Flows and stock levels are NOT compared: M72 measured
     that the CVaR columns change the column set the tie-break
     canonicalises, so an equally cheap plan may put the same stock in
     a different tied tank — japan's, as it happens.)

Exit 0 only if both hold.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from engine import shock                                     # noqa: E402
from engine.world import load                                # noqa: E402
import m40_fear as m40                                       # noqa: E402

BEFORE = ROOT / "snapshots" / "pre_m73_hedge.json"


def hashes(sol):
    flows = sorted((r["edge"], r["commodity"], r["direction"], r["month"],
                    round(r["volume"], 9)) for r in sol.period_flows)
    prices = [(r["node"], r["commodity"], round(r["price"], 9)) for r in sol.prices]
    stock = sorted((r["node"], r["commodity"], r["store"], r["month"],
                    round(r["closing"], 9)) for r in sol.stock_levels)
    h = lambda obj: hashlib.sha256(json.dumps(obj).encode()).hexdigest()
    return h(flows), h(prices), h(stock)


def main():
    before = json.loads(BEFORE.read_text(encoding="utf-8"))
    world = load(str(ROOT / "data" / "world.json"))
    scn = shock.load_scenario(ROOT / "scenarios" / "hormuz_2026_timed.json")
    ok = True
    print("M73 reduction — the plain hedge against its pre-M73 record")
    for tag in ("p_star", "p_prime_025"):
        rec = before[tag]
        sol = m40.hedge(world, scn, rec["p"])
        fh, ph, sh = hashes(sol)
        same = (sol.total_cost == rec["total_cost"] and fh == rec["flows_hash"]
                and ph == rec["price_hash"] and sh == rec["stock_hash"])
        ok &= same
        print(f"  {tag:12s} p={rec['p']:.5f}  cost {sol.total_cost:.6f} vs "
              f"{rec['total_cost']:.6f}  flows {'=' if fh == rec['flows_hash'] else 'DIFF'} "
              f"prices {'=' if ph == rec['price_hash'] else 'DIFF'} "
              f"stock {'=' if sh == rec['stock_hash'] else 'DIFF'}  "
              f"{'IDENTICAL' if same else 'MOVED'}")
        assert sol.risk is None and sol.expected_cost == sol.total_cost
    print("\nM73 reduction — the two-branch theorem by snapshot")
    p = before["p_star"]["p"]
    lam = 0.25
    pp = p + lam * (1 - p)
    ra = shock.solve_hedged(world, [
        {"probability": 1 - p, "scenario": None},
        {"probability": p, "scenario": scn}], 3,
        risk={"measure": "cvar", "alpha": 0.9, "weight": lam})
    plain = before["p_prime_025"]
    gap = abs(ra.total_cost - plain["total_cost"]) / abs(plain["total_cost"])
    seam_gap = abs(m40.world_seam(ra)[0] - plain["seam"][0])
    held = gap < 1e-9 and seam_gap < 1e-6
    ok &= held
    print(f"  CVaR at (p*={p:.5f}, l={lam}, a=0.9): objective {ra.total_cost:.6f} "
          f"vs plain hedge at p'={pp:.5f}: {plain['total_cost']:.6f} "
          f"(relative gap {gap:.2e}); world LNG seam {m40.world_seam(ra)[0]:.6f} "
          f"vs {plain['seam'][0]:.6f} (gap {seam_gap:.2e})  "
          f"{'HELD' if held else 'BROKEN'}")
    print(f"  effective weights {[round(b['effective_weight'], 6) for b in ra.branches]} "
          f"(p' predicted {pp:.6f}); expected {ra.expected_cost:.4f} cvar {ra.cvar:.4f} "
          f"eta {ra.eta:.4f}")
    print("\n" + ("ALL HELD" if ok else "SOMETHING MOVED — read the rows"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
