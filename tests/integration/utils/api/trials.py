"""API client functions for trial operations."""

from typing import List

import requests


def get_trial_ids(experiment_id: str, api_base_url: str) -> List[str]:
    """Get list of trial IDs for an experiment.

    Args:
        experiment_id: The experiment ID.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        List of trial ID strings.

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/trials/{experiment_id}"
    response = requests.get(url)
    response.raise_for_status()
    trials = response.json()
    return [trial.get("id") for trial in trials if trial.get("id")]


def get_trial_logs(trial_id: str, api_base_url: str) -> str:
    """Get logs for a specific trial.

    Args:
        trial_id: The trial ID.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        Trial logs as a string.

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/trials/logs/{trial_id}"
    response = requests.get(url)
    response.raise_for_status()
    result = response.json()
    return result.get("logs", "")
