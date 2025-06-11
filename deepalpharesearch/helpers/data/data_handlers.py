import logging
from typing import List

import pandas as pd
import time
from sqlalchemy.exc import ProgrammingError

from deepalpharesearch.helpers.db.db import Database
from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.order_book import OrderBook
from deepalpharesearch.utils import (
    candle_interval_to_timestamp,
    int_timestamp_to_datetime,
    datetime_to_int_timestamp,
)
from shared.models import TableType


logger = logging.getLogger(__name__)


class ExperimentDataHandler:
    """
    Handler for managing interactions with experiment data.

    This class provides methods for storing and retrieving experiment-related
    data, including trials, experiments, performance metrics, and orderbook
    history. It manages database interactions for experiment tracking and
    results storage.

    Attributes
    ----------
        database: Database connection for data persistence.
    """

    def __init__(self):
        """
        Initialize the experiment data handler & create necessary database tables.

        This method sets up the database connection and ensures that the
        required tables (trials and experiments) exist in the database.

        Note:
        ----
            The database connection is initialized in synchronous mode
            for immediate operations.
        """
        self.database = Database(asynchronous=False)

        # Create the trials table if it doesn't exist
        self.database.maybe_create_table(table_type=TableType.TRIALS)

        # Create the experiments table if it doesn't exist
        self.database.maybe_create_table(table_type=TableType.EXPERIMENTS)

    def insert_trial(self, trial_id: str, experiment_id: str) -> None:
        """
        Insert a new trial entry with 'running' status.

        Args:
        ----
            trial_id: Unique identifier for the trial.
            experiment_id: Identifier of the parent experiment.

        Note:
        ----
            The trial is created with a 'running' status and the current
            timestamp as its creation time. The completion time is set to None
            until the trial is finished.
        """
        self.database.insert_into_table(
            table_type=TableType.TRIALS,
            values={
                "id": trial_id,
                "experiment_id": experiment_id,
                "status": "running",
                "created_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
                "completed_at": None,
            },
        )

    def insert_experiment(
        self, experiment_id: str, strategy_name: str, num_trials: int
    ) -> None:
        """
        Insert a new experiment entry.

        Args:
        ----
            experiment_id: Unique identifier for the experiment.
            strategy_name: Name of the strategy being tested.
            num_trials: Number of trials planned for this experiment.

        Note:
        ----
            The experiment is created with the current timestamp as its
            creation time.
        """
        self.database.insert_into_table(
            table_type=TableType.EXPERIMENTS,
            values={
                "id": experiment_id,
                "strategy_name": strategy_name,
                "num_trials": num_trials,
                "created_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
        )

    def mark_trial_as_success(self, trial_id: str) -> None:
        """
        Mark a trial as successful.

        Args:
        ----
            trial_id: Identifier of the trial to mark as successful.

        Note:
        ----
            This method updates the trial's status to 'success' and sets
            its completion time to the current timestamp.
        """
        self.database.update_table(
            table_type=TableType.TRIALS,
            values={
                "status": "success",
                "completed_at": int_timestamp_to_datetime(
                    int(time.time() * 1000)
                ),  # time.time() returns seconds
            },
            where_clause={"id": trial_id},
        )

    def persist_performance_data(self, trial_id: str, performance: Performance) -> None:
        """
        Save the experiment performance data to the database.

        Args:
        ----
            trial_id: Identifier of the trial.
            performance: Performance object containing the trial results.

        Note:
        ----
            The performance data is converted to a DataFrame before being
            stored in the database.
        """
        self.database.insert_dataframe_to_table(
            table_type=TableType.PERFORMANCE,
            trial_id=trial_id,
            data=performance.to_dataframe(),
        )

    def persist_orderbook_data(self, trial_id: str, orderbook: OrderBook) -> None:
        """
        Save the orderbook history to the database.

        Args:
        ----
            trial_id: Identifier of the trial.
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
            self.database.insert_dataframe_to_table(
                table_type=TableType.ORDERBOOK_HISTORY, trial_id=trial_id, data=df
            )


class OHLCVDataHandler:
    """
    Handler for managing interactions with OHLCV data.

    This class provides methods for loading, validating, and storing
    OHLCV (Open, High, Low, Close, Volume) market data. It handles
    data completeness checks and database interactions.

    Attributes
    ----------
        database: Database connection for data persistence.
    """

    def __init__(self, asynchronous: bool = False):
        """
        Initialize the OHLCV data handler.

        Args:
        ----
            asynchronous: Whether to use asynchronous database operations.
                Used in the data downloader. Defaults to False.

        Note:
        ----
            The asynchronous mode is primarily used during data downloading
            to allow for concurrent operations.
        """
        self.database = Database(asynchronous=asynchronous)

    def _data_is_complete(
        self,
        candles_data: pd.DataFrame,
        start_ts: int,
        end_ts: int,
        candle_interval: str,
        margin: float,
    ) -> bool:
        """
        Check if the OHLCV data is complete within the specified time range.

        The data is considered complete if:
        1. The first timestamp is close enough to the start timestamp
        2. The last timestamp is close enough to the end timestamp
        3. The number of rows matches the expected number of candles within margin

        Args:
        ----
            candles_data: DataFrame containing the OHLCV data.
            start_ts: Start timestamp in milliseconds.
            end_ts: End timestamp in milliseconds.
            candle_interval: Interval between candles (e.g., '1m', '1h').
            margin: Acceptable margin of error for the number of candles.

        Returns:
        -------
            True if the data is complete, False otherwise.

        Note:
        ----
            The margin parameter allows for some flexibility in the number
            of candles, accounting for potential gaps in the data.
        """
        # Ensure the data is sorted by timestamp
        candles_data = candles_data.sort_values(by="timestamp")

        candle_interval_ms = candle_interval_to_timestamp(candle_interval)

        # Get first and last timestamps
        first_ts = candles_data.iloc[0]["timestamp"]
        last_ts = candles_data.iloc[-1]["timestamp"]

        if abs(first_ts - start_ts) > candle_interval_ms:
            logger.debug(
                f"The first timestamp ({first_ts}) is not close enough to the "
                f"start_ts ({start_ts}), considering the candle_interval"
            )
            return False

        if abs(last_ts - end_ts) > candle_interval_ms:
            logger.debug(
                f"The last timestamp ({last_ts}) is not close enough to the "
                f"end_ts ({end_ts}), considering the candle_interval"
            )
            return False

        if len(candles_data) < ((end_ts - start_ts) / candle_interval_ms) * (
            1 - margin
        ):  # we keep a margin of X % in the number of rows
            logger.debug(
                f"The number of rows ({len(candles_data)}) is not close enough to "
                f"the expected number of candles "
                f"({end_ts - start_ts / candle_interval_ms}), "
                f"considering the candle_interval and the margin of {margin}"
            )
            return False

        return True

    def try_loading_data(
        self,
        exchanges: List[str],
        pairs: List[str],
        start_ts: int,
        end_ts: int,
        candle_interval: str,
        margin: float = 0.1,
    ) -> InMemoryOHLCVData | bool:
        """
        Attempt to load OHLCV data from the database into memory.

        This method tries to load market data for the specified exchanges
        and pairs, within the given time range. It validates the data
        completeness before returning it.

        Args:
        ----
            exchanges: List of exchange names to load data for.
            pairs: List of trading pairs to load data for.
            start_ts: Start timestamp in milliseconds.
            end_ts: End timestamp in milliseconds.
            candle_interval: Interval between candles (e.g., '1m', '1h').
            margin: Acceptable margin of error for the number of candles.
                Defaults to 0.1 (10%).

        Returns:
        -------
            The loaded data if successful and complete, False if the data
            is incomplete or unavailable.

        Note:
        ----
            The method checks data completeness using _data_is_complete
            before returning the data.
        """
        start_dt = int_timestamp_to_datetime(start_ts)
        end_dt = int_timestamp_to_datetime(end_ts)
        ohlcv_data = InMemoryOHLCVData(exchanges=exchanges, pairs=pairs)

        for exchange in exchanges:
            for pair in pairs:
                try:
                    candles_data = self.database.read_dataframe_from_table(
                        table_type=TableType.OHLCV,
                        exchange=exchange,
                        pair=pair,
                        where_clause=f"timestamp >= '{start_dt}' AND "
                        f"timestamp <= '{end_dt}'",
                    )

                    # Convert timestamp column from datetime to milliseconds timestamp
                    candles_data["timestamp"] = candles_data["timestamp"].apply(
                        datetime_to_int_timestamp
                    )

                except ProgrammingError as e:
                    logger.debug(
                        f"Table does not exist for exchange {exchange} "
                        f"and pair {pair}: {str(e)}"
                    )
                    return False

                if not self._data_is_complete(
                    candles_data, start_ts, end_ts, candle_interval, margin
                ):
                    logger.debug(
                        f"Data completeness check failed for exchange {exchange} "
                        f"and pair {pair} between {start_ts} and {end_ts} "
                        f"with a candle interval of {candle_interval}"
                    )
                    # TODO : either delete the table or have something smarter.
                    return False

                ohlcv_data.insert(exchange, pair, candles_data)

        return ohlcv_data

    async def init_tables(self, exchanges: List[str], pairs: List[str]) -> None:
        """
        Initialize OHLCV tables for the specified exchanges and pairs.

        Args:
        ----
            exchanges: List of exchange names to create tables for.
            pairs: List of trading pairs to create tables for.
        """
        await self.database.create_ohlcv_tables_async(exchanges=exchanges, pairs=pairs)

    async def save_data(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        """
        Save OHLCV data to the database.

        Args:
        ----
            exchange: Name of the exchange.
            pair: Trading pair.
            pdf: DataFrame containing the OHLCV data to save.
        """
        await self.database.insert_ohlcv_dataframe_to_table_async(
            data=pdf, exchange=exchange, pair=pair
        )
