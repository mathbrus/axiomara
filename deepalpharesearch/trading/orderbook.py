import logging
from typing import Dict

from deepalpharesearch.trading.order import Order

logger = logging.getLogger(__name__)


class Orderbook:
    """Manages the collection of trading orders.

    This class maintains a collection of orders in the various states.

    """

    def __init__(self) -> None:
        """Initialize an empty order book.

        Creates empty dictionaries for active orders and order archive.
        """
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
        logger.debug(f"Order for {order.pair} on {order.exchange} added to orderbook.")

    def submit_all_pending_orders(self) -> None:
        """Submit all pending orders to the exchange."""
        for order in self.pending_orders:
            order.submit()
            self.update_order(order)
            logger.debug(f"Order for {order.pair} on {order.exchange} submitted.")

    def update_order(self, order: Order) -> None:
        """Update an order in the order book.

        Args:
        ----
            order: The order to update.
            
        """
        del self._MAPPING[order.previous_status][order.order_id]
        self._MAPPING[order.status][order.order_id] = order
        logger.debug(
            f"Updated order {order.order_id} in orderbook."
        )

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
