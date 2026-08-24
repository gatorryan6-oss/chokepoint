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
def test_total_liquids_mismatch_is_warned_not_hidden():
    """The crude-vs-total-liquids measure mismatch is deliberate and
    documented, so it must surface as a warning naming the nodes — never be
    silently swallowed."""
    w = load(WORLD_FILE)
    joined = " ".join(w.warnings)
    assert "TOTAL PETROLEUM LIQUIDS" in joined, (
        "the known measure mismatch must be reported by the loader"
    )
    assert "uae" in joined
