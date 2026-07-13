"""Forecast repository."""

from sqlalchemy import func

from app.database.models import DimTeam, ForecastCost
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class ForecastRepository(BaseRepository):
    """Queries for forecast data."""

    def get_forecasts(self, filters: GlobalFilters) -> list[dict]:
        """Get all forecast data points (global — no team filter)."""
        query = (
            self.db.query(ForecastCost)
            .filter(ForecastCost.team_id.is_(None))
            .order_by(ForecastCost.forecast_date.asc())
        )
        return [
            {
                "month": f.forecast_date.strftime("%b %Y"),
                "forecast_amount": float(f.forecast_amount_usd),
                "lower_bound": float(f.confidence_lower_bound_usd or 0),
                "upper_bound": float(f.confidence_upper_bound_usd or 0),
                "method": f.forecast_method,
                "history_months": f.history_months_used,
            }
            for f in query.all()
        ]

    def get_team_forecasts(self, filters: GlobalFilters) -> list[dict]:
        """Get per-team forecast summaries."""
        query = (
            self.db.query(
                ForecastCost,
                DimTeam.team_name,
            )
            .join(DimTeam, DimTeam.id == ForecastCost.team_id)
            .filter(ForecastCost.team_id.isnot(None))
            .order_by(DimTeam.team_name, ForecastCost.forecast_date.asc())
        )
        results = {}
        for fc, team_name in query.all():
            if team_name not in results:
                results[team_name] = {
                    "team_name": team_name,
                    "forecasts": [],
                }
            results[team_name]["forecasts"].append(
                {
                    "month": fc.forecast_date.strftime("%b %Y"),
                    "amount": float(fc.forecast_amount_usd),
                    "lower": float(fc.confidence_lower_bound_usd or 0),
                    "upper": float(fc.confidence_upper_bound_usd or 0),
                }
            )
        return list(results.values())
