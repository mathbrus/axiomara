"""API client utilities for integration tests.

This package provides organized API client functions grouped by resource:
- experiments: Experiment creation, status, and listing
- trials: Trial operations
- metrics: Performance and operations metrics
"""

from tests.integration.utils.api.experiments import (
    create_experiment,
    get_experiment_status,
    get_latest_experiment_id,
    wait_for_experiment_completion,
)
from tests.integration.utils.api.trials import (
    get_trial_ids,
    get_trial_logs,
)
from tests.integration.utils.api.metrics import (
    get_benchmark_metrics,
    get_trial_performance_metrics,
    get_trial_operations_metrics,
)

__all__ = [
    # Experiments
    "create_experiment",
    "get_experiment_status",
    "get_latest_experiment_id",
    "wait_for_experiment_completion",
    # Trials
    "get_trial_ids",
    "get_trial_logs",
    # Metrics
    "get_benchmark_metrics",
    "get_trial_performance_metrics",
    "get_trial_operations_metrics",
]
