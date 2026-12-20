extends Node3D
class_name InteractiveDoor

signal door_state_changed(is_open: bool)

@export var open_angle_degrees := 90.0
@export var animation_seconds := 0.28
var is_open := false
var _closed_rotation := 0.0
var _tween: Tween

func _ready() -> void:
    _closed_rotation = rotation.y

func interact() -> void:
    is_open = not is_open
    door_state_changed.emit(is_open)
    if _tween and _tween.is_running():
        _tween.kill()
    _tween = create_tween()
    var target := _closed_rotation + (deg_to_rad(open_angle_degrees) if is_open else 0.0)
    _tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
    _tween.tween_property(self, "rotation:y", target, animation_seconds)

func can_pass() -> bool:
    return is_open
