from sqlalchemy import MetaData, Table

from shared.table_types import TableType
from shared.models import (
    OHLCVModel,
    PerformanceModel,
    ExperimentsModel,
    OrderbookHistoryModel,
    TrialsModel,
)

# Mapping from TableType to Pydantic model class
MODEL_MAP = {
    TableType.OHLCV: OHLCVModel,
    TableType.PERFORMANCE: PerformanceModel,
    TableType.EXPERIMENTS: ExperimentsModel,
    TableType.ORDERBOOK_HISTORY: OrderbookHistoryModel,
    TableType.TRIALS: TrialsModel,
}


def table_factory(metadata: MetaData, type: TableType, **kwargs) -> Table:
    """Create a SQLAlchemy table based on the table type and details.

    Uses Pydantic models for table definition.

    Args:
        metadata (MetaData): SQLAlchemy MetaData object to which the table will be bound.
        type (TableType): The type of table to create.
        **kwargs: Additional keyword arguments passed to the model's table creation method.

    Returns:
        Table: The created SQLAlchemy Table object.

    Raises:
        ValueError: If the table type is unknown or not supported.
    """
    model_class = MODEL_MAP.get(type)
    if not model_class:
        raise ValueError(f"Unknown table type: {type}")

    return model_class.create_table_object(metadata, **kwargs)
