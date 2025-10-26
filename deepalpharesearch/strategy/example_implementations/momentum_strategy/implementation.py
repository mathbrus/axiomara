import numpy as np
from typing import ClassVar, Type
from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy import BaseStrategy, BaseStrategyParameters
from deepalpharesearch.trading.enums import OrderDirection, CandleFocus
from deepalpharesearch.trading.signal import Signal
from shared.logging.logs import LogKey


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
        candle_focus: Which candle element to use for analysis.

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
    candle_focus: CandleFocus = Field(
        default=CandleFocus.CLOSE,
        description="Which candle element to use for analysis",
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


class MomentumStrategy(BaseStrategy):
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
    version: str = "2.0.0"
    description: str = "Momentum trading strategy using MACD and volume analysis."

    def _calculate_ema(self, prices: list[float], period: int) -> list[float]:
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

    def _calculate_macd(self, prices: list[float]) -> tuple[list[float], list[float]]:
        """Calculate MACD line and signal line."""
        if len(prices) < self.parameters.slow_period:
            return [], []

        # Calculate EMAs
        fast_ema = self._calculate_ema(prices, self.parameters.fast_period)
        slow_ema = self._calculate_ema(prices, self.parameters.slow_period)

        if len(fast_ema) == 0 or len(slow_ema) == 0:
            return [], []

        # Calculate MACD line
        min_length = min(len(fast_ema), len(slow_ema))
        macd_line = [fast_ema[i] - slow_ema[i] for i in range(min_length)]

        # Calculate signal line
        signal_line = self._calculate_ema(macd_line, self.parameters.signal_period)

        return macd_line, signal_line

    def generate_signals(self) -> None:
        """Generate trading signals based on MACD and volume analysis.

        This method implements the core momentum logic:
        - If MACD crosses above signal line with high volume: generate LONG signal
        - If MACD crosses below signal line with high volume: generate SHORT signal
        - Otherwise: no signal

        The method iterates through all exchange-pair combinations and generates
        appropriate signals based on the momentum analysis.

        """
        self.logger.log(
            LogKey.STRATEGY_CUSTOM_DEBUG,
            message="Generating signals for momentum strategy",
        )

        # Get all exchange-pair combinations from the market data
        for exchange, pair in self.data.get_exchange_pair_combinations():
            try:
                # Get historical data
                historical_prices = []
                historical_volumes = []

                # Calculate the maximum period needed for all indicators
                # MACD needs: slow_period + signal_period + buffer for
                # crossover detection
                macd_required_periods = (
                    self.parameters.slow_period + self.parameters.signal_period + 10
                )
                max_period = max(
                    macd_required_periods, self.parameters.volume_ma_period
                )

                for i in range(-max_period - 1, 1):
                    try:
                        _, price = self.data.get_value_from_candle(
                            exchange, pair, self.parameters.candle_focus.value, index=i
                        )
                        _, volume = self.data.get_value_from_candle(
                            exchange, pair, CandleFocus.VOLUME.value, index=i
                        )
                        historical_prices.append(price)
                        historical_volumes.append(volume)
                    except (IndexError, ValueError):
                        continue

                if len(historical_prices) < max_period:
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_WARNING,
                        message=f"Insufficient data for MACD calculation on {pair} "
                        f"({exchange}): need {max_period} periods, "
                        f"got {len(historical_prices)}",
                    )
                    continue

                # Calculate indicators
                macd_line, signal_line = self._calculate_macd(historical_prices)
                if len(macd_line) < 2 or len(signal_line) < 2:
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_WARNING,
                        message=f"Insufficient data for MACD signal "
                        f"calculation on {pair} "
                        f"({exchange}): need at least 2 MACD/signal values",
                    )
                    continue

                # Get current values
                current_timestamp, current_price = self.data.get_value_from_candle(
                    exchange, pair, self.parameters.candle_focus.value, index=-1
                )
                current_volume = historical_volumes[-1]
                volume_ma = np.mean(
                    historical_volumes[-self.parameters.volume_ma_period :]
                )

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
                    volume_ma * self.parameters.volume_threshold
                )

                # Momentum strength
                momentum_strength = abs(macd_current - signal_current) / current_price
                momentum_confirmed = (
                    momentum_strength > self.parameters.momentum_threshold
                )

                # Generate signals based on conditions
                if bullish_crossover and volume_confirmed and momentum_confirmed:
                    # Long position - bullish momentum
                    direction = OrderDirection.LONG
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_INFO,
                        message=f"Bullish momentum detected for {pair} on {exchange}: "
                        f"MACD crossover (MACD={macd_current:.6f} > "
                        f"Signal={signal_current:.6f}), "
                        f"volume={current_volume:.2f} > "
                        f"{volume_ma * self.parameters.volume_threshold:.2f}, "
                        f"momentum_strength={momentum_strength:.6f}",
                    )
                elif bearish_crossover and volume_confirmed and momentum_confirmed:
                    # Short position - bearish momentum
                    direction = OrderDirection.SHORT
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_INFO,
                        message=f"Bearish momentum detected for {pair} on {exchange}: "
                        f"MACD crossover (MACD={macd_current:.6f} < "
                        f"Signal={signal_current:.6f}), "
                        f"volume={current_volume:.2f} > "
                        f"{volume_ma * self.parameters.volume_threshold:.2f}, "
                        f"momentum_strength={momentum_strength:.6f}",
                    )
                else:
                    # No clear signal
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_DEBUG,
                        message=f"No momentum signal for {pair} on {exchange}: "
                        f"bullish_crossover={bullish_crossover}, "
                        f"bearish_crossover={bearish_crossover}, "
                        f"volume_confirmed={volume_confirmed}, "
                        f"momentum_confirmed={momentum_confirmed}",
                    )
                    continue

                # Calculate position size (simplified: use fixed % of portfolio)
                market_prices = self.data.get_current_market_prices(
                    portfolio_currency=self.trading_manager.portfolio.portfolio_currency
                )
                portfolio_value = self.trading_manager.portfolio.get_total_value(
                    market_prices
                )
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
                    order_creation_ts=current_timestamp,
                )

                self.signals.append(signal)
                self.logger.log(
                    LogKey.STRATEGY_CUSTOM_INFO,
                    message=f"Generated {direction.value} signal "
                    f"for {pair} on {exchange}: "
                    f"price={current_price}, qty={qty:.6f}",
                )

            except Exception as e:
                # Handle any unexpected errors
                self.logger.log(
                    LogKey.STRATEGY_CUSTOM_WARNING,
                    message=f"Error processing {pair} on {exchange}: {e}",
                )
                continue

        self.logger.log(
            LogKey.STRATEGY_CUSTOM_INFO,
            message=f"Generated {len(self.signals)} signals total",
        )
