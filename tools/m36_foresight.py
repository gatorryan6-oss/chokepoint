"""M36: the foresight backtest — what knowing was worth.

Three sections, one stored scorecard (snapshots/foresight_scorecard.json):

(a) THE 2026 STRAIT, told when. The frozen hormuz_2026_timed scenario
    (window months 3-6), solved with the announcement swept from month 1
    (full warning — perfect foresight, the M26 record) to month 3 (the
    moment the strait closes). The value-of-foresight curve, its
    decomposition against M26's two channels (the PRE-BUILD channel must
    die as warning shrinks — it needs lead months; the RELEASE channel
    should survive — the authorisation arrives with the news), and the
    separation of what M32's window sweep conflated: M32 moved the
    season and the lead together; this holds the window fixed at months
    3-6 and moves only the knowledge.

(b) THE 2022 RELEASE, under its sourced announcement calendar. The
    embargo scenario's physical ops start in month 3, and reality's
    announcement was March 1, 2022 (`doe_spr_history` — input-side
    facts): announced = 3 IS the sourced information structure, making
    the surprise run the more historically honest one. The M25 timing
    question is re-asked with the expectation STATED IN ADVANCE: the
    early-dump stands, because it was carry-driven and surprise does not
    change the carry. If it moves anyway, that is a finding.

(c) SENSITIVITY on the headline number (the 2026 value of foresight at
    onset): SPR carry +/-20%, window length +/-1 month. Conclusions that
    flip are recorded queryably; a conclusion that dies inside its own
    numbers' uncertainty is labelled, never quoted bare.

LIKE-WITH-LIKE, new axis: a surprise figure may only be compared against
its SAME-WINDOW foresight twin — never across windows, never against the
permanent shock. Instrumentation, never scenario vocabulary.

Run:  python tools/m36_foresight.py
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import shock                                  # noqa: E402
from engine.solver import solve                           # noqa: E402
from engine.world import load                             # noqa: E402

OUT = ROOT / "snapshots" / "foresight_scorecard.json"


def unmet(sol, commodity=None):
    return sum(s["volume"] for s in sol.shortages
               if commodity is None or s["commodity"] == commodity)


def spr_path(sol):
    return {r["month"]: round(r["draw"], 4) for r in sol.stock_levels
            if r["store"] == "spr" and r["draw"] > 1e-6}


def prebuild(sol, base, upto):
    """Stock accumulated ABOVE the believed baseline path before month
    `upto` — the M26 headroom channel, measured on the stitched path."""
    lvl = lambda s, m: sum(r["closing"] for r in s.stock_levels
                           if r["month"] == m)
    return max(0.0, lvl(sol, upto) - lvl(base, upto))


def sweep_2026(world, scn, base):
    noauth = dict(scn, modifications=[
        m for m in scn["modifications"] if m["op"] != "authorize_drawdown"])
    authorised = sum(m["volume"] for m in scn["modifications"]
                     if m["op"] == "authorize_drawdown")
    rows = {}
    for a in (1, 2, 3):
        with_auth = shock.solve_surprise(world, scn, a)
        without = shock.solve_surprise(world, noauth, a)
        rows[f"announced_{a}"] = {
            "cost": round(with_auth.total_cost, 4),
            "unmet_mt": round(unmet(with_auth), 4),
            "unmet_by_commodity": {
                c: round(unmet(with_auth, c), 4)
                for c in ("crude_oil", "lng", "grain")},
            "unmet_no_release_mt": round(unmet(without), 4),
            "release_erases_mt": round(unmet(without) - unmet(with_auth), 4),
            "prebuild_before_window_mt": round(
                prebuild(with_auth, base, 2), 4),
            "spr_draw_by_month": spr_path(with_auth),
            "months_short": sorted({s["month"]
                                    for s in with_auth.period_shortages}),
        }
    onset, fore = rows["announced_3"], rows["announced_1"]
    headline = {
        "value_of_foresight_unmet_mt": round(
            onset["unmet_mt"] - fore["unmet_mt"], 4),
        "value_of_foresight_cost": round(onset["cost"] - fore["cost"], 4),
        "authorised_mt": authorised,
        # GENERALISED AT M57. M36 measured this in a world whose gap was
        # always larger than the authorisation, so the release could
        # always spend itself in full and the residual was
        # erases - authorised. M56's double-count fix closes most of the
        # gap, and a release cannot erase demand that is already served:
        # at full foresight there is only 0.24 Mt left for a 23.47 Mt
        # authorisation to erase. The identity's content is that a
        # released tonne is neither wasted nor double-counted, which is
        # what min() states, and it reduces to M36's form exactly
        # whenever the gap is the binding side.
        "release_identity_residual_by_a": {
            k: round(r["release_erases_mt"]
                     - min(authorised, r["unmet_no_release_mt"]), 6)
            for k, r in rows.items()},
        "release_identity_note": (
            "residual = erased - min(authorised, gap without the release). "
            "M57 generalised the denominator; see DATA_NOTES M57."),
        "m32_separation": {
            "note": ("M32's window sweep moved season and lead together "
                     "(82.7 Mt at window 1-4 vs 37.9 at 9-12, shock "
                     "alone). Holding THIS window (3-6) fixed and moving "
                     "only knowledge: foreseen shock-alone vs "
                     "surprise-at-onset shock-alone — the pure knowledge "
                     "term, season removed."),
            "foreseen_no_release_mt": rows["announced_1"][
                "unmet_no_release_mt"],
            "surprise_no_release_mt": rows["announced_3"][
                "unmet_no_release_mt"],
        },
    }
    return {"window": [3, 6], "sweep": rows, "headline": headline}


def backtest_2022(world):
    scn = json.loads((ROOT / "scenarios" / "spr_2022.json").read_text())
    fore = shock.solve_surprise(world, scn, 1)
    # reality's information structure: everything announced March 1
    # (doe_spr_history), the month the physical ops begin
    surp = shock.solve_surprise(world, scn, 3)
    authorised = sum(m["volume"] for m in scn["modifications"]
                     if m["op"] == "authorize_drawdown")
    out = {}
    for label, sol in (("foresight", fore), ("announced_3_sourced", surp)):
        path = spr_path(sol)
        drawn = sum(path.values())
        out[label] = {
            "cost": round(sol.total_cost, 4),
            "unmet_mt": round(unmet(sol), 4),
            "spr_drawn_mt": round(drawn, 4),
            "share_of_authorisation": round(drawn / authorised, 4),
            "spr_draw_by_month": path,
            "peak_draw_month": (max(path, key=path.get) if path else None),
        }
    out["value_of_foresight_cost"] = round(
        out["announced_3_sourced"]["cost"] - out["foresight"]["cost"], 4)
    out["expectation_stated_in_advance"] = (
        "the early-dump stands under surprise — it was carry-driven "
        "(M25: no monthly price step covers 1.83/t-month) and surprise "
        "does not change the carry. Peak month and share are recorded "
        "either way; a move is a finding.")
    return out


def sensitivity(world, scn, headline_unmet):
    cases = {}

    def value_of_foresight(w, s):
        a1 = shock.solve_surprise(w, s, 1)
        a3 = shock.solve_surprise(w, s, 3)
        return unmet(a3) - unmet(a1)

    for label, factor in (("spr_carry_+20%", 1.2), ("spr_carry_-20%", 0.8)):
        w = copy.deepcopy(world)
        for st in w.node("united_states").stores_of("crude_oil"):
            if st.label == "spr":
                st.carry_cost *= factor
        cases[label] = {"value_of_foresight_unmet_mt":
                        round(value_of_foresight(w, scn), 4)}

    for label, end in (("window_-1_month", 5), ("window_+1_month", 7)):
        mods = []
        for m in scn["modifications"]:
            m2 = dict(m)
            if m2.get("periods") == [3, 6]:
                m2["periods"] = [3, end]
            mods.append(m2)
        cases[label] = {"value_of_foresight_unmet_mt":
                        round(value_of_foresight(world, dict(scn,
                              modifications=mods)), 4)}

    flips = [k for k, v in cases.items()
             if (v["value_of_foresight_unmet_mt"] > 0) !=
                (headline_unmet > 0)]
    return {"base_value_of_foresight_unmet_mt": headline_unmet,
            "cases": cases, "sign_flips": flips}


def main():
    world = load(ROOT / "data" / "world.json")
    base = solve(world)
    scn = json.loads(
        (ROOT / "scenarios" / "hormuz_2026_timed.json").read_text())

    s2026 = sweep_2026(world, scn, base)
    s2022 = backtest_2022(world)
    sens = sensitivity(world, scn,
                       s2026["headline"]["value_of_foresight_unmet_mt"])

    out = {
        "what": "M36 — the foresight backtest: the same shocks under "
                "less knowledge",
        "built_with": "tools/m36_foresight.py",
        "like_with_like": "a surprise figure may only be compared "
                          "against its SAME-WINDOW foresight twin",
        "hormuz_2026": s2026,
        "spr_2022": s2022,
        "sensitivity": sens,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"wrote {OUT}")
    h = s2026["headline"]
    for k, r in s2026["sweep"].items():
        print(f"{k}: unmet {r['unmet_mt']:7.3f}  (no release "
              f"{r['unmet_no_release_mt']:7.3f})  prebuild "
              f"{r['prebuild_before_window_mt']:6.2f}  months short "
              f"{r['months_short']}")
    print(f"value of foresight: {h['value_of_foresight_unmet_mt']} Mt "
          f"unmet / {h['value_of_foresight_cost']} cost")
    print(f"2022: foresight {s2022['foresight']['spr_drawn_mt']} Mt drawn "
          f"(peak m{s2022['foresight']['peak_draw_month']}), sourced "
          f"surprise {s2022['announced_3_sourced']['spr_drawn_mt']} "
          f"(peak m{s2022['announced_3_sourced']['peak_draw_month']})")
    print(f"sensitivity sign flips: {sens['sign_flips']}")


if __name__ == "__main__":
    main()
