from typing import Dict, Any


def aggregate_session_metrics(observability: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate observability metrics across all runs in a session.

    This function sums up key metrics from all runs to provide a session-level
    summary. It handles missing or None values gracefully.

    Args
    ----
        observability: Dictionary mapping run_number to observability data.
                      Each run's data should contain an 'aggregate_metrics' key
                      with per-run metrics.

    Returns
    -------
        Dictionary with aggregated session-level metrics:
        - total_runs: Number of runs in the session
        - total_input_tokens: Sum of input tokens across all runs
        - total_output_tokens: Sum of output tokens across all runs
        - total_tokens: Sum of total tokens across all runs
        - total_llm_calls: Sum of LLM calls across all runs
        - total_nodes_executed: Sum of nodes executed across all runs
        - total_duration_seconds: Sum of durations across all runs
        - total_validation_attempts: Sum of validation attempts across all runs
    """

    total_runs = len(observability)
    total_input_tokens = 0
    total_output_tokens = 0
    total_tokens = 0
    total_llm_calls = 0
    total_nodes_executed = 0
    total_duration_seconds = 0.0
    total_validation_attempts = 0

    for run_data in observability.values():
        # Extract aggregate_metrics from each run
        aggregate_metrics = run_data.get("aggregate_metrics", {})
        
        # Sum up metrics, handling None values
        total_input_tokens += aggregate_metrics.get("total_input_tokens") or 0
        total_output_tokens += aggregate_metrics.get("total_output_tokens") or 0
        total_tokens += aggregate_metrics.get("total_tokens") or 0
        total_llm_calls += aggregate_metrics.get("total_llm_calls") or 0
        total_nodes_executed += aggregate_metrics.get("nodes_executed") or 0
        
        duration = aggregate_metrics.get("total_duration_seconds")
        if duration is not None:
            total_duration_seconds += duration
        
        total_validation_attempts += aggregate_metrics.get("validation_attempts") or 0

    return {
        "total_runs": total_runs,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_tokens,
        "total_llm_calls": total_llm_calls,
        "total_nodes_executed": total_nodes_executed,
        "total_duration_seconds": round(total_duration_seconds, 3),
        "total_validation_attempts": total_validation_attempts,
    }
