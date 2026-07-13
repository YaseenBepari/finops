"""CSV extraction support shared by initial file-based connectors."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from models import RawBillingRecord
from utils.exceptions import ConnectorError

from .base_connector import BaseConnector, ExtractionRequest


class CsvConnector(BaseConnector):
    """Read a header-based UTF-8 CSV file without interpreting its columns."""

    def validate_source(self, request: ExtractionRequest) -> None:
        """Confirm that the configured CSV exists and is a file."""

        source_path = Path(request.source_reference)
        if not source_path.is_file():
            raise ConnectorError(f"CSV source not found: {source_path}")

    def extract(self, request: ExtractionRequest) -> Iterable[RawBillingRecord]:
        """Yield source rows as raw records with one-based CSV row references."""

        self.validate_source(request)
        delimiter = str(request.options.get("delimiter", ","))
        try:
            with Path(request.source_reference).open(encoding="utf-8-sig", newline="") as handle:
                for row_number, row in enumerate(csv.DictReader(handle, delimiter=delimiter), start=2):
                    yield RawBillingRecord(
                        run_id=request.run_id,
                        source_name=request.source_name,
                        provider=request.provider,
                        source_reference=request.source_reference,
                        source_record_reference=str(row_number),
                        extracted_at=datetime.now(timezone.utc),
                        raw_payload=dict(row),
                    )
        except (OSError, csv.Error) as exc:
            raise ConnectorError(f"Unable to read CSV source: {request.source_reference}") from exc
