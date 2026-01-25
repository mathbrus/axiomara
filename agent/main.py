"""FastAPI application entry point for the PolyStrat Agent.

This module creates and configures the FastAPI application for the internal
agent service API.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List, Literal

from fastapi import FastAPI
from pydantic import BaseModel

from agent.config_parser import AgentConfig
from agent.enums import AgentScenario
from agent.graph import create_agent_graph
from agent.metrics import aggregate_run_metrics
from agent.state import AgentRunState
from shared.logging.config import (
    LOCAL_AGENT_LOGS_FILE_PATH,
    OBJECT_STORE_AGENT_LOGS_FILE_PATH,
)
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.logging.setup import setup_logging
from shared.logging.utils import prepare_agent_logging
from shared.minio.operations import upload_file
from shared.types.data import AgentStatus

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

    scenario: Literal[
        AgentScenario.NEW_STRATEGY.value, AgentScenario.EXISTING_STRATEGY.value
    ]
    session_id: str
    run_number: int
    investment_committee_instructions: Optional[str] = None
    user_instructions: Optional[str] = None
    code: Optional[str] = None
    stack_trace: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    previous_codes: List[str] = []
    previous_user_instructions: List[str] = []
    llm_config: Dict[str, Any]


class InternalAgentRunResponse(BaseModel):
    """Internal response model from agent run.

    Attributes
    ----------
        final_code: Generated strategy code. If validation failed, contains the
                    last generated code for debugging purposes. None only if
                    generation failed before producing any code.
        status: Status of run (running, success, failed)
        error_message: Error message if run failed
        agent_run_metadata: Agent run metadata for the run

    """

    final_code: Optional[str]
    status: Literal[
        AgentStatus.RUNNING.value, AgentStatus.SUCCESS.value, AgentStatus.FAILED.value
    ]
    error_message: Optional[str] = None
    agent_run_metadata: Optional[Dict[str, Any]] = None


@app.post("/internal/run", response_model=InternalAgentRunResponse)
def run_agent_request(request: InternalAgentRunRequest):
    """Internal endpoint for running agent requests.

    This is called by the backend API. The agent service:
    1. Creates run state (AgentRunState) from request
    2. Runs through LangGraph
    3. Returns results (no session management)

    Args:
    ----
        request: The run request from the backend.

    Returns:
    -------
        InternalAgentRunResponse: The run result with generated code.

    Raises:
    ------
        HTTPException: If run fails unexpectedly.

    """
    # Setup logging for this session
    event_logger = EventLogger(logger)
    logs_handler = prepare_agent_logging(request.session_id, logger)

    # Attach handler to observability logger (following trials pattern)
    observability_logger = logging.getLogger("agent.observability")
    observability_logger.addHandler(logs_handler)

    # Log run start
    started_at_iso = datetime.now(timezone.utc).isoformat()
    llm_config_json = json.dumps(request.llm_config)
    event_logger.log(
        LogKey.AGENT_RUN_START,
        session_id=request.session_id,
        run_number=request.run_number,
        started_at_iso=started_at_iso,
        llm_config_json=llm_config_json,
    )

    # Create run state from request
    # This state is run-scoped: created at start of run, discarded after completion
    run_state: AgentRunState = {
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
        "llm_config": request.llm_config,
        # Initialize run processing fields (temporary, not persisted)
        "assembled_context": None,
        "generated_code": None,
        "code_validation_errors": [],
        "code_validation_attempts": 0,
        # Initialize run result fields (will be persisted back to AgentSession)
        "final_code": None,
        "status": AgentStatus.RUNNING.value,
        "error_message": None,
        # Initialize observability fields (logged to files, not persisted to session)
        "node_executions": [],
        "llm_calls": [],
        "run_metrics": {},
        "run_started_at": started_at_iso,
    }

    # Run through LangGraph
    try:
        final_run_state = agent_graph.invoke(run_state)

        # Aggregate metrics
        run_metrics = aggregate_run_metrics(final_run_state)
        final_run_state["run_metrics"] = run_metrics

        # Log run complete with metrics
        completed_at_iso = datetime.now(timezone.utc).isoformat()
        event_logger.log(
            LogKey.AGENT_RUN_COMPLETE,
            session_id=final_run_state["session_id"],
            run_number=final_run_state["run_number"],
            started_at_iso=final_run_state["run_started_at"],
            completed_at_iso=completed_at_iso,
            duration_seconds=run_metrics.get("total_duration_seconds", 0),
            nodes_executed=run_metrics.get("nodes_executed", 0),
            llm_calls=run_metrics.get("total_llm_calls", 0),
            input_tokens=run_metrics.get("total_input_tokens", 0),
            output_tokens=run_metrics.get("total_output_tokens", 0),
            total_tokens=run_metrics.get("total_tokens", 0),
            code_validation_attempts=run_metrics.get("code_validation_attempts", 0),
        )

        # Persist logs to MinIO
        try:
            upload_file(
                local_path=LOCAL_AGENT_LOGS_FILE_PATH.format(
                    session_id=final_run_state["session_id"]
                ),
                destination_path=OBJECT_STORE_AGENT_LOGS_FILE_PATH.format(
                    session_id=final_run_state["session_id"]
                ),
            )
        except Exception as e:
            logger.warning(
                f"Error persisting logs for session {final_run_state['session_id']}:{e}"
            )

        agent_run_metadata = {
            "run_number": final_run_state["run_number"],
            "started_at": final_run_state["run_started_at"],
            "completed_at": completed_at_iso,
            "duration_seconds": run_metrics.get("total_duration_seconds"),
            "node_executions": final_run_state.get("node_executions", []),
            "llm_calls": final_run_state.get("llm_calls", []),
            "aggregate_metrics": run_metrics,
        }

        response = InternalAgentRunResponse(
            final_code=final_run_state["final_code"],
            status=final_run_state["status"],
            error_message=final_run_state.get("error_message"),
            agent_run_metadata=agent_run_metadata,
        )

        # Cleanup: Remove and close the log handler from all loggers
        logger.removeHandler(logs_handler)
        observability_logger.removeHandler(logs_handler)
        logs_handler.close()

        return response

    except Exception as e:
        logger.exception(f"Error running agent: {e}")

        # Cleanup: Remove and close the log handler from all loggers
        logger.removeHandler(logs_handler)
        observability_logger.removeHandler(logs_handler)
        logs_handler.close()

        return InternalAgentRunResponse(
            final_code=None,
            status=AgentStatus.FAILED.value,
            error_message=str(e),
        )
