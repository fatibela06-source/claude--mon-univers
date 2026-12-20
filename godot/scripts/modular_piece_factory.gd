extends RefCounted
class_name ModularPieceFactory

const DEFINITIONS := {
    "wall": {"size": Vector3(2.0, 2.6, 0.25), "color": Color("d9b99b"), "label": "Mur"},
    "floor": {"size": Vector3(2.0, 0.18, 2.0), "color": Color("b98d65"), "label": "Plancher"},
    "door": {"size": Vector3(1.0, 2.2, 0.18), "color": Color("80543e"), "label": "Porte"},
    "window": {"size": Vector3(1.2, 1.1, 0.16), "color": Color("8dc8df"), "label": "Fenêtre"},
    "furniture": {"size": Vector3(1.2, 0.8, 0.8), "color": Color("d19a57"), "label": "Meuble"},
    "block": {"size": Vector3(2.0, 1.0, 2.0), "color": Color("e8c77c"), "label": "Bloc"},
    "wall_door": {"size": Vector3(2.0, 2.6, 0.25), "color": Color("d9b99b"), "label": "Mur avec porte"},
    "wall_window": {"size": Vector3(2.0, 2.6, 0.25), "color": Color("d9b99b"), "label": "Mur avec fenêtre"},
    "stair": {"size": Vector3(2.0, 2.6, 3.2), "color": Color("a67c52"), "label": "Escalier"},
    "roof_flat": {"size": Vector3(2.0, 0.25, 2.0), "color": Color("707780"), "label": "Toit plat"},
    "roof_slope": {"size": Vector3(2.0, 1.0, 2.0), "color": Color("8b6250"), "label": "Toit incliné"},
    "balcony_floor": {"size": Vector3(2.0, 0.18, 2.0), "color": Color("b98d65"), "label": "Balcon"},
    "railing": {"size": Vector3(2.0, 1.0, 0.12), "color": Color("d8d8d8"), "label": "Garde-corps"}
}

static func known_ids() -> Array[String]:
    var ids: Array[String] = []
    for key in DEFINITIONS.keys(): ids.append(str(key))
    return ids

static func definition(piece_id: String) -> Dictionary:
    return DEFINITIONS.get(piece_id, DEFINITIONS["block"])

static func create(piece_id: String, grid_pos: Vector3i, turns: int, cell_size: float = 2.0) -> Node3D:
    var def: Dictionary = definition(piece_id)
    var root := Node3D.new()
    root.name = str(def.label)
    root.set_meta("piece_id", piece_id)
    root.set_meta("grid_position", grid_pos)
    root.set_meta("quarter_turns", posmod(turns, 4))
    root.set_meta("generated_build_piece", true)
    root.position = Vector3(grid_pos) * cell_size
    root.rotation.y = deg_to_rad(90.0 * posmod(turns, 4))
    var mesh := BoxMesh.new()
    mesh.size = def.size
    var instance := MeshInstance3D.new()
    instance.mesh = mesh
    # L'origine d'une pièce est sa base : la pièce repose sur le sol de sa cellule.
    instance.position = Vector3(0.0, def.size.y * 0.5, 0.0)
    var material := StandardMaterial3D.new()
    material.albedo_color = def.color
    material.roughness = 0.82
    instance.material_override = material
    root.add_child(instance)
    var body := StaticBody3D.new()
    var collision := CollisionShape3D.new()
    var shape := BoxShape3D.new()
    shape.size = def.size
    collision.shape = shape
    body.position = Vector3(0.0, def.size.y * 0.5, 0.0)
    body.add_child(collision)
    root.add_child(body)
    return root
