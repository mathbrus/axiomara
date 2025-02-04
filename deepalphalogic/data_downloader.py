import logging
import time
from typing import Any

import ccxt
import pandas as pd

from deepalphalogic.config import CONFIG


logger = logging.getLogger(__name__)

# TODO : Temporary workaround while developping. Needs a clean solution
logging.getLogger("ccxt").setLevel(logging.INFO)

class DataDownloader:
    def __init__(self) -> None:
        # TODO : overwrite config file values with command line arguments
        self.config = CONFIG
        self.symbols = self.config["download_data"]["symbols"]
        self.datadir = self.config["data"]["data_dir"]
        self.since = self.config["download_data"]["since"]
        self.candle_interval = self.config["download_data"]["candle_interval"]
        self.erase = bool(self.config["download_data"]["erase"])

    def download_save_data(self) -> None:

        logger.info(
            f"About to download symbols: {self.config["download_data"]["symbols"]}, "
            f"candle_interval: {self.config["download_data"]["candle_interval"]} to {self.config["data"]['data_dir']}"
        )

        # Start downloading
        _dataframe = self.download_historical_ohlcv_data(
            symbols=self.symbols,
            since=self.since,
            candle_interval=self.candle_interval,
        )

        _dataframe.to_csv(f"{self.datadir}/data.csv", index=False)

    def run(self) -> None:
        self.download_save_data()


    def download_historical_ohlcv_data(
        self,
        symbols: list[str],
        since: str,
        candle_interval: str,
    ) -> pd.DataFrame:
        """
        Refresh stored ohlcv data.
        :return: List of pairs that are not available.
        """

        for symbol in symbols:
            logger.debug(f"Downloading symbol {symbol}")
            dataframe = self.fetch_historical_ohlcv_data("binance", symbol, since, candle_interval, 20)

        return dataframe

    def fetch_historical_ohlcv_data(self, exchange, symbol, since, candle_interval, limit=100):
        """Fetch historical OHLCV data from an exchange."""
        exchange = getattr(ccxt, exchange)()  # Initialize exchange instance

        # Preload all markets from exchange
        logger.debug(f"Preload")
        exchange.load_markets()
        logger.debug(f"Postload")
        if symbol not in exchange.symbols:
            raise ValueError(f"Symbol {symbol} not supported on {exchange}")

        parsed_since = exchange.parse8601(since)
    
        data = exchange.fetch_ohlcv(symbol=symbol, timeframe=candle_interval, since=parsed_since, limit=limit)

        return pd.DataFrame(data, columns=["timestamp", "open", "high", "low", "close", "volume"])
