"""Market Data API endpoints.

This module contains all endpoints related to market data.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError

from api.market_data.requests_models import (
    GetMarketDataObjectRequest,
    CreateMarketDataObjectRequest,
)
from api.market_data.response_models import (
    MasterMarketDataModel,
    MarketDataModel,
)
from api.pubsub import publish_command
from shared.postgres.db_utils import get_database_engine, get_database_metadata
from shared.postgres.operations import read_from_table, read_row_from_table
from shared.postgres.table_types import TableType


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["market_data"])

engine = get_database_engine()
metadata = get_database_metadata()


@router.get("/market_data/", response_model=List[MasterMarketDataModel])
def list_market_data_objects():
    """List all available market data objects.

    Returns:
    -------
        List[MasterMarketDataModel]: A list of all market data objects.

    Raises:
    ------
        HTTPException: If the requested data is not found or a database error occurs.

    """
    try:
        rows = read_from_table(
            table_type=TableType.MARKET_DATA,
            engine=engine,
            metadata=metadata,
        )

        return rows

    except OperationalError as e:
        logger.error(f"Database error while querying market data table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get("/market_data/{market_data_object_id}", response_model=MarketDataModel)
def get_market_data_object(request: GetMarketDataObjectRequest):
    """Get a market data object.
    
    Args:
    ----
        request: The request containing the market data id.
        
    Returns:
    -------
        MarketDataModel: The market data object.
        
    Raises:
    ------
        HTTPException: If the data is not found or a database error occurs.

    """
    try:
        identifier = request.market_data_object_id

        market_data_object = read_row_from_table(
                    table_type=TableType.MARKET_DATA,
                    engine=engine,
                    metadata=metadata,
                    **{"id": identifier},
                )
        if not market_data_object:
            raise HTTPException(status_code=404, detail="Market data object not found")
        return market_data_object
    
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
