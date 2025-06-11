from enum import Enum


class TableType(Enum):
    """
    Types of database tables.
    """

    OHLCV = "ohlcv"
    PERFORMANCE = "performance"
    EXPERIMENTS = "experiments"
    ORDERBOOK_HISTORY = "orderbook_history"
    TRIALS = "trials"
