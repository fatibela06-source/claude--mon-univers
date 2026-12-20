import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT/"assets/shared/catalog/build_catalog_v3.json").read_text())

def test_shared_catalogue_contains_all_engine_piece_ids():
    # Both engines consume this canonical catalogue; engine-level smoke/EditMode
    # tests separately execute each factory against these IDs.
    ids = set(CATALOG["pieces"])
    assert {"wall","floor","door","window","furniture","block"} <= ids
    assert {"wall_door","wall_window","stair","roof_flat","roof_slope",
            "balcony_floor","railing"} <= ids

def test_catalogue_declares_one_rotation_contract():
    assert CATALOG["rotationConvention"] == "positive_y_quarter_turn_engine_native"
