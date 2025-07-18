"""Strategies API endpoints.

This module contains all endpoints related to strategy management.
"""

import logging
import os
from typing import List

from fastapi import APIRouter, HTTPException
from minio.error import S3Error

from api.strategies.response_models import StrategyModel, StrategyParameter
from shared.minio import (
    get_minio_client,
    list_available_strategies,
    get_strategy_metadata,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["strategies"])

MINIO_BUCKET = os.environ["MINIO_STRATEGIES_BUCKET"]


@router.get("/strategies/", response_model=List[str])
def get_strategy_names():
    """Get all available strategy names.

    Returns a list of strategy names available without downloading
    the full metadata files.

    Returns
    -------
        List[str]: A list of strategy names.

    Raises
    ------
        HTTPException: If there's an error connecting to the bucket..

    """
    try:
        client = get_minio_client()
        strategy_names = list_available_strategies(client, MINIO_BUCKET)
        logger.info(f"Returning {len(strategy_names)} strategy names")
        return strategy_names
    except S3Error as e:
        logger.error(f"MinIO error listing strategies: {e}")
        raise HTTPException(status_code=500, detail="Failed to list strategies")
    except Exception as e:
        logger.error(f"Unexpected error listing strategies: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/strategies/{strategy_name}/parameters", response_model=StrategyModel)
def get_strategy_parameters(strategy_name: str):
    """Get parameters for a specific strategy.

    Downloads and parses the metadata file for the specified strategy
    and returns the strategy information with parameters.

    Args:
    ----
        strategy_name: Name of the strategy to retrieve parameters for.

    Returns:
    -------
        StrategyModel: Strategy metadata with parameters

    Raises:
    ------
        HTTPException: If strategy doesn't exist or there's an error

    """
    try:
        client = get_minio_client()
        metadata = get_strategy_metadata(client, MINIO_BUCKET, strategy_name)

        # Convert parameters to StrategyParameter objects
        parameters = []
        for param_data in metadata.get("parameters", []):
            param = StrategyParameter(**param_data)
            parameters.append(param)

        # Create StrategyModel
        strategy_model = StrategyModel(
            name=metadata["strategy_name"], parameters=parameters
        )

        logger.info(f"Returning parameters for strategy: {strategy_name}")
        return strategy_model

    except S3Error as e:
        if e.code == "NoSuchKey":
            logger.warning(f"Strategy not found: {strategy_name}")
            raise HTTPException(status_code=404, detail="Strategy not found")
        logger.error(f"MinIO error retrieving strategy '{strategy_name}': {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve strategy")
    except ValueError as e:
        logger.error(f"Error parsing metadata for strategy '{strategy_name}': {e}")
        raise HTTPException(status_code=500, detail="Invalid strategy metadata")
    except Exception as e:
        logger.error(f"Unexpected error retrieving strategy '{strategy_name}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
