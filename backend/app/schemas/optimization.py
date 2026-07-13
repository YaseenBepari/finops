"""Optimization opportunity DTOs."""

from typing import Optional

from pydantic import BaseModel


class OpportunitySummary(BaseModel):
    """Optimization summary KPIs."""
    total_potential_savings: float
    high_priority_count: int
    high_priority_savings: float
    open_count: int
    new_this_month: int
    savings_actioned: float


class OpportunityItem(BaseModel):
    """Single optimization opportunity."""
    id: str
    category: str
    resource: str = ""
    team: str = ""
    provider: str = ""
    savings: float = 0
    current_cost: float = 0
    priority: int = 50
    confidence: str = "Medium"
    status: str = "New"
    recommendation: str = ""


class OpportunityDetail(OpportunityItem):
    """Detailed optimization opportunity."""
    detected_at: Optional[str] = None
    implemented_at: Optional[str] = None
