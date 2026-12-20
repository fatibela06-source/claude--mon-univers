import json
from pathlib import Path
from core.grid_rotation import rotate_y_quarters

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
EXPECTED = [(1,0,0),(0,0,-1),(-1,0,0),(0,0,1)]

def test_rotation_vector_contract_all_quarter_turns():
    assert [rotate_y_quarters(i) for i in range(4)] == EXPECTED

def test_rotation_preserves_vertical_axis():
    assert rotate_y_quarters(1, (0,1,0)) == (0,1,0)

def test_save_v3_fixture_shape_and_known_catalogue_id():
    save = json.loads((FIX/"build_save_v3.json").read_text())
    catalog = json.loads((ROOT/"assets/shared/catalog/build_catalog_v3.json").read_text())
    assert save["schemaVersion"] == 3
    assert save["cellSize"] == catalog["cellSize"]
    for item in save["items"]:
        assert item["pieceId"] in catalog["pieces"]
        assert len(item["gridPosition"]) == 3
        assert len(item["worldScale"]) == 3
