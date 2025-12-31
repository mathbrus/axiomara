"""Request models for the agent API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to agent operations.
"""

from pydantic import BaseModel, Field, model_validator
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

    @model_validator(mode='after')
    def validate_scenario_fields(self):
        """Validate that required fields are present based on scenario."""
        errors = []

        if self.scenario == "new_strategy":
            if self.code and self.session_id is None:
                errors.append("Code in new_strategy scenario requires session_id (for refinement)")

            if self.stack_trace or self.metrics:
                errors.append(
                    "new_strategy scenario cannot include stack_trace or metrics. "
                    "Use existing_strategy scenario for that."
                )

            if self.trial_id or self.strategy_name:
                errors.append(
                    "new_strategy scenario cannot include trial_id or strategy_name. "
                    "Use existing_strategy scenario for that."
                )

        elif self.scenario == "existing_strategy":
            if not self.code:
                errors.append("existing_strategy scenario requires code")

            if not (self.stack_trace or self.metrics):
                errors.append(
                    "existing_strategy scenario requires either stack_trace or metrics"
                )

            if self.stack_trace and self.metrics:
                errors.append(
                    "existing_strategy scenario cannot have both stack_trace and metrics"
                )

            if not self.trial_id:
                errors.append("existing_strategy scenario requires trial_id")

            if not self.strategy_name:
                errors.append("existing_strategy scenario requires strategy_name")

            if self.investment_committee_instructions:
                errors.append(
                    "existing_strategy scenario cannot include investment_committee_instructions"
                )

        if errors:
            raise ValueError("; ".join(errors))

        return self


class AgentAcceptRequest(BaseModel):
    """Request model for accepting agent result.

    Attributes
    ----------
        session_id: Session ID of the agent run to accept
    """

    session_id: str = Field(..., description="Session ID of the agent run to accept")

