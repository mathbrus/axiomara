"""Request and response models for experiments API endpoints."""

from typing import Dict, List, Union

from pydantic import BaseModel, Field


class ExperimentConfig(BaseModel):
    """Configuration model for experiments creation.

    Attributes
    ----------
        number_of_trials: Number of trials to run for this experiment
        strategy_name: The name of the strategy class to use
        strategy_parameters: Dictionary of strategy parameters and their possible values
        trading_eac: Exchange-asset combinations that are relevant for trading
        benchmark_eac: Exchange-asset combination that is used as benchmark
        portfolio_currency: Portfolio currency
        initial_investment: Initial investment per exchange in the portfolio currency
        since: Start time in ISO8601 format
        until: End time in ISO8601 format
        candle_interval: Candle interval for OHLCV data
        backtesting_cycle_window: Backtesting cycle window in milliseconds
        max_backtesting_cycles: Maximum number of backtesting cycles to run
        test_market_data_objects_ids: [Test Mode] List of market data objects ids
            to use for testing. Optional.
        test_benchmark_market_data_id: [Test Mode] Market data object id
            to use for testing. Optional.

    """

    # Experiment metadata
    number_of_trials: int = Field(..., description="Number of trials to run")

    # Strategy configuration
    strategy_name: str = Field(..., description="Strategy class name")
    strategy_version: str = Field(..., description="Strategy version")
    strategy_parameters: Dict[str, List[Union[str, int, float, bool, list]]] = Field(
        ..., description="Strategy parameters"
    )

    # Data configuration
    trading_eac: List[tuple[str, str]] = Field(
        ..., description="Exchange-asset combinations that are relevant for trading"
    )
    benchmark_eac: tuple[str, str] = Field(
        ..., description="Exchange-asset combination that is used as benchmark"
    )
    since: str = Field(..., description="Start time in ISO8601 format")
    until: str = Field(..., description="End time in ISO8601 format")
    candle_interval: str = Field(..., description="Candle interval (e.g., '1m', '1h')")

    # Investment configuration
    portfolio_currency: str = Field(..., description="Portfolio currency")
    initial_investment: Dict[str, float] = Field(
        ..., description="Initial investment per exchange in the portfolio currency"
    )

    # Backtesting configuration
    backtesting_cycle_window: int = Field(
        ..., description="Backtesting cycle window in milliseconds"
    )
    max_backtesting_cycles: int = Field(
        ..., description="Maximum number of backtesting cycles"
    )

    # Test mode configuration
    test_market_data_objects_ids: Union[List[str], None] = Field(
        None, description="List of market data objects ids to use for testing."
    )
    test_benchmark_market_data_id: Union[str, None] = Field(
        None, description="Market data object id to use for testing."
    )


class BenchmarkPerformanceResponseModel(BaseModel):
    """API response model for benchmark performance metrics.
    We need to convert the timestamp to milliseconds since
    the database stores it as a datetime object.
    """

    timestamp: int
    portfolio_value: float
    roi: float
    net_profit: float
