"""Magasin en mémoire. L'interface (dicts typés) sera remplacée par PostgreSQL."""
from __future__ import annotations

import secrets
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Set

Clock = Callable[[], float]


@dataclass(frozen=True)
class Principal:
    """Identité authentifiée. `kind` vaut 'parent' ou 'child'."""
    kind: str
    id: str


@dataclass
class Parent:
    id: str
    pseudonym: str


@dataclass
class Child:
    id: str
    parent_id: str
    pseudonym: str
    friend_code: str
    visit_policy: str = "friends_with_approval"  # friends_open | friends_with_approval | closed


@dataclass
class Mission:
    id: str
    parent_id: str
    child_id: str
    title: str
    reward_id: str
    status: str = "assigned"  # assigned | submitted | approved | rejected | cancelled
    proof_kind: Optional[str] = None


@dataclass
class Friendship:
    id: str
    child_a: str
    child_b: str
    status: str = "pending"  # pending | active | revoked
    approvals: Set[str] = field(default_factory=set)  # ids de parents


@dataclass
class Visit:
    id: str
    guest_id: str
    host_id: str
    status: str = "requested"  # requested | active | denied | ended | expired
    created_at: float = 0.0
    started_at: float = 0.0


@dataclass
class AuditEvent:
    at: float
    actor: str
    action: str
    subject: str


class Store:
    def __init__(self, clock: Optional[Clock] = None, ids: Optional[Callable[[], str]] = None):
        self.clock: Clock = clock or time.time
        self._ids = ids or (lambda: uuid.uuid4().hex[:12])
        self.parents: Dict[str, Parent] = {}
        self.children: Dict[str, Child] = {}
        self.missions: Dict[str, Mission] = {}
        self.friendships: Dict[str, Friendship] = {}
        self.visits: Dict[str, Visit] = {}
        self.rewards: Dict[str, Set[str]] = {}
        self.reward_grants: Set[str] = set()  # id de mission déjà récompensée
        self.blocks: Set[frozenset] = set()
        self.inbox: Dict[str, List[dict]] = {}
        self.audit: List[AuditEvent] = []
        self.send_log: Dict[str, List[float]] = {}

    def new_id(self) -> str:
        return self._ids()

    def new_friend_code(self) -> str:
        alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # sans caractères ambigus
        while True:
            code = "".join(secrets.choice(alphabet) for _ in range(8))
            if all(c.friend_code != code for c in self.children.values()):
                return code

    def log(self, actor: str, action: str, subject: str) -> None:
        self.audit.append(AuditEvent(self.clock(), actor, action, subject))
