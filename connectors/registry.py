"""Registry that selects connectors without coupling the pipeline to classes."""

from __future__ import annotations

from typing import Mapping

from models import SourceName
from utils.exceptions import ConnectorError

from .base_connector import BaseConnector


class ConnectorRegistry:
    """Resolves a source name to a registered connector implementation."""

    def __init__(self, connectors: Mapping[SourceName, BaseConnector]) -> None:
        self._connectors = dict(connectors)

    def get(self, source_name: SourceName) -> BaseConnector:
        """Return the connector for a source or raise a clear unsupported-source error."""

        try:
            return self._connectors[source_name]
        except KeyError as exc:
            raise ConnectorError(f"No connector registered for source: {source_name}") from exc
