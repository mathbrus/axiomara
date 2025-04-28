from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import OrderStatus, OrderDirection
from deepalpharesearch.trading.utils import split_pair
from typing import Dict, List

class Wallet:
    """
    Wallet used for backtesting. Implementation of live trading TBD.
    """

    def __init__(self, exchanges: List[str], pairs: List[str], initial_balances: Dict[str, Dict[str, float]]):
        self._balances = initial_balances

        # Initialize the balances for each exchange and symbol
        for exchange in exchanges:
            if exchange not in self._balances:
                self._balances[exchange] = {}
            for pair in pairs:
                for symbol in split_pair(pair):
                    if symbol not in self._balances[exchange]:
                        self._balances[exchange][symbol] = 0.0


    def account_for_filled_order(self, order: Order) -> None:
        """
        Accounts for an order by updating the 2 balances + fees.
        """
        assert order.status == OrderStatus.FILLED

        if order.direction == OrderDirection.LONG:
            self._balances[order.exchange][order.debit_symbol] += order.qty
            self._balances[order.exchange][order.credit_symbol] -= order.order_price * order.qty
        elif order.direction == OrderDirection.SHORT:
            self._balances[order.exchange][order.debit_symbol] -= order.qty
            self._balances[order.exchange][order.credit_symbol] += order.order_price * order.qty

        # TODO: Implement fees (understand in which currency they are paid)


    def get_balance(self, exchange: str, symbol: str) -> float:
        return self._balances[exchange][symbol]
    
    def get_total_value(self, market_prices: Dict[str, float]) -> float:
        """
        Returns the total value of the wallet based on market prices.
        The market prices are a dictionary with the symbol as key and the price as value, expressed in USDT
        """
        total_value = 0.
        for exchange in self._balances.keys():
            for symbol, balance in self._balances[exchange].items():
                if symbol in market_prices:
                    total_value += balance * market_prices[symbol]
                else:
                    raise ValueError(f"Symbol {symbol} not found in market prices. Cannot calculate total value of wallet.")

        return total_value