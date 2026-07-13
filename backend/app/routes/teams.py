"""Team endpoints."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.cost_repository import CostRepository
from app.repositories.team_repository import TeamRepository
from app.schemas.base import BaseResponse
from app.schemas.filters import GlobalFilters
from app.schemas.team import TeamDashboard, TeamSummary
from app.services.team_service import TeamService

router = APIRouter(prefix="/teams", tags=["teams"])


def _get_service(db: Session = Depends(get_db)) -> TeamService:
    return TeamService(TeamRepository(db), CostRepository(db))


@router.get("/", response_model=BaseResponse[list[TeamSummary]])
def list_teams(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    service: TeamService = Depends(_get_service),
):
    """List all teams with cost summary."""
    filters = GlobalFilters(date_from=date_from, date_to=date_to)
    data = service.list_teams(filters)
    return BaseResponse(data=data)


@router.get("/{team_id}/dashboard", response_model=BaseResponse[TeamDashboard])
def get_team_dashboard(
    team_id: str,
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    service: TeamService = Depends(_get_service),
):
    """Get full team dashboard data."""
    filters = GlobalFilters(date_from=date_from, date_to=date_to)
    data = service.get_team_dashboard(team_id, filters)
    if not data:
        raise HTTPException(status_code=404, detail=f"Team {team_id} not found")
    return BaseResponse(data=data)