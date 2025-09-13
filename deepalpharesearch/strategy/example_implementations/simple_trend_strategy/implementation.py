import logging
from typing import List, ClassVar, Type

from pydantic import Field, field_validator

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.strategy.strategy import Strategy, BaseStrategyParameters
from deepalpharesearch.trading.exceptions import BacktestingCycleStopSignal
from deepalpharesearch.trading.order import Order, OrderDirection
from deepalpharesearch.trading.target import Target

logger = logging.getLogger(__name__)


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


class SimpleTrendStrategy(Strategy):
    """Simple trend-following trading strategy implementation.

    This strategy implements a basic trend-following approach that goes long when
    the current price is higher than the price N periods ago, and short when it's lower.
    It's a straightforward implementation that demonstrates the basic structure
    required for implementing a trading strategy in the system.

    The strategy is useful for:
    - Educational purposes and understanding strategy structure
    - Simple trend identification in stable markets
    - Baseline comparison for more complex strategies

    Attributes
    ----------
        parameters_model: The parameter model class for this strategy, which
            includes additional parameters like lookback_periods.

    """

    # Specify the parameters model for this strategy
    parameters_model: ClassVar[Type[SimpleTrendStrategyParameters]] = (
        SimpleTrendStrategyParameters
    )
    version: str = "1.0.0"
    description: str = "Simple trend-following trading strategy."

    def __init__(self, **kwargs):
        """Initialize the simple trend strategy.

        Args:
        ----
            **kwargs: Keyword arguments passed to the parent Strategy class,
                including exchanges, pairs, and strategy parameters.

        Note:
        ----
            Parameter validation is handled by the parent Strategy class
            using the SimpleTrendStrategyParameters model.

        """
        super().__init__(**kwargs)
        # No need to explicitly validate parameters - already done in parent

    def _update_context(self, data: MultiLevelMarketData) -> None:
        """Update the strategy's internal context with new market data.

        Args:
        ----
            data: Current market data.

        Note:
        ----
            This implementation simply stores the data and logs a debug
            message. More complex strategies might perform additional
            calculations or state updates.

        """
        self.data = data
        logger.debug("Strategy data context updated.")

    def _update_targets(self) -> None:
        """Update entry and exit targets based on current market conditions.

        This implementation uses a simple trend-following approach:
        - Entry target is set to the price N periods ago
        - Exit target is set to the same price
        - The lookback period is specified in the strategy parameters

        The strategy creates targets for each exchange and pair
        combination, using the configured candle focus value.

        """
        # Simple trend following strategy: if price is higher than
        # "lookback_periods" candles ago, go long, else go short
        for exchange, pair in self.exchange_pairs.items():
            # Use the lookback parameter from the model
            try:
                timestamp, target_value = self.data.get_value_from_candle(
                    exchange,
                    pair,
                    self.params.candle_focus,
                    index=-(self.params.lookback_periods + 1),
                )
                self.entry_targets[pair] = Target(target_value, 1, timestamp)
                self.exit_targets[pair] = Target(target_value, 1, timestamp)
            except IndexError:
                message = (
                    f"Not enough data history to look back "
                    f"{self.params.lookback_periods} periods."
                )
                logger.warning(message)
                raise BacktestingCycleStopSignal(message)

    def _select_new_orders(self) -> List[Order]:
        """Select which candidate orders to execute.

        This implementation ensures only one order per pair is executed,
        selecting the most profitable one based on the entry target price.

        Returns:
        -------
            List of orders selected for execution.

        Note:
        ----
            For each pair, if multiple candidate orders exist, the one
            with the highest potential profit is selected. The profit
            calculation differs for long and short positions.

        """
        logger.debug(
            f"Selecting new orders out of candidate orders : {self.candidate_orders}"
        )

        new_orders = []

        # We ensure that we do not have more than one open order per pair,
        # and keep only the most profitable one

        for pair in self.exchange_pairs.values():
            candidate_orders = [
                order for order in self.candidate_orders if order.pair == pair
            ]

            if len(candidate_orders) > 1:
                # Keep only the most profitable order
                order_to_keep = max(
                    candidate_orders,
                    key=lambda x: (
                        self.entry_targets[pair].price - x.order_price
                        if x.direction == OrderDirection.LONG
                        else x.order_price - self.entry_targets[pair].price
                    ),
                )
            elif len(candidate_orders) == 1:
                order_to_keep = candidate_orders[0]
            else:
                continue

            new_orders.append(order_to_keep)

        self.candidate_orders = []

        logger.debug(f"Selected new orders: {new_orders}")

        return new_orders
