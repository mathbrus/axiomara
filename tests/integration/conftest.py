"""Pytest fixtures for integration test setup."""

import os
import pytest

from deepalpharesearch.trading.utils import create_pair
from tests.integration.data.market_data import get_mock_market_data
from tests.integration.data.scenarios import TestScenario
from tests.integration.data.strategies import TestStrategy, STRATEGY_REGISTRY
from tests.integration.utils.database import (
    delete_mock_market_data_from_db,
    insert_mock_market_data_in_db,
)


@pytest.fixture
def experiment_config(strategy: TestStrategy) -> dict:
    """Return the experiment configuration for the current strategy.

    The strategy parameter is provided by pytest parametrize.
    The config is modified to run 2 identical trials so the test can verify
    cross-trial reproducibility (identical parameters must produce identical results).

    Args:
        strategy: The test strategy (injected by pytest parametrize).

    Returns:
        Dictionary containing the full experiment configuration with 2 identical trials.
    """
    config = STRATEGY_REGISTRY[strategy]["config"]()
    config["number_of_trials"] = 2
    config["strategy_parameters"] = {
        k: v * 2 for k, v in config["strategy_parameters"].items()
    }
    return config


@pytest.fixture
def mock_market_data_setup(
    strategy: TestStrategy,
    scenario: TestScenario,
    experiment_config: dict,
):
    """Set up mock market data for the current strategy and scenario.

    The strategy and scenario parameters are provided by pytest parametrize.
    This fixture sets up both trading and benchmark market data in the database,
    and tears them down after the test completes.

    Args:
        strategy: The test strategy (injected by pytest parametrize).
        scenario: The test scenario (injected by pytest parametrize).
        experiment_config: The experiment configuration for the current strategy.

    Yields:
        Dictionary with market data IDs:
        - trading: Trading market data ID
        - benchmark: Benchmark market data ID
    """
    # Get hardcoded market data for this scenario
    trading_data = get_mock_market_data(scenario=scenario)
    benchmark_data = get_mock_market_data(
        scenario=scenario
    )  # Can use same scenario or different one

    # Generate market data IDs
    trading_market_data_id = "TMD_" f"{strategy.value}_{scenario.value}_TRADING"
    benchmark_market_data_id = "TMD_" f"{strategy.value}_{scenario.value}_BENCHMARK"

    # Extract metadata from config
    # trading_eac is a list of [exchange, asset] tuples, get the first one
    trading_exchange = experiment_config["trading_eac"][0][0]
    trading_asset = experiment_config["trading_eac"][0][1]
    trading_pair = create_pair(
        base_asset=trading_asset,
        quote_asset=experiment_config["portfolio_currency"],
    )
    benchmark_exchange = experiment_config["benchmark_eac"][0]
    benchmark_asset = experiment_config["benchmark_eac"][1]
    benchmark_pair = create_pair(
        base_asset=benchmark_asset,
        quote_asset=experiment_config["portfolio_currency"],
    )
    since = experiment_config["since"]
    until = experiment_config["until"]
    candle_interval = experiment_config["candle_interval"]

    # Set up trading market data in database
    insert_mock_market_data_in_db(
        market_data_ids=[trading_market_data_id],
        market_data={trading_market_data_id: trading_data},
        exchange=trading_exchange,
        pair=trading_pair,
        since=since,
        until=until,
        candle_interval=candle_interval,
    )

    # Set up benchmark market data in database
    insert_mock_market_data_in_db(
        market_data_ids=[benchmark_market_data_id],
        market_data={benchmark_market_data_id: benchmark_data},
        exchange=benchmark_exchange,
        pair=benchmark_pair,
        since=since,
        until=until,
        candle_interval=candle_interval,
    )

    yield {
        "trading": trading_market_data_id,
        "benchmark": benchmark_market_data_id,
    }

    # Teardown: clean up inserted market data
    delete_mock_market_data_from_db(trading_market_data_id)
    delete_mock_market_data_from_db(benchmark_market_data_id)


@pytest.fixture
def api_base_url() -> str:
    """Return the API base URL.

    Returns:
        API base URL string (default: 'http://api:8000').
    """
    return os.getenv("API_BASE_URL", "http://api:8000")
