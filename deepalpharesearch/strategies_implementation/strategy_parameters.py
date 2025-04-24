from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy_parameters import BaseStrategyParameters

class ExampleStrategyParameters(BaseStrategyParameters):
    """Parameters specific to the example strategy"""
    
    # Required parameters specific to this strategy
    lookback_periods: int = Field(..., description="Number of periods to look back for trend analysis")
    
    # Add validators for parameters
    @field_validator('lookback_periods')
    def check_lookback_periods(cls, v):
        if v < 1:
            raise ValueError('lookback_periods must be at least 1')
        return v
    