from typing import Dict, List

from deepalpharesearch.trading.enums import OperationStatus, OperationType, OrderDirection
from deepalpharesearch.trading.trading_operation import TradingOperation
from deepalpharesearch.trading.position import Position


class Portfolio:
    """Assets portfolio.

    This class handles all the open and closed positions of the portfolio.

    Attributes
    ----------
        portfolio_currency: The portfolio currency.
        portfolio_currency_balances: Dictionary mapping exchange names to
            their portfolio currency balances.

    Properties
    ----------
        open_positions: The list of open positions in the portfolio.
        closed_positions: The list of closed positions in the portfolio.

    """

    def __init__(
        self,
        initial_investment: Dict[str, float],
        portfolio_currency: str,
    ):
        """Initialize the portfolio with initial balances.

        Args:
        ----
            initial_investment: Dictionary mapping exchange names to their initial
                investment amount in the portfolio currency.
            portfolio_currency: The portfolio currency.

        """
        self._open_positions = {}
        self._closed_positions = {}
        self.portfolio_currency = portfolio_currency
        self.portfolio_currency_balances = initial_investment

    def account_for_filled_operation(self, operation: TradingOperation) -> None:
        """Account for a filled trading operation by updating the relevant positions.

        Args:
        ----
            operation: The filled operation to account for.

        Raises:
        ------
            AssertionError: If the operation is not in FILLED status.

        """
        assert operation.status == OperationStatus.FILLED

        if operation.type == OperationType.TRANSFER:
            transfer = operation
            # TODO : implement for non portfolio_currency Transfers
            self.portfolio_currency_balances[transfer.to_exchange] += transfer.qty
            self.portfolio_currency_balances[transfer.from_exchange] -= transfer.qty + transfer.fee
        elif operation.type == OperationType.ORDER:
            order = operation
            if order.direction == OrderDirection.LONG:

                base_asset_qty_delta = order.qty - order.fee
                quote_asset_qty_delta = -(order.qty * order.filled_price)

                # TODO : verify if we have an open position
                self._open_positions[order.exchange][order.base_asset].apply_delta(
                    delta=base_asset_qty_delta,
                    price=order.filled_price,
                )

                # Todo implement case where quote asset is not the portfolio currency
                self.portfolio_currency_balances[order.exchange] += quote_asset_qty_delta

                if self._open_positions[order.exchange][order.base_asset].is_closed:
                    self._close_position(order.exchange, order.base_asset)

            elif order.direction == OrderDirection.SHORT:

                base_asset_qty_delta = -order.qty
                quote_asset_qty_delta = order.qty * order.filled_price - order.fee

                # TODO : verify if we have an open position
                self._open_positions[order.exchange][order.base_asset].apply_delta(
                    delta=base_asset_qty_delta,
                    price=order.filled_price,
                )

                # Todo implement case where quote asset is not the portfolio currency
                self.portfolio_currency_balances[order.exchange] += quote_asset_qty_delta

                if self._open_positions[order.exchange][order.base_asset].is_closed:
                    self._close_position(order.exchange, order.base_asset)

    def get_balance(self, asset: str, exchange: str = None) -> float:
        """Get the balance for a specific asset on one or all exchanges.

        Args:
        ----
            asset: The asset symbol.
            exchange: The exchange name.
                If not provided, the balance for all exchanges will be returned.

        Returns:
        -------
            The current balance of the asset (x exchange if provided).

        Raises:
        ------
            KeyError:
                If the exchange or asset symbol is not found
                in the open positions of the portfolio.

        """
        if exchange is not None:
            return self._open_positions[exchange][asset].qty
        else:
            total_balance = 0.0
            asset_found = False
            for exchange in self._open_positions.keys():
                try:
                    total_balance += self._open_positions[exchange][asset].qty
                    asset_found = True
                except KeyError:
                    continue
            if not asset_found:
                raise KeyError(
                    f"Asset {asset} not found in any open positions of the portfolio."
                )
            return total_balance

    def get_portfolio_currency_balance(self, exchange: str = None) -> float:
        """Get the balance of the portfolio currency on one or all exchanges."""
        if exchange is not None:
            return self.portfolio_currency_balances[exchange]
        else:
            return sum(self.portfolio_currency_balances.values())

    def get_total_value(self, market_prices: Dict[str, float]) -> float:
        """Calculate the total value of the portfolio based on current market prices.

        This method calculates the total value of all open positions in the portfolio
        by multiplying each open position's quantity by its current market price.

        Args:
        ----
            market_prices: Dictionary mapping asset symbols to their current
                market prices.

        Returns:
        -------
            Total value of the portfolio in the portfolio currency.

        Raises:
        ------
            ValueError: If any asset symbol in the portfolio is not found in
                the market prices dictionary.

        Note:
        ----
            The portfolio currency is defined as part of the market prices data.

        """
        total_value = 0.0
        for exchange in self._open_positions.keys():
            for asset, position in self._open_positions[exchange].items():
                if asset in market_prices:
                    total_value += position.qty * market_prices[asset]
                else:
                    raise ValueError(
                        f"Asset {asset} not found in market prices. "
                        f"Cannot calculate total value of portfolio."
                    )
        
        total_value += self.get_portfolio_currency_balance()

        return total_value

    def get_exposures(
        self, 
        market_prices: Dict[str, float],
        total_portfolio_value: float
        ) -> Dict[str, float]:
        """Get the exposures of the portfolio based on the market prices.

        Args:
        ----
            market_prices: The market prices.
            total_portfolio_value: The total value of the portfolio.

        """
        exposures = {}
        for exchange in self._open_positions.keys():
            for asset, position in self._open_positions[exchange].items():
                if asset not in exposures:
                    exposures[asset] = 0.0
                exposures[asset] += position.qty * market_prices[asset] / total_portfolio_value

        return exposures

    def get_assets_qty(
        self, 
        ) -> Dict[str, float]:
        """Get the qty of the assets in the portfolio, across all exchanges."""
        assets_qty = {}
        for exchange in self._open_positions.keys():
            for asset, position in self._open_positions[exchange].items():
                if asset not in assets_qty:
                    assets_qty[asset] = 0.0
                assets_qty[asset] += position.qty

        return assets_qty

    @property
    def open_positions(self) -> List[Position]:
        """Get all open positions in the portfolio."""
        open_positions = []
        for exchange in self._open_positions.keys():
            for _, position in self._open_positions[exchange].items():
                open_positions.append(position)
        return open_positions

    @property
    def closed_positions(self) -> List[Position]:
        """Get all closed positions in the portfolio."""
        closed_positions = []
        for exchange in self._closed_positions.keys():
            for _, position in self._closed_positions[exchange].items():
                closed_positions.append(position)
        return closed_positions

    def _close_position(self, exchange: str, asset: str) -> None:
        """Close a position.

        Args:
        ----
            exchange: The exchange name.
            asset: The asset symbol.

        """
        self._closed_positions[exchange][asset] = self._open_positions[exchange][asset]
        del self._open_positions[exchange][asset]
