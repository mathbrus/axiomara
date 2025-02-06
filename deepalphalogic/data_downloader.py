import asyncio
import logging

import ccxt.async_support as ccxt  # Use async version of ccxt
import pandas as pd
from rich.progress import Progress

from deepalphalogic.config import CONFIG
from deepalphalogic.data.db.daldb import DALDatabase
from deepalphalogic.data.models import HISTORICAL_OHLCV_CSV_COLUMNS
from deepalphalogic.data.path_handler import PathHandler
from deepalphalogic.data.utils import maybe_create_path


logger = logging.getLogger(__name__)


class DataDownloader:
    def __init__(self) -> None:
        # TODO : overwrite config file values with command line arguments
        self.config = CONFIG
        self.exchanges = self.config["download_data"]["exchanges"]
        self.symbols = self.config["download_data"]["symbols"]
        self.since = self.config["download_data"]["since"]
        self.candle_interval = self.config["download_data"]["candle_interval"]
        self.save_csv = self.config["data"]["save_csv"]

        self.database = DALDatabase(logger, self.config)

    async def download_save_data(self, exchange, symbol, rich_progress, progress_task) -> None:

        rich_progress.update(progress_task, description=f"Downloading OHLCV data for {exchange} - {symbol}.")

        pdf = await self.download_historical_ohlcv_data(
                exchange=exchange,
                symbol=symbol,
                since=self.since,
                candle_interval=self.candle_interval,
            )
        
        rich_progress.update(progress_task, description=f"Storing OHLCV data of {exchange} - {symbol}.")

        await self.database.insert_historical_ohlcv(exchange, symbol, pdf)

        if self.save_csv:
            csv_path = maybe_create_path(PathHandler.historical_ohlcv_csv(exchange, symbol))
            pdf.to_csv(csv_path, index=False)

        rich_progress.update(progress_task, advance=1)


    def run(self) -> None:

        logger.info(
            f"About to download symbols: {self.symbols}, on exchanges {self.exchanges}, since {self.since}, with a "
            f"candle_interval: '{self.candle_interval}'."
        )

        async def _run():
            with Progress() as rich_progress:
                progress_task = rich_progress.add_task("Downloading data...", total=len(self.exchanges)*len(self.symbols))

                await self.database.initialise()

                tasks = []
                for exchange in self.exchanges:
                    for symbol in self.symbols:
                        tasks.append(self.download_save_data(exchange, symbol, rich_progress, progress_task))
                await asyncio.gather(*tasks)  # Run all downloads concurrently

                await self.database.close()

                rich_progress.update(progress_task, description="Done downloading and storing data.")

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

        logger.debug(f"Starting download of symbol '{symbol}' on exchange '{exchange}'.")
        exchange = getattr(ccxt, exchange)()  # Initialize exchange instance

        # Preload all markets from exchange
        await exchange.load_markets()
        if symbol not in exchange.symbols:
            raise ValueError(f"Symbol {symbol} not supported on {exchange}")

        parsed_since = exchange.parse8601(since)
    
        data = await exchange.fetch_ohlcv(symbol=symbol, timeframe=candle_interval, since=parsed_since, limit=1000)

        await exchange.close()  # Close the connection

        dataframe = pd.DataFrame(data, columns=HISTORICAL_OHLCV_CSV_COLUMNS)

        logger.debug(f"Done downloading of symbol '{symbol}' on exchange '{exchange}'.")

        return dataframe

