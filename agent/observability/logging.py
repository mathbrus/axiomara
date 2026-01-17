"""Structured logging for observability.

This module provides utilities for logging observability events
as structured JSON.
"""

import json
import logging
import re
from typing import Dict, Any, Optional

from agent.enums import EventType


logger = logging.getLogger("agent.observability")


def _sanitize_user_prompt(user_prompt: Optional[str]) -> Optional[str]:
    """Replace codebase context in user prompt with placeholder for readability.
    
    The codebase context appears between:
    - "You have the following codebase context:\n\n"
    - "\n\n---\n\n## Task Context"
    
    Args
    ----
        user_prompt: The original user prompt string
        
    Returns
    -------
        Sanitized user prompt with codebase context replaced by [CODEBASE_CONTEXT]
    """
    if not user_prompt:
        return user_prompt
    
    # Pattern to match: "You have the following codebase context:\n\n" 
    # followed by any content until "\n\n---\n\n## Task Context"
    pattern = re.compile(
        r'(You have the following codebase context:\n\n).*?(\n\n---\n\n## Task Context)',
        re.DOTALL
    )
    
    # Replace the matched content (everything between the two markers) with placeholder
    sanitized = pattern.sub(r'\1[CODEBASE_CONTEXT]\2', user_prompt)
    
    return sanitized


def log_node_execution(
    node_name: str, 
    execution_data: Dict[str, Any], 
    session_id: Optional[str],
    run_number: Optional[int] = None
) -> None:
    """Log node execution as structured JSON.

    Args
    ----
        node_name: Name of the node that was executed
        execution_data: Execution tracking data (from track_node_execution)
        session_id: Optional session identifier
        run_number: Optional run number within the session
    """
    log_entry = {
        "event_type": EventType.NODE_EXECUTION,
        "session_id": session_id,
        "run_number": run_number,
        "node_name": node_name,
        **execution_data
    }
    logger.info(json.dumps(log_entry))


def log_llm_call(
    call_data: Dict[str, Any], 
    session_id: Optional[str],
    run_number: Optional[int] = None
) -> None:
    """Log LLM call as structured JSON.

    Args
    ----
        call_data: LLM call tracking data (from PolyStratLLMBase implementations)
        session_id: Optional session identifier
        run_number: Optional run number within the session
    """
    # Create a copy of call_data to avoid modifying the original
    sanitized_call_data = call_data.copy()
    
    # Sanitize user_prompt if present (replace codebase context with placeholder)
    if "user_prompt" in sanitized_call_data:
        sanitized_call_data["user_prompt"] = _sanitize_user_prompt(
            sanitized_call_data["user_prompt"]
        )
    
    log_entry = {
        "event_type": EventType.LLM_CALL,
        "session_id": session_id,
        "run_number": run_number,
        **sanitized_call_data
    }
    logger.info(json.dumps(log_entry))

def log_code_validation_error(
    error_data: Dict[str, Any],
    session_id: Optional[str],
    run_number: Optional[int] = None
) -> None:
    """Log code validation error as structured JSON.

    Args
    ----
        error_data: Code validation error tracking data (from validate_code_node)
        session_id: Optional session identifier
        run_number: Optional run number within the session
    """
    log_entry = {
        "event_type": EventType.CODE_VALIDATION_ERROR,
        "session_id": session_id,
        "run_number": run_number,
        **error_data
    }
    logger.info(json.dumps(log_entry))