import logging
from collections import defaultdict
from typing import List, Tuple, Dict

import pandas as pd

from trading.enums import CandleFocus
from trading.utils import split_pair


logger = logging.getLogger(__name__)


class NestedDict(defaultdict):
    """A nested defaultdict implementation for multi-level data storage.

    This class extends defaultdict to support multiple levels of nesting,
    making it suitable for storing hierarchical data structures.
    """

    def __init__(self, level: int = 3):
        """Initialize a nested defaultdict.

        Args:
        ----
            level: Number of nesting levels. Defaults to 3.

        """
        # Recursively create nested defaultdicts up to the specified level
        super().__init__(NestedDict if level > 1 else dict)
        self.level = level

    def __repr__(self):
        # Custom representation for better readability
        return dict(self).__repr__()


class InMemoryOHLCVData:
    """A class for managing OHLCV data in memory.

    This class provides methods for storing, retrieving, and manipulating
    OHLCV data for multiple exchanges and trading pairs.
    """

    def __init__(self, exchanges: List[str], pairs: List[str]):
        """Initialize the OHLCV data storage.

        Args:
        ----
            exchanges: List of exchange names to track.
            pairs: List of trading pairs to track.

        """
        # Top-level dictionary of dictionaries of dictionaries
        self.data = NestedDict(level=3)
        self.exchanges = exchanges
        self.pairs = pairs

    def __repr__(self):
        return repr(self.data)

    def __getitem__(self, key):
        return self.data[key]

    def insert(self, exchange: str, pair: str, ohlcv_data: pd.DataFrame) -> None:
        """Insert OHLCV data for a specific exchange and pair.

        Args:
        ----
            exchange: Name of the exchange.
            pair: Trading pair.
            ohlcv_data: DataFrame containing the OHLCV data.

        """
        self.data[exchange][pair] = ohlcv_data.sort_values("timestamp")

    def get_value_from_candle(
        self, exchange: str, pair: str, candle_focus: CandleFocus, index: int = -1
    ) -> Tuple[int, float]:
        """Get a specific value from a candle at the specified index.

        Args:
        ----
            exchange: Name of the exchange.
            pair: Trading pair.
            candle_focus: Type of candle value to retrieve (open, high, ...).
            index: Index of the candle to retrieve. Defaults to -1 (latest).

        Returns:
        -------
            Tuple[int, float]: A tuple containing the timestamp and the requested value.

        """
        return_tuple = (
            self.data.get(exchange).get(pair)["timestamp"].iloc[index],
            self.data.get(exchange).get(pair)[candle_focus].iloc[index],
        )
        return return_tuple

    def mask(self, timestamp_to: int):
        """Create a masked version of the data up to a specific timestamp.

        Args:
        ----
            timestamp_to: The timestamp to mask data up to.

        Returns:
        -------
            InMemoryOHLCVData: A new instance with only data up to specified timestamp.

        """
        masked_ohlcv_data = InMemoryOHLCVData(
            exchanges=self.exchanges, pairs=self.pairs
        )
        for exchange in self.exchanges:
            for pair in self.pairs:
                if (
                    timestamp_to
                    > self.data.get(exchange).get(pair)["timestamp"].iloc[-1]
                ):
                    logger.warning(
                        f"Tried to retrieve data up to timestamp {timestamp_to}, "
                        f"which is beyond the latest "
                        f"({self.data.get(exchange).get(pair)['timestamp'].iloc[-1]})."
                    )
                masked_data = self.data.get(exchange).get(pair)[
                    self.data.get(exchange).get(pair)["timestamp"] <= timestamp_to
                ]
                masked_ohlcv_data.insert(exchange, pair, masked_data)

        return masked_ohlcv_data

    def get_market_prices(self) -> Dict[str, float]:
        """Get USDT market prices using latest known prices.

        Returns
        -------
            Dict[str, float]: A dictionary mapping symbols to their latest USDT prices.

        """
        market_prices = {"USDT": 1.0}  # USDT is always 1.0
        # Iterate through all exchanges and pairs to get the latest prices
        for exchange in self.exchanges:
            for pair in self.pairs:
                debit_symbol, credit_symbol = split_pair(pair)
                if credit_symbol == "USDT":
                    market_prices[debit_symbol] = (
                        self.data.get(exchange).get(pair)["close"].iloc[-1]
                    )

        return market_prices
