"""CloudHealth connector for CSV report exports in Phase 1."""

from __future__ import annotations

from models import SourceName

from .csv_connector import CsvConnector


class CloudHealthConnector(CsvConnector):
    """Read a CloudHealth CSV export; mapping happens downstream."""

    source_name = SourceName.CLOUDHEALTH
