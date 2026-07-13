"""Team repository — team queries with cost joins."""

from sqlalchemy import func

from app.database.models import (
    AggMonthlyCost,
    DimApplication,
    DimBusinessUnit,
    DimResource,
    DimTeam,
)
from app.repositories.base import BaseRepository
from app.schemas.filters import GlobalFilters


class TeamRepository(BaseRepository):
    """Queries for team-related data."""

    def list_teams(self, filters: GlobalFilters) -> list[dict]:
        """List teams with cost summary. Single query with LEFT JOIN."""
        latest = self.db.query(func.max(AggMonthlyCost.month_start_date)).scalar()

        query = (
            self.db.query(
                DimTeam.id,
                DimTeam.team_name,
                DimBusinessUnit.business_unit_name,
                func.sum(AggMonthlyCost.cost_usd).label("monthly_cost"),
                func.count(func.distinct(DimResource.id)).label("resource_count"),
            )
            .outerjoin(DimBusinessUnit, DimBusinessUnit.id == DimTeam.business_unit_id)
            .outerjoin(
                AggMonthlyCost,
                (AggMonthlyCost.team_id == DimTeam.id)
                & (AggMonthlyCost.month_start_date == latest),
            )
            .outerjoin(DimResource, DimResource.team_id == DimTeam.id)
            .group_by(DimTeam.id, DimTeam.team_name, DimBusinessUnit.business_unit_name)
            .order_by(func.sum(AggMonthlyCost.cost_usd).desc())
        )

        rows = query.all()
        result = []
        for row in rows:
            app_count = (
                self.db.query(func.count(DimApplication.id))
                .filter(DimApplication.team_id == row.id)
                .scalar()
            )
            result.append(
                {
                    "team_id": row.id,
                    "team_name": row.team_name,
                    "business_unit": row.business_unit_name or "",
                    "monthly_cost_usd": float(row.monthly_cost or 0),
                    "resource_count": row.resource_count or 0,
                    "application_count": app_count or 0,
                }
            )
        return result

    def get_team_by_id(self, team_id: str) -> dict | None:
        """Get team detail."""
        team = self.db.query(DimTeam).filter(DimTeam.id == team_id).first()
        if not team:
            return None
        bu = self.db.query(DimBusinessUnit).filter(DimBusinessUnit.id == team.business_unit_id).first()
        return {
            "id": team.id,
            "name": team.team_name,
            "owner_email": team.owner_email or "",
            "cost_center": team.cost_center or "",
            "business_unit": bu.business_unit_name if bu else "",
        }

    def get_team_applications(self, team_id: str) -> list[dict]:
        """List applications for a team."""
        apps = (
            self.db.query(DimApplication)
            .filter(DimApplication.team_id == team_id)
            .all()
        )
        return [{"id": a.id, "name": a.application_name} for a in apps]

    def get_team_resources(self, team_id: str, limit: int = 10) -> list[dict]:
        """Top resources for a team by cost."""
        resources = (
            self.db.query(DimResource)
            .filter(DimResource.team_id == team_id)
            .order_by(DimResource.last_seen_cost_usd.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "resource_id": r.id,
                "name": r.resource_name,
                "cost_usd": r.last_seen_cost_usd or 0,
            }
            for r in resources
        ]