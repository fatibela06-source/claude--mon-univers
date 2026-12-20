"""Missions parent → enfant. L'enfant soumet, le parent valide, le serveur récompense."""
from typing import Dict

from .errors import InvalidState, NotFound, PermissionDenied, ValidationFailed
from .store import Mission, Principal, Store
from .validation import validate_label

# Catalogue de récompenses permanentes (cosmétiques / objets de construction).
REWARD_CATALOG: Dict[str, str] = {
    "sofa_blue": "Canapé bleu",
    "plant_fern": "Fougère",
    "arcade_mini": "Mini borne d'arcade",
    "roof_red": "Toit rouge",
    "garden_bed": "Plate-bande",
}
PROOF_KINDS = ("done_checkbox", "photo_stub")  # aucune saisie libre de l'enfant (CP-05)


class MissionService:
    def __init__(self, store: Store):
        self.s = store

    def create(self, actor: Principal, child_id: str, title: str, reward_id: str) -> Mission:
        child = self._child(child_id)
        if actor.kind != "parent" or actor.id != child.parent_id:
            raise PermissionDenied("seul le parent de l'enfant peut créer une mission")
        if reward_id not in REWARD_CATALOG:
            raise ValidationFailed("récompense inconnue")
        mission = Mission(self.s.new_id(), actor.id, child_id, validate_label(title), reward_id)
        self.s.missions[mission.id] = mission
        self.s.log(actor.id, "mission_created", mission.id)
        return mission

    def submit(self, actor: Principal, mission_id: str, proof_kind: str = "done_checkbox") -> Mission:
        mission = self._mission(mission_id)
        if actor.kind != "child" or actor.id != mission.child_id:
            raise PermissionDenied("seul l'enfant assigné peut soumettre")
        if proof_kind not in PROOF_KINDS:
            raise ValidationFailed("type de preuve inconnu")
        if mission.status not in ("assigned", "rejected"):
            raise InvalidState("mission non soumettable")
        mission.status, mission.proof_kind = "submitted", proof_kind
        self.s.log(actor.id, "mission_submitted", mission.id)
        return mission

    def review(self, actor: Principal, mission_id: str, approve: bool) -> Mission:
        mission = self._mission(mission_id)
        if actor.kind != "parent" or actor.id != mission.parent_id:
            raise PermissionDenied("seul le parent créateur peut valider")
        if mission.status != "submitted":
            raise InvalidState("aucune soumission à valider")
        if approve:
            mission.status = "approved"
            self._grant_reward(mission)
        else:
            mission.status = "rejected"
        self.s.log(actor.id, "mission_approved" if approve else "mission_rejected", mission.id)
        return mission

    def cancel(self, actor: Principal, mission_id: str) -> Mission:
        mission = self._mission(mission_id)
        if actor.kind != "parent" or actor.id != mission.parent_id:
            raise PermissionDenied("seul le parent créateur peut annuler")
        if mission.status in ("approved", "cancelled"):
            raise InvalidState("mission terminée")
        mission.status = "cancelled"
        self.s.log(actor.id, "mission_cancelled", mission.id)
        return mission

    def inventory(self, child_id: str) -> frozenset:
        self._child(child_id)
        return frozenset(self.s.rewards[child_id])

    def _grant_reward(self, mission: Mission) -> None:
        if mission.id in self.s.reward_grants:  # idempotence (CP-09)
            return
        self.s.reward_grants.add(mission.id)
        self.s.rewards[mission.child_id].add(mission.reward_id)

    def _mission(self, mission_id: str) -> Mission:
        try:
            return self.s.missions[mission_id]
        except KeyError:
            raise NotFound("mission inconnue") from None

    def _child(self, child_id: str):
        try:
            return self.s.children[child_id]
        except KeyError:
            raise NotFound("profil enfant inconnu") from None
