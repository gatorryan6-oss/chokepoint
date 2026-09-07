"""M56(c): the reconciliation table — three measures meeting on one number.

The Europe re-curation cannot proceed until one question is answered:
when Eurostat says the EU holds 107.7 Mt of emergency oil stocks, how
many tonnes is that in a model whose only oil commodity is CRUDE, whose
demand was scaled to a crude basis of 0.7587, and whose Europe is OECD
Europe rather than the EU-27?

Three measures meet here and the project has hit this trap six times, so
this instrument refuses to pick for anyone. It computes every candidate
mapping, scores each against the ONE thing known independently — the
real EU is compliant with its own law — and prints the table the human
chooses from at the M56 stop.

**The compliance rule (spec decision 2).** Eurostat publishes each
member state's OWN calculated minimum, on the same measure as the stock
beside it. The EU holds 107.7 against a required 93.5, so it complies
with room to spare. A mapping that carries those facts into the model
and makes Europe read as NON-compliant has broken the measure somewhere:
that is a wrong mapping, never a finding about Europe.

Run:  python tools/m56_reconcile.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.world import load                             # noqa: E402

STAGING = ROOT / "data" / "m56_staging" / "europe.json"
OUT = ROOT / "data" / "m56_staging" / "reconciliation.json"

# The Directive's own factor for turning product stocks into crude oil
# equivalent — Annex III(a), quoted verbatim in the staging file.
ANNEX_III_FACTOR = 1.065

# The model's two EU-facing nodes and the demand split M24 derived.
EU_NODES = ("europe_nw", "europe_med")
# The three OECD Europe members the model carries as their own nodes —
# the double count, confirmed at M56(b).
DOUBLE_COUNTED = ("united_kingdom", "turkey", "norway")


def _mt(kt):
    return (kt or 0.0) / 1000.0


def main():
    staged = json.loads(STAGING.read_text(encoding="utf-8"))
    world = load(ROOT / "data" / "world.json")
    stocks = staged["eurostat_stocks"]
    tot = stocks["eu27_totals"]
    basis = world.raw.get("crude_demand_basis", 0.7587)
    if isinstance(basis, dict):          # the dataset carries it as a
        basis = basis["value"]           # {value, src, note} quantity

    held_all = tot["emergency_all_oil_mt"]
    held_crude = tot["emergency_crude_mt"]
    held_total = tot["total_stock_mt"]
    eu_minimum = tot["own_calculated_minimum_mt"]
    products = held_all - held_crude

    print("M56(c) RECONCILIATION — Europe's stocks, three measures")
    print("=" * 72)
    print(f"  Eurostat, {stocks['month']}, {tot['countries']} member states:")
    print(f"    emergency stock, all oil          {held_all:8.1f} Mt")
    print(f"      of which crude                  {held_crude:8.1f} Mt "
          f"({tot['crude_share_of_emergency']:.1%})")
    print(f"      of which products               {products:8.1f} Mt")
    print(f"    total stock (emergency+commercial){held_total:8.1f} Mt")
    print(f"    the EU's OWN calculated minimum   {eu_minimum:8.1f} Mt")
    print(f"    => the real EU is COMPLIANT, cover ratio "
          f"{held_all / eu_minimum:.2f}x")

    # ---- the obligation, three ways -------------------------------- #
    print()
    print("THE OBLIGATION — what the model computes, before and after the "
          "double count")
    print("-" * 72)
    nw = world.node("europe_nw")
    med = world.node("europe_med")
    cons_now = sum(n.consumption.get("crude_oil", 0.0) for n in (nw, med))
    prod = sum(n.production.get("crude_oil", 0.0) for n in (nw, med))
    three = sum(world.node(n).consumption.get("crude_oil", 0.0)
                for n in DOUBLE_COUNTED)
    cons_fixed = cons_now - three

    rows = []
    for label, cons in (("as the dataset stands (double counted)", cons_now),
                        ("with the three nodes removed (M57's fix)",
                         cons_fixed)):
        ni = max(0.0, cons - prod)
        ob_ni = ni * 90 / 365
        ob_cons = cons * 61 / 365
        rows.append((label, cons, ni, ob_ni, ob_cons, max(ob_ni, ob_cons)))
        print(f"  {label}")
        print(f"    consumption {cons:8.1f}  production {prod:6.1f}  "
              f"net imports {ni:8.1f}")
        print(f"    90d of net imports {ob_ni:7.2f} | 61d of consumption "
              f"{ob_cons:7.2f} | greater = {max(ob_ni, ob_cons):7.2f} Mt")
    fixed_ob = rows[1][5]
    print()
    print(f"  The EU's own published minimum is {eu_minimum:.1f} Mt. The "
          f"model's corrected")
    print(f"  figure is {fixed_ob:.1f} Mt — {abs(fixed_ob / eu_minimum - 1):.1%} "
          f"apart, from wholly independent data.")
    print(f"  Uncorrected it is {rows[0][5]:.1f} Mt, "
          f"{rows[0][5] / eu_minimum:.2f}x the real obligation: the double "
          f"count, visible")
    print("  in the law's own arithmetic.")

    # ---- the candidate mappings ------------------------------------ #
    print()
    print("THE MAPPINGS — how many model tonnes is Europe's stock?")
    print("-" * 72)
    mappings = [
        ("i", "all-oil tonnage, 1:1", held_all,
         "the Directive's subject as Eurostat reports it, taken at face "
         "value into the model's single oil commodity"),
        ("ii", "crude component only", held_crude,
         "only the barrels that ARE crude; the strictest reading of the "
         "model's commodity"),
        ("iii", "crude oil equivalent (Annex III)",
         held_crude + products * ANNEX_III_FACTOR,
         f"crude + products x {ANNEX_III_FACTOR}, the Directive's OWN unit, "
         "quoted verbatim in the staging"),
        ("iv", "all-oil scaled by the demand basis", held_all * basis,
         f"x{basis} — stock treated the way M1 treated demand"),
    ]
    print(f"  {'':3s} {'mapping':36s} {'Mt':>8s} {'vs oblig':>9s}  verdict")
    results = []
    for key, name, value, why in mappings:
        ratio = value / fixed_ob
        ok = value >= fixed_ob
        verdict = "COMPLIANT" if ok else "NON-COMPLIANT"
        print(f"  {key:3s} {name:36s} {value:8.1f} {ratio:8.2f}x  {verdict}")
        results.append({"key": key, "name": name, "mt": value,
                        "ratio_to_obligation": ratio, "compliant": ok,
                        "rationale": why})

    print()
    print("  READING: mappings (ii) and (iv) make a compliant Europe read as")
    print("  non-compliant, so by decision 2 they are WRONG MAPPINGS, not")
    print("  findings. (i) and (iii) both reproduce compliance; (iii) is the")
    print("  Directive's own unit and is the recommendation.")

    # ---- the node split -------------------------------------------- #
    print()
    print("THE SPLIT — the same demand-share allocation M24 used")
    print("-" * 72)
    share_nw = nw.consumption["crude_oil"] / cons_now
    print(f"  europe_nw {share_nw:.1%} / europe_med {1 - share_nw:.1%} "
          f"(by the nodes' own crude demand, unchanged by the fix)")
    split = {}
    for key, name, value, _why in mappings:
        split[key] = {"europe_nw": value * share_nw,
                      "europe_med": value * (1 - share_nw)}
    rec = split["iii"]
    print(f"  under the recommended (iii): europe_nw {rec['europe_nw']:.1f} Mt, "
          f"europe_med {rec['europe_med']:.1f} Mt")
    cur_nw = sum(s.capacity for s in nw.stores.get("crude_oil", []))
    cur_med = sum(s.capacity for s in med.stores.get("crude_oil", []))
    print(f"  today they hold {cur_nw:.1f} and {cur_med:.1f} — the "
          f"re-curation multiplies Europe's crude")
    print(f"  stock by {(rec['europe_nw'] + rec['europe_med']) / (cur_nw + cur_med):.1f}x, "
          f"which is the M24 strategic-layer-only gap, closed.")

    print()
    print("THE SECOND LAYER — commercial stock beside the emergency layer")
    print("-" * 72)
    commercial = held_total - held_all
    print(f"  Eurostat total {held_total:.1f} - emergency {held_all:.1f} = "
          f"{commercial:.1f} Mt commercial")
    print(f"  On mapping (iii)'s treatment this is a SECOND store per node "
          f"(spec decision 3),")
    print(f"  carrying no obligation. europe_nw "
          f"{commercial * share_nw:.1f} / europe_med "
          f"{commercial * (1 - share_nw):.1f} Mt.")

    doc = {
        "what": "M56(c): the reconciliation table. The human's ONE choice "
                "at the M56 stop is which mapping M57 carries.",
        "generated": staged["generated"],
        "eurostat": {"month": stocks["month"], "held_all_oil_mt": held_all,
                     "held_crude_mt": held_crude, "products_mt": products,
                     "total_stock_mt": held_total,
                     "commercial_mt": commercial,
                     "eu_own_minimum_mt": eu_minimum,
                     "eu_cover_ratio": held_all / eu_minimum},
        "obligation": {
            "double_counted_mt": rows[0][5],
            "corrected_mt": fixed_ob,
            "eu_published_minimum_mt": eu_minimum,
            "corrected_vs_published": fixed_ob / eu_minimum,
            "note": "the corrected figure and the EU's own published "
                    "minimum agree from independent data, which is the "
                    "double count confirmed a third time — in the law's "
                    "arithmetic, after EIA's two documents.",
        },
        "annex_iii_factor": ANNEX_III_FACTOR,
        "mappings": results,
        "recommended": "iii",
        "split": {"europe_nw_share": share_nw, "by_mapping": split},
        "commercial_layer": {"total_mt": commercial,
                             "europe_nw": commercial * share_nw,
                             "europe_med": commercial * (1 - share_nw)},
        "current_model": {"europe_nw_mt": cur_nw, "europe_med_mt": cur_med},
    }
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print()
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
