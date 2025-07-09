from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy_parameters import BaseStrategyParameters


class MomentumStrategyParameters(BaseStrategyParameters):
    """Parameters for the momentum trading strategy.

    This class defines the configuration parameters specific to the
    momentum strategy implementation using MACD and volume analysis.

    Attributes
    ----------
        fast_period: Fast EMA period for MACD calculation.
        slow_period: Slow EMA period for MACD calculation.
        signal_period: Signal line period for MACD.
        volume_ma_period: Period for volume moving average calculation.
        volume_threshold: Minimum volume increase threshold for signal confirmation.
        momentum_threshold: Minimum momentum threshold for signal generation.

    """

    # Required parameters specific to this strategy
    fast_period: int = Field(
        default=12, description="Fast EMA period for MACD calculation"
    )
    slow_period: int = Field(
        default=26, description="Slow EMA period for MACD calculation"
    )
    signal_period: int = Field(default=9, description="Signal line period for MACD")
    volume_ma_period: int = Field(
        default=20, description="Period for volume moving average calculation"
    )
    volume_threshold: float = Field(
        default=1.5,
        description="Minimum volume increase threshold for signal confirmation",
    )
    momentum_threshold: float = Field(
        default=0.001, description="Minimum momentum threshold for signal generation"
    )

    # Add validators for parameters
    @field_validator("fast_period")
    def check_fast_period(cls, v: int) -> int:
        """Validate the fast_period parameter."""
        if v < 2:
            raise ValueError("fast_period must be at least 2")
        return v

    @field_validator("slow_period")
    def check_slow_period(cls, v: int) -> int:
        """Validate the slow_period parameter."""
        if v < 2:
            raise ValueError("slow_period must be at least 2")
        return v

    @field_validator("signal_period")
    def check_signal_period(cls, v: int) -> int:
        """Validate the signal_period parameter."""
        if v < 2:
            raise ValueError("signal_period must be at least 2")
        return v

    @field_validator("volume_ma_period")
    def check_volume_ma_period(cls, v: int) -> int:
        """Validate the volume_ma_period parameter."""
        if v < 2:
            raise ValueError("volume_ma_period must be at least 2")
        return v

    @field_validator("volume_threshold")
    def check_volume_threshold(cls, v: float) -> float:
        """Validate the volume_threshold parameter."""
        if v <= 0:
            raise ValueError("volume_threshold must be positive")
        return v

    @field_validator("momentum_threshold")
    def check_momentum_threshold(cls, v: float) -> float:
        """Validate the momentum_threshold parameter."""
        if v <= 0:
            raise ValueError("momentum_threshold must be positive")
        return v
