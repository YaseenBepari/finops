"""Technical cleaning of raw source values before canonical mapping."""

from __future__ import annotations

from typing import Any, Mapping

from utils.helpers import clean_text


class RecordCleaner:
    """Apply source-agnostic cleanup without changing business meaning."""

    def clean(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        """Strip textual values and convert empty strings to None."""

        return {key.strip(): clean_text(value) if isinstance(value, str) else value for key, value in payload.items()}
