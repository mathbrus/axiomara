import uuid
from datetime import datetime

from trading.exceptions import OrderError
from trading.enums import OrderDirection, OrderStatus, OrderTIF, OrderType
from trading.utils import split_pair


class Order:
    """Represents a trading order in the system.

    This class handles order creation, status management, and execution
    tracking for trading operations.
    """

    def __init__(
        self,
        pair: str,
        direction: OrderDirection,
        price: float,
        qty: float,
        type: OrderType,
        time_in_force: OrderTIF,
        exchange: str,
    ):
        """Initialize a new order.

        Args:
        ----
            pair: Trading pair symbol.
            direction: Order direction (LONG/SHORT).
            price: Order price.
            qty: Order quantity.
            type: Order type (LIMIT/MARKET).
            time_in_force: Time in force setting.
            exchange: Exchange name.

        """
        self.pair = pair
        self.direction = direction
        self.qty = qty  # Quantity of the first symbol of the pair that we want to buy
        self.type = type
        self.time_in_force = time_in_force
        self.exchange = exchange
        self.order_id = uuid.uuid4().hex  # 32-character hexadecimal string

        # Price in terms of the second symbol of the pair that we want at submit-time
        self.order_price = price
        self.filled_price = (
            None  # Actual price in terms of the second symbol at trade-time
        )

        self.status = OrderStatus.PENDING
        self.previous_status = None

        self.debit_symbol, self.credit_symbol = split_pair(self.pair)

        self.fee = None

        self.termination_ts = None

    def __repr__(self):
        return (
            f"{self.direction} {self.qty} {self.pair} at {self.order_price} "
            f"on {self.exchange} - {self.status}"
        )

    def _change_status(self, new_status: OrderStatus) -> None:
        """Change the status of the order.

        Args:
        ----
            new_status: The new status to set.

        Raises:
        ------
            OrderError: If the status change is not allowed based on the current status.

        """
        if new_status == OrderStatus.CANCELED and self.status not in [
            OrderStatus.SUBMITTED,
            OrderStatus.PENDING,
        ]:
            raise OrderError(
                "Cannot cancel an order that is not in SUBMITTED or PENDING status."
            )
        elif new_status == OrderStatus.SUBMITTED and self.status != OrderStatus.PENDING:
            raise OrderError("Cannot submit an order that is not in PENDING status.")
        elif new_status == OrderStatus.FILLED and self.status != OrderStatus.SUBMITTED:
            raise OrderError(
                "Cannot mark an order as filled that is not in SUBMITTED status."
            )
        else:
            self.previous_status = self.status
            self.status = new_status

    def submit(self) -> None:
        """Submits the order to the exchange."""
        self._change_status(OrderStatus.SUBMITTED)

    def cancel(self, timestamp: int = None) -> None:
        """Cancel the order.

        Args:
        ----
            timestamp: Unix timestamp when the order was cancelled.

        """
        self._change_status(OrderStatus.CANCELED)
        if timestamp:
            self.termination_ts = timestamp
        else:
            self.termination_ts = datetime.now()

    def mark_as_filled(
        self, filled_price: float, fee: float, timestamp: int = None
    ) -> None:
        """Mark the order as filled.

        Args:
        ----
            filled_price: The actual execution price at which the order was filled.
            fee: Trading fee.
            timestamp: Unix timestamp when the order was filled.

        """
        self.filled_price = filled_price
        self.fee = fee
        self._change_status(OrderStatus.FILLED)
        if timestamp:
            self.termination_ts = timestamp
        else:
            self.termination_ts = datetime.now()
