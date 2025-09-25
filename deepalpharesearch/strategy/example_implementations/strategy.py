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
    rebalance_asset: str = Field('USDT', description="Asset to rebalance to")
    rebalance_exchange: str = Field('binance', description="Exchange to rebalance on")


class BaseStrategy(ABC):

    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters
    version: str = None
    description: str = None

    def __init__(
        self, 
        initial_portfolio: Portfolio,
        engine: TradingEngine,
        orderbook: Orderbook,
        **kwargs
        ):
        # Validate parameters using the specific model for this strategy
        self.parameters = self.parameters_model(**kwargs)

        self.portfolio = initial_portfolio
        self.trading_engine = engine
        self.orderbook = orderbook

        self.global_take_profit = self.parameters.global_take_profit
        self.global_stop_loss = self.parameters.global_stop_loss
        self.max_single_exposure = self.parameters.max_single_exposure
        self.max_open_orders = self.parameters.max_open_orders
        self.rebalance_asset = self.parameters.rebalance_asset
        self.rebalance_exchange = self.parameters.rebalance_exchange

        self.data = None

    def run_cycle(self, data: MultiLevelMarketData):

        self.initialize_portfolio()

        self.update_data(data)

        self.preprocess_data()
        self.on_preprocess_data()

        self.compute_early_metrics()
        self.on_compute_early_metrics()
            
        self.rebalance_portfolio()
        self.on_rebalance_portfolio()

        # # 4. Generate signals (mandatory child override)
        # signals = self.generate_signals(data, self.portfolio)

        # # 5. Order generation
        # orders = self.create_orders(signals)
        # orders = self.on_order_generation(orders, self.portfolio_state)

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
    def initialize_portfolio(self):
        pass

    def update_data(self, data):
        self.data = data

    def preprocess_data(self):
        self.last_timestamp = self.data.last_timestamp

    def compute_early_metrics(self):
        self.last_exposures = self.portfolio.get_exposures()
        self.last_pnl = self.portfolio.get_pnl()
        self.exposures[self.last_timestamp] = self.last_exposures
        self.pnl[self.last_timestamp] = self.last_pnl

    def rebalance_portfolio(self):
        for asset, exposure in self.last_exposures.items():
            if exposure > self.parameters.max_single_exposure:
                sell_qty = exposure - self.parameters.max_single_exposure
                pair = f"{asset}/{self.rebalance_asset}"
                sell_order = Order(
                    pair=pair, 
                    direction=OrderDirection.SELL, 
                    qty=sell_qty, 
                    type=OrderType.MARKET, 
                    exchange=self.rebalance_exchange)
                self.orderbook.add_order(sell_order)

        self.trading_engine.execute_and_clear_orderbook(timestamp=self.last_timestamp)

    def create_orders(self, signals):
        # Default conversion signals -> orders
        return signals

    def risk_check(self, orders):
        # Default risk checks (leverage, concentration, etc.)
        return orders

    def execute_orders(self, orders):
        # Live: API send | Backtest: simulate
        return orders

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
    def on_order_generation(self): pass
    def on_risk_check(self): pass
    def on_execution(self): pass
    def on_post_trade(self): pass
    def on_log(self): pass
    def on_cleanup(self): pass