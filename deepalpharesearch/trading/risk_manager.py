from typing import Dict, List

from deepalpharesearch.trading.enums import RiskMetricsType
from deepalpharesearch.trading.order import Order
from deepalpharesearch.trading.portfolio import Portfolio


class RiskManager:
    """Risk management system for trading strategies.

    This class handles risk management operations including exposure limits,
    order validation, and automatic risk control orders such as take profit,
    stop loss, and rebalancing orders.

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
        self._realized_pnl = {}
        self._unrealized_pnl = {}
        self._open_orders = {}
        self._pnl_guardrails_orders = {}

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

    def set_global_take_profit(self, take_profit: float) -> None:
        """Set the global take profit percentage.

        Args:
        ----
            take_profit: Take profit percentage as a decimal (e.g., 0.2 for 20%).

        """
        self.global_take_profit = take_profit

    def set_global_stop_loss(self, stop_loss: float) -> None:
        """Set the global stop loss percentage.

        Args:
        ----
            stop_loss: Stop loss percentage as a decimal (e.g., -0.2 for -20%).

        """
        self.global_stop_loss = stop_loss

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

    def update_pnl(
        self, 
        portfolio: Portfolio, 
        timestamp: int,
        current_market_prices: Dict[str, float]) -> None:
        """Update the take profits for the portfolio.
        
        Args:
        ----
            portfolio: The portfolio to analyze.
            timestamp: Timestamp for the take profits calculation.
            current_market_prices: Current market prices for all assets.
        """
        self._realized_pnl[timestamp] = {}
        for position in portfolio.positions:
            self._realized_pnl[timestamp][position.id] = position.realised_pnl

        for position in portfolio.positions:
            unrealized_pnl = position.get_unrealized_pnl(current_market_prices)
            self._unrealized_pnl[timestamp][position.id] = unrealized_pnl

            unrealized_pnl_percentage = unrealized_pnl / position.qty
            if (unrealized_pnl_percentage > self.individual_take_profit) or \
                (unrealized_pnl_percentage < self.individual_stop_loss):
                order = Order(
                    pair=position.pair,
                    direction=OrderDirection.SHORT,
                    qty=position.qty,
                    type=OrderType.MARKET,
                    exchange=position.exchange,
                )
                self._pnl_guardrails_orders.append(order)

    # def update_risk_metrics(
    #     self,
    #     portfolio: Portfolio,
    #     open_orders: List[Order],
    #     current_market_prices: Dict[str, float],
    #     timestamp: int,
    #     type: RiskMetricsType,
    # ) -> None:
    #     """Update risk metrics for the portfolio.

    #     Args:
    #     ----
    #         portfolio: The portfolio to analyze.
    #         open_orders: List of currently open orders.
    #         current_market_prices: Current market prices for all assets.
    #         timestamp: Timestamp for the risk metrics calculation.
    #         type: Type of risk metrics (PRE_TRADE or POST_TRADE).

    #     """
    #     self._open_orders[timestamp] = open_orders

    #     self._exposures[timestamp] = portfolio.get_exposures(current_market_prices)
        
    #     self._realized_pnl[timestamp] = {}
    #     for position in portfolio.positions:
    #         self._realized_pnl[timestamp][position.id] = position.realised_pnl

    #     self._unrealized_pnl[timestamp] = {}
    #     for position in portfolio.positions:
    #         unrealized_pnl = position.get_unrealized_pnl(current_market_prices)
    #         self._unrealized_pnl[timestamp][position.id] = unrealized_pnl
            
    #         unrealized_pnl_percentage = unrealized_pnl / position.qty

    #         if (unrealized_pnl_percentage > self.individual_take_profit) or \
    #             (unrealized_pnl_percentage < self.individual_stop_loss):

    #             # Generating an order to close the position
    #             order = Order(
    #                 pair=position.pair,
    #                 direction=OrderDirection.SHORT,
    #                 qty=position.qty,
    #                 type=OrderType.MARKET,
    #                 exchange=position.exchange,
    #             )
    #             self.logger.info(
    #                 f"Automatically closing position with  {unrealized_pnl_percentage} % unrealized pnl.")
                
    #             self._guardrail_orders.append(order)


    def generate_rebalance_orders(self) -> List[Order]:
        """Generate rebalancing orders to maintain target portfolio allocation.

        Returns:
        -------
            List of rebalancing orders to be executed.

        """
        pass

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
