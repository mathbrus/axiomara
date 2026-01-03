"""Structured logging for observability.

This module provides utilities for logging observability events
as structured JSON.
"""

import json
import logging
from typing import Dict, Any, Optional

from agent.enums import EventType


logger = logging.getLogger("agent.observability")


def log_node_execution(
    node_name: str, 
    execution_data: Dict[str, Any], 
    session_id: Optional[str]
) -> None:
    """Log node execution as structured JSON.

    Args
    ----
        node_name: Name of the node that was executed
        execution_data: Execution tracking data (from track_node_execution)
        session_id: Optional session identifier
    """
    log_entry = {
        "event_type": EventType.NODE_EXECUTION,
        "session_id": session_id,
        "node_name": node_name,
        **execution_data
    }
    logger.info(json.dumps(log_entry))


def log_llm_call(
    call_data: Dict[str, Any], 
    session_id: Optional[str]
) -> None:
    """Log LLM call as structured JSON.

    Args
    ----
        call_data: LLM call tracking data (from PolyStratLLMBase implementations)
        session_id: Optional session identifier
    """
    log_entry = {
        "event_type": EventType.LLM_CALL,
        "session_id": session_id,
        **call_data
    }
    logger.info(json.dumps(log_entry))

def log_validation_error(
    error_data: Dict[str, Any],
    session_id: Optional[str]
) -> None:
    """Log validation error as structured JSON.

    Args
    ----
        error_data: Validation error tracking data (from validate_code_node)
        session_id: Optional session identifier
    """
    log_entry = {
        "event_type": EventType.VALIDATION_ERROR,
        "session_id": session_id,
        **error_data
    }
    logger.info(json.dumps(log_entry))