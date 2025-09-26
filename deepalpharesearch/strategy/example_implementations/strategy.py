from abc import ABC, abstractmethod

class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support. It provides default values for
    optional parameters and enforces type validation through Pydantic.

    Attributes
    ----------
        global_take_profit: Global take profit percentage
        global_stop_loss: Global stop loss percentage

    """

    # Required parameters for all strategies

    # Optional parameters with defaults
    global_take_profit: float = Field(0.2, description="Global take profit percentage")
    global_stop_loss: float = Field(0.2, description="Global stop loss percentage")
    max_single_exposure: float = Field(0.2, description="Max exposure to single asset")
    max_open_orders: int = Field(10, description="Max number of open orders")
    base_asset: str = Field('USDT', description="Base asset for the portfolio")
    rebalance_exchange: str = Field('binance', description="Exchange to rebalance on")


class BaseStrategy(ABC):

    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters
    version: str = None
    description: str = None

    def __init__(
        self, 
        trading_engine: TradingEngine,
        **kwargs
        ):
        # Validate parameters using the specific model for this strategy
        self.parameters = self.parameters_model(**kwargs)

        # Setting up initial parameters - can be overridden in hooks
        self.base_asset = self.parameters.base_asset

        self.risk_manager = RiskManager()
        self.risk_manager.set_max_single_exposure(self.parameters.max_single_exposure)
        self.risk_manager.set_max_open_orders(self.parameters.max_open_orders)
        self.risk_manager.set_global_take_profit(self.parameters.global_take_profit)
        self.risk_manager.set_global_stop_loss(self.parameters.global_stop_loss)
        self.risk_manager.set_base_asset(self.base_asset)
        self.risk_manager.set_rebalance_exchange(self.parameters.rebalance_exchange)

        self.trading_engine = trading_engine
        self.trading_engine.portfolio.set_base_asset(self.base_asset)
        self.trading_engine.portfolio.set_rebalance_exchange(self.rebalance_exchange)

        self.signals = []
        self.candidates_orders = []
        self.data = None

    def run_cycle(self, data: MultiLevelMarketData):

        # self.initialize_portfolio()

        self.update_data(data)

        self.preprocess_data()
        self.on_preprocess_data()

        self.compute_early_metrics()
        self.on_compute_early_metrics()
            
        self.rebalance_portfolio()
        self.on_rebalance_portfolio()

        # Main strategy logic
        self.generate_signals()

        self.create_orders()
        self.on_create_orders()

        # # 6. Risk checks
        # validated_orders = self.risk_check(orders)
        # validated_orders = self.on_risk_check(validated_orders, self.portfolio_state)

        # # 7. Execution
        # executions = self.execute_orders(validated_orders)
        # self.on_execution(executions)

        # # 8. Post-trade checks
        # self.update_post_trade(executions)
        # self.on_post_trade(executions, self.portfolio_state)

        # # 9. Logging
        # self.log_cycle()
        # self.on_log(self.portfolio_state, executions)

        # # 10. Cleanup
        # self.cleanup()
        # self.on_cleanup()

    # -------- Base implementations --------
    # def initialize_portfolio(self):
    #     pass

    def update_data(self, data):
        """Replaces the data with the latest market data."""
        self.data = data

    def preprocess_data(self):
        """Preprocesses the data to be used in the strategy."""
        self.last_timestamp = self.data.last_timestamp

    def compute_early_metrics(self):
        self.last_exposures = self.trading_engine.portfolio.get_exposures()
        self.last_pnl = self.trading_engine.portfolio.get_pnl()
        self.risk_manager.add_exposures(
            timestamp=self.last_timestamp,
            exposures=self.last_exposures
            )
        self.risk_manager.add_pnl(
            timestamp=self.last_timestamp,
            pnl=self.last_pnl
            )

    def rebalance_portfolio(self):
        rebalance_orders = self.risk_manager.generate_rebalance_orders()

        # We execute the rebalance orders without any risk checks
        for order in rebalance_orders:
            self.trading_engine.orderbook.add_order(order)
        self.trading_engine.execute_and_clear_orderbook(timestamp=self.last_timestamp)

    def create_orders(self):
        for signal in self.signals:
            order = signal.to_order()
            if order is not None:
                self.candidates_orders.append(order)

    def risk_check(self):
        # Make sure that the orders are within the risk limits
        validated_orders = self.risk_manager.validate_orders(self.candidates_orders)
        for order in validated_orders:
            self.trading_engine.orderbook.add_order(order)

    def execute_orders(self):
        self.trading_engine.execute_and_clear_orderbook(timestamp=self.last_timestamp)

    def update_post_trade(self, executions):
        # Update portfolio with fills, slippage, realized P&L
        pass

    def log_cycle(self):
        # Log trades, portfolio, metrics
        pass

    def cleanup(self):
        # Reset temporary state
        pass

    # -------- Mandatory child override --------
    @abstractmethod
    def generate_signals(self, data, portfolio_state):
        """User must implement strategy logic"""
        pass

    # -------- Optional hooks --------
    def on_preprocess_data(self): pass
    def on_compute_early_metrics(self): pass
    def on_rebalance_portfolio(self): pass
    def on_risk_check(self): pass
    def on_execution(self): pass
    def on_post_trade(self): pass
    def on_log(self): pass
    def on_cleanup(self): pass