import logging
from collections import defaultdict
from typing import List, Tuple, Dict

import pandas as pd

from deepalpharesearch.trading.enums import CandleFocus
from deepalpharesearch.trading.utils import split_pair


logger = logging.getLogger(__name__)


class NestedDict(defaultdict):
    """A 2-level defaultdict implementation for multi-level data storage."""

    def __init__(self):
        """Initialize a 2-level defaultdict."""
        super().__init__(dict)  # second level is just a plain dict

    def __repr__(self):
        return dict(self).__repr__()


class MultiLevelMarketData:
    """A class for managing multi-level data in memory.

    This class provides methods for storing, retrieving, and manipulating
    data for multiple exchanges
    and trading pairs. It uses a nested dictionary structure for efficient
    data access and organization.

    Attributes
    ----------
        data: Nested dictionary storing market data organized by exchange and pair.
        shape: The shape of the data.
        last_timestamp: The last timestamp of the data.

    """

    def __init__(self):
        """Initialize the MultiLevelMarketData class."""
        self.data = NestedDict()
        self.shape = None
        self.last_timestamp = None

    def _get_exchange_pair_combinations(self) -> List[Tuple[str, str]]:
        """Get all exchange-pair combinations from the data.

        Returns
        -------
            A list of tuples, each containing an exchange and pair.

        """
        return [
            (exchange, pair)
            for exchange in self.data.keys()
            for pair in self.data[exchange].keys()
        ]

    def insert(self, exchange: str, pair: str, market_data: pd.DataFrame) -> None:
        """Insert market data for a specific exchange and pair.

        Args:
        ----
            exchange: Name of the exchange.
            pair: Trading pair.
            market_data: DataFrame containing the market data candles with columns:
                timestamp, open, high, low, close, volume.

        Note:
        ----
            The data is automatically sorted by timestamp to ensure
            chronological order.

        """
        self.data[exchange][pair] = market_data.sort_values("timestamp")

        # We suppose the all the data is for the same period
        if self.last_timestamp is None:
            self.last_timestamp = market_data["timestamp"].iloc[-1]
        if self.shape is None:
            self.shape = market_data.shape

    def get_value_from_candle(
        self, exchange: str, pair: str, candle_focus: CandleFocus, index: int = -1
    ) -> Tuple[int, float]:
        """Get a specific value from the candle at the specified index.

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

    def mask(self, timestamp_to: int) -> "MultiLevelMarketData":
        """Create a masked version of the data, up to a specific timestamp.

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
        masked_market_data = MultiLevelMarketData()
        for exchange, pair in self._get_exchange_pair_combinations():
            if timestamp_to > self.data.get(exchange).get(pair)["timestamp"].iloc[-1]:
                logger.warning(
                    f"Tried to retrieve data up to timestamp {timestamp_to}, "
                    f"which is beyond the latest "
                    f"({self.data.get(exchange).get(pair)['timestamp'].iloc[-1]})."
                )
            masked_data = self.data.get(exchange).get(pair)[
                self.data.get(exchange).get(pair)["timestamp"] <= timestamp_to
            ]
            masked_market_data.insert(exchange, pair, masked_data)

        return masked_market_data

    def get_current_market_prices(
        self,
        portfolio_currency: str,
        index: int = -1,
    ) -> Dict[str, float]:
        """Get current market prices.

        This method retrieves the latest closing prices for all tracked
        pairs that are quoted in the portfolio currency, creating a price reference
        dictionary.

        Args:
        ----
            portfolio_currency: The portfolio currency in which the prices are expressed.
            index: Index of the candle to retrieve prices from.
                Defaults to -1 (latest candle).

        Returns:
        -------
            A dictionary mapping asset symbols to their latest prices.
            The portfolio currency is always included with a value of 1.0.

        Note:
        ----
            Only pairs with the quote currency equal to the portfolio currency are included
            in the returned dictionary.

        """
        # TODO : define behavior when pair is traded on multiple exchanges
        # And when pair is not expressed in portfolio currency

        market_prices = {
            portfolio_currency: 1.0
        }  # The portfolio currency is always 1.0
        # Iterate through all exchanges and pairs to get the latest prices
        for exchange, pair in self._get_exchange_pair_combinations():
            base_asset, quote_asset = split_pair(pair)
            if quote_asset == portfolio_currency:
                market_prices[base_asset] = (
                    self.data.get(exchange).get(pair)["close"].iloc[index]
                )

        return market_prices
