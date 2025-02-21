from typing import Dict

import pandas as pd

from deepalpharesearch.strategy.strategy import Strategy

class ExampleStrategy(Strategy):
    def __init__(self):
        super().__init__()

    def update_context(self, data:Dict[str, pd.DataFrame]):
        self.data = data

    def update_targets(self):
        for pair in self.data['binance'].keys():
            if self.data[pair][self.candle_focus].iloc[-1] > self.data[pair][self.candle_focus].iloc[-5]:
                self.entry_targets[pair] = (self.data[pair][self.candle_focus].iloc[-1], 1)
                print(f'Update my target as {self.data[pair][self.candle_focus].iloc[-1]} is larger than {self.data[pair][self.candle_focus].iloc[-5]}')

