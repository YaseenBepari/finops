"""Models for tracking an ingestion run and reporting its outcome."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .enums import CloudProvider, IngestionStatus, SourceName, SourceType


@dataclass(frozen=True, slots=True)
class IngestionRun:
    """Captures persistent lifecycle metadata for a single ingestion attempt."""

    run_id: UUID
    source_name: SourceName
    source_type: SourceType
    source_reference: str
    status: IngestionStatus
    started_at: datetime
    provider: CloudProvider | None = None
    completed_at: datetime | None = None
    records_received: int = 0
    records_loaded: int = 0
    records_rejected: int = 0
    records_updated: int = 0
    records_skipped_duplicate: int = 0
    error_message: str | None = None


@dataclass(frozen=True, slots=True)
class ExecutionSummary:
    """Returns a concise, presentation-ready outcome for one pipeline run."""

    run: IngestionRun
    records_transformed: int = 0
