"""Main end-to-end integration test for experiment execution.

This test validates the complete flow from API request submission through
experiment execution to result validation, involving all system components
(API, Redis, trading engine, PostgreSQL, MinIO).

Each experiment runs 2 identical trials to verify cross-trial reproducibility:
identical parameters must produce identical results, ensuring no mutable state
leaks between trials.
"""

import logging
import os
import pytest
import time

from tests.integration.data.scenarios import TestScenario
from tests.integration.data.strategies import (
    TestStrategy,
    STRATEGY_REGISTRY,
)
from tests.integration.utils.api import (
    create_experiment,
    get_experiment_status,
    get_benchmark_metrics,
    get_trial_ids,
    get_trial_logs,
    get_trial_performance_metrics,
    get_trial_operations_metrics,
    get_latest_experiment_id,
    wait_for_experiment_completion,
)

logger = logging.getLogger(__name__)


@pytest.mark.parametrize("scenario", TestScenario)
@pytest.mark.parametrize("strategy", TestStrategy)
def test_experiment(
    strategy: TestStrategy,
    scenario: TestScenario,
    experiment_config: dict,
    mock_market_data_setup: dict[str, str],
    api_base_url: str,
) -> None:
    """Test complete experiment flow from API submission to result validation.

    This test is parametrized to run for various strategies and scenarios.
    Each experiment runs 2 identical trials to verify reproducibility.

    The test validates:
    1. Experiment creation and submission
    2. Experiment completion and status
    3. Benchmark metrics
    4. Trial performance metrics (portfolio value, ROI, net profit)
    5. Trial operations metrics (orders, transfers, fees)
    6. Cross-trial reproducibility (identical trials produce identical results)

    Args:
        strategy: The test strategy (injected by pytest parametrize).
        scenario: The test scenario (injected by pytest parametrize).
        experiment_config: The experiment configuration fixture for the current strategy.
        mock_market_data_setup: Fixture that sets up mock market data for the scenario.
        api_base_url: The API base URL fixture.
    """

    # 1. Setup: Look up expected results from registry
    expected = STRATEGY_REGISTRY[strategy]["expected_results"](scenario)

    market_data_ids = mock_market_data_setup

    logger.info(
        f"Starting test for strategy: {strategy.value}, scenario: {scenario.value}"
    )
    logger.info(f"Market data IDs: {market_data_ids}")

    experiment_config["test_market_data_objects_ids"] = [market_data_ids["trading"]]
    experiment_config["test_benchmark_market_data_id"] = market_data_ids["benchmark"]

    # 2. Submit experiment via API
    response = create_experiment(experiment_config, api_base_url)
    assert (
        response["status"] == "experiment_creation_submitted"
    ), f"Failed to submit experiment for strategy {strategy.value}, scenario {scenario.value}"
    logger.info(
        f"Experiment submitted for strategy {strategy.value}, scenario {scenario.value}"
    )

    # 3. Wait for experiment to complete
    time.sleep(3.0)  # Give the trading engine time to process and insert the experiment
    experiment_id = get_latest_experiment_id(
        api_base_url
    )  # Poll to get the newly created experiment ID
    logger.info(
        f"Retrieved experiment ID: {experiment_id} for strategy {strategy.value}, "
        f"scenario {scenario.value}"
    )

    completed = wait_for_experiment_completion(experiment_id, api_base_url)
    assert completed, (
        f"Experiment did not complete for strategy {strategy.value}, "
        f"scenario {scenario.value}"
    )
    logger.info(
        f"Experiment {experiment_id} completed for strategy {strategy.value}, "
        f"scenario {scenario.value}"
    )

    # 3.5. Print experiment logs if requested (before running tests)
    if os.getenv("PRINT_EXPERIMENT_LOGS", "").lower() == "true":
        logger.info("=" * 80)
        logger.info("EXPERIMENT LOGS (requested via --print-logs flag)")
        logger.info("=" * 80)
        trial_ids_for_logs = get_trial_ids(experiment_id, api_base_url)
        for trial_id in trial_ids_for_logs:
            logger.info(f"\n--- Trial {trial_id} Logs ---")
            try:
                trial_logs = get_trial_logs(trial_id, api_base_url)
                logger.info(trial_logs)
            except Exception as e:
                logger.warning(f"Failed to retrieve logs for trial {trial_id}: {e}")
        logger.info("=" * 80)
        logger.info("END OF EXPERIMENT LOGS")
        logger.info("=" * 80)

    # 4. Verify experiment status
    status = get_experiment_status(experiment_id, api_base_url)
    assert status == "success", (
        f"Experiment finished with status '{status}' (expected 'success') for "
        f"strategy {strategy.value}, scenario {scenario.value}"
    )
    logger.info(f"Experiment {experiment_id} status verified: {status}")

    # 5. Get trial IDs
    trial_ids = get_trial_ids(experiment_id, api_base_url)
    assert len(trial_ids) == experiment_config["number_of_trials"], (
        f"Expected {experiment_config['number_of_trials']} trial(s), got {len(trial_ids)} "
        f"for strategy {strategy.value}, scenario {scenario.value}"
    )
    logger.info(f"Found {len(trial_ids)} trial(s) for experiment {experiment_id}")

    # 6. Validate benchmark metrics
    benchmark_metrics = get_benchmark_metrics(experiment_id, api_base_url)
    assert len(benchmark_metrics) > 0, (
        f"No benchmark metrics found for experiment {experiment_id} in "
        f"strategy {strategy.value}, scenario {scenario.value}"
    )
    logger.info(f"Found {len(benchmark_metrics)} benchmark metric(s)")

    # Validate benchmark metrics are in chronological order
    timestamps = [m["timestamp"] for m in benchmark_metrics]
    assert timestamps == sorted(timestamps), (
        f"Benchmark metrics not in chronological order for "
        f"strategy {strategy.value}, scenario {scenario.value}"
    )

    # 7. Validate expected results
    logger.info(
        f"Expected results for strategy {strategy.value}, "
        f"scenario {scenario.value}: {expected}"
    )

    # 8. Validate trial performance metrics
    for trial_id in trial_ids:
        performance_metrics = get_trial_performance_metrics(trial_id, api_base_url)
        assert len(performance_metrics) > 0, (
            f"No performance metrics found for trial {trial_id} in "
            f"strategy {strategy.value}, scenario {scenario.value}"
        )
        logger.info(
            f"Found {len(performance_metrics)} performance metric(s) for trial {trial_id}"
        )

        # Validate metrics are in chronological order
        perf_timestamps = [m["timestamp"] for m in performance_metrics]
        assert perf_timestamps == sorted(perf_timestamps), (
            f"Performance metrics not in chronological order for trial {trial_id} in "
            f"strategy {strategy.value}, scenario {scenario.value}"
        )

        # Get final metrics (last entry in time series)
        final_metrics = performance_metrics[-1]
        logger.info(f"Final performance metrics for trial {trial_id}: {final_metrics}")

        # Compare with expected results (skip if placeholder)
        if expected["final_portfolio_value"] is not None:
            actual_value = final_metrics["portfolio_value"]
            expected_value = expected["final_portfolio_value"]
            diff = abs(actual_value - expected_value)
            assert diff < 0.01, (
                f"Portfolio value mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}, trial {trial_id}: "
                f"expected {expected_value}, got {actual_value}, difference {diff}"
            )

        if expected["final_roi"] is not None:
            actual_roi = final_metrics["roi"]
            expected_roi = expected["final_roi"]
            diff = abs(actual_roi - expected_roi)
            assert diff < 0.0001, (
                f"ROI mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}, trial {trial_id}: "
                f"expected {expected_roi}, got {actual_roi}, difference {diff}"
            )

        if expected["final_net_profit"] is not None:
            actual_profit = final_metrics["net_profit"]
            expected_profit = expected["final_net_profit"]
            diff = abs(actual_profit - expected_profit)
            assert diff < 0.01, (
                f"Net profit mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}, trial {trial_id}: "
                f"expected {expected_profit}, got {actual_profit}, difference {diff}"
            )

    # 9. Validate trial operations metrics
    for trial_id in trial_ids:
        operations_metrics = get_trial_operations_metrics(trial_id, api_base_url)
        assert len(operations_metrics) > 0, (
            f"No operations metrics found for trial {trial_id} in "
            f"strategy {strategy.value}, scenario {scenario.value}"
        )
        logger.info(
            f"Found {len(operations_metrics)} operations metric(s) for trial {trial_id}"
        )

        # Validate metrics are in chronological order
        ops_timestamps = [m["timestamp"] for m in operations_metrics]
        assert ops_timestamps == sorted(ops_timestamps), (
            f"Operations metrics not in chronological order for trial {trial_id} in "
            f"strategy {strategy.value}, scenario {scenario.value}"
        )

        final_ops = operations_metrics[-1]
        logger.info(f"Final operations metrics for trial {trial_id}: {final_ops}")

        # Compare with expected results (skip if placeholder)
        if expected["total_filled_orders"] is not None:
            actual_orders = final_ops["total_filled_orders"]
            expected_orders = expected["total_filled_orders"]
            assert actual_orders == expected_orders, (
                f"Order count mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}, trial {trial_id}: "
                f"expected {expected_orders}, got {actual_orders}"
            )

        if expected["total_completed_transfers"] is not None:
            actual_transfers = final_ops["total_completed_transfers"]
            expected_transfers = expected["total_completed_transfers"]
            assert actual_transfers == expected_transfers, (
                f"Transfer count mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}, trial {trial_id}: "
                f"expected {expected_transfers}, got {actual_transfers}"
            )

        if expected["total_fees_paid"] is not None:
            actual_fees = final_ops["total_fees_paid"]
            expected_fees = expected["total_fees_paid"]
            diff = abs(actual_fees - expected_fees)
            assert diff < 0.01, (
                f"Fees mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}, trial {trial_id}: "
                f"expected {expected_fees}, got {actual_fees}, difference {diff}"
            )

        # Additional risk management validations
        # Verify max_open_orders limit was respected (no more than 5 concurrent orders)
        # Note: This would require checking order history, which may not be available in operations metrics
        # For now, we validate that the operations metrics exist and have reasonable values

        # Verify that operations metrics have non-negative values where appropriate
        assert (
            final_ops["total_filled_orders"] >= 0
        ), f"Total filled orders should be non-negative for trial {trial_id}"
        assert (
            final_ops["total_completed_transfers"] >= 0
        ), f"Total completed transfers should be non-negative for trial {trial_id}"
        assert (
            final_ops["total_fees_paid"] >= 0
        ), f"Total fees paid should be non-negative for trial {trial_id}"

    # 10. Cross-trial reproducibility check: all identical trials must produce
    # identical results. This catches bugs where mutable state leaks between trials
    # (e.g. shared config dicts being mutated in-place).
    if len(trial_ids) > 1:
        reference_perf = get_trial_performance_metrics(trial_ids[0], api_base_url)[-1]
        reference_ops = get_trial_operations_metrics(trial_ids[0], api_base_url)[-1]

        for trial_id in trial_ids[1:]:
            perf = get_trial_performance_metrics(trial_id, api_base_url)[-1]
            ops = get_trial_operations_metrics(trial_id, api_base_url)[-1]

            assert (
                abs(perf["portfolio_value"] - reference_perf["portfolio_value"]) < 0.01
            ), (
                f"Cross-trial portfolio value mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}: trial {trial_ids[0]} has "
                f"{reference_perf['portfolio_value']}, trial {trial_id} has "
                f"{perf['portfolio_value']}"
            )
            assert abs(perf["roi"] - reference_perf["roi"]) < 0.0001, (
                f"Cross-trial ROI mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}: trial {trial_ids[0]} has "
                f"{reference_perf['roi']}, trial {trial_id} has {perf['roi']}"
            )
            assert abs(perf["net_profit"] - reference_perf["net_profit"]) < 0.01, (
                f"Cross-trial net profit mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}: trial {trial_ids[0]} has "
                f"{reference_perf['net_profit']}, trial {trial_id} has "
                f"{perf['net_profit']}"
            )
            assert ops["total_filled_orders"] == reference_ops["total_filled_orders"], (
                f"Cross-trial order count mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}: trial {trial_ids[0]} has "
                f"{reference_ops['total_filled_orders']}, trial {trial_id} has "
                f"{ops['total_filled_orders']}"
            )
            assert (
                ops["total_completed_transfers"]
                == reference_ops["total_completed_transfers"]
            ), (
                f"Cross-trial transfer count mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}: trial {trial_ids[0]} has "
                f"{reference_ops['total_completed_transfers']}, trial {trial_id} has "
                f"{ops['total_completed_transfers']}"
            )
            assert (
                abs(ops["total_fees_paid"] - reference_ops["total_fees_paid"]) < 0.01
            ), (
                f"Cross-trial fees mismatch for strategy {strategy.value}, "
                f"scenario {scenario.value}: trial {trial_ids[0]} has "
                f"{reference_ops['total_fees_paid']}, trial {trial_id} has "
                f"{ops['total_fees_paid']}"
            )

        logger.info(
            f"Cross-trial reproducibility check passed for strategy {strategy.value}, "
            f"scenario {scenario.value}"
        )

    logger.info(
        f"Test completed successfully for strategy {strategy.value}, "
        f"scenario {scenario.value}"
    )
