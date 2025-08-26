import logging
from typing import List

import pandas as pd
import time
from sqlalchemy.exc import ProgrammingError

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.utils import (
    datetime_to_int_timestamp,
    generate_random_id,
    int_timestamp_to_datetime,
)
from shared.postgres.db_utils import (
    table_factory,
    get_database_engine,
    get_database_metadata,
)
from shared.postgres.operations import (
    insert_into_table,
    update_table,
    read_row_from_table,
    read_dataframe_from_table,
)
from shared.postgres.table_types import TableType
from shared.types.data import MarketDataType, MarketDataStatus, TrialStatus

logger = logging.getLogger(__name__)


class ExperimentDataHandler:
    """Handler for managing interactions with experiment data.

    This class provides methods for storing and retrieving experiment-level
    data. It manages database interactions for experiment tracking and
    metadata storage.

    Attributes
    ----------
        experiment_id: Unique identifier for the experiment.
        strategy_name: Name of the strategy being tested
            (optional when reading existing experiment).
        num_trials: Number of trials planned for this experiment
            (optional when reading existing experiment).

    """

    def __init__(
        self,
        experiment_id: str,
        strategy_name: str | None = None,
        num_trials: int | None = None,
    ):
        """Initialize the experiment data handler."""
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.experiment_id = experiment_id
        self.strategy_name = strategy_name
        self.num_trials = num_trials

    def insert_experiment(self) -> None:
        """Insert a new experiment entry.

        Note:
        ----
            The experiment is created with the current timestamp as its
            creation time.

        """
        if self.strategy_name is None or self.num_trials is None:
            raise ValueError(
                "Strategy name and number of trials are required when "
                "creating a new experiment"
            )

        insert_into_table(
            table_type=TableType.EXPERIMENTS,
            values={
                "id": self.experiment_id,
                "strategy_name": self.strategy_name,
                "num_trials": self.num_trials,
                "created_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def get_market_data_ids(self) -> List[str]:
        """Get the market data ids for the experiment.

        Returns
        -------
            List of market data ids.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.MASTER_MARKET_DATA)

        row = read_row_from_table(
            table_type=TableType.MASTER_MARKET_DATA,
            where_condition=table.c.experiment_id == self.experiment_id,
            engine=self.engine,
            metadata=self.metadata,
        )

        return row["market_data_ids"]


class TrialDataHandler:
    """Handler for managing interactions with trial data.

    This class provides methods for storing and retrieving trial-related
    data, including trial metadata, performance metrics, and orderbook
    history. It manages database interactions for trial tracking and
    results storage.

    Attributes
    ----------
        trial_id: Unique identifier for the trial.
        experiment_id: Identifier of the parent experiment.

    """

    def __init__(self, trial_id: str, experiment_id: str):
        """Initialize the trial data handler."""
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.trial_id = trial_id
        self.experiment_id = experiment_id

    def insert_trial(self) -> None:
        """Insert a new trial entry with 'running' status.

        Note:
        ----
            The trial is created with a 'running' status and the current
            timestamp as its creation time. The completion time is set to None
            until the trial is finished.

        """
        insert_into_table(
            table_type=TableType.TRIALS,
            values={
                "id": self.trial_id,
                "experiment_id": self.experiment_id,
                "status": TrialStatus.RUNNING,
                "created_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
                "completed_at": None,
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def mark_trial_as_success(self) -> None:
        """Mark a trial as successful.

        Note:
        ----
            This method updates the trial's status to 'success' and sets
            its completion time to the current timestamp.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.TRIALS)

        update_table(
            table_type=TableType.TRIALS,
            values={
                "status": TrialStatus.SUCCESS,
                "completed_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
            where_condition=table.c.id == self.trial_id,
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_performance_data(self, performance: Performance) -> None:
        """Save the experiment performance data to the database.

        Args:
        ----
            performance: Performance object containing the trial results.

        Note:
        ----
            The performance data is converted to a DataFrame before being
            stored in the database.

        """
        insert_into_table(
            table_type=TableType.PERFORMANCE,
            trial_id=self.trial_id,
            data=performance.to_dataframe(),
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_orderbook_data(self, orderbook: Orderbook) -> None:
        """Save the orderbook history to the database.

        Args:
        ----
            orderbook: Orderbook object containing the order history.

        Note:
        ----
            Only archived orders are saved to the database. The order data
            is converted to a DataFrame with specific columns before storage.

        """
        # Convert orderbook history to DataFrame
        orderbook_data = []

        # Process archived orders
        for order in orderbook.orders_archive.values():
            order_data = {
                "termination_ts": int_timestamp_to_datetime(order.termination_ts),
                "exchange": order.exchange,
                "pair": order.pair,
                "direction": str(order.direction),
                "order_price": order.order_price,
                "filled_price": order.filled_price,
                "qty": order.qty,
                "order_id": order.order_id,
            }
            orderbook_data.append(order_data)

        if orderbook_data:
            df = pd.DataFrame(orderbook_data)
            insert_into_table(
                table_type=TableType.ORDERBOOK_HISTORY,
                trial_id=self.trial_id,
                data=df,
                engine=self.engine,
                metadata=self.metadata,
            )


class MarketDataHandler:
    """Handler for managing interactions with market data.

    This class provides methods for loading, interacting with, and storing
    OHLCV (Open, High, Low, Close, Volume) market data. It handles
    data completeness checks and database interactions.

    NOTE : this class is stateless besides the engine and metadata.

    Attributes
    ----------
        database: Database connection for data persistence.

    """

    def __init__(self):
        """Initialize the market data handler."""
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()

    def get_master_table_entry(
        self, exchange: str, pair: str, since: int, until: int, candle_interval: str
    ) -> str | None:
        """Get the master market data entry if it exists.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').

        Returns:
        -------
            The master market data entry if it exists, otherwise None.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.MASTER_MARKET_DATA)

        # Read the market data object from the database
        master_market_data_entry = read_row_from_table(
            table_type=TableType.MASTER_MARKET_DATA,
            where_condition=(
                table.c.exchange == exchange
                and table.c.pair == pair
                and table.c.since == since
                and table.c.until == until
                and table.c.candle_interval == candle_interval
            ),
            engine=self.engine,
            metadata=self.metadata,
        )
        if master_market_data_entry:
            return master_market_data_entry
        else:
            return None

    def create_master_table_entry(
        self,
        exchange: str,
        pair: str,
        since: int,
        until: int,
        candle_interval: str,
        data_consistency_margin: float,
        market_data_type: MarketDataType,
        table_id: str = None,
        rows_count: int = None,
        is_consistent: bool = None,
        rows_number_delta: int = None,
    ) -> str:
        """Create a master table entry for the market data.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').
            data_consistency_margin: Margin for data consistency checks.
            market_data_type: Type of market data.
            table_id: Table identifier of the market data object to reference
                in the DB (only provide if reusing existing market data).
            rows_count: Number of rows in the market data object (only provide if
                reusing existing market data).
            is_consistent: Whether the market data object is consistent (only provide
                if reusing existing market data).
            rows_number_delta: Delta between the theoretical number of rows and the
                actual number of rows in the market data object (only provide if
                reusing existing market data).

        Returns:
        -------
            The market data object unique identifier.

        NOTE: The table_id and market_data_object_id are the same
        for new market data objects.

        """
        market_data_object_id = generate_random_id()
        if not table_id:
            table_id = market_data_object_id
            status = MarketDataStatus.DOWNLOADING.value
        else:
            status = MarketDataStatus.SUCCESS.value

        insert_into_table(
            table_type=TableType.MASTER_MARKET_DATA,
            values={
                "id": market_data_object_id,
                "table_id": table_id,
                "status": status,
                "exchange": exchange,
                "pair": pair,
                "since": since,
                "until": until,
                "candle_interval": candle_interval,
                "data_consistency_margin": data_consistency_margin,
                "market_data_type": market_data_type,
                "created_at": int_timestamp_to_datetime(int(time.time() * 1000)),
                "rows_count": rows_count,
                "is_consistent": is_consistent,
                "rows_number_delta": rows_number_delta,
            },
            engine=self.engine,
            metadata=self.metadata,
        )
        return market_data_object_id

    def save_data(self, market_data_id: str, data: pd.DataFrame) -> None:
        """Persist the market data to the database.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.
            data: Pandas dataframe containing the market data.

        """
        insert_into_table(
            table_type=TableType.MARKET_DATA,
            values=data,
            engine=self.engine,
            metadata=self.metadata,
            **{"id": market_data_id},
        )

    def update_master_table_metadata(self, market_data_id: str, metadata: dict) -> None:
        """Update the master table metadata.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.
            metadata: Dictionary containing the metadata to update.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.MARKET_DATA)

        update_table(
            table_type=TableType.MARKET_DATA,
            values=metadata,
            where_condition=table.c.id == market_data_id,
            engine=self.engine,
            metadata=self.metadata,
        )

    def mark_download_as_success(self, market_data_id: str) -> None:
        """Mark the market data download as successful.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.MARKET_DATA)

        update_table(
            table_type=TableType.MARKET_DATA,
            values={"status": MarketDataStatus.SUCCESS.value},
            where_condition=table.c.id == market_data_id,
            engine=self.engine,
            metadata=self.metadata,
        )

    def mark_download_as_failed(self, market_data_id: str) -> None:
        """Mark the market data download as failed.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.MASTER_MARKET_DATA)

        update_table(
            table_type=TableType.MASTER_MARKET_DATA,
            values={"status": MarketDataStatus.FAILED.value},
            where_condition=table.c.id == market_data_id,
            engine=self.engine,
            metadata=self.metadata,
        )

    def load_data(self, market_data_ids: List[str]) -> MultiLevelMarketData:
        """Load persisted market data from the database into memory.

        Args:
        ----
            market_data_ids: List of market data objects unique identifiers.

        Returns:
        -------
            The loaded data as a MultiLevelMarketData object.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.MASTER_MARKET_DATA)

        mapping = {}

        for market_data_id in market_data_ids:
            master_table_entry = read_row_from_table(
                table_type=TableType.MASTER_MARKET_DATA,
                where_condition=table.c.id == market_data_id,
                engine=self.engine,
                metadata=self.metadata,
            )
            mapping[master_table_entry["id"]] = master_table_entry

        market_data = MultiLevelMarketData()

        for identifier, master_table_entry in mapping.items():
            try:
                candles_data = read_dataframe_from_table(
                    table_type=TableType.MARKET_DATA,
                    engine=self.engine,
                    metadata=self.metadata,
                    **{"id": identifier},
                )

                # Convert timestamp column from datetime to milliseconds timestamp
                candles_data["timestamp"] = candles_data["timestamp"].apply(
                    datetime_to_int_timestamp
                )

            except ProgrammingError as e:
                logger.debug(
                    f"Table does not exist for identifier {identifier}: {str(e)}"
                )
                continue

            market_data.insert(
                master_table_entry["exchange"], master_table_entry["pair"], candles_data
            )

        return market_data
