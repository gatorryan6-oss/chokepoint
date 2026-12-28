"""spr_2022.py — does the reserve answer the spike, and does it answer it WHEN?

Run:
    python tools/spr_2022.py            score, write the records
    python tools/spr_2022.py --show     score, write, and print the tables
    python tools/spr_2022.py --out PATH write somewhere else

WHY THIS EXISTS (Phase 5, M25)
`scenarios/spr_2022.json` hands the LP a sourced authorisation to draw the
US Strategic Petroleum Reserve during a 2022-shaped disruption. Three
questions are on trial, and none of them is "what is the total cost":

  1. does the LP CHOOSE to draw, given only permission?
  2. does it draw DURING the disruption rather than uniformly?
  3. does it send the barrels WHERE THE GAP IS?

Scoring means comparing the model's monthly drawdown against EIA's
retrieved monthly SPR series — on SHAPE AND TIMING, never on year-exact
tonnage, because a 2022-shaped shock on the 2025 world with 2025 opening
stocks cannot be expected to produce 2022's tonnage and it would be
dishonest to score it as if it could.

THE INPUT/SCORECARD SPLIT IS ENFORCED BY LAYOUT. Everything in OBSERVED
below is scorecard: it is read only by the scoring functions at the
bottom, it is never consulted by the scenario, and no number in
`data/world.json` or `scenarios/spr_2022.json` was derived from it.

THE HONEST DENOMINATOR IS THE TWIN, not the baseline. "What did the
release do" is the identical scenario with the `authorize_drawdown`
removed — same embargo, same months, same everything — so the difference
is the release and nothing else. This is the same instrument M26 needs
for its zero-storage twin, built here first.

STORE, DON'T JUST DRAW: the records go to JSON so the DATA_NOTES tables
are drawn FROM data rather than being the only copy of it.

This is a CONSUMER of the engine, never a part of it — the same side of
the boundary as mapview.py, snapshot.py and severity_sweep.py.
"""
import argparse
import copy
import dataclasses
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock, solver              # noqa: E402
from engine.world import load                 # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
SCENARIO = ROOT / "scenarios" / "spr_2022.json"
OUT_FILE = ROOT / "snapshots" / "spr_2022_scorecard.json"

EPS = solver.EPS
BBL_PER_T = 7.33          # `jodi_conversion`, the dataset's own constant

# ===================================================================== #
#  SCORECARD SIDE — observed behaviour. Anchors nothing.
# ===================================================================== #
# `eia_spr_monthly` (series MCSSTUS1), thousand barrels, crude only,
# retrieved 2026-08-25. End-of-month stocks, Dec 2021 through Dec 2022.
OBSERVED_STOCKS_KBBL = [
    593682,                                              # Dec 2021
    588317, 578872, 566061, 547866, 523109, 493324,      # Jan-Jun 2022
    468006, 445057, 416393, 398569, 388419, 372030,      # Jul-Dec 2022
]
# The heavy window the M22 memo names off that series: May-Sep.
OBSERVED_HEAVY_WINDOW = (5, 9)


def observed_monthly_draw_mt():
    """Month 1..12 of 2022, Mt drawn out of the SPR, from the stock series.

    A draw is a FALL in end-of-month stock, so this is a first difference —
    the series itself is a level, and differencing it is the only way to
    get a rate out of it.
    """
    k = OBSERVED_STOCKS_KBBL
    return [(k[i] - k[i + 1]) / 1000.0 / BBL_PER_T for i in range(12)]


# ===================================================================== #
#  The runs
# ===================================================================== #
def _scenario_dict():
    return json.loads(SCENARIO.read_text(encoding="utf-8"))


def _without_authorisation(scn):
    """The twin: the same disruption, no permission to draw."""
    out = copy.deepcopy(scn)
    out["modifications"] = [m for m in out["modifications"]
                            if m["op"] != "authorize_drawdown"]
    out["name"] = scn["name"] + " (twin: no authorisation)"
    return out


def _scaled_authorisation(scn, factor):
    out = copy.deepcopy(scn)
    for m in out["modifications"]:
        if m["op"] == "authorize_drawdown":
            m["volume"] = m["volume"] * factor
    return out


def _scaled_carry(world, factor):
    """A world whose every store carries at `factor` x the sourced cost.

    Copied, never mutated — `apply()`'s purity rule applies to tools too.
    """
    w = copy.copy(world)
    w.nodes = [copy.copy(n) for n in world.nodes]
    for n in w.nodes:
        if n.stores:
            n.stores = {
                c: [dataclasses.replace(st, carry_cost=st.carry_cost * factor)
                    for st in v]
                for c, v in n.stores.items()}
    return w


def _spr_carry_cost(world, node="united_states", store="spr"):
    for n in world.nodes:
        if n.id == node and n.stores:
            for st in n.stores.get("crude_oil", []):
                if st.label == store:
                    return st.carry_cost
    return None


def _spr_monthly_draw(sol, node="united_states", store="spr"):
    """Mt taken out of one named store in each month, 1..T."""
    by_month = {}
    for r in sol.stock_levels:
        if r["node"] == node and r["store"] == store:
            by_month[r["month"]] = by_month.get(r["month"], 0.0) + r["draw"]
    return [by_month.get(m, 0.0) for m in range(1, sol.periods + 1)]


def _store_closing(sol, node, store):
    rows = [r for r in sol.stock_levels
            if r["node"] == node and r["store"] == store]
    if not rows:
        return None
    return max(rows, key=lambda r: r["month"])["closing"]


# ===================================================================== #
#  Shape statistics — how a curve is compared to a curve
# ===================================================================== #
def _peak_month(draw):
    """1-indexed month of the largest single-month draw; None if nothing
    was drawn at all."""
    if max(draw, default=0.0) <= EPS:
        return None
    return max(range(len(draw)), key=lambda i: draw[i]) + 1


def _centre_of_mass(draw):
    """The draw-weighted mean month — one number for "when, on average,
    did the barrels come out". Robust to the spikiness an LP produces and
    a real release programme does not."""
    total = sum(draw)
    if total <= EPS:
        return None
    return sum((i + 1) * d for i, d in enumerate(draw)) / total


def _share_within(draw, lo, hi):
    total = sum(draw)
    if total <= EPS:
        return 0.0
    return sum(d for i, d in enumerate(draw) if lo <= i + 1 <= hi) / total


def _pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a) ** 0.5
    db = sum((y - mb) ** 2 for y in b) ** 0.5
    if da <= EPS or db <= EPS:
        return None
    return num / (da * db)


def conclusions(world, scn):
    """Everything the milestone puts on trial, as one queryable record.

    Takes the world so a perturbed world is scored by exactly the same
    code that scored the reference one.
    """
    twin = solver.solve(shock.apply(world, _without_authorisation(scn)))
    auth = solver.solve(shock.apply(world, scn))

    authorised = sum(m["volume"] for m in scn["modifications"]
                     if m["op"] == "authorize_drawdown")
    d = shock.diff(twin, auth)
    draw = _spr_monthly_draw(auth)
    net = d.net_drawdown()

    # Reality's own control: through the 2022 drawdown US COMMERCIAL crude
    # stocks barely moved (a net BUILD of 8.9 Mbbl). A model that answers
    # the spike by draining commercial tanks instead has got it wrong.
    comm_before = _store_closing(twin, "united_states", "commercial")
    comm_after = _store_closing(auth, "united_states", "commercial")
    benefit = twin.total_cost - auth.total_cost

    return {
        "drew": net > EPS,
        "net_drawdown_mt": net,
        "gross_drawn_mt": d.stocks_drawn(),
        "authorised_mt": authorised,
        "share_of_authorisation_taken": (net / authorised
                                         if authorised > EPS else None),
        "monthly_draw_mt": draw,
        "peak_month": _peak_month(draw),
        "centre_of_mass": _centre_of_mass(draw),
        "share_in_disruption_window_3_12": _share_within(draw, 3, 12),
        "share_in_observed_heavy_window_5_9": _share_within(
            draw, *OBSERVED_HEAVY_WINDOW),
        "commercial_store_moved": (comm_before is not None
                                   and comm_after is not None
                                   and abs(comm_after - comm_before) > 1e-6),
        "unmet_total_twin": sum(s["volume"] for s in twin.shortages),
        "unmet_total_authorised": sum(s["volume"] for s in auth.shortages),
        "cost_twin": twin.total_cost,
        "cost_authorised": auth.total_cost,
        "benefit_of_release": benefit,
        "carry_saved": twin.carrying_charge - auth.carrying_charge,
        "carry_share_of_benefit": ((twin.carrying_charge - auth.carrying_charge)
                                   / benefit if abs(benefit) > EPS else None),
    }


# ===================================================================== #
#  The diagnosis — WHY the draw lands where it lands
# ===================================================================== #
def spread_diagnosis(world, scn):
    """M23's forward-spread identity, turned into a diagnostic instrument.

    While a store carries stock strictly INSIDE its bounds the LP needs
    `price(t+1) = price(t) + carry_per_period` (every store in this
    dataset has `loss_rate` 0, so the `/retain` term is 1). Turn that
    around and it says when a reserve will WAIT: holding a tonne one more
    month is worth it only if the month-on-month price rise covers the
    carry. So the TIMING of a release is decided by one comparison — the
    event's price gradient against the carrying cost — and this measures
    both, on the TWIN, where the release has not yet flattened anything.
    """
    twin = solver.solve(shock.apply(world, _without_authorisation(scn)))
    carry = _spr_carry_cost(world)
    per_month = carry / world.periods if carry is not None else None

    path = {p["month"]: p["price"] for p in twin.period_prices
            if p["node"] == "united_states" and p["commodity"] == "crude_oil"
            and p["determinate"]}
    months = sorted(path)
    steps = [{"from": months[i], "to": months[i + 1],
              "rise": path[months[i + 1]] - path[months[i]]}
             for i in range(len(months) - 1)]
    biggest = max(steps, key=lambda s: s["rise"]) if steps else None
    covering = [s for s in steps
                if per_month is not None and s["rise"] >= per_month]
    return {
        "us_crude_price_path_twin": [path[m] for m in months],
        "carry_cost_per_tonne_year": carry,
        "carry_cost_per_tonne_month": per_month,
        "biggest_monthly_price_step": biggest,
        "steps_that_cover_the_carry": covering,
        "verdict": (
            "no month-on-month rise covers the carrying cost, so holding a "
            "tonne one month longer is never worth it and the reserve "
            "empties as early as it is allowed to"
            if not covering else
            "at least one month-on-month rise covers the carrying cost, so "
            "the LP has a reason to wait"),
    }


def carry_bisection(world, scn, lo=0.0, hi=1.0, rounds=22):
    """At what carrying cost does the reserve START timing its draw?

    The instrument M14 used on the war-risk premium, pointed at the carry:
    a tipping point quoted off a grid is really a statement about the
    grid, so bisect it. The test is whether the peak draw month moves off
    the FIRST AUTHORISED month — i.e. whether the LP stops dumping the
    moment it is allowed to and starts holding stock for the deep months.
    """
    def peak_at(factor):
        w = _scaled_carry(world, factor)
        return _peak_month(_spr_monthly_draw(solver.solve(shock.apply(w, scn))))

    first_month = min((m["from"] for m in scn["modifications"]
                       if m["op"] == "authorize_drawdown"), default=1)
    carry = _spr_carry_cost(world)
    # M58.6: MEASURE WHETHER THE ZERO-CARRY ENDPOINT IS DEGENERATE
    # BEFORE READING ANYTHING INTO IT.
    #
    # The bisection asks where the peak draw month moves off the first
    # authorised month, and its lower endpoint is a world with NO
    # carrying cost. But if the price path is also FLAT there, holding a
    # tonne costs nothing and gains nothing — every drawdown schedule is
    # exactly as cheap as every other, and which month the peak lands on
    # is the TIE-BREAK's choice, not economics.
    #
    # Measured 2026-09-07: at zero carry the US crude dual is 5.5500 in
    # all twelve months, every step exactly +0.0000, in the pre-M58.5
    # world and the current one alike. So the zero-carry endpoint has
    # ALWAYS been a tie here. M25 read "at zero carry the peak lands on
    # month 6, the month reality peaked" as the timing mechanism being
    # alive and swamped; that agreement was the tie-break's doing, and
    # M58.6's pipeline reroute re-broke the tie to month 3 — the M18
    # layout-shift warning arriving in a stored finding rather than in a
    # flow list.
    #
    # M25's PRIMARY diagnosis is untouched and lives in
    # spread_diagnosis(): waiting pays only when the month-on-month
    # price rise covers the carry, the carry is 1.8325/t-month, and no
    # month rises that far. That is a statement about the SOURCED world
    # and it still holds.
    def price_path(factor):
        w = _scaled_carry(world, factor)
        sol = solver.solve(shock.apply(w, scn))
        return [r["dual"] for r in sorted(
            (r for r in sol.period_prices
             if r["node"] == "united_states"
             and r["commodity"] == "crude_oil"),
            key=lambda r: r["month"])]

    zero_path = price_path(lo)
    zero_steps = [b - a for a, b in zip(zero_path, zero_path[1:])]
    zero_flat = bool(zero_steps) and max(abs(x) for x in zero_steps) < 1e-9

    p_lo, p_hi = peak_at(lo), peak_at(hi)
    head = {"first_authorised_month": first_month,
            "peak_at_zero_carry": p_lo,
            "peak_at_sourced_carry": p_hi,
            "sourced_carry_per_tonne_year": carry,
            "zero_carry_price_path_flat": zero_flat,
            "zero_carry_worst_price_step": (max((abs(x) for x in zero_steps),
                                                default=0.0)),
            "degenerate_note": (
                "at zero carry the price path is FLAT, so holding costs "
                "nothing and gains nothing: every drawdown schedule is "
                "equally cheap and the peak month is the tie-break's "
                "choice, not a timing signal. A flip at a POSITIVE carry "
                "is not that tie: there the price climbs by the carry each "
                "month and waiting costs money (M97). Quote how the draw "
                "spreads, never the peak at zero carry."
                if zero_flat else
                "the zero-carry price path is not flat, so its peak "
                "month carries information"),
            }
    if (p_lo == first_month) == (p_hi == first_month):
        return dict(head, bracketed=False)
    for _ in range(rounds):
        mid = (lo + hi) / 2.0
        if (peak_at(mid) == first_month) == (p_hi == first_month):
            hi = mid
        else:
            lo = mid
    factor = (lo + hi) / 2.0
    return dict(head, bracketed=True, flip_factor=factor,
                flip_carry_per_tonne_year=carry * factor,
                flip_carry_per_tonne_month=carry * factor / world.periods)


def where_the_barrels_went(world, scn, top=8):
    """The third question on trial. Twin -> authorised, so every number
    here is the release's own doing and nothing else's."""
    twin = solver.solve(shock.apply(world, _without_authorisation(scn)))
    auth = solver.solve(shock.apply(world, scn))
    d = shock.diff(twin, auth)
    prod = sorted(d.production_changes, key=lambda r: r["delta"])[:top]
    flows = sorted(d.flow_changes, key=lambda r: -abs(r["delta"]))[:top]
    # THE IDENTITY WORTH CHECKING: with no shortage anywhere, a released
    # tonne cannot relieve a gap — it can only stand in for a tonne
    # somebody would otherwise have produced. So the production displaced
    # must equal the volume drawn, to the tonne. If it does not, the
    # release is leaking somewhere and the answer is not to be trusted.
    displaced = -sum(r["delta"] for r in d.production_changes
                     if r["delta"] < 0)
    drawn = d.net_drawdown()
    return {
        "production_displaced": [
            {"node": r["node"], "commodity": r["commodity"],
             "before": r["before"], "after": r["after"], "delta": r["delta"]}
            for r in prod],
        "production_displaced_total_mt": displaced,
        "net_drawdown_mt": drawn,
        "displacement_identity_residual_mt": displaced - drawn,
        "biggest_lane_changes": [
            {"edge": r["edge"], "commodity": r["commodity"],
             "before": r["before"], "after": r["after"], "delta": r["delta"],
             "cost_delta": r.get("cost_delta")}
            for r in flows],
        "unmet_relieved_mt": (sum(s["volume"] for s in twin.shortages)
                              - sum(s["volume"] for s in auth.shortages)),
    }


# ===================================================================== #
#  Scoring the shape against the observed curve
# ===================================================================== #
def scorecard(model_draw):
    obs = observed_monthly_draw_mt()
    com_m, com_o = _centre_of_mass(model_draw), _centre_of_mass(obs)
    return {
        "observed_monthly_draw_mt": obs,
        "observed_total_mt": sum(obs),
        "observed_peak_month": _peak_month(obs),
        "observed_centre_of_mass": com_o,
        "observed_share_in_heavy_window_5_9": _share_within(
            obs, *OBSERVED_HEAVY_WINDOW),
        "model_monthly_draw_mt": model_draw,
        "model_total_mt": sum(model_draw),
        "model_peak_month": _peak_month(model_draw),
        "model_centre_of_mass": com_m,
        "model_share_in_heavy_window_5_9": _share_within(
            model_draw, *OBSERVED_HEAVY_WINDOW),
        "centre_of_mass_residual_months": (com_m - com_o
                                           if com_m is not None else None),
        "shape_correlation": _pearson(model_draw, obs),
        "months_drawn_model": sum(1 for d in model_draw if d > EPS),
        "months_drawn_observed": sum(1 for d in obs if d > EPS),
    }


def _flips(ref, case):
    """Which conclusions a perturbation moved. Booleans and month indices
    flip outright; the continuous ones are reported when they move enough
    to change a sentence someone might write."""
    out = {}
    for k in ("drew", "commercial_store_moved", "peak_month"):
        if ref[k] != case[k]:
            out[k] = {"reference": ref[k], "case": case[k]}
    for k, tol in (("share_of_authorisation_taken", 0.01),
                   ("centre_of_mass", 0.5),
                   ("share_in_disruption_window_3_12", 0.01)):
        a, b = ref[k], case[k]
        if a is None or b is None:
            if a != b:
                out[k] = {"reference": a, "case": b}
        elif abs(a - b) > tol:
            out[k] = {"reference": a, "case": b}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--show", action="store_true",
                    help="print the tables as well as writing them")
    ap.add_argument("--out", default=str(OUT_FILE))
    args = ap.parse_args(argv)

    world = load(str(WORLD_FILE))
    if world.periods < 2:
        print("this world has no clock (periods < 2) — M25 needs M24's "
              "dataset", file=sys.stderr)
        return 2
    base = solver.solve(world)
    scn = _scenario_dict()

    ref = conclusions(world, scn)
    data = {
        "what": ("M25 — the 2022 SPR backtest: does the LP draw, draw DURING "
                 "the disruption, and send the barrels where the gap is? "
                 "Scored on shape and timing against EIA's retrieved monthly "
                 "SPR series (scorecard, anchors nothing)."),
        "scenario": SCENARIO.name,
        "world_periods": world.periods,
        "baseline_cost": base.total_cost,
        "baseline_carrying_charge": base.carrying_charge,
        "reference_conclusions": ref,
        "scorecard": scorecard(ref["monthly_draw_mt"]),
        "spread_diagnosis": spread_diagnosis(world, scn),
        "carry_bisection": carry_bisection(world, scn),
        "where_the_barrels_went": where_the_barrels_went(world, scn),
        "sensitivity": [],
    }
    obs = observed_monthly_draw_mt()
    for label, w, s in [
        ("carry cost x0.8", _scaled_carry(world, 0.8), scn),
        ("carry cost x1.2", _scaled_carry(world, 1.2), scn),
        ("authorisation x0.8", world, _scaled_authorisation(scn, 0.8)),
        ("authorisation x1.2", world, _scaled_authorisation(scn, 1.2)),
    ]:
        c = conclusions(w, s)
        data["sensitivity"].append({
            "case": label, "conclusions": c,
            "flips_vs_reference": _flips(ref, c),
            "shape_correlation": _pearson(c["monthly_draw_mt"], obs)})

    out = Path(args.out)
    out.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"wrote {out}")
    if args.show:
        _print(data)
    return 0


def _print(data):
    ref, card = data["reference_conclusions"], data["scorecard"]
    print()
    print("DID IT DRAW?")
    print(f"  authorised           {ref['authorised_mt']:>8.4f} Mt")
    print(f"  net drawdown         {ref['net_drawdown_mt']:>8.4f} Mt "
          f"({ref['share_of_authorisation_taken']:.1%} of the authorisation)")
    print(f"  unmet demand, twin   {ref['unmet_total_twin']:>8.4f} Mt")
    print(f"  benefit of release   {ref['benefit_of_release']:>8.2f}  "
          f"of which carry saved {ref['carry_saved']:.2f} "
          f"({ref['carry_share_of_benefit']:.1%})")
    print()
    print("WHEN? — model against observed, Mt drawn per month")
    print("  month " + "".join(f"{m:>7}" for m in range(1, 13)))
    print("  model " + "".join(f"{d:>7.2f}"
                               for d in card["model_monthly_draw_mt"]))
    print("  obs.  " + "".join(f"{d:>7.2f}"
                               for d in card["observed_monthly_draw_mt"]))
    print(f"  peak month        model {card['model_peak_month']}   "
          f"observed {card['observed_peak_month']}")
    print(f"  centre of mass    model {card['model_centre_of_mass']:.2f}   "
          f"observed {card['observed_centre_of_mass']:.2f}   "
          f"residual {card['centre_of_mass_residual_months']:+.2f} months")
    print(f"  months drawn      model {card['months_drawn_model']}   "
          f"observed {card['months_drawn_observed']}")
    print(f"  shape correlation {card['shape_correlation']:+.3f}")
    print()
    print("WHY — the forward spread against the carry")
    d = data["spread_diagnosis"]
    print(f"  carry            {d['carry_cost_per_tonne_month']:.4f} /t-month")
    b = d["biggest_monthly_price_step"]
    print(f"  biggest step     {b['rise']:.4f} /t  "
          f"(month {b['from']} -> {b['to']})")
    print(f"  {d['verdict']}")
    bi = data["carry_bisection"]
    if bi.get("bracketed"):
        print(f"  the draw starts waiting below a carry of "
              f"{bi['flip_carry_per_tonne_year']:.4f}/t-yr "
              f"({bi['flip_factor']:.3%} of the sourced "
              f"{bi['sourced_carry_per_tonne_year']:.2f}), peak month "
              f"{bi['peak_at_zero_carry']} at zero carry")
    print()
    print("WHERE — twin -> authorised")
    w = data["where_the_barrels_went"]
    print(f"  unmet relieved   {w['unmet_relieved_mt']:.4f} Mt "
          "(there is no gap in this event — see DATA_NOTES M25)")
    for r in w["production_displaced"][:5]:
        print(f"    {r['delta']:>+8.3f} Mt  {r['node']:<18} {r['commodity']}")
    print(f"  production displaced {w['production_displaced_total_mt']:.4f} Mt "
          f"vs {w['net_drawdown_mt']:.4f} Mt drawn — identity residual "
          f"{w['displacement_identity_residual_mt']:+.2e} Mt")
    print()
    print("SENSITIVITY")
    for s in data["sensitivity"]:
        flips = ", ".join(s["flips_vs_reference"]) or "nothing"
        print(f"  {s['case']:<22} peak month "
              f"{s['conclusions']['peak_month']}  "
              f"net {s['conclusions']['net_drawdown_mt']:.3f} Mt  "
              f"flips: {flips}")


if __name__ == "__main__":
    raise SystemExit(main())
