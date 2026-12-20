from tools.check_engine_log import analyze

NOISE = 'ERROR: Parameter "m" is null.\n   at: mesh_get_surface_count (servers/rendering/dummy/storage/mesh_storage.h:120)\n'


def test_dummy_renderer_noise_is_ignored_but_pass_marker_required():
    assert analyze(NOISE + "MON UNIVERS Godot vertical slice smoke test: PASS\n", "smoke test: PASS") == []
    assert analyze(NOISE, "smoke test: PASS")  # pas de marqueur => échec


def test_parse_error_with_exit_code_zero_is_caught():
    """Régression CI 2026-12-20 : Godot a sorti 0 malgré 'Cannot infer the type of delta'."""
    log = ("SCRIPT ERROR: Parse Error: Cannot infer the type of \"delta\" variable\n"
           "          at: GDScript::reload (res://scripts/prototype.gd:452)\n"
           "ERROR: Failed to load script \"res://scripts/prototype.gd\" with error \"Parse error\".\n")
    assert len(analyze(log)) == 2


def test_real_engine_errors_and_smoke_failures_are_caught():
    assert analyze("ERROR: Node not inside tree. Use look_at_from_position() instead.\n")
    assert analyze("ERROR: SMOKE FAIL: Door should open\n")
    assert analyze("Godot Engine v4.3\nGodot canonical save fixture contract: PASS\n", "contract: PASS") == []
