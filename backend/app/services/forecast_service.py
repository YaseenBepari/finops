"""Forecast service — linear regression cost projection (Phase 5)."""

import math
from datetime import date

from app.repositories.cost_repository import CostRepository
from app.repositories.forecast_repository import ForecastRepository
from app.schemas.filters import GlobalFilters
from app.schemas.forecast import ForecastPoint, ForecastSummary


class ForecastService:
    """
    Generates cost forecasts using:
    1. Pre-computed forecasts from the database (seed data)
    2. Linear regression on historical monthly totals (pure Python)
    """

    def __init__(self, cost_repo: CostRepository, forecast_repo: ForecastRepository):
        self.cost_repo = cost_repo
        self.forecast_repo = forecast_repo

    def _linear_regression(self, values: list[float]) -> tuple[float, float]:
        """Simple linear regression: y = a + b*x. Returns (intercept, slope)."""
        n = len(values)
        if n < 2:
            return (values[0] if values else 0, 0)

        x_mean = (n - 1) / 2
        y_mean = sum(values) / n

        numerator = sum((i - x_mean) * (v - y_mean) for i, v in enumerate(values))
        denominator = sum((i - x_mean) ** 2 for i in range(n))

        slope = numerator / denominator if denominator != 0 else 0
        intercept = y_mean - slope * x_mean
        return intercept, slope

    def get_forecast(self, filters: GlobalFilters) -> ForecastSummary:
        """Build forecast summary combining actuals + projections."""

        # Historical monthly trend (actuals)
        trend = self.cost_repo.get_monthly_trend(filters, limit=12)
        actual_values = [t["cost"] for t in trend]

        # Pre-computed forecasts from DB
        db_forecasts = self.forecast_repo.get_forecasts(filters)
        team_forecasts = self.forecast_repo.get_team_forecasts(filters)

        # Build combined trend: actuals + forecasts
        combined_trend: list[ForecastPoint] = []

        # Add actuals
        for t in trend:
            combined_trend.append(
                ForecastPoint(
                    month=t["month"],
                    forecast_amount=t["cost"],
                    lower_bound=t["cost"],
                    upper_bound=t["cost"],
                    actual_amount=t["cost"],
                    is_forecast=False,
                )
            )

        # Add forecast points
        if db_forecasts:
            for f in db_forecasts:
                combined_trend.append(
                    ForecastPoint(
                        month=f["month"],
                        forecast_amount=f["forecast_amount"],
                        lower_bound=f["lower_bound"],
                        upper_bound=f["upper_bound"],
                        is_forecast=True,
                    )
                )
        elif len(actual_values) >= 2:
            # Fallback: compute linear regression
            intercept, slope = self._linear_regression(actual_values)
            n = len(actual_values)
            months = ["Jul", "Aug", "Sep"]

            for i, m in enumerate(months):
                projected = intercept + slope * (n + i)
                std_err = math.sqrt(
                    sum((v - (intercept + slope * j)) ** 2 for j, v in enumerate(actual_values))
                    / max(n - 2, 1)
                )
                combined_trend.append(
                    ForecastPoint(
                        month=m,
                        forecast_amount=round(projected, 2),
                        lower_bound=round(projected - 1.96 * std_err, 2),
                        upper_bound=round(projected + 1.96 * std_err, 2),
                        is_forecast=True,
                    )
                )

        # Summary values
        forecast_vals = [p.forecast_amount for p in combined_trend if p.is_forecast]
        next_month = forecast_vals[0] if forecast_vals else 0
        three_month = sum(forecast_vals[:3]) if forecast_vals else 0

        return ForecastSummary(
            next_month_forecast=next_month,
            three_month_forecast=three_month,
            forecast_method="LINEAR_REGRESSION",
            confidence_level="Medium",
            history_months_used=len(actual_values),
            trend=combined_trend,
            team_forecasts=team_forecasts,
        )
