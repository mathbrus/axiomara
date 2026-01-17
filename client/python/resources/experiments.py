"""Experiments resource client for the DeepAlphaResearch API."""

from typing import List

import requests

from ..models.experiments import (
    BenchmarkPerformanceResponseModel,
    ExperimentConfig,
)
from ..models.shared import ExperimentsModel


class ExperimentsClient:
    """Client for experiments API endpoints.

    This client provides methods to interact with the experiments API,
    including listing experiments, creating new experiments, and
    retrieving benchmark metrics.
    """

    def __init__(self, session: requests.Session, base_url: str, timeout: int):
        """Initialize the experiments client.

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

    def list(self) -> List[ExperimentsModel]:
        """List all experiments.

        Returns
        -------
            A list of ExperimentsModel instances representing all experiments.

        Raises
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get("/api/experiments/")
        return [ExperimentsModel(**item) for item in response.json()]

    def create(self, config: ExperimentConfig) -> dict:
        """Create a new experiment.

        Args:
        ----
            config: The experiment configuration

        Returns:
        -------
            A dictionary containing the response from the API (typically
            {"status": "experiment_creation_submitted"})

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._post("/api/experiments/", json=config.model_dump())
        return response.json()

    def get_benchmark_metrics(
        self, experiment_id: str
    ) -> List[BenchmarkPerformanceResponseModel]:
        """Get benchmark performance metrics for an experiment.

        Args:
        ----
            experiment_id: The ID of the experiment

        Returns:
        -------
            A list of BenchmarkPerformanceResponseModel instances representing
            the benchmark performance metrics over time.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/experiments/metrics/benchmark/{experiment_id}")
        return [BenchmarkPerformanceResponseModel(**item) for item in response.json()]
