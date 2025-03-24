from abc import ABC, abstractmethod
import logging
from typing import Dict

from deepalpharesearch.data.types import InMemoryOHLCVData
from deepalpharesearch.trading.order import Order, OrderType, OrderTIF
from deepalpharesearch.trading.enums import CandleFocus, OrderDirection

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

        self.entry_targets = {}
        self.exit_targets = {}

    @abstractmethod
    def update_context(self, data:InMemoryOHLCVData):
        pass

    @abstractmethod
    def update_targets(self):
        pass

    def update_orderbook(self, timestamp: int) -> dict:

        # TODO : make sure we don't just blindly erase the orderbook each time
        orderbook = []

        for exchange in self.exchanges:
            for pair in self.pairs:
                ts, latest_value_from_candle = self.data.get_value_from_candle(exchange, pair, self.candle_focus, index = -1)
                if latest_value_from_candle >= self.entry_targets[pair].price:  # Price in action territory
                    orderbook.append(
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
                    
                    logger.info(
                        f"""{timestamp} : Orderbook updated with long order for pair {pair} on {exchange} at price {latest_value_from_candle} ; 
                        Timestamp delta : {timestamp - ts} milliseconds"""
                    )

                elif latest_value_from_candle <= self.entry_targets[pair].price:  # Price in action territory
                    orderbook.append(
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
                
                    logger.info(
                        f"""{timestamp} : Orderbook updated with short order for pair {pair} on {exchange} at price {latest_value_from_candle} ; 
                        Timestamp delta : {timestamp - ts} milliseconds"""
                    )
        return orderbook
