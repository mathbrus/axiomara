from deepalpharesearch.trading.order import Order

class Wallet:
    """
    Wallet used for backtesting. Implementation of live trading TBD.
    """

    def __init__(self, exchanges: list, initial_balances: dict):
        self.exchange = exchanges

        # Initializing the balances
        self._balances = initial_balances


    def account_for_filled_order(self, order: Order):
        """
        Accounts for an order by updating the 2 balances + fees.
        """
        debit_symbol = order.pair.split("/")[0]
        credit_symbol = order.pair.split("/")[1]

        self._balances[order.exchange][debit_symbol] += order.qty
        self._balances[order.exchange][credit_symbol] -= order.filled_price / order.qty

        # TODO: Implement fees (understand in which currency they are paid)


    def get_balance(self, exchange: str, symbol: str):

        return self._balances[exchange][symbol]
    
    # def get_total_value(self, currency: str):
    #     """
    #     Returns the total value of the wallet in the specified currency.
    #     """
    #     return self._balances[currency]