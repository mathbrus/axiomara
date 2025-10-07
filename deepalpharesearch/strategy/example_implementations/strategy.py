import logging
import time
from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import Type, ClassVar

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.enums import RunningMode, RiskMetricsType
from deepalpharesearch.trading.orderbook import Orderbook
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.risk_manager import RiskManager
from deepalpharesearch.trading.trading_manager import TradingManager


class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support. It provides default values for
    optional parameters and enforces type validation through Pydantic.

    Attributes
    ----------
        individual_take_profit: Individual position take profit percentage
        individual_stop_loss: Individual position stop loss percentage
        max_single_exposure: Max exposure to single asset
        max_open_orders: Max number of open orders
        rebalance_exchange: Exchange to rebalance on
        parameters: Strategy parameters
        trading_manager: Trading manager
        risk_manager: Risk manager
        signals: List of signals
        candidates_orders: List of candidate orders
        data: Market data
        current_cycle_timestamp: Current cycle timestamp
        current_market_prices: Current market prices
        running_mode: Running mode
        custom_attributes: Custom attributes

    """

    # Required parameters for all strategies

    # Optional parameters with defaults
    individual_take_profit: float = Field(
        0.2, description="Individual position take profit percentage"
    )
    individual_stop_loss: float = Field(
        0.2, description="Individual position stop loss percentage"
    )
    max_single_exposure: float = Field(0.2, description="Max exposure to single asset")
    max_open_orders: int = Field(10, description="Max number of open orders")
    rebalance_exchange: str = Field("binance", description="Exchange to rebalance on")


class BaseStrategy(ABC):

    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters
    version: str = None
    description: str = None

    def __init__(self, portfolio: Portfolio, running_mode: RunningMode, **kwargs):
        self.logger = logging.getLogger(__name__)

        # Validate parameters using the specific model for this strategy
        self.parameters = self.parameters_model(**kwargs)

        orderbook = Orderbook()
        trading_manager = TradingManager(
            orderbook=orderbook, portfolio=portfolio, running_mode=running_mode
        )
        self.trading_manager = trading_manager

        self.risk_manager = RiskManager(
            portfolio_currency=self.trading_manager.portfolio.portfolio_currency,
        )
        self.risk_manager.set_individual_take_profit(
            self.parameters.individual_take_profit
        )
        self.risk_manager.set_individual_stop_loss(self.parameters.individual_stop_loss)
        self.risk_manager.set_max_single_exposure(self.parameters.max_single_exposure)
        self.risk_manager.set_max_open_orders(self.parameters.max_open_orders)
        self.risk_manager.set_rebalance_exchange(self.parameters.rebalance_exchange)

        self.signals = []
        self.candidates_orders = []
        self.data = None
        self.current_cycle_timestamp = None
        self.current_market_prices = None

        self.pnl_guardrails_orders = []
        self.exposures_guardrails_orders = []
        self.open_orders_to_cancel = []

        # Child classes can add custom attributes
        self.custom_attributes = {}

    def run_cycle(self, data: MultiLevelMarketData):

        self.execution_start_timestamp = time.time()

        self.update_data(data)

        self.preprocess_data()
        self.on_preprocess_data()

        self.update_open_orders()
        self.on_update_open_orders()
        self.apply_open_orders_guardrails()

        self.update_pnl()
        self.on_update_pnl()
        self.apply_pnl_guardrails()

        self.update_exposures()
        self.on_update_exposures()
        self.apply_exposures_guardrails()

        # Main strategy logic
        self.generate_signals()

        self.generate_orders()
        self.on_generate_orders()

        self.validate_orders()
        self.on_validate_orders()

        self.submit_orders()
        self.on_submit_orders()

        self.compute_post_trade_metrics()
        self.on_compute_post_trade_metrics()

        self.log_cycle()
        self.on_log_cycle()

        self.cleanup()
        self.on_cleanup()

    # -------- Base implementations --------

    def update_data(self, data):
        """Replaces the data with the latest market data."""
        self.data = data
        self.current_market_prices = self.data.get_current_market_prices(
            portfolio_currency=self.trading_manager.portfolio.portfolio_currency,
        )

    def preprocess_data(self):
        """Preprocesses the data to be used in the strategy."""
        self.current_cycle_timestamp = self.data.last_timestamp

    def update_open_orders(self):
        """Pre-trade risk management : Update the open orders for the portfolio."""

        open_orders = self.trading_manager.orderbook.submitted_orders
        self.open_orders_to_cancel = self.risk_manager.update_open_orders(
            timestamp=self.current_cycle_timestamp, open_orders=open_orders
        )

    def apply_open_orders_guardrails(self):
        """Apply the open orders guardrails to the portfolio."""
        self.trading_manager.cancel_orders(self.open_orders_to_cancel)

    def update_pnl(self):
        """Pre-trade risk management : Update the pnl for the portfolio."""
        self.pnl_guardrails_orders = self.risk_manager.update_pnl(
            portfolio=self.trading_manager.portfolio,
            current_market_prices=self.current_market_prices,
            timestamp=self.current_cycle_timestamp,
        )

    def apply_pnl_guardrails(self):
        """Apply the pnl guardrails to the portfolio."""
        self.trading_manager.add_orders(self.pnl_guardrails_orders)
        self.trading_manager.submit_all_pending_orders(
            timestamp=self.current_cycle_timestamp
        )

    def update_exposures(self):
        """Pre-trade risk management : Update the exposures for the portfolio."""
        self.exposures_guardrails_orders = self.risk_manager.update_exposures(
            portfolio=self.trading_manager.portfolio,
            current_market_prices=self.current_market_prices,
            timestamp=self.current_cycle_timestamp,
            rebalance_exchange=self.parameters.rebalance_exchange,
        )

    def apply_exposures_guardrails(self):
        """Apply the exposures guardrails to the portfolio."""
        self.trading_manager.add_orders(self.exposures_guardrails_orders)
        self.trading_manager.submit_all_pending_orders(
            timestamp=self.current_cycle_timestamp
        )

    def generate_orders(self):
        for signal in self.signals:
            order = signal.to_order()
            if order is not None:
                self.candidates_orders.append(order)

    def validate_orders(self):
        # Make sure that the orders are within the risk limits
        validated_orders = self.risk_manager.validate_orders(self.candidates_orders)
        for order in validated_orders:
            self.trading_manager.orderbook.add_order(order)

    def submit_orders(self):
        self.trading_manager.orderbook.submit_all_pending_orders(
            timestamp=self.current_cycle_timestamp
        )

        # In backtesting mode, orders execution is simulated
        if self.running_mode == RunningMode.BACKTESTING:
            self.trading_manager.simulate_orders_execution(
                timestamp=self.current_cycle_timestamp
            )

    def compute_post_trade_metrics(self):
        """Compute the post-trade risk management metrics."""
        self.risk_manager.update_risk_metrics(
            portfolio=self.trading_manager.portfolio,
            current_market_prices=self.current_market_prices,
            timestamp=self.current_cycle_timestamp,
            type=RiskMetricsType.POST_TRADE,
        )

    def log_cycle(self):
        execution_time = time.time() - self.execution_start_timestamp
        self.logger.info(f"Cycle execution time: {execution_time} milliseconds.")

    def cleanup(self):
        # Reset temporary state variables
        self.signals = []
        self.candidates_orders = []

    # -------- Mandatory child override --------
    @abstractmethod
    def generate_signals(self):
        """User must implement strategy logic"""
        pass

    # -------- Optional hooks --------
    def on_preprocess_data(self):
        pass

    def on_update_open_orders(self):
        pass

    def on_update_pnl(self):
        pass

    def on_update_exposures(self):
        pass

    def on_validate_orders(self):
        pass

    def on_submit_orders(self):
        pass

    def on_compute_post_trade_metrics(self):
        pass

    def on_log_cycle(self):
        pass

    def on_cleanup(self):
        pass
