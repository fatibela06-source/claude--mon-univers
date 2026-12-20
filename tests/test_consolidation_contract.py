import json
from pathlib import Path

import pytest

from core.interaction_system import Interactable, InteractionSystem
from core.room_detector import RoomDetector, canonical_edge

ROOT = Path(__file__).resolve().parents[1]

def test_room_detector_splits_and_merges_with_door_state():
    a, b = (0, 0, 0), (1, 0, 0)
    edge = canonical_edge(a, b)
    detector = RoomDetector()
    closed = detector.detect({a, b}, doors={edge: False})
    opened = detector.detect({a, b}, doors={edge: True})
    assert len(closed) == 2
    assert len(opened) == 1
    assert opened[0].area == 2

def test_room_detector_classifies_room_from_real_object_data():
    floors = {(0,0,0), (1,0,0), (0,0,1)}
    objects = {(0,0,0): ["sofa"], (1,0,0): ["television"]}
    rooms = RoomDetector().detect(floors, objects=objects)
    assert len(rooms) == 1
    assert rooms[0].category == "living_room"
    assert "sit" in rooms[0].activities

def test_interaction_planner_uses_accessible_approach_and_capacity():
    target = Interactable(
        object_id="sofa-01", kind="sofa", anchor=(2.0,0.0,2.0),
        approach_cells=((1,0,2),(2,0,1)), capacity=1
    )
    planner = InteractionSystem()
    plan = planner.plan(target, reachable_cells={(2,0,1)})
    assert plan.status == "ready"
    assert plan.approach_cell == (2,0,1)
    assert plan.activity == "sit"
    blocked = planner.plan(target, reachable_cells={(9,0,9)})
    assert blocked.status == "blocked"
    assert blocked.animation is None
    occupied = planner.plan(target, {(1,0,2)}, {"sofa-01":["other-avatar"]})
    assert occupied.status == "occupied"

def test_interaction_state_machine_requires_ready_plan():
    target = Interactable("sofa-01","sofa",(0,0,0),((0,0,1),))
    planner = InteractionSystem()
    ready = planner.plan(target,{(0,0,1)})
    blocked = planner.plan(target,{(9,0,9)})
    assert planner.next_state("idle", ready) == "approaching"
    assert planner.next_state("approaching", ready) == "interacting"
    assert planner.next_state("interacting", ready) == "idle"
    assert planner.next_state("idle", blocked) == "idle"
    with pytest.raises(ValueError):
        planner.next_state("teleport", ready)

@pytest.mark.parametrize("version", [1,2,3])
def test_historical_save_fixtures_are_valid_json_and_versioned(version):
    data = json.loads((ROOT / f"tests/fixtures/build_save_v{version}.json").read_text())
    assert data["schemaVersion"] == version
    assert isinstance(data["items"], list)
    assert data["items"]

def test_v3_fixture_keeps_unit_scale_as_data_not_a_migration_default():
    data = json.loads((ROOT / "tests/fixtures/build_save_v3.json").read_text())
    item = data["items"][0]
    assert item["worldScale"] == [1.0,1.0,1.0]
    assert item["gridPosition"] == [1,0,2]
    assert data["cellSize"] == 2.0
