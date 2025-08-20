"""Request models for the OHLCV API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to OHLCV market data.
"""

from pydantic import BaseModel, Field


class GetMarketDataObjectRequest(BaseModel):
    """Request model for market data object retrieval.

    Attributes
    ----------
        market_data_object_id: The unique identifier of the market data object.

    """

    market_data_object_id: str = Field(..., description="Market data object id")


class CreateMarketDataObjectRequest(BaseModel):
    """Request model for market data object creation.

    Attributes
    ----------
        exchange: The name of the cryptocurrency exchange.
        pair: The trading pair to retrieve time range for.
        since: The start timestamp.
        until: The end timestamp.
        candle_interval: The candle interval.
        data_consistency_margin: The data consistency margin.

    """

    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
    since: str = Field(
        ..., description="Start time for data download in ISO 8601 format."
    )
    until: str = Field(
        ..., description="End time for data download in ISO 8601 format."
    )
    candle_interval: str = Field(..., description="Candle interval")
    data_consistency_margin: float = Field(..., description="Data consistency margin")
