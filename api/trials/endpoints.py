"""Trials API endpoints.

This module contains all endpoints related to trials and performance data.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from api.db_utils import get_db_session, table_exists, get_available_tables
from api.trials.requests_models import PerformanceRequest, TrialsRequest
from api.trials.response_models import PerformanceModel, TrialsModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["trials"])


@router.get("/performance/{trial_id}", response_model=List[PerformanceModel])
def get_performance(request: PerformanceRequest):
    """Query performance data for a given trial.

    Args:
    ----
        request: The request containing the trial ID.

    Returns:
    -------
        List[PerformanceModel]: A list of performance metrics for the specified trial.

    Raises:
    ------
        HTTPException: If the trial data is not found or a database error occurs.

    """
    try:
        table_name = PerformanceModel.get_table_name(trial_id=request.trial_id)

        if not table_exists(table_name):
            # Get available trials
            available_tables = get_available_tables("performance")
            error_msg = f"No performance data found for trial '{request.trial_id}'. "
            if available_tables:
                error_msg += (
                    f"Available trials: "
                    f"{[t.split('.')[1] for t in available_tables]}"
                )
            raise HTTPException(status_code=404, detail=error_msg)

        query = f"""
            SELECT * FROM "{table_name}"
            ORDER BY timestamp
        """

        with get_db_session() as session:
            result = session.execute(text(query))
            rows = result.fetchall()
            if not rows:
                raise HTTPException(
                    status_code=404,
                    detail=f"No performance data found for trial {request.trial_id}",
                )
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying performance data: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get("/available/trials/", response_model=List[TrialsModel])
def get_available_trials(request: TrialsRequest = Depends()):
    """Get all available trials for a given experiment.

    Args:
    ----
        request: The request containing the experiment ID.

    Returns:
    -------
        List[TrialsModel]: A list of all available trials for the specified experiment.

    Raises:
    ------
        HTTPException: If the experiment data is not found or a database error occurs.

    """
    try:
        table_name = TrialsModel.get_table_name()

        if not table_exists(table_name):
            raise HTTPException(
                status_code=404, detail="No trials found in the database"
            )

        query = f"""
            SELECT * FROM "{table_name}"
            WHERE experiment_id = :experiment_id
            ORDER BY created_at DESC
        """

        with get_db_session() as session:
            result = session.execute(
                text(query), {"experiment_id": request.experiment_id}
            )
            rows = result.fetchall()
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying trials: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
