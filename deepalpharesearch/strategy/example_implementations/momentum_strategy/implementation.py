import logging
import numpy as np
from typing import List, ClassVar, Type

from pydantic import Field, field_validator

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.order import Order, OrderDirection
from deepalpharesearch.trading.target import Target
from deepalpharesearch.trading.enums import CandleFocus
from deepalpharesearch.strategy.strategy import Strategy, BaseStrategyParameters


logger = logging.getLogger(__name__)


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


class MomentumStrategy(Strategy):
    """Momentum trading strategy implementation.

    This strategy implements a momentum-based approach using MACD (Moving Average
    Convergence Divergence) and volume analysis. It goes long when MACD line
    crosses above the signal line with high volume, and short when MACD line
    crosses below the signal line with high volume.

    The strategy aims to profit from strong directional price movements
    confirmed by volume and momentum indicators.

    Attributes
    ----------
        parameters_model: The parameter model class for this strategy, which
            includes additional parameters like fast_period,
            slow_period, and volume_threshold.
        version: The version of the strategy.
        description: The description of the strategy.

    """

    parameters_model: ClassVar[Type[MomentumStrategyParameters]] = (
        MomentumStrategyParameters
    )
    version: str = "1.0.0"
    description: str = "Momentum trading strategy."

    def __init__(self, **kwargs):
        """Initialize the momentum strategy.

        Args:
        ----
            **kwargs: Keyword arguments passed to the parent Strategy class,
                including exchanges, pairs, and strategy parameters.

        Note:
        ----
            Parameter validation is handled by the parent Strategy class
            using the MomentumStrategyParameters model.

        """
        super().__init__(**kwargs)

    def _calculate_ema(self, prices: List[float], period: int) -> List[float]:
        """Calculate Exponential Moving Average."""
        if len(prices) < period:
            return []

        ema_values = []
        multiplier = 2.0 / (period + 1)

        # Initialize with SMA
        ema = np.mean(prices[:period])
        ema_values.append(ema)

        # Calculate EMA for remaining prices
        for price in prices[period:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
            ema_values.append(ema)

        return ema_values

    def _calculate_macd(self, prices: List[float]) -> tuple[List[float], List[float]]:
        """Calculate MACD line and signal line."""
        if len(prices) < self.params.slow_period:
            return [], []

        # Calculate EMAs
        fast_ema = self._calculate_ema(prices, self.params.fast_period)
        slow_ema = self._calculate_ema(prices, self.params.slow_period)

        if len(fast_ema) == 0 or len(slow_ema) == 0:
            return [], []

        # Calculate MACD line
        min_length = min(len(fast_ema), len(slow_ema))
        macd_line = [fast_ema[i] - slow_ema[i] for i in range(min_length)]

        # Calculate signal line
        signal_line = self._calculate_ema(macd_line, self.params.signal_period)

        return macd_line, signal_line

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
        """Update entry and exit targets based on MACD and volume signals.

        This implementation:
        - Calculates MACD using fast and slow EMAs
        - Analyzes volume for signal confirmation
        - Sets entry targets based on momentum direction
        - Sets exit targets at opposite momentum levels

        The strategy creates targets for each exchange and pair
        combination, using the configured candle focus value.

        """
        for exchange in self.exchanges:
            for pair in self.pairs:
                # Get historical data
                historical_prices = []
                historical_volumes = []

                max_period = max(self.params.slow_period, self.params.volume_ma_period)

                for i in range(-max_period - 1, 1):
                    try:
                        _, price = self.data.get_value_from_candle(
                            exchange, pair, self.params.candle_focus, index=i
                        )
                        _, volume = self.data.get_value_from_candle(
                            exchange, pair, CandleFocus.VOLUME, index=i
                        )
                        historical_prices.append(price)
                        historical_volumes.append(volume)
                    except (IndexError, ValueError):
                        continue

                if len(historical_prices) < max_period:
                    continue

                # Calculate indicators
                macd_line, signal_line = self._calculate_macd(historical_prices)
                if len(macd_line) < 2 or len(signal_line) < 2:
                    continue

                # Get current values
                current_timestamp, current_price = self.data.get_value_from_candle(
                    exchange, pair, self.params.candle_focus, index=-1
                )
                current_volume = historical_volumes[-1]
                volume_ma = np.mean(historical_volumes[-self.params.volume_ma_period :])

                # Check signals
                macd_current, macd_previous = macd_line[-1], macd_line[-2]
                signal_current, signal_previous = signal_line[-1], signal_line[-2]

                # MACD crossover detection
                bullish_crossover = (
                    macd_previous <= signal_previous and macd_current > signal_current
                )
                bearish_crossover = (
                    macd_previous >= signal_previous and macd_current < signal_current
                )

                # Volume confirmation
                volume_confirmed = current_volume > (
                    volume_ma * self.params.volume_threshold
                )

                # Momentum strength
                momentum_strength = abs(macd_current - signal_current) / current_price
                momentum_confirmed = momentum_strength > self.params.momentum_threshold

                # Set targets based on signals
                if bullish_crossover and volume_confirmed and momentum_confirmed:
                    # Long position
                    self.entry_targets[pair] = Target(
                        current_price * 1.02, 1, current_timestamp
                    )
                    self.exit_targets[pair] = Target(
                        current_price * 0.98, 1, current_timestamp
                    )
                elif bearish_crossover and volume_confirmed and momentum_confirmed:
                    # Short position
                    self.entry_targets[pair] = Target(
                        current_price * 0.98, 1, current_timestamp
                    )
                    self.exit_targets[pair] = Target(
                        current_price * 1.02, 1, current_timestamp
                    )
                else:
                    # Neutral
                    self.entry_targets[pair] = Target(
                        current_price, 1, current_timestamp
                    )
                    self.exit_targets[pair] = Target(
                        current_price, 1, current_timestamp
                    )

        logger.debug("Strategy targets updated.")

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
        logger.debug("Selecting new orders out of the list of candidates...")

        new_orders = []

        for pair in self.pairs:
            candidate_orders = [
                order for order in self.candidate_orders if order.pair == pair
            ]

            if len(candidate_orders) > 1:
                # Keep most profitable order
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
