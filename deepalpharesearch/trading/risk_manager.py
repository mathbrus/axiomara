import logging
from typing import Dict, List

from deepalpharesearch.trading.enums import OrderDirection, OrderType
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.utils import create_pair


class RiskManager:
    """Risk management system for trading strategies.

    This class handles risk management operations including exposure limits,
    order validation, and automatic risk control orders such as take profit,
    stop loss, and rebalancing orders.

    It follows a cycle-based logic, with updated data at the beginning of a trading cycle.

    Attributes
    ----------
        portfolio_currency: The portfolio currency for risk calculations.
        max_single_exposure: The maximum exposure allowed to a single asset.
        max_open_orders: The maximum number of open orders allowed.
        global_take_profit: The global take profit percentage.
        global_stop_loss: The global stop loss percentage.
        rebalance_exchange: The exchange to use for rebalancing operations.

    """

    def __init__(self, portfolio_currency: str):
        """Initialize the risk manager.

        Args:
        ----
            portfolio_currency: The portfolio currency for risk calculations.

        """
        self.logger = logging.getLogger(__name__)
        self.portfolio_currency = portfolio_currency
        self.max_single_exposure = None
        self.max_open_orders = None
        self.global_take_profit = None
        self.global_stop_loss = None
        self.rebalance_exchange = None

        self._exposures = {}
        self._assets_qty = {}
        self._realized_pnl = {}
        self._unrealized_pnl = {}
        self._open_orders = {}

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

    def set_rebalance_exchange(self, exchange: str) -> None:
        """Set the exchange to use for rebalancing operations.

        Args:
        ----
            exchange: Exchange name for rebalancing.

        """
        self.rebalance_exchange = exchange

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
        """Update the pnl tracking for the portfolio and generate guardrail orders if needed.

        Args:
        ----
            portfolio: The portfolio to analyze.

        Returns:
        -------
            List of pnl guardrail orders to be executed.

        """
        self._realized_pnl[self._current_cycle_timestamp] = {}
        for position in portfolio.positions:
            self._realized_pnl[self._current_cycle_timestamp][position.id] = position.realised_pnl

        pnl_guardrails_orders = []

        for position in portfolio.positions:
            unrealized_pnl = position.get_unrealized_pnl(self._current_market_prices)
            self._unrealized_pnl[self._current_cycle_timestamp][position.id] = unrealized_pnl

            unrealized_pnl_percentage = unrealized_pnl / position.qty
            if (unrealized_pnl_percentage > self.individual_take_profit) or (
                unrealized_pnl_percentage < self.individual_stop_loss
            ):
                order = Order(
                    pair=position.pair,
                    direction=OrderDirection.SHORT,
                    qty=position.qty,
                    type=OrderType.MARKET,
                    exchange=position.exchange,
                    creation_ts=self._current_cycle_timestamp,
                )
                pnl_guardrails_orders.append(order)
                self.logger.info(
                    f"Generated pnl guardrail order for {position.pair} given "
                    f"{unrealized_pnl_percentage} % of unrealized pnl."
                )

        return pnl_guardrails_orders

    def update_exposures(
        self,
        portfolio: Portfolio,
        rebalance_exchange: str,
    ) -> List[Order]:
        """Update the exposures tracking for the portfolio and generate guardrail orders if needed.

        Args:
        ----
            portfolio: The portfolio to analyze.
            rebalance_exchange: The exchange to rebalance on.

        Returns:
        -------
            List of exposures guardrail orders to be executed.

        """

        # TODO : this is an oversimplification, it only works if the rebalance exchange
        # has enough assets to be able to sell all the required rebalance amount.

        total_portfolio_value = portfolio.get_total_value(self._current_market_prices)
        self._exposures[self._current_cycle_timestamp] = portfolio.get_exposures(
            self._current_market_prices, total_portfolio_value
        )
        self._assets_qty[self._current_cycle_timestamp] = portfolio.get_assets_qty()

        exposures_guardrails_orders = []

        for asset in self._exposures[self._current_cycle_timestamp].keys():
            if self._exposures[self._current_cycle_timestamp][asset] > self.max_single_exposure:
                max_allowed_qty = (
                    self.max_single_exposure
                    * total_portfolio_value
                    / self._current_market_prices[asset]
                )
                qty_to_sell = self._assets_qty[self._current_cycle_timestamp][asset] - max_allowed_qty
                pair_to_sell = create_pair(asset, self.portfolio_currency)
                order = Order(
                    pair=pair_to_sell,
                    direction=OrderDirection.SHORT,
                    qty=qty_to_sell,
                    type=OrderType.MARKET,
                    exchange=rebalance_exchange,
                    creation_ts=self._current_cycle_timestamp,
                )
                exposures_guardrails_orders.append(order)
                self.logger.info(
                    f"Generated exposures guardrail order for {pair_to_sell} given "
                    f"{self._exposures[self._current_cycle_timestamp][asset]} % of exposure."
                )
        return exposures_guardrails_orders

    def update_open_orders(
        self,
        open_orders: List[Order]
    ) -> List[Order]:
        """Update the open orders tracking for the portfolio
        and generate the list of orders to cancel.

        Args:
        ----
            open_orders: List of open orders to update.

        """
        self._open_orders[self._current_cycle_timestamp] = open_orders

        orders_to_cancel = []

        # Cancel orders that are older than the max_orders_age
        for order in open_orders:
            if order.creation_ts < self._current_cycle_timestamp - self.max_orders_age:
                orders_to_cancel.append(order)

        # If we still have too many open orders, cancel the oldest ones
        if (len(open_orders) - len(orders_to_cancel)) > self.max_open_orders:
            sorted_open_orders = sorted(open_orders, key=lambda x: x.creation_ts)
            orders_to_cancel.extend(sorted_open_orders[: -self.max_open_orders])

        return orders_to_cancel

    def validate_orders(self, candidate_orders: List[Order]) -> List[Order]:
        """Validate candidate orders against risk management rules.

        Args:
        ----
            candidate_orders: List of orders to validate.

        Returns:
        -------
            List of validated orders that pass risk checks.

        """
        pass

    def clear(self):
        """Clear the risk manager's temporary state."""
        self._guardrail_orders = []
