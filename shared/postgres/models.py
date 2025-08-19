from pydantic import Field
from typing import Union
from datetime import datetime

from shared.postgres.pydantic_models import DBModel, SQLAlchemyConfig
from shared.postgres.table_types import TableType
from shared.types.data import MarketDataType, MarketDataStatus


class MasterMarketDataModel(DBModel):
    """Model for storing master table of market data."""

    __table_type__ = TableType.MASTER_MARKET_DATA

    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    table_id: str = Field(...)
    exchange: str = Field(...)
    pair: str = Field(...)
    candle_interval: str = Field(...)
    timestamp_from: datetime = Field(...)
    timestamp_to: datetime = Field(...)
    market_data_type: MarketDataType = Field(...)  # new, reused, extended
    status: MarketDataStatus = Field(...)
    created_at: datetime = Field(...)
    rows_count: Union[int, None] = Field(None, sa=SQLAlchemyConfig(nullable=True))
    rows_number_delta: Union[int, None] = Field(
        None, sa=SQLAlchemyConfig(nullable=True)
    )
    is_consistent: Union[bool, None] = Field(None, sa=SQLAlchemyConfig(nullable=True))

    @classmethod
    def get_table_name(cls) -> str:
        """Generate MasterMarketData table name.

        Returns
        -------
            The table name for master market data.

        """
        return f"{cls.__table_type__.value}"


class ExperimentsModel(DBModel):
    """Model for storing experiment configurations.

    This model tracks experiment metadata including strategy name, number of trials, and
    creation timestamp.
    """

    __table_type__ = TableType.EXPERIMENTS

    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    strategy_name: str = Field(...)
    num_trials: int = Field(...)
    created_at: datetime = Field(...)

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Experiments table name.

        Returns
        -------
            The table name for experiments.

        """
        return f"{cls.__table_type__.value}"


class TrialsModel(DBModel):
    """Model for tracking individual trials within experiments.

    This model stores trial metadata including status, creation time, and completion
    time.
    """

    __table_type__ = TableType.TRIALS

    id: str = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    experiment_id: str = Field(..., sa=SQLAlchemyConfig(index=True))
    status: str = Field(...)  # 'running' or 'success'
    created_at: datetime = Field(...)
    completed_at: Union[datetime, None] = Field(
        None, sa=SQLAlchemyConfig(nullable=True)
    )

    @classmethod
    def get_table_name(cls) -> str:
        """Generate Trials table name.

        Returns
        -------
            The table name for trials.

        """
        return f"{cls.__table_type__.value}"


class MarketDataModel(DBModel):
    """Model for market data.

    This model represents candlestick data with timestamp and price/volume information.
    """

    __table_type__ = TableType.MARKET_DATA

    timestamp: datetime = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    open: float = Field(...)
    high: float = Field(...)
    low: float = Field(...)
    close: float = Field(...)
    volume: float = Field(...)

    @classmethod
    def get_table_name(cls, id: str) -> str:
        """Generate table name using its unique identifier.

        Args:
        ----
            id: The unique identifier of the market data object.

        Returns:
        -------
            The generated table name in the format 'market_data.{id}'.

        Raises:
        ------
            ValueError: If either exchange or pair is empty or None.

        """
        if not id:
            raise ValueError("ID is required for market data table names")

        return f"{cls.__table_type__.value}.{id}"


class TrialPerformanceModel(DBModel):
    """Model for tracking trading performance metrics of a trial."""

    __table_type__ = TableType.TRIAL_PERFORMANCE

    timestamp: datetime = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    roi: float = Field(...)
    net_profit: float = Field(...)
    portfolio_value: float = Field(...)

    @classmethod
    def get_table_name(cls, trial_id: str) -> str:
        """Generate Performance table name using trial_id.

        Args:
        ----
            trial_id: The unique identifier for the trial.

        Returns:
        -------
            The generated table name in the format 'performance.{trial_id}'.

        Raises:
        ------
            ValueError: If trial_id is empty or None.

        """
        if not trial_id:
            raise ValueError("Trial ID is required for Performance table names")

        return f"{cls.__table_type__.value}.{trial_id}"
