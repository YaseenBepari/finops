"""Filter metadata repository."""

from sqlalchemy import func

from app.database.models import (
    AggMonthlyCost,
    DimApplication,
    DimEnvironment,
    DimProvider,
    DimRegion,
    DimService,
    DimTeam,
)
from app.repositories.base import BaseRepository


class FilterRepository(BaseRepository):
    """Provides distinct filter values for the GlobalFilterBar."""

    def get_teams(self) -> list[dict]:
        rows = self.db.query(DimTeam).filter(DimTeam.is_active == True).all()
        return [{"id": t.id, "name": t.team_name} for t in rows]

    def get_providers(self) -> list[dict]:
        rows = self.db.query(DimProvider).all()
        return [{"id": p.id, "name": p.provider_name, "code": p.provider_code} for p in rows]

    def get_services(self) -> list[dict]:
        rows = self.db.query(DimService).all()
        return [{"id": s.id, "name": s.service_name, "code": s.service_code} for s in rows]

    def get_environments(self) -> list[dict]:
        rows = self.db.query(DimEnvironment).all()
        return [{"id": e.id, "name": e.environment_name, "code": e.environment_code} for e in rows]

    def get_regions(self) -> list[dict]:
        rows = self.db.query(DimRegion).all()
        return [{"id": r.id, "name": r.region_name, "code": r.region_code} for r in rows]

    def get_applications(self) -> list[dict]:
        rows = self.db.query(DimApplication).filter(DimApplication.is_active == True).all()
        return [{"id": a.id, "name": a.application_name} for a in rows]

    def get_date_range(self) -> dict:
        min_date = self.db.query(func.min(AggMonthlyCost.month_start_date)).scalar()
        max_date = self.db.query(func.max(AggMonthlyCost.month_start_date)).scalar()
        return {
            "min_date": str(min_date) if min_date else None,
            "max_date": str(max_date) if max_date else None,
        }
