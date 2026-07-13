"""Persistence contract consumed by the pipeline."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable

from models import CostRecord, IngestionRun, RawBillingRecord, ValidationIssue


@dataclass(frozen=True, slots=True)
class StorageResult:
    """Counts returned after a batch persistence operation."""

    inserted: int = 0
    updated: int = 0
    duplicates_skipped: int = 0


class BaseRepository(ABC):
    """Database-agnostic contract for ingestion persistence."""

    @abstractmethod
    def create_run(self, run: IngestionRun) -> None:
        """Persist a new ingestion run."""

    @abstractmethod
    def finalize_run(self, run: IngestionRun) -> None:
        """Persist final run status, counts, and safe error information."""

    @abstractmethod
    def upsert_cost_records(self, records: Iterable[CostRecord]) -> StorageResult:
        """Persist a valid batch using its deduplication identity."""

    @abstractmethod
    def store_rejections(self, entries: Iterable[tuple[RawBillingRecord, tuple[ValidationIssue, ...]]]) -> None:
        """Persist record-level transformation or validation failures."""
