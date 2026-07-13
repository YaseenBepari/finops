"""Global filter query parameters."""

from datetime import date
from typing import Optional

from pydantic import BaseModel


class GlobalFilters(BaseModel):
    """Parsed global filters from query parameters."""
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    team_ids: Optional[list[str]] = None
    provider_ids: Optional[list[str]] = None
    service_ids: Optional[list[str]] = None
    environment_ids: Optional[list[str]] = None
    region_ids: Optional[list[str]] = None
    application_ids: Optional[list[str]] = None
