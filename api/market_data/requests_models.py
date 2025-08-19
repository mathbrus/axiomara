"""Request models for the OHLCV API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to OHLCV market data.
"""

from pydantic import BaseModel, Field


class MarketDataRequest(BaseModel):
    """Request model for market data retrieval.

    Attributes
    ----------
        market_data_id: The unique identifier of the market data object.

    """

    market_data_id: str = Field(..., description="Market data id")


class OHLCVTimeRangeRequest(BaseModel):
    """Request model for OHLCV data time range retrieval.

    Attributes
    ----------
        exchange: The name of the cryptocurrency exchange.
        pair: The trading pair to retrieve time range for.

    """

    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
