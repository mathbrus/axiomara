from abc import ABC, abstractmethod
import logging
from typing import Dict

from deepalpharesearch.data.types import InMemoryOHLCVData
from deepalpharesearch.trading.order import Order, OrderType, OrderTIF
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.enums import CandleFocus, OrderDirection
from deepalpharesearch.utils import unix_to_iso8601

DEFAULT_CANDLE_FOCUS = CandleFocus.CLOSE.value
DEFAULT_ORDER_TYPE = OrderType.LIMIT
DEFAULT_TIME_IN_FORCE = OrderTIF.GTC


logger = logging.getLogger(__name__)


class Strategy(ABC):
    """
    Interface for strategies.
    """
    def __init__(self, strategy_config: Dict):

        # Default values
        self.candle_focus = DEFAULT_CANDLE_FOCUS
        self.order_type = DEFAULT_ORDER_TYPE
        self.time_in_force = DEFAULT_TIME_IN_FORCE
        self.exchanges = strategy_config.get('trading').get('exchanges')
        self.pairs = strategy_config.get('trading').get('pairs')
        self.initial_investment = strategy_config.get('initial_investment')

        # Will be obtained when calling the update_context() method
        self.data = None

        self.orderbook = Orderbook()
        self.candidate_orders = []

        self.entry_targets = {}
        self.exit_targets = {}

    @abstractmethod
    def update_context(self, data:InMemoryOHLCVData):
        pass

    @abstractmethod
    def update_targets(self):
        pass

    def identify_candidate_orders(self, timestamp: int) -> dict:
        """
        Identify all candidate orders based on target prices.
        """

        for exchange in self.exchanges:
            for pair in self.pairs:
                ts, latest_value_from_candle = self.data.get_value_from_candle(exchange, pair, self.candle_focus, index = -1)
                if latest_value_from_candle >= self.entry_targets[pair].price:  # Price in action territory
                    self.candidate_orders.append(
                        Order(
                            pair=pair,
                            direction=OrderDirection.LONG,
                            price=latest_value_from_candle,
                            qty=self.entry_targets[pair].qty,
                            type=self.order_type,
                            time_in_force=self.time_in_force,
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
                            type=self.order_type,
                            time_in_force=self.time_in_force,
                            exchange=exchange
                            )
                        )
                
                    logger.debug(
                        f"""{unix_to_iso8601(timestamp)} : List of candidate orders updated with short order for pair {pair} on {exchange} at price {latest_value_from_candle} ; 
                        Timestamp delta : {timestamp - ts} milliseconds"""
                    )

    
    @abstractmethod
    def select_new_orders(self):
        """
        Select the orders from the list of candidate orders that will be added to the orderbook.
        """
        pass
    
    def execute_orderbook(self):
        """
        Execute all orders in the orderbook.
        """

        # TODO

        self.orderbook = Orderbook()
        logger.info("Orderbook cleared.")
