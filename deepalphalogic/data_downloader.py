import asyncio
import logging

import ccxt.async_support as ccxt  # Use async version of ccxt
import pandas as pd

from deepalphalogic.config import CONFIG
from deepalphalogic.db.daldb import DALDatabase
from deepalphalogic.utils import maybe_create_path


logger = logging.getLogger(__name__)

# TODO : Temporary workaround while developping. Needs a clean solution
logging.getLogger("ccxt").setLevel(logging.INFO)
logging.getLogger("urllib3").setLevel(logging.INFO)
logging.getLogger("aiosqlite").setLevel(logging.INFO)

class DataDownloader:
    def __init__(self) -> None:
        # TODO : overwrite config file values with command line arguments
        self.config = CONFIG
        self.exchanges = self.config["download_data"]["exchanges"]
        self.symbols = self.config["download_data"]["symbols"]
        self.datadir = self.config["data"]["data_dir"]
        self.since = self.config["download_data"]["since"]
        self.candle_interval = self.config["download_data"]["candle_interval"]
        self.erase = bool(self.config["download_data"]["erase"])

        self.database = DALDatabase(logger, self.config)

    async def download_save_data(self, exchange, symbol) -> None:

        pdf = await self.download_historical_ohlcv_data(
                exchange=exchange,
                symbol=symbol,
                since=self.since,
                candle_interval=self.candle_interval,
            )

        await self.database.insert_historical_ohlcv_data(exchange, symbol, pdf)
        # TODO : remove csv file
        output_dir = maybe_create_path(f"{self.datadir}/{exchange}")
        pdf.to_csv(f"{output_dir}/data.csv", index=False)


    def run(self) -> None:

        logger.info(
            f"About to download symbols: {self.symbols}, on exchanges {self.exchanges}, since {self.since}, with a "
            f"candle_interval: {self.candle_interval} to {self.datadir}"
        )

        async def _run():
            tasks = [self.database.initialise()]
            for exchange in self.exchanges:
                for symbol in self.symbols:
                    tasks.append(self.download_save_data(exchange, symbol))
            tasks.append(self.database.close())
            await asyncio.gather(*tasks)  # Run all downloads concurrently

        asyncio.run(_run())

        logger.info("All data downloaded and saved.")

    async def download_historical_ohlcv_data(
        self,
        exchange: str,
        symbol: str,
        since: str,
        candle_interval: str,
    ) -> pd.DataFrame:
        """
        Refresh stored ohlcv data.
        :return: List of pairs that are not available.
        """

        logger.debug(f"Starting download of symbol {symbol} on exchange {exchange}.")
        exchange = getattr(ccxt, exchange)()  # Initialize exchange instance

        # Preload all markets from exchange
        await exchange.load_markets()
        if symbol not in exchange.symbols:
            raise ValueError(f"Symbol {symbol} not supported on {exchange}")

        parsed_since = exchange.parse8601(since)
    
        data = await exchange.fetch_ohlcv(symbol=symbol, timeframe=candle_interval, since=parsed_since, limit=100)

        await exchange.close()  # Close the connection

        dataframe = pd.DataFrame(data, columns=["timestamp", "open", "high", "low", "close", "volume"])

        logger.debug(f"Done downloading of symbol {symbol} on exchange {exchange}.")

        return dataframe

