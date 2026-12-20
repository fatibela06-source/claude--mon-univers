import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_shared_v4_save_fixture_is_canonical_and_roundtrippable_json():
    path = ROOT / "tests/fixtures/canonical_save_v4.json"
    data = json.loads(path.read_text())
    assert data["schemaVersion"] == 4
    assert data["cellSize"] == 2.0
    assert all(set(item) == {"pieceId","gridPosition","scaleMultiplier","quarterTurns"}
               for item in data["items"])
    assert data["items"][0]["gridPosition"] == [1,0,2]
    assert data["items"][1]["scaleMultiplier"] == [1.25,1.0,1.0]

def test_catalog_rotation_label_does_not_claim_shared_clockwise_direction():
    catalog = json.loads((ROOT/"assets/shared/catalog/build_catalog_v3.json").read_text())
    assert catalog["rotationConvention"] == "positive_y_quarter_turn_engine_native"
    assert catalog["coordinateContract"]["unity"].startswith("positive Y")
    assert catalog["coordinateContract"]["godot"].startswith("positive Y")
    assert "convert Z sign" in catalog["coordinateContract"]["crossEngine"]

