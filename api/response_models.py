from typing import List, Dict
from pydantic import BaseModel
from shared.models import OHLCVModel, PerformanceModel, ExperimentsModel, TrialsModel  # noqa

class OHLCVAvailability(BaseModel):
    """Model representing available OHLCV data combinations."""
    exchanges: List[str]
    pairs_by_exchange: Dict[str, List[str]]

class OHLCVTimeRange(BaseModel):
    """Model representing the time range of OHLCV data for a specific exchange and pair."""
    min_timestamp: int
    max_timestamp: int 