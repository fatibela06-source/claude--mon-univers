"""Amitiés et visites. Aucune décision n'est prise par le client (CP-06, CP-07)."""
from typing import Optional

from .errors import InvalidState, NotFound, PermissionDenied
from .store import Friendship, Principal, Store, Visit

VISIT_REQUEST_TTL = 10 * 60
VISIT_MAX_DURATION = 2 * 60 * 60
MAX_GUESTS = 4
_OPEN = ("requested", "active")


class SocialService:
    def __init__(self, store: Store):
        self.s = store

    # ----- amitiés (double validation parentale) -----
    def request_friendship(self, actor: Principal, friend_code: str) -> Friendship:
        me = self._child_principal(actor)
        other = next((c for c in self.s.children.values() if c.friend_code == friend_code), None)
        if other is None:
            raise NotFound("code d'ami inconnu")
        if other.id == me.id:
            raise InvalidState("auto-amitié impossible")
        if self.is_blocked(me.id, other.id):
            raise PermissionDenied("relation bloquée")
        if self._friendship(me.id, other.id, statuses=("pending", "active")):
            raise InvalidState("amitié déjà demandée ou active")
        friendship = Friendship(self.s.new_id(), me.id, other.id)
        self.s.friendships[friendship.id] = friendship
        self.s.log(actor.id, "friendship_requested", friendship.id)
        return friendship

    def approve_friendship(self, actor: Principal, friendship_id: str) -> Friendship:
        friendship = self._get_friendship(friendship_id)
        parents = self._parents_of(friendship)
        if actor.kind != "parent" or actor.id not in parents:
            raise PermissionDenied("seul un parent concerné peut approuver")
        if friendship.status != "pending":
            raise InvalidState("amitié non en attente")
        friendship.approvals.add(actor.id)
        if parents <= friendship.approvals:
            friendship.status = "active"
        self.s.log(actor.id, "friendship_approved", friendship.id)
        return friendship

    def revoke_friendship(self, actor: Principal, friendship_id: str) -> Friendship:
        friendship = self._get_friendship(friendship_id)
        if not self._is_party(actor, friendship):
            raise PermissionDenied("non concerné par cette amitié")
        friendship.status = "revoked"
        self._end_visits_between(friendship.child_a, friendship.child_b)
        self.s.log(actor.id, "friendship_revoked", friendship.id)
        return friendship

    def block(self, actor: Principal, my_child_id: str, other_child_id: str) -> None:
        mine = self._child(my_child_id)
        if not ((actor.kind == "child" and actor.id == mine.id) or
                (actor.kind == "parent" and actor.id == mine.parent_id)):
            raise PermissionDenied("blocage non autorisé")
        self._child(other_child_id)
        self.s.blocks.add(frozenset((my_child_id, other_child_id)))
        friendship = self._friendship(my_child_id, other_child_id, statuses=("pending", "active"))
        if friendship:
            friendship.status = "revoked"
        self._end_visits_between(my_child_id, other_child_id)
        self.s.log(actor.id, "blocked", f"{my_child_id}:{other_child_id}")

    def is_blocked(self, a: str, b: str) -> bool:
        return frozenset((a, b)) in self.s.blocks

    def are_friends(self, a: str, b: str) -> bool:
        return self._friendship(a, b, statuses=("active",)) is not None and not self.is_blocked(a, b)

    # ----- visites -----
    def request_visit(self, actor: Principal, host_id: str) -> Visit:
        guest = self._child_principal(actor)
        host = self._child(host_id)
        if guest.id == host.id:
            raise InvalidState("visite de sa propre maison")
        if not self.are_friends(guest.id, host.id):
            raise PermissionDenied("seuls les amis validés peuvent visiter")
        if host.visit_policy == "closed":
            raise PermissionDenied("maison fermée aux visites")
        for visit in self.s.visits.values():
            self._refresh(visit)
            if visit.guest_id == guest.id and visit.status in _OPEN:
                raise InvalidState("une visite est déjà en cours ou demandée")
        if self._active_guests(host.id) >= MAX_GUESTS:
            raise InvalidState("maison pleine")
        now = self.s.clock()
        visit = Visit(self.s.new_id(), guest.id, host.id, created_at=now)
        if host.visit_policy == "friends_open":
            visit.status, visit.started_at = "active", now
        self.s.visits[visit.id] = visit
        self.s.log(actor.id, "visit_requested", visit.id)
        return visit

    def respond_visit(self, actor: Principal, visit_id: str, accept: bool) -> Visit:
        visit = self._get_visit(visit_id)
        host = self._child(visit.host_id)
        allowed = (actor.kind == "child" and actor.id == host.id) or \
                  (actor.kind == "parent" and actor.id == host.parent_id)
        if not allowed:
            raise PermissionDenied("seul l'hôte ou son parent peut répondre")
        if visit.status != "requested":
            raise InvalidState("demande non en attente")
        if accept and self._active_guests(host.id) >= MAX_GUESTS:
            raise InvalidState("maison pleine")
        if accept and not self.are_friends(visit.guest_id, host.id):
            raise PermissionDenied("amitié non active")
        visit.status = "active" if accept else "denied"
        if accept:
            visit.started_at = self.s.clock()
        self.s.log(actor.id, "visit_accepted" if accept else "visit_denied", visit.id)
        return visit

    def end_visit(self, actor: Principal, visit_id: str) -> Visit:
        visit = self._get_visit(visit_id)
        guest, host = self._child(visit.guest_id), self._child(visit.host_id)
        allowed = (actor.kind == "child" and actor.id in (guest.id, host.id)) or \
                  (actor.kind == "parent" and actor.id in (guest.parent_id, host.parent_id))
        if not allowed:
            raise PermissionDenied("non concerné par cette visite")
        if visit.status not in _OPEN:
            raise InvalidState("visite déjà terminée")
        visit.status = "ended"
        self.s.log(actor.id, "visit_ended", visit.id)
        return visit

    def visit_status(self, visit_id: str) -> str:
        visit = self._get_visit(visit_id)
        self._refresh(visit)
        return visit.status

    def has_active_visit(self, a: str, b: str) -> bool:
        for visit in self.s.visits.values():
            self._refresh(visit)
            if visit.status == "active" and {visit.guest_id, visit.host_id} == {a, b}:
                return True
        return False

    # ----- internes -----
    def _refresh(self, visit: Visit) -> None:
        now = self.s.clock()
        if visit.status == "requested" and now - visit.created_at > VISIT_REQUEST_TTL:
            visit.status = "expired"
        elif visit.status == "active" and now - visit.started_at > VISIT_MAX_DURATION:
            visit.status = "expired"

    def _active_guests(self, host_id: str) -> int:
        count = 0
        for visit in self.s.visits.values():
            self._refresh(visit)
            count += visit.host_id == host_id and visit.status == "active"
        return count

    def _end_visits_between(self, a: str, b: str) -> None:
        for visit in self.s.visits.values():
            if {visit.guest_id, visit.host_id} == {a, b} and visit.status in _OPEN:
                visit.status = "ended"

    def _friendship(self, a: str, b: str, statuses) -> Optional[Friendship]:
        for friendship in self.s.friendships.values():
            if {friendship.child_a, friendship.child_b} == {a, b} and friendship.status in statuses:
                return friendship
        return None

    def _parents_of(self, friendship: Friendship) -> set:
        return {self._child(friendship.child_a).parent_id, self._child(friendship.child_b).parent_id}

    def _is_party(self, actor: Principal, friendship: Friendship) -> bool:
        if actor.kind == "child":
            return actor.id in (friendship.child_a, friendship.child_b)
        return actor.id in self._parents_of(friendship)

    def _child_principal(self, actor: Principal):
        if actor.kind != "child" or actor.id not in self.s.children:
            raise PermissionDenied("action réservée à un enfant")
        return self.s.children[actor.id]

    def _child(self, child_id: str):
        try:
            return self.s.children[child_id]
        except KeyError:
            raise NotFound("profil enfant inconnu") from None

    def _get_friendship(self, friendship_id: str) -> Friendship:
        try:
            return self.s.friendships[friendship_id]
        except KeyError:
            raise NotFound("amitié inconnue") from None

    def _get_visit(self, visit_id: str) -> Visit:
        try:
            return self.s.visits[visit_id]
        except KeyError:
            raise NotFound("visite inconnue") from None
