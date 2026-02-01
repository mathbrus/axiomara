import logging
import traceback

from deepalpharesearch.data_handlers.trial_data_handler import TrialDataHandler
from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.data_handlers.strategy_data_handler import StrategyDataHandler
from deepalpharesearch.trading.enums import RunningMode
from deepalpharesearch.trading.performance import TrialPerformance
from deepalpharesearch.trading.portfolio import Portfolio
from deepalpharesearch.utils import iso8601_to_unix
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.logging.utils import prepare_trial_logging
from shared.types.data import TrialStatus

logger = logging.getLogger(__name__)


class Trial:
    """Trial class that runs the backtest for a given trial.

    This class manages the backtesting process for trading strategies, including
    strategy execution, order management, and performance tracking.

    It also manages the logging for the backtesting process.

    Attributes
    ----------
        logger: Logger.
        logs_handler: Logs handler.
        traceback_handler: Traceback handler.
        traceback_logger: Traceback logger.
        experiment_config: The experiment configuration.
        complete_market_data: The complete market data.
        trial_parameters: The strategy parameters values for the trial.
        trial_id: The ID of the trial.
        strategy: The trading strategy instance.
        performance: The trial performance util.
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
        """Initialize the trial with configuration and experiment details.

        Args:
        ----
            experiment_config: The experiment configuration.
            experiment_id: The ID of the experiment.
            trial_id: The ID of the trial.
            trial_parameters: The strategy parameters values for the trial.
            data: The market data.

        """
        self.logger = EventLogger(logger)
        self.logs_handler, self.traceback_handler, self.traceback_logger = (
            prepare_trial_logging(trial_id, self.logger.logger)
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

        self.performance = TrialPerformance(
            initial_investment=sum(
                self.experiment_config["initial_investment"].values()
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

        portfolio = Portfolio(
            initial_balances=self.experiment_config["initial_investment"],
            portfolio_currency=self.experiment_config["portfolio_currency"],
        )

        self.strategy = strategy_class(
            portfolio=portfolio,
            running_mode=RunningMode.BACKTESTING,
            **self.trial_parameters,
        )

    def _validate_data(self):
        """Validate the EAC's."""
        for eac in self.strategy.required_eac:
            if eac not in self.experiment_config["trading_eac"]:
                raise ValueError(
                    f"EAC {eac} is required by strategy ",
                    "but is not available in the data.",
                )

    def _setup_logging(self):
        """Setup the logging for the backtesting process."""
        if self.logs_handler is not None:  # Not in test mode
            self.strategy.logger.logger.addHandler(self.logs_handler)
            self.strategy.trading_manager.logger.logger.addHandler(self.logs_handler)
            self.strategy.risk_manager.logger.logger.addHandler(self.logs_handler)
            self.strategy.rebalancer.logger.logger.addHandler(self.logs_handler)

    def run(self) -> tuple[TrialStatus, str]:
        """Run the backtesting simulation.

        This method executes the backtesting process by:
        1. Iterating through the configured number of backtesting cycles
        2. Running the strategy at each cycle
        3. Tracking performance metrics

        The backtesting process continues until either:
        - The maximum number of backtesting cycles is reached
        - The end of the dataset is reached

        Returns
        -------
            A tuple of (status, traceback_message)

        """
        self.logger.log(LogKey.TRIAL_START, trial_id=self.trial_id)

        try:

            self.trial_data_handler.insert_trial()
            self._load_strategy()
            self._setup_logging()
            self._validate_data()

            start_ts = iso8601_to_unix(self.experiment_config["since"])
            backtesting_cycle_window = self.experiment_config[
                "backtesting_cycle_window"
            ]
            max_backtesting_cycles = self.experiment_config["max_backtesting_cycles"]

            for i in range(1, max_backtesting_cycles):

                current_timestamp = start_ts + i * backtesting_cycle_window

                self.logger.log(
                    LogKey.TRIAL_START_CYCLE,
                    cycle=i,
                    current_timestamp=current_timestamp,
                )

                current_timestamp = min(
                    current_timestamp, self.complete_market_data.last_timestamp
                )

                masked_market_data = self.complete_market_data.mask(
                    timestamp_to=current_timestamp
                )

                self.strategy.run_cycle(data=masked_market_data)

                self._write_metrics_logs(timestamp=current_timestamp)

                if current_timestamp == self.complete_market_data.last_timestamp:
                    self.logger.log(
                        LogKey.TRIAL_END_DATA_REACHED,
                    )
                    break

            self.logger.log(LogKey.TRIAL_COMPLETE, trial_id=self.trial_id)

            self.status = TrialStatus.SUCCESS
            traceback_message = None

        except Exception as e:
            self.logger.log(
                LogKey.TRIAL_ERROR, trial_id=self.trial_id, error=e, exc=True
            )
            if self.traceback_logger is not None:  # Not in test mode
                self.traceback_logger.exception(f"Trial {self.trial_id} failed")

            traceback_message = traceback.format_exc()
            self.status = TrialStatus.FAILED

        return self.status, traceback_message

    def _write_metrics_logs(self, timestamp: int):
        """Write the metrics logs for the trial."""
        portfolio_value = self.strategy.trading_manager.portfolio.get_total_value(
            market_prices=self.complete_market_data.get_current_market_prices(
                portfolio_currency=self.experiment_config["portfolio_currency"]
            )
        )
        roi = self.performance.get_roi(portfolio_value=portfolio_value)
        net_profit = self.performance.get_net_profit(portfolio_value=portfolio_value)
        self.logger.log(
            LogKey.TRIAL_PERFORMANCE_METRICS,
            timestamp=timestamp,
            portfolio_value=portfolio_value,
            roi=roi,
            net_profit=net_profit,
        )
        total_filled_orders = self.strategy.trading_manager.total_filled_orders
        total_completed_transfers = (
            self.strategy.trading_manager.total_completed_transfers
        )
        total_fees_paid = self.strategy.trading_manager.total_fees_paid
        self.logger.log(
            LogKey.TRIAL_OPERATIONS_METRICS,
            timestamp=timestamp,
            total_filled_orders=total_filled_orders,
            total_completed_transfers=total_completed_transfers,
            total_fees_paid=total_fees_paid,
        )

    def _complete(self):
        """Complete the trial."""
        if self.status == TrialStatus.FAILED:
            self.trial_data_handler.persist_trial_traceback()

        self.trial_data_handler.complete_trial(status=self.status)
        self.trial_data_handler.persist_trial_logs()

    def _cleanup(self):
        """Cleanup resources in test mode."""
        self.trial_data_handler.cleanup_local_logs()

        if self.logs_handler:  # Not in test mode
            logger.removeHandler(self.logs_handler)
            self.strategy.logger.logger.removeHandler(self.logs_handler)
            self.strategy.trading_manager.logger.logger.removeHandler(self.logs_handler)
            self.strategy.risk_manager.logger.logger.removeHandler(self.logs_handler)
            self.strategy.rebalancer.logger.logger.removeHandler(self.logs_handler)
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
