"""Base repository with shared filter logic."""

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.schemas.filters import GlobalFilters


class BaseRepository:
    """Abstract base providing global filter application."""

    def __init__(self, db: Session):
        self.db = db

    def _apply_global_filters(self, query, filters: GlobalFilters, model, date_column=None):
        """Apply GlobalFilters to a SQLAlchemy query."""
        conditions = []

        if date_column is not None:
            if filters.date_from:
                conditions.append(date_column >= filters.date_from)
            if filters.date_to:
                conditions.append(date_column <= filters.date_to)

        if filters.team_ids and hasattr(model, "team_id"):
            conditions.append(model.team_id.in_(filters.team_ids))

        if filters.provider_ids and hasattr(model, "provider_id"):
            conditions.append(model.provider_id.in_(filters.provider_ids))

        if filters.service_ids and hasattr(model, "service_id"):
            conditions.append(model.service_id.in_(filters.service_ids))

        if filters.environment_ids and hasattr(model, "environment_id"):
            conditions.append(model.environment_id.in_(filters.environment_ids))

        if filters.application_ids and hasattr(model, "application_id"):
            conditions.append(model.application_id.in_(filters.application_ids))

        if conditions:
            query = query.filter(and_(*conditions))

        return query
