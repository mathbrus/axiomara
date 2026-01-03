"""Response models for the agent API endpoints.

This module defines Pydantic models for structuring API responses related to
agent operations.
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any


class AgentRunResponse(BaseModel):
    """Response model for agent run.

    Attributes
    ----------
        session_id: Session ID for the agent run
        run_number: Run number for this session
        code: Generated strategy code. If validation failed, contains the last
              generated code for debugging purposes. None only if generation failed
              before producing any code.
        status: Status of the run (pending, completed, failed)
        error_message: Error message if the run failed
    """

    session_id: str
    run_number: int
    code: Optional[str] = None
    status: str
    error_message: Optional[str] = None


class AgentAcceptResponse(BaseModel):
    """Response model for accepting agent result.

    Attributes
    ----------
        status: Status of the acceptance
        strategy_name: Name of the inserted strategy
        strategy_version: Version of the inserted strategy
    """

    status: str
    strategy_name: str
    strategy_version: str


class AgentObservabilityResponse(BaseModel):
    """Response model for agent observability data.

    Attributes
    ----------
        session_id: Session ID
        observability: Dictionary mapping run_number to observability data
    """

    session_id: str
    observability: Dict[int, Dict[str, Any]]

