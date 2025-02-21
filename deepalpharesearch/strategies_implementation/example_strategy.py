from typing import Dict

import pandas as pd

from deepalpharesearch.strategy.strategy import Strategy

class ExampleStrategy(Strategy):
    def __init__(self):
        super().__init__()

    def give_context(self, data:Dict[str, pd.DataFrame]):
        self.data = data


    def update_targets(self):
        for pair in self.data.keys():
            if self.data[pair][self.candle_focus].iloc[-1] > self.data[pair][self.candle_focus].iloc[-5]:
                self.entry_targets[pair] = (self.data[pair][self.candle_focus].iloc[-1], 1)

