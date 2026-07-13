"""Cost aggregation repository — monthly totals, trends, breakdowns."""

from datetime import date
from decimal import Decimal

from sqlalchemy import func

from app.database.models import AggMonthlyCost, DimProvider, DimTeam
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class CostRepository(BaseRepository):
    """Queries against aggregate cost tables."""

    def get_monthly_total(self, filters: GlobalFilters, target_month: date) -> Decimal:
        """SUM(cost_usd) for a specific month."""
        query = self.db.query(func.sum(AggMonthlyCost.cost_usd)).filter(
            AggMonthlyCost.month_start_date == target_month
        )
        query = self._apply_global_filters(query, filters, AggMonthlyCost, date_column=AggMonthlyCost.month_start_date)
        result = query.scalar()
        return Decimal(str(result)) if result else Decimal("0")

    def get_monthly_trend(self, filters: GlobalFilters, limit: int = 6) -> list[dict]:
        """Monthly cost trend, newest first then reversed."""
        query = (
            self.db.query(
                AggMonthlyCost.month_start_date,
                func.sum(AggMonthlyCost.cost_usd).label("total_cost"),
            )
            .group_by(AggMonthlyCost.month_start_date)
            .order_by(AggMonthlyCost.month_start_date.asc())
        )
        query = self._apply_global_filters(query, filters, AggMonthlyCost, date_column=AggMonthlyCost.month_start_date)
        rows = query.limit(limit).all()
        return [
            {"month": row.month_start_date.strftime("%b"), "cost": float(row.total_cost or 0)}
            for row in rows
        ]

    def get_provider_breakdown(self, filters: GlobalFilters) -> list[dict]:
        """Cost breakdown by provider."""
        query = (
            self.db.query(
                DimProvider.provider_code,
                func.sum(AggMonthlyCost.cost_usd).label("total_cost"),
            )
            .join(DimProvider, DimProvider.id == AggMonthlyCost.provider_id)
            .group_by(DimProvider.provider_code)
            .order_by(func.sum(AggMonthlyCost.cost_usd).desc())
        )
        query = self._apply_global_filters(query, filters, AggMonthlyCost, date_column=AggMonthlyCost.month_start_date)
        return [
            {"provider": row.provider_code, "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

    def get_team_breakdown(self, filters: GlobalFilters) -> list[dict]:
        """Cost breakdown by team."""
        query = (
            self.db.query(
                DimTeam.id,
                DimTeam.team_name,
                func.sum(AggMonthlyCost.cost_usd).label("total_cost"),
            )
            .join(DimTeam, DimTeam.id == AggMonthlyCost.team_id)
            .group_by(DimTeam.id, DimTeam.team_name)
            .order_by(func.sum(AggMonthlyCost.cost_usd).desc())
        )
        query = self._apply_global_filters(query, filters, AggMonthlyCost, date_column=AggMonthlyCost.month_start_date)
        return [
            {"team_id": row.id, "team_name": row.team_name, "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

    def get_team_monthly_trend(self, team_id: str, filters: GlobalFilters) -> list[dict]:
        """Monthly cost trend for a specific team."""
        query = (
            self.db.query(
                AggMonthlyCost.month_start_date,
                func.sum(AggMonthlyCost.cost_usd).label("total_cost"),
            )
            .filter(AggMonthlyCost.team_id == team_id)
            .group_by(AggMonthlyCost.month_start_date)
            .order_by(AggMonthlyCost.month_start_date.asc())
        )
        query = self._apply_global_filters(query, filters, AggMonthlyCost, date_column=AggMonthlyCost.month_start_date)
        return [
            {"month": row.month_start_date.strftime("%b"), "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]

    def get_team_provider_breakdown(self, team_id: str, filters: GlobalFilters) -> list[dict]:
        """Provider breakdown for a specific team."""
        query = (
            self.db.query(
                DimProvider.provider_code,
                func.sum(AggMonthlyCost.cost_usd).label("total_cost"),
            )
            .join(DimProvider, DimProvider.id == AggMonthlyCost.provider_id)
            .filter(AggMonthlyCost.team_id == team_id)
            .group_by(DimProvider.provider_code)
            .order_by(func.sum(AggMonthlyCost.cost_usd).desc())
        )
        query = self._apply_global_filters(query, filters, AggMonthlyCost, date_column=AggMonthlyCost.month_start_date)
        return [
            {"provider": row.provider_code, "cost": float(row.total_cost or 0)}
            for row in query.all()
        ]
