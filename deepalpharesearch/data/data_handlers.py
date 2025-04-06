import pandas as pd
from typing import List

from deepalpharesearch.data.db.db import Database
from deepalpharesearch.data.db.enums import TableType
from deepalpharesearch.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.data.path_handler import PathHandler
from deepalpharesearch.data.utils import maybe_create_path
from deepalpharesearch.trading.performance import Performance


class ExperimentDataHandler:
    
    def __init__(self):
        self.database = Database(asynchronous=False)

    def persist_performance_data(
        self, 
        experiment_id: str, 
        trial_id: str, 
        performance: Performance
    ) -> None:
        """
        Save the experiment data to the database.
        """

        # self.database.insert_performance_table(experiment_id, trial_id, performance.to_dataframe())
        self.database.insert_table(
            table_type=TableType.PERFORMANCE,
            details_dict={"experiment_id": experiment_id, "trial_id": trial_id},
            data=performance.to_dataframe()
        )


class OHLCVDataHandler:

    def __init__(self, db: bool = False):
        if db:
            self.database = Database(asynchronous=True)

    def load_data(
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

    @staticmethod
    def _load_ohlcv_from_file(exchange: str, pair: str, start_ts: int, end_ts: int) -> pd.DataFrame:
        pdf = pd.read_csv(PathHandler.ohlcv_file(exchange, pair))
        mask = (pdf['timestamp'] >= start_ts) & (pdf['timestamp'] <= end_ts)
        return pdf[mask]
    
    @staticmethod
    def _load_ohlcv_from_table():
        pass

    # TODO : make this async
    def persist_ohlcv_to_file(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        # TODO : merge this into a single function together with insert_ohlcv_table, taking the destination as an argument,
        # similar to what we do in the load_ohlcv_data function
        csv_path = maybe_create_path(PathHandler.ohlcv_file(exchange, pair))
        pdf.to_csv(csv_path, index=False)

    async def insert_ohlcv_table(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        await self.database.insert_table(
            table_type=TableType.OHLCV,
            details_dict={"exchange": exchange, "pair": pair},
            data=pdf
        )
