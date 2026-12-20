"""Garde-fous du cœur du jeu (docs/CORE_PRINCIPLES.md). Échec = le jeu s'écarte de sa vision."""
import csv
import inspect
import json
import re
import shutil
from pathlib import Path

from server import accounts, interactions, missions, social
from tools import quality_gate, static_checks

ROOT = Path(__file__).resolve().parents[1]


def test_cp_all_twelve_principles_declared():
    text = (ROOT / "docs/CORE_PRINCIPLES.md").read_text()
    for n in range(1, 13):
        assert f"CP-{n:02d}" in text


def test_cp05_no_free_text_anywhere_a_child_can_write():
    """Les enfants n'ont aucun champ texte : seules des constantes du catalogue passent."""
    assert not static_checks.check_core(ROOT)
    for fn in (missions.MissionService.submit, interactions.InteractionService.send):
        params = set(inspect.signature(fn).parameters)
        assert not params & {"text", "message", "comment", "body", "content"}
    assert set(missions.PROOF_KINDS) == {"done_checkbox", "photo_stub"}
    assert set(interactions.INTERACTION_CATALOG.values()) == {"emote", "phrase"}


def test_cp06_client_cannot_name_a_reward_or_a_right():
    """Ni `submit` ni `review` ne reçoivent de récompense ; le client ne choisit aucun droit."""
    assert "reward_id" not in inspect.signature(missions.MissionService.submit).parameters
    assert "reward_id" not in inspect.signature(missions.MissionService.review).parameters
    assert "visit_policy" not in inspect.signature(social.SocialService.request_visit).parameters
    assert "approvals" not in inspect.signature(social.SocialService.request_friendship).parameters


def test_cp07_sensitive_actions_require_a_parent():
    parent_only = [accounts.AccountService.create_child, accounts.AccountService.set_visit_policy,
                   missions.MissionService.create, missions.MissionService.review,
                   social.SocialService.approve_friendship]
    for fn in parent_only:
        source = inspect.getsource(fn)
        assert '"parent"' in source or "parent_id" in source, fn.__name__


def test_cp08_no_tracking_sdk_in_manifests():
    manifest = (ROOT / "unity/Packages/manifest.json").read_text().lower()
    project = (ROOT / "godot/project.godot").read_text().lower()
    for marker in static_checks.TRACKING_MARKERS:
        assert marker not in manifest and marker not in project


def test_cp03_cp04_save_format_uses_integer_grid_and_catalog_ids():
    fixture = json.loads((ROOT / "tests/fixtures/canonical_save_v4.json").read_text())
    catalog = json.loads((ROOT / "assets/shared/catalog/build_catalog_v3.json").read_text())
    for item in fixture["items"]:
        assert all(isinstance(v, int) for v in item["gridPosition"])
        assert item["pieceId"] in catalog["pieces"]
        assert 0 <= item["quarterTurns"] <= 3


def test_cp02_both_cameras_exist_without_scene_reload():
    prototype = (ROOT / "godot/scripts/prototype.gd").read_text()
    assert "iso_camera" in prototype and "func _toggle_camera_mode" in prototype
    assert "get_tree().change_scene" not in prototype and "reload_current_scene" not in prototype
    assert (ROOT / "unity/Assets/Scripts/CameraModeSwitcher.cs").exists()


def test_cp09_rewards_come_from_a_fixed_catalog():
    assert missions.REWARD_CATALOG and all(isinstance(k, str) for k in missions.REWARD_CATALOG)


def test_cp11_no_engine_declared_winner_without_measurements():
    ratings = list(csv.DictReader((ROOT / "benchmark/scorecard.csv").open()))
    filled = [r for r in ratings if r["unity_rating_0_to_5"] or r["godot_rating_0_to_5"]]
    measurements = [l for l in (ROOT / "benchmark/raw/measurements.csv").read_text().splitlines()[1:] if l.strip()]
    assert not filled or measurements, "scorecard remplie sans mesures d'appareil"


def test_cp12_engine_runs_are_not_presumed(monkeypatch):
    monkeypatch.delenv("GODOT_BIN", raising=False)
    monkeypatch.setattr(shutil, "which", lambda name: None)
    assert set(quality_gate.engine_status().values()) == {"NOT RUN"}


def test_quality_gate_flags_regression_against_baseline():
    metrics = {"pytest_exit": 0, "tests_failed": 0, "static_findings": 0, "survivors": [],
               "core_principles": {"missing": []}, "tests_passed": 10, "mutation_score": 0.9,
               "static_rules": 20, "mutants_total": 19}
    assert quality_gate.evaluate(metrics, {"tests_passed": 10, "mutation_score": 0.9}) == []
    assert quality_gate.evaluate(dict(metrics, tests_passed=9), {"tests_passed": 10})
    assert quality_gate.evaluate(dict(metrics, static_findings=1), {})
    assert quality_gate.evaluate(dict(metrics, survivors=["m"]), {})
    assert quality_gate.evaluate(dict(metrics, core_principles={"missing": ["CP-05"]}), {})
