import logging

from deepalpharesearch.trading.enums import OrderDirection
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.wallet import Wallet

logger = logging.getLogger(__name__)

class TradingEngine:
    def __init__(self, orderbook: Orderbook, wallet: Wallet):
        self.orderbook = orderbook
        self.wallet = wallet

    def execute_and_clear_orderbook(self):

        for order in self.orderbook.list_orders().values():
            if self.has_sufficient_funding(order):

                order.submit()
                self.wallet.account_for_filled_order(order)
                order.mark_as_filled(order.order_price, fee=0.0)  # TODO: Implement fee calculation

                logger.info(f"Order {order.order_id} executed successfully.")
            else:

                logger.warning(f"Order {order.order_id} is not feasible. Cancelling execution.")
                order.cancel()

        self.orderbook.clear()

    def has_sufficient_funding(self, order: Order):
        """
        Check if the order is feasible.
        """
        
        if order.direction == OrderDirection.LONG:
            if self.wallet.get_balance(order.exchange, order.credit_symbol) >= order.qty * order.order_price:
                return True
        elif order.direction == OrderDirection.SHORT:
            if self.wallet.get_balance(order.exchange, order.debit_symbol) < order.qty:
                return True
        return False