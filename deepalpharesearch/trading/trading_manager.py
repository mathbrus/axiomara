import copy
import logging
from typing import List

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.enums import (
    CandleFocus,
    OperationType,
    OrderSide,
    OrderType,
    RunningMode,
    TradingFeeType,
)
from deepalpharesearch.trading.fees import NETWORK_FEES, TRADING_FEES, WITHDRAWAL_FEES
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.operation_book import OperationBook
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.trading_operation import TradingOperation
from deepalpharesearch.trading.transfer import Transfer
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey


class TradingManager:
    """Trading manager for executing and managing trades.

    This class handles the operations books and interaction with exchanges.
    It ensures proper trading operations submission, as well as
    funding validation and trading operation simulation in backtesting mode.
    It provides a unified interface for managing orders and transfers across
    different exchanges and trading modes.

    Attributes
    ----------
        logger: The event logger for recording trading operations.
        orderbook: The orderbook containing the managed orders.
        transferbook: The transferbook containing the managed transfers.
        portfolio: The portfolio to manage funds for.
        total_fees_paid: The total fees paid for the operations.
        running_mode: The running mode (backtesting or live trading).

    """

    def __init__(
        self,
        portfolio: Portfolio,
        running_mode: RunningMode,
    ):
        """Initialize the trading manager with configuration.

        Args:
        ----
            portfolio: The portfolio to manage funds.
            running_mode: The running mode.

        """
        logger = logging.getLogger(__name__)
        self.logger = EventLogger(logger)

        self.orderbook = OperationBook()
        self.transferbook = OperationBook()
        self.portfolio = portfolio
        self.running_mode = running_mode

        self.total_fees_paid = 0.0

    def add_orders(self, orders: List[Order]) -> None:
        """Add orders to the orderbook.

        Args:
        ----
            orders: The orders to add.

        """
        for order in orders:
            self.orderbook.add_operation(order)

    def add_transfers(self, transfers: List[Transfer]) -> None:
        """Add transfers to the transferbook.

        Args:
        ----
            transfers: The transfers to add.

        """
        for transfer in transfers:
            self.transferbook.add_operation(transfer)

    def cancel_orders(self, orders: List[Order], timestamp: int) -> None:
        """Cancel orders from the orderbook.

        Args:
        ----
            orders: The orders to cancel.
            timestamp: The timestamp to use to cancel the orders.

        """
        for order in orders:
            order.cancel(timestamp=timestamp)
            self.orderbook.update_operation(order)
            self.logger.log(
                LogKey.TRADING_MANAGER_ORDER_CANCELED,
                pair=order.pair,
                exchange=order.exchange,
            )

    def submit_all_pending_orders(
        self,
        data: MultiLevelMarketData = None,
    ) -> None:
        """Submit all pending orders and simulate their execution
        if data is provided.

        Args:
        ----
            data: The data to use to simulate the orders execution.

        """
        pending_orders = copy.deepcopy(self.orderbook.pending_operations)
        for order in pending_orders:
            order.submit()
            self.orderbook.update_operation(order)
            self.logger.log(
                LogKey.TRADING_MANAGER_ORDER_SUBMITTED,
                timestamp=data.last_timestamp if data is not None else None,
                type=order.order_type.value,
                price=order.order_price,
                side=order.side.value,
                qty=order.qty,
                pair=order.pair,
                exchange=order.exchange,
                id=order.id,
            )

        if data is not None:
            self._simulate_orders_execution(data)

    def submit_all_pending_transfers(
        self,
        running_mode: RunningMode,
        timestamp: int,
    ) -> None:
        """Submit all pending transfers."""
        pending_transfers = copy.deepcopy(self.transferbook.pending_operations)
        for transfer in pending_transfers:
            transfer.submit()
            self.transferbook.update_operation(transfer)
            self.logger.log(
                LogKey.TRADING_MANAGER_TRANSFER_SUBMITTED,
                timestamp=timestamp,
                qty=transfer.qty,
                asset=transfer.asset,
                from_exchange=transfer.from_exchange,
                to_exchange=transfer.to_exchange,
            )
        if running_mode == RunningMode.BACKTESTING:
            self._simulate_transfers_execution(timestamp)

    @property
    def total_filled_orders(self) -> int:
        """Get the total number of filled orders."""
        return len(self.orderbook.filled_operations)

    @property
    def total_completed_transfers(self) -> int:
        """Get the total number of completed transfers."""
        return len(self.transferbook.filled_operations)

    def _simulate_orders_execution(self, data: MultiLevelMarketData) -> None:
        """Simulates the execution of submitted orders
        found in the orderbook.

        For each submitted order:

        1. Verifies if order is in execution territory and determines execution price
        2. Changes trading fee type to maker if order is not in execution territory and
        continues to next order.
        3. Checks if there is sufficient funding
        4. Cancels order if there is insufficient funding
        5. Fills order if there is sufficient funding
        6. Updates the portfolio balances
        7. Removes handled orders from the orderbook

        Args:
        ----
            data: The data to use to simulate the orders execution.

        """
        for order in self.orderbook.submitted_operations:
            simulated_execution_price, timestamp = self._simulate_execution_price(
                order, data
            )
            if simulated_execution_price is None:
                # Order is not in execution territory
                self.logger.log(
                    LogKey.TRADING_MANAGER_ORDER_NOT_IN_EXECUTION_TERRITORY,
                    id=order.id,
                    timestamp=timestamp,
                )
                self.orderbook.change_trading_fee_type(order.id, TradingFeeType.MAKER)
                continue

            if order.side == OrderSide.BUY:
                fee = (
                    TRADING_FEES[order.exchange][order.trading_fee_type]
                    * order.qty
                    * simulated_execution_price
                )
            elif order.side == OrderSide.SELL:
                fee = (
                    TRADING_FEES[order.exchange][order.trading_fee_type]
                    * order.qty
                    / simulated_execution_price
                )

            if self._has_sufficient_funding(order, fee, simulated_execution_price):
                order.mark_as_filled(
                    simulated_execution_price, fee=fee, timestamp=timestamp
                )
                self.orderbook.update_operation(order)
                self.portfolio.account_for_filled_operation(order)
                self.total_fees_paid += fee

                self.logger.log(
                    LogKey.TRADING_MANAGER_ORDER_FILLED,
                    id=order.id,
                    filled_price=order.filled_price,
                    slippage=order.slippage,
                    fee=order.fee,
                    timestamp=timestamp,
                )
            else:
                order.cancel(timestamp=timestamp)
                self.orderbook.update_operation(order)

    def _simulate_transfers_execution(self, timestamp: int) -> None:
        """Simulates the execution of submitted transfers
        found in the transferbook.

        For each submitted transfer:

        1. Checks if there is sufficient funding
        2. Cancels transfer if there is insufficient funding
        3. Fills transfer if there is sufficient funding
        4. Updates the portfolio balances
        5. Removes handled transfers from the transferbook

        """
        for transfer in self.transferbook.submitted_operations:
            fee = (
                WITHDRAWAL_FEES[transfer.from_exchange][transfer.asset]
                + NETWORK_FEES[transfer.asset]
            )
            if self._has_sufficient_funding(transfer, fee):
                transfer.mark_as_completed(fee=fee, timestamp=timestamp)
                self.transferbook.update_operation(transfer)
                self.portfolio.account_for_filled_operation(transfer)
                self.total_fees_paid += fee

                self.logger.log(
                    LogKey.TRADING_MANAGER_TRANSFER_COMPLETED,
                    id=transfer.id,
                )
            else:
                transfer.cancel(timestamp=timestamp)
                self.transferbook.update_operation(transfer)

    def _has_sufficient_funding(
        self,
        operation: TradingOperation,
        fee: float,
        simulated_execution_price: float = None,
    ) -> bool:
        """Check if there is sufficient funding to execute the operation.

        Args:
        ----
            operation: The operation to check funding for.
            fee: The fee of the operation.
            simulated_execution_price: The simulated execution price
                in case the operation is an order.

        Returns:
        -------
            True if there is sufficient funding, False otherwise.

        """
        if operation.type == OperationType.ORDER:
            order = operation
            if order.side == OrderSide.BUY:
                available_balance = self.portfolio.get_balance(
                    asset=order.quote_asset, exchange=order.exchange
                )
                if available_balance >= order.qty * simulated_execution_price + fee:
                    return True
                else:
                    self.logger.log(
                        LogKey.TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS,
                        order_side=order.side,
                        available_balance=available_balance,
                        asset=order.quote_asset,
                        required_amount=order.qty * simulated_execution_price + fee,
                    )
                    return False
            elif order.side == OrderSide.SELL:
                available_balance = self.portfolio.get_balance(
                    asset=order.base_asset, exchange=order.exchange
                )
                if available_balance >= order.qty:
                    return True
                else:
                    self.logger.log(
                        LogKey.TRADING_MANAGER_ORDER_INSUFFICIENT_FUNDS,
                        order_side=order.side,
                        available_balance=available_balance,
                        asset=order.base_asset,
                        required_amount=order.qty,
                    )
                    return False
        elif operation.type == OperationType.TRANSFER:
            transfer = operation
            available_balance = self.portfolio.get_balance(
                transfer.from_exchange, transfer.asset
            )
            if available_balance >= transfer.qty + fee:
                return True
            else:
                self.logger.log(
                    LogKey.TRADING_MANAGER_TRANSFER_INSUFFICIENT_FUNDS,
                    available_balance=available_balance,
                    asset=transfer.asset,
                    from_exchange=transfer.from_exchange,
                    required_amount=transfer.qty + fee,
                )
                return False

    def _simulate_execution_price(
        self, order: Order, data: MultiLevelMarketData
    ) -> tuple[float, int]:
        """Simulate the execution price of an order based on latest candle."""
        _, last_price = data.get_value_from_candle(
            order.exchange, order.pair, CandleFocus.CLOSE.value, index=-1
        )
        # Market orders are just executed at the latest price
        if order.order_type == OrderType.MARKET:
            return last_price, data.last_timestamp
        elif order.order_type == OrderType.LIMIT:
            if order.side == OrderSide.BUY:
                if last_price <= order.order_price:
                    return last_price, data.last_timestamp
            elif order.side == OrderSide.SELL:
                if last_price >= order.order_price:
                    return last_price, data.last_timestamp
            return None, None
