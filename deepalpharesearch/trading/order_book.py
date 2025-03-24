import logging

from deepalpharesearch.trading.order import Order

logger = logging.getLogger(__name__)


class Orderbook:
    def __init__(self):
        self._orders = {}

    def add_order(self, order: Order):
        self._orders[order.order_id] = order
        logger.debug(f"Order for {order.pair} on {order.exchange} added to orderbook.")

    def remove_order(self, identifier: str):
        logger.debug(f"Removed order for {self._orders[identifier].pair} on {self._orders[identifier].exchange} from orderbook.")
        del self._orders[identifier]

    def get_order(self, identifier: str) -> Order:
        return self._orders[identifier]
    
    def list_orders(self):
        return self._orders