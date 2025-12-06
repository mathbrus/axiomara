"""Response models for the Market Data API endpoints.

This module defines Pydantic models for structuring API responses related to
market data.
"""

from pydantic import BaseModel
from shared.postgres.models import MasterMarketDataModel  # noqa


class MarketDataResponseModel(BaseModel):
    """API response model for market data.
    We need to convert the timestamp to milliseconds since
    the database stores it as a datetime object.
    """

    timestamp: int
    open: float
    high: float
    low: float
    close: float
    volume: float
