extends RefCounted
class_name ArchitecturalBuildSystem

const CATALOG_PATH := "res://assets/shared/catalog/build_catalog_v3.json"
const CELL_SIZE := 2.0
const MIN_GRID := Vector3i(-12, 0, -12)
const MAX_GRID := Vector3i(12, 8, 12)

static func load_catalog() -> Dictionary:
    var file := FileAccess.open(CATALOG_PATH, FileAccess.READ)
    if file == null:
        push_error("MON UNIVERS: catalogue v4 introuvable")
        return {}
    var parsed = JSON.parse_string(file.get_as_text())
    return parsed if parsed is Dictionary and int(parsed.get("schemaVersion", 0)) == 4 else {}

static func in_bounds(g: Vector3i) -> bool:
    return g.x >= MIN_GRID.x and g.x <= MAX_GRID.x and g.y >= MIN_GRID.y and g.y <= MAX_GRID.y and g.z >= MIN_GRID.z and g.z <= MAX_GRID.z

static func world_position(g: Vector3i) -> Vector3:
    return Vector3(g) * CELL_SIZE

static func rotate_quarter_turn_positive_y(turns: int) -> float:
    return deg_to_rad(90.0 * posmod(turns, 4))

# A door/window is represented by a wall variant with an integrated opening.
# It is not placed as a floating detail on top of a solid wall.
static func create_piece(piece_id: String, grid: Vector3i, turns: int) -> Node3D:
    var catalog := load_catalog()
    var pieces: Dictionary = catalog.get("pieces", {})
    if not pieces.has(piece_id) or not in_bounds(grid):
        return null
    var def: Dictionary = pieces[piece_id]
    var size := Vector3(def.size[0], def.size[1], def.size[2])
    var root := Node3D.new()
    root.name = "Build_" + piece_id
    root.set_meta("piece_id", piece_id)
    root.set_meta("grid_position", grid)
    root.set_meta("quarter_turns", posmod(turns, 4))
    root.position = world_position(grid) + Vector3(0.0, size.y * 0.5, 0.0)
    root.rotation.y = rotate_quarter_turn_positive_y(turns)

    if piece_id == "wall_door":
        _add_box(root, Vector3(size.x, 0.35, size.z), Vector3(0, size.y/2.0-0.175, 0), Color("d9b99b"))
        _add_box(root, Vector3(0.5, size.y-0.35, size.z), Vector3(-0.75, -0.175, 0), Color("d9b99b"))
        _add_box(root, Vector3(0.5, size.y-0.35, size.z), Vector3(0.75, -0.175, 0), Color("d9b99b"))
    elif piece_id == "wall_window":
        _add_box(root, Vector3(size.x, 0.65, size.z), Vector3(0, -0.975, 0), Color("d9b99b"))
        _add_box(root, Vector3(size.x, 0.65, size.z), Vector3(0, 0.975, 0), Color("d9b99b"))
        _add_box(root, Vector3(0.4, 1.3, size.z), Vector3(-0.8, 0, 0), Color("d9b99b"))
        _add_box(root, Vector3(0.4, 1.3, size.z), Vector3(0.8, 0, 0), Color("d9b99b"))
        _add_box(root, Vector3(1.2, 0.06, size.z*0.7), Vector3(0, 0, 0), Color("8dc8df"))
    else:
        var color := Color("d9b99b")
        match piece_id:
            "floor": color = Color("b98d65")
            "stair": color = Color("a67c52")
            "furniture": color = Color("d19a57")
            "door": color = Color("80543e")
            "window": color = Color("8dc8df")
            "block": color = Color("e8c77c")
        _add_box(root, size, Vector3.ZERO, color)
    return root

static func _add_box(parent: Node3D, size: Vector3, offset: Vector3, color: Color) -> void:
    var mesh := BoxMesh.new()
    mesh.size = size
    var visual := MeshInstance3D.new()
    visual.mesh = mesh
    visual.position = offset
    var mat := StandardMaterial3D.new()
    mat.albedo_color = color
    mat.roughness = 0.82
    visual.material_override = mat
    parent.add_child(visual)
    var body := StaticBody3D.new()
    var collision := CollisionShape3D.new()
    var shape := BoxShape3D.new()
    shape.size = size
    collision.shape = shape
    collision.position = offset
    body.add_child(collision)
    parent.add_child(body)
