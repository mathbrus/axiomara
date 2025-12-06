"""Market Data API endpoints.

This module contains all endpoints related to market data.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError, ProgrammingError

from api.market_data.requests_models import (
    CreateMarketDataObjectRequest,
)
from api.market_data.response_models import (
    MasterMarketDataModel,
    MarketDataResponseModel,
)
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata
from shared.redis.operations import publish_command


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["market_data"])

engine = get_database_engine()
metadata = get_database_metadata()


@router.get("/market_data/", response_model=List[MasterMarketDataModel])
def list_market_data_objects():
    """List all available market data objects.

    Returns
    -------
        List[MasterMarketDataModel]: A list of all market data objects.

    Raises
    ------
        HTTPException: If the requested data is not found or a database error occurs.

    """
    try:
        rows = read_from_table(
            table_type=TableType.MASTER_MARKET_DATA,
            engine=engine,
            metadata=metadata,
        )

        # Convert raw rows to Pydantic models
        market_data_objects = []
        for row in rows:
            # Convert SQLAlchemy Row to dict and create Pydantic model
            row_dict = dict(row._mapping)
            market_data_objects.append(MasterMarketDataModel(**row_dict))

        return market_data_objects

    except OperationalError as e:
        logger.error(f"Database error while querying market data table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get(
    "/market_data/{market_data_object_id}", response_model=List[MarketDataResponseModel]
)
def get_market_data_object(market_data_object_id: str):
    """Get a market data object.

    Args:
    ----
        market_data_object_id: The unique identifier of the market data object.

    Returns:
    -------
        List[MarketDataResponseModel]: The market data object.

    Raises:
    ------
        HTTPException: If the data is not found or a database error occurs.

    """
    try:
        # First, query the master_market_data table to get the table_id
        # For "reused" market data objects,
        # the table_id differs from the market_data_object_id
        master_rows = read_from_table(
            table_type=TableType.MASTER_MARKET_DATA,
            engine=engine,
            metadata=metadata,
            filters={"id": market_data_object_id},
        )

        if not master_rows:
            raise HTTPException(
                status_code=404, detail="Market data object not found in master table"
            )

        # Extract the table_id from the master entry
        master_row = dict(master_rows[0]._mapping)
        table_id = master_row["table_id"]

        # Now query the actual market data table using the table_id
        raw_rows = read_from_table(
            table_type=TableType.MARKET_DATA,
            engine=engine,
            metadata=metadata,
            **{"id": table_id},
        )

        if not raw_rows:
            raise HTTPException(status_code=404, detail="Market data object not found")

        # Convert raw rows to Pydantic models
        market_data_objects = []
        for row in raw_rows:
            # Convert SQLAlchemy Row to dict and create Pydantic model
            row_dict = dict(row._mapping)
            timestamp_ms = int(row_dict["timestamp"].timestamp() * 1000)
            market_data_objects.append(
                MarketDataResponseModel(
                    timestamp=timestamp_ms,
                    open=row_dict["open"],
                    high=row_dict["high"],
                    low=row_dict["low"],
                    close=row_dict["close"],
                    volume=row_dict["volume"],
                )
            )

        return market_data_objects

    except ProgrammingError:
        # ProgrammingError is raised when the table doesn't exist
        logger.warning(
            "Market data object not found (table does not exist): "
            f"{market_data_object_id}. "
        )
        raise HTTPException(status_code=404, detail="Market data object not found")
    except OperationalError as e:
        logger.error(f"Database error while querying market data table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.post("/market_data/")
def create_market_data_object(request: CreateMarketDataObjectRequest):
    """Create a market data object.

    Args:
    ----
        request: The request containing the market data object information.

    Returns:
    -------
        dict: A status message indicating the market data object creation was submitted.

    """
    market_data_object = request.model_dump()
    publish_command("create_market_data_object", market_data_object)
    return {"status": "market_data_object_creation_submitted"}
