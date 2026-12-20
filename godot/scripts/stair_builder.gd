extends Node3D
class_name StairBuilder

@export_range(4, 16, 1) var step_count := 8
@export var width := 1.8
@export var total_rise := 2.6
@export var total_run := 3.2
@export var material_color := Color("a67c52")

func _ready() -> void:
    build()

func build() -> void:
    for child in get_children():
        child.queue_free()
    var rise := total_rise / float(step_count)
    var run := total_run / float(step_count)
    for i in range(step_count):
        var step := StaticBody3D.new()
        step.name = "Step_%02d" % i
        var mesh := MeshInstance3D.new()
        var box := BoxMesh.new()
        box.size = Vector3(width, rise, run)
        mesh.mesh = box
        mesh.position = Vector3(0, rise * (float(i) + 0.5), run * (float(i) + 0.5))
        var mat := StandardMaterial3D.new()
        mat.albedo_color = material_color
        mesh.material_override = mat
        step.add_child(mesh)
        var collision := CollisionShape3D.new()
        var shape := BoxShape3D.new()
        shape.size = box.size
        collision.shape = shape
        collision.position = mesh.position
        step.add_child(collision)
        add_child(step)
