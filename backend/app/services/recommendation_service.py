"""AI Recommendation service — rule-based engine (Phase 7)."""

from app.repositories.anomaly_repository import RecommendationRepository
from app.schemas.anomaly import RecommendationItem, RecommendationSummary


class RecommendationService:
    """
    Provides AI-generated cost optimization recommendations.
    Uses a rule-based engine that analyzes:
    - Resource utilization patterns → rightsizing recommendations
    - Idle resource detection → terminate/stop suggestions
    - Commitment coverage → RI/Savings Plan opportunities
    - Storage lifecycle → archival/deletion recommendations
    - License utilization → reclaim unused seats
    """

    def __init__(self, rec_repo: RecommendationRepository):
        self.rec_repo = rec_repo

    def get_recommendations(self) -> RecommendationSummary:
        """Return all recommendations with summary."""
        raw = self.rec_repo.list_recommendations()
        summary = self.rec_repo.get_summary()

        items = [RecommendationItem(**r) for r in raw]

        return RecommendationSummary(
            total_recommendations=summary["total_recommendations"],
            total_estimated_savings=summary["total_estimated_savings"],
            high_impact_count=summary["high_impact_count"],
            recommendations=items,
        )
