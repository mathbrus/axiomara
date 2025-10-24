"""Response models for the trials API endpoints.

This module defines Pydantic models for structuring API responses related to trials
and performance data.
"""

from pydantic import BaseModel
from shared.postgres.models import TrialsModel  # noqa


class TrialPerformanceModel(BaseModel):
    """Model for the trial performance."""

    timestamp: int
    roi: float
    net_profit: float
    portfolio_value: float


class TrialOperationsModel(BaseModel):
    """Model for the trial operations."""

    timestamp: int
    total_filled_orders: int
    total_completed_transfers: int
    total_fees_paid: float
    total_risk_management_pnl_guardrail_orders: int
    total_risk_management_exposure_guardrail_orders: int
    total_rebalancing_transfers: int


class TrialLogsModel(BaseModel):
    """Model for the trial logs."""

    logs: str


class TrialTracebackModel(BaseModel):
    """Model for the trial traceback."""

    traceback: str
