"""OHLCV API endpoints.

This module contains all endpoints related to OHLCV market data.
"""

import logging
from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from api.db_utils import (
    get_db_session,
    table_exists,
    get_available_tables,
    parse_ohlcv_tables,
)
from api.ohlcv.requests_models import OHLCVRequest, OHLCVTimeRangeRequest
from api.ohlcv.response_models import OHLCVModel, OHLCVAvailability, OHLCVTimeRange

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["ohlcv"])


@router.get("/ohlcv/", response_model=List[OHLCVModel])
def get_ohlcv(request: OHLCVRequest = Depends()):
    """Query OHLCV data for a given exchange, pair, and time range.

    Args:
    ----
        request: The request containing exchange, pair, and time range parameters.

    Returns:
    -------
        List[OHLCVModel]: A list of OHLCV data points matching the query parameters.

    Raises:
    ------
        HTTPException: If the requested data is not found or a database error occurs.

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

        # Convert integer timestamps to datetime objects
        # Assuming timestamps are in milliseconds, convert to seconds first
        start_dt = datetime.fromtimestamp(request.start / 1000)
        end_dt = datetime.fromtimestamp(request.end / 1000)

        query = f"""
            SELECT * FROM "{table_name}"
            WHERE timestamp >= :start AND timestamp <= :end
            ORDER BY timestamp
        """

        with get_db_session() as session:
            result = session.execute(text(query), {"start": start_dt, "end": end_dt})
            rows = result.fetchall()
            if not rows:
                raise HTTPException(
                    status_code=404,
                    detail=(
                        f"No data found in the specified time range and for exchange "
                        f"{request.exchange} and pair {request.pair}"
                    ),
                )

            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying OHLCV data: {str(e)}")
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
