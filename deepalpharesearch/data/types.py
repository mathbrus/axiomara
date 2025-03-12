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
    def __init__(self):
        # Top-level dictionary of dictionaries of dictionaries
        self.data = NestedDict(level=3)
        
    def __getitem__(self, key):
        return self.data[key]
    
    def __setitem__(self, key, value):
        self.data[key] = value
        
    def __repr__(self):
        return repr(self.data)
    
    def get(self, key, default=None):
        return self.data.get(key, default)
    
    def exchanges(self):
        return self.data.keys()
    
    def pairs(self, exchange):
        return self.data.get(exchange).keys()
    
    def get_value_from_candle(self, exchange: str, pair: str, candle_focus: CandleFocus, index: int = -1) -> float:
        return self.data.get(exchange).get(pair)[candle_focus].iloc[index]
    
    def mask(self, index_to: int):
        masked_ohlcv_data = InMemoryOHLCVData()
        for exchange in self.exchanges:
            for pair in self.pairs:
                masked_ohlcv_data[exchange][pair] = self.data[exchange][pair].iloc[:index_to]


