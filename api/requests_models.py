"""Request models for the DeepAlpha Research API.

This module defines Pydantic models for validating and structuring incoming API
requests. These models ensure type safety and data validation for all API
endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Dict


class OHLCVRequest(BaseModel):
    """Request model for OHLCV data retrieval.

    Attributes:
        exchange (str): The name of the cryptocurrency exchange.
        pair (str): The trading pair to retrieve data for.
        start (int): Start timestamp for the data range (inclusive).
        end (int): End timestamp for the data range (inclusive).
    """

    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
    start: int = Field(..., description="Start timestamp (inclusive)")
    end: int = Field(..., description="End timestamp (inclusive)")


class OHLCVTimeRangeRequest(BaseModel):
    """Request model for OHLCV data time range retrieval.

    Attributes:
        exchange (str): The name of the cryptocurrency exchange.
        pair (str): The trading pair to retrieve time range for.
    """

    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")


class PerformanceRequest(BaseModel):
    """Request model for performance data retrieval.

    Attributes:
        trial_id (str): The unique identifier of the trial to retrieve performance for.
    """

    trial_id: str = Field(..., description="Trial ID")


class TrialsRequest(BaseModel):
    """Request model for trial data retrieval.

    Attributes:
        experiment_id (str): The unique identifier of the experiment to retrieve trials for.
    """

    experiment_id: str = Field(..., description="Experiment ID")


class StrategyConfig(BaseModel):
    """Configuration model for trading strategy parameters.

    Attributes:
        module (str): The Python module path containing the strategy implementation.
        name (str): The name of the strategy class to use.
        parameters (Dict[str, List[int]]): Dictionary of strategy parameters and their possible values.
    """

    module: str = Field(..., description="Strategy module path")
    name: str = Field(..., description="Strategy class name")
    parameters: Dict[str, List[int]] = Field(..., description="Strategy parameters")


class InitialInvestmentConfig(BaseModel):
    """Configuration model for initial investment amounts.

    Attributes:
        USDT (float): Initial USDT balance.
        BTC (float): Initial BTC balance.
        ETH (float): Initial ETH balance.
    """

    USDT: float = Field(default=0.0, description="Initial USDT balance")
    BTC: float = Field(default=0.0, description="Initial BTC balance")
    ETH: float = Field(default=0.0, description="Initial ETH balance")


class TradingConfig(BaseModel):
    """Configuration model for trading parameters.

    Attributes:
        exchanges (List[str]): List of exchanges to use for trading.
        pairs (List[str]): List of trading pairs to trade.
        initial_investment (Dict[str, InitialInvestmentConfig]): Initial investment configuration per exchange.
    """

    exchanges: List[str] = Field(..., description="List of exchanges to use")
    pairs: List[str] = Field(..., description="List of trading pairs")
    initial_investment: Dict[str, InitialInvestmentConfig] = Field(
        ..., description="Initial investment per exchange"
    )


class TimeConfig(BaseModel):
    """Configuration model for time-related parameters.

    Attributes:
        start (str): Start time in ISO8601 format.
        end (str): End time in ISO8601 format.
        candle_interval (str): Candle interval for OHLCV data.
        backtesting_cycle_window (int): Backtesting cycle window in milliseconds.
    """

    start: str = Field(..., description="Start time in ISO8601 format")
    end: str = Field(..., description="End time in ISO8601 format")
    candle_interval: str = Field(..., description="Candle interval (e.g., '1m', '1h')")
    backtesting_cycle_window: int = Field(
        ..., description="Backtesting cycle window in milliseconds"
    )


class SystemConfig(BaseModel):
    """Configuration model for system parameters.

    Attributes:
        max_backtesting_cycles (int): Maximum number of backtesting cycles to run.
    """

    max_backtesting_cycles: int = Field(
        ..., description="Maximum number of backtesting cycles"
    )


class DataConfig(BaseModel):
    """Configuration model for data parameters.

    Attributes:
        data_consistency_margin (float): Acceptable percentage of missing data.
    """

    data_consistency_margin: float = Field(
        ..., description="Acceptable percentage of missing data"
    )


class ExperimentConfig(BaseModel):
    """Configuration model for experiment parameters.

    Attributes:
        experiment (Dict[str, str | int]): General experiment configuration.
        strategy (StrategyConfig): Strategy configuration.
        trading (TradingConfig): Trading configuration.
        time (TimeConfig): Time configuration.
        system (SystemConfig): System configuration.
        data (DataConfig): Data configuration.
    """

    experiment: Dict[str, str | int] = Field(
        ..., description="Experiment configuration"
    )
    strategy: StrategyConfig = Field(..., description="Strategy configuration")
    trading: TradingConfig = Field(..., description="Trading configuration")
    time: TimeConfig = Field(..., description="Time configuration")
    system: SystemConfig = Field(..., description="System configuration")
    data: DataConfig = Field(..., description="Data configuration")
