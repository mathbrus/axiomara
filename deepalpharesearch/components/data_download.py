import logging
import time

import ccxt
import pandas as pd

from deepalpharesearch.config_parser import Config
from deepalpharesearch.data_handlers.market_data_handler import MarketDataHandler
from deepalpharesearch.utils import (
    candle_interval_to_unix,
    datetime_to_unix,
    iso8601_to_unix,
)
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.postgres.table_types import TableType
from shared.postgres.utils import MODEL_MAP
from shared.types.data import MarketDataType, MarketDataStatus

logger = logging.getLogger(__name__)


class DataDownload:
    """Handles downloading and storing of market data from exchanges.

    This class manages the process of downloading market data from exchanges,
    including OHLCV candle data, and storing it in the appropriate data stores.
    It provides methods for data validation, download management, and storage
    operations.

    Attributes
    ----------
        logger: The event logger for recording data download operations.
        exchange: Exchange to download data from.
        pairs: Trading pair to download data for.
        since: Start time for data download in ISO 8601 format.
        until: End time for data download in ISO 8601 format.
        candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').
        candle_interval_ts: Interval for OHLCV candles in milliseconds.
        rows_count_theoretical: Theoretical number of rows that a
            market data object should have.
        market_data_handler: Handler for market data operations.
        market_data_id: Unique identifier for the market data object.
        status: Status of the market data download.

    """

    def __init__(
        self,
        exchange: str,
        pair: str,
        since: str,
        until: str,
        candle_interval: str,
    ) -> None:
        """Initialize the data download.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').

        """
        self.logger = EventLogger(logger)

        self.exchange = exchange
        self.pair = pair
        self.since = since
        self.until = until
        self.candle_interval = candle_interval
        self.candle_interval_ts = candle_interval_to_unix(candle_interval)
        self.rows_count_theoretical = self._get_theoretical_rows_count()

        self.market_data_handler = MarketDataHandler()
        self.market_data_id = None

        self.config = Config().get_data_download_config()

        self.status = None

    def run(self) -> str:
        """Run the data download process for the desired exchange and pair.

        Before downloading new data,
        we check if the data already exists in the DB
        and instead reuse it by creating an entry in the master market data table
        that references an existing market data object.

        This method:
        1. Verify if we download a new market data object or reuse an existing one
        2. Creates entry in the master market data table for the new market data object
        3. If necessary, downloads the data for the desired exchange and pair
        4. If necessary, persists the downloaded data in the DB table
        5. Updates the master market data table with the metadata of the downloaded data
        6. Marks the download as successful or failed

        Returns
        -------
            The market data object unique identifier.

        """
        self.logger.log(
            LogKey.DATA_DOWNLOAD_START,
            pair=self.pair,
            exchange=self.exchange,
            since=self.since,
            until=self.until,
            candle_interval=self.candle_interval,
        )

        market_data_entry = self.market_data_handler.get_master_table_entry(
            exchange=self.exchange,
            pair=self.pair,
            since=self.since,
            until=self.until,
            candle_interval=self.candle_interval,
        )

        # Verify if we download a new market data object or reuse an existing one
        if (
            market_data_entry
            and market_data_entry["status"] == MarketDataStatus.SUCCESS.value
        ):
            self.logger.log(
                LogKey.DATA_DOWNLOAD_REUSE,
            )

            table_id = market_data_entry["table_id"]
            market_data_type = MarketDataType.REUSED
            rows_count_theoretical = market_data_entry["rows_count_theoretical"]
            is_consistent = market_data_entry["is_consistent"]
            self.status = MarketDataStatus.SUCCESS

        else:
            self.logger.log(
                LogKey.DATA_DOWNLOAD_CREATE_NEW,
            )

            table_id = None
            market_data_type = MarketDataType.NEW
            rows_count_theoretical = self.rows_count_theoretical
            is_consistent = None

        self.market_data_id = self.market_data_handler.create_master_table_entry(
            exchange=self.exchange,
            pair=self.pair,
            since=self.since,
            until=self.until,
            candle_interval=self.candle_interval,
            market_data_type=market_data_type,
            table_id=table_id,
            rows_count_theoretical=rows_count_theoretical,
            is_consistent=is_consistent,
        )

        if market_data_type == MarketDataType.NEW:
            try:
                pdf = self._download_market_data()
                self.market_data_handler.save_data(self.market_data_id, pdf)

                metadata = self._get_market_data_metadata(pdf)

                if metadata["is_consistent"]:
                    self.status = MarketDataStatus.SUCCESS
                    self.logger.log(
                        LogKey.DATA_DOWNLOAD_COMPLETE,
                        market_data_id=self.market_data_id,
                    )
                else:
                    self.status = MarketDataStatus.FAILED
                    self.logger.log(
                        LogKey.DATA_DOWNLOAD_FAILED_INCONSISTENT,
                        market_data_id=self.market_data_id,
                    )

                self.market_data_handler.update_master_table_metadata(
                    self.market_data_id, metadata
                )

            except Exception as e:
                self.status = MarketDataStatus.FAILED
                self.logger.log(
                    LogKey.DATA_DOWNLOAD_ERROR,
                    error=e,
                    exc=True,
                )

        return self.market_data_id, self.status

    def _download_market_data(self) -> pd.DataFrame:
        """Download OHLCV market data from an exchange.

        This method connects to the specified exchange and downloads historical
        OHLCV data for the given trading pair using pagination to avoid
        downloading too much data at once.

        Returns
        -------
            DataFrame containing the OHLCV data with columns:
                timestamp, open, high, low, close, volume.

        Raises
        ------
            ValueError: If the specified trading pair is not supported by the exchange.

        """
        exchange = getattr(ccxt, self.exchange)()  # Initialize exchange instance

        # Preload all markets from exchange
        exchange.load_markets()
        if self.pair not in exchange.symbols:
            raise ValueError(f"Pair {self.pair} not supported on {self.exchange}")

        # Calculate pagination parameters
        batch_size = self.config["batch_size"]
        total_rows_needed = self.rows_count_theoretical
        num_batches = (total_rows_needed) // batch_size + 1  # Floor division

        self.logger.log(
            LogKey.DATA_DOWNLOAD_OVERVIEW,
            total_rows_needed=total_rows_needed,
            num_batches=num_batches,
            batch_size=batch_size,
        )

        all_data = []
        current_since = exchange.parse8601(self.since)

        for batch_num in range(num_batches):
            self.logger.log(
                LogKey.DATA_DOWNLOAD_BATCH,
                batch_num=batch_num + 1,
                num_batches=num_batches,
            )

            data = exchange.fetch_ohlcv(
                symbol=self.pair,
                timeframe=self.candle_interval,
                since=current_since,
                limit=min(batch_size, total_rows_needed - len(all_data)),
            )

            # Update the since timestamp for the next batch
            if data:
                all_data.extend(data)

                last_timestamp = data[-1][0]  # First column is timestamp, a bit ugly
                # Start from the next candle
                current_since = last_timestamp + self.candle_interval_ts

            else:
                self.logger.log(
                    LogKey.DATA_DOWNLOAD_BATCH_NO_DATA,
                    batch_num=batch_num + 1,
                    num_batches=num_batches,
                )
                break

            # Sleep between batches (except for the last batch)
            if batch_num < num_batches - 1 and data:
                time.sleep(self.config["sleep_between_batches"])
            else:
                break

        columns = MODEL_MAP.get(TableType.MARKET_DATA).get_column_names()
        dataframe = pd.DataFrame(all_data, columns=columns)
        dataframe["timestamp"] = pd.to_datetime(dataframe["timestamp"], unit="ms")

        return dataframe

    def _verify_consistency(
        self,
        candles_data: pd.DataFrame,
    ) -> bool:
        """Check if the OHLCV data is complete within the specified time range.

        The data is considered complete if:
        1. The first timestamp is close enough to the start timestamp
        2. The last timestamp is close enough to the end timestamp

        Returns
        -------
            True if the data is complete, False otherwise.

        """
        # Ensure the data is sorted by timestamp
        candles_data = candles_data.sort_values(by="timestamp")

        candle_interval_ts = candle_interval_to_unix(self.candle_interval)

        # Get first and last timestamps found in the data
        first_ts = datetime_to_unix(candles_data.iloc[0]["timestamp"])
        last_ts = datetime_to_unix(candles_data.iloc[-1]["timestamp"])

        # Transform the start and end timestamps from ISO 8601 to ms timestamps
        start_ts = iso8601_to_unix(self.since)
        end_ts = iso8601_to_unix(self.until)

        if abs(first_ts - start_ts) > candle_interval_ts:
            self.logger.log(
                LogKey.DATA_DOWNLOAD_INCONSISTENCY_FIRST_TS,
                first_ts=first_ts,
                start_ts=start_ts,
                candle_interval_ts=candle_interval_ts,
            )
            return False

        if abs(last_ts - end_ts) > candle_interval_ts:
            self.logger.log(
                LogKey.DATA_DOWNLOAD_INCONSISTENCY_LAST_TS,
                last_ts=last_ts,
                end_ts=end_ts,
                candle_interval_ts=candle_interval_ts,
            )
            return False

        return True

    def _get_theoretical_rows_count(self) -> int:
        """Get the theoretical number of rows that a market data object should have.

        Returns
        -------
            The theoretical number of rows.

        """
        start_ts = iso8601_to_unix(self.since)
        end_ts = iso8601_to_unix(self.until)
        return round((end_ts - start_ts) / self.candle_interval_ts) + 1

    def _get_market_data_metadata(self, pdf: pd.DataFrame) -> dict:
        """Get metadata for the market data.

        Args:
        ----
            pdf: Pandas DataFrame containing the market data.

        Returns:
        -------
            Dictionary containing the metadata.

        """
        metadata = {}
        metadata["is_consistent"] = self._verify_consistency(pdf)
        return metadata

    def _complete(self):
        """Complete the data download."""
        self.market_data_handler.complete_download(self.market_data_id, self.status)

    def _cleanup(self):
        """Cleanup resources in test mode."""
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            self._complete()
        finally:
            self._cleanup()
