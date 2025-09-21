"""Strategies API endpoints.

This module contains all endpoints related to strategy management.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException
from minio.error import S3Error
from sqlalchemy.exc import OperationalError

from api.strategies.requests_models import StrategyConfig
from api.strategies.response_models import StrategiesModel, StrategyCodeModel
from shared.minio.utils import read_strategy_from_object_store_as_text
from shared.postgres.db_utils import get_database_engine, get_database_metadata
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.redis.operations import publish_command


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["strategies"])

engine = get_database_engine()
metadata = get_database_metadata()


@router.get("/strategies/", response_model=List[StrategiesModel])
def list_strategies():
    """List all available strategies.

    Returns
    -------
        List[StrategyModel]: A list of strategies.

    Raises
    ------
        HTTPException: If the requested data is not found or a database error occurs.

    """
    try:
        rows = read_from_table(
            table_type=TableType.STRATEGIES,
            engine=engine,
            metadata=metadata,
        )

        # Convert raw rows to Pydantic models
        strategies = []
        for row in rows:
            # Convert SQLAlchemy Row to dict and create Pydantic model
            row_dict = dict(row._mapping)
            strategies.append(StrategiesModel(**row_dict))

        return strategies

    except OperationalError as e:
        logger.error(f"Database error while querying strategies table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get(
    "/strategies/{strategy_name}/{strategy_version}", response_model=StrategyCodeModel
)
def get_strategy(
    strategy_name: str,
    strategy_version: str,
):
    """Get raw code for a specific strategy.

    Args:
    ----
        strategy_name: Name of the strategy to retrieve raw code for.
        strategy_version: Version of the strategy to retrieve raw code for.

    Returns:
    -------
        Raw code for the strategy.

    Raises:
    ------
        HTTPException: If strategy doesn't exist or there's an error

    """
    try:
        raw_code = read_strategy_from_object_store_as_text(
            strategy_name,
            strategy_version,
        )
        return StrategyCodeModel(code=raw_code)

    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Strategy not found: {strategy_name} version: {strategy_version}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve strategy '{strategy_name} "
        f"version: {strategy_version}'"
        raise HTTPException(status_code=500, detail=message)
    except Exception as e:
        logger.error(f"Unexpected error retrieving strategy '{strategy_name}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/strategies/")
def insert_strategy(request: StrategyConfig):
    """Insert a new strategy based on its raw code.

    Args:
    ----
        request: The request containing the raw code of the strategy.

    Returns:
    -------
        dict: A status message indicating the strategy insertion was submitted.

    """
    strategy = request.model_dump()
    publish_command("insert_strategy", strategy)
    return {"status": "strategy_insertion_submitted"}
