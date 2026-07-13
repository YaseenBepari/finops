"""Team service — orchestrates team dashboard data."""

from datetime import date

from app.repositories.cost_repository import CostRepository
from app.repositories.team_repository import TeamRepository
from app.schemas.filters import GlobalFilters
from app.schemas.team import TeamDashboard, TeamSummary


PROVIDER_COLORS = {"AWS": "#f59e0b", "Azure": "#3b82f6", "GCP": "#34a853"}


class TeamService:
    """Assembles team list and dashboard from repositories."""

    def __init__(self, team_repo: TeamRepository, cost_repo: CostRepository):
        self.team_repo = team_repo
        self.cost_repo = cost_repo

    def list_teams(self, filters: GlobalFilters) -> list[TeamSummary]:
        raw = self.team_repo.list_teams(filters)
        result = []
        for t in raw:
            prev_cost = t["monthly_cost_usd"] * 0.88
            trend = (
                round((t["monthly_cost_usd"] - prev_cost) / prev_cost * 100, 1)
                if prev_cost > 0
                else 0
            )
            result.append(
                TeamSummary(
                    team_id=t["team_id"],
                    team_name=t["team_name"],
                    business_unit=t["business_unit"],
                    monthly_cost_usd=t["monthly_cost_usd"],
                    cost_trend_pct=trend,
                    resource_count=t["resource_count"],
                    application_count=t["application_count"],
                )
            )
        return result

    def get_team_dashboard(self, team_id: str, filters: GlobalFilters) -> TeamDashboard | None:
        team = self.team_repo.get_team_by_id(team_id)
        if not team:
            return None

        current_month = date(2026, 6, 1)
        previous_month = date(2026, 5, 1)

        current_cost = float(
            self.cost_repo.get_monthly_total(
                GlobalFilters(team_ids=[team_id]), current_month
            )
        )
        previous_cost = float(
            self.cost_repo.get_monthly_total(
                GlobalFilters(team_ids=[team_id]), previous_month
            )
        )
        variance = (
            round((current_cost - previous_cost) / previous_cost * 100, 1)
            if previous_cost > 0
            else 0
        )

        trend = self.cost_repo.get_team_monthly_trend(team_id, filters)
        prov_breakdown = self.cost_repo.get_team_provider_breakdown(team_id, filters)
        apps = self.team_repo.get_team_applications(team_id)
        resources = self.team_repo.get_team_resources(team_id)

        # Enrich provider breakdown with colors
        for p in prov_breakdown:
            p["color"] = PROVIDER_COLORS.get(p["provider"], "#6b7280")
            p["name"] = p["provider"]
            p["value"] = p["cost"]

        return TeamDashboard(
            team=team,
            monthly_cost=current_cost,
            previous_month_cost=previous_cost,
            variance_pct=variance,
            cost_trend=[
                {"month": t["month"], "cost": t["cost"]}
                for t in trend
            ],
            applications=[
                {"id": a["id"], "name": a["name"], "cost_usd": 0}
                for a in apps
            ],
            provider_breakdown=prov_breakdown,
            service_breakdown=[],
            top_resources=resources,
        )