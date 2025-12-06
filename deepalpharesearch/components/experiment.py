import logging

from deepalpharesearch.components.data_download import DataDownload
from deepalpharesearch.components.trial import Trial
from deepalpharesearch.data_handlers.market_data_handler import MarketDataHandler
from deepalpharesearch.data_handlers.experiment_data_handler import (
    ExperimentDataHandler,
)
from deepalpharesearch.trading.enums import CandleFocus
from deepalpharesearch.trading.performance import BenchmarkPerformance
from deepalpharesearch.trading.utils import create_pair
from deepalpharesearch.utils import (
    generate_random_id,
    iso8601_to_unix,
    candle_interval_to_unix,
)
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.types.data import ExperimentStatus, TrialStatus

logger = logging.getLogger(__name__)


class Experiment:
    """Manages and executes trading strategy experiments with multiple trials.

    This class handles the execution of trading strategy experiments with multiple
    trials, managing the experiment lifecycle from data preparation through
    trial execution and results collection. It coordinates between different
    data handlers and manages the overall experiment workflow.

    Attributes
    ----------
        logger: The event logger for recording experiment operations.
        experiment_config: Dictionary containing the experiment configuration.
        experiment_id: Unique identifier for the experiment.
        experiment_data_handler: Handler for experiment data storage.
        market_data_handler: Handler for market data storage.
        data: Market data for the experiment.
        benchmark_data: Benchmark data for performance comparison.
        benchmark_exchange: Exchange used for the benchmark.
        benchmark_asset: Asset used for the benchmark.
        status: Status of the experiment.
        test_mode: Whether to run in test mode.

    """

    def __init__(
        self,
        number_of_trials: int,
        strategy_name: str,
        strategy_version: str,
        strategy_parameters: dict,
        trading_eac: list,
        benchmark_eac: tuple,
        portfolio_currency: str,
        since: str,
        until: str,
        candle_interval: str,
        initial_investment: dict,
        backtesting_cycle_window: int,
        max_backtesting_cycles: int,
        test_mode: bool = False,
    ):
        """Initialize the experiment.

        Args:
        ----
            number_of_trials: Number of trials to run.
            strategy_name: Name of the strategy to use.
            strategy_version: Version of the strategy to use.
            strategy_parameters: Parameters of the strategy.
            trading_eac: List of exchange and asset symbols tuples relevant for trading.
            benchmark_eac: Tuple of exchange and asset symbol that is used as benchmark.
            portfolio_currency: Portfolio currency.
            since: Start time in ISO8601 format.
            until: End time in ISO8601 format.
            candle_interval: Candle interval in milliseconds.
            initial_investment: Initial investment per exchange in portfolio currency.
            backtesting_cycle_window: Backtesting cycle window in milliseconds.
            max_backtesting_cycles: Maximum number of backtesting cycles.
            test_mode: Whether to run in test mode.

        Raises:
        ------
            ValueError: If the number of trials is greater than the number of
                parameter values for any strategy parameter or if
                the backtesting cycle window is smaller than the candle interval.

        """
        self.logger = EventLogger(logger)
        self.test_mode = test_mode

        self.experiment_config = {
            "number_of_trials": number_of_trials,
            "strategy_name": strategy_name,
            "strategy_version": strategy_version,
            "strategy_parameters": strategy_parameters,
            "trading_eac": trading_eac,
            "benchmark_eac": benchmark_eac,
            "portfolio_currency": portfolio_currency,
            "since": since,
            "until": until,
            "start_ts": iso8601_to_unix(since),
            "end_ts": iso8601_to_unix(until),
            "candle_interval": candle_interval,
            "initial_investment": initial_investment,
            "backtesting_cycle_window": backtesting_cycle_window,
            "max_backtesting_cycles": max_backtesting_cycles,
        }
        self.experiment_id = (
            "TEST_EXPERIMENT_ID" if self.test_mode else generate_random_id()
        )

        # Verify that the experiment config is valid
        self._validate_experiment_config()

        self.market_data_handler = MarketDataHandler()

        (required_market_data_ids, benchmark_market_data_id, data, benchmark_data) = (
            self._load_data()
        )

        self.data = data
        self.benchmark_data = benchmark_data

        # Initialize experiment data handler
        self.experiment_data_handler = ExperimentDataHandler(
            experiment_id=self.experiment_id,
            experiment_config=self.experiment_config,
            benchmark_market_data_id=benchmark_market_data_id,
            required_market_data_ids=required_market_data_ids,
        )

        # The experiment is successful until a trial fails
        self.status = ExperimentStatus.SUCCESS

    def _validate_experiment_config(self):
        """Validate the experiment config."""
        # Check that the number of trials is equal to the number of parameter values
        for p_name, p_values in self.experiment_config["strategy_parameters"].items():
            if self.experiment_config["number_of_trials"] > len(p_values):
                self.logger.log(
                    LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_NUMBER_OF_TRIALS,
                    number_of_trials=self.experiment_config["number_of_trials"],
                    number_of_parameter_values=len(p_values),
                    parameter_name=p_name,
                )
                raise ValueError("Experiment config validation error.")

        # Check that the backtesting cycle window is larger than the candle interval
        if self.experiment_config["backtesting_cycle_window"] < candle_interval_to_unix(
            self.experiment_config["candle_interval"]
        ):
            self.logger.log(
                LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_BACKTESTING_CYCLE_WINDOW,
                backtesting_cycle_window=self.experiment_config[
                    "backtesting_cycle_window"
                ],
                candle_interval=self.experiment_config["candle_interval"],
            )
            raise ValueError("Experiment config validation error.")

        # Check that the exchanges used for the initial investment
        # are part of the trading_eac
        for exchange in self.experiment_config["initial_investment"].keys():
            if exchange not in [e[0] for e in self.experiment_config["trading_eac"]]:
                self.logger.log(
                    LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_INITIAL_INVESTMENT_EXCHANGE,
                    exchange=exchange,
                )
                raise ValueError("Experiment config validation error.")

    def _load_data(self):
        """Load the data for the experiment."""
        if self.test_mode:
            required_market_data_ids = ["TEST_MARKET_DATA_OBJECT_ID"]
            benchmark_market_data_id = "TEST_BENCHMARK_MARKET_DATA_OBJECT_ID"
        else:
            self.logger.log(
                LogKey.EXPERIMENT_DATA_DOWNLOAD, experiment_id=self.experiment_id
            )

            required_market_data_ids = []
            for exchange, asset in self.experiment_config["trading_eac"]:
                pair = create_pair(
                    base_asset=asset,
                    quote_asset=self.experiment_config["portfolio_currency"],
                )
                with DataDownload(
                    exchange=exchange,
                    pair=pair,
                    since=self.experiment_config["since"],
                    until=self.experiment_config["until"],
                    candle_interval=self.experiment_config["candle_interval"],
                ) as data_download:
                    rmdi, _ = data_download.run()
                    required_market_data_ids.append(rmdi)

            self.logger.log(
                LogKey.EXPERIMENT_BENCHMARK_DATA_DOWNLOAD,
                experiment_id=self.experiment_id,
            )

            self.benchmark_exchange = self.experiment_config["benchmark_eac"][0]
            self.benchmark_asset = self.experiment_config["benchmark_eac"][1]
            benchmark_pair = create_pair(
                base_asset=self.benchmark_asset,
                quote_asset=self.experiment_config["portfolio_currency"],
            )

            data_download = DataDownload(
                exchange=self.benchmark_exchange,
                pair=benchmark_pair,
                since=self.experiment_config["since"],
                until=self.experiment_config["until"],
                candle_interval=self.experiment_config["candle_interval"],
            )
            benchmark_market_data_id, _ = data_download.run()

        # Load data (use the list for actual data loading)
        data = self.market_data_handler.load_data(
            market_data_ids=required_market_data_ids
        )

        benchmark_data = self.market_data_handler.load_data(
            market_data_ids=[benchmark_market_data_id]
        )

        return required_market_data_ids, benchmark_market_data_id, data, benchmark_data

    def _compute_performance_of_benchmark(self):
        """Compute the performance of the benchmark."""
        benchmark_pair = create_pair(
            base_asset=self.benchmark_asset,
            quote_asset=self.experiment_config["portfolio_currency"],
        )

        first_timestamp, first_value = self.benchmark_data.get_value_from_candle(
            exchange=self.benchmark_exchange,
            pair=benchmark_pair,
            candle_focus=CandleFocus.CLOSE.value,
            index=0,
        )

        benchmark_performance = BenchmarkPerformance(
            initial_investment=first_value,
            initial_timestamp=first_timestamp,
        )

        for i in range(1, self.benchmark_data.shape[0]):
            timestamp, value = self.benchmark_data.get_value_from_candle(
                exchange=self.benchmark_exchange,
                pair=benchmark_pair,
                candle_focus=CandleFocus.CLOSE.value,
                index=i,
            )

            benchmark_performance.add_snapshot(
                portfolio_value=value,
                timestamp=timestamp,
            )

        self.experiment_data_handler.persist_benchmark_performance_data(
            performance=benchmark_performance,
        )

    def _run_trial(self, trial_id: str, params: dict) -> TrialStatus:
        """Run a single trial of the experiment.

        Creates and runs a Trial instance for a single trial with
        specific strategy parameters.

        Args:
        ----
            trial_id: Unique identifier for the trial.
            params: Dictionary of strategy parameters for this trial.
                Each parameter should have a single value for this trial.

        Returns:
        -------
            A tuple of (status, traceback_message)

        """
        with Trial(
            experiment_config=self.experiment_config,
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            trial_parameters=params,
            data=self.data,
        ) as trial:
            trial_status, traceback_message = trial.run()

        return trial_status, traceback_message

    def run(self):
        """Run the experiment with multiple trials using different parameters.

        This method executes the experiment by running multiple trials with
        different parameter combinations. Each trial is executed using a
        Trial instance with its own unique trial ID.

        Note:
        ----
            The number of trials must match the number of parameter values
            for each strategy parameter.

        """
        self.logger.log(LogKey.EXPERIMENT_START, experiment_id=self.experiment_id)

        traceback_messages = []

        try:
            # Create experiments table entry
            self.experiment_data_handler.insert_experiment()

            for trial_number in range(
                1, self.experiment_config["number_of_trials"] + 1
            ):
                params = {
                    k: v[trial_number - 1]
                    for k, v in self.experiment_config["strategy_parameters"].items()
                }
                trial_id = (
                    f"TEST_TRIAL_ID_{trial_number}"
                    if self.test_mode
                    else generate_random_id()
                )
                self.logger.log(
                    LogKey.EXPERIMENT_SPAWN_TRIAL, trial_id=trial_id, params=params
                )
                trial_status, traceback_message = self._run_trial(trial_id, params)
                if trial_status == TrialStatus.FAILED:
                    self.status = ExperimentStatus.FAILED
                    traceback_messages.append(traceback_message)

            self._compute_performance_of_benchmark()
            self.logger.log(
                LogKey.EXPERIMENT_COMPLETE, experiment_id=self.experiment_id
            )
        except Exception as e:
            self.logger.log(
                LogKey.EXPERIMENT_ERROR,
                experiment_id=self.experiment_id,
                error=e,
                exc=True,
            )
            self.status = ExperimentStatus.FAILED

        return self.status, traceback_messages

    def _complete(self):
        """Complete the experiment."""
        self.experiment_data_handler.complete_experiment(status=self.status)

    def _cleanup(self):
        """Cleanup resources in test mode."""
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            self._complete()
        finally:
            self._cleanup()
