"""Trials API endpoints.

This module contains all endpoints related to trials and performance data.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError

from api.trials.response_models import TrialPerformanceModel, TrialsModel
from shared.postgres.db_utils import get_database_engine, get_database_metadata
from shared.postgres.operations import read_from_table, table_factory
from shared.postgres.table_types import TableType

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["trials"])

engine = get_database_engine()
metadata = get_database_metadata()


@router.get("/trials/metrics/{trial_id}", response_model=List[TrialPerformanceModel])
def get_metrics(trial_id: str):
    """Get metrics for a given trial.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        List[TrialPerformanceModel]: Metrics over time for the specified trial.

    Raises:
    ------
        HTTPException: If the trial data is not found or a database error occurs.

    """
    try:
        raw_rows = read_from_table(
            table_type=TableType.TRIAL_PERFORMANCE,
            engine=engine,
            metadata=metadata,
            **{"trial_id": trial_id},
        )

        if not raw_rows:
            raise HTTPException(status_code=404, detail="Trial data not found")

        metrics = []
        for row in raw_rows:
            row_dict = dict(row._mapping)
            metrics.append(TrialPerformanceModel(**row_dict))

        return metrics

    except OperationalError as e:
        logger.error(f"Database error while querying trials table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get("/trials/{experiment_id}", response_model=List[TrialsModel])
def list_trials_for_experiment(experiment_id: str):
    """List all trials for a given experiment.

    Args:
    ----
        experiment_id: The unique identifier of the experiment.

    Returns:
    -------
        List[TrialsModel]: A list of all available trials for the specified experiment.

    Raises:
    ------
        HTTPException: If the experiment data is not found or a database error occurs.

    """
    try:
        table = table_factory(metadata=metadata, type=TableType.TRIALS)

        raw_rows = read_from_table(
            table_type=TableType.TRIALS,
            engine=engine,
            metadata=metadata,
            where_condition=table.c.experiment_id == experiment_id,
        )

        if not raw_rows:
            raise HTTPException(
                status_code=404, detail="No trials found for the specified experiment"
            )

        trials = []
        for row in raw_rows:
            row_dict = dict(row._mapping)
            trials.append(TrialsModel(**row_dict))

        return trials

    except OperationalError as e:
        logger.error(f"Database error while querying trials table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
