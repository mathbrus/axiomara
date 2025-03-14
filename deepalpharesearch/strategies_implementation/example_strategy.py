import logging

from typing import Dict

import pandas as pd

from deepalpharesearch.data.types import InMemoryOHLCVData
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
                target_value = self.data.get_value_from_candle(exchange, pair, self.candle_focus, index = -100)
                self.entry_targets[pair] = (target_value, 1)
                self.exit_targets[pair] = (target_value, 1)

        logger.debug(f"Strategy targets updated.")

