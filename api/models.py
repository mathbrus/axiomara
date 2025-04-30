from typing import List, Dict
from pydantic import BaseModel

class OHLCVAvailability(BaseModel):
    """Model representing available OHLCV data combinations."""
    exchanges: List[str]
    pairs_by_exchange: Dict[str, List[str]]

class PerformanceAvailability(BaseModel):
    """Model representing available performance data combinations."""
    strategies: List[str]
    experiments_by_strategy: Dict[str, List[str]]
    trials_by_experiment: Dict[str, List[str]] 