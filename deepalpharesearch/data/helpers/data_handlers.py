import json
import logging
from typing import List

import pandas as pd
import time
from sqlalchemy.exc import ProgrammingError

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.performance import Performance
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
from shared.types.data import (
    MarketDataType,
    MarketDataStatus,
    TrialStatus,
    ExperimentStatus,
)

logger = logging.getLogger(__name__)


class ExperimentDataHandler:
    """Handler for managing interactions with experiment data.

    This class provides methods for storing and retrieving experiment-level
    data. It manages database interactions for experiment tracking and
    metadata storage.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.
        experiment_id: Unique identifier for the experiment.
        strategy_name: Name of the strategy.
        num_trials: Number of trials.
        benchmark_market_data_id: Id of the benchmark market data.
        required_market_data_ids: List of market data ids.
        since: Start time in ISO8601 format.
        until: End time in ISO8601 format.

    """

    def __init__(
        self,
        experiment_id: str,
        experiment_config: dict,
        benchmark_market_data_id: str,
        required_market_data_ids: List[str],
    ):
        """Initialize the experiment data handler.

        Args:
        ----
            experiment_id: Unique identifier for the experiment.
            experiment_config: Configuration for the experiment.
            benchmark_market_data_id: Id of the benchmark market data.
            required_market_data_ids: List of market data ids.

        """
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.experiment_id = experiment_id
        self.strategy_name = experiment_config["strategy_name"]
        self.num_trials = experiment_config["number_of_trials"]
        self.benchmark_market_data_id = benchmark_market_data_id
        self.required_market_data_ids = required_market_data_ids
        self.since = experiment_config["since"]
        self.until = experiment_config["until"]

    def insert_experiment(self) -> None:
        """Insert a new experiment entry with 'running' status.

        Note:
        ----
            The experiment is created with the current timestamp as its
            creation time.

        """
        required_market_data_ids_as_json = json.dumps(self.required_market_data_ids)
        insert_into_table(
            table_type=TableType.EXPERIMENTS,
            values={
                "id": self.experiment_id,
                "strategy_name": self.strategy_name,
                "num_trials": self.num_trials,
                "created_at": int_timestamp_to_datetime(int(time.time() * 1000)),
                "completed_at": None,
                "status": ExperimentStatus.RUNNING.value,
                "benchmark_market_data_id": self.benchmark_market_data_id,
                "required_market_data_ids": required_market_data_ids_as_json,
                "since": self.since,
                "until": self.until,
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_benchmark_performance_data(self, performance: Performance) -> None:
        """Persist the benchmark performance data to the database."""
        insert_into_table(
            table_type=TableType.BENCHMARK_PERFORMANCE,
            values=performance.to_dataframe(),
            engine=self.engine,
            metadata=self.metadata,
            **{"experiment_id": self.experiment_id},
        )

    def complete_experiment(self, status: ExperimentStatus) -> None:
        """Complete an experiment with corresponding status."""
        table = table_factory(metadata=self.metadata, type=TableType.EXPERIMENTS)

        update_table(
            table_type=TableType.EXPERIMENTS,
            values={
                "status": status.value,
                "completed_at": int_timestamp_to_datetime(int(time.time() * 1000)),
            },
            where_condition=table.c.id == self.experiment_id,
            engine=self.engine,
            metadata=self.metadata,
        )


class TrialDataHandler:
    """Handler for managing interactions with trial data.

    This class provides methods for storing and retrieving trial-related
    data, including trial metadata, performance metrics, and orderbook
    history. It manages database interactions for trial tracking and
    results storage.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.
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
                "status": TrialStatus.RUNNING.value,
                "created_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
                "completed_at": None,
            },
            engine=self.engine,
            metadata=self.metadata,
        )

    def complete_trial(self, status: TrialStatus) -> None:
        """Complete a trial with corresponding status.

        Note:
        ----
            This method updates the trial's status and sets
            its completion time to the current timestamp.

        """
        # Create table object for SQLAlchemy expression
        table = table_factory(metadata=self.metadata, type=TableType.TRIALS)

        update_table(
            table_type=TableType.TRIALS,
            values={
                "status": status.value,
                "completed_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
            where_condition=table.c.id == self.trial_id,
            engine=self.engine,
            metadata=self.metadata,
        )

    def persist_performance_data(self, performance: Performance) -> None:
        """Save the trial performance data to the database.

        Args:
        ----
            performance: Performance object containing the trial results.

        Note:
        ----
            The performance data is converted to a DataFrame before being
            stored in the database.

        """
        insert_into_table(
            table_type=TableType.TRIAL_PERFORMANCE,
            values=performance.to_dataframe(),
            engine=self.engine,
            metadata=self.metadata,
            **{"trial_id": self.trial_id},
        )


class MarketDataHandler:
    """Handler for managing interactions with market data.

    This class provides methods for loading, interacting with, and storing
    OHLCV (Open, High, Low, Close, Volume) market data. It handles
    data completeness checks and database interactions.

    NOTE : this class is stateless besides the engine and metadata.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.

    """

    def __init__(self):
        """Initialize the market data handler."""
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()

    def get_master_table_entry(
        self, exchange: str, pair: str, since: str, until: str, candle_interval: str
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
        since: str,
        until: str,
        candle_interval: str,
        market_data_type: MarketDataType,
        rows_count_theoretical: int,
        table_id: str = None,
        is_consistent: bool = None,
    ) -> str:
        """Create a master table entry for the market data.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').
            market_data_type: Type of market data.
            rows_count_theoretical: Theoretical number of rows that a
                market data object should have.
            table_id: Table identifier of the market data object to reference
                in the DB (only provide if reusing existing market data).
            is_consistent: Whether the market data object is consistent (only provide
                if reusing existing market data).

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
                "market_data_type": market_data_type,
                "created_at": int_timestamp_to_datetime(int(time.time() * 1000)),
                "rows_count_theoretical": rows_count_theoretical,
                "is_consistent": is_consistent,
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
        table = table_factory(metadata=self.metadata, type=TableType.MASTER_MARKET_DATA)

        update_table(
            table_type=TableType.MASTER_MARKET_DATA,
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
        table = table_factory(metadata=self.metadata, type=TableType.MASTER_MARKET_DATA)

        update_table(
            table_type=TableType.MASTER_MARKET_DATA,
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
