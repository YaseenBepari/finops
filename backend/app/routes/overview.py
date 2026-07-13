"""GET /api/v1/overview — executive dashboard."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.cost_repository import CostRepository
from app.repositories.optimization_repository import OptimizationRepository
from app.schemas.base import BaseResponse
from app.schemas.cost import OverviewData
from app.schemas.filters import GlobalFilters
from app.services.overview_service import OverviewService

router = APIRouter(tags=["overview"])


def _get_service(db: Session = Depends(get_db)) -> OverviewService:
    return OverviewService(CostRepository(db), OptimizationRepository(db))


@router.get("/overview", response_model=BaseResponse[OverviewData])
def get_overview(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    team_ids: Optional[list[str]] = Query(None),
    providers: Optional[list[str]] = Query(None),
    service: OverviewService = Depends(_get_service),
):
    """Return executive overview dashboard data."""
    filters = GlobalFilters(
        date_from=date_from,
        date_to=date_to,
        team_ids=team_ids,
        provider_ids=providers,
    )
    data = service.get_overview(filters)
    return BaseResponse(data=data)
