from typing import ClassVar, Type
from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy import BaseStrategy, BaseStrategyParameters
from deepalpharesearch.trading.enums import OrderDirection, CandleFocus
from deepalpharesearch.trading.signal import Signal
from shared.logging.logs import LogKey


class SimpleTrendStrategyParameters(BaseStrategyParameters):
    """Parameters for the simple trend trading strategy.

    This class defines the configuration parameters specific to the
    simple trend strategy implementation. It extends the base parameters
    with additional fields required for the trend-following logic.

    Attributes
    ----------
        lookback_periods: Number of periods to look back for trend analysis.
            Must be at least 1.
        candle_focus: Which candle element to use for trend analysis.
            Defaults to CLOSE price.

    """

    # Required parameters specific to this strategy
    lookback_periods: int = Field(
        default=10, description="Number of periods to look back for trend analysis"
    )
    candle_focus: CandleFocus = Field(
        default=CandleFocus.CLOSE, description="Which candle element to use for trend analysis"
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


class SimpleTrendStrategy(BaseStrategy):
    """Simple trend-following trading strategy implementation.

    This strategy implements a basic trend-following approach that goes long when
    the current price is higher than the price N periods ago, and short when it's lower.
    It's a straightforward implementation that demonstrates the basic structure
    required for implementing a trading strategy in the new framework.

    The strategy is useful for:
    - Educational purposes and understanding strategy structure
    - Simple trend identification in stable markets
    - Baseline comparison for more complex strategies

    Attributes
    ----------
        parameters_model: The parameter model class for this strategy, which
            includes additional parameters like lookback_periods.
        version: The version of the strategy.
        description: A description of what the strategy does.

    """

    # Specify the parameters model for this strategy
    parameters_model: ClassVar[Type[SimpleTrendStrategyParameters]] = (
        SimpleTrendStrategyParameters
    )
    version: str = "2.0.0"
    description: str = "Simple trend-following trading strategy example implementation."

    def generate_signals(self) -> None:
        """Generate trading signals based on trend analysis.

        This method implements the core trend-following logic:
        - If current price > price N periods ago: generate LONG signal
        - If current price < price N periods ago: generate SHORT signal
        - If current price = price N periods ago: no signal

        The method iterates through all exchange-pair combinations and generates
        appropriate signals based on the trend analysis.

        """
        self.logger.log(
            LogKey.STRATEGY_CUSTOM_DEBUG,
            message="Generating signals for simple trend strategy",
        )

        # Get all exchange-pair combinations from the market data
        for exchange, pair in self.data.get_exchange_pair_combinations():
                try:
                    # Get current price (most recent candle)
                    _, current_price = self.data.get_value_from_candle(
                        exchange,
                        pair,
                        self.parameters.candle_focus.value,
                        index=-1,  # Most recent candle
                    )

                    # Get historical price (N periods ago)
                    _, historical_price = self.data.get_value_from_candle(
                        exchange,
                        pair,
                        self.parameters.candle_focus.value,
                        index=-(self.parameters.lookback_periods + 1),
                    )

                    # Determine signal direction based on trend
                    if current_price > historical_price:
                        # Uptrend: go long
                        direction = OrderDirection.LONG
                        self.logger.log(
                            LogKey.STRATEGY_CUSTOM_INFO,
                            message=f"Uptrend detected for {pair} on {exchange}: "
                            f"current={current_price} > historical={historical_price}",
                        )
                    elif current_price < historical_price:
                        # Downtrend: go short
                        direction = OrderDirection.SHORT
                        self.logger.log(
                            LogKey.STRATEGY_CUSTOM_INFO,
                            message=f"Downtrend detected for {pair} on {exchange}: "
                            f"current={current_price} < historical={historical_price}",
                        )
                    else:
                        # No clear trend: skip this pair
                        self.logger.log(
                            LogKey.STRATEGY_CUSTOM_DEBUG,
                            message=f"No clear trend for {pair} on {exchange}: "
                            f"current={current_price} = historical={historical_price}",
                        )
                        continue

                    # Calculate position size (simplified: use a fixed percentage of portfolio)
                    market_prices = self.data.get_current_market_prices(
                        portfolio_currency=self.trading_manager.portfolio.portfolio_currency
                    )
                    portfolio_value = self.trading_manager.portfolio.get_total_value(market_prices)
                    position_size_percentage = 0.01  # 1% of portfolio per position
                    position_value = portfolio_value * position_size_percentage
                    qty = position_value / current_price

                    # Create and add signal
                    signal = Signal(
                        pair=pair,
                        direction=direction,
                        price=current_price,
                        qty=qty,
                        exchange=exchange,
                        order_creation_ts=self.data.last_timestamp,
                    )
                    
                    self.signals.append(signal)
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_INFO,
                        message=f"Generated {direction.value} signal for {pair} on {exchange}: "
                        f"price={current_price}, qty={qty:.6f}",
                    )

                except IndexError as e:
                    # Not enough data or pair not found
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_WARNING,
                        message=f"Insufficient data for trend analysis on {pair} ({exchange}): {e}",
                    )
                    continue

        self.logger.log(
            LogKey.STRATEGY_CUSTOM_INFO,
            message=f"Generated {len(self.signals)} signals total",
        )
