"""Trading engine implementation.

This module provides the core trading engine functionality for executing trades and
managing trading operations. It handles order execution, funding checks, and maintains
trading statistics.
"""

import logging

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.enums import CandleFocus, OrderDirection
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.orderbook import Orderbook
from deepalpharesearch.trading.portfolio import Portfolio


class TradingManager:
    """Trading manager for executing and managing trades.

    This class handles the orderbook and interaction with exchanges.
    It ensures proper order submission, as well as
    funding validation and order simulation in backtesting mode.

    Attributes
    ----------
        orderbook: The orderbook to manage orders.
        portfolio: The portfolio to manage funds for.

    """

    def __init__(self, orderbook: Orderbook, portfolio: Portfolio):
        """Initialize the trading manager with configuration.

        Args:
        ----
            orderbook: The orderbook to manage orders.
            portfolio: The portfolio to manage funds.

        """
        self.logger = logging.getLogger(__name__)

        self.orderbook = orderbook
        self.portfolio = portfolio

    def simulate_orders_execution(self, data: MultiLevelMarketData) -> None:
        """Simulates the execution of submitted orders
        found in the orderbook.

        For each submitted order:

        1. Verifies if order is in execution territory and determines execution price
        2. Checks if there is sufficient funding
        3. Cancels order if there is insufficient funding
        4. Fills order if there is sufficient funding
        5. Updates the portfolio balances
        6. Removes handled orders from the orderbook

        Args:
        ----
            data: The data to use to simulate the orders execution.

        """

        for order in self.orderbook.submitted_orders:
            simulated_execution_price, timestamp = self._simulate_execution_price(order, data)
            fee=0.0  # TODO
            if simulated_execution_price is None:
                # Order is not in execution territory
                self.logger.debug(f"Order {order.order_id} is not in execution territory.")
                continue
            if self._has_sufficient_funding(order, simulated_execution_price, fee):
                order.mark_as_filled(
                    simulated_execution_price,
                    fee=fee,
                    timestamp=timestamp
                )
                self.orderbook.update_order(order)
                self.portfolio.account_for_filled_order(order)

                self.logger.debug(f"Order {order.order_id} filled successfully.")
            else:
                order.cancel(timestamp=timestamp)
                self.orderbook.update_order(order)

    def _has_sufficient_funding(
        self,
        order: Order,
        simulated_execution_price: float,
        fee: float
    ) -> bool:
        """Check if there is sufficient funding to execute the order.

        This method verifies if the portfolio has enough balance to execute
        the order based on its direction (LONG or SHORT).

        Args:
        ----
            order: The order to check funding for.
            simulated_execution_price: The simulated execution price of the order.
            fee: The trading fee of the order.
        Returns:
        -------
            True if there is sufficient funding, False otherwise.

        Note:
        ----
            For LONG orders, checks if there's enough credit symbol balance.
            For SHORT orders, checks if there's enough debit symbol balance.

        """
        if order.direction == OrderDirection.LONG:
            available_balance = self.portfolio.get_balance(
                order.exchange, order.quote_asset
                )
            if available_balance >= order.qty * simulated_execution_price + fee:
                return True
            else:
                self.logger.debug(
                    f"'{order.direction}' order failed : "
                    f"Available balance of "
                    f"{available_balance} "
                    f"{order.quote_asset} is smaller than required amount of "
                    f"{order.qty * simulated_execution_price + fee}."
                )
        elif order.direction == OrderDirection.SHORT:
            available_balance = self.portfolio.get_balance(
                order.exchange, order.base_asset
                )
            if available_balance >= order.qty + fee:
                return True
            else:
                self.logger.debug(
                    f"'{order.direction}' order failed : "
                    f"Available balance of "
                    f"{available_balance} "
                    f"{order.base_asset} is smaller than required amount of "
                    f"{order.qty + fee}."
                )
        return False

    def _simulate_execution_price(
        self,
        order: Order,
        data: MultiLevelMarketData
    ) -> tuple[float, int]:
        """Simulate the execution price of an order based on latest candle.
        """
        last_price = data.get_value_from_candle(
            order.exchange,
            order.pair,
            CandleFocus.CLOSE,
            index=-1
        )
        if order.direction == OrderDirection.LONG:
            if last_price < order.order_price:
                return last_price, data.last_timestamp
        elif order.direction == OrderDirection.SHORT:
            if last_price > order.order_price:
                return last_price, data.last_timestamp
        else:
            return None, None
