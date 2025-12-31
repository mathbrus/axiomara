"""Agent API endpoints.

This module contains all endpoints related to agent operations.
"""

import logging
import os

import requests
from fastapi import APIRouter, HTTPException

from api.agent.requests_models import AgentRunRequest, AgentAcceptRequest
from api.agent.response_models import (
    AgentRunResponse,
    AgentAcceptResponse,
    AgentObservabilityResponse,
)
from api.agent.session_manager import SessionManager


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["agent"])

# Initialize components
session_manager = SessionManager()
AGENT_SERVICE_URL = os.getenv("AGENT_SERVICE_URL")


@router.post("/agent/run", response_model=AgentRunResponse)
def run_agent(request: AgentRunRequest):
    """Run a single iteration of the agent.

    State Flow:
    1. Load/create persistent AgentSession in backend
    2. Create ephemeral AgentState from session + request
    3. Call Agent Service internal API to process
    4. Extract results and update persistent session
    5. Return response to client

    Args
    ----
        request: The request containing scenario and context information.

    Returns
    -------
        AgentRunResponse: The generated code and session information.

    Raises
    ------
        HTTPException: If session is not found, agent service error occurs, or processing fails.
    """
    # Step 1: Load or create persistent session (backend is source of truth)
    if request.session_id:
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = session_manager.create_session()

    # Step 2: Create ephemeral AgentState from persistent session + request
    # This state will be sent to agent service and discarded after processing
    ephemeral_state = {
        "scenario": request.scenario,
        "session_id": session.session_id,
        "run_number": session.run_number,
        "investment_committee_instructions": (
            request.investment_committee_instructions
            or session.investment_committee_instructions
        ),
        "user_instructions": request.user_instructions or session.current_user_instructions,
        "code": request.code or session.current_code,
        "stack_trace": request.stack_trace or session.stack_trace,
        "metrics": request.metrics or session.metrics,
        "previous_codes": session.previous_codes,
        "previous_user_instructions": session.previous_user_instructions,
    }

    # Step 3: Call Agent Service internal API to process
    try:
        response = requests.post(
            f"{AGENT_SERVICE_URL}/internal/process",
            json=ephemeral_state,
            timeout=300.0  # Long timeout for LLM processing
        )
        response.raise_for_status()
        agent_result = response.json()

        # Step 4: Extract results and update persistent session
        session_manager.update_session(
            session.session_id,
            run_number=session.run_number + 1,  # Increment for next run
            current_code=agent_result["final_code"],
            previous_codes=(
                session.previous_codes + [session.current_code]
                if session.current_code else []
            ),
            current_user_instructions=request.user_instructions or session.current_user_instructions,
            previous_user_instructions=(
                session.previous_user_instructions + [request.user_instructions]
                if request.user_instructions else session.previous_user_instructions
            ),
            status=agent_result["status"],
        )

        # Store observability data
        if agent_result.get("observability"):
            observability = session.observability or {}
            observability[session.run_number] = agent_result["observability"]
            session_manager.update_session(
                session.session_id,
                observability=observability
            )

        if agent_result["status"] == "failed":
            raise HTTPException(
                status_code=400,
                detail=agent_result.get("error_message", "Agent run failed")
            )

        # Step 5: Return response to client
        return AgentRunResponse(
            session_id=session.session_id,
            run_number=session.run_number,  # Current run number (before increment)
            code=agent_result["final_code"],
            status=agent_result["status"],
            error_message=agent_result.get("error_message"),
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

    # Call existing strategy insertion endpoint (internal to backend)
    try:
        response = requests.post(
            "http://localhost:8000/api/strategies/",  # Internal call
            json={"raw_code": session.current_code},
            timeout=30.0
        )
        response.raise_for_status()

        # The backend will handle versioning and storage
        # We can extract strategy info from response if available
        result = response.json()

        return AgentAcceptResponse(
            status="accepted",
            strategy_name=result.get("strategy_name", "unknown"),
            strategy_version=result.get("strategy_version", "unknown"),
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to insert strategy: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"Failed to insert strategy: {str(e)}"
        )


@router.get("/agent/{session_id}/observability", response_model=AgentObservabilityResponse)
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

    return AgentObservabilityResponse(
        session_id=session_id,
        observability=session.observability or {}
    )

