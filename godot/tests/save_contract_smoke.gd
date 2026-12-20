extends SceneTree

func _initialize() -> void:
    var file := FileAccess.open("res://tests/fixtures/canonical_save_v4.json", FileAccess.READ)
    if file == null:
        push_error("Shared canonical save fixture not found")
        quit(1)
        return
    var parsed = JSON.parse_string(file.get_as_text())
    var saver = load("res://scripts/local_build_save.gd").new()
    var normalized: Dictionary = saver.normalize_save(parsed)
    var ok: bool = normalized.schemaVersion == 4 and normalized.cellSize == 2.0
    ok = ok and normalized.items.size() == 2
    if ok:
        ok = normalized.items[0].gridPosition == [1,0,2]
        ok = ok and normalized.items[1].scaleMultiplier == [1.25,1.0,1.0]
    saver.free()
    if not ok:
        push_error("Godot canonical save fixture contract failed")
        quit(1)
    else:
        print("Godot canonical save fixture contract: PASS")
        quit(0)
