"""AWS CUR connector for CSV report exports in Phase 1."""

from __future__ import annotations

from models import SourceName

from .csv_connector import CsvConnector


class AwsCurConnector(CsvConnector):
    """Read an AWS Cost and Usage Report CSV; mapping happens downstream."""

    source_name = SourceName.AWS_CUR
