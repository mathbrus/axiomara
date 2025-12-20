"""API client functions for metrics operations."""

from typing import List

import requests


def get_benchmark_metrics(experiment_id: str, api_base_url: str) -> List[dict]:
    """Get benchmark performance metrics for an experiment.

    Args:
        experiment_id: The experiment ID.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        List of benchmark metrics dictionaries, each containing:
        - timestamp: int (milliseconds)
        - portfolio_value: float
        - roi: float
        - net_profit: float

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/experiments/metrics/benchmark/{experiment_id}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def get_trial_performance_metrics(trial_id: str, api_base_url: str) -> List[dict]:
    """Get performance metrics for a trial.

    Args:
        trial_id: The trial ID.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        List of performance metrics dictionaries, each containing:
        - timestamp: int (milliseconds)
        - roi: float
        - net_profit: float
        - portfolio_value: float

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/trials/metrics/performance/{trial_id}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def get_trial_operations_metrics(trial_id: str, api_base_url: str) -> List[dict]:
    """Get operations metrics for a trial.

    Args:
        trial_id: The trial ID.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        List of operations metrics dictionaries, each containing:
        - timestamp: int (milliseconds)
        - total_filled_orders: int
        - total_completed_transfers: int
        - total_fees_paid: float
        - total_risk_management_pnl_guardrail_orders: int
        - total_risk_management_exposure_guardrail_orders: int
        - total_rebalancing_transfers: int

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/trials/metrics/operations/{trial_id}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()
