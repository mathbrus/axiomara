import asyncio
import logging

import ccxt.async_support as ccxt  # Use async version of ccxt
import pandas as pd

from exceptions import DataDownloadFailedException
from helpers.data.data_handlers import OHLCVDataHandler
from shared.table_types import TableType
from shared.db_utils import MODEL_MAP
from utils import iso8601_to_unix

logger = logging.getLogger(__name__)


class DataDownloader:
    def __init__(self, config) -> None:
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
        logger.info(
            f"About to download pairs: {self.pairs}, on exchanges {self.exchanges}, since {self.since}, with a "
            f"candle_interval: '{self.candle_interval}'."
        )

        async def _run():
            tasks = []
            tasks.append(self.ohlcv_data_handler.init_tables(self.exchanges, self.pairs))  # Initialize tables
            
            for exchange in self.exchanges:
                for pair in self.pairs:
                    tasks.append(self.download_save_data(exchange, pair))
            await asyncio.gather(*tasks)  # Run all downloads concurrently

            logger.info("Done downloading and storing data.")

        asyncio.run(_run())

        if not self.ohlcv_data_handler.data_is_available(
            exchanges=self.exchanges,
            pairs=self.pairs,
            start_ts=iso8601_to_unix(self.since),
            end_ts=iso8601_to_unix(self.until),
            candle_interval=self.candle_interval,
            margin=self.data_consistency_margin
        ):
            raise DataDownloadFailedException("Could not download all data correctly.")

        logger.info("All data downloaded and saved.")

    async def download_ohlcv_data(
        self,
        exchange: str,
        pair: str,
        since: str,
        candle_interval: str,
    ) -> pd.DataFrame:
        """
        Refresh stored ohlcv data.
        :return: List of pairs that are not available.
        """

        try:
            logger.debug(f"Starting download of pair '{pair}' on exchange '{exchange}'.")
            exchange = getattr(ccxt, exchange)()  # Initialize exchange instance

            # Preload all markets from exchange
            await exchange.load_markets()
            if pair not in exchange.symbols:
                raise ValueError(f"Pair {pair} not supported on {exchange}")

            parsed_since = exchange.parse8601(since)
        
            data = await exchange.fetch_ohlcv(symbol=pair, timeframe=candle_interval, since=parsed_since, limit=1000)

            columns = MODEL_MAP.get(TableType.OHLCV).get_column_names()
            dataframe = pd.DataFrame(data, columns=columns)
            dataframe["timestamp"] = pd.to_datetime(dataframe["timestamp"], unit="ms")

            logger.debug(f"Done downloading of pair '{pair}' on exchange '{exchange}'.")

        finally:
                await exchange.close()  # Close the connection

        return dataframe

