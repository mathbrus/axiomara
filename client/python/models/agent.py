"""Models for the agent API endpoints.

This module defines Pydantic models for agent operations including
requests and responses.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional, Dict, Any, Literal, List


class LLMRunConfig(BaseModel):
    """LLM configuration for a specific agent run.

    Attributes
    ----------
        model: Model name (e.g., 'gpt-5-nano', 'mock-model')
        temperature: Temperature setting (0.0 to 2.0)
        responses: Optional list of predefined responses for mock LLM

    """

    model: str = Field(..., description="Model name (e.g., 'gpt-5-nano', 'mock-model')")
    temperature: float = Field(0.2, ge=0.0, le=2.0, description="Temperature setting")
    responses: Optional[List[str]] = Field(
        None, description="Mock LLM responses (for testing)"
    )


class AgentRunRequest(BaseModel):
    """Request model for agent run with explicit scenario validation.

    Attributes
    ----------
        scenario: The scenario type: 'new_strategy' for generating new strategies,
                  'existing_strategy' for modifying existing strategies.
                  Required for new sessions (no session_id) and forbidden for
                  existing sessions (session_id provided).
        session_id: Session ID for continuing an existing session. If not provided,
                    a new session is created.
        investment_committee_instructions: Investment committee guidance
            (new strategy scenario only)
        user_instructions: User instructions for strategy generation or modification
        code: Strategy code
            (required for existing_strategy, optional for new_strategy refinement)
        stack_trace: Python stacktrace from trial failure (existing_strategy scenario)
        metrics: Trial execution metrics (existing_strategy scenario)
        trial_id: Trial ID (required for existing_strategy scenario)
        strategy_name: Strategy name (required for existing_strategy scenario)

    """

    scenario: Optional[Literal["new_strategy", "existing_strategy"]] = Field(
        None,
        description="The scenario type: 'new_strategy' for generating new strategies, "
        "'existing_strategy' for modifying existing strategies",
    )

    session_id: Optional[str] = Field(
        None,
        description="Session ID for continuing an existing session. "
        "If not provided, a new session is created.",
    )

    investment_committee_instructions: Optional[str] = Field(
        None, description="Investment committee guidance (new strategy scenario only)"
    )

    user_instructions: Optional[str] = Field(
        None, description="User instructions for strategy generation or modification"
    )

    code: Optional[str] = Field(
        None,
        description="Strategy code (required for existing_strategy, "
        "optional for new_strategy refinement)",
    )

    stack_trace: Optional[str] = Field(
        None,
        description="Python stacktrace from trial failure (existing_strategy scenario)",
    )

    metrics: Optional[Dict[str, Any]] = Field(
        None, description="Trial execution metrics (existing_strategy scenario)"
    )

    trial_id: Optional[str] = Field(
        None, description="Trial ID (required for existing_strategy scenario)"
    )

    strategy_name: Optional[str] = Field(
        None, description="Strategy name (required for existing_strategy scenario)"
    )

    llm_config: LLMRunConfig = Field(
        ...,
        description="LLM configuration for this run "
        "(model, temperature, and optional responses).",
    )

    @model_validator(mode="after")
    def validate_scenario_fields(self):
        """Validate that scenario is present/absent based on session_id."""
        if self.session_id is None:
            if self.scenario is None:
                raise ValueError("scenario is required when session_id is not provided")
        else:
            if self.scenario is not None:
                raise ValueError(
                    "scenario must not be provided when session_id is provided"
                )

        return self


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

    def _repr_pretty_(self, p, cycle):
        """Custom IPython/Jupyter pretty printer for readable output."""
        if cycle:
            p.text("AgentRunResponse(...)")
            return

        p.text("┌─ Agent Run Response ───────────────────────────────────────┐")
        p.breakable()
        p.text(f"│ Session ID: {self.session_id}")
        p.breakable()
        p.text(f"│ Run Number: {self.run_number}")
        p.breakable()

        # Status with color indication (using text)
        status_display = self.status.upper()
        p.text(f"│ Status: {status_display}")
        p.breakable()

        # Error message if present
        if self.error_message:
            p.text("├──────────────────────────────────────────────────────────┤")
            p.breakable()
            p.text("│ Error Message:")
            p.breakable()

            for line in self.error_message.split("\n"):
                p.text(f"│   {line}")
                p.breakable()

        # Generated code if present
        if self.code:
            p.text("├──────────────────────────────────────────────────────────┤")
            p.breakable()
            p.text("│ Generated Code:")
            p.breakable()

            for line in self.code.split("\n"):
                # Indent code lines
                p.text(f"│   {line}")
                p.breakable()

        p.text("└──────────────────────────────────────────────────────────┘")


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

    """

    status: str


class AgentLogsModel(BaseModel):
    """Model for agent session logs (session-level).

    Contains the complete log file for a session, which may include multiple runs.
    """

    logs: str


class AgentNodeMetricsModel(BaseModel):
    """Model for node execution metrics over time (session-level aggregation).

    Metrics are aggregated across all runs in the session, showing cumulative progress.
    """

    timestamp: int  # Unix timestamp in milliseconds
    nodes_executed: int  # Cumulative across all runs
    total_duration_seconds: float  # Cumulative across all runs
    code_validation_attempts: int  # Cumulative across all runs


class RunMetadataModel(BaseModel):
    """Model for a single run's metadata (run-level).

    Represents one execution within a session. Each session can have multiple runs.
    """

    run_number: int  # Run number within the session (1, 2, 3, ...)
    started_at: str  # ISO timestamp
    completed_at: str  # ISO timestamp
    duration_seconds: float
    aggregate_metrics: Dict[
        str, Any
    ]  # Run-level metrics: nodes_executed, llm_calls, tokens, etc.
    llm_calls: Optional[List[Dict[str, Any]]] = (
        None  # Detailed LLM call data including prompts and generated code
    )
    llm_config: Dict[
        str, Any
    ]  # LLM configuration used for this run (model, temperature, etc.)


class AgentSessionMetadataModel(BaseModel):
    """Model for aggregated agent session metadata (with run-level breakdown).

    Provides both session-level aggregates and run-level details.
    """

    # Session-level: Aggregated totals
    session_id: str
    total_runs: int  # Number of runs in this session
    total_input_tokens: int  # Sum across all runs
    total_output_tokens: int  # Sum across all runs
    total_tokens: int  # Sum across all runs
    total_llm_calls: int  # Sum across all runs
    total_nodes_executed: int  # Sum across all runs
    total_duration_seconds: float  # Sum across all runs
    total_code_validation_attempts: int  # Sum across all runs

    # Run-level: Individual run breakdown
    runs: List[RunMetadataModel]  # Ordered by run_number
