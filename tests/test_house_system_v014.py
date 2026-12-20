import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / "assets/shared/catalog/build_catalog_v3.json").read_text())

def test_catalog_has_roof_balcony_and_railing():
    assert {"roof_flat", "roof_slope", "balcony_floor", "railing"} <= set(CAT["pieces"])

def test_door_and_window_are_integrated_wall_variants():
    assert CAT["pieces"]["wall_door"]["kind"] == "structure_opening"
    assert CAT["pieces"]["wall_window"]["kind"] == "structure_opening"
    assert CAT["pieces"]["wall_door"]["size"] == CAT["pieces"]["wall"]["size"]

def test_grid_bounds_and_cell_size():
    assert CAT["cellSize"] == 2.0
    assert CAT["bounds"]["min"] == [-12, 0, -12]
    assert CAT["bounds"]["max"] == [12, 8, 12]
