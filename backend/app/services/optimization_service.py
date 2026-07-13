"""Optimization service."""

from app.repositories.optimization_repository import OptimizationRepository
from app.schemas.filters import GlobalFilters
from app.schemas.optimization import OpportunityItem, OpportunitySummary


class OptimizationService:
    """Orchestrates optimization opportunity data."""

    def __init__(self, opt_repo: OptimizationRepository):
        self.opt_repo = opt_repo

    def get_summary(self) -> OpportunitySummary:
        raw = self.opt_repo.get_summary()
        return OpportunitySummary(**raw)

    def list_opportunities(self, filters: GlobalFilters) -> list[OpportunityItem]:
        raw = self.opt_repo.list_opportunities(filters)
        return [OpportunityItem(**o) for o in raw]
