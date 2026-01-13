"""Agent API endpoints.

This module contains all endpoints related to agent operations.
"""

import json
import logging
import os
from typing import List

import requests
from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError

from api.agent.requests_models import AgentRunRequest, AgentAcceptRequest
from api.agent.response_models import (
    AgentRunResponse,
    AgentAcceptResponse,
    AgentObservabilityResponse,
)
from api.agent.session_manager import SessionManager
from dataclasses import asdict
from api.agent.utils import (
    aggregate_session_metrics,
    get_strategy_code_from_trial_id,
    get_stack_trace_from_trial_id,
    get_metrics_from_trial_id,
)
from shared.postgres.models import AgentSessionsModel
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["agent"])

# Initialize components
session_manager = SessionManager()
AGENT_SERVICE_URL = os.getenv("AGENT_SERVICE_URL")

# Database connection
engine = get_database_engine()
metadata = get_database_metadata()


@router.post("/agent/run", response_model=AgentRunResponse)
def run_agent(request: AgentRunRequest):
    """Run a single iteration of the agent.

    State Flow:
    1. Load/create persistent AgentSession in backend
    2. Get trial-related information (only for existing_strategy scenario)
    3. Update session with request inputs
    4. Create ephemeral AgentState from session + request
    5. Call Agent Service internal API to run
    6. Extract results and update session
    7. Store observability data
    8. Return response to client

    Args
    ----
        request: The request containing scenario and context information.

    Returns
    -------
        AgentRunResponse: The generated code and session information.

    Raises
    ------
        HTTPException: If session is not found, agent service error occurs, or run fails.
    """
    # Step 1: Load or create persistent session (backend is source of truth)
    if request.session_id:
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = session_manager.create_session()

    # Step 2: Get trial-related information (only for existing_strategy scenario)
    strategy_code = None
    stack_trace = None
    metrics = None
    if request.scenario == "existing_strategy":
        if request.trial_id:
            strategy_code = get_strategy_code_from_trial_id(request.trial_id)
            stack_trace = get_stack_trace_from_trial_id(request.trial_id)
            metrics = get_metrics_from_trial_id(request.trial_id)

    # Step 3: Update session with request inputs
    session_manager.update_session(
        session.session_id,
        number_of_runs=session.number_of_runs + 1,
        investment_committee_instructions=(
            request.investment_committee_instructions
            if request.investment_committee_instructions
            else session.investment_committee_instructions
        ),
        current_code=strategy_code if strategy_code else session.current_code,
        trial_id=request.trial_id if request.trial_id else session.trial_id,
        stack_trace=stack_trace if stack_trace else session.stack_trace,
        metrics=metrics if metrics else session.metrics,
    )

    # Step 4: Create ephemeral AgentState from persistent session + request
    # This state will be sent to agent service and discarded after run
    ephemeral_state = {
        "scenario": request.scenario,
        "session_id": session.session_id,
        "run_number": session.number_of_runs,
        "investment_committee_instructions": session.investment_committee_instructions,
        "user_instructions": request.user_instructions,
        "previous_user_instructions": session.previous_user_instructions,
        "code": session.current_code,
        "previous_codes": session.previous_codes,
        "stack_trace": session.stack_trace,
        "metrics": session.metrics,
    }

    # Step 5: Call Agent Service internal API to run
    try:
        response = requests.post(
            f"{AGENT_SERVICE_URL}/internal/run",
            json=ephemeral_state,
            timeout=300.0  # Long timeout for LLM processing
        )
        response.raise_for_status()
        agent_run_result = response.json()

        # Step 6: Extract results and update persistent session
        session_manager.update_session(
            session.session_id,
            number_of_runs=session.number_of_runs,
            previous_codes=(
                session.previous_codes + [session.current_code]
                if session.current_code else []
            ),
            current_code=agent_run_result["final_code"],
            previous_user_instructions=(
                session.previous_user_instructions + [request.user_instructions]
                if request.user_instructions else session.previous_user_instructions
            ),
            status=agent_run_result["status"],
        )

        # Step 7: Store agent run metadata
        agent_metadata_by_run = session.agent_metadata_by_run or {}
        agent_metadata_by_run[session.number_of_runs] = agent_run_result["agent_run_metadata"]
        session_manager.update_session(
            session.session_id,
            agent_metadata_by_run=agent_metadata_by_run
        )

        # Step 8: Return response to client
        # Note: code may be None if validation failed
        return AgentRunResponse(
            session_id=session.session_id,
            run_number=session.number_of_runs,
            code=agent_run_result.get("final_code"),  # May be None if validation failed
            status=agent_run_result["status"],
            error_message=agent_run_result.get("error_message"),
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Agent service error: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"Agent service error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in agent run: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent/accept", response_model=AgentAcceptResponse)
def accept_agent_result(request: AgentAcceptRequest):
    """Accept the agent's result and save it as a strategy.

    Args
    ----
        request: The request containing the session ID to accept.

    Returns
    -------
        AgentAcceptResponse: The status and strategy information.

    Raises
    ------
        HTTPException: If session is not found, no code to accept, or strategy insertion fails.
    """
    session = session_manager.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.current_code:
        raise HTTPException(status_code=400, detail="No code to accept")

    # Call strategy insertion endpoint (internal to backend)
    try:
        response = requests.post(
            "http://localhost:8000/api/strategies/",  # Internal call
            json={"raw_code": session.current_code},
            timeout=30.0
        )
        response.raise_for_status()

        return AgentAcceptResponse(
            status="accepted",
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to insert strategy: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"Failed to insert strategy: {str(e)}"
        )


@router.get("/agent/observability/{session_id}", response_model=AgentObservabilityResponse)
def get_agent_observability(session_id: str):
    """Get observability data for an agent session.

    Args
    ----
        session_id: Session ID to retrieve observability for

    Returns
    -------
        AgentObservabilityResponse: Observability data for all runs in the session

    Raises
    ------
        HTTPException: If session is not found
    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    agent_metadata_by_run = session.agent_metadata_by_run or {}
    session_summary = aggregate_session_metrics(agent_metadata_by_run)

    return AgentObservabilityResponse(
        session_id=session_id,
        agent_metadata_by_run=agent_metadata_by_run,
        total_runs=session_summary["total_runs"],
        total_input_tokens=session_summary["total_input_tokens"],
        total_output_tokens=session_summary["total_output_tokens"],
        total_tokens=session_summary["total_tokens"],
        total_llm_calls=session_summary["total_llm_calls"],
        total_nodes_executed=session_summary["total_nodes_executed"],
        total_duration_seconds=session_summary["total_duration_seconds"],
        total_validation_attempts=session_summary["total_validation_attempts"],
    )


@router.get("/agent/sessions/", response_model=List[AgentSessionsModel])
def list_sessions():
    """List all agent sessions.

    Returns
    -------
        List[AgentSessionsModel]: A list of all agent sessions.

    Raises
    ------
        HTTPException: If an unexpected error occurs while retrieving the data.
    """
    try:
        rows = read_from_table(
            table_type=TableType.AGENT_SESSIONS,
            engine=engine,
            metadata=metadata,
        )

        sessions = []
        for row in rows:
            row_dict = dict(row._mapping)
            sessions.append(AgentSessionsModel(**row_dict))

        return sessions

    except OperationalError as e:
        logger.error(f"Database error while querying agent sessions: {str(e)}")
        raise HTTPException(status_code=500, detail="Database error occurred")


@router.get("/agent/sessions/{session_id}", response_model=AgentSessionsModel)
def get_session(session_id: str):
    """Get a specific agent session.

    Args
    ----
        session_id: The session ID to retrieve.

    Returns
    -------
        AgentSessionsModel: The agent session data.

    Raises
    ------
        HTTPException: If session is not found.
    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Convert AgentSession to AgentSessionsModel format
    # Note: AgentSession has parsed lists/dicts, but AgentSessionsModel expects JSON strings
    # We need to convert back to the database format
    session_dict = asdict(session)
    
    # Rename session_id to id
    session_dict["id"] = session_dict.pop("session_id")
    
    # Convert list/dict fields to JSON strings
    session_dict["previous_codes"] = json.dumps(session_dict["previous_codes"])
    session_dict["previous_user_instructions"] = json.dumps(session_dict["previous_user_instructions"])
    if session_dict["metrics"] is not None:
        session_dict["metrics"] = json.dumps(session_dict["metrics"])
    if session_dict["agent_metadata_by_run"] is not None:
        session_dict["agent_metadata_by_run"] = json.dumps(session_dict["agent_metadata_by_run"])

    return AgentSessionsModel(**session_dict)

