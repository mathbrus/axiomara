import logging
import numpy as np
from typing import List, ClassVar, Type

from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.strategy.strategy import Strategy
from deepalpharesearch.strategy.example_implementations.mean_reversion_strategy.parameters import (  # noqa: E501
    MeanReversionStrategyParameters,
)
from deepalpharesearch.trading.order import Order, OrderDirection
from deepalpharesearch.trading.target import Target

logger = logging.getLogger(__name__)


class MeanReversionStrategy(Strategy):
    """Mean reversion trading strategy implementation.

    This strategy implements a mean reversion approach using Bollinger Bands
    and RSI indicators. It goes long when price touches the lower Bollinger Band
    and RSI indicates oversold conditions, and short when price touches the upper
    Bollinger Band and RSI indicates overbought conditions.

    The strategy aims to profit from price movements back to the mean when
    prices have moved to extreme levels.

    Attributes
    ----------
        parameters_model: The parameter model class for this strategy, which
            includes additional parameters like lookback_periods,
            std_dev_multiplier, and rsi_period.

    """

    parameters_model: ClassVar[Type[MeanReversionStrategyParameters]] = (
        MeanReversionStrategyParameters
    )

    def __init__(self, **kwargs):
        """Initialize the mean reversion strategy.

        Args:
        ----
            **kwargs: Keyword arguments passed to the parent Strategy class,
                including exchanges, pairs, and strategy parameters.

        Note:
        ----
            Parameter validation is handled by the parent Strategy class
            using the MeanReversionStrategyParameters model.

        """
        super().__init__(**kwargs)

    @property
    def name(self) -> str:
        """Get the name of the strategy.

        Returns
        -------
            The unique identifier name of the strategy.

        """
        return "mean_reversion_strategy"

    def _calculate_bollinger_bands(
        self, prices: List[float]
    ) -> tuple[float, float, float]:
        """Calculate Bollinger Bands (middle, upper, lower)."""
        if len(prices) < self.params.lookback_periods:
            return None, None, None

        sma = np.mean(prices[-self.params.lookback_periods :])
        std_dev = np.std(prices[-self.params.lookback_periods :])

        upper_band = sma + (self.params.std_dev_multiplier * std_dev)
        lower_band = sma - (self.params.std_dev_multiplier * std_dev)

        return sma, upper_band, lower_band

    def _calculate_rsi(self, prices: List[float]) -> float:
        """Calculate RSI for a price series."""
        if len(prices) < self.params.rsi_period + 1:
            return 50.0  # Neutral RSI if not enough data

        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gains = np.mean(gains[-self.params.rsi_period :])
        avg_losses = np.mean(losses[-self.params.rsi_period :])

        if avg_losses == 0:
            return 100.0

        rs = avg_gains / avg_losses
        return 100 - (100 / (1 + rs))

    def _update_context(self, data: InMemoryOHLCVData) -> None:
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
        """Update entry and exit targets based on Bollinger Bands and RSI signals.

        This implementation:
        - Calculates Bollinger Bands using the specified lookback period
        - Calculates RSI to confirm mean reversion signals
        - Sets entry targets at the middle band (mean reversion target)
        - Sets exit targets at the opposite Bollinger Band

        The strategy creates targets for each exchange and pair
        combination, using the configured candle focus value.

        """
        for exchange in self.exchanges:
            for pair in self.pairs:
                # Get historical prices
                historical_prices = []
                for i in range(-self.params.lookback_periods - 1, 1):
                    try:
                        _, price = self.data.get_value_from_candle(
                            exchange, pair, self.params.candle_focus, index=i
                        )
                        historical_prices.append(price)
                    except (IndexError, ValueError):
                        continue

                if len(historical_prices) < self.params.lookback_periods:
                    continue

                # Calculate indicators
                sma, upper_band, lower_band = self._calculate_bollinger_bands(
                    historical_prices
                )
                if sma is None:
                    continue

                rsi = self._calculate_rsi(historical_prices)

                # Get current price
                current_timestamp, current_price = self.data.get_value_from_candle(
                    exchange, pair, self.params.candle_focus, index=-1
                )

                # Determine signals
                oversold = (
                    current_price <= lower_band and rsi <= self.params.rsi_oversold
                )
                overbought = (
                    current_price >= upper_band and rsi >= self.params.rsi_overbought
                )

                # Set targets based on signals
                if oversold:
                    # Long position - target the mean
                    self.entry_targets[pair] = Target(sma, 1, current_timestamp)
                    self.exit_targets[pair] = Target(upper_band, 1, current_timestamp)
                elif overbought:
                    # Short position - target the mean
                    self.entry_targets[pair] = Target(sma, 1, current_timestamp)
                    self.exit_targets[pair] = Target(lower_band, 1, current_timestamp)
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
