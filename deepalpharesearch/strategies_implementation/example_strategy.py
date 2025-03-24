import logging

from typing import Dict

from deepalpharesearch.data.types import InMemoryOHLCVData
from deepalpharesearch.trading.order import OrderDirection
from deepalpharesearch.trading.target import Target
from deepalpharesearch.strategy.strategy import Strategy


logger = logging.getLogger(__name__)


class ExampleStrategy(Strategy):
    def __init__(self, strategy_config: Dict):
        super().__init__(strategy_config)

    def update_context(self, data:InMemoryOHLCVData):
        self.data = data
        logger.debug(f"Strategy data context updated.")

    def update_targets(self):

        # Simple trend following strategy : if price is higher than 100 candles ago, go long, else go short
        for exchange in self.exchanges:
            for pair in self.pairs:
                timestamp, target_value = self.data.get_value_from_candle(exchange, pair, self.candle_focus, index = -10)
                self.entry_targets[pair] = Target(target_value, 1., timestamp)
                self.exit_targets[pair] = Target(target_value, 1., timestamp)

        logger.debug(f"Strategy targets updated.")


    def select_new_orders(self):

        logger.info(f"Selecting new orders out of the list of candidates...")

        # We ensure that we do not have more than once open order per pair, and keep only the most profitable one

        for pair in self.pairs:

            candidate_orders = [order for order in self.candidate_orders if order.pair == pair]

            if len(candidate_orders) > 1:

                # Keep only the most profitable order
                order_to_keep = max(
                    candidate_orders, 
                    key=lambda x: self.entry_targets[pair].price - x.order_price if x.direction == OrderDirection.LONG 
                    else x.order_price - self.entry_targets[pair].price
                )
               
            else:
                order_to_keep = candidate_orders[0]

            self.orderbook.add_order(order_to_keep)

        logger.info(f"Orderbook updated with new orders : {self.orderbook.list_orders()}")

