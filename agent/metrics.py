"""Metrics aggregation for observability.

This module provides functions to aggregate and compute metrics
from collected observability data.
"""

from datetime import datetime, timezone
from typing import Dict, Any


def aggregate_run_metrics(state: Dict[str, Any]) -> Dict[str, Any]:
    """Aggregate observability metrics for an agent run.

    Args:
    ----
        state: AgentRunState with node_executions and llm_calls

    Returns:
    -------
        Dictionary with aggregate metrics:
        - total_llm_calls: Total number of LLM calls
        - total_input_tokens: Sum of input tokens across all calls
        - total_output_tokens: Sum of output tokens across all calls
        - total_tokens: Sum of total tokens across all calls
        - total_llm_latency_seconds: Sum of LLM call latencies
        - code_validation_attempts: Number of code validation attempts
        - nodes_executed: Number of nodes executed
        - total_duration_seconds: Total run duration

    """
    node_executions = state.get("node_executions", [])
    llm_calls = state.get("llm_calls", [])

    total_llm_calls = len(llm_calls)
    total_input_tokens = sum(call.get("input_tokens", 0) for call in llm_calls)
    total_output_tokens = sum(call.get("output_tokens", 0) for call in llm_calls)
    total_tokens = sum(call.get("total_tokens", 0) for call in llm_calls)
    total_llm_latency = sum(call.get("latency_seconds", 0) for call in llm_calls)

    code_validation_attempts = state.get("code_validation_attempts", 0)
    nodes_executed = len(node_executions)

    run_started = state.get("run_started_at")
    run_completed = datetime.now(timezone.utc).isoformat()
    total_duration = None
    if run_started:
        # Calculate total duration from timestamps
        start_dt = datetime.fromisoformat(run_started)
        end_dt = datetime.fromisoformat(run_completed)
        total_duration = (end_dt - start_dt).total_seconds()

    return {
        "total_llm_calls": total_llm_calls,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_tokens,
        "total_llm_latency_seconds": round(total_llm_latency, 3),
        "code_validation_attempts": code_validation_attempts,
        "nodes_executed": nodes_executed,
        "total_duration_seconds": round(total_duration, 3) if total_duration else None,
    }
