"""Filter service — provides filter metadata for the GlobalFilterBar."""

from app.repositories.filter_repository import FilterRepository
from app.schemas.cost import FilterMetadata


class FilterService:
    """Orchestrates filter metadata retrieval."""

    def __init__(self, filter_repo: FilterRepository):
        self.filter_repo = filter_repo

    def get_filter_metadata(self) -> FilterMetadata:
        return FilterMetadata(
            teams=self.filter_repo.get_teams(),
            providers=self.filter_repo.get_providers(),
            services=self.filter_repo.get_services(),
            environments=self.filter_repo.get_environments(),
            regions=self.filter_repo.get_regions(),
            applications=self.filter_repo.get_applications(),
            date_range=self.filter_repo.get_date_range(),
        )
