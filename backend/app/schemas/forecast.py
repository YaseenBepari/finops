"""Forecast response DTOs."""

from typing import Optional

from pydantic import BaseModel


class ForecastPoint(BaseModel):
    """Single forecast data point."""
    month: str
    forecast_amount: float
    lower_bound: float
    upper_bound: float
    actual_amount: Optional[float] = None
    is_forecast: bool = True


class ForecastSummary(BaseModel):
    """Forecast summary with trend data."""
    next_month_forecast: float
    three_month_forecast: float
    forecast_method: str = "LINEAR_REGRESSION"
    confidence_level: str = "Medium"
    history_months_used: int = 6
    trend: list[ForecastPoint]
    team_forecasts: list[dict] = []
