from pydantic import Field, field_validator

from strategy.strategy_parameters import BaseStrategyParameters


class ExampleStrategyParameters(BaseStrategyParameters):
    """Parameters for the example trading strategy.

    This class defines the configuration parameters specific to the
    example strategy implementation.
    """

    # Required parameters specific to this strategy
    lookback_periods: int = Field(
        ..., description="Number of periods to look back for trend analysis"
    )

    # Add validators for parameters
    @field_validator("lookback_periods")
    def check_lookback_periods(cls, v):
        """Validate the lookback_periods parameter.

        Args:
        ----
            v: The value to validate.

        Returns:
        -------
            int: The validated value.

        Raises:
        ------
            ValueError: If the value is less than 1.

        """
        if v < 1:
            raise ValueError("lookback_periods must be at least 1")
        return v
