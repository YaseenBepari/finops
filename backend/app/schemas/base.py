"""Base response envelope and metadata schemas."""

from datetime import datetime
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseMeta(BaseModel):
    """Metadata included in every API response."""
    request_id: str = Field(default="", description="Correlation ID for tracing")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    data_freshness: Optional[str] = None


class PaginationMeta(BaseModel):
    """Pagination metadata for list endpoints."""
    total_count: int = 0
    page: int = 1
    page_size: int = 20
    total_pages: int = 1


class BaseResponse(BaseModel, Generic[T]):
    """Standard API response envelope."""
    data: T
    meta: ResponseMeta = Field(default_factory=ResponseMeta)
    pagination: Optional[PaginationMeta] = None


class ErrorDetail(BaseModel):
    """Structured error detail."""
    code: str
    message: str
    details: Optional[dict] = None
    request_id: str = ""


class ErrorResponse(BaseModel):
    """Standard error envelope."""
    error: ErrorDetail
