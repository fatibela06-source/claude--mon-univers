"""Méta-tests : chaque règle statique doit détecter le défaut qui l'a fait naître,
et le dépôt courant doit être sans aucun défaut."""
import json
from pathlib import Path

import pytest

from tools import static_checks as sc

ROOT = Path(__file__).resolve().parents[1]


def gd(text, name="godot/scripts/x.gd"):
    return {f.rule for f in sc.check_gdscript(Path(name), text, root=Path("."))}


def cs(text, name="x.cs"):
    return {f.rule for f in sc.check_csharp(Path(name), text, root=Path("."))}


def test_repository_has_zero_static_findings():
    assert [str(f) for f in sc.run_all(ROOT)] == []


def test_every_declared_rule_has_a_detection_test_below():
    tested = {"GD-001", "GD-002", "GD-003", "GD-004", "GD-005", "GD-006", "GD-007", "GD-008",
              "CS-001", "CS-002", "CS-003", "CS-004", "CS-005", "CS-006", "JSON-001", "JSON-002",
              "DOC-001", "DOC-002", "CORE-NO-TRACKING", "CORE-NO-CHAT"}
    assert set(sc.RULES) == tested


def test_gd001_reserved_word_as_identifier():
    assert "GD-001" in gd("func f():\n\tfor signal in rules:\n\t\tpass\n")
    assert "GD-001" in gd("func f(class: int):\n\tpass\n")
    assert "GD-001" not in gd("func f():\n\tfor item in rules:\n\t\tpass\n")


def test_gd002_duplicate_signal():
    assert "GD-002" in gd("signal changed(a)\nsignal changed(a)\n")
    assert "GD-002" not in gd("signal a\nsignal b\n")


def test_gd003_duplicate_local_var_same_block_only():
    assert "GD-003" in gd("func f():\n    var catalog = 1\n    var catalog = 2\n")
    assert "GD-003" not in gd("func f():\n    for a in x:\n        var v = 1\n    for b in y:\n        var v = 2\n")
    assert "GD-003" not in gd("func f():\n    var a = 1\nfunc g():\n    var a = 2\n")


def test_gd004_duplicate_function():
    assert "GD-004" in gd("func a():\n    pass\nfunc a():\n    pass\n")


def test_gd005_get_vector_axis_order():
    bad = 'func f():\n    var v := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")\n'
    good = 'func f():\n    var v := Input.get_vector("ui_left", "ui_right", "ui_down", "ui_up")\n'
    assert "GD-005" in gd(bad) and "GD-005" not in gd(good)


def test_gd006_physical_zq_keys():
    assert "GD-006" in gd('func f():\n    _bind_physical_key("ui_up", KEY_Z)\n')
    assert "GD-006" not in gd('func f():\n    _bind_physical_key("ui_up", KEY_W)\n')


def test_gd007_assert_in_headless_tests():
    assert "GD-007" in gd("func f():\n    assert(x == 1)\n", name="godot/tests/smoke.gd")
    assert "GD-007" not in gd("func f():\n    assert(x == 1)\n", name="godot/scripts/a.gd")


def test_gd008_mixed_indentation():
    assert "GD-008" in gd("func f():\n\tvar a = 1\n    var b = 2\n")


def test_cs001_nonexistent_unity_type():
    assert "CS-001" in cs("class A { Vector4Int v; }")
    assert "CS-001" not in cs("class A { Vector3Int v; }")


def test_cs002_asmdef_must_reference_ugui(tmp_path):
    (tmp_path / "Rt.asmdef").write_text(json.dumps({"name": "Rt", "references": []}))
    src = tmp_path / "A.cs"
    src.write_text("using UnityEngine.EventSystems;\nclass A {}")
    assert "CS-002" in {f.rule for f in sc.check_csharp(src, src.read_text(), root=tmp_path)}
    (tmp_path / "Rt.asmdef").write_text(json.dumps({"name": "Rt", "references": ["UnityEngine.UI"]}))
    assert "CS-002" not in {f.rule for f in sc.check_csharp(src, src.read_text(), root=tmp_path)}


def test_cs003_nunit_needs_test_asmdef(tmp_path):
    src = tmp_path / "T.cs"
    src.write_text("using NUnit.Framework;\nclass T {}")
    assert "CS-003" in {f.rule for f in sc.check_csharp(src, src.read_text(), root=tmp_path)}
    (tmp_path / "T.asmdef").write_text(json.dumps({"name": "T", "optionalUnityReferences": ["TestAssemblies"]}))
    assert "CS-003" not in {f.rule for f in sc.check_csharp(src, src.read_text(), root=tmp_path)}


def test_cs004_unbalanced_braces_ignores_strings_and_comments():
    assert "CS-004" in cs("class A { void f() { }")
    assert "CS-004" not in cs('class A { string s = "{"; // }\n }')


def test_cs005_negative_grid_rotation():
    assert "CS-005" in cs("var q = Quaternion.Euler(0f, -90f * n, 0f);")
    assert "CS-005" not in cs("var q = Quaternion.Euler(0f, 90f * n, 0f);")


def test_cs006_duplicate_type_names(tmp_path):
    scripts = tmp_path / "unity/Assets/Scripts"
    scripts.mkdir(parents=True)
    (scripts / "A.cs").write_text("public class Thing {}")
    (scripts / "B.cs").write_text("public class Thing {}")
    assert {f.rule for f in sc.check_csharp_duplicates(tmp_path)} == {"CS-006"}


def test_json_rules(tmp_path):
    (tmp_path / "bad.json").write_text("{oops")
    assert {f.rule for f in sc.check_json(tmp_path)} == {"JSON-001"}
    for rel, value in (("assets/shared/catalog/build_catalog_v3.json", {"a": 1}),
                       ("godot/assets/shared/catalog/build_catalog_v3.json", {"a": 2}),
                       ("unity/Assets/Resources/shared/catalog/build_catalog_v3.json", {"a": 1})):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value))
    assert any(f.rule == "JSON-002" for f in sc.check_copies(tmp_path))


def test_doc_rules():
    rules = lambda t: {f.rule for f in sc.check_markdown(Path("a.md"), t, root=Path("."))}
    assert "DOC-001" in rules("# A\\n## B\\nTexte\n")
    assert "DOC-001" not in rules("# A\n```\nprintf '\\n'\n```\n")
    repeated = "# T\n\n## V0.1\nSame\n\n## V0.1\nSame\n"
    assert "DOC-002" in rules(repeated)


def test_core_rules(tmp_path):
    src = tmp_path / "server" / "chat.py"
    src.parent.mkdir()
    src.write_text("def send_chat(text): pass\n")
    manifest = tmp_path / "unity" / "Packages" / "manifest.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text('{"dependencies": {"com.unity.ads": "4.0"}}')
    assert {f.rule for f in sc.check_core(tmp_path)} == {"CORE-NO-CHAT", "CORE-NO-TRACKING"}


@pytest.mark.parametrize("rule", sorted(sc.RULES))
def test_rule_catalogue_is_documented(rule):
    assert sc.RULES[rule]
