import logging
import pandas as pd

from deepalpharesearch.data.db.db import Database
from deepalpharesearch.data.path_handler import PathHandler
from deepalpharesearch.data.types import InMemoryOHLCVData
from deepalpharesearch.data.utils import maybe_create_path


logger = logging.getLogger(__name__)

class DataHandler:
    def __init__(self, config: dict, db: bool = False) -> None:
        self.config = config
        if db:
            self.database = Database(logger, self.config)

    # TODO : type the timestamps
    # TODO : TEST THIS !
    def load_ohlcv_data(self, exchanges: list, pairs: list, start_ts, end_ts):

        ohlcv_data = InMemoryOHLCVData(exchanges=exchanges, pairs=pairs)

        for exchange in exchanges:
            for pair in pairs:

                candles_data = self._load_ohlcv_from_file(
                    exchange=exchange,
                    pair=pair, 
                    start_ts=start_ts,
                    end_ts=end_ts
                    )
                
                ohlcv_data[exchange][pair] = candles_data
        
        return ohlcv_data

    # TODO : type the timestamps
    def _load_ohlcv_from_file(self, exchange: str, pair: str, start_ts, end_ts):
        pdf = pd.read_csv(PathHandler.ohlcv_file(exchange, pair))
        mask = (pdf['timestamp'] >= start_ts) & (pdf['timestamp'] <= end_ts)
        print(pdf)
        return pdf[mask]

    # TODO : make this async
    def persist_ohlcv_to_file(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        csv_path = maybe_create_path(PathHandler.ohlcv_file(exchange, pair))
        pdf.to_csv(csv_path, index=False)

    def load_ohlcv_from_table(self):
        pass

    async def insert_ohlcv_table(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        await self.database.insert_ohlcv_table(exchange, pair, pdf)
