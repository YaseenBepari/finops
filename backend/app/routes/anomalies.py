"""Anomaly detection endpoints (Phase 6)."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.anomaly_repository import AnomalyRepository
from app.schemas.anomaly import AnomalySummary
from app.schemas.base import BaseResponse
from app.schemas.filters import GlobalFilters
from app.services.anomaly_service import AnomalyService

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


def _get_service(db: Session = Depends(get_db)) -> AnomalyService:
    return AnomalyService(AnomalyRepository(db))


@router.get("", response_model=BaseResponse[AnomalySummary])
def get_anomalies(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    team_ids: Optional[list[str]] = Query(None),
    severity: Optional[str] = Query(None),
    service: AnomalyService = Depends(_get_service),
):
    """Return detected cost anomalies."""
    filters = GlobalFilters(date_from=date_from, date_to=date_to, team_ids=team_ids)
    data = service.get_anomalies(filters)
    return BaseResponse(data=data)
