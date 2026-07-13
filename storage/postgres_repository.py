"""PostgreSQL implementation of the FinOps storage contract."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict
from typing import Iterable

from models import CostRecord, IngestionRun, RawBillingRecord, ValidationIssue
from utils.exceptions import StorageError

from .base_repository import BaseRepository, StorageResult

LOGGER = logging.getLogger(__name__)


class PostgresRepository(BaseRepository):
    """Persist runs and curated records using short, atomic batch transactions."""

    def __init__(self, dsn: str) -> None:
        self._dsn = dsn

    def _connect(self):
        """Import psycopg lazily so non-storage modules need no database dependency."""

        try:
            import psycopg
        except ImportError as exc:
            raise StorageError("PostgreSQL support requires the 'psycopg' package") from exc
        try:
            return psycopg.connect(self._dsn)
        except Exception as exc:
            raise StorageError("Unable to connect to PostgreSQL") from exc

    def create_run(self, run: IngestionRun) -> None:
        """Create the audit row before source extraction begins."""

        statement = """INSERT INTO ingestion_runs
            (run_id, source_name, source_type, source_reference, provider, status, started_at)
            VALUES (%(run_id)s, %(source_name)s, %(source_type)s, %(source_reference)s,
                    %(provider)s, %(status)s, %(started_at)s)"""
        self._execute(statement, self._run_parameters(run))

    def finalize_run(self, run: IngestionRun) -> None:
        """Write final run metrics after all batches have completed."""

        statement = """UPDATE ingestion_runs SET status=%(status)s, completed_at=%(completed_at)s,
            records_received=%(records_received)s, records_loaded=%(records_loaded)s,
            records_rejected=%(records_rejected)s, records_updated=%(records_updated)s,
            records_skipped_duplicate=%(records_skipped_duplicate)s, error_message=%(error_message)s
            WHERE run_id=%(run_id)s"""
        self._execute(statement, self._run_parameters(run))

    def upsert_cost_records(self, records: Iterable[CostRecord]) -> StorageResult:
        """Insert new records and refresh existing source identities atomically."""

        batch = list(records)
        if not batch:
            return StorageResult()
        keys = [record.deduplication_key for record in batch]
        if any(key is None for key in keys):
            raise StorageError("A cost record is missing its deduplication_key")
        statement = """INSERT INTO cloud_cost_records (
            run_id, source_name, provider, source_record_reference, account_id, usage_date,
            service_name, cost_amount, currency_code, billing_period_start, billing_period_end,
            usage_start_time, usage_end_time, account_name, service_category, resource_id,
            resource_name, resource_type, region, availability_zone, usage_type, operation,
            usage_quantity, usage_unit, cost_type, pricing_model, team_name, application_name,
            environment, cost_center, tags, deduplication_key, first_seen_run_id, last_seen_run_id
        ) VALUES (
            %(run_id)s, %(source_name)s, %(provider)s, %(source_record_reference)s, %(account_id)s,
            %(usage_date)s, %(service_name)s, %(cost_amount)s, %(currency_code)s,
            %(billing_period_start)s, %(billing_period_end)s, %(usage_start_time)s, %(usage_end_time)s,
            %(account_name)s, %(service_category)s, %(resource_id)s, %(resource_name)s,
            %(resource_type)s, %(region)s, %(availability_zone)s, %(usage_type)s, %(operation)s,
            %(usage_quantity)s, %(usage_unit)s, %(cost_type)s, %(pricing_model)s, %(team_name)s,
            %(application_name)s, %(environment)s, %(cost_center)s, %(tags)s,
            %(deduplication_key)s, %(run_id)s, %(run_id)s
        ) ON CONFLICT (deduplication_key) DO UPDATE SET
            cost_amount=EXCLUDED.cost_amount, currency_code=EXCLUDED.currency_code,
            usage_quantity=EXCLUDED.usage_quantity, team_name=EXCLUDED.team_name,
            application_name=EXCLUDED.application_name, environment=EXCLUDED.environment,
            tags=EXCLUDED.tags, last_seen_run_id=EXCLUDED.last_seen_run_id, updated_at=NOW()"""
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute("SELECT deduplication_key FROM cloud_cost_records WHERE deduplication_key = ANY(%s)", (keys,))
                existing = {row[0] for row in cursor.fetchall()}
                cursor.executemany(statement, [self._cost_parameters(record) for record in batch])
            inserted = len(batch) - len(existing)
            LOGGER.info("Stored cost batch: inserted=%s updated=%s", inserted, len(existing))
            return StorageResult(inserted=inserted, updated=len(existing))
        except StorageError:
            raise
        except Exception as exc:
            raise StorageError("Unable to persist cost-record batch") from exc

    def store_rejections(self, entries: Iterable[tuple[RawBillingRecord, tuple[ValidationIssue, ...]]]) -> None:
        """Persist rejected rows without blocking successful records in other batches."""

        rows = list(entries)
        if not rows:
            return
        statement = """INSERT INTO rejected_billing_records
            (run_id, source_name, provider, source_reference, source_record_reference, raw_payload, errors)
            VALUES (%(run_id)s, %(source_name)s, %(provider)s, %(source_reference)s,
                    %(source_record_reference)s, %(raw_payload)s::jsonb, %(errors)s::jsonb)"""
        parameters = []
        for raw, issues in rows:
            parameters.append({
                "run_id": raw.run_id, "source_name": raw.source_name.value, "provider": raw.provider.value,
                "source_reference": raw.source_reference, "source_record_reference": raw.source_record_reference,
                "raw_payload": json.dumps(raw.raw_payload, default=str),
                "errors": json.dumps([asdict(issue) for issue in issues]),
            })
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.executemany(statement, parameters)
        except Exception as exc:
            raise StorageError("Unable to persist rejected billing records") from exc

    def _execute(self, statement: str, parameters: dict[str, object]) -> None:
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute(statement, parameters)
        except Exception as exc:
            raise StorageError("Unable to persist ingestion-run metadata") from exc

    @staticmethod
    def _run_parameters(run: IngestionRun) -> dict[str, object]:
        return {
            "run_id": run.run_id, "source_name": run.source_name.value, "source_type": run.source_type.value,
            "source_reference": run.source_reference, "provider": run.provider.value if run.provider else None,
            "status": run.status.value, "started_at": run.started_at, "completed_at": run.completed_at,
            "records_received": run.records_received, "records_loaded": run.records_loaded,
            "records_rejected": run.records_rejected, "records_updated": run.records_updated,
            "records_skipped_duplicate": run.records_skipped_duplicate, "error_message": run.error_message,
        }

    @staticmethod
    def _cost_parameters(record: CostRecord) -> dict[str, object]:
        parameters = asdict(record)
        for field in ("source_name", "provider", "cost_type", "pricing_model"):
            parameters[field] = parameters[field].value
        parameters["tags"] = json.dumps(record.tags, default=str)
        return parameters
