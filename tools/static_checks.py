"""Règles statiques issues des défauts réellement rencontrés pendant le développement.

Chaque règle porte l'identifiant du défaut d'origine (voir docs/IMPROVEMENT_LOG.md). Quand un
nouveau défaut est trouvé, on ajoute une règle ET un test dans tests/test_static_checks.py.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, Iterable, List

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git", ".godot", "reports", "dist"}


@dataclass(frozen=True)
class Finding:
    rule: str
    path: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.rule} {self.path}:{self.line} {self.message}"


def iter_files(root: Path, suffixes: Iterable[str]) -> List[Path]:
    suffixes = tuple(suffixes)
    out = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix in suffixes and not (set(path.parts) & SKIP_DIRS):
            out.append(path)
    return out


def _rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


# ------------------------------------------------------------------ GDScript
GD_KEYWORDS = {
    "as", "assert", "await", "breakpoint", "class", "class_name", "const", "enum", "extends",
    "func", "in", "is", "match", "namespace", "not", "or", "and", "pass", "preload", "return",
    "self", "signal", "static", "super", "trait", "var", "void", "while", "yield", "if", "elif",
    "else", "for", "break", "continue",
}
_GD_DECL = re.compile(r"^\s*(?:@export[^\n]*\s)?var\s+([A-Za-z_]\w*)")
_GD_FOR = re.compile(r"^\s*for\s+([A-Za-z_]\w*)\s+in\b")
_GD_FUNC = re.compile(r"^\s*(?:static\s+)?func\s+([A-Za-z_]\w*)\s*\(([^)]*)\)")
_GD_SIGNAL = re.compile(r"^\s*signal\s+([A-Za-z_]\w*)")


def _gd_code(line: str) -> str:
    out, quote = [], None
    for ch in line:
        if quote:
            if ch == quote:
                quote = None
            out.append(" ")
        elif ch in "\"'":
            quote = ch
            out.append(" ")
        elif ch == "#":
            break
        else:
            out.append(ch)
    return "".join(out)


def check_gdscript(path: Path, text: str, root: Path = ROOT) -> List[Finding]:
    rel, found = _rel(path, root), []
    lines = text.splitlines()
    signals: Dict[str, int] = {}
    funcs: Dict[str, int] = {}
    scopes: List[tuple] = []  # (indent, set(names)) à l'intérieur d'une fonction
    in_func_indent = None
    indent_styles = set()
    for number, raw in enumerate(lines, 1):
        if raw.strip() == "":
            continue
        lead = raw[: len(raw) - len(raw.lstrip())]
        if lead:
            indent_styles.add("tab" if "\t" in lead else "space")
        code = _gd_code(raw)
        indent = len(lead.replace("\t", "    "))
        # GD-002 / GD-004
        if m := _GD_SIGNAL.match(code):
            if m.group(1) in signals:
                found.append(Finding("GD-002", rel, number,
                                     f"signal '{m.group(1)}' déjà déclaré ligne {signals[m.group(1)]}"))
            signals.setdefault(m.group(1), number)
        if m := _GD_FUNC.match(code):
            if m.group(1) in funcs:
                found.append(Finding("GD-004", rel, number,
                                     f"fonction '{m.group(1)}' déjà définie ligne {funcs[m.group(1)]}"))
            funcs.setdefault(m.group(1), number)
            in_func_indent = indent
            scopes = [(indent + 1, set())]
            for param in m.group(2).split(","):
                name = param.strip().split(":")[0].split("=")[0].strip()
                if name in GD_KEYWORDS:
                    found.append(Finding("GD-001", rel, number, f"mot réservé '{name}' utilisé comme paramètre"))
                if name:
                    scopes[0][1].add(name)
            continue
        # GD-001 mots réservés comme identifiants
        for rx in (_GD_DECL, _GD_FOR):
            if m := rx.match(code):
                if m.group(1) in GD_KEYWORDS:
                    found.append(Finding("GD-001", rel, number,
                                         f"mot réservé '{m.group(1)}' utilisé comme identifiant"))
        # GD-003 déclaration locale dupliquée dans un même bloc
        if in_func_indent is not None:
            if indent <= in_func_indent and not code.lstrip().startswith(("#", "@")):
                in_func_indent, scopes = None, []
            else:
                while scopes and indent < scopes[-1][0]:
                    scopes.pop()
                if not scopes or indent > scopes[-1][0]:
                    scopes.append((indent, set()))
                if m := _GD_DECL.match(code):
                    names = scopes[-1][1]
                    if m.group(1) in names:
                        found.append(Finding("GD-003", rel, number,
                                             f"variable locale '{m.group(1)}' déclarée deux fois dans le même bloc"))
                    names.add(m.group(1))
        # GD-005 ordre des axes de Input.get_vector (avant = +Y)
        if m := re.search(r"Input\.get_vector\(([^)]*)\)", raw):
            args = [a.strip().strip("\"'") for a in m.group(1).split(",")]
            if len(args) == 4 and not (args[2].endswith("down") and args[3].endswith("up")):
                found.append(Finding("GD-005", rel, number,
                                     "get_vector: axe Y négatif = *_down, positif = *_up (avant = +Y)"))
        # GD-006 touches physiques = positions QWERTY américaines
        if re.search(r"_bind_physical_key\([^)]*KEY_[ZQ]\b", raw):
            found.append(Finding("GD-006", rel, number,
                                 "touche physique Z/Q : utiliser W/A/S/D (positions US) pour ZQSD/WASD"))
        # GD-007 assert dans les smoke tests (n'échoue pas le processus)
        if "/tests/" in "/" + rel and re.match(r"^\s*assert\(", raw):
            found.append(Finding("GD-007", rel, number,
                                 "assert() dans un test headless : utiliser _check() + quit(1)"))
    if len(indent_styles) > 1:
        found.append(Finding("GD-008", rel, 1, "indentation mixte tabulations/espaces"))
    return found


# ------------------------------------------------------------------------ C#
CS_FORBIDDEN_TYPES = {"Vector4Int": "n'existe pas dans UnityEngine (utiliser un struct entier dédié)"}


def _strip_cs(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r'@"(?:[^"]|"")*"', '""', text)
    text = re.sub(r'"(?:\\.|[^"\\\n])*"', '""', text)
    return re.sub(r"'(?:\\.|[^'\\\n])+'", "' '", text)


def _nearest_asmdef(path: Path, root: Path):
    for parent in path.parents:
        for candidate in parent.glob("*.asmdef"):
            return candidate
        if parent == root or parent.parent == parent:
            break
    return None


def check_csharp(path: Path, text: str, root: Path = ROOT) -> List[Finding]:
    rel, found = _rel(path, root), []
    code = _strip_cs(text)
    for number, line in enumerate(code.splitlines(), 1):
        for name, why in CS_FORBIDDEN_TYPES.items():
            if re.search(rf"\b{name}\b", line):
                found.append(Finding("CS-001", rel, number, f"{name} {why}"))
        if re.search(r"Quaternion\.Euler\(\s*0f?\s*,\s*-\s*90f?\s*\*", line):
            found.append(Finding("CS-005", rel, number, "rotation de grille : +90° × quarterTurns (D-005)"))
    for opener, closer in ("{}", "()", "[]"):
        if code.count(opener) != code.count(closer):
            found.append(Finding("CS-004", rel, 1, f"'{opener}{closer}' non équilibrés"))
    asmdef = _nearest_asmdef(path, root)
    if asmdef is not None:
        data = json.loads(asmdef.read_text())
        refs = set(data.get("references", []))
        if re.search(r"^\s*using\s+UnityEngine\.(EventSystems|UI)\b", text, re.M) and "UnityEngine.UI" not in refs:
            found.append(Finding("CS-002", rel, 1,
                                 f"{asmdef.name} doit référencer UnityEngine.UI (EventSystems/UI)"))
        if re.search(r"^\s*using\s+NUnit\.Framework", text, re.M):
            ok = "TestAssemblies" in data.get("optionalUnityReferences", []) or \
                 "nunit.framework.dll" in data.get("precompiledReferences", [])
            if not ok:
                found.append(Finding("CS-003", rel, 1, f"{asmdef.name} ne référence pas NUnit/TestAssemblies"))
    elif re.search(r"^\s*using\s+NUnit\.Framework", text, re.M):
        found.append(Finding("CS-003", rel, 1, "test NUnit sans fichier .asmdef"))
    return found


def check_csharp_duplicates(root: Path = ROOT) -> List[Finding]:
    seen: Dict[str, str] = {}
    found = []
    for path in iter_files(root / "unity" / "Assets", {".cs"}):
        for m in re.finditer(r"^\s*(?:public\s+|internal\s+)?(?:static\s+|sealed\s+|abstract\s+)*"
                             r"(?:class|struct|enum)\s+(\w+)", _strip_cs(path.read_text()), re.M):
            name = m.group(1)
            if name in seen and seen[name] != _rel(path, root):
                found.append(Finding("CS-006", _rel(path, root), 1,
                                     f"type '{name}' déjà défini dans {seen[name]}"))
            seen.setdefault(name, _rel(path, root))
    return found


# --------------------------------------------------------------- JSON / contrat
def check_json(root: Path = ROOT) -> List[Finding]:
    found = []
    for path in iter_files(root, {".json"}):
        try:
            json.loads(path.read_text())
        except ValueError as exc:
            found.append(Finding("JSON-001", _rel(path, root), 1, f"JSON invalide : {exc}"))
    return found


def check_copies(root: Path = ROOT) -> List[Finding]:
    groups = [
        ["assets/shared/catalog/build_catalog_v3.json",
         "godot/assets/shared/catalog/build_catalog_v3.json",
         "unity/Assets/Resources/shared/catalog/build_catalog_v3.json"],
        ["tests/fixtures/canonical_save_v4.json", "godot/tests/fixtures/canonical_save_v4.json"],
    ]
    found = []
    for group in groups:
        paths = [root / g for g in group if (root / g).exists()]
        if len(paths) != len(group):
            found.append(Finding("JSON-002", group[0], 1, "copie manquante : " + ", ".join(group)))
            continue
        reference = json.loads(paths[0].read_text())
        for other in paths[1:]:
            if json.loads(other.read_text()) != reference:
                found.append(Finding("JSON-002", _rel(other, root), 1,
                                     f"diffère de {group[0]} (copie à resynchroniser)"))
    return found


# ------------------------------------------------------------------------- Docs
def check_markdown(path: Path, text: str, root: Path = ROOT) -> List[Finding]:
    rel, found = _rel(path, root), []
    in_fence = False
    sections: Dict[str, int] = {}
    blocks = re.split(r"(?m)^(?=#{1,6} )", text)
    for number, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and re.search(r"\\n(?=\\n|#|[A-Z])", line):
            found.append(Finding("DOC-001", rel, number, "séquence \\n littérale (artefact de génération)"))
    for block in blocks:
        block = block.strip()
        if block.startswith("#") and len(block.splitlines()) > 1:
            sections[block] = sections.get(block, 0) + 1
    for block, count in sections.items():
        if count > 1:
            found.append(Finding("DOC-002", rel, 1,
                                 f"section répétée {count} fois : {block.splitlines()[0][:50]}"))
    return found


# --------------------------------------------------------------- Cœur du jeu
TRACKING_MARKERS = ("com.unity.ads", "com.unity.analytics", "com.unity.purchasing", "firebase",
                    "admob", "appsflyer", "adjust.com", "facebook.sdk", "mixpanel", "com.amplitude", "amplitude.com")
CHAT_MARKERS = re.compile(r"\b(send_chat|chat_message|free_text|freetext|send_message_text)\b", re.I)


def check_core(root: Path = ROOT) -> List[Finding]:
    found = []
    for path in iter_files(root, {".json", ".cfg", ".godot", ".gd", ".cs", ".asmdef", ".py", ".txt"}):
        rel = _rel(path, root)
        if rel.startswith(("tools/", "tests/", "docs/")):
            continue
        low = path.read_text(errors="ignore").lower()
        for marker in TRACKING_MARKERS:
            if marker in low:
                found.append(Finding("CORE-NO-TRACKING", rel, 1, f"SDK publicitaire/analytique '{marker}' (CP-08)"))
        if path.suffix in {".gd", ".cs", ".py"}:
            for number, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
                if CHAT_MARKERS.search(line):
                    found.append(Finding("CORE-NO-CHAT", rel, number, "chat libre interdit (CP-05)"))
    return found


# ---------------------------------------------------------------------- Runner
def run_all(root: Path = ROOT) -> List[Finding]:
    findings: List[Finding] = []
    for path in iter_files(root / "godot", {".gd"}):
        findings += check_gdscript(path, path.read_text(), root)
    for path in iter_files(root / "unity", {".cs"}):
        findings += check_csharp(path, path.read_text(), root)
    findings += check_csharp_duplicates(root)
    findings += check_json(root)
    findings += check_copies(root)
    for path in iter_files(root, {".md"}):
        findings += check_markdown(path, path.read_text(), root)
    findings += check_core(root)
    return sorted(findings, key=lambda f: (f.rule, f.path, f.line))


RULES: Dict[str, str] = {
    "GD-001": "mot réservé GDScript utilisé comme identifiant (v0.1.7 : `signal`)",
    "GD-002": "signal déclaré plusieurs fois (v0.1.8)",
    "GD-003": "variable locale déclarée deux fois dans un bloc (v0.1.8 smoke test)",
    "GD-004": "fonction définie plusieurs fois",
    "GD-005": "axes d'Input.get_vector inversés (v0.1.8 : le clavier reculait)",
    "GD-006": "touches physiques Z/Q (v0.1.8.3 : mauvaise position AZERTY)",
    "GD-007": "assert() dans un test headless (v0.1.8.1)",
    "GD-008": "indentation mixte",
    "CS-001": "type Unity inexistant (v0.1.7 : Vector4Int)",
    "CS-002": "asmdef sans référence UnityEngine.UI (v0.1.8.3)",
    "CS-003": "tests NUnit sans asmdef adapté (v0.1.8)",
    "CS-004": "délimiteurs C# non équilibrés",
    "CS-005": "rotation de grille négative (v0.1.7 : sens inversé)",
    "CS-006": "type C# défini deux fois",
    "JSON-001": "JSON invalide",
    "JSON-002": "copies de catalogue/fixture désynchronisées",
    "DOC-001": "\\n littéral dans un document (v0.1.7)",
    "DOC-002": "section de document répétée (v0.1.8)",
    "CORE-NO-TRACKING": "SDK publicitaire / analytique (CP-08)",
    "CORE-NO-CHAT": "chat libre (CP-05)",
}
