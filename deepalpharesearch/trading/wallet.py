from typing import Dict, List

from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import OrderStatus, OrderDirection
from deepalpharesearch.trading.utils import split_pair


class Wallet:
    """Wallet for managing trading balances.

    This class handles balance tracking, updates, and calculations for
    trading operations. It maintains balances for different assets across
    multiple exchanges and provides methods to update and query these balances.

    Attributes
    ----------
        _balances: Nested dictionary mapping exchanges to their asset balances.
            The inner dictionary maps asset symbols to their balance amounts.

    """

    def __init__(
        self,
        exchanges: List[str],
        pairs: List[str],
        initial_balances: Dict[str, Dict[str, float]],
    ):
        """Initialize the wallet with initial balances.

        Args:
        ----
            exchanges: List of exchange names to track balances for.
            pairs: List of trading pairs to initialize balances for.
            initial_balances: Dictionary mapping exchange names to their initial
                asset balances. The inner dictionary maps asset symbols to their
                initial balance amounts.

        Note:
        ----
            If an exchange or asset symbol is not present in initial_balances,
            it will be initialized with a zero balance.

        """
        self._balances = initial_balances

        # TODO : Remove exchanges and pairs from constructor
        # Initialize the balances for each exchange and symbol
        for exchange in exchanges:
            if exchange not in self._balances:
                self._balances[exchange] = {}
            for pair in pairs:
                for symbol in split_pair(pair):
                    if symbol not in self._balances[exchange]:
                        self._balances[exchange][symbol] = 0.0

    def account_for_filled_order(self, order: Order) -> None:
        """Account for a filled order by updating the relevant balances.

        This method updates the wallet balances based on the order's:
        - Direction (LONG/SHORT)
        - Quantity
        - Price
        - Exchange
        - Trading pair

        Args:
        ----
            order: The filled order to account for.

        Raises:
        ------
            AssertionError: If the order is not in FILLED status.

        Note:
        ----
            Currently, trading fees are not implemented.

        """
        assert order.status == OrderStatus.FILLED

        if order.direction == OrderDirection.LONG:
            self._balances[order.exchange][order.debit_symbol] += order.qty
            self._balances[order.exchange][order.credit_symbol] -= (
                order.order_price * order.qty
            )
        elif order.direction == OrderDirection.SHORT:
            self._balances[order.exchange][order.debit_symbol] -= order.qty
            self._balances[order.exchange][order.credit_symbol] += (
                order.order_price * order.qty
            )

        # TODO: Implement fees (understand in which currency they are paid)

    def get_balance(self, exchange: str, symbol: str) -> float:
        """Get the balance for a specific asset on a specific exchange.

        Args:
        ----
            exchange: The exchange name.
            symbol: The asset symbol.

        Returns:
        -------
            The current balance of the asset on the specified exchange.

        Raises:
        ------
            KeyError: If the exchange or symbol is not found in the balances.

        """
        return self._balances[exchange][symbol]

    def get_total_value(self, market_prices: Dict[str, float]) -> float:
        """Calculate the total value of the wallet based on current market prices.

        This method calculates the total value of all assets in the wallet
        by multiplying each asset's balance by its current market price.

        Args:
        ----
            market_prices: Dictionary mapping asset symbols to their current
                market prices.

        Returns:
        -------
            Total value of the wallet in the base currency.

        Raises:
        ------
            ValueError: If any asset symbol in the wallet is not found in
                the market prices dictionary.

        """
        total_value = 0.0
        for exchange in self._balances.keys():
            for symbol, balance in self._balances[exchange].items():
                if symbol in market_prices:
                    total_value += balance * market_prices[symbol]
                else:
                    raise ValueError(
                        f"Symbol {symbol} not found in market prices. "
                        f"Cannot calculate total value of wallet."
                    )

        return total_value
