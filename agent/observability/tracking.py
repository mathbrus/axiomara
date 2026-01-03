"""Execution tracking for observability.

This module provides decorators and utilities for tracking node execution
timing and state changes.
"""

import time
from datetime import datetime, timezone
from functools import wraps
from typing import Callable, Dict, Any

from agent.observability.logging import log_node_execution


def track_node_execution(node_name: str):
    """Decorator to track node execution timing and state changes.

    This decorator tracks execution metrics, stores them in the state,
    and logs them using structured logging.

    Args
    ----
        node_name: Name of the node being tracked

    Returns
    -------
        Decorated function that tracks execution
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(state: Dict[str, Any]) -> Dict[str, Any]:
            started_at = datetime.now(timezone.utc).isoformat()
            start_time = time.time()

            # Capture input state keys (non-None values)
            input_keys = [k for k, v in state.items() if v is not None]

            # Make a shallow copy of the state before execution to detect changes
            state_before = state.copy()

            try:
                result = func(state)
                success = True
                error = None
            except Exception as e:
                success = False
                error = str(e)
                result = state
                raise

            completed_at = datetime.now(timezone.utc).isoformat()
            duration = time.time() - start_time

            # Capture changed state keys (new or changed values)
            changed_keys = [
                k for k, v in result.items()
                if k not in state_before or state_before[k] != v
            ]

            # Record node execution
            node_execution = {
                "node_name": node_name,
                "started_at": started_at,
                "completed_at": completed_at,
                "duration_seconds": round(duration, 3),
                "input_state_keys": input_keys,
                "changed_state_keys": changed_keys,
                "success": success,
                "error": error
            }

            # Append to state's node_executions list
            if "node_executions" not in result:
                result["node_executions"] = []
            result["node_executions"].append(node_execution)

            # Structured logging
            log_node_execution(node_name, node_execution, state.get("session_id"))

            return result
        return wrapper
    return decorator

