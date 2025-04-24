from enum import Enum

class TableType(Enum):
    """Types of database tables"""
    OHLCV = "ohlcv"
    PERFORMANCE = "performance"