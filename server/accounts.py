from .errors import InvalidState, NotFound, PermissionDenied
from .store import Child, Parent, Principal, Store
from .validation import validate_pseudonym

MAX_CHILDREN_PER_PARENT = 6
VISIT_POLICIES = ("friends_open", "friends_with_approval", "closed")


class AccountService:
    def __init__(self, store: Store):
        self.s = store

    def register_parent(self, pseudonym: str) -> Principal:
        parent = Parent(self.s.new_id(), validate_pseudonym(pseudonym))
        self.s.parents[parent.id] = parent
        self.s.log(parent.id, "parent_registered", parent.id)
        return Principal("parent", parent.id)

    def create_child(self, actor: Principal, pseudonym: str) -> Principal:
        self._require_parent(actor)
        count = sum(c.parent_id == actor.id for c in self.s.children.values())
        if count >= MAX_CHILDREN_PER_PARENT:
            raise InvalidState("nombre maximal de profils enfants atteint")
        pseudonym = validate_pseudonym(pseudonym)
        child = Child(self.s.new_id(), actor.id, pseudonym, self.s.new_friend_code())
        self.s.children[child.id] = child
        self.s.inbox[child.id] = []
        self.s.rewards[child.id] = set()
        self.s.log(actor.id, "child_created", child.id)
        return Principal("child", child.id)

    def set_visit_policy(self, actor: Principal, child_id: str, policy: str) -> None:
        """Seul le parent du propriétaire de la maison peut changer les droits de visite."""
        child = self.child(child_id)
        if actor.kind != "parent" or actor.id != child.parent_id:
            raise PermissionDenied("seul le parent peut modifier la politique de visite")
        if policy not in VISIT_POLICIES:
            raise InvalidState("politique inconnue")
        child.visit_policy = policy
        self.s.log(actor.id, "visit_policy_changed", f"{child_id}:{policy}")

    def can_edit_house(self, actor: Principal, owner_child_id: str) -> bool:
        """Visiteurs et amis ne modifient jamais une maison (CP-06)."""
        owner = self.child(owner_child_id)
        if actor.kind == "child":
            return actor.id == owner.id
        return actor.id == owner.parent_id

    def child(self, child_id: str) -> Child:
        try:
            return self.s.children[child_id]
        except KeyError:
            raise NotFound("profil enfant inconnu") from None

    def _require_parent(self, actor: Principal) -> None:
        if actor.kind != "parent" or actor.id not in self.s.parents:
            raise PermissionDenied("action réservée à un parent")
