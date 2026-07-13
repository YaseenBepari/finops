"""Application-specific exceptions with clear layer boundaries."""


class FinOpsError(Exception):
    """Base exception for expected application failures."""


class ConfigurationError(FinOpsError):
    """Raised when application configuration is invalid."""


class ConnectorError(FinOpsError):
    """Raised when a source cannot be validated or read."""


class TransformationError(FinOpsError):
    """Raised when a source record cannot be transformed."""


class StorageError(FinOpsError):
    """Raised when PostgreSQL persistence cannot complete safely."""
