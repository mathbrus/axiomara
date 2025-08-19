"""Market Data API endpoints.

This module contains all endpoints related to market data.
"""

import logging
from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from api.market_data.requests_models import MarketDataRequest
from api.market_data.response_models import MarketDataModel, MarketDataAvailability
from shared.postgres.db_utils import get_database_engine, get_database_metadata
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["market_data"])

engine = get_database_engine()
metadata = get_database_metadata()


@router.get("/market_data/", response_model=List[MarketDataModel])
def get_market_data(request: MarketDataRequest = Depends()):
    """Query market data for a given market data id.

    Args:
    ----
        request: The request containing market data id.

    Returns:
    -------
        List[MarketDataModel]: A list of market data points matching the query parameters.

    Raises:
    ------
        HTTPException: If the requested data is not found or a database error occurs.

    """
    try:
        rows = read_from_table(
            table_type=TableType.MARKET_DATA,
            engine=engine,
            metadata=metadata,
            id=request.market_data_id,
        )


        return rows

    except OperationalError as e:
        logger.error(f"Database error while querying market data table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get("/available/ohlcv/", response_model=OHLCVAvailability)
def get_available_ohlcv():
    """Get available OHLCV data combinations.

    Returns
    -------
        OHLCVAvailability: A structured object containing exchanges and available pairs.

    Raises
    ------
        HTTPException: If an unexpected error occurs while retrieving the data.

    """
    try:
        tables = get_available_tables("ohlcv")
        parsed_data = parse_ohlcv_tables(tables)
        return OHLCVAvailability(
            exchanges=list(parsed_data.keys()), pairs_by_exchange=parsed_data
        )
    except Exception as e:
        logger.error(f"Error while getting available OHLCV data: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@router.get("/ohlcv/timerange/", response_model=OHLCVTimeRange)
def get_ohlcv_time_range(request: OHLCVTimeRangeRequest):
    """Get the time range of available OHLCV data for a given exchange and pair.

    Args:
    ----
        request: The request containing exchange and pair parameters.

    Returns:
    -------
        OHLCVTimeRange: The time range of available data.

    Raises:
    ------
        HTTPException: If the data is not found or a database error occurs.

    """
    try:
        table_name = OHLCVModel.get_table_name(
            exchange=request.exchange, pair=request.pair
        )

        if not table_exists(table_name):
            # Get available tables for this exchange
            available_tables = get_available_tables(f"ohlcv_{request.exchange}")
            error_msg = (
                f"No OHLCV data found for exchange '{request.exchange}' "
                f"and pair '{request.pair}'. "
            )
            if available_tables:
                error_msg += (
                    f"Available pairs for {request.exchange}: "
                    f"{[t.split('_')[-1] for t in available_tables]}"
                )
            raise HTTPException(status_code=404, detail=error_msg)

        query = f"""
            SELECT MIN(timestamp) as min_timestamp, MAX(timestamp) as max_timestamp
            FROM "{table_name}"
        """

        with get_db_session() as session:
            result = session.execute(text(query))
            row = result.fetchone()
            if not row or row[0] is None or row[1] is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"No data found for {request.exchange} {request.pair}",
                )

            return OHLCVTimeRange(min_timestamp=row[0], max_timestamp=row[1])

    except OperationalError as e:
        logger.error(f"Database error while querying OHLCV time range: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
