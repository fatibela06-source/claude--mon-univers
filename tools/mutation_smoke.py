"""Mutation smoke : casse volontairement les règles critiques du serveur et vérifie que les
tests le détectent. Un mutant survivant = test manquant (à corriger avant de continuer)."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Mutation:
    name: str
    file: str
    old: str
    new: str


MUTATIONS: List[Mutation] = [
    Mutation("reward-granted-on-rejection", "server/missions.py",
             'else:\n            mission.status = "rejected"',
             'else:\n            mission.status = "rejected"\n            self._grant_reward(mission)'),
    Mutation("parent-check-on-review", "server/missions.py",
             'if actor.kind != "parent" or actor.id != mission.parent_id:\n            raise PermissionDenied("seul le parent créateur peut valider")',
             'if False:\n            raise PermissionDenied("seul le parent créateur peut valider")'),
    Mutation("child-check-on-submit", "server/missions.py",
             'if actor.kind != "child" or actor.id != mission.child_id:', "if False:"),
    Mutation("reward-without-approval", "server/missions.py",
             'if mission.status != "submitted":', 'if False:'),
    Mutation("friendship-one-parent-enough", "server/social.py",
             "if parents <= friendship.approvals:", "if friendship.approvals:"),
    Mutation("visit-without-friendship", "server/social.py",
             'if not self.are_friends(guest.id, host.id):\n            raise PermissionDenied("seuls les amis validés peuvent visiter")',
             "if False:\n            raise PermissionDenied('x')"),
    Mutation("visit-ignores-closed-policy", "server/social.py",
             'if host.visit_policy == "closed":', "if False:"),
    Mutation("capacity-ignored", "server/social.py",
             "if self._active_guests(host.id) >= MAX_GUESTS:\n            raise InvalidState(\"maison pleine\")\n        now", "now"),
    Mutation("block-keeps-visits", "server/social.py",
             "        self._end_visits_between(my_child_id, other_child_id)\n        self.s.log(actor.id, \"blocked\"",
             "        self.s.log(actor.id, \"blocked\""),
    Mutation("visit-never-expires", "server/social.py",
             "if visit.status == \"requested\" and now - visit.created_at > VISIT_REQUEST_TTL:",
             "if False:"),
    Mutation("free-text-interaction", "server/interactions.py",
             "if interaction_id not in INTERACTION_CATALOG:  # aucune chaîne libre acceptée", "if False:"),
    Mutation("interaction-without-friendship", "server/interactions.py",
             "if not self.social.are_friends(actor.id, recipient_id):", "if False:"),
    Mutation("no-rate-limit", "server/interactions.py",
             "if len(recent) >= RATE_LIMIT_COUNT:", "if False:"),
    Mutation("phone-number-accepted", "server/validation.py", "if _digit_count(value) >= 7:", "if False:"),
    Mutation("email-accepted", "server/validation.py", 'if "@" in value or _URL.search(value):', "if False:"),
    Mutation("visitor-can-edit-house", "server/accounts.py",
             "        if actor.kind == \"child\":\n            return actor.id == owner.id",
             "        if actor.kind == \"child\":\n            return True"),
    Mutation("child-sets-visit-policy", "server/accounts.py",
             'if actor.kind != "parent" or actor.id != child.parent_id:', "if False:"),
    Mutation("token-never-expires", "server/auth.py", 'if data["e"] < self._clock():', "if False:"),
    Mutation("token-signature-unchecked", "server/auth.py",
             "if not hmac.compare_digest(expected, _unb64(sig)):", "if False:"),
]


def run(selected: List[Mutation] = None) -> dict:
    selected = MUTATIONS if selected is None else selected
    survivors, killed = [], 0
    for mutation in selected:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "repo"
            for part in ("server", "tests"):
                shutil.copytree(ROOT / part, work / part, ignore=shutil.ignore_patterns("__pycache__"))
            target = work / mutation.file
            source = target.read_text()
            if mutation.old not in source:
                survivors.append(f"{mutation.name} (motif introuvable : mutation obsolète)")
                continue
            mutated = source.replace(mutation.old, mutation.new, 1)
            try:
                compile(mutated, mutation.file, "exec")
            except SyntaxError:
                survivors.append(f"{mutation.name} (mutation invalide : erreur de syntaxe)")
                continue
            target.write_text(mutated)
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests/test_server_domain.py"],
                cwd=work, capture_output=True, text=True)
            if result.returncode == 0:
                survivors.append(mutation.name)
            else:
                killed += 1
    total = len(selected)
    return {"total": total, "killed": killed, "survivors": survivors,
            "score": round(killed / total, 4) if total else 1.0}


if __name__ == "__main__":
    report = run()
    print(report)
    sys.exit(0 if not report["survivors"] else 1)
