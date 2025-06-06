class Target:
    """Represents a trading target with price, quantity, and timestamp.

    This class is used to define trading targets for order execution,
    containing the target price, quantity, and the timestamp when the
    target should be reached.
    """

    def __init__(self, price: float, qty: float, timestamp: int):
        """Initialize a trading target.

        Args:
        ----
            price: Target price for the trade.
            qty: Quantity to trade at the target price.
            timestamp: Unix timestamp when the target should be reached.

        """
        self.price = price
        self.qty = qty
        self.timestamp = timestamp
