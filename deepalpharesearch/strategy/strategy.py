"""
Core strategy implementation module.

This module provides the base classes and interfaces for implementing trading strategies
in the DeepAlphaResearch framework. It defines the abstract base class that all trading
strategies must inherit from and implements common functionality for order generation
and management.
"""

from abc import ABC, abstractmethod
import logging
from typing import ClassVar, List, Type

from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.strategy.strategy_parameters import BaseStrategyParameters
from deepalpharesearch.trading.enums import CandleFocus, OrderDirection
from deepalpharesearch.trading.order import Order, OrderType, OrderTIF
from deepalpharesearch.utils import unix_to_iso8601

DEFAULT_CANDLE_FOCUS = CandleFocus.CLOSE.value
DEFAULT_ORDER_TYPE = OrderType.LIMIT
DEFAULT_TIME_IN_FORCE = OrderTIF.GTC

logger = logging.getLogger(__name__)


class Strategy(ABC):
    """
    Base class for all trading strategies.

    This class provides the core functionality and interface that all
    trading strategies must implement. It handles the main strategy
    execution flow, including context updates, target calculations,
    and order generation.

    Attributes
    ----------
        parameters_model: Class variable specifying the strategy's parameter
            model type. Each subclass should override this with its own
            parameter model.
        exchanges: List of exchange names the strategy operates on.
        pairs: List of trading pair names the strategy trades.
        params: Strategy-specific parameters.
        data: Market data for the strategy.
        candidate_orders: List of potential orders to be executed.
        entry_targets: Entry price and quantity targets per pair.
        exit_targets: Exit price and quantity targets per pair.
    """

    # Class variable to specify the strategy's parameter model type
    # Each subclass should override this with its own parameter model
    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters

    def __init__(self, exchanges: List[str], pairs: List[str], **kwargs):
        """
        Initialize the strategy with configuration parameters.

        Args:
        ----
            exchanges: List of exchange names to trade on.
            pairs: List of trading pair names to trade.
            **kwargs: Additional keyword arguments for strategy parameters.

        Note:
        ----
            The strategy parameters are validated using the specific
            parameter model defined by the strategy subclass.
        """
        self.exchanges = exchanges
        self.pairs = pairs

        # Validate parameters using the specific model for this strategy
        self.params = self.parameters_model(**kwargs)

        # Other instance variables
        self.data = None

        self.candidate_orders = []

        self.entry_targets = {}
        self.exit_targets = {}

    def run(self, data: InMemoryOHLCVData, timestamp: int) -> List[Order]:
        """
        Run one iteration of the strategy.

        This method executes the main strategy logic in sequence:
        1. Updates the strategy context with new market data
        2. Updates entry and exit targets
        3. Identifies potential orders based on targets
        4. Selects which orders to execute

        Args:
        ----
            data: Current market data.
            timestamp: Current timestamp in milliseconds.

        Returns:
        -------
            List of new orders to be executed.
        """
        self._update_context(data)
        self._update_targets()
        self._identify_candidate_orders(timestamp)
        new_orders = self._select_new_orders()

        return new_orders

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Get the name of the strategy.

        Returns
        -------
            The unique identifier name of the strategy.
        """
        pass

    @abstractmethod
    def _update_context(self, data: InMemoryOHLCVData) -> None:
        """
        Update the strategy's internal context with new market data.

        This method should be implemented by subclasses to update any
        strategy-specific state based on the new market data.

        Args:
        ----
            data: Current market data.
        """
        pass

    @abstractmethod
    def _update_targets(self) -> None:
        """
        Update entry and exit targets based on current market conditions.

        This method should be implemented by subclasses to calculate and update the
        strategy's entry and exit targets for each trading pair.
        """
        pass

    def _identify_candidate_orders(self, timestamp: int) -> None:
        """
        Identify potential orders based on current market prices and targets.

        This method checks if current market prices have reached entry
        or exit targets and creates corresponding candidate orders.

        Args:
        ----
            timestamp: Current timestamp in milliseconds.

        Note:
        ----
            Orders are created when market prices cross target prices,
            with quantities specified in the targets. The method logs
            debug information about created orders.
        """
        for exchange in self.exchanges:
            for pair in self.pairs:
                ts, latest_value_from_candle = self.data.get_value_from_candle(
                    exchange, pair, self.params.candle_focus, index=-1
                )
                if (
                    latest_value_from_candle >= self.entry_targets[pair].price
                ):  # Price in action territory
                    self.candidate_orders.append(
                        Order(
                            pair=pair,
                            direction=OrderDirection.LONG,
                            price=latest_value_from_candle,
                            qty=self.entry_targets[pair].qty,
                            type=self.params.order_type,
                            time_in_force=self.params.time_in_force,
                            exchange=exchange,
                        )
                    )

                    logger.debug(
                        f"{unix_to_iso8601(timestamp)} : "
                        f"List of candidate orders updated with "
                        f"long order for pair {pair} on {exchange} "
                        f"at price {latest_value_from_candle} ; "
                        f"Timestamp delta : {timestamp - ts} milliseconds"
                    )

                elif (
                    latest_value_from_candle <= self.entry_targets[pair].price
                ):  # Price in action territory
                    self.candidate_orders.append(
                        Order(
                            pair=pair,
                            direction=OrderDirection.SHORT,
                            price=latest_value_from_candle,
                            qty=self.entry_targets[pair].qty,
                            type=self.params.order_type,
                            time_in_force=self.params.time_in_force,
                            exchange=exchange,
                        )
                    )

                    logger.debug(
                        f"{unix_to_iso8601(timestamp)} : "
                        f"List of candidate orders updated with "
                        f"short order for pair {pair} on {exchange} "
                        f"at price {latest_value_from_candle} ; "
                        f"Timestamp delta : {timestamp - ts} milliseconds"
                    )

    @abstractmethod
    def _select_new_orders(self) -> List[Order]:
        """
        Select which candidate orders to execute.

        This method should be implemented by subclasses to determine
        which candidate orders should be executed based on strategy
        rules and current market conditions.

        Returns
        -------
            List of orders selected for execution.
        """
        pass
