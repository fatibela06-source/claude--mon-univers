from core.room_detector import RoomDetector, canonical_edge

def test_two_rooms_separated_by_wall():
    floors = {(0,0,0),(1,0,0),(2,0,0),(3,0,0)}
    wall = canonical_edge((1,0,0),(2,0,0))
    rooms = RoomDetector().detect(floors, walls={wall})
    assert len(rooms) == 2
    assert [r.area for r in rooms] == [2,2]

def test_open_door_connects_rooms_and_closed_door_separates():
    floors = {(0,0,0),(1,0,0)}
    edge = canonical_edge((0,0,0),(1,0,0))
    detector = RoomDetector()
    assert len(detector.detect(floors, doors={edge: True})) == 1
    assert len(detector.detect(floors, doors={edge: False})) == 2

def test_stable_room_id_and_bounds():
    floors = {(2,0,1),(1,0,1),(1,0,2)}
    room = RoomDetector().detect(floors)[0]
    assert room.room_id == "room_1_0_1"
    assert room.bounds == (1,1,2,2)
    assert room.area == 3

def test_categories_and_contextual_activities():
    floors = {(0,0,0),(1,0,0),(0,0,1)}
    objects = {(0,0,0): ["sofa","computer"], (1,0,0): ["television"]}
    room = RoomDetector().detect(floors, objects=objects)[0]
    assert room.category == "living_room"
    assert room.activities == ("sit","use_computer")

def test_floors_are_not_connected_vertically():
    floors = {(0,0,0),(0,1,0)}
    rooms = RoomDetector().detect(floors)
    assert len(rooms) == 2
