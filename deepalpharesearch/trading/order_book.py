import logging

from deepalpharesearch.trading.order import Order

logger = logging.getLogger(__name__)


class Orderbook:
    def __init__(self):
        self.orders = {}
        self.orders_archive = {}

    def add_order(self, order: Order):
        self.orders[order.order_id] = order
        logger.debug(f"Order for {order.pair} on {order.exchange} added to orderbook.")

    def remove_order(self, identifier: str):
        logger.debug(f"Removed order for {self.orders[identifier].pair} on {self.orders[identifier].exchange} from orderbook.")
        del self.orders[identifier]

    def get_order(self, identifier: str) -> Order:
        return self.orders[identifier]
    
    def list_orders(self):
        return self.orders
    
    def clear(self):
        for order in self.orders.values():
            self.orders_archive[order.order_id] = order
        self.orders = {}
        logger.debug("Orderbook cleared and archived.")