"""Request and response models for market data API endpoints."""

from pydantic import BaseModel, Field


class CreateMarketDataObjectRequest(BaseModel):
    """Request model for market data object creation.

    Attributes
    ----------
        exchange: The name of the cryptocurrency exchange.
        pair: The trading pair to retrieve time range for.
        since: The start timestamp.
        until: The end timestamp.
        candle_interval: The candle interval.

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
