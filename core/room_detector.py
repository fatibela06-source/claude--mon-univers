"""Deterministic grid-based room detection for MON UNIVERS.

Coordinates are integer (x, floor, z) cells. Walls/doors are represented as
blocked boundaries between two adjacent floor cells. A closed door blocks
connectivity; an open door does not. Room IDs are stable for an unchanged
layout and use the lexicographically smallest cell in each connected region.
"""
from collections import deque
from dataclasses import dataclass, asdict
from typing import Iterable, Mapping

Cell = tuple[int, int, int]
Edge = tuple[Cell, Cell]

def canonical_edge(a: Cell, b: Cell) -> Edge:
    return (a, b) if a <= b else (b, a)

@dataclass(frozen=True)
class Room:
    room_id: str
    floor: int
    cells: tuple[Cell, ...]
    area: int
    bounds: tuple[int, int, int, int]  # min_x, min_z, max_x, max_z
    category: str
    activities: tuple[str, ...]

    def to_dict(self):
        return asdict(self)

class RoomDetector:
    """Find enclosed walkable floor regions; open boundaries connect rooms."""
    CATEGORIES = {
        "living_room": {"sofa", "television", "coffee_table"},
        "bedroom": {"bed", "wardrobe", "nightstand"},
        "kitchen": {"stove", "fridge", "sink", "counter"},
        "playroom": {"toy_box", "game_table", "arcade"},
        "workshop": {"workbench", "tool_rack", "laboratory"},
        "garden": {"plant", "garden_bed", "tree"},
    }
    ACTIVITIES = {
        "sofa": "sit",
        "chair": "sit",
        "computer": "use_computer",
        "stove": "cook",
        "plant": "garden",
        "garden_bed": "garden",
        "arcade": "play_arcade",
        "workbench": "craft",
        "bed": "rest",
    }

    def detect(self, floors: Iterable[Cell], walls: Iterable[Edge] = (),
               doors: Mapping[Edge, bool] | None = None,
               objects: Mapping[Cell, Iterable[str]] | None = None) -> list[Room]:
        floor_cells = set(tuple(c) for c in floors)
        blocked = {canonical_edge(*e) for e in walls}
        doors = doors or {}
        # doors map edge -> is_open. Closed doors are barriers.
        for edge, is_open in doors.items():
            edge = canonical_edge(*edge)
            if not is_open:
                blocked.add(edge)
            else:
                blocked.discard(edge)
        objects = objects or {}
        unseen = set(floor_cells)
        rooms = []
        while unseen:
            seed = min(unseen)
            q = deque([seed])
            unseen.remove(seed)
            region = []
            while q:
                cell = q.popleft()
                region.append(cell)
                x, y, z = cell
                for nxt in ((x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1)):
                    if nxt in unseen and canonical_edge(cell, nxt) not in blocked:
                        unseen.remove(nxt)
                        q.append(nxt)
            region = tuple(sorted(region))
            min_x = min(c[0] for c in region); max_x = max(c[0] for c in region)
            min_z = min(c[2] for c in region); max_z = max(c[2] for c in region)
            kinds = []
            for c in region:
                kinds.extend(objects.get(c, ()))
            counts = {k: kinds.count(k) for k in set(kinds)}
            category = "room"
            best = 0
            for name, signals in self.CATEGORIES.items():
                score = sum(counts.get(s, 0) for s in signals)
                if score > best:
                    category, best = name, score
            activities = tuple(sorted({self.ACTIVITIES[k] for k in kinds if k in self.ACTIVITIES}))
            room_id = f"room_{region[0][0]}_{region[0][1]}_{region[0][2]}"
            rooms.append(Room(room_id, region[0][1], region, len(region),
                              (min_x,min_z,max_x,max_z), category, activities))
        return sorted(rooms, key=lambda r: r.room_id)
