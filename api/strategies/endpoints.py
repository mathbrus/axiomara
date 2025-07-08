"""Strategies API endpoints.

This module contains all endpoints related to strategy management.
"""

import logging
from typing import List

from fastapi import APIRouter

from api.strategies.response_models import StrategyModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["strategies"])


@router.get("/available/strategies/", response_model=List[StrategyModel])
def get_available_strategies():
    """Get all available strategies.

    Returns
    -------
        List[StrategyModel]: A list of all available strategies with their parameters.

    """
    strategies = []
    return strategies
