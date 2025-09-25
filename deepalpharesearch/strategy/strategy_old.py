"""Core strategy implementation module.

This module provides the base classes and interfaces for implementing trading strategies
in the DeepAlphaResearch framework. It defines the abstract base class that all trading
strategies must inherit from and implements common functionality for order generation
and management.
"""

import logging

from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import ClassVar, List, Type, Dict

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.enums import OrderDirection, CandleFocus
from deepalpharesearch.trading.exceptions import BacktestingCycleStopSignal
from deepalpharesearch.trading.order import Order, OrderType, OrderTIF
from deepalpharesearch.utils import unix_to_iso8601


class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support. It provides default values for
    optional parameters and enforces type validation through Pydantic.

    Attributes
    ----------
        candle_focus: Which candle value to use for signals.
            Defaults to 'close'.
        order_type: Type of orders to place.
            Defaults to 'limit'.
        time_in_force: Time-in-force setting for orders.
            Defaults to 'gtc' (Good Till Cancelled).

    """

    # Required parameters for all strategies

    # Optional parameters with defaults
    candle_focus: str = Field(
        CandleFocus.CLOSE.value, description="Which candle value to use for signals"
    )
    order_type: OrderType = Field(OrderType.LIMIT, description="Order type to use")
    time_in_force: OrderTIF = Field(
        OrderTIF.GTC, description="Time-in-force for orders"
    )


class Strategy(ABC):
    """Base class for all trading strategies.

    This class provides the core functionality and interface that all
    trading strategies must implement. It handles the main strategy
    execution flow, including context updates, target calculations,
    and order generation.

    Attributes
    ----------
        parameters_model: Class variable specifying the strategy's parameter
            model type. Each subclass should override this with its own
            parameter model.
        params: Strategy-specific parameters.
        exchange_pairs: Dictionary of exchange and pair names to trade.
        data: Market data for the strategy.
        candidate_orders: List of potential orders to be executed.
        entry_targets: Entry price and quantity targets per pair.
        exit_targets: Exit price and quantity targets per pair.

    """

    # Class variable to specify the strategy's parameter model type
    # Each subclass should override this with its own parameter model
    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters

    version: str = None
    description: str = None

    # TODO : in the future handle the exchanges and pairs as strategy parameters
    def __init__(self, exchange_pairs: Dict[str, str], **kwargs):
        """Initialize the strategy with configuration parameters.

        Args:
        ----
            exchange_pairs: Dictionary of exchange and pair names to trade.
            **kwargs: Additional keyword arguments for strategy parameters.

        Attributes:
        ----------
            logger: The logger for the strategy.
            description: The description of the strategy.
            exchange_pairs: Dictionary of exchange and pair names to trade.
            params: Strategy-specific parameters.
            data: Market data for the strategy.
            candidate_orders: List of potential orders to be executed.
            entry_targets: Attribute for entry prices and quantity targets per pair.
            exit_targets: Attribute for exit prices and quantity targets per pair.

        Note:
        ----
            The strategy parameters are validated using the specific
            parameter model defined by the strategy subclass.

        """
        self.logger = logging.getLogger(__name__)

        self.exchange_pairs = exchange_pairs

        # Validate parameters using the specific model for this strategy
        self.params = self.parameters_model(**kwargs)

        self.data = None

        self.candidate_orders = []

        self.entry_targets = {}
        self.exit_targets = {}

    def run(self, data: MultiLevelMarketData, timestamp: int) -> List[Order]:
        """Run one iteration of the strategy.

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
        try:
            self._update_context(data)
            self._update_targets()
        except BacktestingCycleStopSignal:
            return []
        self._identify_candidate_orders(timestamp)
        new_orders = self._select_new_orders()

        return new_orders

    @abstractmethod
    def _update_context(self, data: MultiLevelMarketData) -> None:
        """Update the strategy's internal context with new market data.

        This method should be implemented by subclasses to update any
        strategy-specific state based on the new market data.

        Args:
        ----
            data: Current market data.

        """
        pass

    @abstractmethod
    def _update_targets(self) -> None:
        """Update entry and exit targets based on current market conditions.

        This method should be implemented by subclasses to calculate and update the
        strategy's entry and exit targets for each trading pair.
        """
        pass

    def _identify_candidate_orders(self, timestamp: int) -> None:
        """Identify potential orders based on current market prices and targets.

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
        for exchange, pair in self.exchange_pairs.items():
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

                self.logger.debug(
                    f"{unix_to_iso8601(timestamp)} : "
                    f"New long order for pair {pair} on {exchange} "
                    f"at price {latest_value_from_candle} ; "
                    f"Entry target : {self.entry_targets[pair].price} ; "
                    f"Timestamp delta : {timestamp - ts} milliseconds"
                )

            elif (
                latest_value_from_candle <= self.exit_targets[pair].price
            ):  # Price in action territory
                self.candidate_orders.append(
                    Order(
                        pair=pair,
                        direction=OrderDirection.SHORT,
                        price=latest_value_from_candle,
                        qty=self.exit_targets[pair].qty,
                        type=self.params.order_type,
                        time_in_force=self.params.time_in_force,
                        exchange=exchange,
                    )
                )

                self.logger.debug(
                    f"{unix_to_iso8601(timestamp)} : "
                    f"New short order for pair {pair} on {exchange} "
                    f"at price {latest_value_from_candle} ; "
                    f"Exit target : {self.exit_targets[pair].price} ; "
                    f"Timestamp delta : {timestamp - ts} milliseconds"
                )

    @abstractmethod
    def _select_new_orders(self) -> List[Order]:
        """Select which candidate orders to execute.

        This method should be implemented by subclasses to determine
        which candidate orders should be executed based on strategy
        rules and current market conditions.

        Returns
        -------
            List of orders selected for execution.

        """
        pass
