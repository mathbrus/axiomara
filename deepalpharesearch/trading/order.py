import uuid
from datetime import datetime

from trading.exceptions import OrderError
from trading.enums import OrderDirection, OrderStatus, OrderTIF, OrderType
from trading.utils import split_pair


class Order:
    """Represents a trading order in the system.

    This class handles order creation, status management, and execution
    tracking for trading operations. It maintains the order's state and
    provides methods to update it according to trading rules.

    Attributes:
        pair (str): Trading pair symbol (e.g., 'BTC/USD').
        direction (OrderDirection): Order direction (LONG/SHORT).
        qty (float): Quantity of the first symbol of the pair to trade.
        type (OrderType): Order type (LIMIT/MARKET).
        time_in_force (OrderTIF): Time in force setting.
        exchange (str): Exchange name.
        order_id (str): Unique identifier for the order.
        order_price (float): Price in terms of the second symbol at submit-time.
        filled_price (float): Actual execution price at trade-time.
        status (OrderStatus): Current status of the order.
        previous_status (OrderStatus): Previous status of the order.
        debit_symbol (str): First symbol in the trading pair.
        credit_symbol (str): Second symbol in the trading pair.
        fee (float): Trading fee for the order.
        termination_ts (int): Timestamp when the order was terminated.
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
            pair (str): Trading pair symbol (e.g., 'BTC/USD').
            direction (OrderDirection): Order direction (LONG/SHORT).
            price (float): Order price in terms of the second symbol.
            qty (float): Order quantity of the first symbol.
            type (OrderType): Order type (LIMIT/MARKET).
            time_in_force (OrderTIF): Time in force setting.
            exchange (str): Exchange name.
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

        This method enforces valid status transitions for orders:
        - CANCELED: Only from SUBMITTED or PENDING
        - SUBMITTED: Only from PENDING
        - FILLED: Only from SUBMITTED

        Args:
            new_status (OrderStatus): The new status to set.

        Raises:
            OrderError: If the status change is not allowed based on the
                current status.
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
        """Submit the order to the exchange.

        Changes the order status from PENDING to SUBMITTED.
        This represents the order being sent to the exchange.

        Raises:
            OrderError: If the order is not in PENDING status.
        """
        self._change_status(OrderStatus.SUBMITTED)

    def cancel(self, timestamp: int = None) -> None:
        """Cancel the order.

        Changes the order status to CANCELED and records the termination time.

        Args:
            timestamp (int, optional): Unix timestamp when the order was cancelled.
                If not provided, uses the current time.

        Raises:
            OrderError: If the order is not in SUBMITTED or PENDING status.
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

        Updates the order with its execution details and changes its status
        to FILLED.

        Args:
            filled_price (float): The actual execution price at which the
                order was filled.
            fee (float): Trading fee for the order.
            timestamp (int, optional): Unix timestamp when the order was filled.
                If not provided, uses the current time.

        Raises:
            OrderError: If the order is not in SUBMITTED status.
        """
        self.filled_price = filled_price
        self.fee = fee
        self._change_status(OrderStatus.FILLED)
        if timestamp:
            self.termination_ts = timestamp
        else:
            self.termination_ts = datetime.now()
