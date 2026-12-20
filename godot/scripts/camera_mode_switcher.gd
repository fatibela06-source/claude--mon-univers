extends Node
class_name CameraModeSwitcher

@export var third_person_camera: Camera3D
@export var isometric_camera: Camera3D
var is_isometric := false

func toggle_mode() -> void:
    set_isometric(not is_isometric)

func set_isometric(enabled: bool) -> void:
    is_isometric = enabled
    if is_instance_valid(third_person_camera):
        third_person_camera.current = not enabled
    if is_instance_valid(isometric_camera):
        isometric_camera.current = enabled
