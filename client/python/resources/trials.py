"""Trials resource client for the DeepAlphaResearch API."""

from typing import List, Optional

import requests

from ..models.shared import TrialsModel
from ..models.trials import (
    TrialLogsModel,
    TrialOperationsModel,
    TrialPerformanceModel,
    TrialTracebackModel,
)


class TrialsClient:
    """Client for trials API endpoints.

    This client provides methods to interact with the trials API,
    including listing trials, retrieving performance metrics, operations
    metrics, logs, and tracebacks.
    """

    def __init__(self, session: requests.Session, base_url: str, timeout: int):
        """Initialize the trials client.

        Args:
        ----
            session: The requests.Session instance to use for HTTP requests
            base_url: The base URL for the API
            timeout: Request timeout in seconds

        """
        self._session = session
        self.base_url = base_url
        self.timeout = timeout

    def _get(self, path: str, **kwargs) -> requests.Response:
        """Perform a GET request.

        Args:
        ----
            path: The API path (will be appended to base_url)
            **kwargs: Additional arguments to pass to requests.get()

        Returns:
        -------
            The response object from requests

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        url = self.base_url + path
        kwargs.setdefault("timeout", self.timeout)
        response = self._session.get(url, **kwargs)
        response.raise_for_status()
        return response

    def _post(self, path: str, json: dict | None = None, **kwargs) -> requests.Response:
        """Perform a POST request.

        Args:
        ----
            path: The API path (will be appended to base_url)
            json: Optional JSON data to send in the request body
            **kwargs: Additional arguments to pass to requests.post()

        Returns:
        -------
            The response object from requests

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        url = self.base_url + path
        kwargs.setdefault("timeout", self.timeout)
        response = self._session.post(url, json=json, **kwargs)
        response.raise_for_status()
        return response

    def list(self, experiment_id: str) -> List[TrialsModel]:
        """List all trials for an experiment.

        Args:
        ----
            experiment_id: The ID of the experiment

        Returns:
        -------
            A list of TrialsModel instances representing all trials for
            the experiment.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/trials/{experiment_id}")
        return [TrialsModel(**item) for item in response.json()]

    def get_performance_metrics(self, trial_id: str) -> List[TrialPerformanceModel]:
        """Get performance metrics for a trial.

        Args:
        ----
            trial_id: The ID of the trial

        Returns:
        -------
            A list of TrialPerformanceModel instances representing the
            performance metrics over time.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/trials/metrics/performance/{trial_id}")
        return [TrialPerformanceModel(**item) for item in response.json()]

    def get_operations_metrics(self, trial_id: str) -> List[TrialOperationsModel]:
        """Get operations metrics for a trial.

        Args:
        ----
            trial_id: The ID of the trial

        Returns:
        -------
            A list of TrialOperationsModel instances representing the
            operations metrics over time.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/trials/metrics/operations/{trial_id}")
        return [TrialOperationsModel(**item) for item in response.json()]

    def get_logs(self, trial_id: str) -> TrialLogsModel:
        """Get logs for a trial.

        Args:
        ----
            trial_id: The ID of the trial

        Returns:
        -------
            A TrialLogsModel instance containing the trial logs.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/trials/logs/{trial_id}")
        return TrialLogsModel(**response.json())

    def get_traceback(self, trial_id: str) -> Optional[TrialTracebackModel]:
        """Get traceback for a trial.

        This endpoint can return None if the trial doesn't have a
        traceback (404 status code).

        Args:
        ----
            trial_id: The ID of the trial

        Returns:
        -------
            A TrialTracebackModel instance if the trial has a traceback,
            or None if the trial doesn't have a traceback (404).

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes
                other than 404

        """
        try:
            response = self._get(f"/api/trials/traceback/{trial_id}")
            return TrialTracebackModel(**response.json())
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 404:
                return None
            raise
