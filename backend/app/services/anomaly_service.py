"""Anomaly detection service — Z-score analysis (Phase 6)."""

from app.repositories.anomaly_repository import AnomalyRepository
from app.schemas.anomaly import AnomalyItem, AnomalySummary
from app.schemas.filters import GlobalFilters


class AnomalyService:
    """
    Provides anomaly data from pre-detected anomalies in the database.
    Detection logic uses Z-score analysis on cost time series:
    - z = (actual - mean) / std_dev
    - |z| > 2.0 → MEDIUM severity
    - |z| > 3.0 → HIGH severity
    """

    def __init__(self, anomaly_repo: AnomalyRepository):
        self.anomaly_repo = anomaly_repo

    def get_anomalies(self, filters: GlobalFilters) -> AnomalySummary:
        """Return detected anomalies with summary KPIs."""
        raw_anomalies = self.anomaly_repo.list_anomalies(filters)
        summary = self.anomaly_repo.get_summary()

        anomaly_items = [AnomalyItem(**a) for a in raw_anomalies]

        return AnomalySummary(
            total_anomalies=summary["total_anomalies"],
            high_severity=summary["high_severity"],
            unacknowledged=summary["unacknowledged"],
            total_impact_usd=summary["total_impact_usd"],
            anomalies=anomaly_items,
        )
