from dataclasses import dataclass
from typing import Iterable, Mapping

@dataclass(frozen=True)
class Interactable:
    object_id: str
    kind: str
    anchor: tuple[float,float,float]
    approach_cells: tuple[tuple[int,int,int],...]
    capacity: int = 1
    enabled: bool = True

@dataclass(frozen=True)
class InteractionPlan:
    status: str
    object_id: str
    activity: str = ""
    approach_cell: tuple[int,int,int] | None = None
    anchor: tuple[float,float,float] | None = None
    animation: str | None = None
    reason: str = ""

ACTIONS = {
    "sofa":("sit","sit_down"), "chair":("sit","sit_down"),
    "computer":("use_computer","type_at_desk"),
    "stove":("cook","cook_at_stove"),
    "plant":("garden","water_plant"), "garden_bed":("garden","garden"),
    "arcade":("play_arcade","play_arcade"),
    "workbench":("craft","workbench_use"), "bed":("rest","lie_down")
}

class InteractionSystem:
    def plan(self, item: Interactable, reachable_cells: Iterable[tuple[int,int,int]],
             occupied_by: Mapping[str,Iterable[str]] | None = None,
             avatar_id: str = "local_avatar") -> InteractionPlan:
        occupied_by = occupied_by or {}
        if not item.enabled:
            return InteractionPlan("unavailable", item.object_id, reason="Objet désactivé.")
        if item.kind not in ACTIONS:
            return InteractionPlan("unsupported", item.object_id, reason="Interaction non définie.")
        users = set(occupied_by.get(item.object_id, ()))
        if avatar_id not in users and len(users) >= max(1,item.capacity):
            return InteractionPlan("occupied", item.object_id, reason="Toutes les places sont occupées.")
        candidates = sorted(set(item.approach_cells) & set(reachable_cells))
        if not candidates:
            return InteractionPlan("blocked", item.object_id, reason="Aucun point d'approche accessible.")
        activity, animation = ACTIONS[item.kind]
        return InteractionPlan("ready", item.object_id, activity, candidates[0], item.anchor, animation)

    def next_state(self, current: str, plan: InteractionPlan) -> str:
        if current not in {"idle","approaching","interacting"}:
            raise ValueError("État inconnu")
        if plan.status != "ready": return "idle"
        return {"idle":"approaching","approaching":"interacting","interacting":"idle"}[current]
