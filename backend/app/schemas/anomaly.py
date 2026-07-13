"""Anomaly detection DTOs."""

from typing import Optional

from pydantic import BaseModel


class AnomalyItem(BaseModel):
    """Single detected anomaly."""
    id: str
    date: str
    team: str = ""
    provider: str = ""
    anomaly_type: str
    baseline_cost: float
    actual_cost: float
    variance_pct: float
    severity: str
    description: str = ""
    acknowledged: bool = False
    root_cause: Optional[str] = None


class AnomalySummary(BaseModel):
    """Anomaly detection summary KPIs."""
    total_anomalies: int
    high_severity: int
    unacknowledged: int
    total_impact_usd: float
    anomalies: list[AnomalyItem]


class RecommendationItem(BaseModel):
    """AI-generated recommendation."""
    id: str
    category: str
    title: str
    description: str
    impact: str = "MEDIUM"
    estimated_savings: float = 0
    team: str = ""
    provider: str = ""
    action_type: str = ""
    confidence_score: float = 0.7
    status: str = "pending"


class RecommendationSummary(BaseModel):
    """AI recommendations overview."""
    total_recommendations: int
    total_estimated_savings: float
    high_impact_count: int
    recommendations: list[RecommendationItem]
