"""Request models for the agent API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to agent operations.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional, Literal, List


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
                  'existing_strategy' for modifying existing strategies
        session_id: Session ID for continuing an existing session. If not provided,
                    a new session is created.
        investment_committee_instructions: Investment committee guidance
        user_instructions: User instructions for strategy generation or modification
        trial_id: Trial ID (required for existing_strategy scenario)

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

    trial_id: Optional[str] = Field(
        None, description="Trial ID (required for existing_strategy scenario)"
    )

    llm_config: LLMRunConfig = Field(
        ...,
        description="LLM configuration for this run "
        "(model, temperature, and optional responses).",
    )

    @model_validator(mode="after")
    def validate_scenario_fields(self):
        """Validate that required fields are present based on scenario."""
        errors = []

        # Validate scenario based on session_id presence
        if self.session_id is None:
            # New session: scenario is required
            if self.scenario is None:
                raise ValueError("scenario is required when session_id is not provided")
        else:
            # Existing session: scenario must not be provided
            if self.scenario is not None:
                raise ValueError(
                    "scenario must not be provided when session_id is provided"
                )

        if self.scenario == "new_strategy":

            if self.trial_id:
                errors.append(
                    "New_strategy scenario cannot include trial_id. "
                    "Use existing_strategy scenario for that."
                )

        elif self.scenario == "existing_strategy":

            if not (self.trial_id or self.session_id):
                errors.append(
                    "Existing_strategy scenario requires either "
                    "trial_id or session_id"
                )

            if self.investment_committee_instructions:
                errors.append(
                    "Existing_strategy scenario cannot include "
                    "investment_committee_instructions"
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
