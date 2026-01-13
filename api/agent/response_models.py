"""Response models for the agent API endpoints.

This module defines Pydantic models for structuring API responses related to
agent operations.
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any

from shared.postgres.models import AgentSessionsModel  # noqa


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
    """

    status: str


class AgentObservabilityResponse(BaseModel):
    """Response model for agent observability data.

    Attributes
    ----------
        session_id: Session ID
        agent_metadata_by_run: Dictionary mapping run_number to agent run metadata
        total_runs: Total number of runs in the session
        total_input_tokens: Sum of input tokens across all runs
        total_output_tokens: Sum of output tokens across all runs
        total_tokens: Sum of total tokens across all runs
        total_llm_calls: Sum of LLM calls across all runs
        total_nodes_executed: Sum of nodes executed across all runs
        total_duration_seconds: Sum of durations across all runs
        total_validation_attempts: Sum of validation attempts across all runs
    """

    session_id: str
    agent_metadata_by_run: Dict[int, Dict[str, Any]]
    total_runs: int
    total_input_tokens: int
    total_output_tokens: int
    total_tokens: int
    total_llm_calls: int
    total_nodes_executed: int
    total_duration_seconds: float
    total_validation_attempts: int
