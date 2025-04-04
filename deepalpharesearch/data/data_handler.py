import logging
import pandas as pd
from typing import List, Dict, Any

from deepalpharesearch.data.db.db import Database
from deepalpharesearch.data.path_handler import PathHandler
from deepalpharesearch.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.data.utils import maybe_create_path


logger = logging.getLogger(__name__)

class DataHandler:
    def __init__(self, config: Dict[str, Any], db: bool = False):
        self.config = config
        if db:
            self.database = Database(logger, self.config)

    def load_ohlcv_data(
        self, 
        exchanges: List[str], 
        pairs: List[str], 
        start_ts: int, 
        end_ts: int,
        source: str = "file"
    ) -> InMemoryOHLCVData:
        
        ohlcv_data = InMemoryOHLCVData(exchanges=exchanges, pairs=pairs)
        
        if source == "file":
            for exchange in exchanges:
                for pair in pairs:
                    candles_data = self._load_ohlcv_from_file(
                        exchange=exchange,
                        pair=pair, 
                        start_ts=start_ts,
                        end_ts=end_ts
                        )
                    
                    ohlcv_data.insert(exchange, pair, candles_data)

        elif source == "db":
            for exchange in exchanges:
                for pair in pairs:
                    candles_data = self._load_ohlcv_from_table(
                        exchange=exchange,
                        pair=pair, 
                        start_ts=start_ts,
                        end_ts=end_ts
                        )
                    ohlcv_data.insert(exchange, pair, candles_data)
                        
        return ohlcv_data

    def _load_ohlcv_from_file(self, exchange: str, pair: str, start_ts: int, end_ts: int) -> pd.DataFrame:
        pdf = pd.read_csv(PathHandler.ohlcv_file(exchange, pair))
        mask = (pdf['timestamp'] >= start_ts) & (pdf['timestamp'] <= end_ts)
        return pdf[mask]
    
    def _load_ohlcv_from_table(self):
        pass

    # TODO : make this async
    def persist_ohlcv_to_file(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        # TODO : merge this into a single function together with insert_ohlcv_table, taking the destination as an argument,
        # similar to what we do in the load_ohlcv_data function
        csv_path = maybe_create_path(PathHandler.ohlcv_file(exchange, pair))
        pdf.to_csv(csv_path, index=False)

    async def insert_ohlcv_table(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        await self.database.insert_ohlcv_table(exchange, pair, pdf)
