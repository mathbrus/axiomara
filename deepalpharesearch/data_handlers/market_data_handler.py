import logging
import time
from typing import List

import pandas as pd
from sqlalchemy.exc import ProgrammingError

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.utils import (
    datetime_to_int_timestamp,
    generate_random_id,
    int_timestamp_to_datetime,
)
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.postgres.operations import (
    insert_into_table,
    update_table,
    read_dataframe_from_table,
    read_from_table,
)
from shared.postgres.table_types import TableType
from shared.postgres.utils import (
    get_database_engine,
    get_database_metadata,
)
from shared.types.data import (
    MarketDataType,
    MarketDataStatus,
)

logger = logging.getLogger(__name__)


class MarketDataHandler:
    """Handles all interactions with market data storage and retrieval.

    This class provides methods for loading, interacting with, and storing
    OHLCV (Open, High, Low, Close, Volume) market data. It handles
    data completeness checks and database interactions, providing a unified
    interface for market data operations.

    NOTE: This class is stateless besides the engine and metadata.

    Attributes
    ----------
        logger: The event logger for recording market data operations.
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.

    """

    def __init__(self):
        """Initialize the market data handler."""
        self.logger = EventLogger(logger)
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()

    def get_master_table_entry(
        self, exchange: str, pair: str, since: str, until: str, candle_interval: str
    ) -> str | None:
        """Get the master market data entry if it exists.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').

        Returns:
        -------
            The master market data entry if it exists, otherwise None.

        """
        # Read the market data object from the database
        master_market_data_entry = read_from_table(
            table_type=TableType.MASTER_MARKET_DATA,
            filters={
                "exchange": exchange,
                "pair": pair,
                "since": since,
                "until": until,
                "candle_interval": candle_interval,
            },
            engine=self.engine,
            metadata=self.metadata,
            limit=1,
        )
        if master_market_data_entry:
            return dict(master_market_data_entry[0]._mapping)
        else:
            return None

    def create_master_table_entry(
        self,
        exchange: str,
        pair: str,
        since: str,
        until: str,
        candle_interval: str,
        market_data_type: MarketDataType,
        rows_count_theoretical: int,
        table_id: str = None,
        is_consistent: bool = None,
    ) -> str:
        """Create a master table entry for the market data.

        Args:
        ----
            exchange: Exchange to download data from.
            pair: Trading pair to download.
            since: Start time for data download in ISO 8601 format.
            until: End time for data download in ISO 8601 format.
            candle_interval: Interval for OHLCV candles (e.g., '1m', '1h', '1d').
            market_data_type: Type of market data.
            rows_count_theoretical: Theoretical number of rows that a
                market data object should have.
            table_id: Table identifier of the market data object to reference
                in the DB (only provide if reusing existing market data).
            is_consistent: Whether the market data object is consistent (only provide
                if reusing existing market data).

        Returns:
        -------
            The market data object unique identifier.

        NOTE: The table_id and market_data_object_id are the same
        for new market data objects.

        """
        market_data_object_id = generate_random_id()
        if not table_id:
            table_id = market_data_object_id
            status = MarketDataStatus.DOWNLOADING.value
        else:
            status = MarketDataStatus.SUCCESS.value

        insert_into_table(
            table_type=TableType.MASTER_MARKET_DATA,
            values={
                "id": market_data_object_id,
                "table_id": table_id,
                "status": status,
                "exchange": exchange,
                "pair": pair,
                "since": since,
                "until": until,
                "candle_interval": candle_interval,
                "market_data_type": market_data_type,
                "created_at": int_timestamp_to_datetime(int(time.time() * 1000)),
                "rows_count_theoretical": rows_count_theoretical,
                "is_consistent": is_consistent,
            },
            engine=self.engine,
            metadata=self.metadata,
        )
        return market_data_object_id

    def save_data(self, market_data_id: str, data: pd.DataFrame) -> None:
        """Persist the market data to the database.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.
            data: Pandas dataframe containing the market data.

        """
        insert_into_table(
            table_type=TableType.MARKET_DATA,
            values=data,
            engine=self.engine,
            metadata=self.metadata,
            **{"id": market_data_id},
        )

    def update_master_table_metadata(self, market_data_id: str, metadata: dict) -> None:
        """Update the master table metadata.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.
            metadata: Dictionary containing the metadata to update.

        """
        update_table(
            table_type=TableType.MASTER_MARKET_DATA,
            filters={"id": market_data_id},
            values=metadata,
            engine=self.engine,
            metadata=self.metadata,
        )

    def complete_download(self, market_data_id: str, status: MarketDataStatus) -> None:
        """Complete an data download with corresponding status.

        Args:
        ----
            market_data_id: Unique identifier for the market data object.
            status: Status of the market data download.

        """
        update_table(
            table_type=TableType.MASTER_MARKET_DATA,
            filters={"id": market_data_id},
            values={"status": status.value},
            engine=self.engine,
            metadata=self.metadata,
        )

    def load_data(self, market_data_ids: List[str]) -> MultiLevelMarketData:
        """Load persisted market data from the database into memory.

        Args:
        ----
            market_data_ids: List of market data objects unique identifiers.

        Returns:
        -------
            The loaded data as a MultiLevelMarketData object.

        """
        mapping = {}

        for market_data_id in market_data_ids:
            master_table_entry = read_from_table(
                table_type=TableType.MASTER_MARKET_DATA,
                filters={"id": market_data_id},
                engine=self.engine,
                metadata=self.metadata,
                limit=1,
            )
            master_table_entry = dict(master_table_entry[0]._mapping)
            mapping[master_table_entry["table_id"]] = master_table_entry

        market_data = MultiLevelMarketData()

        for table_id, master_table_entry in mapping.items():
            try:
                candles_data = read_dataframe_from_table(
                    table_type=TableType.MARKET_DATA,
                    engine=self.engine,
                    metadata=self.metadata,
                    **{"id": table_id},
                )

                # Convert timestamp column from datetime to milliseconds timestamp
                candles_data["timestamp"] = candles_data["timestamp"].apply(
                    datetime_to_int_timestamp
                )

            except ProgrammingError as e:
                market_data.logger.log(
                    LogKey.MARKET_DATA_HANDLER_LOAD_TABLE_NOT_FOUND,
                    table_id=table_id,
                    error=e,
                    exc=True,
                )
                continue

            market_data.insert(
                master_table_entry["exchange"], master_table_entry["pair"], candles_data
            )

        return market_data
