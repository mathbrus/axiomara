"""Utility functions for agent operations."""

import requests
from typing import Dict, Any, Optional
from datetime import datetime

from fastapi import HTTPException
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata

engine = get_database_engine()
metadata = get_database_metadata()


def get_strategy_code_from_trial_id(trial_id: str) -> str:
    """Get strategy code from a trial_id.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        The strategy code as a string.

    Raises:
    ------
        HTTPException: If trial, experiment, or strategy is not found.

    """
    # Query trials table to get experiment_id
    try:
        trial_rows = read_from_table(
            table_type=TableType.TRIALS,
            engine=engine,
            metadata=metadata,
            filters={"id": trial_id},
        )

        if not trial_rows:
            raise HTTPException(status_code=404, detail="Trial not found")

        trial_row = dict(trial_rows[0]._mapping)
        experiment_id = trial_row["experiment_id"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to query trial: {str(e)}")

    # Query experiments table to get strategy_name and strategy_version
    try:
        experiment_rows = read_from_table(
            table_type=TableType.EXPERIMENTS,
            engine=engine,
            metadata=metadata,
            filters={"id": experiment_id},
        )

        if not experiment_rows:
            raise HTTPException(status_code=404, detail="Experiment not found")

        experiment_row = dict(experiment_rows[0]._mapping)
        strategy_name = experiment_row["strategy_name"]
        strategy_version = experiment_row["strategy_version"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to query experiment: {str(e)}"
        )

    # Call the existing strategy retrieval endpoint
    try:
        response = requests.get(
            f"http://localhost:8000/api/strategies/{strategy_name}/{strategy_version}",
            timeout=30.0,
        )
        response.raise_for_status()
        strategy_data = response.json()
        return strategy_data["code"]
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail="Strategy not found")
        raise HTTPException(status_code=502, detail="Failed to retrieve strategy")
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=502, detail="Failed to retrieve strategy")


def get_stack_trace_from_trial_id(trial_id: str) -> Optional[str]:
    """Get stack trace from a trial_id.

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        The traceback string if it exists, None otherwise (e.g., for successful trials
        or when traceback is not yet persisted).

    Raises:
    ------
        HTTPException: If there's an error retrieving the traceback from the backend.

    """
    try:
        response = requests.get(
            f"http://localhost:8000/api/trials/traceback/{trial_id}", timeout=30.0
        )

        if response.status_code == 200:
            response_data = response.json()
            if response_data and response_data.get("traceback"):
                return response_data["traceback"]
            return None
        elif response.status_code == 404:
            # Traceback doesn't exist for successful trials or not yet persisted
            return None
        elif response.status_code == 500:
            raise HTTPException(
                status_code=502,
                detail="Failed to retrieve trial traceback from backend",
            )
        else:
            response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None
        raise HTTPException(
            status_code=502, detail="Failed to retrieve trial traceback"
        )
    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=502, detail="Failed to retrieve trial traceback"
        )


def get_metrics_from_trial_id(trial_id: str) -> Optional[Dict[str, Any]]:  # noqa: C901
    """Get metrics from a trial_id.

    Retrieves both performance and operations metrics from the trial by calling
    the respective backend endpoints. Returns None if metrics don't exist for
    the trial (e.g., if either endpoint returns 404).

    Args:
    ----
        trial_id: The unique identifier of the trial.

    Returns:
    -------
        Dictionary with the following structure if metrics exist:
        {
            "performance": [
                {
                    "timestamp": int,
                    "roi": float,
                    "net_profit": float,
                    "portfolio_value": float
                },
                ...
            ],
            "operations": [
                {
                    "timestamp": int,
                    "total_filled_orders": int,
                    "total_completed_transfers": int,
                    "total_fees_paid": float,
                    "total_risk_management_pnl_guardrail_orders": int,
                    "total_risk_management_exposure_guardrail_orders": int,
                    "total_rebalancing_transfers": int
                },
                ...
            ]
        }
        Returns None if metrics don't exist for this trial.

    Raises:
    ------
        HTTPException: If there's an error retrieving the metrics from the backend.

    """
    # Call the performance metrics endpoint
    try:
        performance_response = requests.get(
            f"http://localhost:8000/api/trials/metrics/performance/{trial_id}",
            timeout=30.0,
        )

        if performance_response.status_code == 404:
            return None
        elif performance_response.status_code == 500:
            raise HTTPException(
                status_code=502,
                detail="Failed to retrieve trial performance metrics from backend",
            )
        elif performance_response.status_code != 200:
            performance_response.raise_for_status()

        performance_data = performance_response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None
        raise HTTPException(
            status_code=502, detail="Failed to retrieve trial performance metrics"
        )
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=502, detail="Failed to retrieve trial metrics")

    # Call the operations metrics endpoint
    try:
        operations_response = requests.get(
            f"http://localhost:8000/api/trials/metrics/operations/{trial_id}",
            timeout=30.0,
        )

        if operations_response.status_code == 404:
            return None
        elif operations_response.status_code == 500:
            raise HTTPException(
                status_code=502,
                detail="Failed to retrieve trial operations metrics from backend",
            )
        elif operations_response.status_code != 200:
            operations_response.raise_for_status()

        operations_data = operations_response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None
        raise HTTPException(
            status_code=502, detail="Failed to retrieve trial operations metrics"
        )
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=502, detail="Failed to retrieve trial metrics")

    # Build and return the combined metrics dictionary
    return {
        "performance": performance_data,
        "operations": operations_data,
    }


def int_timestamp_to_datetime(timestamp: int) -> datetime:
    """Convert a Unix timestamp in milliseconds to a datetime object.

    Args:
    ----
        timestamp: Unix timestamp in milliseconds.

    Returns:
    -------
        Datetime object in UTC timezone.

    """
    return datetime.fromtimestamp(timestamp / 1000)
