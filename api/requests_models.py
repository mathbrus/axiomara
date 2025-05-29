from pydantic import BaseModel, Field
from typing import List, Dict


class OHLCVRequest(BaseModel):
    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")
    start: int = Field(..., description="Start timestamp (inclusive)")
    end: int = Field(..., description="End timestamp (inclusive)")


class OHLCVTimeRangeRequest(BaseModel):
    exchange: str = Field(..., description="Exchange name")
    pair: str = Field(..., description="Trading pair")


class PerformanceRequest(BaseModel):
    trial_id: str = Field(..., description="Trial ID")


class TrialsRequest(BaseModel):
    experiment_id: str = Field(..., description="Experiment ID")


class StrategyConfig(BaseModel):
    module: str = Field(..., description="Strategy module path")
    name: str = Field(..., description="Strategy class name")
    parameters: Dict[str, List[int]] = Field(..., description="Strategy parameters")


class InitialInvestmentConfig(BaseModel):
    USDT: float = Field(default=0.0, description="Initial USDT balance")
    BTC: float = Field(default=0.0, description="Initial BTC balance")
    ETH: float = Field(default=0.0, description="Initial ETH balance")


class TradingConfig(BaseModel):
    exchanges: List[str] = Field(..., description="List of exchanges to use")
    pairs: List[str] = Field(..., description="List of trading pairs")
    initial_investment: Dict[str, InitialInvestmentConfig] = Field(
        ..., description="Initial investment per exchange"
    )


class TimeConfig(BaseModel):
    start: str = Field(..., description="Start time in ISO8601 format")
    end: str = Field(..., description="End time in ISO8601 format")
    candle_interval: str = Field(..., description="Candle interval (e.g., '1m', '1h')")
    backtesting_cycle_window: int = Field(
        ..., description="Backtesting cycle window in milliseconds"
    )


class SystemConfig(BaseModel):
    max_backtesting_cycles: int = Field(
        ..., description="Maximum number of backtesting cycles"
    )


class DataConfig(BaseModel):
    data_consistency_margin: float = Field(
        ..., description="Acceptable percentage of missing data"
    )


class ExperimentConfig(BaseModel):
    experiment: Dict[str, str | int] = Field(
        ..., description="Experiment configuration"
    )
    strategy: StrategyConfig = Field(..., description="Strategy configuration")
    trading: TradingConfig = Field(..., description="Trading configuration")
    time: TimeConfig = Field(..., description="Time configuration")
    system: SystemConfig = Field(..., description="System configuration")
    data: DataConfig = Field(..., description="Data configuration")
