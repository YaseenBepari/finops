"""Source-neutral representation of an untransformed billing record."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping
from uuid import UUID

from .enums import CloudProvider, SourceName


@dataclass(frozen=True, slots=True)
class RawBillingRecord:
    """Preserves one source record and the lineage needed to trace it later."""

    run_id: UUID
    source_name: SourceName
    provider: CloudProvider
    source_reference: str
    source_record_reference: str
    extracted_at: datetime
    raw_payload: Mapping[str, Any]
    schema_version: str | None = None
