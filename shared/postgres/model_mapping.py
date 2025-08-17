from shared.postgres.table_types import TableType
from shared.postgres.models import (
    MarketDataModel,
    TrialPerformanceModel,
    ExperimentsModel,
    TrialsModel,
)

# Mapping from TableType to Pydantic model class
MODEL_MAP = {
    TableType.MARKET_DATA: MarketDataModel,
    TableType.TRIAL_PERFORMANCE: TrialPerformanceModel,
    TableType.EXPERIMENTS: ExperimentsModel,
    TableType.TRIALS: TrialsModel,
}
