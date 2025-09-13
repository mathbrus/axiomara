from shared.postgres.table_types import TableType
from shared.postgres.models import (
    MarketDataModel,
    MasterMarketDataModel,
    TrialPerformanceModel,
    ExperimentsModel,
    TrialsModel,
    BenchmarkPerformanceModel,
    StrategiesModel,
)

# Mapping from TableType to Pydantic model class
MODEL_MAP = {
    TableType.MARKET_DATA: MarketDataModel,
    TableType.MASTER_MARKET_DATA: MasterMarketDataModel,
    TableType.TRIAL_PERFORMANCE: TrialPerformanceModel,
    TableType.BENCHMARK_PERFORMANCE: BenchmarkPerformanceModel,
    TableType.EXPERIMENTS: ExperimentsModel,
    TableType.TRIALS: TrialsModel,
    TableType.STRATEGIES: StrategiesModel,
}
