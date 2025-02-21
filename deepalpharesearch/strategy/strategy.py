from abc import ABC, abstractmethod
from typing import Dict

import pandas as pd

from deepalpharesearch.trading.order import Order, OrderType, OrderTIF
from deepalpharesearch.trading.enums import CandleFocus, OrderDirection

DEFAULT_CANDLE_FOCUS = CandleFocus.CLOSE.value
DEFAULT_ORDER_TYPE = OrderType.LIMIT
DEFAULT_TIME_IN_FORCE = OrderTIF.GTC
DEFAULT_EXCHANGE_LIST = ['binance']
DEFAULT_PAIRS_LIST = ['BTC/USDT']
DEFAULT_INITIAL_INVESTMENT = 1.

class Strategy(ABC):
    """
    Interface for strategies.
    """
    def __init__(self):

        # Default values
        self.candle_focus = DEFAULT_CANDLE_FOCUS
        self.order_type = DEFAULT_ORDER_TYPE
        self.time_in_force = DEFAULT_TIME_IN_FORCE
        self.exchanges = DEFAULT_EXCHANGE_LIST
        self.pairs = DEFAULT_PAIRS_LIST
        self.initial_investment = DEFAULT_INITIAL_INVESTMENT

        # Will be obtained when calling the give_context() method
        self.data = None

        self.entry_targets = {}
        self.exit_targets = {}

    @abstractmethod
    def update_context(self, data:Dict[str, pd.DataFrame]):
        pass

    @abstractmethod
    def update_targets(self):
        pass

    def update_orderbook(self, latest_candles: dict) -> dict:
        orderbook = []
        for pair in latest_candles.keys():
            if latest_candles[pair][self.candle_focus] >= self.entry_targets[pair][0]:  # Price in action territory
                orderbook.append(
                    Order(
                        pair=pair,
                        direction=OrderDirection.LONG,
                        qty=self.entry_targets[pair][1],
                        type=self.order_type,
                        time_in_force=self.time_in_force,
                        exchange=self.exchange
                        )
                    )
            if latest_candles[pair][self.candle_focus] <= self.entry_targets[pair][0]:  # Price in action territory
               orderbook.append(
                    Order(
                        pair=pair,
                        direction=OrderDirection.SHORT,
                        qty=self.entry_targets[pair][1],
                        type=self.order_type,
                        time_in_force=self.time_in_force,
                        exchange=self.exchange
                        )
                    )
            return orderbook
