"""Response models for the DeepAlpha Research API.

This module defines Pydantic models for structuring API responses.
These models ensure consistent response formats across all API endpoints.
"""

from typing import List, Dict
from pydantic import BaseModel


class OHLCVAvailability(BaseModel):
    """Model representing available OHLCV data combinations."""

    exchanges: List[str]
    pairs_by_exchange: Dict[str, List[str]]


class OHLCVTimeRange(BaseModel):
    """Model representing the time range of OHLCV data for a specific exchange and pair."""

    min_timestamp: int
    max_timestamp: int
