import asyncio
import logging

import ccxt.async_support as ccxt  # Use async version of ccxt
import pandas as pd

from helpers.data.data_handlers import OHLCVDataHandler
from shared.table_types import TableType
from shared.db_utils import MODEL_MAP

logger = logging.getLogger(__name__)


class DataDownloader:
    """A class to handle downloading and storing OHLCV data from exchanges.

    This class manages the process of downloading historical OHLCV (Open, High, Low,
    Close, Volume) data from cryptocurrency exchanges and storing it in the database.

    Attributes:
        config: The experiment configuration.
        trading_config (dict): Trading-specific configuration.
        time_config (dict): Time-related configuration.
        data_config (dict): Data-specific configuration.
        exchanges (list): List of exchanges to download data from.
        pairs (list): List of trading pairs to download.
        since (str): Start time for data download in ISO 8601 format.
        until (str): End time for data download in ISO 8601 format.
        candle_interval (str): Interval for OHLCV candles (e.g., '1m', '1h', '1d').
        data_consistency_margin (int): Margin for data consistency checks.
        ohlcv_data_handler (OHLCVDataHandler): Handler for OHLCV data operations.
    """

    def __init__(self, config) -> None:
        """Initialize the data downloader with configuration.

        Args:
            config: The experiment configuration containing trading, time,
                and data settings.
        """
        self.config = config
        self.trading_config = self.config.get_trading_config()
        self.time_config = self.config.get_time_config()
        self.data_config = self.config.get_data_config()
        self.exchanges = self.trading_config["exchanges"]
        self.pairs = self.trading_config["pairs"]
        self.since = self.time_config["start"]
        self.until = self.time_config["end"]
        self.candle_interval = self.time_config["candle_interval"]
        self.data_consistency_margin = self.data_config["data_consistency_margin"]

        self.ohlcv_data_handler = OHLCVDataHandler(asynchronous=True)

    async def download_save_data(self, exchange: str, pair: str) -> None:
        """Download and save OHLCV data for a specific exchange and pair.

        This method downloads historical OHLCV data for a specific exchange and
        trading pair, then saves it to the database.

        Args:
            exchange (str): The exchange to download data from.
            pair (str): The trading pair to download data for.
        """
        logger.info(f"Downloading OHLCV data for {exchange} - {pair}.")

        pdf = await self.download_ohlcv_data(
            exchange=exchange,
            pair=pair,
            since=self.since,
            candle_interval=self.candle_interval,
        )

        logger.info(f"Storing OHLCV data of {exchange} - {pair}.")

        await self.ohlcv_data_handler.save_data(exchange, pair, pdf)

    def run(self) -> None:
        """Run the data download process for all configured exchanges and pairs.

        This method:
        1. Initializes database tables for all exchanges and pairs
        2. Downloads data for each exchange-pair combination concurrently
        3. Saves the downloaded data to the database

        The downloads are performed asynchronously to improve performance.
        """
        logger.info(
            f"About to download pairs: {self.pairs}, on exchanges {self.exchanges}, "
            f"since {self.since}, with a candle_interval: '{self.candle_interval}'."
        )

        async def _run():
            tasks = []
            tasks.append(
                self.ohlcv_data_handler.init_tables(self.exchanges, self.pairs)
            )  # Initialize tables

            for exchange in self.exchanges:
                for pair in self.pairs:
                    tasks.append(self.download_save_data(exchange, pair))
            await asyncio.gather(*tasks)  # Run all downloads concurrently

            logger.info("Done downloading and storing data.")

        asyncio.run(_run())

        logger.info("All data downloaded and saved.")

    async def download_ohlcv_data(
        self,
        exchange: str,
        pair: str,
        since: str,
        candle_interval: str,
    ) -> pd.DataFrame:
        """Download OHLCV data from an exchange.

        This method connects to the specified exchange and downloads historical
        OHLCV data for the given trading pair.

        Args:
            exchange (str): The exchange to download data from.
            pair (str): The trading pair to download data for.
            since (str): The start time for the data in ISO 8601 format.
            candle_interval (str): The candle interval (e.g., '1m', '1h', '1d').

        Returns:
            pd.DataFrame: DataFrame containing the OHLCV data with columns:
                timestamp, open, high, low, close, volume.

        Raises:
            ValueError: If the specified trading pair is not supported by the exchange.
        """
        try:
            logger.debug(
                f"Starting download of pair '{pair}' on exchange '{exchange}'."
            )
            exchange = getattr(ccxt, exchange)()  # Initialize exchange instance

            # Preload all markets from exchange
            await exchange.load_markets()
            if pair not in exchange.symbols:
                raise ValueError(f"Pair {pair} not supported on {exchange}")

            parsed_since = exchange.parse8601(since)

            data = await exchange.fetch_ohlcv(
                symbol=pair, timeframe=candle_interval, since=parsed_since, limit=1000
            )

            columns = MODEL_MAP.get(TableType.OHLCV).get_column_names()
            dataframe = pd.DataFrame(data, columns=columns)
            dataframe["timestamp"] = pd.to_datetime(dataframe["timestamp"], unit="ms")

            logger.debug(f"Done downloading of pair '{pair}' on exchange '{exchange}'.")

        finally:
            await exchange.close()  # Close the connection

        return dataframe
