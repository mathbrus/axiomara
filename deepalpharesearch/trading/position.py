from typing import Dict

from deepalpharesearch.trading.utils import split_pair
from deepalpharesearch.utils import generate_random_id


class Position:
    """Represents a trading position in the portfolio.

    This class handles the management of trading positions including tracking
    P&L, position size, and position lifecycle. It provides methods for
    calculating realized and unrealized P&L based on current market prices.

    Attributes
    ----------
        id: Unique identifier for the position.
        exchange: The exchange where the position is held.
        pair: The trading pair for the position.
        base_asset: The base asset symbol of the position.
        quote_asset: The quote asset symbol of the position.
        avg_price: The average price of the position expressed in the quote asset.
        realised_pnl: The realized P&L of the position.

    Properties
    ----------
        qty: The quantity of the position.
        is_closed: The closed status of the position.

    """

    def __init__(self, exchange: str, pair: str, qty: float, price: float):
        """Initialize a position.

        Args:
        ----
            exchange: The exchange of the position.
            pair: The pair being traded.
            qty: The quantity of the position.
            price: The price of the position expressed in the quote asset.

        """
        self.id = generate_random_id()
        self.exchange = exchange
        self.pair = pair
        self.base_asset, self.quote_asset = split_pair(pair)

        self._deltas_list = [qty]
        self._avg_price = [price]

        self.realised_pnl = 0.0

    def apply_delta(self, delta: float, price: float):
        """Apply a delta to the position."""
        if delta < 0:
            self.realised_pnl -= delta * (price - self.avg_price)
        else:
            self._avg_price.append(
                (self.avg_price * self.qty + price * delta) / (self.qty + delta)
            )

        self._deltas_list.append(delta)

    def get_unrealized_pnl(self, market_prices: Dict[str, float]):
        """Get the unrealized PNL of the position."""
        unrealized_pnl = self.qty * (market_prices[self.base_asset] - self.avg_price)
        return unrealized_pnl

    @property
    def qty(self):
        """Get the quantity of the position."""
        return sum(self._deltas_list)

    @property
    def avg_price(self):
        """Get the average price of the position."""
        return self._avg_price[-1]

    @property
    def value(self):
        """Get the total value of the position."""
        return self.qty * self.avg_price

    @property
    def is_closed(self):
        """Get the closed status of the position."""
        return self.qty < 0.00000001  # Avoid floating point errors
