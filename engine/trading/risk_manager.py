import logging
from typing import Dict, List

from engine.trading.enums import OrderSide, OrderType
from engine.trading.order import Order
from engine.trading.portfolio import Portfolio
from engine.utils import NestedDict
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey


class RiskManager:
    """Risk management system for trading strategies.

    This class handles risk management operations including exposure limits,
    order validation, and automatic risk control orders such as take profit,
    stop loss, and rebalancing orders. It provides comprehensive risk controls
    to protect the portfolio from excessive losses and maintain proper
    position sizing.

    It follows a cycle-based logic, with updated data
    at the beginning of a trading cycle.

    Attributes
    ----------
        logger: The event logger for recording risk management operations.
        portfolio_currency: The portfolio currency for risk calculations.
        max_single_exposure: The maximum exposure allowed to a single asset.
        max_open_orders: The maximum number of open orders allowed.
        max_orders_age: The maximum age (in milliseconds) of an open order
            before it is canceled. If None, orders are never canceled by age.
        global_take_profit: The global take profit percentage.
        global_stop_loss: The global stop loss percentage.

    """

    def __init__(self, portfolio_currency: str):
        """Initialize the risk manager.

        Args:
        ----
            portfolio_currency: The portfolio currency for risk calculations.

        """
        logger = logging.getLogger(__name__)
        self.logger = EventLogger(logger)
        self.portfolio_currency = portfolio_currency
        self.max_single_exposure = None
        self.max_open_orders = None
        self.max_orders_age = None
        self.global_take_profit = None
        self.global_stop_loss = None

        self._exposures = {}
        self._balances = {}
        self._realized_pnl = {}
        self._unrealized_pnl = NestedDict()

        self._current_market_prices = None
        self._current_cycle_timestamp = None

    def set_max_single_exposure(self, max_exposure: float) -> None:
        """Set the maximum exposure allowed to a single asset.

        Args:
        ----
            max_exposure: Maximum exposure as a decimal (e.g., 0.2 for 20%).

        """
        self.max_single_exposure = max_exposure

    def set_max_open_orders(self, max_orders: int) -> None:
        """Set the maximum number of open orders allowed.

        Args:
        ----
            max_orders: Maximum number of open orders.

        """
        self.max_open_orders = max_orders

    def set_max_orders_age(self, max_orders_age: int) -> None:
        """Set the maximum age of an open order before it is canceled.

        Args:
        ----
            max_orders_age: Maximum order age in milliseconds.
                If None, orders are never canceled based on age.

        """
        self.max_orders_age = max_orders_age

    def set_individual_take_profit(self, take_profit: float) -> None:
        """Set the individual position take profit percentage.

        Args:
        ----
            take_profit: Take profit percentage as a decimal (e.g., 0.2 for 20%).

        """
        self.individual_take_profit = take_profit

    def set_individual_stop_loss(self, stop_loss: float) -> None:
        """Set the individual position stop loss percentage.

        Args:
        ----
            stop_loss: Stop loss percentage as a decimal (e.g., -0.2 for -20%).

        """
        self.individual_stop_loss = stop_loss

    def update_market_prices(self, current_market_prices: Dict[str, float]) -> None:
        """Update the current market prices for risk calculations.

        Args:
        ----
            current_market_prices: Current market prices for all assets.

        """
        self._current_market_prices = current_market_prices

    def update_cycle_timestamp(self, current_cycle_timestamp: int) -> None:
        """Update the current cycle timestamp for risk calculations.

        Args:
        ----
            current_cycle_timestamp: Current cycle timestamp.

        """
        self._current_cycle_timestamp = current_cycle_timestamp

    def update_pnl(
        self,
        portfolio: Portfolio,
    ) -> List[Order]:
        """Update the pnl tracking for the portfolio,
        and generate guardrail orders if needed.

        Args:
        ----
            portfolio: The portfolio to analyze.

        Returns:
        -------
            List of pnl guardrail orders to be executed.

        """
        self._realized_pnl[self._current_cycle_timestamp] = {}
        for position in portfolio.positions:
            self._realized_pnl[self._current_cycle_timestamp][
                position.id
            ] = position.realised_pnl

        pnl_guardrails_orders = []

        for position in portfolio.positions:
            unrealized_pnl = position.get_unrealized_pnl(self._current_market_prices)
            self._unrealized_pnl[self._current_cycle_timestamp][
                position.id
            ] = unrealized_pnl

            unrealized_pnl_percentage = unrealized_pnl / position.value
            if (unrealized_pnl_percentage > self.individual_take_profit) or (
                unrealized_pnl_percentage < self.individual_stop_loss
            ):
                order = Order(
                    pair=position.pair,
                    side=OrderSide.SELL,
                    qty=position.qty,
                    order_type=OrderType.MARKET,
                    exchange=position.exchange,
                    creation_ts=self._current_cycle_timestamp,
                )
                pnl_guardrails_orders.append(order)
                self.logger.log(
                    LogKey.RISK_MANAGER_PNL_GUARDRAIL_ORDER_GENERATED,
                    pair=position.pair,
                    unrealized_pnl_percentage=unrealized_pnl_percentage,
                )

        return pnl_guardrails_orders

    def update_exposures(
        self,
        portfolio: Portfolio,
    ) -> List[Order]:
        """Update the exposures tracking for the portfolio,
        and generate guardrail orders if needed.

        Args:
        ----
            portfolio: The portfolio to analyze.

        Returns:
        -------
            List of exposures guardrail orders to be executed.

        """
        exposures_guardrails_orders = []
        total_portfolio_value = portfolio.get_total_value(self._current_market_prices)
        self._exposures[self._current_cycle_timestamp] = portfolio.get_exposures(
            self._current_market_prices, total_portfolio_value
        )
        self._balances[self._current_cycle_timestamp] = portfolio.get_all_balances()

        for asset in self._exposures[self._current_cycle_timestamp].keys():
            if (
                self._exposures[self._current_cycle_timestamp][asset]
                > self.max_single_exposure
            ):
                max_allowed_balance = (
                    self.max_single_exposure
                    * total_portfolio_value
                    / self._current_market_prices[asset]
                )
                balance_delta = (
                    self._balances[self._current_cycle_timestamp][asset]
                    - max_allowed_balance
                )

                positions = [
                    pos for pos in portfolio.positions if pos.base_asset == asset
                ]
                for position in positions:
                    qty_to_sell = min(position.qty, balance_delta)

                    exposures_guardrails_orders.append(
                        Order(
                            pair=position.pair,
                            side=OrderSide.SELL,
                            qty=qty_to_sell,
                            order_type=OrderType.MARKET,
                            exchange=position.exchange,
                            creation_ts=self._current_cycle_timestamp,
                        )
                    )
                    balance_delta -= qty_to_sell

                    if balance_delta == 0:
                        break

                self.logger.log(
                    LogKey.RISK_MANAGER_EXPOSURE_GUARDRAIL_ORDERS_GENERATED,
                    number_exposure_guardrails_orders=len(exposures_guardrails_orders),
                    asset=asset,
                    exposure=self._exposures[self._current_cycle_timestamp][asset],
                )
        return exposures_guardrails_orders

    def update_open_orders(self, open_orders: List[Order]) -> List[Order]:
        """Update the open orders tracking for the portfolio
        and generate the list of orders to cancel.

        Args:
        ----
            open_orders: List of open orders to update.

        """
        orders_to_cancel = []

        if self.max_orders_age is None:
            return orders_to_cancel

        # Cancel orders that are older than the max_orders_age
        for order in open_orders:
            if order.creation_ts < self._current_cycle_timestamp - self.max_orders_age:
                orders_to_cancel.append(order)

        return orders_to_cancel

    def validate_orders(self, candidate_orders: List[Order]) -> List[Order]:
        """Validate candidate orders against risk management rules.

        Args:
        ----
            candidate_orders: List of candidate orders to validate.

        Returns:
        -------
            List of validated candidate orders.

        """
        if self.max_open_orders is None:
            validated_orders = candidate_orders
            return validated_orders

        # If we have too many open orders, cancel the oldest ones
        if len(candidate_orders) > self.max_open_orders:
            sorted_candidate_orders = sorted(
                candidate_orders, key=lambda x: x.creation_ts
            )
            validated_orders = sorted_candidate_orders[-self.max_open_orders :]
        else:
            validated_orders = candidate_orders

        return validated_orders
