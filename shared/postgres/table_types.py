from enum import Enum


class TableType(Enum):
    """Types of DB tables."""

    EXPERIMENTS = "experiments"
    MARKET_DATA = "market_data"
    MASTER_MARKET_DATA = "master_market_data"
    TRIALS = "trials"
    AGENT_SESSIONS = "agent_sessions"
    BENCHMARK_PERFORMANCE = "benchmark_performance"
    STRATEGIES = "strategies"
