import numpy as np
from typing import ClassVar, Type
from pydantic import Field, field_validator

from deepalpharesearch.strategy.strategy import BaseStrategy, BaseStrategyParameters
from deepalpharesearch.trading.enums import OrderDirection, CandleFocus
from deepalpharesearch.trading.signal import Signal
from shared.logging.logs import LogKey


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
        candle_focus: Which candle element to use for analysis.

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
    candle_focus: CandleFocus = Field(
        default=CandleFocus.CLOSE,
        description="Which candle element to use for analysis",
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


class MeanReversionStrategy(BaseStrategy):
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
        version: The version of the strategy.
        description: The description of the strategy.

    """

    parameters_model: ClassVar[Type[MeanReversionStrategyParameters]] = (
        MeanReversionStrategyParameters
    )
    version: str = "2.0.0"
    description: str = "Mean reversion trading strategy using Bollinger Bands and RSI."

    def _calculate_bollinger_bands(
        self, prices: list[float]
    ) -> tuple[float, float, float]:
        """Calculate Bollinger Bands (middle, upper, lower)."""
        if len(prices) < self.parameters.lookback_periods:
            return None, None, None

        sma = np.mean(prices[-self.parameters.lookback_periods :])
        std_dev = np.std(prices[-self.parameters.lookback_periods :])

        upper_band = sma + (self.parameters.std_dev_multiplier * std_dev)
        lower_band = sma - (self.parameters.std_dev_multiplier * std_dev)

        return sma, upper_band, lower_band

    def _calculate_rsi(self, prices: list[float]) -> float:
        """Calculate RSI for a price series."""
        if len(prices) < self.parameters.rsi_period + 1:
            return 50.0  # Neutral RSI if not enough data

        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gains = np.mean(gains[-self.parameters.rsi_period :])
        avg_losses = np.mean(losses[-self.parameters.rsi_period :])

        if avg_losses == 0:
            return 100.0

        rs = avg_gains / avg_losses
        return 100 - (100 / (1 + rs))

    def generate_signals(self) -> None:
        """Generate trading signals based on Bollinger Bands and RSI analysis.

        This method implements the core mean reversion logic:
        - If price touches lower Bollinger Band and RSI is oversold:
            generate LONG signal
        - If price touches upper Bollinger Band and RSI is overbought:
            generate SHORT signal
        - Otherwise: no signal

        The method iterates through all exchange-pair combinations and generates
        appropriate signals based on the mean reversion analysis.

        """
        self.logger.log(
            LogKey.STRATEGY_CUSTOM_DEBUG,
            message="Generating signals for mean reversion strategy",
        )

        # Get all exchange-pair combinations from the market data
        for exchange, pair in self.data.get_exchange_pair_combinations():
            try:
                # Get historical prices for Bollinger Bands calculation
                historical_prices = []
                for i in range(-self.parameters.lookback_periods - 1, 1):
                    try:
                        _, price = self.data.get_value_from_candle(
                            exchange, pair, self.parameters.candle_focus.value, index=i
                        )
                        historical_prices.append(price)
                    except (IndexError, ValueError):
                        continue

                if len(historical_prices) < self.parameters.lookback_periods:
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_WARNING,
                        message=f"Insufficient data for Bollinger Bands "
                        f"calculation on {pair} "
                        f"({exchange}): need "
                        f"{self.parameters.lookback_periods} periods, "
                        f"got {len(historical_prices)}",
                    )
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
                    exchange, pair, self.parameters.candle_focus.value, index=-1
                )

                # Determine signals
                oversold = (
                    current_price <= lower_band and rsi <= self.parameters.rsi_oversold
                )
                overbought = (
                    current_price >= upper_band
                    and rsi >= self.parameters.rsi_overbought
                )

                # Generate signals based on conditions
                if oversold:
                    # Long position - mean reversion opportunity
                    direction = OrderDirection.LONG
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_INFO,
                        message=f"Oversold condition detected for "
                        f"{pair} on {exchange}: "
                        f"price={current_price} <= lower_band={lower_band:.4f}, "
                        f"RSI={rsi:.2f} <= {self.parameters.rsi_oversold}",
                    )
                elif overbought:
                    # Short position - mean reversion opportunity
                    direction = OrderDirection.SHORT
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_INFO,
                        message=f"Overbought condition detected for "
                        f"{pair} on {exchange}: "
                        f"price={current_price} >= upper_band={upper_band:.4f}, "
                        f"RSI={rsi:.2f} >= {self.parameters.rsi_overbought}",
                    )
                else:
                    # No clear signal
                    self.logger.log(
                        LogKey.STRATEGY_CUSTOM_DEBUG,
                        message=f"No mean reversion signal for {pair} on {exchange}: "
                        f"price={current_price}, RSI={rsi:.2f}, "
                        f"bands=[{lower_band:.4f}, {upper_band:.4f}]",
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
