"""Observability tracking utilities for agent execution."""

import json
import logging
import time
from datetime import datetime, timezone
from functools import wraps
from typing import Callable, Dict, Any

from dateutil.parser import parse
from langchain_openai import ChatOpenAI

from agent.enums import EventType

# Configure structured logger
structured_logger = logging.getLogger("agent.observability")
structured_logger.setLevel(logging.INFO)


def track_node_execution(node_name: str):
    """Decorator to track node execution timing and state changes.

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

            # Capture output state keys (new or changed values)
            output_keys = [
                k for k, v in result.items()
                if k not in state or state[k] != v
            ]

            # Record node execution
            node_execution = {
                "node_name": node_name,
                "started_at": started_at,
                "completed_at": completed_at,
                "duration_seconds": round(duration, 3),
                "input_state_keys": input_keys,
                "output_state_keys": output_keys,
                "success": success,
                "error": error
            }

            # Append to state's node_executions list
            if "node_executions" not in result:
                result["node_executions"] = []
            result["node_executions"].append(node_execution)

            # Structured logging
            log_node_execution(node_name, node_execution, state.get("session_id", "unknown"))

            return result
        return wrapper
    return decorator


class ObservableChatOpenAI(ChatOpenAI):
    """Wrapper around ChatOpenAI that tracks token usage and latency."""

    def invoke(self, *args, **kwargs):
        """Invoke LLM and track observability metrics."""
        started_at = datetime.now(timezone.utc).isoformat()
        start_time = time.time()

        # Call parent invoke
        response = super().invoke(*args, **kwargs)

        completed_at = datetime.now(timezone.utc).isoformat()
        latency = time.time() - start_time

        # Extract token usage from response metadata
        # LangChain OpenAI responses include usage_metadata
        usage_metadata = getattr(response, 'response_metadata', {}).get('token_usage', {})

        input_tokens = usage_metadata.get('prompt_tokens', 0)
        output_tokens = usage_metadata.get('completion_tokens', 0)
        total_tokens = usage_metadata.get('total_tokens', 0)

        # Store observability data in response for later extraction
        response._observability_data = {
            "model": self.model_name,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency_seconds": round(latency, 3),
            "timestamp": started_at,
            "prompt_length": len(str(args[0])) if args else 0,
            "response_length": len(response.content) if hasattr(response, 'content') else 0
        }

        return response


def aggregate_run_metrics(state: Dict[str, Any]) -> Dict[str, Any]:
    """Aggregate observability metrics for a run.

    Args
    ----
        state: AgentState with node_executions and llm_calls

    Returns
    -------
        Dictionary with aggregate metrics
    """
    node_executions = state.get("node_executions", [])
    llm_calls = state.get("llm_calls", [])

    total_llm_calls = len(llm_calls)
    total_input_tokens = sum(call.get("input_tokens", 0) for call in llm_calls)
    total_output_tokens = sum(call.get("output_tokens", 0) for call in llm_calls)
    total_tokens = sum(call.get("total_tokens", 0) for call in llm_calls)
    total_llm_latency = sum(call.get("latency_seconds", 0) for call in llm_calls)

    validation_attempts = state.get("validation_attempts", 0)
    nodes_executed = len(node_executions)

    run_started = state.get("run_started_at")
    run_completed = datetime.now(timezone.utc).isoformat()
    total_duration = None
    if run_started:
        # Calculate total duration from timestamps
        start_dt = parse(run_started)
        end_dt = parse(run_completed)
        total_duration = (end_dt - start_dt).total_seconds()

    return {
        "total_llm_calls": total_llm_calls,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_tokens,
        "total_llm_latency_seconds": round(total_llm_latency, 3),
        "validation_attempts": validation_attempts,
        "nodes_executed": nodes_executed,
        "total_duration_seconds": round(total_duration, 3) if total_duration else None
    }


def log_node_execution(node_name: str, execution_data: Dict[str, Any], session_id: str):
    """Log node execution as structured JSON."""
    log_entry = {
        "event_type": EventType.NODE_EXECUTION,
        "session_id": session_id,
        "node_name": node_name,
        **execution_data
    }
    structured_logger.info(json.dumps(log_entry))


def log_llm_call(call_data: Dict[str, Any], session_id: str):
    """Log LLM call as structured JSON."""
    log_entry = {
        "event_type": EventType.LLM_CALL,
        "session_id": session_id,
        **call_data
    }
    structured_logger.info(json.dumps(log_entry))

