extends Node3D

const RoomDetectorScript = preload("res://scripts/room_detector.gd")
const DoorScript = preload("res://scripts/interactive_door.gd")
const InteractionScript = preload("res://scripts/interaction_system.gd")
const BuildFactory = preload("res://scripts/modular_piece_factory.gd")
const SaveScript = preload("res://scripts/local_build_save.gd")

var avatar: CharacterBody3D
var avatar_visual: Node3D
var camera_rig: Node3D
var camera: Camera3D
var iso_camera: Camera3D
var isometric_mode := false
var avatar_collision: CollisionShape3D
var standing_transform := Transform3D.IDENTITY
var build_root: Node3D
var build_mode := false
var selected_piece := "wall"
var quarter_turns := 0
var placed_pieces: Array[Node3D] = []
var undo_stack: Array[Dictionary] = []
var redo_stack: Array[Dictionary] = []
var save_system = SaveScript.new()
var door: InteractiveDoor
var sofa: StaticBody3D
var status_label: Label
var room_label: Label
var move_axis := Vector2.ZERO
var room_detector = RoomDetectorScript.new()
var interaction_system = InteractionScript.new()
var door_edge_open := false
var sitting := false
var yaw := 0.0
var pitch := -0.24
var touch_look_index := -1
var touch_move_index := -1
var touch_move_origin := Vector2.ZERO
var touch_move_radius := 64.0
var previous_touch := Vector2.ZERO

func _ready() -> void:
    _configure_input()
    if save_system.get_parent() == null: add_child(save_system)
    _build_environment()
    _build_room()
    _build_build_root()
    _build_avatar()
    _build_camera()
    _build_ui()
    _refresh_room_detection()
    _load_build()

func _configure_input() -> void:
    _bind_physical_key("ui_left", KEY_A)
    _bind_physical_key("ui_right", KEY_D)
    _bind_physical_key("ui_up", KEY_W)
    _bind_physical_key("ui_down", KEY_S)

func _bind_physical_key(action: StringName, key: Key) -> void:
    if not InputMap.has_action(action): InputMap.add_action(action)
    var key_event := InputEventKey.new()
    key_event.physical_keycode = key
    InputMap.action_add_event(action, key_event)

func _material(color: Color) -> StandardMaterial3D:
    var material := StandardMaterial3D.new()
    material.albedo_color = color
    material.roughness = 0.82
    return material

func _box(parent: Node3D, node_name: String, size: Vector3, pos: Vector3,
        color: Color, collision := true) -> MeshInstance3D:
    var mesh := BoxMesh.new()
    mesh.size = size
    var visual := MeshInstance3D.new()
    visual.name = node_name
    visual.mesh = mesh
    visual.position = pos
    visual.material_override = _material(color)
    parent.add_child(visual)
    if collision:
        var body := StaticBody3D.new()
        body.name = node_name + "Body"
        var shape := CollisionShape3D.new()
        var box_shape := BoxShape3D.new()
        box_shape.size = size
        shape.shape = box_shape
        body.add_child(shape)
        body.position = pos
        parent.add_child(body)
    return visual

func _build_environment() -> void:
    var environment_node := WorldEnvironment.new()
    var environment := Environment.new()
    environment.background_mode = Environment.BG_SKY
    environment.sky = Sky.new()
    environment.sky.sky_material = ProceduralSkyMaterial.new()
    environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.ambient_light_color = Color(0.72, 0.78, 0.86)
    environment.ambient_light_energy = 0.8
    environment_node.environment = environment
    add_child(environment_node)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-48, -30, 0)
    sun.light_energy = 1.2
    add_child(sun)
    # Sol extérieur collisionnable : permet de poser des pièces hors de la maison.
    _box(self, "Ground", Vector3(60.0,0.2,60.0), Vector3(0,-0.12,0), Color("6f9b5b"))

func _build_room() -> void:
    var room := Node3D.new()
    room.name = "LivingRoom"
    add_child(room)
    _box(room, "Floor", Vector3(8.0,0.2,8.0), Vector3(0,-0.1,0), Color("b98d65"))
    # Three solid walls and one wall with a clear doorway opening.
    _box(room, "BackWall", Vector3(8.0,2.8,0.22), Vector3(0,1.3,-4.0), Color("d9b99b"))
    _box(room, "LeftWall", Vector3(0.22,2.8,8.0), Vector3(-4.0,1.3,0), Color("d9b99b"))
    _box(room, "RightWall", Vector3(0.22,2.8,8.0), Vector3(4.0,1.3,0), Color("d9b99b"))
    _box(room, "FrontLeft", Vector3(3.0,2.8,0.22), Vector3(-2.5,1.3,4.0), Color("d9b99b"))
    _box(room, "FrontRight", Vector3(3.0,2.8,0.22), Vector3(2.5,1.3,4.0), Color("d9b99b"))
    _box(room, "DoorLintel", Vector3(2.0,0.35,0.22), Vector3(0,2.52,4.0), Color("d9b99b"))

    door = DoorScript.new() as InteractiveDoor
    door.name = "InteractiveDoor"
    door.position = Vector3(-1.0,0,4.0)
    room.add_child(door)
    _box(door, "DoorPanel", Vector3(1.9,2.2,0.12), Vector3(0.95,1.1,0), Color("80543e"))
    door.door_state_changed.connect(_on_door_state_changed)

    sofa = StaticBody3D.new()
    sofa.name = "Sofa"
    sofa.position = Vector3(0,0,-1.7)
    sofa.set_meta("kind", "sofa")
    room.add_child(sofa)
    _box(sofa, "SofaBase", Vector3(2.4,0.55,0.9), Vector3(0,0.38,0), Color("527d9b"), false)
    _box(sofa, "SofaBack", Vector3(2.4,0.95,0.22), Vector3(0,1.0,-0.34), Color("426b89"), false)
    var sofa_shape := CollisionShape3D.new()
    var sofa_box := BoxShape3D.new()
    sofa_box.size = Vector3(2.4,0.55,0.9)
    sofa_shape.shape = sofa_box
    sofa_shape.position.y = 0.38
    sofa.add_child(sofa_shape)

    # Decorative rug and coffee table make the room legible at a glance.
    _box(room, "Rug", Vector3(3.6,0.035,2.4), Vector3(0,0.025,0.2), Color("a65f4d"), false)
    _box(room, "CoffeeTable", Vector3(1.4,0.12,0.8), Vector3(0,0.48,0.2), Color("6f4b35"))

func _build_avatar() -> void:
    avatar = CharacterBody3D.new()
    avatar.name = "Avatar"
    avatar.position = Vector3(0,0,-0.4)
    var capsule := CollisionShape3D.new()
    var capsule_shape := CapsuleShape3D.new()
    capsule_shape.radius = 0.34
    capsule_shape.height = 1.7
    capsule.shape = capsule_shape
    capsule.position.y = 0.85
    avatar.add_child(capsule)
    avatar_collision = capsule
    avatar_visual = Node3D.new()
    avatar_visual.name = "AvatarVisual"
    avatar.add_child(avatar_visual)
    _box(avatar_visual, "Body", Vector3(0.65,0.85,0.4), Vector3(0,1.0,0), Color("e8a36e"), false)
    var head := MeshInstance3D.new()
    var sphere := SphereMesh.new()
    sphere.radius = 0.32
    sphere.height = 0.64
    head.mesh = sphere
    head.position = Vector3(0,1.68,0)
    head.material_override = _material(Color("dba77e"))
    avatar_visual.add_child(head)
    add_child(avatar)

func _build_camera() -> void:
    # The camera rig is a sibling of the avatar, never a child: avatar yaw cannot rotate the camera.
    camera_rig = Node3D.new()
    camera_rig.name = "CameraRig"
    add_child(camera_rig)
    camera = Camera3D.new()
    camera.position = Vector3(0,3.0,7.0)
    camera.rotation.x = deg_to_rad(-18.0)
    camera.current = true
    camera_rig.add_child(camera)
    iso_camera = Camera3D.new()
    iso_camera.name = "IsometricCamera"
    iso_camera.position = avatar.global_position + Vector3(7.0,9.0,7.0)
    add_child(iso_camera)
    iso_camera.look_at(avatar.global_position + Vector3(0,0.8,0), Vector3.UP)
    camera_rig.global_position = avatar.global_position + Vector3(0,1.5,0)

func _build_ui() -> void:
    var layer := CanvasLayer.new()
    add_child(layer)
    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    root.mouse_filter = Control.MOUSE_FILTER_PASS
    layer.add_child(root)

    var panel := PanelContainer.new()
    panel.anchor_left = 0.02
    panel.anchor_top = 0.025
    panel.anchor_right = 0.62
    panel.anchor_bottom = 0.16
    root.add_child(panel)
    var labels := VBoxContainer.new()
    panel.add_child(labels)
    status_label = Label.new()
    status_label.text = "MON UNIVERS · Salon"
    labels.add_child(status_label)
    room_label = Label.new()
    room_label.text = "Analyse de la pièce…"
    labels.add_child(room_label)

    var actions := GridContainer.new()
    actions.columns = 3
    actions.anchor_left = 0.52
    actions.anchor_right = 0.98
    actions.anchor_top = 0.54
    actions.anchor_bottom = 0.98
    actions.add_theme_constant_override("h_separation", 6)
    actions.add_theme_constant_override("v_separation", 6)
    root.add_child(actions)
    _add_action(actions, "Porte", _toggle_door)
    _add_action(actions, "Canapé", _toggle_sit)
    _add_action(actions, "Construire", _toggle_build_mode)
    _add_action(actions, "Type", _select_next_piece)
    _add_action(actions, "Poser", _place_from_camera)
    _add_action(actions, "Annuler", _undo_build)
    _add_action(actions, "Rétablir", _redo_build)
    _add_action(actions, "Sauver", _save_build)
    _add_action(actions, "Charger", _load_build)
    _add_action(actions, "Caméra", _toggle_camera_mode)

    var move_hint := Label.new()
    move_hint.anchor_left = 0.02
    move_hint.anchor_right = 0.28
    move_hint.anchor_top = 0.78
    move_hint.anchor_bottom = 0.86
    move_hint.text = "Déplacer"
    root.add_child(move_hint)
    var hint := Label.new()
    hint.anchor_left = 0.02
    hint.anchor_right = 0.48
    hint.anchor_top = 0.88
    hint.anchor_bottom = 0.98
    hint.text = "Z/Q/S/D ou flèches : bouger · F : porte · E : canapé · B : construire · R : tourner · C : caméra · Ctrl+Z/Y : annuler/rétablir"
    hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    root.add_child(hint)

func _add_action(parent: Container, caption: String, callback: Callable) -> void:
    var button := Button.new()
    button.text = caption
    button.custom_minimum_size = Vector2(112,44)
    button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    button.pressed.connect(callback)
    parent.add_child(button)

func _build_build_root() -> void:
    build_root = Node3D.new()
    build_root.name = "BuildRoot"
    add_child(build_root)

func _select_next_piece() -> void:
    var ids := BuildFactory.known_ids()
    var index := ids.find(selected_piece)
    selected_piece = ids[(index + 1) % ids.size()]
    status_label.text = "Pièce sélectionnée : " + selected_piece

func _toggle_build_mode() -> void:
    build_mode = not build_mode
    status_label.text = "Mode construction · " + selected_piece if build_mode else "Mode exploration"

func _place_from_camera() -> void:
    var screen := get_viewport().get_visible_rect().size * 0.5
    _place_from_screen(screen)

func _place_from_screen(screen_position: Vector2) -> void:
    if not build_mode: return
    var active_camera := iso_camera if isometric_mode else camera
    var origin := active_camera.project_ray_origin(screen_position)
    var direction := active_camera.project_ray_normal(screen_position)
    var query := PhysicsRayQueryParameters3D.create(origin, origin + direction * 100.0)
    query.exclude = [avatar.get_rid()]
    var hit := get_world_3d().direct_space_state.intersect_ray(query)
    if hit.is_empty():
        status_label.text = "Aucune surface de construction visée"
        return
    # La cellule visée est celle située du côté de la normale de la surface touchée :
    # viser un sol pose au niveau 0, viser le dessus d'un mur empile, viser un flanc place à côté.
    var world: Vector3 = hit.position + hit.normal * 0.5
    var grid := Vector3i(roundi(world.x / 2.0), maxi(0, floori(world.y / 2.0)), roundi(world.z / 2.0))
    var occupied: Dictionary = {}
    for existing in placed_pieces:
        if not is_instance_valid(existing): continue
        var existing_grid: Vector3i = existing.get_meta("grid_position", Vector3i.ZERO)
        var existing_id := str(existing.get_meta("piece_id", "block"))
        var existing_turns := int(existing.get_meta("quarter_turns", 0))
        for cell in PlacementValidator.cells_for(existing_id, existing_grid, existing_turns):
            occupied[cell] = true
    var validation: Dictionary = PlacementValidator.validate(selected_piece, grid, quarter_turns, occupied)
    if not validation.valid:
        status_label.text = "Placement refusé : " + str(validation.reason)
        return
    var piece := BuildFactory.create(selected_piece, grid, quarter_turns, 2.0)
    build_root.add_child(piece)
    placed_pieces.append(piece)
    undo_stack.append({"piece_id":selected_piece,"grid":grid,"turns":quarter_turns})
    redo_stack.clear()
    _save_build()
    status_label.text = "Pièce placée : " + selected_piece

func _undo_build() -> void:
    if undo_stack.is_empty(): return
    var command: Dictionary = undo_stack.pop_back()
    for i in range(placed_pieces.size()-1,-1,-1):
        var piece = placed_pieces[i]
        if is_instance_valid(piece) and piece.get_meta("grid_position", Vector3i.ZERO) == command.grid:
            piece.queue_free()
            placed_pieces.remove_at(i)
            break
    redo_stack.append(command)
    _save_build()

func _redo_build() -> void:
    if redo_stack.is_empty(): return
    var command: Dictionary = redo_stack.pop_back()
    var piece := BuildFactory.create(command.piece_id, command.grid, command.turns, 2.0)
    build_root.add_child(piece)
    placed_pieces.append(piece)
    undo_stack.append(command)
    _save_build()

func _save_build() -> void:
    var err: Error = save_system.save_build(placed_pieces, 2.0)
    if err != OK: status_label.text = "Erreur de sauvegarde : %s" % error_string(err)

func _load_build() -> void:
    if build_root == null: return
    var data: Dictionary = save_system.load_build()
    placed_pieces = save_system.restore_build(data, build_root)
    undo_stack.clear()
    redo_stack.clear()

func _toggle_camera_mode() -> void:
    isometric_mode = not isometric_mode
    camera.current = not isometric_mode
    iso_camera.current = isometric_mode

func _toggle_door() -> void:
    door.interact()

func _on_door_state_changed(open: bool) -> void:
    door_edge_open = open
    status_label.text = "Porte ouverte" if open else "Porte fermée"
    _refresh_room_detection()

func _refresh_room_detection() -> void:
    var floors: Array[Vector3i] = [Vector3i(0,0,0), Vector3i(1,0,0)]
    var edge := _edge_key(floors[0], floors[1])
    var doors := {edge: door_edge_open}
    var objects := {Vector3i(0,0,0): ["sofa"]}
    var rooms: Array[Dictionary] = room_detector.detect_rooms(floors, {}, doors, objects)
    room_label.text = "%d espace(s) détecté(s) · %s" % [rooms.size(), str(rooms[0].get("category", "room"))]

func _edge_key(a: Vector3i, b: Vector3i) -> String:
    var first := a
    var second := b
    if str(first) > str(second):
        first = b
        second = a
    return str(first) + "|" + str(second)

func _toggle_sit() -> void:
    if sitting:
        avatar_collision.disabled = false
        avatar.global_transform = standing_transform
        avatar_visual.position = Vector3.ZERO
        avatar_visual.rotation = Vector3.ZERO
        sitting = false
        status_label.text = "L'avatar s'est levé"
        return

    # Candidate approach points are generated from the sofa's real local geometry.
    var local_approaches := [Vector3(0,0,1.15), Vector3(1.55,0,0), Vector3(-1.55,0,0), Vector3(0,0,-1.25)]
    var approach_cells: Array[Vector3i] = []
    var reachable_cells: Array[Vector3i] = []
    var space := get_world_3d().direct_space_state
    for local_point in local_approaches:
        var world_point: Vector3 = sofa.to_global(local_point)
        var cell := Vector3i(roundi(world_point.x/2.0), 0, roundi(world_point.z/2.0))
        approach_cells.append(cell)
        var distance_ok := avatar.global_position.distance_to(world_point) <= 2.5
        var query := PhysicsRayQueryParameters3D.create(avatar.global_position + Vector3.UP*0.8, world_point + Vector3.UP*0.5)
        query.exclude = [avatar.get_rid(), sofa.get_rid()]
        var clear_path := space.intersect_ray(query).is_empty()
        if distance_ok and clear_path:
            reachable_cells.append(cell)
    var plan: Dictionary = interaction_system.plan({
        "object_id":"sofa", "kind":"sofa", "enabled":true, "capacity":1,
        "anchor":sofa.to_global(Vector3(0,0.62,0.0)),
        "approach_cells":approach_cells
    }, reachable_cells)
    if plan.status != "ready":
        status_label.text = "Approche le canapé sans obstacle pour t'asseoir"
        return

    standing_transform = avatar.global_transform
    var seat_anchor: Vector3 = sofa.to_global(Vector3(0,0.58,0.02))
    avatar_collision.disabled = true
    avatar.global_position = seat_anchor
    avatar.global_rotation = sofa.global_rotation
    avatar_visual.position = Vector3(0,-0.12,0)
    avatar_visual.rotation = Vector3(deg_to_rad(68.0),0,0)
    avatar.velocity = Vector3.ZERO
    sitting = true
    status_label.text = "L'avatar est assis · E pour se lever"

func _unhandled_key_input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode == KEY_F: _toggle_door()
        elif event.keycode == KEY_E: _toggle_sit()
        elif event.keycode == KEY_B: _toggle_build_mode()
        elif event.keycode == KEY_R: quarter_turns = (quarter_turns + 1) % 4
        elif event.keycode == KEY_C: _toggle_camera_mode()
        elif event.keycode == KEY_Z and event.ctrl_pressed: _undo_build()
        elif event.keycode == KEY_Y and event.ctrl_pressed: _redo_build()
        elif event.keycode == KEY_1: selected_piece = "wall"
        elif event.keycode == KEY_2: selected_piece = "floor"
        elif event.keycode == KEY_3: selected_piece = "wall_door"
        elif event.keycode == KEY_4: selected_piece = "block"

func _unhandled_input(event: InputEvent) -> void:
    var viewport_size := get_viewport().get_visible_rect().size
    if event is InputEventScreenTouch:
        if event.pressed and event.position.x < viewport_size.x * 0.38 and event.position.y > viewport_size.y * 0.52:
            touch_move_index = event.index
            touch_move_origin = event.position
            move_axis = Vector2.ZERO
        elif event.pressed and event.position.x >= viewport_size.x * 0.38:
            touch_look_index = event.index
            previous_touch = event.position
        elif not event.pressed:
            if event.index == touch_move_index:
                touch_move_index = -1
                move_axis = Vector2.ZERO
            if event.index == touch_look_index:
                touch_look_index = -1
    elif event is InputEventScreenDrag:
        if event.index == touch_move_index:
            var delta: Vector2 = (event.position - touch_move_origin).limit_length(touch_move_radius)
            move_axis = Vector2(delta.x / touch_move_radius, -delta.y / touch_move_radius)
        elif event.index == touch_look_index:
            yaw -= event.relative.x * 0.006
            pitch = clamp(pitch - event.relative.y * 0.003, -0.55, 0.05)
    elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and build_mode:
        _place_from_screen(event.position)
    elif event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
        yaw -= event.relative.x * 0.006
        pitch = clamp(pitch - event.relative.y * 0.003, -0.55, 0.05)

func _process(delta: float) -> void:
    camera_rig.global_position = camera_rig.global_position.lerp(avatar.global_position + Vector3(0,1.45,0), delta * 8.0)
    if not isometric_mode:
        camera_rig.rotation.y = lerp_angle(camera_rig.rotation.y, yaw, delta * 8.0)
        camera.rotation.x = lerp(camera.rotation.x, pitch, delta * 8.0)
    else:
        iso_camera.global_position = iso_camera.global_position.lerp(avatar.global_position + Vector3(7.0,9.0,7.0), delta*8.0)
        iso_camera.look_at(avatar.global_position + Vector3(0,0.8,0), Vector3.UP)
    var keyboard_input := Input.get_vector("ui_left", "ui_right", "ui_down", "ui_up")
    if keyboard_input.length() > 0.05:
        move_axis = keyboard_input
    elif touch_move_index == -1:
        move_axis = Vector2.ZERO

func _physics_process(delta: float) -> void:
    if sitting:
        avatar.velocity = Vector3.ZERO
        return
    var active_camera := iso_camera if isometric_mode else camera
    var basis := active_camera.global_transform.basis
    var forward := -basis.z
    var right := basis.x
    forward.y = 0.0
    right.y = 0.0
    var direction := (right.normalized() * move_axis.x + forward.normalized() * move_axis.y).limit_length(1.0)
    avatar.velocity.x = direction.x * 4.5
    avatar.velocity.z = direction.z * 4.5
    if not avatar.is_on_floor(): avatar.velocity.y -= 20.0 * delta
    else: avatar.velocity.y = -0.1
    avatar.move_and_slide()
    if direction.length() > 0.08 and not sitting:
        avatar.rotation.y = lerp_angle(avatar.rotation.y, atan2(-direction.x,-direction.z), delta * 8.0)
