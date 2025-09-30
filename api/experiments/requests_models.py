"""Request models for the experiments API endpoints.

This module defines Pydantic models for validating and structuring incoming API
requests related to experiments management.
"""

from typing import List, Dict, Union

from pydantic import BaseModel, Field


class ExperimentConfig(BaseModel):
    """Configuration model for experiments creation.

    Attributes
    ----------
        number_of_trials: Number of trials to run for this experiment
        strategy_name: The name of the strategy class to use
        strategy_parameters: Dictionary of strategy parameters and their possible values
        trading_epc: Exchange-pair combinations used for trading
        benchmark_epc: Exchange-pair combination for the benchmark
        base_asset: Base asset for the portfolio
        benchmark: Combination of exchange and pair for the benchmark
        since: Start time in ISO8601 format
        until: End time in ISO8601 format
        candle_interval: Candle interval for OHLCV data
        initial_investment: Initial investment configuration per exchange and pair
        backtesting_cycle_window: Backtesting cycle window in milliseconds
        max_backtesting_cycles: Maximum number of backtesting cycles to run


    """

    # Experiment metadata
    number_of_trials: int = Field(..., description="Number of trials to run")

    # Strategy configuration
    strategy_name: str = Field(..., description="Strategy class name")
    strategy_version: str = Field(..., description="Strategy version")
    strategy_parameters: Dict[str, List[Union[str, int, float, bool]]] = Field(
        ..., description="Strategy parameters"
    )

    # Data configuration
    trading_epc: Dict[str, str] = Field(
        ..., description="Exchange-pair combinations used for trading"
    )
    benchmark_epc: tuple[str, str] = Field(
        ..., description="Exchange-pair combination for the benchmark"
    )
    base_asset: str = Field(..., description="Base asset for the portfolio")
    since: str = Field(..., description="Start time in ISO8601 format")
    until: str = Field(..., description="End time in ISO8601 format")
    candle_interval: str = Field(..., description="Candle interval (e.g., '1m', '1h')")

    # Investment configuration
    initial_investment: Dict[str, Dict[str, float]] = Field(
        ..., description="Initial investment per exchange and pair"
    )

    # Backtesting configuration
    backtesting_cycle_window: int = Field(
        ...,
        description="Backtesting cycle window in milliseconds. "
        "Must be larger than the candle interval.",
    )
    max_backtesting_cycles: int = Field(
        ..., description="Maximum number of backtesting cycles"
    )
