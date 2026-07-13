"""Anomaly and Recommendation repositories."""

from sqlalchemy import func

from app.database.models import Anomaly, DimProvider, DimTeam, Recommendation
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class AnomalyRepository(BaseRepository):
    """Queries for detected anomalies."""

    def list_anomalies(self, filters: GlobalFilters) -> list[dict]:
        """List all anomalies."""
        query = (
            self.db.query(Anomaly, DimTeam.team_name, DimProvider.provider_code)
            .outerjoin(DimTeam, DimTeam.id == Anomaly.team_id)
            .outerjoin(DimProvider, DimProvider.id == Anomaly.provider_id)
            .order_by(Anomaly.anomaly_date.desc())
        )
        query = self._apply_global_filters(query, filters, Anomaly)
        return [
            {
                "id": a.id,
                "date": a.anomaly_date.isoformat(),
                "team": team_name or "",
                "provider": prov_code or "",
                "anomaly_type": a.anomaly_type,
                "baseline_cost": float(a.baseline_cost_usd or 0),
                "actual_cost": float(a.actual_cost_usd or 0),
                "variance_pct": a.variance_pct or 0,
                "severity": a.severity,
                "description": a.description or "",
                "acknowledged": a.acknowledged_at is not None,
                "root_cause": a.root_cause,
            }
            for a, team_name, prov_code in query.all()
        ]

    def get_summary(self) -> dict:
        """Anomaly summary KPIs."""
        total = self.db.query(func.count(Anomaly.id)).scalar() or 0
        high = (
            self.db.query(func.count(Anomaly.id))
            .filter(Anomaly.severity == "HIGH")
            .scalar()
            or 0
        )
        unacked = (
            self.db.query(func.count(Anomaly.id))
            .filter(Anomaly.acknowledged_at.is_(None))
            .scalar()
            or 0
        )
        impact = (
            self.db.query(
                func.sum(Anomaly.actual_cost_usd - Anomaly.baseline_cost_usd)
            ).scalar()
            or 0
        )
        return {
            "total_anomalies": total,
            "high_severity": high,
            "unacknowledged": unacked,
            "total_impact_usd": float(impact),
        }


class RecommendationRepository(BaseRepository):
    """Queries for AI-generated recommendations."""

    def list_recommendations(self) -> list[dict]:
        """List all recommendations."""
        query = (
            self.db.query(Recommendation, DimTeam.team_name, DimProvider.provider_code)
            .outerjoin(DimTeam, DimTeam.id == Recommendation.team_id)
            .outerjoin(DimProvider, DimProvider.id == Recommendation.provider_id)
            .order_by(Recommendation.estimated_savings_usd.desc())
        )
        return [
            {
                "id": r.id,
                "category": r.category,
                "title": r.title,
                "description": r.description,
                "impact": r.impact,
                "estimated_savings": float(r.estimated_savings_usd or 0),
                "team": team_name or "",
                "provider": prov_code or "",
                "action_type": r.action_type or "",
                "confidence_score": r.confidence_score or 0,
                "status": r.status or "pending",
            }
            for r, team_name, prov_code in query.all()
        ]

    def get_summary(self) -> dict:
        """Recommendation summary KPIs."""
        total = self.db.query(func.count(Recommendation.id)).scalar() or 0
        total_savings = (
            self.db.query(func.sum(Recommendation.estimated_savings_usd)).scalar() or 0
        )
        high_impact = (
            self.db.query(func.count(Recommendation.id))
            .filter(Recommendation.impact == "HIGH")
            .scalar()
            or 0
        )
        return {
            "total_recommendations": total,
            "total_estimated_savings": float(total_savings),
            "high_impact_count": high_impact,
        }
