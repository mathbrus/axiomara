"""Agent API endpoints.

This module contains all endpoints related to agent operations.
"""

import json
import logging
import os
from dataclasses import asdict
from typing import List

import requests
from fastapi import APIRouter, HTTPException
from minio.error import S3Error
from sqlalchemy.exc import OperationalError

from api.agent.requests_models import AgentAcceptRequest, AgentRunRequest
from api.agent.response_models import (
    AgentAcceptResponse,
    AgentLogsModel,
    AgentNodeMetricsModel,
    AgentRunResponse,
    AgentSessionMetadataModel,
    RunMetadataModel,
)
from api.agent.session_manager import SessionManager
from api.agent.utils import (
    get_metrics_from_trial_id,
    get_stack_trace_from_trial_id,
    get_strategy_code_from_trial_id,
)
from api.parsing_utils.agent import (
    aggregate_session_metrics_from_runs,
    parse_agent_llm_calls,
    parse_agent_node_metrics,
    parse_agent_runs,
)
from shared.minio.utils import read_agent_logs_from_object_store
from shared.postgres.models import AgentSessionsModel
from shared.postgres.operations import read_from_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import get_database_engine, get_database_metadata
from shared.types.data import AgentStatus


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["agent"])

session_manager = SessionManager()
AGENT_SERVICE_URL = os.getenv("AGENT_SERVICE_URL")

# Database connection
engine = get_database_engine()
metadata = get_database_metadata()


@router.post("/agent/run", response_model=AgentRunResponse)
def run_agent(request: AgentRunRequest):
    """Run a single iteration of the agent.

    State Flow:
    1. Load/create persistent AgentSession (session state) in backend
    2. Get trial-related information (only for existing_strategy scenario)
    3. Update session with request inputs
    4. Create run state (AgentRunState) from session + request
    5. Call Agent Service internal API to run
    6. Extract results and update session
    7. Store observability data (logged, not persisted to session)
    8. Return response to client

    Args:
    ----
        request: The request containing scenario and context information.

    Returns:
    -------
        AgentRunResponse: The generated code and session information.

    Raises:
    ------
        HTTPException:
            If session is not found, agent service error occurs, or run fails.

    """
    # Step 1: Load or create persistent session (backend is source of truth)
    if request.session_id is not None:
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = session_manager.create_session(request.scenario)

    # Determine scenario
    run_scenario = request.scenario if request.session_id is None else session.scenario

    # Step 2: Get trial-related information (only for existing_strategy scenario)
    strategy_code = None
    stack_trace = None
    metrics = None
    if run_scenario == "existing_strategy":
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

    # Set session status to RUNNING when run starts
    session_manager.update_session(
        session.session_id,
        status=AgentStatus.RUNNING.value,
    )

    # Step 4: Create run state from persistent session + request
    # This run state is temporary: created at start of run, discarded after completion
    # It contains session context (copied), run processing state, and observability data
    run_state = {
        "scenario": run_scenario,
        "session_id": session.session_id,
        "run_number": session.number_of_runs,
        "investment_committee_instructions": session.investment_committee_instructions,
        "user_instructions": request.user_instructions,
        "previous_user_instructions": session.previous_user_instructions,
        "code": session.current_code,
        "previous_codes": session.previous_codes,
        "stack_trace": session.stack_trace,
        "metrics": session.metrics,
        "llm_config": request.llm_config.model_dump(),
    }

    # Step 5: Call Agent Service internal API to run
    try:
        response = requests.post(
            f"{AGENT_SERVICE_URL}/internal/run", json=run_state, timeout=300.0
        )
        response.raise_for_status()
        agent_run_result = response.json()

        # Step 6: Extract results and update persistent session
        session_manager.update_session(
            session.session_id,
            number_of_runs=session.number_of_runs,
            previous_codes=(
                session.previous_codes + [session.current_code]
                if session.current_code
                else []
            ),
            current_code=agent_run_result["final_code"],
            previous_user_instructions=(
                session.previous_user_instructions + [request.user_instructions]
                if request.user_instructions
                else session.previous_user_instructions
            ),
            status=agent_run_result["status"],
        )

        # Step 7: Return response to client
        return AgentRunResponse(
            session_id=session.session_id,
            run_number=session.number_of_runs,
            code=agent_run_result.get("final_code"),
            status=agent_run_result["status"],
            error_message=agent_run_result.get("error_message"),
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Agent service error: {str(e)}")
        # Set session status to FAILED when agent service call fails
        try:
            session_manager.update_session(
                session.session_id,
                status=AgentStatus.FAILED.value,
            )
        except Exception as update_error:
            logger.warning(f"Failed to update session status on error: {update_error}")
        raise HTTPException(status_code=502, detail=f"Agent service error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error in agent run: {str(e)}")
        # Set session status to FAILED when unexpected error occurs
        try:
            session_manager.update_session(
                session.session_id,
                status=AgentStatus.FAILED.value,
            )
        except Exception as update_error:
            logger.warning(f"Failed to update session status on error: {update_error}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent/accept", response_model=AgentAcceptResponse)
def accept_agent_result(request: AgentAcceptRequest):
    """Accept the agent's result and save it as a strategy.

    Args:
    ----
        request: The request containing the session ID to accept.

    Returns:
    -------
        AgentAcceptResponse: The status and strategy information.

    Raises:
    ------
        HTTPException:
            If session is not found, no code to accept, or strategy insertion fails.

    """
    session = session_manager.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.current_code:
        raise HTTPException(status_code=400, detail="No code to accept")

    try:
        response = requests.post(
            "http://localhost:8000/api/strategies/",
            json={"raw_code": session.current_code},
            timeout=30.0,
        )
        response.raise_for_status()

        return AgentAcceptResponse(
            status="accepted",
        )

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to insert strategy: {str(e)}")
        raise HTTPException(
            status_code=502, detail=f"Failed to insert strategy: {str(e)}"
        )


@router.get("/agent/logs/{session_id}", response_model=AgentLogsModel)
def get_agent_logs(session_id: str):
    """Get agent logs for a given session.

    Args:
    ----
        session_id: The unique identifier of the agent session.

    Returns:
    -------
        AgentLogsModel: Logs for the specified session.

    Raises:
    ------
        HTTPException: If the logs are not found or an object store error occurs.

    """
    try:
        raw_logs = read_agent_logs_from_object_store(session_id)
        return AgentLogsModel(logs=raw_logs)
    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Agent logs not found: {session_id}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve agent logs '{session_id}'"
        raise HTTPException(status_code=500, detail=message)


@router.get("/agent/nodes/{session_id}", response_model=List[AgentNodeMetricsModel])
def get_agent_node_metrics(session_id: str):
    """Get node execution metrics for an agent session.

    Args:
    ----
        session_id: The unique identifier of the agent session.

    Returns:
    -------
        List[AgentNodeMetricsModel]: Node execution metrics over time for the session.

    """
    try:
        raw_logs = read_agent_logs_from_object_store(session_id)
        parsed_metrics = parse_agent_node_metrics(raw_logs)

        metrics = []
        for i in range(len(parsed_metrics["timestamp"])):
            metric = AgentNodeMetricsModel(
                timestamp=parsed_metrics["timestamp"][i],
                nodes_executed=parsed_metrics["nodes_executed"][i],
                total_duration_seconds=parsed_metrics["total_duration_seconds"][i],
                code_validation_attempts=parsed_metrics["code_validation_attempts"][i],
            )
            metrics.append(metric)

        return metrics
    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Agent logs not found: {session_id}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve agent logs '{session_id}'"
        raise HTTPException(status_code=500, detail=message)


@router.get("/agent/metadata/{session_id}", response_model=AgentSessionMetadataModel)
def get_agent_metadata(session_id: str):
    """Get aggregated metadata for an agent session.

    This endpoint parses session logs to extract run-level metadata,
    then aggregates across all runs to provide session-level totals.

    Session-level: Aggregates metrics across all runs in the session
    Run-level: Individual run data available in the `runs` list

    Returns
    -------
        AgentSessionMetadataModel: Session-level aggregated metadata including:
        - session_id: str
        - total_runs: int (session-level: count of runs)
        - total_input_tokens: int (session-level: sum across all runs)
        - total_output_tokens: int (session-level: sum across all runs)
        - total_tokens: int (session-level: sum across all runs)
        - total_llm_calls: int (session-level: sum across all runs)
        - total_nodes_executed: int (session-level: sum across all runs)
        - total_duration_seconds: float (session-level: sum across all runs)
        - total_code_validation_attempts: int (session-level: sum across all runs)
        - runs: List[RunMetadataModel]  # Run-level: per-run breakdown

    """
    try:
        raw_logs = read_agent_logs_from_object_store(session_id)
        runs = parse_agent_runs(raw_logs)  # Extract individual runs from session log
        llm_calls_by_run = parse_agent_llm_calls(
            raw_logs
        )  # Extract LLM calls grouped by run_number

        # Aggregate across all runs using reusable function
        aggregate_metrics = aggregate_session_metrics_from_runs(runs)

        # Convert runs to RunMetadataModel
        run_models = [
            RunMetadataModel(
                run_number=r["run_number"],
                started_at=r["started_at"],
                completed_at=r["completed_at"],
                duration_seconds=r["duration_seconds"],
                aggregate_metrics=r["aggregate_metrics"],
                llm_calls=llm_calls_by_run.get(
                    r["run_number"]
                ),  # Include LLM calls for this run
                llm_config=r["llm_config"],  # Include LLM config used for this run
            )
            for r in runs
        ]

        return AgentSessionMetadataModel(
            session_id=session_id, **aggregate_metrics, runs=run_models
        )
    except S3Error as e:
        if e.code == "NoSuchKey":
            message = f"Agent logs not found: {session_id}"
            raise HTTPException(status_code=404, detail=message)
        message = f"Failed to retrieve agent logs '{session_id}'"
        raise HTTPException(status_code=500, detail=message)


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

    Args:
    ----
        session_id: The session ID to retrieve.

    Returns:
    -------
        AgentSessionsModel: The agent session data.

    Raises:
    ------
        HTTPException: If session is not found.

    """
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Convert AgentSession to AgentSessionsModel format
    # Note: AgentSession has parsed lists/dicts,
    # but AgentSessionsModel expects JSON strings
    # We need to convert back to the database format
    session_dict = asdict(session)

    # Rename session_id to id
    session_dict["id"] = session_dict.pop("session_id")

    # Convert list/dict fields to JSON strings
    session_dict["previous_codes"] = json.dumps(session_dict["previous_codes"])
    session_dict["previous_user_instructions"] = json.dumps(
        session_dict["previous_user_instructions"]
    )
    if session_dict["metrics"] is not None:
        session_dict["metrics"] = json.dumps(session_dict["metrics"])

    return AgentSessionsModel(**session_dict)
