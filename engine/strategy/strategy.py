import logging
import time
from abc import ABC, abstractmethod
from typing import ClassVar, Optional, Type

from pydantic import BaseModel, Field, field_validator, model_validator

from engine.data.market_data import MultiLevelMarketData
from engine.trading.enums import (
    RebalancingStrategy,
    RunningMode,
)
from engine.trading.order import Order, OrderSide, OrderType
from engine.trading.portfolio import Portfolio
from engine.trading.rebalancer import Rebalancer
from engine.trading.risk_manager import RiskManager
from engine.trading.trading_manager import TradingManager
from engine.trading.utils import create_pair
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey


class BaseStrategyParameters(BaseModel):
    """Base class for strategy parameters.

    This class defines the common configuration parameters that all
    trading strategies must support. It provides default values for
    optional parameters and enforces type validation through Pydantic.

    Attributes
    ----------
        individual_take_profit: Individual position take profit percentage.
        individual_stop_loss: Individual position stop loss percentage.
        max_single_exposure: Max exposure to single asset.
        max_open_orders: Max number of open orders.
        max_orders_age: Max age (in milliseconds) of an open order before it
            is canceled. If None, open orders are never canceled by age.
        initial_allocation_assets: Non-portfolio-currency assets to buy
            before first cycle execution.
        initial_allocation_percentages: Percentage of initial investment to allocate
            to each of the initial_allocation_assets.
        rebalance_exchanges: Exchanges to rebalance on.
        rebalance_assets: Assets to rebalance.
        rebalancing_strategy: Strategy to use for base currency rebalancing
        rebalancing_strategy_margin: Margin above which the
            rebalancing strategy starts acting

    """

    # Required parameters for all strategies

    # Optional parameters with defaults
    individual_take_profit: float = Field(
        0.2, description="Individual position take profit percentage"
    )
    individual_stop_loss: float = Field(
        -0.2, description="Individual position stop loss percentage"
    )
    max_single_exposure: float = Field(0.2, description="Max exposure to single asset.")
    max_open_orders: int = Field(10, description="Max number of open orders.")
    max_orders_age: Optional[int] = Field(
        None,
        description="Max age (in milliseconds) of an open order before it is "
        "canceled. If None, open orders are never canceled by age.",
    )
    initial_allocation_assets: list = Field(
        ["BTC"],
        description="Non-portfolio-currency assets to buy "
        "before first cycle execution.",
    )
    initial_allocation_percentages: list = Field(
        [0.5],
        description="Percentage of initial investment to allocate to each "
        "of the initial_allocation_assets.",
    )
    rebalance_exchanges: list = Field(
        ["binance"], description="Exchanges to rebalance on."
    )
    rebalance_assets: list = Field(["USDT"], description="Assets to rebalance.")
    rebalancing_strategy: RebalancingStrategy = Field(
        RebalancingStrategy.UNIFORM,
        description="Strategy to use for base currency rebalancing.",
    )
    rebalancing_strategy_margin: float = Field(
        0.01, description="Margin above which the rebalancing strategy starts acting."
    )

    @field_validator("individual_stop_loss")
    def check_individual_stop_loss(cls, v: float) -> float:
        """Validate the individual_stop_loss parameter.

        This validator ensures that the individual_stop_loss is between -1 and 0.
        """
        if v < -1 or v >= 0:
            raise ValueError("individual_stop_loss must be between -1 and 0")
        return v

    @model_validator(mode="after")
    def check_initial_allocation_percentages(self):
        """Validate the initial_allocation_percentages parameter.

        This validator ensures that all values are between 0 and 1 and that the
        number of elements is equal to the number of initial_allocation_assets.
        """
        if len(self.initial_allocation_percentages) != len(
            self.initial_allocation_assets
        ):
            raise ValueError(
                "initial_allocation_percentages must have the "
                "same number of elements as initial_allocation_assets."
            )

        for percentage in self.initial_allocation_percentages:
            if percentage < 0 or percentage > 1:
                raise ValueError(
                    "initial_allocation_percentages must be between 0 and 1"
                )
        return self


class BaseStrategy(ABC):
    """Base class for all strategies.

    This class defines the common interface for all strategies.

    Attributes
    ----------
        parameters_model: The model for the strategy parameters
        version: The version of the strategy
        description: The description of the strategy
        logger: The logger for the strategy
        parameters: The parameters for the strategy
        trading_manager: The trading manager for the strategy
        risk_manager: The risk manager for the strategy
        signals: The signals for the strategy
        candidates_orders: The candidate orders for the strategy
        data: The data for the strategy
        running_mode: The running mode for the strategy
        pnl_guardrails_orders: Cycle specific pnl guardrails orders
        exposure_guardrails_orders: Cycle specific exposure guardrails orders
        open_orders_to_cancel: Cycle specific open orders guardrails orders


    """

    parameters_model: ClassVar[Type[BaseStrategyParameters]] = BaseStrategyParameters
    version: str = None
    description: str = None

    def __init__(
        self, portfolio: Portfolio, running_mode: RunningMode, **kwargs
    ) -> None:
        """Initialize the strategy.

        Args:
        ----
            portfolio: The portfolio to use for the strategy.
            running_mode: The running mode for the strategy.
            **kwargs: Additional keyword arguments for the strategy parameters.

        """
        logger = logging.getLogger(__name__)
        self.logger = EventLogger(logger)

        # Validate parameters using the specific model for this strategy
        self.parameters = self.parameters_model(**kwargs)

        trading_manager = TradingManager(portfolio=portfolio, running_mode=running_mode)
        self.trading_manager = trading_manager

        self.risk_manager = RiskManager(
            portfolio_currency=self.trading_manager.portfolio.portfolio_currency,
        )
        self.rebalancer = Rebalancer()

        self.risk_manager.set_individual_take_profit(
            self.parameters.individual_take_profit
        )
        self.risk_manager.set_individual_stop_loss(self.parameters.individual_stop_loss)
        self.risk_manager.set_max_single_exposure(self.parameters.max_single_exposure)
        self.risk_manager.set_max_open_orders(self.parameters.max_open_orders)
        self.risk_manager.set_max_orders_age(self.parameters.max_orders_age)
        self.rebalancer.set_rebalance_exchanges(self.parameters.rebalance_exchanges)
        self.rebalancer.set_rebalance_assets(self.parameters.rebalance_assets)
        self.rebalancer.set_rebalancing_strategy(self.parameters.rebalancing_strategy)
        self.rebalancer.set_rebalancing_strategy_margin(
            self.parameters.rebalancing_strategy_margin
        )

        self.signals = []
        self.candidates_orders = []
        self.data = None

        self.pnl_guardrails_orders = []
        self.exposure_guardrails_orders = []
        self.open_orders_to_cancel = []

        self.running_mode = running_mode

        # To verify that the data is compatible with the strategy
        # Child classes must fill self.required_eac
        self.required_eac = []

        self._is_initialized = False

    def run_cycle(self, data: MultiLevelMarketData) -> None:
        """Run a single cycle of the strategy.

        This is the main method of the strategy framework.

        Args:
        ----
            data: The data to use for the strategy.

        """
        self._execution_start_timestamp = time.time()

        self.update_data(data)

        self.preprocess_data()
        self.on_preprocess_data()

        if not self._is_initialized:
            self.apply_initial_assets_allocation()
            self._is_initialized = True

        self.update_rebalancing()
        self.on_update_rebalancing()
        self.apply_rebalancing()

        self.update_open_orders()
        self.on_update_open_orders()
        self.apply_open_orders_guardrails()

        self.update_pnl()
        self.on_update_pnl()
        self.apply_pnl_guardrails()

        self.update_exposures()
        self.on_update_exposures()
        self.apply_exposure_guardrails()

        # Main strategy logic
        self.generate_signals()

        self.generate_orders()
        self.on_generate_orders()

        self.validate_orders()
        self.on_validate_orders()

        self.submit_orders()
        self.on_submit_orders()

        self.log_cycle()
        self.on_log_cycle()

        self.cleanup()
        self.on_cleanup()

    # -------- Base implementations --------

    def update_data(self, data: MultiLevelMarketData) -> None:
        """Replaces the data with the latest market data."""
        self.data = data
        current_cycle_timestamp = self.data.last_timestamp
        current_market_prices = self.data.get_current_market_prices(
            portfolio_currency=self.trading_manager.portfolio.portfolio_currency,
        )
        self.risk_manager.update_market_prices(current_market_prices)
        self.risk_manager.update_cycle_timestamp(current_cycle_timestamp)

    def preprocess_data(self) -> None:
        """Preprocesses the data to be used in the strategy."""
        pass

    def apply_initial_assets_allocation(self) -> None:
        """Apply the initial assets allocation to the portfolio."""
        initial_assets_allocation_orders = []

        # For each exchange where the portfolio has a balance,
        # allocate the initial assets proportionally to the balance
        portfolio_balances = self.trading_manager.portfolio.portfolio_currency_balances
        for exchange in portfolio_balances.keys():
            for i, asset in enumerate(self.parameters.initial_allocation_assets):
                qty = (
                    portfolio_balances[exchange]
                    * self.parameters.initial_allocation_percentages[i]
                    / self.risk_manager._current_market_prices[asset]
                )
                pair = create_pair(
                    base_asset=asset,
                    quote_asset=self.trading_manager.portfolio.portfolio_currency,
                )
                order = Order(
                    pair=pair,
                    exchange=exchange,
                    qty=qty,
                    order_type=OrderType.MARKET,
                    side=OrderSide.BUY,
                )
                initial_assets_allocation_orders.append(order)

                self.logger.log(
                    LogKey.STRATEGY_INITIAL_ALLOCATION_ORDER_GENERATED,
                    allocation_percentage=self.parameters.initial_allocation_percentages[
                        i
                    ]
                    * 100,
                    portfolio_balance=portfolio_balances[exchange],
                    portfolio_currency=self.trading_manager.portfolio.portfolio_currency,
                    asset=asset,
                    exchange=exchange,
                    qty=qty,
                    price=self.risk_manager._current_market_prices[asset],
                )

        self.trading_manager.add_orders(initial_assets_allocation_orders)
        data = self.data if self.running_mode == RunningMode.BACKTESTING else None
        self.trading_manager.submit_all_pending_orders(data)

    def update_rebalancing(self) -> None:
        """Update the rebalancing for the portfolio by preparing transfers."""
        if len(self.parameters.rebalance_exchanges) > 1:
            self.rebalancing_transfers = self.rebalancer.update_rebalancing(
                portfolio=self.trading_manager.portfolio,
            )
        else:
            self.rebalancing_transfers = []

    def apply_rebalancing(self) -> None:
        """Apply the portfolio currency rebalancing transfer operations."""
        self.trading_manager.add_transfers(self.rebalancing_transfers)
        self.trading_manager.submit_all_pending_transfers(
            running_mode=self.running_mode, timestamp=self.data.last_timestamp
        )
        self.rebalancing_transfers = []

    def update_open_orders(self) -> None:
        """Pre-trade risk management : Update the open orders for the portfolio."""
        open_orders = self.trading_manager.orderbook.submitted_operations
        self.open_orders_to_cancel = self.risk_manager.update_open_orders(
            open_orders=open_orders
        )

    def apply_open_orders_guardrails(self) -> None:
        """Apply the open orders guardrails to the portfolio."""
        timestamp = self.data.last_timestamp
        self.trading_manager.cancel_orders(
            self.open_orders_to_cancel,
            timestamp=timestamp,
        )
        self.open_orders_to_cancel = []

    def update_pnl(self) -> None:
        """Pre-trade risk management : Update the pnl for the portfolio."""
        self.pnl_guardrails_orders = self.risk_manager.update_pnl(
            portfolio=self.trading_manager.portfolio,
        )

    def apply_pnl_guardrails(self) -> None:
        """Apply the pnl guardrails to the portfolio."""
        self.trading_manager.add_orders(self.pnl_guardrails_orders)
        data = self.data if self.running_mode == RunningMode.BACKTESTING else None
        self.trading_manager.submit_all_pending_orders(data)
        self.pnl_guardrails_orders = []

    def update_exposures(self) -> None:
        """Pre-trade risk management : Update the exposures for the portfolio."""
        self.exposure_guardrails_orders = self.risk_manager.update_exposures(
            portfolio=self.trading_manager.portfolio,
        )

    def apply_exposure_guardrails(self) -> None:
        """Apply the exposure guardrails to the portfolio."""
        self.trading_manager.add_orders(self.exposure_guardrails_orders)
        data = self.data if self.running_mode == RunningMode.BACKTESTING else None
        self.trading_manager.submit_all_pending_orders(data)
        self.exposure_guardrails_orders = []

    def generate_orders(self) -> None:
        """Generate orders from the signals."""
        for signal in self.signals:
            order = signal.to_order()
            self.candidates_orders.append(order)

    def validate_orders(self) -> None:
        """Validate the orders to make sure that they are within the risk limits."""
        self.validated_orders = self.risk_manager.validate_orders(
            self.candidates_orders
        )

    def submit_orders(self) -> None:
        """Submit the validated orders to the trading manager."""
        self.trading_manager.add_orders(self.validated_orders)
        data = self.data if self.running_mode == RunningMode.BACKTESTING else None
        self.trading_manager.submit_all_pending_orders(data)

    def log_cycle(self) -> None:
        """Log the cycle execution time."""
        execution_time = time.time() - self._execution_start_timestamp
        self.logger.log(
            LogKey.STRATEGY_CYCLE_EXECUTION_TIME,
            execution_time=execution_time,
        )

    def cleanup(self) -> None:
        """Cleanup the strategy after a cycle and reset temporary state variables."""
        self.signals = []
        self.candidates_orders = []
        self.validated_orders = []
        self.rebalancing_transfers = []

    # -------- Mandatory child override --------
    @abstractmethod
    def generate_signals(self) -> None:
        """Main method to be implemented by child classes.

        This represents the strategy logic.
        """
        pass

    # -------- Optional hooks --------
    def on_preprocess_data(self) -> None:
        """Hook to be implemented by child classes to preprocess the data."""
        pass

    def on_update_rebalancing(self) -> None:
        """Hook to be implemented by child classes to update the rebalancing."""
        pass

    def on_update_open_orders(self) -> None:
        """Hook to be implemented by child classes to update the open orders."""
        pass

    def on_update_pnl(self) -> None:
        """Hook to be implemented by child classes to update the pnl."""
        pass

    def on_update_exposures(self) -> None:
        """Hook to be implemented by child classes to update the exposures."""
        pass

    def on_generate_orders(self) -> None:
        """Hook to be implemented by child classes to generate orders."""
        pass

    def on_validate_orders(self) -> None:
        """Hook to be implemented by child classes to validate orders."""
        pass

    def on_submit_orders(self) -> None:
        """Hook to be implemented by child classes to submit orders."""
        pass

    def on_log_cycle(self) -> None:
        """Hook to be implemented by child classes to log the cycle."""
        pass

    def on_cleanup(self) -> None:
        """Hook to be implemented by child classes to cleanup the strategy."""
        pass
