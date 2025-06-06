import logging
from typing import Dict

from trading.order import Order

logger = logging.getLogger(__name__)


class Orderbook:
    """Manages the collection of trading orders."""

    def __init__(self) -> None:
        """Initialize an empty order book."""
        self.orders: Dict[str, Order] = {}
        self.orders_archive: Dict[str, Order] = {}

    def add_order(self, order: Order) -> None:
        """Add an order to the order book.

        Args:
        ----
            order: The order to add to the book.

        """
        self.orders[order.order_id] = order
        logger.debug(f"Order for {order.pair} on {order.exchange} added to orderbook.")

    def remove_order(self, identifier: str) -> None:
        """Remove an order from the order book.

        Args:
        ----
            identifier: The ID of the order to remove.

        """
        logger.debug(
            f"Removed order for {self.orders[identifier].pair} "
            f"on {self.orders[identifier].exchange} from orderbook."
        )
        del self.orders[identifier]

    def get_order(self, identifier: str) -> Order:
        """Get an order from the order book.

        Args:
        ----
            identifier: The ID of the order to retrieve.

        Returns:
        -------
            Order: The requested order.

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
        """Clear all orders from the order book."""
        for order in self.orders.values():
            self.orders_archive[order.order_id] = order
        self.orders = {}
        logger.debug("Orderbook cleared and archived.")
