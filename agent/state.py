"""Agent state definitions.

This module defines the TypedDict for AgentState, which represents the
ephemeral processing state for a single agent run.
"""

from typing import TypedDict, List, Optional, Dict, Any, Literal

from agent.enums import AgentScenario, AgentStatus


class AgentState(TypedDict):
    """Ephemeral processing state for a single agent run.

    This state is created from the backend's persistent AgentSession at the start
    of each run and discarded after the run completes. It contains:
    - Input context from the persistent session
    - Processing-specific fields (validation attempts, intermediate results)
    - Output results that will be persisted back to the session

    Observability fields track execution metrics during the run and are persisted
    to the session after completion.
    """

    # Scenario
    scenario: Literal[AgentScenario.NEW_STRATEGY.value, AgentScenario.EXISTING_STRATEGY.value]

    # Session information (copied from persistent session)
    session_id: str
    run_number: int

    # Context inputs (from persistent session or request)
    investment_committee_instructions: Optional[str]
    user_instructions: Optional[str]
    code: Optional[str]
    stack_trace: Optional[str]
    metrics: Optional[Dict[str, Any]]
    previous_codes: List[str]  # For context in refinement scenarios
    previous_user_instructions: List[str]  # For context in refinement scenarios

    # Processing state (ephemeral - only exists during this run)
    assembled_context: Optional[str]
    generated_code: Optional[str]
    validation_errors: List[str]
    validation_attempts: int

    # Output (will be persisted back to AgentSession)
    final_code: Optional[str]
    status: Literal[AgentStatus.PENDING.value, AgentStatus.COMPLETED.value, AgentStatus.FAILED.value]
    error_message: Optional[str]

    # Observability (ephemeral - collected during run)
    node_executions: List[Dict[str, Any]]  # Track each node execution
    llm_calls: List[Dict[str, Any]]  # Track each LLM call
    run_metrics: Dict[str, Any]  # Aggregate metrics for the run
    run_started_at: Optional[str]  # ISO timestamp
