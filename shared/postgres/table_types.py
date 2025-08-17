from enum import Enum


class TableType(Enum):
    """Types of database tables.
    """
    EXPERIMENTS = "experiments"
    MARKET_DATA = "market_data"
    MASTER_MARKET_DATA = "master_market_data"
    TRIALS = "trials"
    TRIAL_PERFORMANCE = "trial_performance"
