from abc import ABC, abstractmethod
import logging
from typing import Dict, List, Type, ClassVar, Optional

from pydantic import ValidationError

from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.trading.enums import CandleFocus, OrderDirection
from deepalpharesearch.trading.order import Order, OrderType, OrderTIF
from deepalpharesearch.strategy.strategy_parameters import BaseStrategyParameters
from deepalpharesearch.utils import unix_to_iso8601

DEFAULT_CANDLE_FOCUS = CandleFocus.CLOSE.value
DEFAULT_ORDER_TYPE = OrderType.LIMIT
DEFAULT_TIME_IN_FORCE = OrderTIF.GTC

logger = logging.getLogger(__name__)

class Strategy(ABC):
    """
    Interface for strategies.
    """
    # Class variable to specify the strategy's parameter model type
    # Each subclass should override this with its own parameter model
    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters
    
    def __init__(self, exchanges: List[str], pairs: List[str], **kwargs):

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
        Run one iteration with the strategy.
        """

        self._update_context(data)
        self._update_targets()
        self._identify_candidate_orders(timestamp)
        new_orders = self._select_new_orders()

        return new_orders
    
    @property
    @abstractmethod
    def name(self):
        """Name of the strategy."""
        pass

    @abstractmethod
    def _update_context(self, data: InMemoryOHLCVData) -> None:
        pass

    @abstractmethod
    def _update_targets(self) -> None:
        pass

    def _identify_candidate_orders(self, timestamp: int) -> None:
        """
        Identify all candidate orders based on target prices.
        """

        for exchange in self.exchanges:
            for pair in self.pairs:
                ts, latest_value_from_candle = self.data.get_value_from_candle(exchange, pair, self.params.candle_focus, index = -1)
                if latest_value_from_candle >= self.entry_targets[pair].price:  # Price in action territory
                    self.candidate_orders.append(
                        Order(
                            pair=pair,
                            direction=OrderDirection.LONG,
                            price=latest_value_from_candle,
                            qty=self.entry_targets[pair].qty,
                            type=self.params.order_type,
                            time_in_force=self.params.time_in_force,
                            exchange=exchange
                            )
                        )
                    
                    logger.debug(
                        f"""{unix_to_iso8601(timestamp)} : List of candidate orders updated with long order for pair {pair} on {exchange} at price {latest_value_from_candle} ; 
                        Timestamp delta : {timestamp - ts} milliseconds"""
                    )

                elif latest_value_from_candle <= self.entry_targets[pair].price:  # Price in action territory
                    self.candidate_orders.append(
                        Order(
                            pair=pair,
                            direction=OrderDirection.SHORT,
                            price=latest_value_from_candle,
                            qty=self.entry_targets[pair].qty,
                            type=self.params.order_type,
                            time_in_force=self.params.time_in_force,
                            exchange=exchange
                            )
                        )
                
                    logger.debug(
                        f"""{unix_to_iso8601(timestamp)} : List of candidate orders updated with short order for pair {pair} on {exchange} at price {latest_value_from_candle} ; 
                        Timestamp delta : {timestamp - ts} milliseconds"""
                    )

    
    @abstractmethod
    def _select_new_orders(self) -> List[Order]:
        """
        Select the orders from the list of candidate orders that will be added to the orderbook.
        """
        pass
