"""Response models for the DeepAlpha Research API.

This module defines Pydantic models for structuring API responses. These models ensure
consistent response formats across all API endpoints.
"""

from typing import List, Dict
from pydantic import BaseModel

from shared.models import OHLCVModel, PerformanceModel, ExperimentsModel, TrialsModel  # noqa


class OHLCVAvailability(BaseModel):
    """Model representing available OHLCV data combinations.

    Attributes
    ----------
        exchanges: List of exchange names.
        pairs_by_exchange: Mapping of exchange names to their available trading pairs.

    """

    exchanges: List[str]
    pairs_by_exchange: Dict[str, List[str]]


class OHLCVTimeRange(BaseModel):
    """Model representing the time range of OHLCV data.

    Attributes
    ----------
        min_timestamp: The earliest timestamp available for the OHLCV data.
        max_timestamp: The latest timestamp available for the OHLCV data.

    """

    min_timestamp: int
    max_timestamp: int
