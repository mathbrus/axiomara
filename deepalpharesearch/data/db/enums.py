from enum import Enum


class TableType(Enum):
    """
    Types de database tables
    """

    OHLCV = "ohlcv"
    PERFORMANCE = "performance"