"""Cost-related response DTOs."""

from typing import Optional

from pydantic import BaseModel


class TrendPoint(BaseModel):
    """Single point on a cost trend chart."""
    label: str
    cost: float
    previous: Optional[float] = None
    usage: Optional[float] = None


class BreakdownItem(BaseModel):
    """Single item in a cost breakdown."""
    name: str
    value: float
    change: float = 0.0
    color: str = "#3b82f6"
    pct: Optional[float] = None


class OverviewData(BaseModel):
    """Executive overview dashboard data."""
    current_month_cost: float
    previous_month_cost: float
    variance_pct: float
    forecast_cost: float
    budget_total: float
    budget_used_pct: float
    budget_remaining: float
    potential_savings: float
    opportunity_count: int
    monthly_trend: list[TrendPoint]
    provider_breakdown: list[BreakdownItem]
    team_breakdown: list[BreakdownItem]
    daily_burn_rate: float
    data_quality_score: float = 95.2


class FilterMetadata(BaseModel):
    """Available filter values."""
    teams: list[dict]
    providers: list[dict]
    services: list[dict]
    environments: list[dict]
    regions: list[dict]
    applications: list[dict]
    date_range: dict
