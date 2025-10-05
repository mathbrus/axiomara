from typing import Dict

from deepalpharesearch.trading.utils import generate_random_id, split_pair


class Position:
    """Represents a position in the portfolio.

    Handles the P&L of a position.

    Attributes
    ----------
        id: The id of the position.
        exchange: The exchange of the position.
        pair: The pair of the position.
        base_asset: The base asset symbol of the position.
        quote_asset: The quote asset symbol of the position.
        avg_price: The average price of the position expressed in the quote asset.
        realised_pnl: The realised PNL of the position.

    Properties
    ----------
        qty: The quantity of the position.
        is_closed: The closed status of the position.

    """

    def __init__(self, exchange: str, pair: str, qty: float, price: float = 1.0):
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
        base_asset, quote_asset = split_pair(pair)
        self.base_asset = base_asset
        self.quote_asset = quote_asset

        self._deltas_list = [qty]
        self.avg_price = price

        self.realised_pnl = 0.0

    def apply_delta(self, delta: float, price: float):
        """Apply a delta to the position."""
        if delta < 0:
            self.realised_pnl += delta * (price - self.avg_price)
        else:
            self.avg_price = (self.avg_price * self.quantity + price * delta) / (
                self.quantity + delta
            )

        self._deltas_list.append(delta)

    def get_unrealised_pnl(self, market_prices: Dict[str, float]):
        """Get the unrealised PNL of the position."""
        unrealised_pnl = self.quantity * (
            market_prices[self.base_asset] - self.avg_price
        )
        return unrealised_pnl

    @property
    def qty(self):
        """Get the quantity of the position."""
        return sum(self._deltas_list)

    @property
    def is_closed(self):
        """Get the closed status of the position."""
        return self.quantity < 0.00000001  # Avoid floating point errors