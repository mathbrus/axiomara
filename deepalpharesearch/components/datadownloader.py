import logging

import ccxt
import pandas as pd

from deepalpharesearch.data.helpers.data_handlers import MarketDataHandler
from deepalpharesearch.utils import candle_interval_to_unix, iso8601_to_unix
from shared.postgres.db_utils import MODEL_MAP
from shared.postgres.table_types import TableType
from shared.types.data import MarketDataType

logger = logging.getLogger(__name__)


class DataDownloader:
    """A class to handle downloading and storing of market data.

    Attributes
    ----------
        exchange: Exchange to download data from.
        pairs: Trading pair to download.
        since: Start time for data download in ISO 8601 format.
        until: End time for data download in ISO 8601 format.
        candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').
        data_consistency_margin: Margin for data consistency checks.
        ohlcv_data_handler: Handler for OHLCV data operations.

    """

    def __init__(
        self,
        exchange: str,
        pair: str,
        since: str,
        until: str,
        candle_interval: str,
        data_consistency_margin: float,
    ) -> None:
        """Initialize the data downloader.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').
            data_consistency_margin: Margin for data consistency checks.

        """
        self.exchange = exchange
        self.pair = pair
        self.since = since
        self.until = until
        self.candle_interval = candle_interval
        self.data_consistency_margin = data_consistency_margin

        self.market_data_handler = MarketDataHandler()

    def run(self) -> None:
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

        """
        logger.info(
            f"Creating market data object for pair: {self.pair}, "
            f"on exchange {self.exchange}, "
            f"since {self.since}, "
            f"until {self.until}, "
            f"with a candle_interval: '{self.candle_interval}'."
        )

        # Verify if we download a new market data object or reuse an existing one
        market_data_entry = (
            self.market_data_handler.verify_if_master_table_entry_exists(
                exchange=self.exchange,
                pair=self.pair,
                since=self.since,
                until=self.until,
                candle_interval=self.candle_interval,
            )
        )

        if market_data_entry:
            logger.info("A compatible market data object already exists, reusing it.")

            table_id = market_data_entry["table_id"]
            market_data_type = MarketDataType.REUSED
            rows_count = market_data_entry["rows_count"]
            is_consistent = market_data_entry["is_consistent"]
            rows_number_delta = market_data_entry["rows_number_delta"]

        else:
            logger.info("No compatible market data object found, creating a new one.")

            table_id = None
            market_data_type = MarketDataType.NEW
            rows_count = None
            is_consistent = None
            rows_number_delta = None

        market_data_id = self.market_data_handler.create_master_table_entry(
            exchange=self.exchange,
            pair=self.pair,
            since=self.since,
            until=self.until,
            candle_interval=self.candle_interval,
            data_consistency_margin=self.data_consistency_margin,
            market_data_type=market_data_type,
            table_id=table_id,
            rows_count=rows_count,
            is_consistent=is_consistent,
            rows_number_delta=rows_number_delta,
        )

        if market_data_type == MarketDataType.NEW:
            try:
                pdf = self._download_market_data()
                self.market_data_handler.save_data(market_data_id, pdf)

                metadata = self._get_market_data_metadata(pdf)
                self.market_data_handler.update_master_table_metadata(
                    market_data_id, metadata
                )

                self.market_data_handler.mark_download_as_success(market_data_id)
                logger.info("Data downloaded and persisted successfully.")

            except Exception as e:
                self.market_data_handler.mark_download_as_failed(market_data_id)
                logger.error(f"Error downloading and persisting data: {e}")

    def _download_market_data(self) -> pd.DataFrame:
        """Download OHLCV market data from an exchange.

        This method connects to the specified exchange and downloads historical
        OHLCV data for the given trading pair.

        Returns
        -------
            DataFrame containing the OHLCV data with columns:
                timestamp, open, high, low, close, volume.

        Raises
        ------
            ValueError: If the specified trading pair is not supported by the exchange.

        """
        try:
            exchange = getattr(ccxt, self.exchange)()  # Initialize exchange instance

            # Preload all markets from exchange
            exchange.load_markets()
            if self.pair not in exchange.symbols:
                raise ValueError(f"Pair {self.pair} not supported on {self.exchange}")

            parsed_since = exchange.parse8601(self.since)

            data = exchange.fetch_ohlcv(
                symbol=self.pair,
                timeframe=self.candle_interval,
                since=parsed_since,
                limit=1000,  # TODO: investigate and make this dynamic
            )

            columns = MODEL_MAP.get(TableType.MARKET_DATA).get_column_names()
            dataframe = pd.DataFrame(data, columns=columns)
            dataframe["timestamp"] = pd.to_datetime(dataframe["timestamp"], unit="ms")

        finally:
            exchange.close()

        return dataframe

    def _verify_consistency(
        self,
        candles_data: pd.DataFrame,
    ) -> bool:
        """Check if the OHLCV data is complete within the specified time range.

        The data is considered complete if:
        1. The first timestamp is close enough to the start timestamp
        2. The last timestamp is close enough to the end timestamp
        3. The number of rows matches the expected number of candles within margin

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

        candle_interval_ms = candle_interval_to_unix(self.candle_interval)

        # Get first and last timestamps found in the data
        first_ts = candles_data.iloc[0]["timestamp"]
        last_ts = candles_data.iloc[-1]["timestamp"]

        # Transform the start and end timestamps from ISO 8601 to ms timestamps
        start_ts = iso8601_to_unix(self.since)
        end_ts = iso8601_to_unix(self.until)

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
            1 - self.data_consistency_margin
        ):  # we keep a margin of X % in the number of rows
            logger.debug(
                f"The number of rows ({len(candles_data)}) is not close enough to "
                f"the expected number of candles "
                f"({end_ts - start_ts / candle_interval_ms}), "
                f"considering the candle_interval and the margin of "
                f"{self.data_consistency_margin}"
            )
            return False

        return True

    def _get_theoretical_rows_count(self) -> int:
        """Get the theoretical number of rows that a market data object should have.

        Returns
        -------
            The theoretical number of rows.

        """
        candle_interval_ms = candle_interval_to_unix(self.candle_interval)
        start_ts = iso8601_to_unix(self.since)
        end_ts = iso8601_to_unix(self.until)
        return (end_ts - start_ts) / candle_interval_ms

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
        metadata["rows_count"] = len(pdf)
        metadata["is_consistent"] = self._verify_consistency(pdf)
        theoretical_rows_count = self._get_theoretical_rows_count()
        metadata["rows_number_delta"] = theoretical_rows_count - metadata["rows_count"]
        return metadata
