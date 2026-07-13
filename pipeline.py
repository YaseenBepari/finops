"""Orchestration for the Phase 1 FinOps extract-transform-load workflow."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timezone
from typing import Iterable

from connectors import ConnectorRegistry, ExtractionRequest
from models import (
    CostRecord,
    ExecutionSummary,
    IngestionRun,
    IngestionStatus,
    RawBillingRecord,
    ValidationIssue,
)
from storage import BaseRepository, StorageResult
from transforms import CostNormalizer, CostRecordValidator
from utils.exceptions import FinOpsError, TransformationError

LOGGER = logging.getLogger(__name__)


class FinOpsPipeline:
    """Coordinate source extraction, transformation, validation, and persistence.

    This class deliberately delegates source formats, business mappings, validation
    rules, transaction handling, and SQL to injected collaborators.
    """

    def __init__(
        self,
        connector_registry: ConnectorRegistry,
        normalizer: CostNormalizer,
        validator: CostRecordValidator,
        repository: BaseRepository,
        batch_size: int,
    ) -> None:
        if batch_size < 1:
            raise ValueError("batch_size must be positive")
        self._connector_registry = connector_registry
        self._normalizer = normalizer
        self._validator = validator
        self._repository = repository
        self._batch_size = batch_size

    def run(self, run: IngestionRun, request: ExtractionRequest) -> ExecutionSummary:
        """Execute one complete ingestion run and return its final audited outcome."""

        received = transformed = loaded = updated = skipped = rejected = 0
        valid_batch = []
        rejected_batch: list[tuple[RawBillingRecord, tuple[ValidationIssue, ...]]] = []
        active_run = run
        self._repository.create_run(active_run)
        LOGGER.info("Started ingestion run %s for %s", run.run_id, request.source_name)

        try:
            connector = self._connector_registry.get(request.source_name)
            connector.validate_source(request)
            for raw in connector.extract(request):
                received += 1
                try:
                    record = self._normalizer.normalize(raw)
                    transformed += 1
                    validation = self._validator.validate(record)
                    if validation.is_valid:
                        valid_batch.append(validation.value)
                    else:
                        rejected += 1
                        rejected_batch.append((raw, validation.issues))
                except TransformationError as exc:
                    rejected += 1
                    rejected_batch.append((raw, (ValidationIssue("TRANSFORMATION_ERROR", str(exc)),)))

                if len(valid_batch) + len(rejected_batch) >= self._batch_size:
                    result = self._flush(valid_batch, rejected_batch)
                    loaded += result.inserted
                    updated += result.updated
                    skipped += result.duplicates_skipped
                    valid_batch.clear()
                    rejected_batch.clear()

            result = self._flush(valid_batch, rejected_batch)
            loaded += result.inserted
            updated += result.updated
            skipped += result.duplicates_skipped
            status = IngestionStatus.COMPLETED_WITH_ERRORS if rejected else IngestionStatus.COMPLETED
            active_run = replace(
                active_run,
                status=status,
                completed_at=datetime.now(timezone.utc),
                records_received=received,
                records_loaded=loaded,
                records_rejected=rejected,
                records_updated=updated,
                records_skipped_duplicate=skipped,
            )
        except FinOpsError as exc:
            LOGGER.exception("Ingestion run %s failed", run.run_id)
            active_run = replace(
                active_run,
                status=IngestionStatus.FAILED,
                completed_at=datetime.now(timezone.utc),
                records_received=received,
                records_loaded=loaded,
                records_rejected=rejected,
                records_updated=updated,
                records_skipped_duplicate=skipped,
                error_message=str(exc),
            )
        except Exception:
            LOGGER.exception("Unexpected failure in ingestion run %s", run.run_id)
            active_run = replace(
                active_run,
                status=IngestionStatus.FAILED,
                completed_at=datetime.now(timezone.utc),
                records_received=received,
                records_loaded=loaded,
                records_rejected=rejected,
                records_updated=updated,
                records_skipped_duplicate=skipped,
                error_message="Unexpected pipeline failure; see application logs.",
            )

        self._repository.finalize_run(active_run)
        LOGGER.info("Finished ingestion run %s with status %s", run.run_id, active_run.status)
        return ExecutionSummary(active_run, records_transformed=transformed)

    def _flush(
        self,
        valid_records: Iterable[CostRecord],
        rejected_records: Iterable[tuple[RawBillingRecord, tuple[ValidationIssue, ...]]],
    ) -> StorageResult:
        """Persist one processed batch, leaving transaction details to storage."""

        result = self._repository.upsert_cost_records(valid_records)
        self._repository.store_rejections(rejected_records)
        return result
