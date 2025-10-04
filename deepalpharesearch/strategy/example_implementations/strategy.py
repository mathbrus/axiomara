import logging
import time
from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import Type, ClassVar

from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.enums import RunningMode, RiskMetricsType
from deepalpharesearch.trading.manager import TradingManager
from deepalpharesearch.trading.orderbook import Orderbook
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.trading.risk_manager import RiskManager


class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support. It provides default values for
    optional parameters and enforces type validation through Pydantic.

    Attributes
    ----------
        global_take_profit: Global take profit percentage
        global_stop_loss: Global stop loss percentage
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
    global_take_profit: float = Field(0.2, description="Global take profit percentage")
    global_stop_loss: float = Field(0.2, description="Global stop loss percentage")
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
        trading_manager = TradingManager(orderbook=orderbook, portfolio=portfolio)
        self.trading_manager = trading_manager

        self.risk_manager = RiskManager(
            portfolio_currency=self.trading_manager.portfolio.portfolio_currency,
        )
        self.risk_manager.set_max_single_exposure(self.parameters.max_single_exposure)
        self.risk_manager.set_max_open_orders(self.parameters.max_open_orders)
        self.risk_manager.set_global_take_profit(self.parameters.global_take_profit)
        self.risk_manager.set_global_stop_loss(self.parameters.global_stop_loss)
        self.risk_manager.set_rebalance_exchange(self.parameters.rebalance_exchange)

        self.signals = []
        self.candidates_orders = []
        self.data = None
        self.current_cycle_timestamp = None
        self.current_market_prices = None

        self.running_mode = running_mode

        # Child classes can add custom attributes
        self.custom_attributes = {}

    def run_cycle(self, data: MultiLevelMarketData):

        self.execution_start_timestamp = time.time()

        self.update_data(data)

        self.preprocess_data()
        self.on_preprocess_data()

        self.compute_pre_trade_metrics()
        self.on_compute_pre_trade_metrics()

        self.apply_guardrails()
        self.on_apply_guardrails()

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

    def compute_pre_trade_metrics(self):
        """Compute the pre-trade risk management metrics."""
        self.risk_manager.update_risk_metrics(
            portfolio=self.trading_manager.portfolio,
            current_market_prices=self.current_market_prices,
            timestamp=self.current_cycle_timestamp,
            type=RiskMetricsType.PRE_TRADE,
        )

        # The lines commented out below will be implemented in the risk manager
        # As part of the update_risk_metrics method

        # pre_trade_exposures = self.trading_manager.portfolio.get_exposures(
        #     self.current_usdt_market_prices
        # )
        # pnl = self.trading_manager.portfolio.get_pnl(
        #     self.current_usdt_market_prices
        # )
        # self.risk_manager.add_pre_trade_exposures(
        #     timestamp=self.current_cycle_timestamp,
        #     exposures=pre_trade_exposures
        #     )
        # self.risk_manager.add_pnl(
        #     timestamp=self.current_cycle_timestamp,
        #     pnl=pnl
        #     )

        open_orders = self.trading_manager.orderbook.submitted_orders
        self.risk_manager.update_open_orders(
            timestamp=self.current_cycle_timestamp, open_orders=open_orders
        )

    def apply_guardrails(self):
        # We execute the guardrails orders without any risk checks
        take_profit_orders = self.risk_manager.generate_take_profit_orders()
        stop_loss_orders = self.risk_manager.generate_stop_loss_orders()
        for order in [*take_profit_orders, *stop_loss_orders]:
            self.trading_manager.orderbook.add_order(order)
        self.trading_manager.orderbook.submit_all_pending_orders(
            timestamp=self.current_cycle_timestamp
        )

        rebalance_orders = self.risk_manager.generate_rebalance_orders()
        for order in rebalance_orders:
            self.trading_manager.orderbook.add_order(order)
        self.trading_manager.orderbook.submit_all_pending_orders(
            timestamp=self.current_cycle_timestamp
        )

        # In backtesting mode, orders execution is simulated
        if self.running_mode == RunningMode.BACKTESTING:
            self.trading_manager.simulate_orders_execution(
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

    def on_compute_pre_trade_metrics(self):
        pass

    def on_apply_guardrails(self):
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
