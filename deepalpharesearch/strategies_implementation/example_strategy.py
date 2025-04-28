import logging
from typing import Dict, List, ClassVar, Type

from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.strategy.strategy import Strategy
from deepalpharesearch.strategies_implementation.strategy_parameters import ExampleStrategyParameters
from deepalpharesearch.trading.order import OrderDirection, Order
from deepalpharesearch.trading.target import Target

logger = logging.getLogger(__name__)

class ExampleStrategy(Strategy):
    # Specify the parameters model for this strategy
    parameters_model: ClassVar[Type[ExampleStrategyParameters]] = ExampleStrategyParameters
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # No need to explicitly validate parameters - already done in parent

    @property
    def name(self):
        return "example_strategy"

    def _update_context(self, data: InMemoryOHLCVData) -> None:
        self.data = data
        logger.debug(f"Strategy data context updated.")

    def _update_targets(self) -> None:
        # Simple trend following strategy : if price is higher than "lookback_periods" candles ago, go long, else go short
        for exchange in self.exchanges:
            for pair in self.pairs:
                # Use the lookback parameter from the model
                timestamp, target_value = self.data.get_value_from_candle(
                    exchange, pair, self.params.candle_focus, index = -self.params.lookback_periods
                )

                self.entry_targets[pair] = Target(target_value, 1, timestamp)
                self.exit_targets[pair] = Target(target_value, 1, timestamp)

        logger.debug(f"Strategy targets updated.")

    def _select_new_orders(self) -> List[Order]:
        logger.debug(f"Selecting new orders out of the list of candidates...")

        new_orders = []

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

            new_orders.append(order_to_keep)
        
        self.candidate_orders = []

        logger.debug(f"Selected new orders : {new_orders}")

        return new_orders

