"""Custom exception hierarchy and error handlers."""

from fastapi import HTTPException


class FinOpsException(HTTPException):
    """Base exception for all FinOps domain errors."""

    def __init__(self, status_code: int = 500, error_code: str = "INTERNAL_ERROR", message: str = ""):
        super().__init__(status_code=status_code, detail=message)
        self.error_code = error_code
        self.message = message


class ResourceNotFoundException(FinOpsException):
    def __init__(self, resource_type: str, resource_id: str):
        super().__init__(
            status_code=404,
            error_code="NOT_FOUND",
            message=f"{resource_type} '{resource_id}' not found",
        )


class ValidationException(FinOpsException):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(
            status_code=422,
            error_code="VALIDATION_ERROR",
            message=message,
        )
        self.details = details or {}