from typing import Dict, Any

from sqlalchemy import MetaData, Table

from shared.table_types import TableType
from shared.models import OHLCVModel, PerformanceModel, ExperimentsModel, OrderbookHistoryModel, TrialsModel

# Mapping from TableType to Pydantic model class
MODEL_MAP = {
    TableType.OHLCV: OHLCVModel,
    TableType.PERFORMANCE: PerformanceModel,
    TableType.EXPERIMENTS: ExperimentsModel,
    TableType.ORDERBOOK_HISTORY: OrderbookHistoryModel,
    TableType.TRIALS: TrialsModel
}

def table_factory(metadata: MetaData, type: TableType, details_dict: Dict[str, Any]) -> Table:
    """
    Create a SQLAlchemy table based on the table type and details.
    Uses Pydantic models for table definition.
    """
    model_class = MODEL_MAP.get(type)
    if not model_class:
        raise ValueError(f"Unknown table type: {type}")
    
    return model_class.create_table_object(metadata, details_dict)