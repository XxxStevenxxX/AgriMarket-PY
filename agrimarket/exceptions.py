class DomainError(Exception):
    """Error controlado de las reglas de negocio."""


class ValidationError(DomainError):
    pass


class NotFoundError(DomainError):
    pass


class PermissionDenied(DomainError):
    pass


class ConflictError(DomainError):
    pass
