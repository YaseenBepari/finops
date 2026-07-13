"""Controlled vocabulary used throughout the FinOps ingestion pipeline."""

from __future__ import annotations

from enum import StrEnum


class CloudProvider(StrEnum):
    """Cloud providers supported by normalized cost records."""

    AWS = "AWS"
    AZURE = "AZURE"
    GCP = "GCP"


class SourceName(StrEnum):
    """Supported and planned upstream data sources."""

    CLOUDHEALTH = "CLOUDHEALTH"
    AWS_CUR = "AWS_CUR"
    AZURE = "AZURE"
    GCP = "GCP"
    SNOWFLAKE = "SNOWFLAKE"
    SERVICENOW = "SERVICENOW"


class SourceType(StrEnum):
    """Mechanisms through which a connector obtains data."""

    API = "API"
    CSV = "CSV"
    S3 = "S3"
    DATABASE = "DATABASE"


class IngestionStatus(StrEnum):
    """Lifecycle states for an ingestion run."""

    STARTED = "STARTED"
    COMPLETED = "COMPLETED"
    COMPLETED_WITH_ERRORS = "COMPLETED_WITH_ERRORS"
    FAILED = "FAILED"


class CostType(StrEnum):
    """Financial classifications for a normalized cloud cost."""

    USAGE = "USAGE"
    TAX = "TAX"
    CREDIT = "CREDIT"
    REFUND = "REFUND"
    ADJUSTMENT = "ADJUSTMENT"


class PricingModel(StrEnum):
    """Commercial models that may apply to cloud usage."""

    ON_DEMAND = "ON_DEMAND"
    RESERVED = "RESERVED"
    SAVINGS_PLAN = "SAVINGS_PLAN"
    SPOT = "SPOT"
    COMMITTED_USE = "COMMITTED_USE"
    OTHER = "OTHER"
