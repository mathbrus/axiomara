from pydantic import Field
from typing import Union
from datetime import datetime
from shared.pydantic_models import DBModel, SQLAlchemyConfig
from shared.table_types import TableType


# Define OHLCV model with SQLAlchemy configuration
class OHLCVModel(DBModel):
    """
    Model for OHLCV (Open, High, Low, Close, Volume) data.

    This model represents candlestick data with timestamp and price/volume information.
    """

    __table_type__ = TableType.OHLCV

    timestamp: datetime = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    open: float = Field(...)
    high: float = Field(...)
    low: float = Field(...)
    close: float = Field(...)
    volume: float = Field(...)

    @classmethod
    def get_table_name(cls, exchange: str, pair: str) -> str:
        """
        Generate OHLCV table name using exchange and pair.

        Args:
        ----
            exchange: The exchange identifier.
            pair: The trading pair identifier.

        Returns:
        -------
            The generated table name in the format 'ohlcv.{exchange}.{pair}'.

        Raises:
        ------
            ValueError: If either exchange or pair is empty or None.
        """
        if not exchange or not pair:
            raise ValueError("Exchange and pair are required for OHLCV table names")

        return f"{cls.__table_type__.value}.{exchange}.{pair}"


# Define Performance model with SQLAlchemy configuration
class PerformanceModel(DBModel):
    """
    Model for tracking trading performance metrics.

    This model stores performance data including ROI, net profit, and portfolio value
    over time.
    """

    __table_type__ = TableType.PERFORMANCE

    timestamp: datetime = Field(..., sa=SQLAlchemyConfig(primary_key=True))
    roi: float = Field(...)
    net_profit: float = Field(...)
    portfolio_value: float = Field(...)

    @classmethod
    def get_table_name(cls, trial_id: str) -> str:
        """
        Generate Performance table name using trial_id.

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


# Define Experiments model with SQLAlchemy configuration
class ExperimentsModel(DBModel):
    """
    Model for storing experiment configurations.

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
        """
        Generate Experiments table name.

        Returns
        -------
            The table name for experiments.
        """
        return f"{cls.__table_type__.value}"


# Define OrderbookHistory model with SQLAlchemy configuration
class OrderbookHistoryModel(DBModel):
    """
    Model for tracking order history.

    This model stores detailed information about orders including their status, prices,
    quantities, and execution details.
    """

    __table_type__ = TableType.ORDERBOOK_HISTORY

    termination_ts: datetime = Field(...)
    exchange: str = Field(...)
    pair: str = Field(...)
    direction: str = Field(...)  # 'long' or 'short'
    order_price: float = Field(...)
    filled_price: float = Field(None, sa=SQLAlchemyConfig(nullable=True))
    qty: float = Field(...)
    order_id: str = Field(..., sa=SQLAlchemyConfig(index=True))

    @classmethod
    def get_table_name(cls, trial_id: str) -> str:
        """
        Generate OrderbookHistory table name using trial_id.

        Args:
        ----
            trial_id: The unique identifier for the trial.

        Returns:
        -------
            The generated table name in the format 'orderbook_history.{trial_id}'.

        Raises:
        ------
            ValueError: If trial_id is empty or None.
        """
        if not trial_id:
            raise ValueError("Trial ID is required for OrderbookHistory table names")

        return f"{cls.__table_type__.value}.{trial_id}"


class TrialsModel(DBModel):
    """
    Model for tracking individual trials within experiments.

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
        """
        Generate Trials table name.

        Returns
        -------
            The table name for trials.
        """
        return f"{cls.__table_type__.value}"
