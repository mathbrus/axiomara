"""Models for the agent API endpoints.

This module defines Pydantic models for agent operations including
requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, Literal


class AgentRunRequest(BaseModel):
    """Request model for agent run with explicit scenario validation.

    Attributes
    ----------
        scenario: The scenario type: 'new_strategy' for generating new strategies,
                  'existing_strategy' for modifying existing strategies
        session_id: Session ID for continuing an existing session. If not provided,
                    a new session is created.
        investment_committee_instructions: Investment committee guidance (new strategy scenario only)
        user_instructions: User instructions for strategy generation or modification
        code: Strategy code (required for existing_strategy, optional for new_strategy refinement)
        stack_trace: Python stacktrace from trial failure (existing_strategy scenario)
        metrics: Trial execution metrics (existing_strategy scenario)
        trial_id: Trial ID (required for existing_strategy scenario)
        strategy_name: Strategy name (required for existing_strategy scenario)
    """

    scenario: Literal["new_strategy", "existing_strategy"] = Field(
        ...,
        description="The scenario type: 'new_strategy' for generating new strategies, "
                   "'existing_strategy' for modifying existing strategies"
    )

    session_id: Optional[str] = Field(
        None,
        description="Session ID for continuing an existing session. If not provided, a new session is created."
    )

    investment_committee_instructions: Optional[str] = Field(
        None,
        description="Investment committee guidance (new strategy scenario only)"
    )

    user_instructions: Optional[str] = Field(
        None,
        description="User instructions for strategy generation or modification"
    )

    code: Optional[str] = Field(
        None,
        description="Strategy code (required for existing_strategy, optional for new_strategy refinement)"
    )

    stack_trace: Optional[str] = Field(
        None,
        description="Python stacktrace from trial failure (existing_strategy scenario)"
    )

    metrics: Optional[Dict[str, Any]] = Field(
        None,
        description="Trial execution metrics (existing_strategy scenario)"
    )

    trial_id: Optional[str] = Field(
        None,
        description="Trial ID (required for existing_strategy scenario)"
    )

    strategy_name: Optional[str] = Field(
        None,
        description="Strategy name (required for existing_strategy scenario)"
    )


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


class AgentAcceptRequest(BaseModel):
    """Request model for accepting agent result.

    Attributes
    ----------
        session_id: Session ID of the agent run to accept
    """

    session_id: str = Field(..., description="Session ID of the agent run to accept")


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

