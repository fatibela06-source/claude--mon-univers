import json
from pathlib import Path
from core.grid_rotation import rotate_y_quarters

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT/"assets/shared/catalog/build_catalog_v3.json").read_text())

def test_catalog_version_ids_and_dimensions():
    assert CATALOG["schemaVersion"] == 4
    pieces = CATALOG["pieces"]
    required = {"wall","wall_door","wall_window","floor","stair","furniture",
                "door","window","block","roof_flat","roof_slope","balcony_floor","railing"}
    assert required <= set(pieces)
    assert all(len(p["size"]) == 3 and all(v > 0 for v in p["size"]) for p in pieces.values())

def test_openings_are_architectural_wall_variants():
    pieces = CATALOG["pieces"]
    assert pieces["wall_door"]["kind"] == "structure_opening"
    assert pieces["wall_window"]["kind"] == "structure_opening"
    assert pieces["wall_door"]["size"] == pieces["wall"]["size"]
    assert pieces["wall_window"]["size"] == pieces["wall"]["size"]

def test_catalog_rotation_convention_matches_executable_reference():
    assert CATALOG["rotationConvention"] == "positive_y_quarter_turn_engine_native"
    # In the engine world coordinate contract, +90° about Y maps +X to -Z.
    assert rotate_y_quarters(1) == (0,0,-1)
