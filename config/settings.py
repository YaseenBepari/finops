"""Load strongly typed application settings from a JSON-compatible YAML file."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from utils.exceptions import ConfigurationError


@dataclass(frozen=True, slots=True)
class DatabaseSettings:
    """PostgreSQL connection and write settings."""

    dsn: str
    batch_size: int = 500


@dataclass(frozen=True, slots=True)
class ApplicationSettings:
    """Settings required to construct the Phase 1 pipeline."""

    database: DatabaseSettings
    log_level: str = "INFO"


def load_json_yaml(path: Path) -> dict[str, Any]:
    """Read JSON syntax stored in a .yaml file, avoiding a parser dependency.

    JSON is valid YAML, so configuration remains YAML-compatible while this
    hackathon project remains runnable with the Python standard library.
    """

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigurationError(f"Unable to load configuration: {path}") from exc


def load_settings(path: str | Path) -> ApplicationSettings:
    """Load application settings and validate the required database DSN."""

    document = load_json_yaml(Path(path))
    database = document.get("database", {})
    dsn = database.get("dsn")
    if not isinstance(dsn, str) or not dsn.strip():
        raise ConfigurationError("database.dsn must be configured")
    batch_size = database.get("batch_size", 500)
    if not isinstance(batch_size, int) or batch_size < 1:
        raise ConfigurationError("database.batch_size must be a positive integer")
    return ApplicationSettings(DatabaseSettings(dsn, batch_size), document.get("log_level", "INFO"))
