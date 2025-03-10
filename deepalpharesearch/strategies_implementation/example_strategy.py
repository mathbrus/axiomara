import logging

from typing import Dict

import pandas as pd

from deepalpharesearch.strategy.strategy import Strategy


logger = logging.getLogger(__name__)


class ExampleStrategy(Strategy):
    def __init__(self):
        super().__init__()

    def update_context(self, data:Dict[str, pd.DataFrame]):
        logger.debug(f"Data context updated.")
        self.data = data

    def update_targets(self):
        # TODO : move this logic to the orderbook updater, here the target should just be the previous price
        for pair in self.pairs:
            if self.data[self.candle_focus].iloc[-1] > self.data[self.candle_focus].iloc[-100]:
                self.entry_targets[pair] = (self.data[self.candle_focus].iloc[-1], 1)
                logger.info(f'Updated entry target as {self.data[self.candle_focus].iloc[-1]} is larger than {self.data[self.candle_focus].iloc[-100]}')
            elif self.data[self.candle_focus].iloc[-1] < self.data[self.candle_focus].iloc[-100]:
                self.exit_targets[pair] = (self.data[self.candle_focus].iloc[-1], 1)
                logger.info(f'Updated exit target as {self.data[self.candle_focus].iloc[-1]} is smaller than {self.data[self.candle_focus].iloc[-100]}')

