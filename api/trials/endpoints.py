"""Trials API endpoints.

This module contains all endpoints related to trials and performance data.
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from minio.error import S3Error
from sqlalchemy.exc import OperationalError

from api.trials.response_models import (
    TrialPerformanceModel,
    TrialOperationsModel,
    TrialsModel,
    TrialTracebackModel,
    TrialLogsModel,
)
from api.parsing_utils.trials import (
    parse_trial_performance_metrics,
    parse_trial_operations_metrics,
)
from shared.minio.utils import (
    read_trial_logs_from_object_store,
    read_trial_traceback_from_object_store,
)
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["trials"])

engine = get_database_engine()
metadata = get_database_metadata()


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
        raw_rows = read_from_table(
            table_type=TableType.TRIALS,
            engine=engine,
            metadata=metadata,
            filters={"experiment_id": experiment_id},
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


@router.get(
    "/trials/metrics/performance/{trial_id}", response_model=List[TrialPerformanceModel]
)
def get_metrics_performance(trial_id: str):
    """Get performance metrics for a given trial.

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
        raw_logs = read_trial_logs_from_object_store(trial_id)
        parsed_metrics = parse_trial_performance_metrics(raw_logs)

        # Create a list of TrialPerformanceModel instances from the parsed data
        metrics = []
        for i in range(len(parsed_metrics["timestamp"])):
            metric = TrialPerformanceModel(
                timestamp=parsed_metrics["timestamp"][i],
                roi=parsed_metrics["roi"][i],
                net_profit=parsed_metrics["net_profit"][i],
                portfolio_value=parsed_metrics["portfolio_value"][i],
            )
            metrics.append(metric)

        return metrics

    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Trial logs not found: {trial_id}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve trial logs '{trial_id}'"
        raise HTTPException(status_code=500, detail=message)
    except Exception as e:
        logger.error(f"Unexpected error retrieving trial logs '{trial_id}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/trials/metrics/operations/{trial_id}", response_model=List[TrialOperationsModel]
)
def get_metrics_operations(trial_id: str):
    """Get operations (number of orders, transfers, fees, ...)
    metrics for a given trial.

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
        raw_logs = read_trial_logs_from_object_store(trial_id)
        parsed_metrics = parse_trial_operations_metrics(raw_logs)

        # Create a list of TrialOperationsModel instances from the parsed data
        metrics = []
        for i in range(len(parsed_metrics["timestamp"])):
            metric = TrialOperationsModel(
                timestamp=parsed_metrics["timestamp"][i],
                total_filled_orders=parsed_metrics["total_filled_orders"][i],
                total_completed_transfers=parsed_metrics["total_completed_transfers"][
                    i
                ],
                total_fees_paid=parsed_metrics["total_fees_paid"][i],
                total_risk_management_pnl_guardrail_orders=parsed_metrics[
                    "total_risk_management_pnl_guardrail_orders"
                ][i],
                total_risk_management_exposure_guardrail_orders=parsed_metrics[
                    "total_risk_management_exposure_guardrail_orders"
                ][i],
                total_rebalancing_transfers=parsed_metrics[
                    "total_rebalancing_transfers"
                ][i],
            )
            metrics.append(metric)

        return metrics

    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Trial logs not found: {trial_id}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve trial logs '{trial_id}'"
        raise HTTPException(status_code=500, detail=message)
    except Exception as e:
        logger.error(f"Unexpected error retrieving trial logs '{trial_id}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/trials/logs/{trial_id}", response_model=TrialLogsModel)
def get_trial_logs(trial_id: str):
    """Get trial logs for a given trial.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        TrialLogsModel: Logs for the specified trial.

    Raises:
    ------
        HTTPException: If the trial logs are not found or an object store error occurs.

    """
    try:
        raw_logs = read_trial_logs_from_object_store(trial_id)
        return TrialLogsModel(logs=raw_logs)
    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Trial logs not found: {trial_id}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve trial logs '{trial_id}'"
        raise HTTPException(status_code=500, detail=message)
    except Exception as e:
        logger.error(f"Unexpected error retrieving trial logs '{trial_id}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/trials/traceback/{trial_id}", response_model=Optional[TrialTracebackModel]
)
def get_trial_traceback(trial_id: str):
    """Get trial traceback for a given trial.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        TrialTracebackModel: Traceback for the specified trial if the trial failed,
        otherwise None.

    Raises:
    ------
        HTTPException: If an object store error occurs.

    """
    try:
        raw_traceback = read_trial_traceback_from_object_store(trial_id)
        return TrialTracebackModel(traceback=raw_traceback)
    except S3Error as e:
        if e.code == "NoSuchKey":
            return None
        message = f"Failed to retrieve trial traceback '{trial_id}'"
        raise HTTPException(status_code=500, detail=message)
