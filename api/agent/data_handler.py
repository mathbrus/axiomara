import json
import logging
import time
from typing import Optional

from api.agent.utils import int_timestamp_to_datetime
from shared.postgres.operations import (
    insert_into_table,
    update_table,
    read_from_table,
)
from shared.postgres.table_types import TableType
from shared.postgres.utils import (
    get_database_engine,
    get_database_metadata,
)

logger = logging.getLogger(__name__)


class AgentSessionDataHandler:
    """Handles all interactions with agent session data storage and retrieval.

    This class provides methods for storing and retrieving agent session-related
    data, including session metadata and state. It manages database interactions
    for session tracking and persistence, providing a unified interface for
    session data operations.

    Attributes
    ----------
        engine: Database engine for data persistence.
        metadata: Database metadata for data persistence.
        session_id: Unique identifier for the session.

    """

    def __init__(self, session_id: str):
        """Initialize the agent session data handler.

        Args:
        ----
            session_id: Unique identifier for the session.

        """
        self.engine = get_database_engine()
        self.metadata = get_database_metadata()
        self.session_id = session_id

    def insert_session(self, session_data: dict) -> None:
        """Insert a new session record into the database.

        Args:
        ----
            session_data: Dictionary containing session data. Should include:
                - id: Session ID
                - status: Session status
                - number_of_runs: Total number of runs
                - current_code: Current generated code (optional)
                - previous_codes: List of previous code versions (will be converted to JSON)
                - previous_user_instructions: List of previous user instructions (will be converted to JSON)
                - investment_committee_instructions: Investment committee guidance (optional)
                - stack_trace: Error stacktrace (optional)
                - metrics: Trial metrics dict (optional, will be converted to JSON)
                - trial_id: Trial ID (optional)
                - agent_metadata_by_run: Agent metadata dict (optional, will be converted to JSON)
                - created_at: Creation timestamp (will be set if not provided)
                - updated_at: Update timestamp (will be set if not provided)

        """
        # Prepare data for insertion
        insert_data = session_data.copy()

        # Convert list/dict fields to JSON strings
        if "previous_codes" in insert_data:
            insert_data["previous_codes"] = json.dumps(insert_data["previous_codes"])

        if "previous_user_instructions" in insert_data:
            insert_data["previous_user_instructions"] = json.dumps(
                insert_data["previous_user_instructions"]
            )

        if "metrics" in insert_data and insert_data["metrics"] is not None:
            insert_data["metrics"] = json.dumps(insert_data["metrics"])

        if "agent_metadata_by_run" in insert_data and insert_data["agent_metadata_by_run"] is not None:
            insert_data["agent_metadata_by_run"] = json.dumps(
                insert_data["agent_metadata_by_run"]
            )

        # Set timestamps if not provided
        if "created_at" not in insert_data:
            insert_data["created_at"] = int_timestamp_to_datetime(
                int(time.time() * 1000)
            )
        if "updated_at" not in insert_data:
            insert_data["updated_at"] = int_timestamp_to_datetime(
                int(time.time() * 1000)
            )

        insert_into_table(
            table_type=TableType.AGENT_SESSIONS,
            values=insert_data,
            engine=self.engine,
            metadata=self.metadata,
        )

    def update_session(self, updates: dict) -> None:
        """Update session fields in the database.

        Args:
        ----
            updates: Dictionary of fields to update. List and dict fields will be
                converted to JSON strings. The updated_at timestamp will be
                automatically updated.

        """
        # Prepare update data
        update_data = updates.copy()

        # Convert list/dict fields to JSON strings
        if "previous_codes" in update_data:
            update_data["previous_codes"] = json.dumps(update_data["previous_codes"])

        if "previous_user_instructions" in update_data:
            update_data["previous_user_instructions"] = json.dumps(
                update_data["previous_user_instructions"]
            )

        if "metrics" in update_data and update_data["metrics"] is not None:
            update_data["metrics"] = json.dumps(update_data["metrics"])

        if "agent_metadata_by_run" in update_data and update_data["agent_metadata_by_run"] is not None:
            update_data["agent_metadata_by_run"] = json.dumps(
                update_data["agent_metadata_by_run"]
            )

        # Always update the updated_at timestamp
        update_data["updated_at"] = int_timestamp_to_datetime(
            int(time.time() * 1000)
        )

        update_table(
            table_type=TableType.AGENT_SESSIONS,
            filters={"id": self.session_id},
            values=update_data,
            engine=self.engine,
            metadata=self.metadata,
        )

    def get_session(self) -> Optional[dict]:
        """Retrieve session by session_id from the database.

        Returns
        -------
            Dictionary with all session fields, with JSON strings parsed back
            to lists/dicts. Returns None if session is not found.

        """
        rows = read_from_table(
            table_type=TableType.AGENT_SESSIONS,
            engine=self.engine,
            metadata=self.metadata,
            filters={"id": self.session_id},
        )

        if not rows:
            return None

        # Convert row to dict
        session_dict = dict(rows[0]._mapping)

        # Parse JSON strings back to lists/dicts
        if session_dict.get("previous_codes"):
            session_dict["previous_codes"] = json.loads(session_dict["previous_codes"])

        if session_dict.get("previous_user_instructions"):
            session_dict["previous_user_instructions"] = json.loads(
                session_dict["previous_user_instructions"]
            )

        if session_dict.get("metrics"):
            session_dict["metrics"] = json.loads(session_dict["metrics"])

        if session_dict.get("agent_metadata_by_run"):
            session_dict["agent_metadata_by_run"] = json.loads(
                session_dict["agent_metadata_by_run"]
            )

        return session_dict
