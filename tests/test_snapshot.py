"""Unit tests for tools/snapshot.py — the Phase 2 before/after instrument.

Every data milestone in Phase 2 ends with "document the diff", and this tool
is what produces those diffs. So it needs the same scepticism as the engine:
a tool that reports "no change" is worthless unless it is proven to notice a
change, and a tool that reports change is dangerous unless it is proven to
stay quiet when nothing moved.

The load-bearing pair here:
  * test_unchanged_world_reports_zero_differences  (it stays quiet)
  * test_a_real_perturbation_is_detected           (it notices)

Run: python -m pytest tests/test_snapshot.py -q
"""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import snapshot  # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"
FIXTURE = ROOT / "snapshots" / "phase1_baseline.json"
CURRENT = ROOT / "snapshots" / "current.json"


@pytest.fixture(scope="module")
def base():
    """One snapshot of the real world, reused — each take() is a full solve."""
    return snapshot.take(str(WORLD_FILE), "base")


def _perturbed_world(tmp_path, mutate):
    """Write a copy of the real world with one figure changed."""
    raw = json.loads(WORLD_FILE.read_text(encoding="utf-8"))
    mutate(raw)
    p = tmp_path / "perturbed.json"
    p.write_text(json.dumps(raw, indent=2), encoding="utf-8")
    return str(p)


# ------------------------------------------------------------------- shape
def test_snapshot_carries_every_part_of_the_solution(base):
    """A snapshot the later milestones diff against must not be missing a
    section, or that section's changes become invisible rather than zero."""
    for key in ("meta", "total_cost", "flows", "prices", "shortages",
                "production_used", "utilizations", "census"):
        assert key in base, f"snapshot is missing {key!r}"
    assert base["flows"], "no flows captured"
    assert base["prices"], "no prices captured"
    assert base["utilizations"], "no utilizations captured"
    assert base["census"], "no provenance census captured"


def test_snapshot_is_json_serialisable(base):
    """It is written to disk and committed, so it must round-trip exactly."""
    assert json.loads(json.dumps(base)) == base


def test_meta_records_which_dataset_was_solved(base):
    assert base["meta"]["world_sha256"]
    assert len(base["meta"]["world_sha256"]) == 64
    # M101: 125 lanes (16 added: eight out of Yanbu, five pipes, three
    # Canadian crude lanes) and a seventh shared ceiling, Westridge.
    assert base["meta"]["edges"] == 125
    assert base["meta"]["chokepoints"] == 7


def test_price_records_keep_the_determinate_flag(base):
    """Phase 1 fought hard for that flag; a snapshot that dropped it would let
    an indeterminate dual back into a diff as if it were a price."""
    assert all("determinate" in p for p in base["prices"].values())
    assert any(p["determinate"] for p in base["prices"].values())


# ------------------------------------------------------- it stays quiet
def test_unchanged_world_reports_zero_differences(base):
    """The solve is deterministic (M3.5 canonicalised it), so two takes of the
    same file must differ by nothing above tolerance."""
    again = snapshot.take(str(WORLD_FILE), "again")
    d = snapshot.compare(base, again)
    assert d["same_dataset"] is True
    assert snapshot.total_changes(d) == 0, snapshot.report(base, again, d)


def test_committed_fixture_still_matches_the_current_world():
    """The world must match the snapshot the LAST milestone signed off on.

    When this fails it means the data moved since then. During a data phase
    that is often intended — read the diff, and if it is the change the
    milestone meant to make, re-freeze:

        python tools/snapshot.py --fixture snapshots/current.json freeze --force

    and put the diff in DATA_NOTES. It compares against `current.json`, not
    `phase1_baseline.json`: the baseline is deliberately never rewritten, so
    testing against it would fail permanently from the first data change on.
    """
    if not CURRENT.exists():
        pytest.skip("no current fixture yet; run tools/snapshot.py freeze")
    before = snapshot.read(str(CURRENT))
    after = snapshot.take(str(WORLD_FILE), "current")
    d = snapshot.compare(before, after)
    assert snapshot.total_changes(d) == 0, (
        "the world no longer matches the snapshot the last milestone signed "
        "off on:\n" + snapshot.report(before, after, d))


def test_the_phase1_baseline_fixture_is_still_present_and_readable():
    """The phase-wide reference. It is never rewritten, so it does not get a
    'still matches' test — only a guarantee that it survives and can be read,
    because every Phase 2 milestone's headline diff is measured against it."""
    if not FIXTURE.exists():
        pytest.skip("no phase 1 baseline frozen")
    snap = snapshot.read(str(FIXTURE))
    assert snap["meta"]["label"] == "phase1-baseline"
    assert snap["total_cost"] == pytest.approx(12185.0430, abs=1e-3), (
        "the frozen Phase 1 baseline changed; it is meant to be immutable")


def test_tolerance_swallows_tie_break_drift(base):
    """M3.5's canonical second solve drifts 1e-12..1e-10. Noise at that scale
    must not be reported, or every diff arrives buried in it."""
    nudged = copy.deepcopy(base)
    for k in nudged["flows"]:
        nudged["flows"][k] += 1e-11
    d = snapshot.compare(base, nudged)
    assert snapshot.total_changes(d) == 0


def test_a_change_just_above_tolerance_is_reported(base):
    """The other side of the same line: 1e-8 is data moving, not noise."""
    nudged = copy.deepcopy(base)
    first = sorted(nudged["flows"])[0]
    nudged["flows"][first] += 1e-8
    d = snapshot.compare(base, nudged)
    assert snapshot.total_changes(d) == 1


# ------------------------------------------------------------ it notices
def test_a_real_perturbation_is_detected(tmp_path, base):
    """Halve Ukraine's grain harvest: the tool must see the lane shrink, the
    production fall, prices move and the dataset hash change."""
    def halve_ukraine_grain(raw):
        for n in raw["nodes"]:
            if n["id"] == "ukraine":
                n["production"]["grain"]["value"] /= 2.0

    path = _perturbed_world(tmp_path, halve_ukraine_grain)
    after = snapshot.take(path, "ukraine-halved")
    d = snapshot.compare(base, after)

    assert d["same_dataset"] is False, "a changed dataset must not look identical"
    assert snapshot.total_changes(d) > 0
    assert d["total_cost"]["delta"] > 0, "losing supply cannot make the world cheaper"

    moved = {r["key"] for r in d["flows"]["changed"]}
    assert "ukraine__north_africa|grain" in moved
    prod = {r["key"]: r for r in d["production_used"]["changed"]}
    assert prod["ukraine|grain"]["delta"] < 0
    assert d["prices"]["changed"], "a supply shock must move some price"


def test_a_closed_lane_reads_as_a_drop_to_zero_not_a_vanished_row(base):
    """Same convention scenarios use for a closed edge: the row survives at
    zero. A vanished row would silently shrink the diff instead of reporting
    the largest change in it."""
    after = copy.deepcopy(base)
    biggest = max(after["flows"], key=lambda k: after["flows"][k])
    volume = after["flows"].pop(biggest)
    d = snapshot.compare(base, after)
    removed = {r["key"]: r for r in d["flows"]["removed"]}
    assert biggest in removed
    assert removed[biggest]["delta"] == pytest.approx(-volume)


# ------------------------------------------------- honesty about prices
def test_indeterminate_prices_are_skipped_and_counted(base):
    """An indeterminate dual is an arbitrary point in a range, so a change in
    one is meaningless. It must be excluded AND named, never silently kept."""
    after = copy.deepcopy(base)
    victim = next(k for k, v in after["prices"].items() if not v["determinate"])
    after["prices"][victim]["price"] += 500.0
    d = snapshot.compare(base, after)
    assert victim in d["prices_skipped"]
    assert not any(r["key"] == victim for r in d["prices"]["changed"])


def test_a_determinate_price_change_is_reported(base):
    after = copy.deepcopy(base)
    victim = next(k for k, v in after["prices"].items() if v["determinate"])
    after["prices"][victim]["price"] += 1.0
    d = snapshot.compare(base, after)
    assert any(r["key"] == victim for r in d["prices"]["changed"])


# ------------------------------------------------------------- census
def test_census_change_is_reported_but_is_not_a_solution_change(base):
    """Relabelling a figure's provenance is exactly what Phase 2 does, and it
    changes no answer. It must show up in the report but must not count as a
    difference in the solved world, or every milestone looks like a regression."""
    after = copy.deepcopy(base)
    after["census"]["recollection"] = after["census"].get("recollection", 0) - 10
    after["census"]["computed:probe@1"] = 10
    d = snapshot.compare(base, after)
    assert snapshot.total_changes(d) == 0
    assert snapshot._count(d["census"]) > 0
    assert "provenance census:" in snapshot.report(base, after, d)


# ---------------------------------------------------------------- report
def test_report_states_the_verdict_in_words(base):
    again = snapshot.take(str(WORLD_FILE), "again")
    text = snapshot.report(base, again, snapshot.compare(base, again))
    assert "ZERO differences" in text
    assert "IDENTICAL" in text


def test_report_names_the_tolerance_it_used(base):
    """A reader must be able to tell what counted as 'no change'."""
    again = snapshot.take(str(WORLD_FILE), "again")
    text = snapshot.report(base, again, snapshot.compare(base, again))
    assert "1e-09" in text


# ------------------------------------------------------------------- CLI
def test_freeze_refuses_to_overwrite_without_force(tmp_path, base):
    """The fixture is the reference every later milestone diffs against;
    clobbering it silently would destroy the baseline it exists to preserve."""
    target = tmp_path / "fx.json"
    snapshot.write(base, str(target))
    with pytest.raises(SystemExit):
        snapshot.main(["--fixture", str(target), "freeze"])


def test_freeze_then_diff_round_trips(tmp_path, capsys):
    target = tmp_path / "fx.json"
    assert snapshot.main(["--world", str(WORLD_FILE), "--fixture", str(target),
                          "freeze", "--label", "rt"]) == 0
    assert target.exists()
    rc = snapshot.main(["--world", str(WORLD_FILE), "--fixture", str(target),
                        "--exit-code", "diff"])
    assert rc == 0
    assert "ZERO differences" in capsys.readouterr().out


def test_diff_without_a_fixture_says_how_to_make_one(tmp_path):
    with pytest.raises(SystemExit) as e:
        snapshot.main(["--fixture", str(tmp_path / "nope.json"), "diff"])
    assert "freeze" in str(e.value)


def test_exit_code_flags_a_difference(tmp_path):
    """So a script or a later test can gate on 'did anything move'."""
    def halve_ukraine_grain(raw):
        for n in raw["nodes"]:
            if n["id"] == "ukraine":
                n["production"]["grain"]["value"] /= 2.0

    fx = tmp_path / "fx.json"
    snapshot.main(["--world", str(WORLD_FILE), "--fixture", str(fx),
                   "freeze", "--label", "rt"])
    path = _perturbed_world(tmp_path, halve_ukraine_grain)
    assert snapshot.main(["--world", path, "--fixture", str(fx),
                          "--exit-code", "diff"]) == 1


# ===================================================================== #
#  M14 — the severity sweep, the phase's second data product
# ===================================================================== #

# M24 — WHY THE WORLD IS COLLAPSED IN THE TESTS BELOW. The severity
# sweeps and the tranche-sensitivity records are measurements OF THE STATIC
# ENGINE: they were made on it, and these tests replay a row or two live to
# prove the stored file has not gone stale. Once the dataset carries a
# twelve-month clock, replaying them against the dynamic world would
# quietly change the question they ask. `.collapsed()` returns the same
# dataset with one period — which IS the pre-clock world bit for bit, since
# the figures are annual either way and a store emits no column when there
# is no second period to carry a tonne into — so these instruments keep
# agreeing with their existing records byte for byte.
SWEEP = ROOT / "snapshots" / "severity_sweep.json"


def _sweep_or_skip():
    if not SWEEP.exists():
        pytest.skip("snapshots/severity_sweep.json doesn't exist yet "
                    "(arrives at M14) — regenerate with "
                    "`python tools/severity_sweep.py`")
    return json.loads(SWEEP.read_text(encoding="utf-8"))


def test_the_sweep_records_exist_and_are_queryable():
    """STORE, DON'T JUST DRAW (standing rule). The tipping-point table in
    DATA_NOTES.md is drawn from these records; if the records were only a
    table, no later phase could re-plot the curve without re-solving.

    SINCE M18 this file is a FROZEN HISTORICAL DOCUMENT: the record of how
    the uniform-penalty engine rationed (the bang-bang cliff M14 measured).
    The tranched engine cannot reproduce it, which is the phase's result,
    not staleness — so this schema check is all that still guards it. DO
    NOT regenerate it; M19's sweep v2 is where live measurement lives."""
    data = _sweep_or_skip()
    assert data["chokepoint"] == "hormuz"
    assert data["records"], "the sweep file holds no records"
    assert len(data["records"]) >= 20, (
        f"only {len(data['records'])} severity steps — the spec asks for a "
        "ladder dense enough to bracket the flip.")
    for r in data["records"]:
        for key in ("severity", "premium_per_tonne", "through_chokepoint",
                    "pct_change_vs_baseline", "still_sailing", "total_cost"):
            assert key in r, f"a sweep record is missing {key!r}"
    # The flip points are the headline the write-up quotes.
    assert "lng" in data["flip_points"], (
        "the sweep found no severity at which LNG stops crossing a "
        "throttled Hormuz — that flip IS the phase's tipping-point result.")


# ------------------------------------------------------------------- #
# RETIRED AT M18, DELIBERATELY — two live-agreement tests used to stand
# here: `test_the_stored_sweep_still_agrees_with_a_live_solve` and
# `test_the_sweep_at_severity_zero_is_the_throttle_only_backtest`. Both
# re-solved against the CURRENT world and compared to the stored file, and
# both fired the moment M18's tranche data landed — BY DESIGN: the tranched
# engine allocates a throttled Hormuz differently from the uniform-penalty
# engine that produced the file. Their error message said "regenerate the
# sweep", and doing that would have destroyed the phase's before-record
# while M19 still needed it. So v1 is a frozen historical document under
# the schema-only check above, and the live-agreement pattern returns
# below, pointed at sweep v2 (M19). The retirement is logged in
# BUILDLOG.md M18. (Phase 4 kickoff r2, the suite-collision clause.)
# ------------------------------------------------------------------- #

SWEEP_V2 = ROOT / "snapshots" / "severity_sweep_tranched.json"


def _sweep_v2_or_skip():
    if not SWEEP_V2.exists():
        pytest.skip("snapshots/severity_sweep_tranched.json doesn't exist "
                    "yet (arrives at M19) — regenerate with "
                    "`python tools/severity_sweep.py`")
    return json.loads(SWEEP_V2.read_text(encoding="utf-8"))


def test_sweep_v2_records_exist_and_are_internally_consistent():
    """Sweep v2 — the tranched engine's own severity sweep (M19). Schema
    plus internal consistency; note what it does NOT assert: no LNG flip
    point, because on the tranched world LNG never crosses the throttled
    strait at ANY severity (its flip sits below severity 0 — the M19
    finding, reported and NOT encoded as correct behaviour)."""
    data = _sweep_v2_or_skip()
    assert data["chokepoint"] == "hormuz"
    assert len(data["records"]) >= 20
    for r in data["records"]:
        for key in ("severity", "premium_per_tonne", "through_chokepoint",
                    "pct_change_vs_baseline", "still_sailing", "total_cost"):
            assert key in r, f"a sweep record is missing {key!r}"
    # Every flip the file DOES claim must be bracketed by its own records.
    by_sev = {r["severity"]: r for r in data["records"]}
    for c, f in data["flip_points"].items():
        lo, hi = f["bracketed_by"]
        assert c in by_sev[lo]["still_sailing"]
        assert c not in by_sev[hi]["still_sailing"]


def test_sweep_v2_still_agrees_with_a_live_solve():
    """The live-agreement guard, re-armed on the tranched engine's own
    sweep: re-solve two rows — severity 0 and the sourced 1.0 — and check
    the file still matches. If it fires, v2 is stale: regenerate it with
    `python tools/severity_sweep.py` (which now refuses to touch v1)."""
    from tools import severity_sweep as sw

    data = _sweep_v2_or_skip()
    world = snapshot.load(str(WORLD_FILE)).collapsed()
    by_sev = {r["severity"]: r for r in data["records"]}
    for severity in (0, 1.0):
        assert severity in by_sev, f"v2 has no severity {severity} row"
        shocked, sol = sw._solve_at(world, severity)
        for c in sorted(world.commodities):
            live = sw._through(shocked, sol, sw.CHOKEPOINT, c)
            stored = by_sev[severity]["through_chokepoint"][c]
            assert abs(live - stored) < 1e-4, (
                f"severity {severity}, {c}: v2 says {stored:,.4f} Mt/yr "
                f"through Hormuz, a live solve says {live:,.4f} — the "
                "stored sweep is stale; regenerate it.")


def test_sweep_v2_at_severity_zero_is_the_throttle_only_backtest():
    """v2's severity-0 row must reproduce `hormuz_2026.json` on the
    CURRENT world — the same consistency the v1 test asserted, on the
    engine that can actually be held to it."""
    from engine import shock, solver
    from tools import severity_sweep as sw

    data = _sweep_v2_or_skip()
    scn = ROOT / "scenarios" / "hormuz_2026.json"
    if not scn.exists():
        pytest.skip("scenarios/hormuz_2026.json is missing")
    world = snapshot.load(str(WORLD_FILE)).collapsed()
    shocked = shock.apply(world, shock.load_scenario(scn))
    sol = solver.solve(shocked)
    zero = next(r for r in data["records"] if r["severity"] == 0)
    for c in sorted(world.commodities):
        live = sw._through(shocked, sol, sw.CHOKEPOINT, c)
        assert abs(live - zero["through_chokepoint"][c]) < 1e-4


def test_the_sensitivity_records_exist_and_one_replays_live():
    """M19's sensitivity check is a stored data product (the kickoff's
    scoping decision 4): every ±20% tranche-value perturbation and which
    conclusions it flips. A stored product that drifted from the engine
    reads as measurement and is memory, so one perturbation is re-solved
    live on every run."""
    path = ROOT / "snapshots" / "tranche_sensitivity.json"
    if not path.exists():
        pytest.skip("snapshots/tranche_sensitivity.json doesn't exist yet "
                    "(arrives at M19)")
    import copy

    from engine import shock, solver
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["sensitivity"], "no sensitivity records"
    assert data["fear_only_ladder"], "no fear-only ladder records"
    ref = data["reference_conclusions"]

    # Replay the ALL-cores-x0.8 case — the perturbation most likely to
    # flip the headline if anything could.
    world = snapshot.load(str(WORLD_FILE)).collapsed()
    w2 = copy.copy(world)
    w2.nodes = [copy.copy(n) for n in world.nodes]
    for n in w2.nodes:
        if n.tranches:
            n.tranches = {c: [dict(t) for t in ts]
                          for c, ts in n.tranches.items()}
            for ts in n.tranches.values():
                for t in ts:
                    if t["label"] == "captive core":
                        t["value"] = t["value"] * 0.8
    scn = shock.load_scenario(
        ROOT / "scenarios" / "hormuz_2026_contested.json")
    shocked = shock.apply(w2, scn)
    sol = solver.solve(shocked)
    ids = {e.id for e in shocked.edges_through("hormuz")}
    lng_through = sum(f["volume"] for f in sol.flows
                      if f["edge"] in ids and f["commodity"] == "lng")
    stored = next(r for r in data["sensitivity"]
                  if r["case"] == "ALL LNG cores x0.8")
    assert abs(lng_through
               - stored["conclusions"]["lng_through_hormuz"]) < 1e-4, (
        "the stored sensitivity record for 'ALL cores x0.8' no longer "
        "matches a live solve — the file is stale; re-run the M19 "
        "scoring script.")
    assert abs(ref["unmet_total"]
               - sum(s["volume"] for s in sol.shortages)) < 0.5, (
        "the ceiling identity (unmet pinned by the throttle) failed under "
        "a perturbation that must not move it")


def test_the_2022_reserve_scorecard_exists_and_replays_live():
    """M25's backtest is a stored data product, and a stored product that
    has drifted from the engine reads as measurement while actually being
    memory — the same reason the M19 sensitivity records replay one case
    live on every run. This replays the headline: the volume drawn, the
    month it peaked, and the displacement identity.

    It also pins the RESIDUAL. The stored centre-of-mass gap (the model
    draws ~3.6 months earlier than 2022 did) is the open finding M25
    stopped on, so if the engine ever starts timing the draw differently
    this test fires and the write-up gets revisited rather than quietly
    going stale."""
    path = ROOT / "snapshots" / "spr_2022_scorecard.json"
    if not path.exists():
        pytest.skip("snapshots/spr_2022_scorecard.json doesn't exist yet "
                    "(arrives at M25)")
    from engine import shock, solver

    data = json.loads(path.read_text(encoding="utf-8"))
    ref, card = data["reference_conclusions"], data["scorecard"]
    world = snapshot.load(str(WORLD_FILE))
    if world.periods < 2:
        pytest.skip("this world has no clock yet (periods < 2)")

    scn = json.loads((ROOT / "scenarios" / "spr_2022.json")
                     .read_text(encoding="utf-8"))
    twin = dict(scn, modifications=[m for m in scn["modifications"]
                                    if m["op"] != "authorize_drawdown"])
    before = solver.solve(shock.apply(world, twin))
    after = solver.solve(shock.apply(world, scn))
    d = shock.diff(before, after)

    assert abs(d.net_drawdown() - ref["net_drawdown_mt"]) < 1e-4, (
        "the stored M25 drawdown no longer matches a live solve — the "
        "scorecard is stale; re-run `python tools/spr_2022.py`.")

    draw = {}
    for r in after.stock_levels:
        if r["node"] == "united_states" and r["store"] == "spr":
            draw[r["month"]] = draw.get(r["month"], 0.0) + r["draw"]
    live_peak = max(draw, key=lambda m: draw[m]) if draw else None
    assert live_peak == card["model_peak_month"], (
        f"the draw now peaks in month {live_peak}, where the stored M25 "
        f"scorecard measured month {card['model_peak_month']}. The TIMING "
        "residual is M25's open finding — if the timing has moved, the "
        "DATA_NOTES M25 write-up needs revisiting, not this assertion "
        "loosening.")

    displaced = -sum(r["delta"] for r in d.production_changes
                     if r["delta"] < 0)
    assert abs(displaced - d.net_drawdown()) < 0.01, (
        "the displacement identity (released tonnes stand in for produced "
        "ones, one for one) no longer holds")

    assert data["sensitivity"], "no sensitivity records"
    # AMENDED AT M58.6, and the amendment RETIRES A CLAIM rather than
    # loosening a band.
    #
    # This asserted that the bisection brackets a flip, on the reading
    # that M25's diagnosis rested on it. It does not, and the bisection
    # was bisecting a TIE. Measured: at zero carry the US crude dual is
    # 5.5500 in all twelve months, every step exactly +0.0000 — in the
    # pre-M58.5 world and the current one alike. With no carry and a
    # flat price path, holding a tonne costs nothing and gains nothing,
    # so every drawdown schedule is exactly as cheap as every other and
    # the peak month is whatever the tie-break picks.
    #
    # So M25's "at zero carry the peak lands on month 6, the month
    # reality peaked" — read there as the timing mechanism being alive
    # and swamped — was the tie-break's doing. M58.6's pipeline reroute
    # shifted the column layout and re-broke the tie to month 3, which
    # is the M18 layout-shift warning arriving inside a stored finding
    # instead of a flow list.
    #
    # M25's PRIMARY diagnosis is untouched and is asserted elsewhere in
    # this file: waiting pays only when the month-on-month price rise
    # covers the carry; the carry is 1.8325/t-month and no month rises
    # that far. That is a statement about the SOURCED world and it
    # holds. What is retired is the secondary zero-carry claim.
    bis = data["carry_bisection"]
    assert bis["zero_carry_price_path_flat"], (
        "the zero-carry price path is no longer flat, so the zero-carry "
        "endpoint has stopped being degenerate — the bisection can carry "
        "information again and M58.6's retirement of the month-6 claim "
        "needs revisiting")
    assert bis["zero_carry_worst_price_step"] == pytest.approx(0.0, abs=1e-9)
    # RESTATED AT M97 (it read `not bracketed`). The zero-carry endpoint is
    # still a tie and the month-6 claim stays retired. But a flip now sits
    # at 36% of the sourced carry, and it is not that tie: at every positive
    # carry the US price climbs by exactly the carry each month and holding
    # the whole release back to month 6 costs money (0.29 at 2% of the
    # carry, 32.6 at 30%). So what is pinned is the real effect: cheaper
    # storage spreads the draw over more months.
    if bis["bracketed"]:
        assert bis["flip_factor"] > 0.05, (
            "the flip has moved to the zero-carry endpoint, which is a tie; "
            "it is the tie-break speaking, not the carry")
        from tools import spr_2022
        cheap = solver.solve(shock.apply(
            spr_2022._scaled_carry(world, 0.2), scn))
        months = lambda s: sum(
            r["draw"] > 1e-6 for r in s.stock_levels
            if r["node"] == "united_states" and r["store"] == "spr")
        assert months(cheap) > months(after)


def test_the_2026_timed_scorecard_exists_and_replays_live():
    """M26's backtest is a stored data product, and a stored product that
    has drifted from the engine reads as measurement while actually being
    memory. This replays the three headlines — the bridged share, the LNG
    asymmetry, and the ceiling identity — against a live solve.

    It also pins the WINDOW/BLENDED gap, because that is the number M26
    exists to keep people from misquoting."""
    path = ROOT / "snapshots" / "hormuz_2026_scorecard.json"
    if not path.exists():
        pytest.skip("snapshots/hormuz_2026_scorecard.json doesn't exist yet "
                    "(arrives at M26)")
    from engine import shock, solver
    from tools import hormuz_2026 as h26

    data = json.loads(path.read_text(encoding="utf-8"))
    world = snapshot.load(str(WORLD_FILE))
    if world.periods < 2:
        pytest.skip("this world has no clock yet (periods < 2)")

    scn = h26._scenario_dict()
    live = h26.bridging(world, scn)
    stored = data["bridging"]
    for key in ("unmet_twin_mt", "unmet_no_authorisation_mt",
                "unmet_authorised_mt", "erased_by_headroom_mt",
                "erased_by_release_mt"):
        assert abs(live[key] - stored[key]) < 1e-4, (
            f"stored M26 {key} is {stored[key]:.4f}, a live solve gives "
            f"{live[key]:.4f} — the scorecard is stale; re-run "
            "`python tools/hormuz_2026.py`.")

    assert abs(stored["release_identity_residual_mt"]) < 1e-6
    # AMENDED at M31: the prebuild 1:1 identity was a FLAT-world property.
    # On the seasonal dataset the headroom channel carries the seasonal
    # stores' ordinary work as well as the SPR's spare capacity (measured:
    # 236.7 Mt erased against the SPR's 26.7 of prebuild), so the
    # residual is large and MEANS something now. What survives exactly is
    # the release identity above, and the channel ordering below.
    assert stored["erased_by_headroom_mt"] > stored["prebuild_mt"] - 1e-6, (
        "the headroom channel erased less than the SPR's own prebuild — "
        "storage is losing tonnes somewhere")
    # AMENDED at M31: the M24 LNG caveat closed — the sourced GIIGNL tanks
    # bridge a material share of the LNG gap (measured 57.1%), and a
    # material residual stands (~1.2 months of world tankage against a
    # 4-month closure). Zero on either side is what now needs a write-up.
    # AMENDED AGAIN at M57, and this IS the write-up the M31 assertion
    # asked for. The LNG gap now closes completely (57.1% -> 100%), and
    # the tanks did not grow: all the LNG tankage on earth is still ~1.2
    # months of trade against a 4-month closure. THE STRAIT MIX MOVED.
    # M56 found a fifth of European crude demand did not exist, so crude
    # stops competing so hard for Hormuz — crude through the contested
    # months falls 75.0% and LNG keeps 10.13 of 28.43 Mt where it used to
    # keep almost nothing. The strait TOTAL is unmoved at 81.3273 Mt
    # across three storage worlds, spread 0.00e+00, which is M26's
    # ceiling identity holding while its mix re-sorts underneath.
    assert stored["unmet_lng"]["erased_share"] > 0.90, (
        f"the LNG tanks erased {stored['unmet_lng']['erased_share']:.1%} "
        "of the LNG gap; M57 measured 100% once the double count was out "
        "(M31's 57.1% was the figure before it). A residual REAPPEARING "
        "means the strait competition moved back — a write-up, not a "
        "band to widen.")

    mix = data["strait_mix"]
    # AMENDED AT M57: the identity is CONDITIONAL and the condition
    # finally bit. "The ceiling pins the total" says nothing about a case
    # where the ceiling does not bind, and with Europe's real emergency
    # stocks the IEA-wide release hands Europe so large an Atlantic-basin
    # draw that Europe stops pulling cargo through Hormuz at all — the
    # strait falls to 14.6% used in its slackest month and the total
    # drops below the ceiling. That is M26's geography finding from the
    # other side (Atlantic-basin stock serves its own region), not the
    # identity failing. The tool now takes the spread over binding cases
    # and names the rest.
    assert mix["total_spread_mt"] < 1e-3, (
        "the stored ceiling identity no longer holds among the cases "
        "where the ceiling actually binds: the total through the strait "
        "moved with the amount of storage")
    assert mix["binding_cases"], "no case binds — the identity is vacuous"
    # M93: "binds" was > 99%, and a case at 99.46% with 0.11 Mt of unused
    # strait was counted as full. It is exact now, which makes the spread
    # nearly true by construction; this is the half that can fail.
    assert mix["short_with_room_in_the_strait"] == [], (
        "somebody goes short in the window while the strait has unused room: "
        f"{mix['short_with_room_in_the_strait']}")
    assert any(r["unmet_in_window_mt"] > 1e-6 for r in mix["rows"]), (
        "no storage case goes short, so the check above tests nothing")
    for row in mix["rows"]:
        binding = row["case"] in mix["binding_cases"]
        assert (row["min_utilization"] > 1 - 1e-6) == binding, (
            f"case {row['case']!r} is listed as "
            f"{'binding' if binding else 'non-binding'} but its slackest "
            f"month runs at {row['min_utilization']:.1%} — the tool's "
            "condition and its bookkeeping disagree")
        assert row["max_utilization"] > 0.99, (
            f"the strait is only {row['max_utilization']:.1%} used in case "
            f"{row['case']!r} even at its fullest, so the ceiling plays no "
            "part in that case at all")

    crude = data["through_the_strait"]["commodities"]["crude_oil"]
    assert crude["blended_year_pct"] > crude["in_window_pct"] + 0.25, (
        "the stored in-window and blended-year figures have converged — "
        "the like-with-like warning M26 is built around has lost its point")

    fc = data["forward_curve"]
    assert fc["worst_spread_gap"] < 1e-6, (
        "the stored carry identity no longer holds where the store sits "
        "strictly inside its bounds")
    assert data["sensitivity"], "no sensitivity records"
