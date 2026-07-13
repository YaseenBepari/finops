"""SQLAlchemy ORM models — maps to the schema designed in Phase 2.2."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)

from app.database.connection import Base


def _uuid() -> str:
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Dimension tables
# ---------------------------------------------------------------------------

class DimProvider(Base):
    __tablename__ = "dim_providers"
    id = Column(String(36), primary_key=True, default=_uuid)
    provider_code = Column(String(20), unique=True, nullable=False)
    provider_name = Column(String(100), nullable=False)


class DimService(Base):
    __tablename__ = "dim_services"
    id = Column(String(36), primary_key=True, default=_uuid)
    service_code = Column(String(50), nullable=False)
    service_name = Column(String(100), nullable=False)
    provider_id = Column(String(36), ForeignKey("dim_providers.id"))


class DimRegion(Base):
    __tablename__ = "dim_regions"
    id = Column(String(36), primary_key=True, default=_uuid)
    region_code = Column(String(50), nullable=False)
    region_name = Column(String(100), nullable=False)
    provider_id = Column(String(36), ForeignKey("dim_providers.id"))


class DimEnvironment(Base):
    __tablename__ = "dim_environments"
    id = Column(String(36), primary_key=True, default=_uuid)
    environment_code = Column(String(20), unique=True, nullable=False)
    environment_name = Column(String(50), nullable=False)


class DimBusinessUnit(Base):
    __tablename__ = "dim_business_units"
    id = Column(String(36), primary_key=True, default=_uuid)
    business_unit_code = Column(String(50), unique=True, nullable=False)
    business_unit_name = Column(String(100), nullable=False)
    owner_email = Column(String(255))
    is_active = Column(Boolean, default=True)


class DimTeam(Base):
    __tablename__ = "dim_teams"
    id = Column(String(36), primary_key=True, default=_uuid)
    team_code = Column(String(50), unique=True, nullable=False)
    team_name = Column(String(100), nullable=False)
    business_unit_id = Column(String(36), ForeignKey("dim_business_units.id"))
    owner_email = Column(String(255))
    cost_center = Column(String(50))
    is_active = Column(Boolean, default=True)


class DimApplication(Base):
    __tablename__ = "dim_applications"
    id = Column(String(36), primary_key=True, default=_uuid)
    application_code = Column(String(50), unique=True, nullable=False)
    application_name = Column(String(100), nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"))
    business_unit_id = Column(String(36), ForeignKey("dim_business_units.id"))
    owner_email = Column(String(255))
    is_active = Column(Boolean, default=True)


class DimResource(Base):
    __tablename__ = "dim_resources"
    id = Column(String(36), primary_key=True, default=_uuid)
    resource_identifier = Column(String(255), nullable=False)
    resource_name = Column(String(255), nullable=False)
    resource_type = Column(String(100))
    provider_id = Column(String(36), ForeignKey("dim_providers.id"))
    service_id = Column(String(36), ForeignKey("dim_services.id"))
    region_id = Column(String(36), ForeignKey("dim_regions.id"))
    team_id = Column(String(36), ForeignKey("dim_teams.id"))
    application_id = Column(String(36), ForeignKey("dim_applications.id"))
    environment_id = Column(String(36), ForeignKey("dim_environments.id"))
    status = Column(String(20), default="active")
    last_seen_cost_usd = Column(Float, default=0)
    is_deleted = Column(Boolean, default=False)


# ---------------------------------------------------------------------------
# Aggregate tables
# ---------------------------------------------------------------------------

class AggMonthlyCost(Base):
    __tablename__ = "agg_monthly_cost"
    id = Column(String(36), primary_key=True, default=_uuid)
    month_start_date = Column(Date, nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"))
    application_id = Column(String(36), ForeignKey("dim_applications.id"))
    provider_id = Column(String(36), ForeignKey("dim_providers.id"))
    service_id = Column(String(36), ForeignKey("dim_services.id"))
    environment_id = Column(String(36), ForeignKey("dim_environments.id"))
    region_id = Column(String(36), ForeignKey("dim_regions.id"))
    business_unit_id = Column(String(36), ForeignKey("dim_business_units.id"))
    cost_usd = Column(Numeric(14, 2), nullable=False, default=0)
    usage_quantity = Column(Float, default=0)
    record_count = Column(Integer, default=1)
    computed_at = Column(DateTime, default=datetime.utcnow)


class AggDailyCost(Base):
    __tablename__ = "agg_daily_cost"
    id = Column(String(36), primary_key=True, default=_uuid)
    cost_date = Column(Date, nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"))
    application_id = Column(String(36), ForeignKey("dim_applications.id"))
    provider_id = Column(String(36), ForeignKey("dim_providers.id"))
    service_id = Column(String(36), ForeignKey("dim_services.id"))
    environment_id = Column(String(36), ForeignKey("dim_environments.id"))
    region_id = Column(String(36), ForeignKey("dim_regions.id"))
    resource_id = Column(String(36), ForeignKey("dim_resources.id"), nullable=True)
    business_unit_id = Column(String(36), ForeignKey("dim_business_units.id"))
    cost_usd = Column(Numeric(14, 2), nullable=False, default=0)
    usage_quantity = Column(Float, default=0)
    record_count = Column(Integer, default=1)
    computed_at = Column(DateTime, default=datetime.utcnow)


# ---------------------------------------------------------------------------
# Intelligence tables
# ---------------------------------------------------------------------------

class ForecastCost(Base):
    __tablename__ = "forecast_costs"
    id = Column(String(36), primary_key=True, default=_uuid)
    forecast_date = Column(Date, nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"), nullable=True)
    provider_id = Column(String(36), ForeignKey("dim_providers.id"), nullable=True)
    service_id = Column(String(36), ForeignKey("dim_services.id"), nullable=True)
    forecast_amount_usd = Column(Numeric(14, 2), nullable=False)
    forecast_method = Column(String(50), default="LINEAR_REGRESSION")
    confidence_lower_bound_usd = Column(Numeric(14, 2))
    confidence_upper_bound_usd = Column(Numeric(14, 2))
    history_months_used = Column(Integer, default=6)
    generated_at = Column(DateTime, default=datetime.utcnow)


class Anomaly(Base):
    __tablename__ = "anomalies"
    id = Column(String(36), primary_key=True, default=_uuid)
    anomaly_date = Column(Date, nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"), nullable=True)
    application_id = Column(String(36), ForeignKey("dim_applications.id"), nullable=True)
    resource_id = Column(String(36), ForeignKey("dim_resources.id"), nullable=True)
    provider_id = Column(String(36), ForeignKey("dim_providers.id"), nullable=True)
    anomaly_type = Column(String(30), nullable=False)
    baseline_cost_usd = Column(Numeric(14, 2))
    actual_cost_usd = Column(Numeric(14, 2))
    variance_pct = Column(Float)
    severity = Column(String(10), nullable=False)
    description = Column(Text)
    detected_at = Column(DateTime, default=datetime.utcnow)
    acknowledged_at = Column(DateTime, nullable=True)
    root_cause = Column(Text, nullable=True)


class OptimizationOpportunity(Base):
    __tablename__ = "optimization_opportunities"
    id = Column(String(36), primary_key=True, default=_uuid)
    opportunity_type = Column(String(50), nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"), nullable=True)
    resource_id = Column(String(36), ForeignKey("dim_resources.id"), nullable=True)
    service_id = Column(String(36), ForeignKey("dim_services.id"), nullable=True)
    provider_id = Column(String(36), ForeignKey("dim_providers.id"), nullable=True)
    current_monthly_cost_usd = Column(Numeric(14, 2))
    estimated_savings_monthly_usd = Column(Numeric(14, 2))
    savings_confidence = Column(String(10), default="Medium")
    recommendation = Column(Text)
    priority = Column(Integer, default=50)
    status = Column(String(20), default="New")
    detected_at = Column(DateTime, default=datetime.utcnow)
    implemented_at = Column(DateTime, nullable=True)


class BudgetTarget(Base):
    __tablename__ = "budget_targets"
    id = Column(String(36), primary_key=True, default=_uuid)
    month_start_date = Column(Date, nullable=False)
    team_id = Column(String(36), ForeignKey("dim_teams.id"), nullable=True)
    business_unit_id = Column(String(36), ForeignKey("dim_business_units.id"), nullable=True)
    budget_amount_usd = Column(Numeric(14, 2), nullable=False)
    alerting_threshold_pct = Column(Float, default=85.0)
    set_by = Column(String(255))
    set_at = Column(DateTime, default=datetime.utcnow)


class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(String(36), primary_key=True, default=_uuid)
    category = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    impact = Column(String(10), default="MEDIUM")
    estimated_savings_usd = Column(Numeric(14, 2), default=0)
    team_id = Column(String(36), ForeignKey("dim_teams.id"), nullable=True)
    resource_id = Column(String(36), ForeignKey("dim_resources.id"), nullable=True)
    provider_id = Column(String(36), ForeignKey("dim_providers.id"), nullable=True)
    action_type = Column(String(50))
    confidence_score = Column(Float, default=0.7)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)