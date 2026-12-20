extends Node3D
class_name BuildPiece

@export var piece_id := "wall_basic_01"
@export var grid_position := Vector3i.ZERO
var quarter_turns := 0

func rotate_clockwise() -> void:
    quarter_turns = (quarter_turns + 1) % 4
    rotation.y = deg_to_rad(90.0 * quarter_turns)
