"""Market data resource client for the DeepAlphaResearch API."""

from typing import List

import requests

from ..models.market_data import (
    CreateMarketDataObjectRequest,
    MarketDataResponseModel,
)
from ..models.shared import MasterMarketDataModel


class MarketDataClient:
    """Client for market data API endpoints.

    This client provides methods to interact with the market data API,
    including listing market data objects, retrieving market data, and
    creating new market data objects.
    """

    def __init__(self, session: requests.Session, base_url: str, timeout: int):
        """Initialize the market data client.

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

    def list(self) -> List[MasterMarketDataModel]:
        """List all market data objects.

        Returns
        -------
            A list of MasterMarketDataModel instances representing all
            market data objects.

        Raises
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get("/api/market_data/")
        return [MasterMarketDataModel(**item) for item in response.json()]

    def get(self, market_data_object_id: str) -> List[MarketDataResponseModel]:
        """Get market data for a specific market data object.

        Args:
        ----
            market_data_object_id: The ID of the market data object

        Returns:
        -------
            A list of MarketDataResponseModel instances representing the
            OHLCV data for the market data object.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/market_data/{market_data_object_id}")
        return [MarketDataResponseModel(**item) for item in response.json()]

    def create(self, request: CreateMarketDataObjectRequest) -> dict:
        """Create a new market data object.

        Args:
        ----
            request: The market data object creation request

        Returns:
        -------
            A dictionary containing the response from the API.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._post("/api/market_data/", json=request.model_dump())
        return response.json()
