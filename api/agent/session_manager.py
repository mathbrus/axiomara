"""Session manager for agent operations.

This module manages persistent agent sessions that survive across multiple runs.
"""

from typing import Dict, Optional, List, Literal
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import uuid

from api.agent.data_handler import AgentSessionDataHandler
from shared.types.data import AgentStatus


@dataclass
class AgentSession:
    """Agent session state - persistent across multiple runs.

    This is the persistent session state stored in the backend database.
    It survives across multiple agent runs. At the start of each run,
    a temporary AgentRunState is created from this session state.

    Attributes
    ----------
        session_id: Unique session identifier
        scenario: Session scenario (new_strategy or existing_strategy)
        number_of_runs: Total number of runs in this session
        current_code: Current generated code
        previous_codes: List of previous code versions
        previous_user_instructions: List of previous user instructions
        investment_committee_instructions: Investment committee guidance
        stack_trace: Error stacktrace (for existing_strategy scenario)
        metrics: Trial metrics (for existing_strategy scenario)
        status: Session status (running, success, failed)
        trial_id: Trial ID (for existing_strategy scenario)
        created_at: Session creation timestamp
        updated_at: Session last update timestamp

    """

    session_id: str
    scenario: Literal["new_strategy", "existing_strategy"]
    number_of_runs: int = 0
    current_code: Optional[str] = None
    previous_codes: List[str] = field(default_factory=list)
    previous_user_instructions: List[str] = field(default_factory=list)
    investment_committee_instructions: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict] = None
    status: str = AgentStatus.RUNNING.value
    trial_id: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class SessionManager:
    """Manages persistent agent session state in the backend.

    This is the single source of truth for agent session state.
    Session state persists across multiple runs, while run state
    (AgentRunState) is temporary and created fresh for each execution.
    """

    def __init__(self):
        """Initialize the session manager."""
        self._sessions: Dict[str, AgentSession] = {}

    def create_session(
        self, scenario: Literal["new_strategy", "existing_strategy"]
    ) -> AgentSession:
        """Create a new persistent agent session.

        Args:
        ----
            scenario: Session scenario to persist for this session.

        Returns:
        -------
            AgentSession: The newly created session.

        """
        session = AgentSession(session_id=str(uuid.uuid4()), scenario=scenario)

        # Persist to database
        data_handler = AgentSessionDataHandler(session.session_id)
        session_dict = asdict(session)
        # Rename session_id to id for database
        session_dict["id"] = session_dict.pop("session_id")
        data_handler.insert_session(session_dict)

        # Store in memory cache
        self._sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[AgentSession]:
        """Get an existing persistent session.

        Args:
        ----
            session_id: The session ID to retrieve.

        Returns:
        -------
            Optional[AgentSession]: The session if found, None otherwise.

        """
        # First check in-memory cache
        if session_id in self._sessions:
            return self._sessions[session_id]

        # If not in memory, try to load from database
        data_handler = AgentSessionDataHandler(session_id)
        session_dict = data_handler.get_session()

        if session_dict is None:
            return None

        # Reconstruct AgentSession from dict
        # Rename id back to session_id
        session_dict["session_id"] = session_dict.pop("id")
        session = AgentSession(**session_dict)

        # Store in memory cache
        self._sessions[session_id] = session
        return session

    def update_session(self, session_id: str, **kwargs):
        """Update persistent session fields.

        Args:
        ----
            session_id: The session ID to update.
            **kwargs: Fields to update.

        Raises:
        ------
            ValueError: If session is not found.

        """
        # Update in-memory session
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        for key, value in kwargs.items():
            if hasattr(session, key):
                setattr(session, key, value)

        session.updated_at = datetime.now(timezone.utc)

        # Update database
        data_handler = AgentSessionDataHandler(session_id)
        # Convert updated fields to dict format
        update_dict = kwargs.copy()
        data_handler.update_session(update_dict)
