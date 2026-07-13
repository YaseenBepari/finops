"""Canonical, provider-neutral FinOps cost record."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Mapping
from uuid import UUID

from .enums import CloudProvider, CostType, PricingModel, SourceName


@dataclass(frozen=True, slots=True)
class CostRecord:
    """Represents one validated, normalized cloud billing line item.

    Required attributes define the minimum grain for dashboard reporting. Optional
    dimensions retain source detail without forcing incomplete records to invent it.
    """

    run_id: UUID
    source_name: SourceName
    provider: CloudProvider
    source_record_reference: str
    account_id: str
    usage_date: date
    service_name: str
    cost_amount: Decimal
    currency_code: str
    billing_period_start: date | None = None
    billing_period_end: date | None = None
    usage_start_time: datetime | None = None
    usage_end_time: datetime | None = None
    account_name: str | None = None
    service_category: str | None = None
    resource_id: str | None = None
    resource_name: str | None = None
    resource_type: str | None = None
    region: str | None = None
    availability_zone: str | None = None
    usage_type: str | None = None
    operation: str | None = None
    usage_quantity: Decimal | None = None
    usage_unit: str | None = None
    cost_type: CostType = CostType.USAGE
    pricing_model: PricingModel = PricingModel.OTHER
    team_name: str = "Unallocated"
    application_name: str = "Unallocated"
    environment: str = "Unknown"
    cost_center: str | None = None
    tags: Mapping[str, Any] = field(default_factory=dict)
    deduplication_key: str | None = None
