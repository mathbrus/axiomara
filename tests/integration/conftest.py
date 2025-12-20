"""Pytest fixtures for integration test setup."""

import os
import pytest

from deepalpharesearch.trading.utils import create_pair
from tests.integration.data.mock_market_data import get_mock_market_data
from tests.integration.data.scenarios import TestScenario
from tests.integration.utils.database import insert_mock_market_data_in_db


@pytest.fixture
def test_experiment_config() -> dict:
    """Return a complete test experiment configuration.

    This config is scenario-agnostic and works for all scenarios.
    Uses SimpleTrendStrategy with minimal configuration (1 trial, short time range).
    """
    return {
        "number_of_trials": 1,
        "strategy_name": "SimpleTrendStrategy",
        "strategy_version": "2.0.0",
        "strategy_parameters": {
            "lookback_periods": [2],
            "candle_focus": ["close"],
            "individual_take_profit": [0.15],
            "individual_stop_loss": [-0.10],
            "max_single_exposure": [0.70],
            "max_open_orders": [5],
            "initial_allocation_assets": [["BTC"]],
            "initial_allocation_percentages": [[0.5]],
            "rebalance_exchanges": [["binance"]],
            "rebalance_assets": [["USDT"]],
            "rebalancing_strategy": ["uniform"],
            "rebalancing_strategy_margin": [0.01],
        },
        "trading_eac": [["binance", "BTC"]],
        "benchmark_eac": ["binance", "BTC"],
        "since": "2024-01-01T00:00:00Z",
        "until": "2024-01-01T00:20:00Z",
        "candle_interval": "1m",
        "portfolio_currency": "USDT",
        "initial_investment": {"binance": 100000.0},
        "backtesting_cycle_window": 120000,
        "max_backtesting_cycles": 50,
    }


@pytest.fixture
def mock_market_data_setup(
    scenario: TestScenario,
    test_experiment_config: dict,
):
    """Set up mock market data for the current scenario.

    The scenario parameter is provided by pytest parametrize via indirect parametrization.
    This fixture sets up both trading and benchmark market data in the database.

    Args:
        scenario: The test scenario (injected by pytest parametrize).
        test_experiment_config: The test experiment configuration fixture.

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
    trading_market_data_id = f"TEST_MARKET_DATA_{scenario.value}_TRADING"
    benchmark_market_data_id = f"TEST_MARKET_DATA_{scenario.value}_BENCHMARK"

    # Extract metadata from config
    # trading_eac is a list of [exchange, asset] tuples, get the first one
    trading_exchange = test_experiment_config["trading_eac"][0][0]
    trading_asset = test_experiment_config["trading_eac"][0][1]
    trading_pair = create_pair(
        base_asset=trading_asset,
        quote_asset=test_experiment_config["portfolio_currency"],
    )
    benchmark_exchange = test_experiment_config["benchmark_eac"][0]
    benchmark_asset = test_experiment_config["benchmark_eac"][1]
    benchmark_pair = create_pair(
        base_asset=benchmark_asset,
        quote_asset=test_experiment_config["portfolio_currency"],
    )
    since = test_experiment_config["since"]
    until = test_experiment_config["until"]
    candle_interval = test_experiment_config["candle_interval"]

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


@pytest.fixture
def api_base_url() -> str:
    """Return the API base URL.

    Returns:
        API base URL string (default: 'http://api:8000').
    """
    return os.getenv("API_BASE_URL", "http://api:8000")
