class Target:
    """
    Represents a trading target with price, quantity, and timestamp.

    This class is used to define trading targets for order execution,
    containing the target price, quantity, and the timestamp when the
    target should be reached. It is primarily used by strategies to
    specify entry and exit points for trades.

    Attributes
    ----------
        price (float): Target price for the trade.
        qty (float): Quantity to trade at the target price.
        timestamp (int): Unix timestamp in milliseconds when the target
            should be reached.
    """

    def __init__(self, price: float, qty: float, timestamp: int):
        """
        Initialize a trading target.

        Args:
        ----
            price (float): Target price for the trade.
            qty (float): Quantity to trade at the target price.
            timestamp (int): Unix timestamp in milliseconds when the
                target should be reached.

        Note:
        ----
            The timestamp is used to track when the target was created
            and can be used for time-based analysis of target execution.
        """
        self.price = price
        self.qty = qty
        self.timestamp = timestamp
