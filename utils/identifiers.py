"""Stable identifiers used for ingestion lineage and deduplication."""

from __future__ import annotations

from hashlib import sha256
from uuid import UUID, uuid4


def new_run_id() -> UUID:
    """Create a unique ingestion-run identifier."""

    return uuid4()


def stable_hash(parts: list[object | None]) -> str:
    """Build a deterministic SHA-256 identity from ordered business fields."""

    value = "|".join("" if part is None else str(part) for part in parts)
    return sha256(value.encode("utf-8")).hexdigest()
