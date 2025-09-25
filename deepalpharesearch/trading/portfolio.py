from typing import Dict

from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.enums import OrderStatus, OrderDirection


class Portfolio:
    """Assets portfolio.

    This class handles asset tracking, updates, and calculations for
    trading operations. It maintains assets for different exchanges and
    provides methods to update and query these assets.

    Attributes
    ----------
        _assets: Nested dictionary mapping exchanges to their asset balances.
            The inner dictionary maps asset symbols to their balance amounts.

    """

    def __init__(
        self,
        initial_balances: Dict[str, Dict[str, float]],
    ):
        """Initialize the portfolio with initial balances.

        Args:
        ----
            initial_balances: Dictionary mapping exchange names to their initial
                asset balances. The inner dictionary maps asset symbols to their
                initial balance amounts.

        """
        self._assets = initial_balances

    def account_for_filled_order(self, order: Order) -> None:
        """Account for a filled order by updating the relevant assets balance.

        This method updates the portfolio assets balances based on the order's:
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
            self._assets[order.exchange][order.debit_symbol] += order.qty
            self._assets[order.exchange][order.credit_symbol] -= (
                order.order_price * order.qty
            )
        elif order.direction == OrderDirection.SHORT:
            self._assets[order.exchange][order.debit_symbol] -= order.qty
            self._assets[order.exchange][order.credit_symbol] += (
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
            KeyError: If the exchange or symbol is not found in the assets.

        """
        return self._assets[exchange][symbol]

    def get_total_value(self, market_prices: Dict[str, float]) -> float:
        """Calculate the total value of the portfolio based on current market prices.

        This method calculates the total value of all assets in the portfolio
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
            ValueError: If any asset symbol in the portfolio is not found in
                the market prices dictionary.

        """
        total_value = 0.0
        for exchange in self._assets.keys():
            for symbol, balance in self._assets[exchange].items():
                if symbol in market_prices:
                    total_value += balance * market_prices[symbol]
                else:
                    raise ValueError(
                        f"Symbol {symbol} not found in market prices. "
                        f"Cannot calculate total value of portfolio."
                    )

        return total_value
