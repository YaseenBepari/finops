"""Mapping-based conversion from raw source records to the common cost schema."""

from __future__ import annotations

from dataclasses import replace
from typing import Any, Mapping

from models import CloudProvider, CostRecord, CostType, PricingModel, RawBillingRecord, SourceName
from utils.exceptions import TransformationError
from utils.helpers import clean_text, parse_date, parse_datetime, parse_decimal
from utils.identifiers import stable_hash

from .cleaner import RecordCleaner


class CostNormalizer:
    """Normalize mapped source records while keeping provider rules outside the pipeline."""

    def __init__(self, mappings: Mapping[str, Mapping[str, str]], cleaner: RecordCleaner | None = None) -> None:
        self._mappings = mappings
        self._cleaner = cleaner or RecordCleaner()

    def normalize(self, raw: RawBillingRecord) -> CostRecord:
        """Map a raw billing row into the provider-neutral CostRecord contract."""

        mapping = self._mappings.get(raw.source_name.value)
        if mapping is None:
            raise TransformationError(f"No field mapping configured for {raw.source_name}")
        values = self._cleaner.clean(raw.raw_payload)

        def value(name: str) -> Any:
            column = mapping.get(name)
            return values.get(column) if column else None

        usage_start = parse_datetime(value("usage_start_time"))
        usage_date = parse_date(value("usage_date")) or (usage_start.date() if usage_start else None)
        if usage_date is None:
            raise TransformationError("Unable to derive usage_date")
        cost = parse_decimal(value("cost_amount"))
        if cost is None:
            raise TransformationError("Unable to parse cost_amount")
        account_id = clean_text(value("account_id"))
        service_name = clean_text(value("service_name"))
        currency = (clean_text(value("currency_code")) or "").upper()
        if not account_id or not service_name or not currency:
            raise TransformationError("Missing account_id, service_name, or currency_code")

        cost_type = self._cost_type(value("cost_type"))
        pricing_model = self._pricing_model(value("pricing_model"))
        resource_id = clean_text(value("resource_id"))
        record = CostRecord(
            run_id=raw.run_id,
            source_name=raw.source_name,
            provider=raw.provider,
            source_record_reference=raw.source_record_reference,
            account_id=account_id,
            usage_date=usage_date,
            service_name=service_name,
            cost_amount=cost,
            currency_code=currency,
            usage_start_time=usage_start,
            usage_end_time=parse_datetime(value("usage_end_time")),
            account_name=clean_text(value("account_name")),
            service_category=clean_text(value("service_category")),
            resource_id=resource_id or "Unallocated",
            resource_name=clean_text(value("resource_name")) or "Unknown",
            resource_type=clean_text(value("resource_type")) or "Unknown",
            region=clean_text(value("region")) or "Global",
            usage_type=clean_text(value("usage_type")),
            operation=clean_text(value("operation")),
            usage_quantity=parse_decimal(value("usage_quantity")),
            usage_unit=clean_text(value("usage_unit")),
            cost_type=cost_type,
            pricing_model=pricing_model,
            team_name=clean_text(value("team_name")) or "Unallocated",
            application_name=clean_text(value("application_name")) or "Unallocated",
            environment=self._environment(value("environment")),
            tags={key: item for key, item in values.items() if key.lower().startswith("resource_tags_")},
        )
        return replace(record, deduplication_key=stable_hash([
            raw.source_name, raw.provider, raw.source_reference, raw.source_record_reference,
            record.account_id, record.usage_date, record.service_name, record.resource_id,
        ]))

    @staticmethod
    def _cost_type(value: object | None) -> CostType:
        text = (clean_text(value) or "").upper()
        if "CREDIT" in text:
            return CostType.CREDIT
        if "REFUND" in text:
            return CostType.REFUND
        if "TAX" in text:
            return CostType.TAX
        if "ADJUST" in text:
            return CostType.ADJUSTMENT
        return CostType.USAGE

    @staticmethod
    def _pricing_model(value: object | None) -> PricingModel:
        text = (clean_text(value) or "").upper().replace(" ", "_")
        return PricingModel(text) if text in PricingModel._value2member_map_ else PricingModel.OTHER

    @staticmethod
    def _environment(value: object | None) -> str:
        aliases = {"PROD": "Production", "PRODUCTION": "Production", "DEV": "Development", "DEVELOPMENT": "Development", "STAGE": "Staging", "STAGING": "Staging", "TEST": "Test", "SANDBOX": "Sandbox", "SHARED": "Shared"}
        return aliases.get((clean_text(value) or "").upper(), "Unknown")
