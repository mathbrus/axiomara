from typing import List

class Wallet:
    """
    Wallet used for backtesting. Implementation of live trading TBD.
    """

    def __init__(self, exchange: str, balances: List[tuple]):
        self.exchange = exchange

        # Initializing the balances
        self._balances = {}
        for balance in balances:
            self._balances[balance[0]] = balances[1]


    def account_for_trade(self, debit: tuple, credit: tuple):
        """
        Accounts for a trade by updating 2 balances.
        """
        self._balances[debit[0]] += debit[1]
        self._balances[credit[0]] -= credit[1]

    def account_for_fee(self, symbol: str, amount: float):
        """
        Accounts for a fee by updating one balance.
        """
        self._balances[symbol] -= amount

    def get_balance(self, symbol: str):

        return self._balances[symbol]