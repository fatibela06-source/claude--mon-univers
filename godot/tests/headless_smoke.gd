extends SceneTree

var failures: Array[String] = []
var signal_count := 0

func _initialize() -> void:
    # Garde-fou : une erreur de script dans _run() ne doit jamais laisser la CI bloquée.
    create_timer(60.0).timeout.connect(func() -> void:
        push_error("SMOKE FAIL: watchdog 60 s (le test ne s'est pas terminé)")
        quit(1))
    call_deferred("_run")

func _check(condition: bool, message: String) -> void:
    if not condition:
        failures.append(message)
        push_error("SMOKE FAIL: " + message)

func _on_door_state_changed(_is_open: bool) -> void:
    signal_count += 1

func _run() -> void:
    var script_paths := [
        "res://scripts/architectural_build_system.gd",
        "res://scripts/room_detector.gd",
        "res://scripts/interaction_system.gd",
        "res://scripts/interactive_door.gd",
        "res://scripts/local_build_save.gd",
        "res://scripts/modular_piece_factory.gd",
        "res://scripts/prototype.gd"
    ]
    for script_path in script_paths:
        _check(load(script_path) != null, "Script failed to load: " + script_path)

    var build_system = load("res://scripts/architectural_build_system.gd")
    _check(build_system != null, "ArchitecturalBuildSystem did not load")
    if build_system == null:
        _finish()
        return

    var catalog: Dictionary = build_system.load_catalog()
    _check(catalog.get("schemaVersion", 0) == 4, "Godot must load catalog v4")
    var factory_piece = build_system.create_piece("wall_door", Vector3i(1,0,2), 1)
    _check(factory_piece != null, "Godot factory must instantiate wall_door from shared catalog")
    if factory_piece != null:
        var rotated_right: Vector3 = factory_piece.transform.basis * Vector3.RIGHT
        _check(rotated_right.distance_to(Vector3(0,0,-1)) < 0.001,
            "Godot factory rotation must map +X to -Z for one quarter turn")
        factory_piece.free()
    var clockwise_angle: float = build_system.rotate_quarter_turn_positive_y(1)
    _check(abs(clockwise_angle - PI/2.0) < 0.0001, "Godot quarter-turn must be positive Y")

    var stale_save := ProjectSettings.globalize_path("user://mon_univers_build.json")
    if FileAccess.file_exists("user://mon_univers_build.json"):
        DirAccess.remove_absolute(stale_save)

    var packed_scene: PackedScene = load("res://scenes/main.tscn")
    _check(packed_scene != null, "Main scene must load")
    if packed_scene == null:
        _finish()
        return

    var instance = packed_scene.instantiate()
    root.add_child(instance)
    await process_frame

    _check(instance.get_node_or_null("CameraRig") != null, "Camera rig must be a scene sibling")
    _check(instance.get_node_or_null("Avatar/CameraRig") == null, "Camera must not be parented to avatar")
    _check(instance.iso_camera.get_parent() == instance, "Isometric camera must be independent")
    var door = instance.get_node_or_null("LivingRoom/InteractiveDoor")
    var sofa = instance.get_node_or_null("LivingRoom/Sofa")
    var avatar = instance.get_node_or_null("Avatar")
    _check(door != null, "Interactive door missing")
    _check(sofa != null, "Sofa missing")
    _check(avatar != null, "Avatar missing")

    if door != null:
        signal_count = 0
        door.door_state_changed.connect(_on_door_state_changed)
        door.interact()
        _check(door.can_pass(), "Door should become passable after opening")
        _check(instance.door_edge_open, "Door state must update room connectivity")
        _check(signal_count == 1, "Door state signal must emit exactly once")

    var detector = load("res://scripts/room_detector.gd").new()
    var cells: Array[Vector3i] = [Vector3i(0,0,0), Vector3i(1,0,0)]
    var edge := str(cells[0]) + "|" + str(cells[1])
    var closed = detector.detect_rooms(cells, {}, {edge:false}, {cells[0]:["sofa"]})
    var opened = detector.detect_rooms(cells, {}, {edge:true}, {cells[0]:["sofa"]})
    _check(closed.size() == 2, "Closed door should split room connectivity")
    _check(opened.size() == 1, "Open door should connect room cells")
    if opened.size() == 1:
        _check(opened[0].category == "living_room", "Sofa should classify room as living room")

    if avatar != null and sofa != null:
        avatar.global_position = sofa.global_position + Vector3(0, 0, 1.0)
        instance.call("_toggle_sit")
        _check(instance.sitting, "Nearby avatar should be able to sit on the sofa")
        _check(instance.avatar_collision.disabled, "Avatar collider must be disabled while seated")
        var seated_position: Vector3 = avatar.global_position
        avatar.velocity = Vector3(4,0,0)
        instance.call("_physics_process", 0.016)
        _check(avatar.global_position.distance_to(seated_position) < 0.001, "Seated avatar must not move")
        instance.call("_toggle_sit")
        _check(not instance.sitting, "Avatar should be able to stand up")
        _check(not instance.avatar_collision.disabled, "Avatar collider must be restored after standing")

    instance.call("_toggle_build_mode")
    instance.call("_place_from_camera")
    _check(instance.placed_pieces.size() == 1, "Build mode should place one piece")
    if instance.placed_pieces.size() == 1:
        var placed: Node3D = instance.placed_pieces[0]
        var placed_grid: Vector3i = placed.get_meta("grid_position", Vector3i(99, 99, 99))
        _check(placed_grid.y == 0, "Piece aimed at a floor/wall base must be placed on ground level, got y=%d" % placed_grid.y)
        _check(abs(placed.position.y - 0.0) < 0.001, "Piece origin must be its base at ground level")
        var half_height: float = placed.get_child(0).position.y
        _check(half_height > 0.5, "Piece mesh must rest above its base origin (half height offset)")
    instance.call("_undo_build")
    _check(instance.placed_pieces.is_empty(), "Undo should remove the placed piece")
    instance.call("_redo_build")
    _check(instance.placed_pieces.size() == 1, "Redo should restore the placed piece")
    instance.call("_save_build")
    instance.call("_load_build")
    _check(instance.placed_pieces.size() == 1, "Save/load should restore the placed piece")
    instance.call("_toggle_camera_mode")
    _check(instance.iso_camera.current, "Isometric camera should become active")
    instance.call("_toggle_camera_mode")
    _check(instance.camera.current, "Third-person camera should become active again")

    instance.queue_free()
    await process_frame
    _finish()

func _finish() -> void:
    if failures.is_empty():
        print("MON UNIVERS Godot vertical slice smoke test: PASS")
        quit(0)
    else:
        push_error("MON UNIVERS Godot vertical slice smoke test: %d failure(s)" % failures.size())
        for failure in failures:
            push_error(" - " + failure)
        quit(1)
