from deepalpharesearch.trading.enums import OrderDirection, OrderTIF, OrderType
from deepalpharesearch.trading.order import Order


class Signal:
    """Represents a trading signal.

    This class handles the generation of trading signals for the strategy.
    """

    def __init__(
        self,
        pair: str,
        direction: OrderDirection,
        qty: float,
        exchange: str,
        price: float = None,
        order_creation_ts: int = None,
        order_time_in_force: OrderTIF = OrderTIF.GTC,
        order_type: OrderType = OrderType.MARKET,
    ):
        """Initialize a trading signal.

        Args:
        ----
            pair: The trading pair.
            direction: The direction of the signal.
            price: The desired price. If not provided, the order must be a market order.
            qty: The desired quantity.
            exchange: The exchange of the signal.
            order_creation_ts: The creation timestamp for the order.
                If not provided, the current time is used.
            order_time_in_force: The time in force for the order.
                If not provided, GTC is used.
            order_type: The type of the order.
                If not provided, the order is a MARKET order.

        """
        self.pair = pair
        self.direction = direction
        self.price = price
        self.qty = qty
        self.exchange = exchange
        self.order_creation_ts = order_creation_ts
        self.order_time_in_force = order_time_in_force
        self.order_type = order_type

    def to_order(self) -> Order:
        """Convert the signal to an order."""
        return Order(
            pair=self.pair,
            direction=self.direction,
            price=self.price,
            qty=self.qty,
            exchange=self.exchange,
            time_in_force=self.order_time_in_force,
            order_type=self.order_type,
            creation_ts=self.order_creation_ts,
        )
