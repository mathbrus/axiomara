"""Request models for the OHLCV API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to OHLCV market data.
"""

from pydantic import BaseModel, Field


class OHLCVRequest(BaseModel):
    """Request model for OHLCV data retrieval.

    Attributes
    ----------
        exchange: The name of the cryptocurrency exchange.
        pair: The trading pair to retrieve data for.
        start: Start timestamp for the data range (inclusive).
        end: End timestamp for the data range (inclusive).

    """

    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
    start: int = Field(..., description="Start timestamp (inclusive)")
    end: int = Field(..., description="End timestamp (inclusive)")


class OHLCVTimeRangeRequest(BaseModel):
    """Request model for OHLCV data time range retrieval.

    Attributes
    ----------
        exchange: The name of the cryptocurrency exchange.
        pair: The trading pair to retrieve time range for.

    """

    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
