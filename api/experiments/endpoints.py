"""Experiments API endpoints.

This module contains all endpoints related to experiment management.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError, ProgrammingError

from api.experiments.requests_models import ExperimentConfig
from api.experiments.response_models import (
    ExperimentsModel,
    BenchmarkPerformanceResponseModel,
)
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata
from shared.redis.operations import publish_command


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["experiments"])

engine = get_database_engine()
metadata = get_database_metadata()


@router.post("/experiments/")
def create_experiment(request: ExperimentConfig):
    """Create a new experiment with a given configuration.

    Args:
    ----
        request: The experiment configuration containing parameters for the experiment.

    Returns:
    -------
        dict: A status message indicating the experiment was created.

    """
    experiment = request.model_dump()
    publish_command("create_experiment", experiment)
    return {"status": "experiment_creation_submitted"}


@router.get(
    "/experiments/metrics/benchmark/{experiment_id}",
    response_model=List[BenchmarkPerformanceResponseModel],
)
def get_benchmark_metrics(experiment_id: str):
    """Get benchmark metrics for a given experiment.

    Args:
    ----
        experiment_id: The unique identifier of the experiment.

    Returns:
    -------
        List[BenchmarkPerformanceResponseModel]:
            Metrics over time for the benchmark.

    Raises:
    ------
        HTTPException: If the benchmark data is not found or a database error occurs.

    """
    try:
        rows = read_from_table(
            table_type=TableType.BENCHMARK_PERFORMANCE,
            engine=engine,
            metadata=metadata,
            **{"experiment_id": experiment_id},
        )

        if not rows:
            raise HTTPException(status_code=404, detail="Benchmark data not found")

        metrics = []
        for row in rows:
            row_dict = dict(row._mapping)
            timestamp_ms = int(row_dict["timestamp"].timestamp() * 1000)
            metrics.append(
                BenchmarkPerformanceResponseModel(
                    timestamp=timestamp_ms,
                    portfolio_value=row_dict["portfolio_value"],
                    roi=row_dict["roi"],
                    net_profit=row_dict["net_profit"],
                )
            )

        return metrics

    except ProgrammingError:
        # ProgrammingError is raised when the table doesn't exist
        logger.warning(
            "Benchmark metrics table not found (table does not exist): "
            "{experiment_id}. "
        )
        raise HTTPException(status_code=404, detail="Benchmark metrics not found")
    except OperationalError as e:
        logger.error(f"Database error while querying benchmark metrics table: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get("/experiments/", response_model=List[ExperimentsModel])
def list_experiments():
    """List all available experiments.

    Returns
    -------
        List[ExperimentsModel]: A list of all available experiments.

    Raises
    ------
        HTTPException: If an unexpected error occurs while retrieving the data.

    """
    try:
        rows = read_from_table(
            table_type=TableType.EXPERIMENTS,
            engine=engine,
            metadata=metadata,
        )

        experiments = []
        for row in rows:
            row_dict = dict(row._mapping)
            experiments.append(ExperimentsModel(**row_dict))

        return experiments

    except OperationalError as e:
        logger.error(f"Database error while querying experiments: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")
