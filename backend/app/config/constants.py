"""Application-wide enums and constants."""

from enum import Enum


class Provider(str, Enum):
    AWS = "AWS"
    AZURE = "Azure"
    GCP = "GCP"


class Environment(str, Enum):
    PRODUCTION = "prod"
    STAGING = "staging"
    DEVELOPMENT = "dev"


class AnomalyType(str, Enum):
    SPIKE = "SPIKE"
    DROP = "DROP"
    TREND_CHANGE = "TREND_CHANGE"
    OUTLIER = "OUTLIER"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class OpportunityType(str, Enum):
    RIGHTSIZING = "Rightsizing"
    IDLE_RESOURCE = "Idle Resource"
    UNUSED_STORAGE = "Unused Storage"
    UNUSED_LICENSE = "Unused License"
    RESERVED_INSTANCE = "Reserved Instance"
    COMMITMENT_DISCOUNT = "Commitment Discount"


class OpportunityStatus(str, Enum):
    NEW = "New"
    INVESTIGATING = "Investigating"
    ACCEPTED = "Accepted"
    IMPLEMENTED = "Implemented"
    DISMISSED = "Dismissed"


class ForecastMethod(str, Enum):
    LINEAR_REGRESSION = "LINEAR_REGRESSION"
    EXPONENTIAL_SMOOTHING = "EXPONENTIAL_SMOOTHING"
    MOVING_AVERAGE = "MOVING_AVERAGE"


class Confidence(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


# Default pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
