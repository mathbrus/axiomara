"""API client functions for experiment operations."""

import logging
import time
from typing import List

import requests

logger = logging.getLogger(__name__)


def get_experiments_list(api_base_url: str) -> List[dict]:
    """Get the list of all experiments.

    Args:
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        List of experiment dictionaries.

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/experiments/"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def create_experiment(config: dict, api_base_url: str) -> dict:
    """Create a new experiment via the API.

    Args:
        config: Experiment configuration dictionary.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        Response dictionary containing the status.

    Raises:
        requests.RequestException: If the API request fails.

    """
    url = f"{api_base_url}/api/experiments/"
    response = requests.post(url, json=config)
    if not response.ok:
        # Log detailed error information for debugging
        try:
            error_detail = response.json()
            error_msg = (
                f"API request failed with status {response.status_code}: {error_detail}"
            )
            logger.error(error_msg)
            print(f"\n{'='*80}\nERROR: {error_msg}\n{'='*80}\n")
        except Exception:
            error_msg = f"API request failed with status {response.status_code}: {response.text}"
            logger.error(error_msg)
            print(f"\n{'='*80}\nERROR: {error_msg}\n{'='*80}\n")
    response.raise_for_status()
    return response.json()


def get_experiment_status(experiment_id: str, api_base_url: str) -> str:
    """Get the status of an experiment.

    Args:
        experiment_id: The experiment ID to check.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').

    Returns:
        Experiment status string ('success', 'failed', 'running', etc.).

    Raises:
        requests.RequestException: If the API request fails.
        ValueError: If the experiment is not found.

    """
    experiments = get_experiments_list(api_base_url)

    for experiment in experiments:
        if experiment.get("id") == experiment_id:
            return experiment.get("status", "").lower()

    raise ValueError(f"Experiment {experiment_id} not found")


def get_latest_experiment_id(
    api_base_url: str, max_retries: int = 5, retry_delay: float = 3.0
) -> str:
    """Get the ID of the most recently created experiment.

    Finds the experiment with the most recent created_at timestamp.
    Includes retry logic with a small delay to ensure the experiment appears
    in the list after submission (since experiment_id is generated in the trading engine).

    Args:
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').
        max_retries: Maximum number of retry attempts (default: 5).
        retry_delay: Delay in seconds between retries (default: 3.0).

    Returns:
        The experiment ID string.

    Raises:
        requests.RequestException: If the API request fails after retries.
        ValueError: If no experiments are found after retries.

    """
    logger.debug(
        f"get_latest_experiment_id called with retry_delay={retry_delay} seconds"
    )
    for attempt in range(max_retries):
        try:
            experiments = get_experiments_list(api_base_url)

            if not experiments:
                if attempt < max_retries - 1:
                    logger.debug(
                        f"No experiments found (attempt {attempt + 1}/{max_retries}). "
                        f"Retrying in {retry_delay} seconds..."
                    )
                    time.sleep(retry_delay)
                    continue
                else:
                    raise ValueError("No experiments found after retries")

            # Sort by created_at descending, get first
            # created_at is a datetime string in ISO format
            latest = sorted(
                experiments, key=lambda x: x.get("created_at", ""), reverse=True
            )[0]

            return latest["id"]

        except (requests.RequestException, ValueError) as e:
            if attempt < max_retries - 1:
                logger.warning(
                    f"Failed to get latest experiment ID (attempt {attempt + 1}/{max_retries}): {e}. "
                    f"Retrying in {retry_delay} seconds..."
                )
                time.sleep(retry_delay)
                continue
            else:
                logger.error(
                    f"Failed to get latest experiment ID after {max_retries} attempts: {e}"
                )
                raise

    # Should never reach here, but just in case
    raise ValueError("Failed to get latest experiment ID")


def wait_for_experiment_completion(
    experiment_id: str,
    api_base_url: str,
    timeout: int = 300,
) -> bool:
    """Wait for an experiment to complete by polling the API.

    Polls the experiments list endpoint to check the experiment status.
    Returns True if the experiment completes successfully, False if it fails
    or times out.

    Args:
        experiment_id: The experiment ID to wait for.
        api_base_url: Base URL for the API (e.g., 'http://localhost:8000').
        timeout: Maximum time to wait in seconds (default: 300).

    Returns:
        True if experiment completed successfully, False otherwise.

    """
    start_time = time.time()
    poll_interval = 2  # Poll every 2 seconds

    while time.time() - start_time < timeout:
        try:
            experiments = get_experiments_list(api_base_url)

            # Find the experiment by ID
            experiment = None
            for exp in experiments:
                if exp.get("id") == experiment_id:
                    experiment = exp
                    break

            if experiment is None:
                # Experiment not found yet, continue polling
                logger.debug(
                    f"Experiment {experiment_id} not found yet, continuing to poll..."
                )
                time.sleep(poll_interval)
                continue

            status = experiment.get("status", "").lower()

            if status == "success":
                logger.info(f"Experiment {experiment_id} completed successfully")
                return True
            elif status == "failed":
                logger.warning(f"Experiment {experiment_id} failed")
                return False
            elif status == "running":
                # Still running, continue polling
                logger.debug(
                    f"Experiment {experiment_id} still running, continuing to poll..."
                )
                time.sleep(poll_interval)
                continue
            else:
                # Unknown status, continue polling
                logger.debug(f"Experiment {experiment_id} has unknown status: {status}")
                time.sleep(poll_interval)
                continue

        except requests.RequestException as e:
            logger.warning(f"Error polling experiment status: {e}, retrying...")
            time.sleep(poll_interval)
            continue

    # Timeout reached
    logger.error(f"Timeout waiting for experiment {experiment_id} to complete")
    return False
