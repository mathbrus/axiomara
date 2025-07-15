"""Strategies API endpoints.

This module contains all endpoints related to strategy management.
"""

import logging
from typing import List

from fastapi import APIRouter

from api.strategies.response_models import StrategyModel
from api.strategies.utils import get_strategy_metadata, list_strategy_names

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["strategies"])


@router.get("/strategies/", response_model=List[str])
def get_strategy_names():
    """Get all available strategy names.

    Returns a list of strategy names available in MinIO without downloading
    the full metadata files.

    Returns
    -------
        List[str]: A list of strategy names.

    Raises
    ------
        HTTPException: If there's an error connecting to MinIO.

    """
    try:
        strategy_names = list_strategy_names()
        logger.info(f"Returning {len(strategy_names)} strategy names")
        return strategy_names
    except Exception as e:
        logger.error(f"Error in get_strategy_names: {e}")
        raise


@router.get("/strategies/{strategy_name}/parameters", response_model=StrategyModel)
def get_strategy_parameters(strategy_name: str):
    """Get parameters for a specific strategy.

    Downloads and parses the metadata file for the specified strategy
    from MinIO and returns the strategy information with parameters.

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
        strategy_model = get_strategy_metadata(strategy_name)
        logger.info(f"Returning parameters for strategy: {strategy_name}")
        return strategy_model
    except Exception as e:
        logger.error(f"Error in get_strategy_parameters for '{strategy_name}': {e}")
        raise
