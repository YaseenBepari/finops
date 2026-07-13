"""Models used to represent validation outcomes without raising record-level errors."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, TypeVar


T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """Describes one field or business-rule violation."""

    code: str
    message: str
    field_name: str | None = None


@dataclass(frozen=True, slots=True)
class ValidationResult(Generic[T]):
    """Contains either a validated value or one or more validation issues."""

    value: T | None
    issues: tuple[ValidationIssue, ...] = field(default_factory=tuple)

    @property
    def is_valid(self) -> bool:
        """Return whether validation completed without any issues."""

        return self.value is not None and not self.issues
