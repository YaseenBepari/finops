"""Team-related response DTOs."""

from typing import Optional

from pydantic import BaseModel


class TeamSummary(BaseModel):
    """Team list item."""
    team_id: str
    team_name: str
    business_unit: str = ""
    monthly_cost_usd: float = 0
    cost_trend_pct: float = 0
    resource_count: int = 0
    application_count: int = 0


class TeamDashboard(BaseModel):
    """Full team dashboard data."""
    team: dict
    monthly_cost: float
    previous_month_cost: float
    variance_pct: float
    budget_amount: float = 0
    budget_used_pct: float = 0
    forecast_cost: float = 0
    cost_trend: list[dict]
    applications: list[dict]
    provider_breakdown: list[dict]
    service_breakdown: list[dict]
    top_resources: list[dict]