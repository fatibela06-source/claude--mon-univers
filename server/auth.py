"""Jetons d'accès courts signés (HMAC-SHA256). Aucun secret côté client."""
import base64
import hashlib
import hmac
import json
from typing import Callable

from .errors import PermissionDenied
from .store import Principal

DEFAULT_TTL_SECONDS = 15 * 60


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class TokenService:
    def __init__(self, secret: bytes, clock: Callable[[], float]):
        if len(secret) < 16:
            raise ValueError("secret trop court")
        self._secret = secret
        self._clock = clock

    def issue(self, principal: Principal, ttl: int = DEFAULT_TTL_SECONDS) -> str:
        if ttl <= 0 or ttl > 3600:
            raise ValueError("durée de jeton invalide")
        payload = json.dumps({"k": principal.kind, "i": principal.id,
                              "e": self._clock() + ttl}, separators=(",", ":")).encode()
        sig = hmac.new(self._secret, payload, hashlib.sha256).digest()
        return _b64(payload) + "." + _b64(sig)

    def verify(self, token: str) -> Principal:
        try:
            body, sig = token.split(".")
            payload = _unb64(body)
            expected = hmac.new(self._secret, payload, hashlib.sha256).digest()
            if not hmac.compare_digest(expected, _unb64(sig)):
                raise PermissionDenied("signature invalide")
            data = json.loads(payload)
            if data["e"] < self._clock():
                raise PermissionDenied("jeton expiré")
            if data["k"] not in ("parent", "child"):
                raise PermissionDenied("type de jeton invalide")
            return Principal(data["k"], data["i"])
        except PermissionDenied:
            raise
        except Exception as exc:  # jeton mal formé
            raise PermissionDenied("jeton invalide") from exc
