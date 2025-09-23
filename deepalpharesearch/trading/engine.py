"""Trading engine implementation.

This module provides the core trading engine functionality for executing trades and
managing trading operations. It handles order execution, funding checks, and maintains
trading statistics.
"""

import logging
from typing import Dict, Any

from deepalpharesearch.trading.enums import OrderDirection
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.wallet import Wallet


class TradingEngine:
    """Core trading engine for executing and managing trades.

    This class handles the execution of trades, order management, and
    interaction with exchanges. It ensures proper order execution,
    funding validation, and maintains trading statistics.

    Attributes
    ----------
        orderbook: The orderbook to manage orders.
        wallet: The wallet to manage funds.
        filled_orders_counts: Counter for successfully filled orders.
        cancelled_orders_counts: Counter for cancelled orders.

    """

    def __init__(self, orderbook: Orderbook, wallet: Wallet):
        """Initialize the trading engine with configuration.

        Args:
        ----
            orderbook: The orderbook to manage orders.
            wallet: The wallet to manage funds.

        """
        self.logger = logging.getLogger(__name__)

        self.orderbook = orderbook
        self.wallet = wallet
        self.filled_orders_counts = 0
        self.cancelled_orders_counts = 0

    def execute_and_clear_orderbook(self, timestamp: int) -> None:
        """Execute the orders in the orderbook and clear the orderbook.

        This method processes all orders in the orderbook:
        1. Checks if there is sufficient funding for each order
        2. Executes orders with sufficient funding
        3. Cancels orders with insufficient funding
        4. Updates the wallet balances
        5. Clears the orderbook

        Args:
        ----
            timestamp: The timestamp to use for order execution and
                cancellation. Used in backtesting to set order termination times.

        """
        for order in self.orderbook.list_orders().values():
            if self.has_sufficient_funding(order):

                order.submit()
                order.mark_as_filled(order.order_price, fee=0.0, timestamp=timestamp)
                self.wallet.account_for_filled_order(order)
                self.filled_orders_counts += 1

                self.logger.debug(f"Order {order.order_id} executed successfully.")
            else:
                order.cancel(timestamp=timestamp)
                self.cancelled_orders_counts += 1

        self.orderbook.clear()

    def has_sufficient_funding(self, order: Order) -> bool:
        """Check if there is sufficient funding to execute the order.

        This method verifies if the wallet has enough balance to execute
        the order based on its direction (LONG or SHORT).

        Args:
        ----
            order: The order to check funding for.

        Returns:
        -------
            True if there is sufficient funding, False otherwise.

        Note:
        ----
            For LONG orders, checks if there's enough credit symbol balance.
            For SHORT orders, checks if there's enough debit symbol balance.

        """
        if order.direction == OrderDirection.LONG:
            if (
                self.wallet.get_balance(order.exchange, order.credit_symbol)
                >= order.qty * order.order_price
            ):
                return True
            else:
                self.logger.warning(
                    f"'{order.direction}' order failed : "
                    f"Available balance of "
                    f"{self.wallet.get_balance(order.exchange, order.credit_symbol)} "
                    f"{order.credit_symbol} is smaller than required amount of "
                    f"{order.qty * order.order_price}."
                )
        elif order.direction == OrderDirection.SHORT:
            if self.wallet.get_balance(order.exchange, order.debit_symbol) >= order.qty:
                return True
            else:
                self.logger.warning(
                    f"'{order.direction}' order failed : "
                    f"Available balance of "
                    f"{self.wallet.get_balance(order.exchange, order.debit_symbol)} "
                    f"{order.debit_symbol} is smaller than required amount of "
                    f"{order.qty}."
                )
        return False

    def summary(self) -> Dict[str, Any]:
        """Get a summary of the trading engine's current state.

        Returns
        -------
            Dictionary containing summary information about the engine's
            current state, including:
            - filled_orders: Number of successfully filled orders
            - cancelled_orders: Number of cancelled orders

        """
        return {
            "filled_orders": self.filled_orders_counts,
            "cancelled_orders": self.cancelled_orders_counts,
        }
