from deepalpharesearch.trading.enums import OrderDirection
from deepalpharesearch.trading.order import Order


class Signal:
    """Represents a trading signal.

    This class handles the generation of trading signals for the strategy.
    """

    def __init__(
        self, 
        pair: str, 
        direction: OrderDirection, 
        price: float, 
        qty: float,
        exchange: str
        ):
        """Initialize a trading signal.

        Args:
        ----
            pair: The trading pair.
            direction: The direction of the signal.
            price: The desired price.
            qty: The desired quantity.
            exchange: The exchange of the signal.
        """
        self.pair = pair
        self.direction = direction
        self.price = price
        self.qty = qty
        self.exchange = exchange

    def to_order(self) -> Order:
        """Convert the signal to an order."""
        return Order(
            pair=self.pair,
            direction=self.direction,
            price=self.price,
            qty=self.qty,
            exchange=self.exchange
        )