"""Forecast endpoints (Phase 5)."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.cost_repository import CostRepository
from app.repositories.forecast_repository import ForecastRepository
from app.schemas.base import BaseResponse
from app.schemas.filters import GlobalFilters
from app.schemas.forecast import ForecastSummary
from app.services.forecast_service import ForecastService

router = APIRouter(prefix="/forecasts", tags=["forecasts"])


def _get_service(db: Session = Depends(get_db)) -> ForecastService:
    return ForecastService(CostRepository(db), ForecastRepository(db))


@router.get("/cost", response_model=BaseResponse[ForecastSummary])
def get_cost_forecast(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    team_ids: Optional[list[str]] = Query(None),
    service: ForecastService = Depends(_get_service),
):
    """Return cost forecast with actuals + projections."""
    filters = GlobalFilters(date_from=date_from, date_to=date_to, team_ids=team_ids)
    data = service.get_forecast(filters)
    return BaseResponse(data=data)
