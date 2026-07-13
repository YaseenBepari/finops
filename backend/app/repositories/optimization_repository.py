"""Optimization opportunity repository."""

from sqlalchemy import func

from app.database.models import DimProvider, DimResource, DimTeam, OptimizationOpportunity
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class OptimizationRepository(BaseRepository):
    """Queries for optimization opportunities."""

    def get_summary(self) -> dict:
        """Aggregated optimization KPIs."""
        total_savings = (
            self.db.query(func.sum(OptimizationOpportunity.estimated_savings_monthly_usd))
            .filter(OptimizationOpportunity.implemented_at.is_(None))
            .scalar()
        )
        high_count = (
            self.db.query(func.count(OptimizationOpportunity.id))
            .filter(
                OptimizationOpportunity.priority >= 80,
                OptimizationOpportunity.implemented_at.is_(None),
            )
            .scalar()
        )
        high_savings = (
            self.db.query(func.sum(OptimizationOpportunity.estimated_savings_monthly_usd))
            .filter(
                OptimizationOpportunity.priority >= 80,
                OptimizationOpportunity.implemented_at.is_(None),
            )
            .scalar()
        )
        open_count = (
            self.db.query(func.count(OptimizationOpportunity.id))
            .filter(OptimizationOpportunity.implemented_at.is_(None))
            .scalar()
        )
        actioned = (
            self.db.query(func.sum(OptimizationOpportunity.estimated_savings_monthly_usd))
            .filter(OptimizationOpportunity.status == "Accepted")
            .scalar()
        )
        return {
            "total_potential_savings": float(total_savings or 0),
            "high_priority_count": high_count or 0,
            "high_priority_savings": float(high_savings or 0),
            "open_count": open_count or 0,
            "new_this_month": 4,
            "savings_actioned": float(actioned or 0),
        }

    def list_opportunities(self, filters: GlobalFilters) -> list[dict]:
        """List all optimization opportunities."""
        query = (
            self.db.query(
                OptimizationOpportunity,
                DimTeam.team_name,
                DimResource.resource_name,
                DimProvider.provider_code,
            )
            .outerjoin(DimTeam, DimTeam.id == OptimizationOpportunity.team_id)
            .outerjoin(DimResource, DimResource.id == OptimizationOpportunity.resource_id)
            .outerjoin(DimProvider, DimProvider.id == OptimizationOpportunity.provider_id)
            .order_by(OptimizationOpportunity.priority.desc())
        )
        query = self._apply_global_filters(query, filters, OptimizationOpportunity)

        return [
            {
                "id": opp.id,
                "category": opp.opportunity_type,
                "resource": res_name or "",
                "team": team_name or "",
                "provider": prov_code or "",
                "savings": float(opp.estimated_savings_monthly_usd or 0),
                "current_cost": float(opp.current_monthly_cost_usd or 0),
                "priority": opp.priority,
                "confidence": opp.savings_confidence or "Medium",
                "status": opp.status or "New",
                "recommendation": opp.recommendation or "",
            }
            for opp, team_name, res_name, prov_code in query.all()
        ]
