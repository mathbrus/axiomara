from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy_parameters import BaseStrategyParameters


class MeanReversionStrategyParameters(BaseStrategyParameters):
    """Parameters for the mean reversion trading strategy.

    This class defines the configuration parameters specific to the
    mean reversion strategy implementation using Bollinger Bands.

    Attributes
    ----------
        lookback_periods: Number of periods to calculate the moving average.
        std_dev_multiplier: Standard deviation multiplier for Bollinger Bands.
        rsi_period: Period for RSI calculation to confirm mean reversion signals.
        rsi_oversold: RSI threshold for oversold conditions.
        rsi_overbought: RSI threshold for overbought conditions.

    """

    # Required parameters specific to this strategy
    lookback_periods: int = Field(
        default=20, description="Number of periods to calculate the moving average"
    )
    std_dev_multiplier: float = Field(
        default=2.0, description="Standard deviation multiplier for Bollinger Bands"
    )
    rsi_period: int = Field(default=14, description="Period for RSI calculation")
    rsi_oversold: float = Field(
        default=30.0, description="RSI threshold for oversold conditions"
    )
    rsi_overbought: float = Field(
        default=70.0, description="RSI threshold for overbought conditions"
    )

    # Add validators for parameters
    @field_validator("lookback_periods")
    def check_lookback_periods(cls, v: int) -> int:
        """Validate the lookback_periods parameter."""
        if v < 2:
            raise ValueError("lookback_periods must be at least 2")
        return v

    @field_validator("std_dev_multiplier")
    def check_std_dev_multiplier(cls, v: float) -> float:
        """Validate the std_dev_multiplier parameter."""
        if v <= 0:
            raise ValueError("std_dev_multiplier must be positive")
        return v

    @field_validator("rsi_period")
    def check_rsi_period(cls, v: int) -> int:
        """Validate the rsi_period parameter."""
        if v < 2:
            raise ValueError("rsi_period must be at least 2")
        return v

    @field_validator("rsi_oversold")
    def check_rsi_oversold(cls, v: float) -> float:
        """Validate the rsi_oversold parameter."""
        if not 0 <= v <= 100:
            raise ValueError("rsi_oversold must be between 0 and 100")
        return v

    @field_validator("rsi_overbought")
    def check_rsi_overbought(cls, v: float) -> float:
        """Validate the rsi_overbought parameter."""
        if not 0 <= v <= 100:
            raise ValueError("rsi_overbought must be between 0 and 100")
        return v
