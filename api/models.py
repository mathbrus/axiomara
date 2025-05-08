from typing import List, Dict
from pydantic import BaseModel

class OHLCVAvailability(BaseModel):
    """Model representing available OHLCV data combinations."""
    exchanges: List[str]
    pairs_by_exchange: Dict[str, List[str]]