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
        self._archived_orders: Dict[str, Order] = {}

    def add_order(self, order: Order) -> None:
        """Add an order to the order book.

        Args:
        ----
            order: The order to add to the book.

        Note:
        ----
            The order is stored using its order_id as the key.

        """
        self.orders[order.order_id] = order
        logger.debug(f"Order for {order.pair} on {order.exchange} added to orderbook.")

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

    def get_order(self, identifier: str) -> Order:
        """Get an order from the order book.

        Args:
        ----
            identifier: The ID of the order to retrieve.

        Returns:
        -------
            The requested order.

        Raises:
        ------
            KeyError: If no order exists with the given identifier.

        """
        return self.orders[identifier]

    def list_orders(self) -> Dict[str, Order]:
        """Get all orders in the order book.

        Returns
        -------
            Dictionary mapping order IDs to their corresponding Order objects.

        """
        return self.orders

    def clear(self) -> None:
        """Clear all orders from the order book.

        This method:
        1. Archives all current orders
        2. Clears the active orders dictionary
        3. Logs the clearing operation
        """
        for order in self.orders.values():
            self.orders_archive[order.order_id] = order
        self.orders = {}
        logger.debug("Orderbook cleared and archived.")
