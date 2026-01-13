from shared.postgres.table_types import TableType
from shared.postgres.models import (
    MarketDataModel,
    MasterMarketDataModel,
    ExperimentsModel,
    TrialsModel,
    BenchmarkPerformanceModel,
    StrategiesModel,
    AgentSessionsModel,
)

# Mapping from TableType to Pydantic model class
MODEL_MAP = {
    TableType.MARKET_DATA: MarketDataModel,
    TableType.MASTER_MARKET_DATA: MasterMarketDataModel,
    TableType.BENCHMARK_PERFORMANCE: BenchmarkPerformanceModel,
    TableType.EXPERIMENTS: ExperimentsModel,
    TableType.TRIALS: TrialsModel,
    TableType.AGENT_SESSIONS: AgentSessionsModel,
    TableType.STRATEGIES: StrategiesModel,
}
