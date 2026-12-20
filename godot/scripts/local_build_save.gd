extends Node
class_name LocalBuildSave

const SAVE_PATH := "user://mon_univers_build.json"
const TEMP_PATH := "user://mon_univers_build.tmp"
const SCHEMA_VERSION := 4
const KNOWN_PIECES := ["wall", "floor", "door", "window", "furniture", "block", "wall_door", "wall_window", "stair", "roof_flat", "roof_slope", "balcony_floor", "railing"]
const GRID_LIMIT := 64
const CELL_SIZE := 2.0

func _item_from_node(piece: Node3D) -> Dictionary:
    var grid: Vector3i = piece.get_meta("grid_position", Vector3i.ZERO)
    var turns: int = posmod(int(piece.get_meta("quarter_turns", 0)), 4)
    var scale := piece.scale
    return {"pieceId": str(piece.get_meta("piece_id", "")),
        "gridPosition": [grid.x, grid.y, grid.z],
        "scaleMultiplier": [scale.x, scale.y, scale.z], "quarterTurns": turns}

func save_build(pieces: Array[Node3D], cell_size: float = CELL_SIZE) -> Error:
    var items: Array[Dictionary] = []
    for piece in pieces:
        if is_instance_valid(piece):
            var item := _item_from_node(piece)
            if not _valid_item(item): return ERR_INVALID_DATA
            items.append(item)
    var payload := {"schemaVersion": SCHEMA_VERSION, "cellSize": cell_size, "items": items}
    var file := FileAccess.open(TEMP_PATH, FileAccess.WRITE)
    if file == null: return FileAccess.get_open_error()
    file.store_string(JSON.stringify(payload, "  "))
    file.flush()
    file.close()
    var absolute_temp := ProjectSettings.globalize_path(TEMP_PATH)
    var absolute_save := ProjectSettings.globalize_path(SAVE_PATH)
    if FileAccess.file_exists(SAVE_PATH): DirAccess.remove_absolute(absolute_save)
    return DirAccess.rename_absolute(absolute_temp, absolute_save)

func _valid_item(item: Dictionary) -> bool:
    if not item.has("pieceId") or not KNOWN_PIECES.has(str(item.pieceId)): return false
    if not item.has("quarterTurns") or int(item.quarterTurns) < 0 or int(item.quarterTurns) > 3: return false
    if not item.has("gridPosition") or not item.gridPosition is Array or item.gridPosition.size() != 3: return false
    if not item.has("scaleMultiplier") or not item.scaleMultiplier is Array or item.scaleMultiplier.size() != 3: return false
    for value in item.gridPosition:
        if not value is int or abs(value) > GRID_LIMIT: return false
    for value in item.scaleMultiplier:
        if not (value is int or value is float) or float(value) <= 0.0: return false
    return true

func load_build() -> Dictionary:
    var empty := {"schemaVersion": SCHEMA_VERSION, "cellSize": CELL_SIZE, "items": []}
    if not FileAccess.file_exists(SAVE_PATH): return empty
    var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
    if file == null: return empty
    var parser := JSON.new()
    if parser.parse(file.get_as_text()) != OK: return empty
    var data = parser.data
    if not data is Dictionary: return empty
    return normalize_save(data)

func normalize_save(data: Dictionary) -> Dictionary:
    var version := int(data.get("schemaVersion", 1))
    var size := float(data.get("cellSize", CELL_SIZE))
    if size <= 0.0: size = CELL_SIZE
    var normalized: Array[Dictionary] = []
    for raw in data.get("items", []):
        if not raw is Dictionary: continue
        var item: Dictionary = {}
        var piece_id := str(raw.get("pieceId", raw.get("piece_id", "block")))
        var grid: Array = []
        var turns := posmod(int(raw.get("quarterTurns", raw.get("quarter_turns", 0))), 4)
        if version == 1:
            var pos = raw.get("position", [0,0,0])
            if not pos is Array or pos.size() != 3: continue
            grid = [roundi(float(pos[0])/size),roundi(float(pos[1])/size),roundi(float(pos[2])/size)]
        else:
            var coords = raw.get("gridPosition", [])
            if not coords is Array or coords.size() != 3: continue
            grid = [int(coords[0]),int(coords[1]),int(coords[2])]
        # v1/v2 had no scale. v3 used worldScale for a root transform;
        # [1,1,1] is neutral and remains neutral, never catalogue dimensions.
        var scale = raw.get("scaleMultiplier", [1.0,1.0,1.0])
        if version < 3: scale = [1.0,1.0,1.0]
        # Legacy Unity v3 used worldScale for the root transform, not catalogue size.
        # Match Unity migration: ignore that legacy root scale. Godot v3 scaleMultiplier
        # is already the canonical per-piece multiplier and is preserved.
        if version == 3 and raw.has("worldScale"): scale = [1.0,1.0,1.0]
        if not scale is Array or scale.size() != 3: scale = [1.0,1.0,1.0]
        item = {"pieceId":piece_id,"gridPosition":grid,
            "scaleMultiplier":[float(scale[0]),float(scale[1]),float(scale[2])],
            "quarterTurns":turns}
        if _valid_item(item): normalized.append(item)
    return {"schemaVersion":SCHEMA_VERSION,"cellSize":size,"items":normalized}

func restore_build(data: Dictionary, parent: Node3D) -> Array[Node3D]:
    for child in parent.get_children():
        if child is Node3D and child.has_meta("generated_build_piece"): child.queue_free()
    var restored: Array[Node3D] = []
    for item in data.get("items", []):
        var grid := Vector3i(int(item.gridPosition[0]), int(item.gridPosition[1]), int(item.gridPosition[2]))
        var piece := ModularPieceFactory.create(str(item.pieceId), grid, int(item.quarterTurns), float(data.get("cellSize", CELL_SIZE)))
        piece.scale = Vector3(item.scaleMultiplier[0], item.scaleMultiplier[1], item.scaleMultiplier[2])
        parent.add_child(piece)
        restored.append(piece)
    return restored
