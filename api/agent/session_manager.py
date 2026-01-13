"""Session manager for agent operations.

This module manages persistent agent sessions that survive across multiple runs.
"""

from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import uuid

from api.agent.data_handler import AgentSessionDataHandler


@dataclass
class AgentSession:
    """Persistent session state - single source of truth.

    This is stored in the backend and persists across multiple agent runs.
    Ephemeral AgentState is created from this at the start of each run.

    Attributes
    ----------
        session_id: Unique session identifier
        number_of_runs: Total number of runs in this session
        current_code: Current generated code
        previous_codes: List of previous code versions
        previous_user_instructions: List of previous user instructions
        investment_committee_instructions: Investment committee guidance
        stack_trace: Error stacktrace (for existing_strategy scenario)
        metrics: Trial metrics (for existing_strategy scenario)
        status: Session status (pending, completed, failed)
        trial_id: Trial ID (for existing_strategy scenario)
        agent_metadata_by_run: Dictionary mapping run_number to agent run metadata
        created_at: Session creation timestamp
        updated_at: Session last update timestamp
    """

    session_id: str
    number_of_runs: int = 0
    current_code: Optional[str] = None
    previous_codes: List[str] = field(default_factory=list)
    previous_user_instructions: List[str] = field(default_factory=list)
    investment_committee_instructions: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict] = None
    status: str = "pending"
    trial_id: Optional[str] = None
    agent_metadata_by_run: Dict[int, Dict[str, Any]] = field(default_factory=dict)  # Dictionary mapping run_number to agent run metadata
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

        Args
        ----
            session_id: The session ID to retrieve.

        Returns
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

        Args
        ----
            session_id: The session ID to update.
            **kwargs: Fields to update.

        Raises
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
        # Convert updated fields to dict format (data_handler will handle JSON conversion)
        update_dict = kwargs.copy()
        data_handler.update_session(update_dict)

