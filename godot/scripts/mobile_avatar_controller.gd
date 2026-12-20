extends CharacterBody3D
class_name MobileAvatarController

@export var move_speed := 4.0
@export var turn_speed := 10.0
@export var camera_basis: Node3D
var move_input := Vector2.ZERO # x=strafe, y=forward (positive y advances).
@export var gravity := 18.0

func _physics_process(delta: float) -> void:
    var basis_node := camera_basis if is_instance_valid(camera_basis) else self
    var forward := -basis_node.global_transform.basis.z
    var right := basis_node.global_transform.basis.x
    forward.y = 0.0
    right.y = 0.0
    forward = forward.normalized()
    right = right.normalized()
    var direction := (right * move_input.x + forward * move_input.y).limit_length(1.0)
    velocity.x = direction.x * move_speed
    velocity.z = direction.z * move_speed
    if not is_on_floor():
        velocity.y -= gravity * delta
    else:
        velocity.y = -0.1
    move_and_slide()
    if direction.length_squared() > 0.01:
        var target_yaw := atan2(-direction.x, -direction.z)
        rotation.y = lerp_angle(rotation.y, target_yaw, turn_speed * delta)
