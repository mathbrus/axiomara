"""Core client class for the DeepAlphaResearch API."""

import requests

from .config import DEFAULT_BASE_URL, DEFAULT_TIMEOUT


class Client:
    """Main client class for interacting with the DeepAlphaResearch API.

    This class provides a session-based HTTP client with resource-specific
    sub-clients for different API endpoints.

    Attributes
    ----------
        base_url: The base URL for the API
        timeout: Request timeout in seconds
        _session: Internal requests.Session instance for connection pooling

    Examples
    --------
        >>> client = Client(base_url="http://localhost:8000")
        >>> experiments = client.experiments.list()

    """

    def __init__(self, base_url: str | None = None, timeout: int | None = None):
        """Initialize the client.

        Args:
        ----
            base_url: Optional base URL for the API. Defaults to
                config.DEFAULT_BASE_URL if not provided.
            timeout: Optional request timeout in seconds. Defaults to
                config.DEFAULT_TIMEOUT if not provided.

        """
        self.base_url = base_url or DEFAULT_BASE_URL
        self.timeout = timeout or DEFAULT_TIMEOUT
        self._session = requests.Session()

        # Initialize resource clients
        from .resources.agent import AgentClient
        from .resources.experiments import ExperimentsClient
        from .resources.market_data import MarketDataClient
        from .resources.strategies import StrategiesClient
        from .resources.trials import TrialsClient

        self.agent = AgentClient(self._session, self.base_url, self.timeout)
        self.experiments = ExperimentsClient(self._session, self.base_url, self.timeout)
        self.market_data = MarketDataClient(self._session, self.base_url, self.timeout)
        self.strategies = StrategiesClient(self._session, self.base_url, self.timeout)
        self.trials = TrialsClient(self._session, self.base_url, self.timeout)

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
