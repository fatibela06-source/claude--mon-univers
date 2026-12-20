"""Interactions sociales prédéfinies. CP-05 : aucun texte libre n'existe dans cette API.

La signature de `send` n'accepte qu'un identifiant du catalogue ; tout autre texte est refusé.
"""
from typing import Dict

from .errors import PermissionDenied, RateLimited, ValidationFailed
from .social import SocialService
from .store import Principal, Store

INTERACTION_CATALOG: Dict[str, str] = {
    "wave": "emote", "smile": "emote", "clap": "emote", "dance": "emote", "thumbs_up": "emote",
    "hello": "phrase", "want_to_play": "phrase", "thanks": "phrase", "bye": "phrase",
    "nice_house": "phrase",
}
RATE_LIMIT_COUNT = 10
RATE_LIMIT_WINDOW = 10.0


class InteractionService:
    def __init__(self, store: Store, social: SocialService):
        self.s = store
        self.social = social

    def send(self, actor: Principal, recipient_id: str, interaction_id: str) -> dict:
        if actor.kind != "child" or actor.id not in self.s.children:
            raise PermissionDenied("action réservée à un enfant")
        if recipient_id not in self.s.children:
            raise ValidationFailed("destinataire inconnu")
        if interaction_id not in INTERACTION_CATALOG:  # aucune chaîne libre acceptée
            raise ValidationFailed("interaction inconnue")
        if not self.social.are_friends(actor.id, recipient_id):
            raise PermissionDenied("interaction réservée aux amis validés")
        self._rate_limit(actor.id)
        message = {"from": actor.id, "interaction": interaction_id,
                   "kind": INTERACTION_CATALOG[interaction_id], "at": self.s.clock()}
        self.s.inbox[recipient_id].append(message)
        return message

    def read_inbox(self, actor: Principal) -> list:
        if actor.kind != "child" or actor.id not in self.s.inbox:
            raise PermissionDenied("boîte réservée à un enfant")
        messages, self.s.inbox[actor.id] = list(self.s.inbox[actor.id]), []
        return messages

    def _rate_limit(self, sender_id: str) -> None:
        now = self.s.clock()
        recent = [t for t in self.s.send_log.get(sender_id, []) if now - t < RATE_LIMIT_WINDOW]
        if len(recent) >= RATE_LIMIT_COUNT:
            self.s.send_log[sender_id] = recent
            raise RateLimited("trop d'interactions")
        recent.append(now)
        self.s.send_log[sender_id] = recent
