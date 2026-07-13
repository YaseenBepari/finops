"""Validation of normalized records against the common FinOps contract."""

from __future__ import annotations

from decimal import Decimal
from typing import Collection

from models import CostRecord, ValidationIssue, ValidationResult


class CostRecordValidator:
    """Validate required fields and a deliberately small set of financial rules."""

    def __init__(self, supported_currencies: Collection[str]) -> None:
        self._supported_currencies = frozenset(supported_currencies)

    def validate(self, record: CostRecord) -> ValidationResult[CostRecord]:
        """Return structured issues instead of throwing record-level validation errors."""

        issues: list[ValidationIssue] = []
        for field_name in ("account_id", "usage_date", "service_name", "currency_code"):
            if not getattr(record, field_name):
                issues.append(ValidationIssue("REQUIRED_FIELD", f"{field_name} is required", field_name))
        if record.currency_code not in self._supported_currencies:
            issues.append(ValidationIssue("UNSUPPORTED_CURRENCY", "currency_code is not supported", "currency_code"))
        if not isinstance(record.cost_amount, Decimal):
            issues.append(ValidationIssue("INVALID_COST", "cost_amount must be Decimal", "cost_amount"))
        return ValidationResult(record if not issues else None, tuple(issues))
