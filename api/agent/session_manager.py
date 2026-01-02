"""Session manager for agent operations.

This module manages persistent agent sessions that survive across multiple runs.
"""

from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid


@dataclass
class AgentSession:
    """Persistent session state - single source of truth.

    This is stored in the backend and persists across multiple agent runs.
    Ephemeral AgentState is created from this at the start of each run.

    Attributes
    ----------
        session_id: Unique session identifier
        run_number: Current run number for this session
        current_code: Current generated code
        previous_codes: List of previous code versions
        current_user_instructions: Current user instructions
        previous_user_instructions: List of previous user instructions
        investment_committee_instructions: Investment committee guidance
        stack_trace: Error stacktrace (for existing_strategy scenario)
        metrics: Trial metrics (for existing_strategy scenario)
        status: Session status (pending, completed, failed)
        trial_id: Trial ID (for existing_strategy scenario)
        strategy_name: Strategy name (for existing_strategy scenario)
        created_at: Session creation timestamp
        updated_at: Session last update timestamp
    """

    session_id: str
    run_number: int = 1
    current_code: Optional[str] = None
    previous_codes: List[str] = field(default_factory=list)
    current_user_instructions: Optional[str] = None
    previous_user_instructions: List[str] = field(default_factory=list)
    investment_committee_instructions: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict] = None
    status: str = "pending"
    trial_id: Optional[str] = None
    strategy_name: Optional[str] = None
    observability: Dict[int, Dict[str, Any]] = field(default_factory=dict)  # Dictionary mapping run_number to observability data
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class SessionManager:
    """Manages persistent agent sessions in the backend.

    This is the single source of truth for session state.
    """

    def __init__(self):
        self._sessions: Dict[str, AgentSession] = {}

    def create_session(self) -> AgentSession:
        """Create a new persistent agent session.

        Returns
        -------
            AgentSession: The newly created session.
        """
        session = AgentSession(session_id=str(uuid.uuid4()))
        self._sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[AgentSession]:
        """Get an existing persistent session.

        Args
        ----
            session_id: The session ID to retrieve.

        Returns
        -------
            Optional[AgentSession]: The session if found, None otherwise.
        """
        return self._sessions.get(session_id)

    def update_session(self, session_id: str, **kwargs):
        """Update persistent session fields.

        Args
        ----
            session_id: The session ID to update.
            **kwargs: Fields to update.

        Raises
        ------
            ValueError: If session is not found.
        """
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        for key, value in kwargs.items():
            if hasattr(session, key):
                setattr(session, key, value)

        session.updated_at = datetime.now(timezone.utc)

