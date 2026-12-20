#!/usr/bin/env python3
"""Analyse un journal Godot : Godot sort avec le code 0 même après une erreur d'analyse de script.

Le code de sortie ne suffit donc pas (défaut constaté en CI le 2026-12-20). Ce contrôleur échoue sur
toute erreur de script ou d'analyse, et exige le marqueur PASS pour les journaux de test.
Seul le bruit connu du moteur de rendu factice (--headless) est ignoré.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List, Optional

NOISE = (re.compile(r'^ERROR: Parameter "m" is null\.$'),
         re.compile(r"^\s+at: mesh_get_surface_count \(servers/rendering/dummy/"))
FATAL = re.compile(r"^(SCRIPT ERROR|ERROR|Parse Error|SMOKE FAIL)|SMOKE FAIL:|Parse Error")


def analyze(text: str, require_pass: Optional[str] = None) -> List[str]:
    problems = []
    for line in text.splitlines():
        if any(rx.search(line) for rx in NOISE):
            continue
        if FATAL.search(line):
            problems.append(line.strip())
    if require_pass and require_pass not in text:
        problems.append(f"marqueur de réussite absent : {require_pass!r}")
    return problems


def main(argv: List[str]) -> int:
    if len(argv) < 2:
        print("usage: check_engine_log.py LOG [MARQUEUR_PASS]")
        return 2
    marker = argv[2] if len(argv) > 2 else None
    problems = analyze(Path(argv[1]).read_text(errors="replace"), marker)
    for problem in problems:
        print("ENGINE-LOG FAIL:", problem)
    print("ENGINE-LOG", "FAIL" if problems else "OK", argv[1])
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
