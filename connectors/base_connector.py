"""Contracts shared by all billing and reference-data connectors."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Iterable, Mapping
from uuid import UUID

from models import CloudProvider, RawBillingRecord, SourceName


@dataclass(frozen=True, slots=True)
class ExtractionRequest:
    """Describes one source extraction without exposing connector internals."""

    run_id: UUID
    source_name: SourceName
    provider: CloudProvider
    source_reference: str
    start_date: date | None = None
    end_date: date | None = None
    options: Mapping[str, Any] = field(default_factory=dict)


class BaseConnector(ABC):
    """Provider-independent source adapter contract."""

    source_name: SourceName

    @abstractmethod
    def validate_source(self, request: ExtractionRequest) -> None:
        """Raise ConnectorError if the requested source cannot be read."""

    @abstractmethod
    def extract(self, request: ExtractionRequest) -> Iterable[RawBillingRecord]:
        """Return untouched source records with traceability metadata."""
