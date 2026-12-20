extends RefCounted
class_name PlacementValidator

const CELL_SIZE := 2.0
const MIN_GRID := Vector3i(-12, 0, -12)
const MAX_GRID := Vector3i(12, 8, 12)

static func footprint(piece_id: String, turns: int) -> Vector3i:
    var dims := Vector3i(1, 1, 1)
    match piece_id:
        "wall", "wall_door", "wall_window":
            dims = Vector3i(1, 2, 1)
        "floor", "roof_flat", "roof_slope", "balcony_floor":
            dims = Vector3i(1, 1, 1)
        "stair":
            dims = Vector3i(1, 2, 1)
        "furniture":
            dims = Vector3i(1, 1, 1)
        "railing":
            dims = Vector3i(1, 1, 1)
    if posmod(turns, 2) == 1:
        var tmp := dims.x
        dims.x = dims.z
        dims.z = tmp
    return dims

static func cells_for(piece_id: String, origin: Vector3i, turns: int) -> Array[Vector3i]:
    var dims := footprint(piece_id, turns)
    var cells: Array[Vector3i] = []
    for x in range(dims.x):
        for y in range(dims.y):
            for z in range(dims.z):
                cells.append(origin + Vector3i(x, y, z))
    return cells

static func validate(piece_id: String, origin: Vector3i, turns: int, occupied: Dictionary) -> Dictionary:
    var cells := cells_for(piece_id, origin, turns)
    for cell in cells:
        if cell.x < MIN_GRID.x or cell.x > MAX_GRID.x or cell.y < MIN_GRID.y or cell.y > MAX_GRID.y or cell.z < MIN_GRID.z or cell.z > MAX_GRID.z:
            return {"valid": false, "reason": "outside_bounds", "cell": cell}
        if occupied.has(cell):
            return {"valid": false, "reason": "occupied", "cell": cell}
    return {"valid": true, "reason": "ok", "cells": cells}
