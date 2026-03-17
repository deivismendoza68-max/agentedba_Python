class AgentError(Exception):
    """Error base del sistema."""


class ValidationFailure(AgentError):
    """Error de validación de solicitud."""


class SQLBuildFailure(AgentError):
    """Error construyendo SQL."""


class DimensionResolutionFailure(AgentError):
    """Error resolviendo dimensiones."""


class ReadOnlyViolation(AgentError):
    """Intento de operación no permitida."""