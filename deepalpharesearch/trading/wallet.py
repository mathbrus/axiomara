from deepalpharesearch.backtesting.order import Order

class Wallet:
    """
    Wallet used for backtesting. Implementation of live trading TBD.
    """

    def __init__(self, exchange: str, initial_balances: dict):
        self.exchange = exchange

        # Initializing the balances
        self._balances = initial_balances


    def account_for_filled_order(self, order: Order):
        """
        Accounts for an order by updating the 2 balances + fees.
        """
        debit_symbol = order.pair.split("/")[0]
        credit_symbol = order.pair.split("/")[1]

        self._balances[debit_symbol] += order.qty
        self._balances[credit_symbol] -= order.filled_price / order.qty

        # TODO: Implement fees (understand in which currency they are paid)


    def get_balance(self, symbol: str):

        return self._balances[symbol]