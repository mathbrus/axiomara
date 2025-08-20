from shared.postgres.table_types import TableType
from shared.postgres.models import (
    MarketDataModel,
    MasterMarketDataModel,
    TrialPerformanceModel,
    ExperimentsModel,
    TrialsModel,
)

# Mapping from TableType to Pydantic model class
MODEL_MAP = {
    TableType.MARKET_DATA: MarketDataModel,
    TableType.MASTER_MARKET_DATA: MasterMarketDataModel,
    TableType.TRIAL_PERFORMANCE: TrialPerformanceModel,
    TableType.EXPERIMENTS: ExperimentsModel,
    TableType.TRIALS: TrialsModel,
}
