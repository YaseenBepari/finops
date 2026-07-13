"""Command-line entry point for Phase 1 FinOps billing ingestion."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from config.settings import load_json_yaml, load_settings
from connectors import AwsCurConnector, CloudHealthConnector, ConnectorRegistry, ExtractionRequest
from models import CloudProvider, IngestionRun, IngestionStatus, SourceName, SourceType
from pipeline import FinOpsPipeline
from storage import PostgresRepository
from transforms import CostNormalizer, CostRecordValidator
from utils.identifiers import new_run_id
from utils.logger import configure_logging

PROJECT_ROOT = Path(__file__).resolve().parent


def parse_arguments() -> argparse.Namespace:
    """Parse the minimal explicit inputs needed to run a CSV ingestion."""

    parser = argparse.ArgumentParser(description="Load Cloud FinOps billing data into PostgreSQL.")
    parser.add_argument("--source", required=True, choices=[SourceName.AWS_CUR.value, SourceName.CLOUDHEALTH.value])
    parser.add_argument("--provider", default=CloudProvider.AWS.value, choices=[member.value for member in CloudProvider])
    parser.add_argument("--file", required=True, help="Path to an AWS CUR or CloudHealth CSV export.")
    parser.add_argument("--config", default=str(PROJECT_ROOT / "config" / "application.yaml"))
    return parser.parse_args()


def main() -> int:
    """Construct dependencies, execute one run, print its summary, and return an exit code."""

    arguments = parse_arguments()
    settings = load_settings(arguments.config)
    configure_logging(settings.log_level)
    mappings = load_json_yaml(PROJECT_ROOT / "config" / "provider_mappings.yaml")
    rules = load_json_yaml(PROJECT_ROOT / "config" / "validation_rules.yaml")

    source_name = SourceName(arguments.source)
    provider = CloudProvider(arguments.provider)
    connector_registry = ConnectorRegistry({
        SourceName.AWS_CUR: AwsCurConnector(),
        SourceName.CLOUDHEALTH: CloudHealthConnector(),
    })
    pipeline = FinOpsPipeline(
        connector_registry=connector_registry,
        normalizer=CostNormalizer(mappings),
        validator=CostRecordValidator(rules["supported_currencies"]),
        repository=PostgresRepository(settings.database.dsn),
        batch_size=settings.database.batch_size,
    )
    run = IngestionRun(
        run_id=new_run_id(),
        source_name=source_name,
        source_type=SourceType.CSV,
        source_reference=arguments.file,
        provider=provider,
        status=IngestionStatus.STARTED,
        started_at=datetime.now(timezone.utc),
    )
    summary = pipeline.run(run, ExtractionRequest(
        run_id=run.run_id,
        source_name=source_name,
        provider=provider,
        source_reference=arguments.file,
    ))
    print_execution_summary(summary)
    return 0 if summary.run.status != IngestionStatus.FAILED else 1


def print_execution_summary(summary) -> None:
    """Present the pipeline outcome while keeping formatting out of pipeline.py."""

    run = summary.run
    print(
        "\nFinOps Billing Ingestion Summary\n"
        f"Run ID: {run.run_id}\n"
        f"Status: {run.status}\n"
        f"Source: {run.source_name}\n"
        f"Records received: {run.records_received}\n"
        f"Records transformed: {summary.records_transformed}\n"
        f"Records loaded: {run.records_loaded}\n"
        f"Records updated: {run.records_updated}\n"
        f"Records rejected: {run.records_rejected}\n"
        f"Duplicates skipped: {run.records_skipped_duplicate}"
    )
    if run.error_message:
        print(f"Error: {run.error_message}")


if __name__ == "__main__":
    raise SystemExit(main())
