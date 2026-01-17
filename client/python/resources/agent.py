"""Agent resource client for the DeepAlphaResearch API."""

import requests

from typing import List

from ..models.agent import (
    AgentRunRequest,
    AgentRunResponse,
    AgentAcceptRequest,
    AgentAcceptResponse,
    AgentLogsModel,
    AgentNodeMetricsModel,
    AgentSessionMetadataModel,
)
from ..models.shared import AgentSessionsModel


class AgentClient:
    """Client for agent API endpoints.

    This client provides methods to interact with the agent API,
    including running agents, accepting results, and retrieving
    logs, metrics, and metadata.
    """

    def __init__(self, session: requests.Session, base_url: str, timeout: int):
        """Initialize the agent client.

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

    def _post(self, path: str, json: dict | None = None, timeout: int | None = None, **kwargs) -> requests.Response:
        """Perform a POST request.

        Args:
        ----
            path: The API path (will be appended to base_url)
            json: Optional JSON data to send in the request body
            timeout: Optional timeout override (for long-running requests)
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
        request_timeout = timeout or self.timeout
        response = self._session.post(url, json=json, timeout=request_timeout, **kwargs)
        response.raise_for_status()
        return response

    def run(self, request: AgentRunRequest, timeout: int = 300) -> AgentRunResponse:
        """Run a single iteration of the agent.

        Args:
        ----
            request: The request containing scenario and context information
            timeout: Request timeout in seconds (default: 300 for LLM processing)

        Returns:
        -------
            AgentRunResponse: The generated code and session information

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._post(
            "/api/agent/run",
            json=request.model_dump(exclude_none=True),
            timeout=timeout
        )
        return AgentRunResponse(**response.json())

    def accept(self, request: AgentAcceptRequest) -> AgentAcceptResponse:
        """Accept the agent's result and save it as a strategy.

        Args:
        ----
            request: The request containing the session ID to accept

        Returns:
        -------
            AgentAcceptResponse: The status and strategy information

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._post("/api/agent/accept", json=request.model_dump())
        return AgentAcceptResponse(**response.json())

    def get_logs(self, session_id: str) -> AgentLogsModel:
        """Get agent logs for a given session.
        
        Args:
        ----
            session_id: The unique identifier of the agent session.
        
        Returns:
        -------
            AgentLogsModel: Logs for the specified session.
        
        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes
        """
        response = self._get(f"/api/agent/logs/{session_id}")
        return AgentLogsModel(**response.json())

    def get_node_metrics(self, session_id: str) -> List[AgentNodeMetricsModel]:
        """Get node execution metrics for an agent session.
        
        Args:
        ----
            session_id: The unique identifier of the agent session.
        
        Returns:
        -------
            List[AgentNodeMetricsModel]: Node execution metrics over time for the session.
        
        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes
        """
        response = self._get(f"/api/agent/nodes/{session_id}")
        return [AgentNodeMetricsModel(**item) for item in response.json()]

    def get_metadata(self, session_id: str) -> AgentSessionMetadataModel:
        """Get aggregated metadata for an agent session.
        
        This method parses session logs to extract run-level metadata,
        then aggregates across all runs to provide session-level totals.
        
        Args:
        ----
            session_id: The unique identifier of the agent session.
        
        Returns:
        -------
            AgentSessionMetadataModel: Session-level aggregated metadata including:
            - session_id: str
            - total_runs: int (session-level: count of runs)
            - total_input_tokens: int (session-level: sum across all runs)
            - total_output_tokens: int (session-level: sum across all runs)
            - total_tokens: int (session-level: sum across all runs)
            - total_llm_calls: int (session-level: sum across all runs)
            - total_nodes_executed: int (session-level: sum across all runs)
            - total_duration_seconds: float (session-level: sum across all runs)
            - total_code_validation_attempts: int (session-level: sum across all runs)
            - runs: List[RunMetadataModel]  # Run-level: per-run breakdown
        
        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes
        """
        response = self._get(f"/api/agent/metadata/{session_id}")
        return AgentSessionMetadataModel(**response.json())

    def list_sessions(self) -> List[AgentSessionsModel]:
        """List all agent sessions.

        Returns:
        -------
            A list of AgentSessionsModel instances representing all agent sessions.

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get("/api/agent/sessions/")
        return [AgentSessionsModel(**item) for item in response.json()]

    def get_session(self, session_id: str) -> AgentSessionsModel:
        """Get a specific agent session.

        Args:
        ----
            session_id: The session ID to retrieve

        Returns:
        -------
            AgentSessionsModel: The agent session data

        Raises:
        ------
            requests.exceptions.RequestException: For network errors
            requests.exceptions.HTTPError: For HTTP error status codes

        """
        response = self._get(f"/api/agent/sessions/{session_id}")
        return AgentSessionsModel(**response.json())

