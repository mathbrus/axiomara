from typing import Dict

from deepalpharesearch.trading.enums import OrderStatus
from deepalpharesearch.trading.order import Order


class Orderbook:
    """Manages the collection of trading orders.

    This class maintains a collection of orders in the various states.

    """

    def __init__(self) -> None:
        """Initialize an empty order book."""
        self._pending_orders: Dict[str, Order] = {}
        self._submitted_orders: Dict[str, Order] = {}
        self._filled_orders: Dict[str, Order] = {}
        self._canceled_orders: Dict[str, Order] = {}

        self._MAPPING = {
            OrderStatus.PENDING: self._pending_orders,
            OrderStatus.SUBMITTED: self._submitted_orders,
            OrderStatus.FILLED: self._filled_orders,
            OrderStatus.CANCELED: self._canceled_orders,
        }

        self.total_fees_paid = 0.0

    def add_order(self, order: Order) -> None:
        """Add a pending order to the order book.

        Args:
        ----
            order: The order to add to the book.

        Note:
        ----
            The order is stored using its order_id as the key.

        """
        self._pending_orders[order.order_id] = order

    def update_order(self, order: Order) -> None:
        """Update an order in the order book.

        Args:
        ----
            order: The order to update.
            
        """
        del self._MAPPING[order.previous_status][order.order_id]
        self._MAPPING[order.status][order.order_id] = order

        if order.status == OrderStatus.FILLED:
            self.total_fees_paid += order.fee

    @property
    def pending_orders(self) -> Dict[str, Order]:
        """Get all pending orders in the order book."""
        return self._pending_orders.values()
    
    @property
    def submitted_orders(self) -> Dict[str, Order]:
        """Get all submitted orders in the order book."""
        return self._submitted_orders.values()
    
    @property
    def filled_orders(self) -> Dict[str, Order]:
        """Get all filled orders in the order book."""
        return self._filled_orders.values()
    
    @property
    def canceled_orders(self) -> Dict[str, Order]:
        """Get all canceled orders in the order book."""
        return self._canceled_orders.values()
