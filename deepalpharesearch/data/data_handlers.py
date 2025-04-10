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
        self.database.insert_dataframe_to_table(
            table_type=TableType.PERFORMANCE,
            details_dict={"experiment_id": experiment_id, "trial_id": trial_id},
            data=performance.to_dataframe()
        )


class OHLCVDataHandler:

    def __init__(self, asynchronous: bool = False):
        self.database = Database(asynchronous=asynchronous)

    def load_data(
        self, 
        exchanges: List[str], 
        pairs: List[str], 
        start_ts: int, 
        end_ts: int,
    ) -> InMemoryOHLCVData:
        
        ohlcv_data = InMemoryOHLCVData(exchanges=exchanges, pairs=pairs)
        
        for exchange in exchanges:
            for pair in pairs:
                candles_data = self.database.read_dataframe_from_table(
                    table_type=TableType.OHLCV,
                    details_dict={"exchange": exchange, "pair": pair},
                    where_clause=f"timestamp >= {start_ts} AND timestamp <= {end_ts}"
                )
                ohlcv_data.insert(exchange, pair, candles_data)
                        
        return ohlcv_data
    
    async def init_tables(
        self, 
        exchanges: List[str], 
        pairs: List[str]
    ) -> None:
        await self.database.create_tables(
            table_type=TableType.OHLCV,
            exchanges=exchanges,
            pairs=pairs
        )

    async def save_data(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        await self.database.insert_dataframe_to_table_async(
            table_type=TableType.OHLCV,
            details_dict={"exchange": exchange, "pair": pair},
            data=pdf
        )
