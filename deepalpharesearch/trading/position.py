from typing import Dict


class Position:
    """Represents a position in the portfolio.

    Handles the P&L of a position.
    
    Attributes
    ----------
        exchange: The exchange of the position.
        asset: The asset of the position.
        avg_price: The average price of the position in the base currency.
        realised_pnl: The realised PNL of the position.

    Properties
    ----------
        qty: The quantity of the position.
        is_closed: The closed status of the position.

    """

    def __init__(self, exchange: str, asset: str, qty: float, price: float = 1.):
        """Initialize a position.

        Args:
        ----
            exchange: The exchange of the position.
            asset: The asset of the position.
            qty: The quantity of the position.
            price: The average price of the position, defaults to 1. for fiat currencies.
        """

        self.exchange = exchange
        self.asset = asset

        self._deltas_list = [qty]
        self.avg_price = price

        self.realised_pnl = 0.

    def apply_delta(self, delta: float, price: float = 1.):
        """Apply a delta to the position."""
        if delta < 0:
            self.realised_pnl += delta * (price - self.avg_price)
        else:
            self.avg_price = (self.avg_price * self.quantity + price * delta) / (self.quantity + delta)
        
        self._deltas_list.append(delta)

    def get_unrealised_pnl(self, market_prices: Dict[str, float]):
        """Get the unrealised PNL of the position."""

        unrealised_pnl = self.quantity * (market_prices[self.asset] - self.avg_price)
        return unrealised_pnl

    @property
    def qty(self):
        """Get the quantity of the position."""
        return sum(self._deltas_list)

    @property
    def is_closed(self):
        """Get the closed status of the position."""
        return self.quantity < 0.00000001 # Avoid floating point errors
