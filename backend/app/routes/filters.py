"""GET /api/v1/filters — filter metadata for the GlobalFilterBar."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.filter_repository import FilterRepository
from app.schemas.base import BaseResponse
from app.schemas.cost import FilterMetadata
from app.services.filter_service import FilterService

router = APIRouter(tags=["filters"])


def _get_service(db: Session = Depends(get_db)) -> FilterService:
    return FilterService(FilterRepository(db))


@router.get("/filters", response_model=BaseResponse[FilterMetadata])
def get_filters(service: FilterService = Depends(_get_service)):
    """Return available filter values for the dashboard."""
    data = service.get_filter_metadata()
    return BaseResponse(data=data)
