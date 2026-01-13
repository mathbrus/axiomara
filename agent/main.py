"""FastAPI application entry point for the PolyStrat Agent.

This module creates and configures the FastAPI application for the internal
agent service API.
"""
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List, Literal

from fastapi import FastAPI
from pydantic import BaseModel

from agent.config_parser import AgentConfig
from agent.enums import AgentScenario, AgentStatus
from agent.graph import create_agent_graph
from agent.metrics import aggregate_run_metrics
from agent.state import AgentState
from shared.logging.setup import setup_logging

# Load configuration
config = AgentConfig()

# Setup logging using config values
setup_logging(
    config.main_logging_level,
    config.third_party_logging_level,
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Internal API - PolyStrat Agent Service")

# Initialize components
agent_graph = create_agent_graph()


class InternalAgentRunRequest(BaseModel):
    """Internal request model for agent run.

    Attributes
    ----------
        scenario: The scenario type
        session_id: Session ID
        run_number: Run number
        investment_committee_instructions: Investment committee guidance
        user_instructions: User instructions
        code: Strategy code
        stack_trace: Error stacktrace
        metrics: Trial metrics
        previous_codes: Previous code versions
        previous_user_instructions: Previous user instructions
    """

    scenario: Literal[AgentScenario.NEW_STRATEGY.value, AgentScenario.EXISTING_STRATEGY.value]
    session_id: str
    run_number: int
    investment_committee_instructions: Optional[str] = None
    user_instructions: Optional[str] = None
    code: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    previous_codes: List[str] = []
    previous_user_instructions: List[str] = []


class InternalAgentRunResponse(BaseModel):
    """Internal response model from agent run.

    Attributes
    ----------
        final_code: Generated strategy code. If validation failed, contains the
                    last generated code for debugging purposes. None only if
                    generation failed before producing any code.
        status: Status of run (pending, completed, failed)
        error_message: Error message if run failed
        agent_run_metadata: Agent run metadata for the run
    """

    final_code: Optional[str]
    status: Literal[AgentStatus.PENDING.value, AgentStatus.COMPLETED.value, AgentStatus.FAILED.value]
    error_message: Optional[str] = None
    agent_run_metadata: Optional[Dict[str, Any]] = None


@app.post("/internal/run", response_model=InternalAgentRunResponse)
def run_agent_request(request: InternalAgentRunRequest):
    """Internal endpoint for running agent requests.

    This is called by the backend API. The agent service:
    1. Creates ephemeral AgentState from request
    2. Runs through LangGraph
    3. Returns results (no session management)

    Args
    ----
        request: The run request from the backend.

    Returns
    -------
        InternalAgentRunResponse: The run result with generated code.

    Raises
    ------
        HTTPException: If run fails unexpectedly.
    """
    # Create ephemeral AgentState from request
    ephemeral_state: AgentState = {
        "scenario": request.scenario,
        "session_id": request.session_id,
        "run_number": request.run_number,
        "investment_committee_instructions": request.investment_committee_instructions,
        "user_instructions": request.user_instructions,
        "code": request.code,
        "stack_trace": request.stack_trace,
        "metrics": request.metrics,
        "previous_codes": request.previous_codes,
        "previous_user_instructions": request.previous_user_instructions,
        # Initialize ephemeral run fields
        "assembled_context": None,
        "generated_code": None,
        "validation_errors": [],
        "validation_attempts": 0,
        "final_code": None,
        "status": AgentStatus.PENDING,
        "error_message": None,
        # Initialize observability fields
        "node_executions": [],
        "llm_calls": [],
        "run_metrics": {},
        "run_started_at": datetime.now(timezone.utc).isoformat(),
    }

    # Run through LangGraph
    try:
        final_state = agent_graph.invoke(ephemeral_state)

        # Aggregate metrics
        run_metrics = aggregate_run_metrics(final_state)
        final_state["run_metrics"] = run_metrics

        # Prepare agent run metadata for persistence
        agent_run_metadata = {
            "run_number": final_state["run_number"],
            "started_at": final_state["run_started_at"],
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": run_metrics.get("total_duration_seconds"),
            "node_executions": final_state.get("node_executions", []),
            "llm_calls": final_state.get("llm_calls", []),
            "aggregate_metrics": run_metrics
        }

        return InternalAgentRunResponse(
            final_code=final_state["final_code"],
            status=final_state["status"],
            error_message=final_state.get("error_message"),
            agent_run_metadata=agent_run_metadata
        )

    except Exception as e:
        logger.exception(f"Error running agent: {e}")
        return InternalAgentRunResponse(
            final_code=None,
            status=AgentStatus.FAILED,
            error_message=str(e),
        )
