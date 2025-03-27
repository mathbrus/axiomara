from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.wallet import Wallet


class TradingEngine:
    def __init__():
        pass

    def execute_and_clear_orderbook(self, orderbook: Orderbook, wallet: Wallet):

        # We check if we have enough balance to submit each order
        for order in orderbook.list_orders().values():
            # TODO: check balances
            order.submit()
            wallet.account_for_filled_order(order)
            
        orderbook.clear()