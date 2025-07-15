"""Experiments API endpoints.

This module contains all endpoints related to experiment management.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from api.db_utils import get_db_session, table_exists
from api.experiments.requests_models import ExperimentConfig
from api.experiments.response_models import ExperimentsModel
from api.pubsub import publish_command

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["experiments"])


@router.post("/run-experiment")
def run_experiment(request: ExperimentConfig):
    """Dispatch a new experiment configuration to be processed.

    Args:
    ----
        request: The experiment configuration containing parameters for the experiment.

    Returns:
    -------
        dict: A status message indicating the experiment was dispatched.

    """
    body = request.model_dump_json()
    publish_command("run_experiment", body)
    return {"status": "dispatched"}


@router.get("/available/experiments/", response_model=List[ExperimentsModel])
def get_available_experiments():
    """Get all available experiments.

    Returns
    -------
        List[ExperimentsModel]: A list of all available experiments.

    Raises
    ------
        HTTPException: If an unexpected error occurs while retrieving the data.

    """
    try:
        table_name = ExperimentsModel.get_table_name()

        if not table_exists(table_name):
            raise HTTPException(
                status_code=404, detail="No experiments found in the database"
            )

        query = f"""
            SELECT * FROM "{table_name}"
            ORDER BY created_at DESC
        """

        with get_db_session() as session:
            result = session.execute(text(query))
            rows = result.fetchall()
            return rows

    except OperationalError as e:
        logger.error(f"Database error while querying experiments: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
