class DomainError(Exception):
    """Erreur métier avec un code stable (utilisable par la couche API)."""
    code = "domain_error"

    def __init__(self, message: str = ""):
        super().__init__(message or self.code)


class PermissionDenied(DomainError):
    code = "permission_denied"


class NotFound(DomainError):
    code = "not_found"


class InvalidState(DomainError):
    code = "invalid_state"


class ValidationFailed(DomainError):
    code = "validation_failed"


class RateLimited(DomainError):
    code = "rate_limited"
