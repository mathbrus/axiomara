"""Agent run state definitions.

This module defines the TypedDict for AgentRunState, which represents the
run state for a single agent execution.
"""

from typing import TypedDict, List, Optional, Dict, Any, Literal

from agent.enums import AgentScenario
from shared.types.data import AgentStatus


class AgentRunState(TypedDict):
    """Run state for a single agent execution.

    This state is created from the backend's persistent AgentSession at the start
    of each run and discarded after the run completes. It contains:
    - Session context (copied from AgentSession, read-only during run)
    - Run processing state (temporary, not persisted)
    - Run results (persisted back to AgentSession after run)
    - Run observability (logged to files, not persisted to session)

    Note: This is run-scoped state, not session-scoped. The session state
    (AgentSession) persists across multiple runs, while this run state is
    created fresh for each execution.
    """

    # Scenario
    scenario: Literal[
        AgentScenario.NEW_STRATEGY.value, AgentScenario.EXISTING_STRATEGY.value
    ]

    # Session information (copied from persistent session)
    session_id: str
    run_number: int

    # Context inputs
    investment_committee_instructions: Optional[str]
    user_instructions: Optional[str]
    code: Optional[str]
    stack_trace: Optional[str]
    metrics: Optional[Dict[str, Any]]
    previous_codes: List[str]
    previous_user_instructions: List[str]
    llm_config: Optional[Dict[str, Any]]

    # Processing state
    assembled_context: Optional[str]
    generated_code: Optional[str]
    code_validation_errors: List[str]
    code_validation_attempts: int

    # Output (will be persisted back to AgentSession)
    final_code: Optional[str]
    status: Literal[
        AgentStatus.RUNNING.value, AgentStatus.SUCCESS.value, AgentStatus.FAILED.value
    ]
    error_message: Optional[str]

    # Observability
    node_executions: List[Dict[str, Any]]  # Track each node execution
    llm_calls: List[Dict[str, Any]]  # Track each LLM call
    run_metrics: Dict[str, Any]  # Aggregate metrics for the run
    run_started_at: Optional[str]  # ISO timestamp
