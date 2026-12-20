extends RefCounted
class_name RoomDetector

# floors: Array[Vector3i]; walls: Dictionary[canonical edge string, bool]
# doors: Dictionary[canonical edge string, bool open]
# Returns deterministic room records. Grid-only prototype; not a navmesh.
func detect_rooms(floors: Array[Vector3i], blocked_edges: Dictionary = {},
        doors: Dictionary = {}, placed_objects: Dictionary = {}) -> Array[Dictionary]:
    var unseen := {}
    for cell in floors:
        unseen[cell] = true
    var result: Array[Dictionary] = []
    while not unseen.is_empty():
        var seed: Vector3i = Vector3i.ZERO
        var first_seed := true
        for candidate in unseen.keys():
            if first_seed or candidate.x < seed.x or (candidate.x == seed.x and candidate.y < seed.y) or (candidate.x == seed.x and candidate.y == seed.y and candidate.z < seed.z):
                seed = candidate
                first_seed = false
        var queue: Array[Vector3i] = [seed]
        unseen.erase(seed)
        var cells: Array[Vector3i] = []
        var head := 0
        while head < queue.size():
            var cell := queue[head]
            head += 1
            cells.append(cell)
            for next in [cell + Vector3i.RIGHT, cell + Vector3i.LEFT,
                    cell + Vector3i(0,0,1), cell + Vector3i(0,0,-1)]:
                if not unseen.has(next):
                    continue
                var edge := _edge_key(cell, next)
                var blocked := blocked_edges.has(edge)
                if doors.has(edge):
                    blocked = not bool(doors[edge])
                if not blocked:
                    unseen.erase(next)
                    queue.append(next)
        cells.sort_custom(func(a: Vector3i, b: Vector3i):
            if a.x != b.x: return a.x < b.x
            if a.y != b.y: return a.y < b.y
            return a.z < b.z)
        var min_x := cells[0].x
        var max_x := cells[0].x
        var min_z := cells[0].z
        var max_z := cells[0].z
        for c in cells:
            min_x = mini(min_x, c.x); max_x = maxi(max_x, c.x)
            min_z = mini(min_z, c.z); max_z = maxi(max_z, c.z)
        result.append({
            "room_id": "room_%d_%d_%d" % [cells[0].x, cells[0].y, cells[0].z],
            "floor": cells[0].y, "cells": cells, "area": cells.size(),
            "bounds": Vector4i(min_x, min_z, max_x, max_z),
            "category": _classify(cells, placed_objects),
            "activities": _activities(cells, placed_objects)
        })
    result.sort_custom(func(a, b): return a.room_id < b.room_id)
    return result

func _edge_key(a: Vector3i, b: Vector3i) -> String:
    var first := a; var second := b
    if str(first) > str(second):
        first = b; second = a
    return str(first) + "|" + str(second)

func _classify(cells: Array[Vector3i], objects: Dictionary) -> String:
    var counts := {}
    for cell in cells:
        for kind in objects.get(cell, []):
            counts[kind] = counts.get(kind, 0) + 1
    var rules := {"living_room":["sofa","television","coffee_table"],
        "bedroom":["bed","wardrobe","nightstand"],
        "kitchen":["stove","fridge","sink","counter"],
        "playroom":["toy_box","game_table","arcade"],
        "workshop":["workbench","tool_rack","laboratory"],
        "garden":["plant","garden_bed","tree"]}
    var winner := "room"; var best := 0
    for category in rules:
        var score := 0
        for signal_kind in rules[category]:
            score += counts.get(signal_kind, 0)
        if score > best:
            best = score; winner = category
    return winner

func _activities(cells: Array[Vector3i], objects: Dictionary) -> Array[String]:
    var map := {"sofa":"sit","chair":"sit","computer":"use_computer",
        "stove":"cook","plant":"garden","garden_bed":"garden",
        "arcade":"play_arcade","workbench":"craft","bed":"rest"}
    var found := {}
    for cell in cells:
        for kind in objects.get(cell, []):
            if map.has(kind): found[map[kind]] = true
    var output: Array[String] = []
    for activity in found: output.append(activity)
    output.sort()
    return output
