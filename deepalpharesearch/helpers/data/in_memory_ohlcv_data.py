import logging
from collections import defaultdict
from typing import List, Tuple, Dict

import pandas as pd

from deepalpharesearch.trading.enums import CandleFocus
from deepalpharesearch.trading.utils import split_pair


logger = logging.getLogger(__name__)


class NestedDict(defaultdict):
    """
    A nested defaultdict implementation for multi-level data storage.

    This class extends defaultdict to support multiple levels of nesting,
    making it suitable for storing hierarchical data structures. It's
    particularly useful for organizing market data by exchange and pair.

    Attributes
    ----------
        level: Number of nesting levels in the dictionary.
            Defaults to 3 for exchange/pair/data organization.
    """

    def __init__(self, level: int = 3):
        """
        Initialize a nested defaultdict.

        Args:
        ----
            level: Number of nesting levels. Defaults to 3.

        Note:
        ----
            The level parameter determines how deep the dictionary nesting
            goes. Each level creates a new defaultdict of the next level.
        """
        # Recursively create nested defaultdicts up to the specified level
        super().__init__(NestedDict if level > 1 else dict)
        self.level = level

    def __repr__(self):
        # Custom representation for better readability
        return dict(self).__repr__()


class InMemoryOHLCVData:
    """
    A class for managing OHLCV data in memory.

    This class provides methods for storing, retrieving, and manipulating
    OHLCV (Open, High, Low, Close, Volume) data for multiple exchanges
    and trading pairs. It uses a nested dictionary structure for efficient
    data access and organization.

    Attributes
    ----------
        data: Nested dictionary storing OHLCV data organized by exchange and pair.
        exchanges: List of exchange names being tracked.
        pairs: List of trading pairs being tracked.
    """

    def __init__(self, exchanges: List[str], pairs: List[str]):
        """
        Initialize the OHLCV data storage.

        Args:
        ----
            exchanges: List of exchange names to track.
            pairs: List of trading pairs to track.

        Note:
        ----
            The data structure is initialized as a three-level nested
            dictionary: exchange -> pair -> OHLCV data.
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
        """
        Insert OHLCV data for a specific exchange and pair.

        Args:
        ----
            exchange: Name of the exchange.
            pair: Trading pair.
            ohlcv_data: DataFrame containing the OHLCV data with columns:
                timestamp, open, high, low, close, volume.

        Note:
        ----
            The data is automatically sorted by timestamp to ensure
            chronological order.
        """
        self.data[exchange][pair] = ohlcv_data.sort_values("timestamp")

    def get_value_from_candle(
        self, exchange: str, pair: str, candle_focus: CandleFocus, index: int = -1
    ) -> Tuple[int, float]:
        """
        Get a specific value from a candle at the specified index.

        Args:
        ----
            exchange: Name of the exchange.
            pair: Trading pair.
            candle_focus: Type of candle value to retrieve (open, high, low,
                close, or volume).
            index: Index of the candle to retrieve. Defaults to -1 (latest candle).

        Returns:
        -------
            A tuple containing:
                - timestamp: The timestamp of the candle
                - value: The requested candle value

        Raises:
        ------
            KeyError: If the exchange or pair is not found in the data.
            IndexError: If the specified index is out of range.
        """
        return_tuple = (
            self.data.get(exchange).get(pair)["timestamp"].iloc[index],
            self.data.get(exchange).get(pair)[candle_focus].iloc[index],
        )
        return return_tuple

    def mask(self, timestamp_to: int) -> "InMemoryOHLCVData":
        """
        Create a masked version of the data up to a specific timestamp.

        This method creates a new instance containing only data up to
        the specified timestamp, effectively creating a historical view
        of the data at that point in time.

        Args:
        ----
            timestamp_to: The timestamp to mask data up to.

        Returns:
        -------
            A new instance with only data up to the specified timestamp.

        Note:
        ----
            If the specified timestamp is beyond the latest available
            data, a warning is logged and the latest available data is used.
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
        """
        Get current market prices in USDT.

        This method retrieves the latest closing prices for all tracked
        pairs that are quoted in USDT, creating a price reference
        dictionary.

        Returns:
        -------
            A dictionary mapping symbols to their latest USDT prices.
            USDT is always included with a value of 1.0.

        Note:
        ----
            Only pairs with USDT as the quote currency are included
            in the returned dictionary.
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
