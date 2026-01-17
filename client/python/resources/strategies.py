"""Strategies resource client for the DeepAlphaResearch API."""

from typing import List

import requests

from ..models.shared import StrategiesModel
from ..models.strategies import StrategyCodeModel, StrategyConfig


class StrategiesClient:
    """Client for strategies API endpoints.

    This client provides methods to interact with the strategies API,
    including listing strategies, retrieving strategy code, and
    creating new strategies.
    """

    def __init__(self, session: requests.Session, base_url: str, timeout: int):
        """Initialize the strategies client.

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

    def list(self) -> List[StrategiesModel]:
        """List all strategies.

        Returns
        -------
            A list of StrategiesModel instances representing all strategies.

        Raises
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get("/api/strategies/")
        return [StrategiesModel(**item) for item in response.json()]

    def get(self, strategy_name: str, strategy_version: str) -> StrategyCodeModel:
        """Get strategy code for a specific strategy.

        Args:
        ----
            strategy_name: The name of the strategy
            strategy_version: The version of the strategy

        Returns:
        -------
            A StrategyCodeModel instance containing the strategy code.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/strategies/{strategy_name}/{strategy_version}")
        return StrategyCodeModel(**response.json())

    def create(self, config: StrategyConfig) -> dict:
        """Create a new strategy.

        Args:
        ----
            config: The strategy configuration

        Returns:
        -------
            A dictionary containing the response from the API.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._post("/api/strategies/", json=config.model_dump())
        return response.json()
