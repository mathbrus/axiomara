import pandas as pd

from deepalpharesearch.trading.enums import CandleFocus

from collections import defaultdict

class NestedDict(defaultdict):
    def __init__(self, level=3):
        # Recursively create nested defaultdicts up to the specified level
        super().__init__(NestedDict if level > 1 else dict)
        self.level = level
    
    def __repr__(self):
        # Custom representation for better readability
        return dict(self).__repr__()

class InMemoryOHLCVData:
    def __init__(self, exchanges: list, pairs: list):
        # Top-level dictionary of dictionaries of dictionaries
        self.data = NestedDict(level=3)
        self.exchanges = exchanges
        self.pairs = pairs
        
    def __repr__(self):
        return repr(self.data)
    
    def __getitem__(self, key):
        return self.data[key]

    def insert(self, exchange: str, pair: str, ohlcv_data: pd.DataFrame):
        self.data[exchange][pair]['data'] = ohlcv_data
        self.data[exchange][pair]['number_of_candles'] = ohlcv_data.shape[0]
    
    def get_value_from_candle(self, exchange: str, pair: str, candle_focus: CandleFocus, index: int = -1) -> float:
        return self.data.get(exchange).get(pair).get('data')[candle_focus].iloc[index]
    
    def mask(self, index_to: int):
        masked_ohlcv_data = InMemoryOHLCVData(exchanges=self.exchanges, pairs=self.pairs)
        for exchange in self.exchanges:
            for pair in self.pairs:
                if index_to > self.data.get(exchange).get(pair).get('number_of_candles'):
                    raise IndexError(f"Masking index {index_to} is greater than the number of candles in the dataset for exchange {exchange} and pair {pair}.")
                masked_ohlcv_data.insert(exchange, pair, self.data.get(exchange).get(pair).get('data').iloc[:index_to])

        return masked_ohlcv_data

