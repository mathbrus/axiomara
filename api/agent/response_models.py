"""Response models for the agent API endpoints.

This module defines Pydantic models for structuring API responses related to
agent operations.
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from shared.postgres.models import AgentSessionsModel  # noqa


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
    aggregate_metrics: Dict[str, Any]  # Run-level metrics: nodes_executed, llm_calls, tokens, etc.
    llm_calls: Optional[List[Dict[str, Any]]] = None  # Detailed LLM call data including prompts and generated code
    llm_config: Dict[str, Any]  # LLM configuration used for this run (model, temperature, etc.)


class AgentSessionMetadataModel(BaseModel):
    """Model for aggregated agent session metadata (session-level with run-level breakdown).
    
    Provides both session-level aggregates (totals across all runs) and run-level details.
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
