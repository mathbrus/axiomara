"""Response models for the experiments API endpoints.

This module defines Pydantic models for structuring API responses related to
experiments management.
"""

from pydantic import BaseModel
from shared.postgres.models import ExperimentsModel  # noqa


class BenchmarkPerformanceResponseModel(BaseModel):
    """API response model for benchmark performance metrics.
    We need to convert the timestamp to milliseconds since
    the database stores it as a datetime object.
    """

    timestamp: int
    portfolio_value: float
    roi: float
    net_profit: float
