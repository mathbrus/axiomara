"""Database setup and teardown functions for market data in integration tests."""

import logging
import time
from typing import Dict, List

import pandas as pd
from sqlalchemy import delete

from deepalpharesearch.data_handlers.market_data_handler import MarketDataHandler
from deepalpharesearch.utils import int_timestamp_to_datetime
from shared.postgres.operations import insert_into_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import (
    get_database_engine,
    get_database_metadata,
    table_factory,
)
from shared.types.data import MarketDataType, MarketDataStatus

logger = logging.getLogger(__name__)


def insert_mock_market_data_in_db(
    market_data_ids: List[str],
    market_data: Dict[str, pd.DataFrame],
    exchange: str,
    pair: str,
    since: str,
    until: str,
    candle_interval: str,
) -> None:
    """Insert mock market data into the database.

    Creates master table entries and saves the actual market data for each
    market data ID provided.

    Args:
        market_data_ids: List of market data IDs to create.
        market_data: Dictionary mapping market_data_id to DataFrame with OHLCV data.
        exchange: Exchange name for the market data.
        pair: Trading pair for the market data.
        since: Start time in ISO8601 format.
        until: End time in ISO8601 format.
        candle_interval: Candle interval (e.g., '1m', '1h', '1d').

    """
    handler = MarketDataHandler()
    engine = get_database_engine()
    metadata = get_database_metadata()

    for market_data_id in market_data_ids:
        if market_data_id not in market_data:
            raise ValueError(
                f"Market data DataFrame not provided for ID: {market_data_id}"
            )

        data = market_data[market_data_id].copy()

        # Convert timestamp from milliseconds to datetime for database storage
        if "timestamp" in data.columns:
            data["timestamp"] = pd.to_datetime(data["timestamp"], unit="ms")

        # Calculate theoretical row count
        rows_count_theoretical = len(data)

        # Create master table entry with the provided market_data_id
        insert_into_table(
            table_type=TableType.MASTER_MARKET_DATA,
            values={
                "id": market_data_id,
                "table_id": market_data_id,
                "status": MarketDataStatus.SUCCESS.value,
                "exchange": exchange,
                "pair": pair,
                "since": since,
                "until": until,
                "candle_interval": candle_interval,
                "market_data_type": MarketDataType.NEW.value,
                "created_at": int_timestamp_to_datetime(int(time.time() * 1000)),
                "rows_count_theoretical": rows_count_theoretical,
                "is_consistent": True,
            },
            engine=engine,
            metadata=metadata,
        )

        # Save the actual data
        handler.save_data(market_data_id=market_data_id, data=data)

        logger.info(f"Set up mock market data: {market_data_id}")


def delete_mock_market_data_from_db(market_data_id: str) -> None:
    """Delete mock market data from the database.

    Removes the master table entry and drops the per-ID market data table
    that was created during setup.

    Args:
        market_data_id: The market data ID to delete.

    """
    engine = get_database_engine()
    metadata = get_database_metadata()

    # 1. Delete the row from the master_market_data table
    master_table = table_factory(metadata=metadata, type=TableType.MASTER_MARKET_DATA)
    stmt = delete(master_table).where(master_table.c.id == market_data_id)
    with engine.begin() as conn:
        conn.execute(stmt)
    logger.info(f"Deleted master table entry: {market_data_id}")

    # 2. Drop the per-ID market data table
    market_data_table = table_factory(
        metadata=metadata, type=TableType.MARKET_DATA, id=market_data_id
    )
    market_data_table.drop(engine, checkfirst=True)
    logger.info(f"Dropped market data table for: {market_data_id}")
