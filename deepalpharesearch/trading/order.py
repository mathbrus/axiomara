import uuid

from deepalpharesearch.trading.exceptions import OrderError
from deepalpharesearch.trading.enums import OrderDirection, OrderStatus, OrderTIF, OrderType
from deepalpharesearch.trading.utils import split_pair


class Order:
    """
    Order class used for backtesting. Implementation of live trading TBD.
    """
    def __init__(
            self,
            pair: str,
            direction: OrderDirection,
            price: float,
            qty: float,
            type: OrderType,
            time_in_force: OrderTIF,
            exchange: str
        ):
        self.pair = pair
        self.direction = direction
        self.qty = qty  # Quantity of the first symbol of the pair that we want to buy
        self.type = type
        self.time_in_force = time_in_force
        self.exchange = exchange
        self.order_id = uuid.uuid4().hex  # 32-character hexadecimal string

        self.order_price = price  # Price in terms of the second symbol of the pair that we want at submit-time
        self.filled_price = None  # Actual price in terms of the second symbol at trade-time

        self.status = OrderStatus.PENDING
        self.previous_status = None

        self.debit_symbol, self.credit_symbol = split_pair(self.pair)
        
        self.fee = None

    def __repr__(self):
        return f"{self.direction} {self.qty} {self.pair} at {self.order_price} on {self.exchange} - {self.status}"

    def _change_status(self, new_status: OrderStatus) -> None:
        if new_status == OrderStatus.CANCELED and self.status not in [OrderStatus.SUBMITTED, OrderStatus.PENDING]:
            raise OrderError("Cannot cancel an order that is not in SUBMITTED or PENDING status.")
        elif new_status == OrderStatus.SUBMITTED and self.status != OrderStatus.PENDING:
            raise OrderError("Cannot submit an order that is not in PENDING status.")
        elif new_status == OrderStatus.FILLED and self.status != OrderStatus.SUBMITTED:
            raise OrderError("Cannot mark an order as filled that is not in SUBMITTED status.")
        elif new_status == OrderStatus.EXPIRED and self.status != OrderStatus.SUBMITTED:
            raise OrderError("Cannot mark an order as expired that is not in SUBMITTED status.")
        elif new_status == OrderStatus.FAILED and self.status != OrderStatus.SUBMITTED:
            raise OrderError("Cannot mark an order as failed that is not in SUBMITTED status.")
        else:     
            self.previous_status = self.status
            self.status = new_status

    def submit(self) -> None:
        """
        Submits the order to the exchange.
        """
        self._change_status(OrderStatus.SUBMITTED)

    def cancel(self) -> None:
        """
        Cancels an existing order.
        """
        self._change_status(OrderStatus.CANCELED)

    def mark_as_filled(self, filled_price: float, fee: float) -> None:
        """
        Marks the order as filled.
        """
        self.filled_price = filled_price
        self.fee = fee
        self._change_status(OrderStatus.FILLED)

    def mark_as_expired(self) -> None:
        """
        Marks the order as expired.
        """
        self._change_status(OrderStatus.EXPIRED)

    def mark_as_failed(self) -> None:
        """
        Marks the order as failed.
        """
        self._change_status(OrderStatus.FAILED)

