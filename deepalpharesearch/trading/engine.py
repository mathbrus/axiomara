"""Trading engine implementation.

This module provides the core trading engine functionality for executing
trades and managing trading operations.
"""

import logging
from typing import Dict, Any

from trading.enums import OrderDirection
from trading.order import Order
from trading.order_book import Orderbook
from trading.wallet import Wallet

logger = logging.getLogger(__name__)


class TradingEngine:
    """Core trading engine for executing and managing trades.

    This class handles the execution of trades, order management, and
    interaction with exchanges.
    """

    def __init__(self, orderbook: Orderbook, wallet: Wallet):
        """Initialize the trading engine with configuration.

        Args:
        ----
            orderbook: The orderbook to manage.
            wallet: The wallet to manage.

        """
        self.orderbook = orderbook
        self.wallet = wallet
        self.filled_orders_counts = 0
        self.cancelled_orders_counts = 0

    def execute_and_clear_orderbook(self, timestamp: int) -> None:
        """Execute the orders in the orderbook and clear the orderbook.
        In backtesting we provide a timestamp to the engine to be able to set
        the termination timestamp for the orders.
        """
        for order in self.orderbook.list_orders().values():
            if self.has_sufficient_funding(order):

                order.submit()
                order.mark_as_filled(order.order_price, fee=0.0, timestamp=timestamp)
                self.wallet.account_for_filled_order(order)
                self.filled_orders_counts += 1

                logger.debug(f"Order {order.order_id} executed successfully.")
            else:
                order.cancel(timestamp=timestamp)
                self.cancelled_orders_counts += 1

        self.orderbook.clear()

    def has_sufficient_funding(self, order: Order) -> bool:
        """Check if there is sufficient funding to execute the order.

        Args:
        ----
            order: The order to check funding for.

        Returns:
        -------
            bool: True if there is sufficient funding, False otherwise.

        """
        if order.direction == OrderDirection.LONG:
            if (
                self.wallet.get_balance(order.exchange, order.credit_symbol)
                >= order.qty * order.order_price
            ):
                return True
            else:
                logger.warning(
                    f"'{order.direction}' order FAILED :: "
                    f"{self.wallet.get_balance(order.exchange, order.credit_symbol)} "
                    f"{order.credit_symbol} is smaller than available balance of "
                    f"{order.qty * order.order_price}"
                )
        elif order.direction == OrderDirection.SHORT:
            if self.wallet.get_balance(order.exchange, order.debit_symbol) >= order.qty:
                return True
            else:
                logger.warning(
                    f"'{order.direction}' order FAILED :: "
                    f"{self.wallet.get_balance(order.exchange, order.debit_symbol)} "
                    f"{order.debit_symbol} is smaller than available balance of "
                    f"{order.qty}"
                )
        return False

    def summary(self) -> Dict[str, Any]:
        """Get a summary of the trading engine's current state.

        Returns
        -------
            Dictionary containing summary information about the engine's
            current state, including open orders, positions, and performance
            metrics.

        """
        return {
            "filled_orders": self.filled_orders_counts,
            "cancelled_orders": self.cancelled_orders_counts,
        }
