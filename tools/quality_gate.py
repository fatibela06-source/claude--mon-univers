#!/usr/bin/env python3
"""Quality gate MON UNIVERS : mesurer → comparer à la baseline → refuser toute régression.

Usage :
  python tools/quality_gate.py                 # exécute le gate (code retour 1 si échec)
  python tools/quality_gate.py --update-baseline   # enregistre la baseline si rien n'a régressé
  python tools/quality_gate.py --log "texte"       # ajoute une ligne à docs/IMPROVEMENT_LOG.md
Les moteurs (Godot, Unity) sont déclarés NOT RUN tant qu'ils ne sont pas exécutés (CP-12).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import mutation_smoke, static_checks  # noqa: E402

BASELINE = ROOT / "quality" / "baseline.json"
REPORT_JSON = ROOT / "reports" / "quality_report.json"
REPORT_MD = ROOT / "reports" / "quality_report.md"
LOG = ROOT / "docs" / "IMPROVEMENT_LOG.md"
HIGHER_IS_BETTER = ("tests_passed", "mutation_score", "static_rules", "mutants_total")
LOWER_IS_BETTER = ("tests_failed", "static_findings")


def run_pytest() -> dict:
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                          cwd=ROOT, capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", out))
    failed = sum(int(n) for n in re.findall(r"(\d+) (?:failed|error)", out))
    return {"tests_passed": passed, "tests_failed": failed, "pytest_exit": proc.returncode,
            "pytest_tail": out.strip().splitlines()[-5:]}


def engine_status() -> dict:
    """Honnêteté de validation : NOT RUN tant que le moteur n'a pas réellement exécuté ses tests.

    Godot sort avec le code 0 même après une erreur d'analyse : le statut vient du journal
    (tools/check_engine_log.py) et jamais du seul code de sortie.
    """
    status = {"godot_import": "NOT RUN", "godot_headless": "NOT RUN", "godot_save_contract": "NOT RUN",
              "unity_editmode": "NOT RUN", "android_build": "NOT RUN", "ios_build": "NOT RUN",
              "device_benchmark": "NOT RUN"}
    godot = os.environ.get("GODOT_BIN") or shutil.which("godot") or shutil.which("godot4")
    if godot:
        from tools import check_engine_log
        runs = (("godot_import", ["--headless", "--path", str(ROOT / "godot"), "--editor", "--quit"], None),
                ("godot_headless", ["--headless", "--path", str(ROOT / "godot"), "--script",
                                    "res://tests/headless_smoke.gd"], "smoke test: PASS"),
                ("godot_save_contract", ["--headless", "--path", str(ROOT / "godot"), "--script",
                                         "res://tests/save_contract_smoke.gd"], "contract: PASS"))
        for key, args, marker in runs:
            try:
                proc = subprocess.run([godot] + args, capture_output=True, text=True, timeout=180)
                log = proc.stdout + proc.stderr
                status[key] = "PASS" if proc.returncode == 0 and not check_engine_log.analyze(log, marker) else "FAIL"
            except subprocess.TimeoutExpired:
                status[key] = "FAIL"
    return status


def collect(skip_mutation: bool = False) -> dict:
    metrics = run_pytest()
    findings = static_checks.run_all(ROOT)
    metrics["static_findings"] = len(findings)
    metrics["static_rules"] = len(static_checks.RULES)
    metrics["findings"] = [str(f) for f in findings]
    if skip_mutation:
        metrics.update(mutants_total=0, mutation_score=0.0, survivors=["(non exécuté)"])
    else:
        mutation = mutation_smoke.run()
        metrics.update(mutants_total=mutation["total"], mutation_score=mutation["score"],
                       survivors=mutation["survivors"])
    metrics["core_principles"] = core_principles_status()
    metrics["engines"] = engine_status()
    return metrics


def core_principles_status() -> dict:
    text = (ROOT / "docs" / "CORE_PRINCIPLES.md").read_text()
    ids = sorted(set(re.findall(r"\bCP-\d{2}\b", text)))
    return {"declared": len(ids), "missing": [f"CP-{n:02d}" for n in range(1, 13) if f"CP-{n:02d}" not in ids]}


def evaluate(metrics: dict, baseline: dict) -> list:
    problems = []
    if metrics["pytest_exit"] != 0 or metrics["tests_failed"]:
        problems.append(f"tests en échec : {metrics['tests_failed']}")
    if metrics["static_findings"]:
        problems.append(f"{metrics['static_findings']} défaut(s) statique(s)")
    if metrics["survivors"]:
        problems.append("mutants survivants : " + ", ".join(metrics["survivors"]))
    if metrics["core_principles"]["missing"]:
        problems.append("principes du cœur absents : " + ", ".join(metrics["core_principles"]["missing"]))
    for key in HIGHER_IS_BETTER:
        if key in baseline and metrics[key] < baseline[key]:
            problems.append(f"régression {key}: {metrics[key]} < baseline {baseline[key]}")
    for key in LOWER_IS_BETTER:
        if key in baseline and metrics[key] > baseline[key]:
            problems.append(f"régression {key}: {metrics[key]} > baseline {baseline[key]}")
    return problems


def write_reports(metrics: dict, problems: list) -> None:
    REPORT_JSON.parent.mkdir(exist_ok=True)
    payload = dict(metrics, generated=dt.date.today().isoformat(), gate="FAIL" if problems else "PASS",
                   problems=problems)
    REPORT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    lines = [f"# Rapport qualité — {payload['gate']}", "",
             f"Généré le {payload['generated']}.", "",
             "| Mesure | Valeur |", "|---|---|",
             f"| Tests Python réussis | {metrics['tests_passed']} |",
             f"| Tests en échec | {metrics['tests_failed']} |",
             f"| Défauts statiques | {metrics['static_findings']} |",
             f"| Règles statiques actives | {metrics['static_rules']} |",
             f"| Mutants tués / total | {round(metrics['mutation_score'] * metrics['mutants_total'])} / {metrics['mutants_total']} |",
             f"| Principes du cœur déclarés | {metrics['core_principles']['declared']} |", "",
             "## Validation moteurs (jamais présumée)", "", "| Étape | Statut |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in metrics["engines"].items()]
    if problems:
        lines += ["", "## Problèmes bloquants", ""] + [f"- {p}" for p in problems]
    REPORT_MD.write_text("\n".join(lines) + "\n")


def append_log(note: str, metrics: dict) -> None:
    row = (f"| {dt.date.today().isoformat()} | {note} | {metrics['tests_passed']} | "
           f"{metrics['static_findings']} | {round(metrics['mutation_score'] * 100)} % |\n")
    LOG.write_text(LOG.read_text() + row)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--update-baseline", action="store_true")
    parser.add_argument("--log", default="")
    parser.add_argument("--skip-mutation", action="store_true", help="développement rapide uniquement")
    args = parser.parse_args(argv)
    baseline = json.loads(BASELINE.read_text()) if BASELINE.exists() else {}
    metrics = collect(args.skip_mutation)
    problems = evaluate(metrics, baseline)
    write_reports(metrics, problems)
    print(REPORT_MD.read_text())
    if args.update_baseline and not problems:
        BASELINE.parent.mkdir(exist_ok=True)
        BASELINE.write_text(json.dumps({k: metrics[k] for k in HIGHER_IS_BETTER + LOWER_IS_BETTER},
                                       indent=2) + "\n")
        print("baseline mise à jour")
    if args.log and not problems:
        append_log(args.log, metrics)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
