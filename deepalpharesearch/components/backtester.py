import logging
import traceback

from deepalpharesearch.data_handlers.trial_data_handler import TrialDataHandler
from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.data_handlers.strategy_data_handler import StrategyDataHandler
from deepalpharesearch.trading.engine import TradingEngine
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.wallet import Wallet
from shared.logging.utils import prepare_trial_logging
from shared.types.data import TrialStatus

logger = logging.getLogger(__name__)


class Backtester:
    """Backtester class that runs the backtest for a given trial.

    This class manages the backtesting process for trading strategies, including
    strategy execution, order management, and performance tracking.

    It also manages the logging for the backtesting process.

    Attributes
    ----------
        experiment_config: The experiment configuration.
        complete_market_data: The complete market data.
        trial_parameters: The strategy parameters values for the trial.
        trial_id: The ID of the trial.
        strategy: The trading strategy instance.
        wallet: The trading wallet.
        orderbook: The order book.
        trading_engine: The trading engine.
        performance: The performance tracker.
        trial_data_handler: The trial data handler.
        status: The status of the trial.

    """

    def __init__(
        self,
        experiment_config: dict,
        experiment_id: str,
        trial_id: str,
        trial_parameters: dict,
        data: MultiLevelMarketData,
    ):
        """Initialize the backtester with configuration and experiment details.

        Args:
        ----
            experiment_config: The experiment configuration.
            experiment_id: The ID of the experiment.
            trial_id: The ID of the trial.
            trial_parameters: The strategy parameters values for the trial.
            data: The market data.

        """
        self.logs_handler, self.traceback_handler, self.traceback_logger = (
            prepare_trial_logging(trial_id, logger)
        )

        self.experiment_config = experiment_config
        self.trial_parameters = trial_parameters
        self.trial_id = trial_id

        # Load market data
        self.complete_market_data: MultiLevelMarketData = data

        # Setup trial data handler
        self.trial_data_handler = TrialDataHandler(
            trial_id=trial_id,
            experiment_id=experiment_id,
        )

        # Initialize trading components
        self.wallet = Wallet(
            initial_balances=self.experiment_config["initial_investment"]
        )

        # Initialize trading engine
        self.orderbook = Orderbook()
        self.trading_engine = TradingEngine(
            orderbook=self.orderbook, wallet=self.wallet
        )

        self.performance = Performance(
            initial_investment=self.wallet.get_total_value(
                market_prices=self.complete_market_data.get_current_usdt_market_prices(
                    index=0
                )
            )
        )

        self.status = None

    def _load_strategy(self):
        """Load the strategy."""
        strategy_data_handler = StrategyDataHandler()
        strategy_class = strategy_data_handler.load_strategy_class(
            name=self.experiment_config["strategy_name"],
            version=self.experiment_config["strategy_version"],
        )
        self.strategy = strategy_class(
            exchange_pairs=self.experiment_config["exchange_pairs"],
            **self.trial_parameters,
        )

    def _setup_logging(self):
        """Setup the logging for the backtesting process."""
        if self.logs_handler is not None:  # Not in test mode
            self.strategy.logger.addHandler(self.logs_handler)
            self.trading_engine.logger.addHandler(self.logs_handler)

    def run(self) -> tuple[TrialStatus, str]:
        """Run the backtesting simulation.

        This method executes the backtesting process by:
        1. Iterating through the configured number of backtesting cycles
        2. Running the strategy at each cycle
        3. Executing orders through the trading engine
        4. Tracking performance metrics

        The backtesting process continues until either:
        - The maximum number of backtesting cycles is reached
        - The end of the dataset is reached

        Returns
        -------
            A tuple of (status, traceback_message)

        """
        logger.info("Starting backtesting...")

        try:

            self.trial_data_handler.insert_trial()
            self._load_strategy()
            self._setup_logging()

            start_ts = self.experiment_config["start_ts"]
            backtesting_cycle_window = self.experiment_config[
                "backtesting_cycle_window"
            ]
            max_backtesting_cycles = self.experiment_config["max_backtesting_cycles"]

            for i in range(1, max_backtesting_cycles):

                logger.debug(f"Backtesting iteration number : {i}")

                current_timestamp = start_ts + i * backtesting_cycle_window

                current_timestamp = min(
                    current_timestamp, self.complete_market_data.last_timestamp
                )

                masked_market_data = self.complete_market_data.mask(
                    timestamp_to=current_timestamp
                )

                new_orders = self.strategy.run(
                    data=masked_market_data, timestamp=current_timestamp
                )

                logger.debug(f"New orders for cycle {i}: {new_orders}")

                # TODO avoid this loop by adding a method to add multiple orders at once
                for new_order in new_orders:
                    self.orderbook.add_order(new_order)

                self.trading_engine.execute_and_clear_orderbook(
                    timestamp=current_timestamp
                )

                self.performance.add_snapshot(
                    self.wallet.get_total_value(
                        market_prices=masked_market_data.get_current_usdt_market_prices()
                    ),
                    current_timestamp,
                )

                if current_timestamp == self.complete_market_data.last_timestamp:
                    logger.debug(
                        "Reached the end of the market data, stopping backtesting."
                    )
                    break

            logger.info("Backtesting completed successfully.")

            self.status = TrialStatus.SUCCESS
            traceback_message = None

        except Exception as e:
            logger.error(f"Trial {self.trial_id} failed. {e}")
            if self.traceback_logger is not None:  # Not in test mode
                self.traceback_logger.exception(f"Trial {self.trial_id} failed")

            traceback_message = traceback.format_exc()
            self.status = TrialStatus.FAILED

        return self.status, traceback_message

    def _complete(self):
        """Complete the trial."""
        if self.status == TrialStatus.SUCCESS:
            self.trial_data_handler.persist_performance_data(
                performance=self.performance,
            )
        elif self.status == TrialStatus.FAILED:
            self.trial_data_handler.persist_trial_traceback()

        self.trial_data_handler.complete_trial(status=self.status)
        self.trial_data_handler.persist_trial_logs()

    def _cleanup(self):
        """Cleanup resources in test mode."""
        self.trial_data_handler.cleanup_local_logs()

        if self.logs_handler:  # Not in test mode
            logger.removeHandler(self.logs_handler)
            self.strategy.logger.removeHandler(self.logs_handler)
            self.trading_engine.logger.removeHandler(self.logs_handler)
            self.logs_handler.close()

            self.traceback_logger.removeHandler(self.traceback_handler)
            self.traceback_handler.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            self._complete()
        finally:
            self._cleanup()
