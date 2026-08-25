"""Unit tests for engine/world.py — the loader and its integrity checks.

The invariants suite proves things about the REAL dataset. These prove the
loader would CATCH a broken one. Both matter: a check that has never been
seen to fail is not known to work.

Each test deliberately breaks one thing in a copy of the real world and
asserts that load() refuses it with a message a human can act on.

Run: python -m pytest tests/test_world.py -q
"""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.world import World, WorldIntegrityError, load  # noqa: E402

WORLD_FILE = ROOT / "data" / "world.json"

pytestmark = pytest.mark.skipif(
    not WORLD_FILE.exists(),
    reason="data/world.json not built yet — run python tools/build_world.py",
)


@pytest.fixture(scope="module")
def raw():
    return json.loads(WORLD_FILE.read_text(encoding="utf-8"))


def write_and_load(tmp_path, data):
    p = tmp_path / "broken.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return load(p)


def expect_refusal(tmp_path, data, *fragments):
    """load() must raise, and the message must contain each fragment — the
    message IS the feature, so it is what gets asserted."""
    with pytest.raises(WorldIntegrityError) as exc:
        write_and_load(tmp_path, data)
    msg = str(exc.value)
    for frag in fragments:
        assert frag in msg, f"expected {frag!r} in the refusal:\n{msg}"
    return msg


# ------------------------------------------------------- the happy path
def test_the_real_world_loads(raw):
    w = load(WORLD_FILE)
    assert isinstance(w, World)
    assert len(w.nodes) == len(raw["nodes"])
    assert len(w.edges) == len(raw["edges"])
    assert w.commodities == [c["id"] for c in raw["commodities"]]


def test_quantities_arrive_as_plain_floats():
    """The JSON carries {"value":.., "src":..} on every number so provenance
    survives; the loaded World must hand the solver plain floats, or every
    piece of arithmetic downstream has to know about provenance."""
    w = load(WORLD_FILE)
    for n in w.nodes:
        for v in list(n.production.values()) + list(n.consumption.values()):
            assert isinstance(v, float), f"{n.id} has a non-float quantity"
    for e in w.edges:
        assert isinstance(e.cost, float)
        assert e.capacity is None or isinstance(e.capacity, float)
    for c in w.chokepoints:
        assert isinstance(c.capacity, float)


def test_provenance_survives_on_raw():
    """...and the annotated original must still be reachable, or the
    dataset's honesty is lost the moment it is loaded."""
    w = load(WORLD_FILE)
    node = w.raw["nodes"][0]
    qty = node["production"]["crude_oil"]
    assert "src" in qty and "value" in qty


def test_lookups_and_balance_agree_with_raw():
    w = load(WORLD_FILE)
    for c in w.commodities:
        p, x = w.balance(c)
        assert p == pytest.approx(
            sum(n.production.get(c, 0.0) for n in w.nodes))
        assert x == pytest.approx(
            sum(n.consumption.get(c, 0.0) for n in w.nodes))
    assert w.node("saudi_arabia").name == "Saudi Arabia"
    with pytest.raises(KeyError):
        w.node("atlantis")


# ------------------------------------------------------- refusals
def test_missing_file_says_how_to_build_it(tmp_path):
    with pytest.raises(WorldIntegrityError) as exc:
        load(tmp_path / "nope.json")
    assert "tools/build_world.py" in str(exc.value), (
        "the error should tell the human the command that fixes it"
    )


def test_unknown_schema_version_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["schema_version"] = 99
    expect_refusal(tmp_path, data, "schema_version")


def test_edge_to_nowhere_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["edges"][0]["to"] = "atlantis"
    expect_refusal(tmp_path, data, "unknown node", "atlantis")


def test_edge_through_unknown_chokepoint_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["edges"][0]["chokepoints"] = ["gibraltar"]
    expect_refusal(tmp_path, data, "unknown chokepoint", "gibraltar")


def test_negative_production_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["nodes"][0]["production"]["crude_oil"]["value"] = -1.0
    expect_refusal(tmp_path, data, "negative production")


def test_missing_commodity_entry_is_refused(tmp_path, raw):
    """A gap must never be mistaken for a zero — that is exactly the kind of
    silent wrongness that comes back dressed as a result."""
    data = copy.deepcopy(raw)
    del data["nodes"][0]["production"]["lng"]
    expect_refusal(tmp_path, data, "missing production/consumption")


def test_zero_capacity_edge_is_refused_as_ambiguous(tmp_path, raw):
    """null means uncapped; zero would mean a lane that exists but carries
    nothing, which is a closure wearing a capacity's clothes."""
    data = copy.deepcopy(raw)
    data["edges"][0]["capacity"] = {"value": 0.0, "src": "test"}
    expect_refusal(tmp_path, data, "capacity", "closure")


def test_stranded_consumer_is_refused(tmp_path, raw):
    """Cut every lane to Japan and the loader must notice Japan can no
    longer be supplied, rather than silently reporting it starving."""
    data = copy.deepcopy(raw)
    data["edges"] = [e for e in data["edges"]
                     if "japan" not in (e["from"], e["to"])]
    msg = expect_refusal(tmp_path, data, "cannot be reached")
    assert "japan" in msg


def test_orphan_node_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["nodes"].append({
        "id": "atlantis", "name": "Atlantis", "xy": [0, 0],
        "production": {c["id"]: {"value": 0.0, "src": "test"}
                       for c in data["commodities"]},
        "consumption": {c["id"]: {"value": 0.0, "src": "test"}
                        for c in data["commodities"]},
    })
    expect_refusal(tmp_path, data, "no edges at all", "atlantis")


def test_mixed_units_are_refused(tmp_path, raw):
    """If commodities stop sharing one unit, the shared chokepoint ceiling
    becomes meaningless — so that is a refusal, not a warning."""
    data = copy.deepcopy(raw)
    data["commodities"][1]["unit"] = "bcf_per_day"
    expect_refusal(tmp_path, data, "do not share one unit")


def test_chokepoint_without_capacity_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["chokepoints"][0]["capacity"] = {"value": 0.0, "src": "test"}
    expect_refusal(tmp_path, data, "cannot constrain anything")


def test_malformed_quantity_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["edges"][0]["cost"] = "about five"
    expect_refusal(tmp_path, data, "annotated quantity")


# ------------------------------------------------------- warnings
def test_total_liquids_mismatch_is_retired(tmp_path, raw):
    """FLIPPED AT M9. This test used to assert the crude-vs-total-liquids
    mismatch was WARNED about; now it asserts the mismatch is GONE.

    The UAE, Canada and Brazil carried 2023 TOTAL LIQUIDS production because
    STEO 3d does not break them out. M9 replaced all three with EIA
    International Energy Statistics crude-including-lease-condensate, so no
    node mixes the two measures any more and the loader has nothing to warn
    about.

    The second half is the part that matters: the machinery that RAISES the
    warning must still work, or this test would pass just as happily if
    someone deleted the check. So a synthetic total-liquids tag is injected
    and the warning must come back."""
    w = load(WORLD_FILE)
    joined = " ".join(w.warnings)
    assert "TOTAL PETROLEUM LIQUIDS" not in joined, (
        "M9 retired the crude-vs-total-liquids mismatch, but the loader is "
        "still warning about it:\n  " + joined
    )
    assert not any(
        str(qty.get("src", "")).endswith(":total_liquids")
        for n in w.raw["nodes"]
        for label in ("production", "consumption")
        for qty in (n.get(label) or {}).values()
        if isinstance(qty, dict)
    ), "a node still carries a :total_liquids tag"

    # ...and the detector itself still bites.
    data = copy.deepcopy(raw)
    data["nodes"][0]["production"]["crude_oil"]["src"] = "eia_faq_709:total_liquids"
    path = tmp_path / "mixed.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    reloaded = load(path)
    assert "TOTAL PETROLEUM LIQUIDS" in " ".join(reloaded.warnings), (
        "the mismatch detector no longer fires — retiring the mismatch must "
        "not mean deleting the check that would catch it coming back"
    )


# ------------------------------------------------- war risk (M12)

def test_missing_war_risk_block_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    del data["war_risk"]
    expect_refusal(tmp_path, data, "war_risk", "build_world")


def test_war_risk_premium_must_match_its_own_derivation(tmp_path, raw):
    data = copy.deepcopy(raw)
    data["war_risk"]["premium_per_tonne"]["lng"]["value"] += 5.0
    expect_refusal(tmp_path, data, "premium_per_tonne", "lng")


def test_war_risk_premium_missing_a_commodity_is_refused(tmp_path, raw):
    data = copy.deepcopy(raw)
    del data["war_risk"]["premium_per_tonne"]["grain"]
    expect_refusal(tmp_path, data, "grain")


def test_loader_exposes_the_premium_schedule():
    w = load(WORLD_FILE)
    assert set(w.war_risk_premium) == set(w.commodities), (
        "every commodity needs a premium, even if zero, so a gap can never "
        "be mistaken for a zero")
    assert all(v > 0 for v in w.war_risk_premium.values())
    # The asymmetry that IS the mechanism: LNG pays far more fear per tonne
    # than crude, because the hull is dearer and the cargo lighter.
    assert w.war_risk_premium["lng"] > 5 * w.war_risk_premium["crude_oil"]


# ------------------------------------------------- M17: demand tranches
def _with_tranches(raw, node_id, commodity, tranches):
    data = copy.deepcopy(raw)
    node = next(n for n in data["nodes"] if n["id"] == node_id)
    node["tranches"] = {commodity: tranches}
    return data


GOOD_TRANCHES = [
    {"label": "captive core", "share": {"value": 0.3, "src": "test"},
     "value": {"value": 900.0, "src": "test"}},
    {"label": "switchable", "share": {"value": 0.7, "src": "test"},
     "value": {"value": 600.0, "src": "test"}},
]


def test_valid_tranches_load_as_plain_floats(tmp_path, raw):
    """The happy path: annotated tranche quantities arrive on the Node as
    plain floats in the dataset's canonical order, and the annotated
    original survives on raw — same contract as every other quantity."""
    data = _with_tranches(raw, "japan", "lng", GOOD_TRANCHES)
    w = write_and_load(tmp_path, data)
    ts = w.node("japan").tranches["lng"]
    assert [t["label"] for t in ts] == ["captive core", "switchable"]
    assert ts[0]["share"] == 0.3 and isinstance(ts[0]["share"], float)
    assert ts[0]["value"] == 900.0 and isinstance(ts[0]["value"], float)
    assert "lng" not in w.node("saudi_arabia").tranches, (
        "a commodity without a tranche block stays untranched (Saudi "
        "carries the M19.5 global crude structure, but no LNG tranches)")


def test_tranche_shares_must_sum_to_one(tmp_path, raw):
    bad = copy.deepcopy(GOOD_TRANCHES)
    bad[1]["share"]["value"] = 0.6
    data = _with_tranches(raw, "japan", "lng", bad)
    expect_refusal(tmp_path, data, "shares sum to", "partition")


def test_tranche_values_must_strictly_descend(tmp_path, raw):
    bad = copy.deepcopy(GOOD_TRANCHES)
    bad[1]["value"]["value"] = 900.0
    data = _with_tranches(raw, "japan", "lng", bad)
    expect_refusal(tmp_path, data, "DESCENDING", "canonical")


def test_tranche_values_must_be_positive(tmp_path, raw):
    bad = copy.deepcopy(GOOD_TRANCHES)
    bad[1]["value"]["value"] = 0.0
    data = _with_tranches(raw, "japan", "lng", bad)
    expect_refusal(tmp_path, data, "must be positive")


def test_tranches_on_zero_demand_are_refused(tmp_path, raw):
    """A value structure on demand that does not exist is a contradiction
    in the dataset, not a modelling choice."""
    data = _with_tranches(raw, "saudi_arabia", "lng", GOOD_TRANCHES)
    node = next(n for n in data["nodes"] if n["id"] == "saudi_arabia")
    node["consumption"]["lng"] = {"value": 0.0, "src": "test"}
    expect_refusal(tmp_path, data, "consumes no", "tranches")


def test_tranche_labels_are_required_and_unique(tmp_path, raw):
    bad = copy.deepcopy(GOOD_TRANCHES)
    bad[1]["label"] = "captive core"
    data = _with_tranches(raw, "japan", "lng", bad)
    expect_refusal(tmp_path, data, "duplicate label")
