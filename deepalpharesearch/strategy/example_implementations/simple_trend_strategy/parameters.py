from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy_parameters import BaseStrategyParameters


class SimpleTrendStrategyParameters(BaseStrategyParameters):
    """Parameters for the simple trend trading strategy.

    This class defines the configuration parameters specific to the
    simple trend strategy implementation. It extends the base parameters
    with additional fields required for the trend-following logic.

    Attributes
    ----------
        lookback_periods: Number of periods to look back for trend analysis.
            Must be at least 1.

    """

    # Required parameters specific to this strategy
    lookback_periods: int = Field(
        default=10, description="Number of periods to look back for trend analysis"
    )

    # Add validators for parameters
    @field_validator("lookback_periods")
    def check_lookback_periods(cls, v: int) -> int:
        """Validate the lookback_periods parameter.

        This validator ensures that the lookback period is at least 1,
        as looking back 0 or fewer periods would not make sense for
        trend analysis.

        Args:
        ----
            v: The value to validate.

        Returns:
        -------
            The validated value.

        Raises:
        ------
            ValueError: If the value is less than 1.

        Example:
        -------
            >>> params = SimpleTrendStrategyParameters(lookback_periods=5)
            >>> # This will raise ValueError
            >>> params = SimpleTrendStrategyParameters(lookback_periods=0)

        """
        if v < 1:
            raise ValueError("lookback_periods must be at least 1")
        return v
