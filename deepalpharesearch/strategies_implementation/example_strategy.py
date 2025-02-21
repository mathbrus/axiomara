from typing import Dict

import pandas as pd

from deepalpharesearch.strategy.strategy import Strategy

class ExampleStrategy(Strategy):
    def __init__(self):
        super().__init__()

    def update_context(self, data:Dict[str, pd.DataFrame]):
        self.data = data

    def update_targets(self):
        print(self.data)
        if self.data[self.candle_focus].iloc[-1] > self.data[self.candle_focus].iloc[-100]:
            self.entry_targets['BTC/USDT'] = (self.data[self.candle_focus].iloc[-1], 1)
            print(f'Update my target as {self.data[self.candle_focus].iloc[-1]} is larger than {self.data[self.candle_focus].iloc[-100]}')

