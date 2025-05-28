import logging
import pandas as pd
from typing import List
import time
from sqlalchemy.exc import ProgrammingError

from exceptions import DataNotAvailableException
from helpers.db.db import Database
from shared.models import TableType
from helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from trading.performance import Performance
from trading.order_book import Orderbook
from utils import candle_interval_to_timestamp

logger = logging.getLogger(__name__)

class ExperimentDataHandler:
    
    def __init__(self):
        self.database = Database(asynchronous=False)

        # Create the trials table if it doesn't exist
        self.database.maybe_create_table(
            table_type=TableType.TRIALS
        )

        # Create the experiments table if it doesn't exist
        self.database.maybe_create_table(
            table_type=TableType.EXPERIMENTS
        )

    def insert_trial(self, trial_id: str, experiment_id: str) -> None:
        """
        Insert a new trial entry with 'running' status.
        """
        self.database.insert_into_table(
            table_type=TableType.TRIALS,
            values={
                "id": trial_id,
                "experiment_id": experiment_id,
                "status": "running",
                "created_at": int(time.time()),
                "completed_at": None
            }
        )

    def insert_experiment(self, experiment_id: str, strategy_name: str, num_trials: int) -> None:
        """
        Insert a new experiment entry.
        """
        self.database.insert_into_table(
            table_type=TableType.EXPERIMENTS,
            values={
                "id": experiment_id,
                "strategy_name": strategy_name,
                "num_trials": num_trials,
                "created_at": int(time.time())
            }
        )
    
    def mark_trial_as_success(self, trial_id: str) -> None:
        """
        Mark a trial as successful.
        """
        self.database.update_table(
            table_type=TableType.TRIALS,
            values={
                "status": "success",
                "completed_at": int(time.time())
            },
            where_clause={"id": trial_id}
        )

    def persist_performance_data(
        self, 
        trial_id: str, 
        performance: Performance
    ) -> None:
        """
        Save the experiment data to the database.
        """
        self.database.insert_dataframe_to_table(
            table_type=TableType.PERFORMANCE,
            trial_id=trial_id,
            data=performance.to_dataframe()
        )

    def persist_orderbook_data(
        self,
        trial_id: str,
        orderbook: Orderbook
    ) -> None:
        """
        Save the orderbook history to the database.
        """
        # Convert orderbook history to DataFrame
        orderbook_data = []
        
        # Process archived orders
        for order in orderbook.orders_archive.values():
            order_data = {
                "termination_ts": order.termination_ts,
                "exchange": order.exchange,
                "pair": order.pair,
                "direction": str(order.direction),
                "order_price": order.order_price,
                "filled_price": order.filled_price,
                "qty": order.qty,
                "order_id": order.order_id
            }
            orderbook_data.append(order_data)
        
        if orderbook_data:
            df = pd.DataFrame(orderbook_data)
            self.database.insert_dataframe_to_table(
                table_type=TableType.ORDERBOOK_HISTORY,
                trial_id=trial_id,
                data=df
            )


class OHLCVDataHandler:

    def __init__(self, asynchronous: bool = False):
        self.database = Database(asynchronous=asynchronous)

    def _data_checks(
        self, 
        candles_data: pd.DataFrame, 
        start_ts: int, 
        end_ts: int, 
        candle_interval: str,
        margin: float
    ) -> bool:
        """
        There are 3 checks to consider that the data is available:
        1. The we have a timestamp that is close enough to the start_ts, considering the candle_interval
        2. The we have a timestamp that is close enough to the end_ts, considering the candle_interval
        3. We have roughly the right amount of rows between start_ts and end_ts, considering the candle_interval
        """
        # Ensure the data is sorted by timestamp
        candles_data = candles_data.sort_values(by='timestamp')
        
        candle_interval_ms = candle_interval_to_timestamp(candle_interval)
        
        if abs(candles_data.iloc[0]['timestamp'] - start_ts) > candle_interval_ms:
            logger.debug(f"The first timestamp ({candles_data.iloc[0]['timestamp']}) is not close enough to the start_ts ({start_ts}), considering the candle_interval")
            return False
        
        if abs(candles_data.iloc[-1]['timestamp'] - end_ts) > candle_interval_ms:
            logger.debug(f"The last timestamp ({candles_data.iloc[-1]['timestamp']}) is not close enough to the end_ts ({end_ts}), considering the candle_interval")
            return False
        
        if len(candles_data) < ((end_ts - start_ts) / candle_interval_ms) * (1 - margin):  # we keep a margin of X % in the number of rows
            logger.debug(f"The number of rows ({len(candles_data)}) is not close enough to the expected number of candles ({end_ts - start_ts / candle_interval_ms}), considering the candle_interval and the margin of {margin}")
            return False
        
        return True
        

    def data_is_available(
        self, 
        exchanges: List[str], 
        pairs: List[str], 
        start_ts: int, 
        end_ts: int,
        candle_interval: str,
        margin: float = 0.1
    ) -> bool:
        """
        Verify if the data is available in the database.
        """
        for exchange in exchanges:
            for pair in pairs:
                try:
                    candles_data = self.database.read_dataframe_from_table(
                        table_type=TableType.OHLCV,
                        exchange=exchange,
                        pair=pair,
                        where_clause=f"timestamp >= {start_ts} AND timestamp <= {end_ts}"
                    )
                    if not self._data_checks(candles_data, start_ts, end_ts, candle_interval, margin):
                        logger.debug(f"Data quality check failed for exchange {exchange} and pair {pair} between {start_ts} and {end_ts} with a candle interval of {candle_interval}")
                        # TODO : either delete the table or have something smarter.
                        return False
                except ProgrammingError as e:
                    logger.debug(f"Table does not exist for exchange {exchange} and pair {pair}: {str(e)}")
                    return False
        return True
    
    def load_data(
        self, 
        exchanges: List[str], 
        pairs: List[str], 
        start_ts: int, 
        end_ts: int,
    ) -> InMemoryOHLCVData:
        """
        Load OHLCV data from the database into memory.
        """
        ohlcv_data = InMemoryOHLCVData(exchanges=exchanges, pairs=pairs)
        
        for exchange in exchanges:
            for pair in pairs:
                candles_data = self.database.read_dataframe_from_table(
                    table_type=TableType.OHLCV,
                    exchange=exchange,
                    pair=pair,
                    where_clause=f"timestamp >= {start_ts} AND timestamp <= {end_ts}"
                )
                if candles_data is None:
                    raise DataNotAvailableException(f"Missing DB table for the data of exchange {exchange} and pair {pair}.")
                ohlcv_data.insert(exchange, pair, candles_data)
                        
        return ohlcv_data
    
    async def init_tables(
        self, 
        exchanges: List[str], 
        pairs: List[str]
    ) -> None:
        await self.database.create_ohlcv_tables_async(
            exchanges=exchanges,
            pairs=pairs
        )

    async def save_data(self, exchange: str, pair: str, pdf: pd.DataFrame) -> None:
        """
        Save OHLCV data to the database.
        """
        
        await self.database.insert_ohlcv_dataframe_to_table_async(
            data=pdf,
            exchange=exchange,
            pair=pair
        )
