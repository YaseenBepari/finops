"""Optimization endpoints."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.optimization_repository import OptimizationRepository
from app.schemas.base import BaseResponse
from app.schemas.filters import GlobalFilters
from app.schemas.optimization import OpportunityItem, OpportunitySummary
from app.services.optimization_service import OptimizationService

router = APIRouter(prefix="/optimization", tags=["optimization"])


def _get_service(db: Session = Depends(get_db)) -> OptimizationService:
    return OptimizationService(OptimizationRepository(db))


@router.get("/summary", response_model=BaseResponse[OpportunitySummary])
def get_optimization_summary(service: OptimizationService = Depends(_get_service)):
    """Return optimization KPIs."""
    data = service.get_summary()
    return BaseResponse(data=data)


@router.get("/opportunities", response_model=BaseResponse[list[OpportunityItem]])
def list_opportunities(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    team_ids: Optional[list[str]] = Query(None),
    service: OptimizationService = Depends(_get_service),
):
    """List all optimization opportunities."""
    filters = GlobalFilters(date_from=date_from, date_to=date_to, team_ids=team_ids)
    data = service.list_opportunities(filters)
    return BaseResponse(data=data)
