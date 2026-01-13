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


def aggregate_session_metrics(agent_metadata_by_run: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate metrics across all runs in a session.

    This function sums up key metrics from all runs to provide a session-level
    summary. It handles missing or None values gracefully.

    Args
    ----
        agent_metadata_by_run: Dictionary mapping run_number to agent run metadata.
                                  Each run's data should contain an 'aggregate_metrics' key
                                  with per-run metrics.

    Returns
    -------
        Dictionary with aggregated session-level metrics:
        - total_runs: Number of runs in the session
        - total_input_tokens: Sum of input tokens across all runs
        - total_output_tokens: Sum of output tokens across all runs
        - total_tokens: Sum of total tokens across all runs
        - total_llm_calls: Sum of LLM calls across all runs
        - total_nodes_executed: Sum of nodes executed across all runs
        - total_duration_seconds: Sum of durations across all runs
        - total_validation_attempts: Sum of validation attempts across all runs
    """

    total_runs = len(agent_metadata_by_run)
    total_input_tokens = 0
    total_output_tokens = 0
    total_tokens = 0
    total_llm_calls = 0
    total_nodes_executed = 0
    total_duration_seconds = 0.0
    total_validation_attempts = 0

    for run_data in agent_metadata_by_run.values():
        # Extract aggregate_metrics from each run
        aggregate_metrics = run_data.get("aggregate_metrics", {})
        
        # Sum up metrics, handling None values
        total_input_tokens += aggregate_metrics.get("total_input_tokens") or 0
        total_output_tokens += aggregate_metrics.get("total_output_tokens") or 0
        total_tokens += aggregate_metrics.get("total_tokens") or 0
        total_llm_calls += aggregate_metrics.get("total_llm_calls") or 0
        total_nodes_executed += aggregate_metrics.get("nodes_executed") or 0
        
        duration = aggregate_metrics.get("total_duration_seconds")
        if duration is not None:
            total_duration_seconds += duration
        
        total_validation_attempts += aggregate_metrics.get("validation_attempts") or 0

    return {
        "total_runs": total_runs,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_tokens,
        "total_llm_calls": total_llm_calls,
        "total_nodes_executed": total_nodes_executed,
        "total_duration_seconds": round(total_duration_seconds, 3),
        "total_validation_attempts": total_validation_attempts,
    }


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
        raise HTTPException(status_code=500, detail=f"Failed to query experiment: {str(e)}")
    
    # Call the existing strategy retrieval endpoint
    try:
        response = requests.get(
            f"http://localhost:8000/api/strategies/{strategy_name}/{strategy_version}",
            timeout=30.0
        )
        response.raise_for_status()
        strategy_data = response.json()
        return strategy_data["code"]
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail="Strategy not found")
        raise HTTPException(status_code=502, detail="Failed to retrieve strategy")
    except requests.exceptions.RequestException as e:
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
            f"http://localhost:8000/api/trials/traceback/{trial_id}",
            timeout=30.0
        )
        
        if response.status_code == 200:
            response_data = response.json()
            # The endpoint returns Optional[TrialTracebackModel] which has a traceback field
            if response_data and response_data.get("traceback"):
                return response_data["traceback"]
            return None
        elif response.status_code == 404:
            # Traceback doesn't exist for successful trials or not yet persisted
            return None
        elif response.status_code == 500:
            raise HTTPException(status_code=502, detail="Failed to retrieve trial traceback from backend")
        else:
            response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None
        raise HTTPException(status_code=502, detail="Failed to retrieve trial traceback")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502, detail="Failed to retrieve trial traceback")


def get_metrics_from_trial_id(trial_id: str) -> Optional[Dict[str, Any]]:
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
            timeout=30.0
        )
        
        if performance_response.status_code == 404:
            return None
        elif performance_response.status_code == 500:
            raise HTTPException(status_code=502, detail="Failed to retrieve trial performance metrics from backend")
        elif performance_response.status_code != 200:
            performance_response.raise_for_status()
        
        performance_data = performance_response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None
        raise HTTPException(status_code=502, detail="Failed to retrieve trial performance metrics")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502, detail="Failed to retrieve trial metrics")
    
    # Call the operations metrics endpoint
    try:
        operations_response = requests.get(
            f"http://localhost:8000/api/trials/metrics/operations/{trial_id}",
            timeout=30.0
        )
        
        if operations_response.status_code == 404:
            return None
        elif operations_response.status_code == 500:
            raise HTTPException(status_code=502, detail="Failed to retrieve trial operations metrics from backend")
        elif operations_response.status_code != 200:
            operations_response.raise_for_status()
        
        operations_data = operations_response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None
        raise HTTPException(status_code=502, detail="Failed to retrieve trial operations metrics")
    except requests.exceptions.RequestException as e:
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