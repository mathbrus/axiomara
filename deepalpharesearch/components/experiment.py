import copy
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
    candle_interval_to_unix,
)
from shared.logging.event_logger import EventLogger
from shared.logging.logs import LogKey
from shared.types.data import ExperimentStatus, MarketDataStatus, TrialStatus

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
        ready_to_run: Whether the experiment is ready to run.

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
        test_market_data_objects_ids: list = None,
        test_benchmark_market_data_id: str = None,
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
            test_market_data_objects_ids: [Test Mode] List of market data objects ids
                to use for testing. Optional.
            test_benchmark_market_data_id: [Test Mode] Market data object id
                to use for testing. Optional.

        """
        self.logger = EventLogger(logger)
        self.ready_to_run = True  # By default true, unless explicitly set to False
        # The experiment is successful until a trial fails
        self.status = ExperimentStatus.SUCCESS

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
            "candle_interval": candle_interval,
            "initial_investment": initial_investment,
            "backtesting_cycle_window": backtesting_cycle_window,
            "max_backtesting_cycles": max_backtesting_cycles,
        }
        self.experiment_id = generate_random_id()

        # Verify that the experiment config is valid
        config_ok = self._validate_experiment_config()
        if not config_ok:
            self.ready_to_run = False

        self.market_data_handler = MarketDataHandler()

        if self.ready_to_run:
            data_tuple, data_ok = self._load_data(
                test_market_data_objects_ids=test_market_data_objects_ids,
                test_benchmark_market_data_id=test_benchmark_market_data_id,
            )
            if data_ok:
                (
                    required_market_data_ids,
                    benchmark_market_data_id,
                    data,
                    benchmark_data,
                ) = data_tuple
            else:
                self.ready_to_run = False

        # We recheck because the data loading can change the ready_to_run status
        if not self.ready_to_run:
            required_market_data_ids, benchmark_market_data_id = [], ""
            data, benchmark_data = None, None
            self.status = ExperimentStatus.FAILED

        self.data = data
        self.benchmark_data = benchmark_data

        # Initialize experiment data handler
        self.experiment_data_handler = ExperimentDataHandler(
            experiment_id=self.experiment_id,
            experiment_config=self.experiment_config,
            benchmark_market_data_id=benchmark_market_data_id,
            required_market_data_ids=required_market_data_ids,
        )

        # Create experiments table entry
        self.experiment_data_handler.insert_experiment()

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
                return False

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
            return False

        # Check that for each trial, the comb. of exchange (from initial_investment)
        # and asset (from initial_allocation_assets) exists in trading_eac
        number_of_trials = self.experiment_config["number_of_trials"]
        initial_allocation_assets = self.experiment_config["strategy_parameters"][
            "initial_allocation_assets"
        ]

        for trial_index in range(number_of_trials):
            trial_iaa = initial_allocation_assets[trial_index]
            for exchange in self.experiment_config["initial_investment"].keys():
                for asset in trial_iaa:
                    if [exchange, asset] not in self.experiment_config["trading_eac"]:
                        self.logger.log(
                            LogKey.EXPERIMENT_CONFIG_VALIDATION_ERROR_TRADING_EAC,
                            exchange=exchange,
                            asset=asset,
                        )
                        return False

        return True

    def _load_data(
        self,
        test_market_data_objects_ids: list = None,
        test_benchmark_market_data_id: str = None,
    ):
        """Load the data for the experiment. If test mode is enabled,
        loads the test data, otherwise downloads the data.

        Args:
        ----
            test_market_data_objects_ids:
                List of market data objects ids to use for testing. Optional.
            test_benchmark_market_data_id:
                Market data object id to use for testing. Optional.

        Returns:
        -------
            A tuple of (required_market_data_ids, benchmark_market_data_id,
            data, benchmark_data) and a boolean indicating if the data is ok.

        """
        self.benchmark_exchange = self.experiment_config["benchmark_eac"][0]
        self.benchmark_asset = self.experiment_config["benchmark_eac"][1]

        # We separate the logic for test mode and regular mode
        if test_market_data_objects_ids and test_benchmark_market_data_id:
            required_market_data_ids = test_market_data_objects_ids
            benchmark_market_data_id = test_benchmark_market_data_id
            required_market_data_statuses = [MarketDataStatus.SUCCESS] * len(
                test_market_data_objects_ids
            )
            benchmark_data_status = MarketDataStatus.SUCCESS
        else:
            (
                required_market_data_ids,
                benchmark_market_data_id,
                required_market_data_statuses,
                benchmark_data_status,
            ) = self._download_data()

        # Verfify that all the required market data objects are successful
        for status in required_market_data_statuses + [benchmark_data_status]:
            if status != MarketDataStatus.SUCCESS:
                self.logger.log(
                    LogKey.EXPERIMENT_DATA_MISSING,
                    rmdis=required_market_data_ids + [benchmark_market_data_id],
                )
                return None, False

        # Load data (use the list for actual data loading)
        data = self.market_data_handler.load_data(
            market_data_ids=required_market_data_ids
        )

        benchmark_data = self.market_data_handler.load_data(
            market_data_ids=[benchmark_market_data_id]
        )

        return (
            required_market_data_ids,
            benchmark_market_data_id,
            data,
            benchmark_data,
        ), True

    def _download_data(self):
        """Download data required for the experiment.

        Returns
        -------
            A tuple of (required_market_data_ids, benchmark_market_data_id,
            required_market_data_statuses, benchmark_data_status).

        """
        self.logger.log(
            LogKey.EXPERIMENT_DATA_DOWNLOAD, experiment_id=self.experiment_id
        )

        required_market_data_ids = []
        required_market_data_statuses = []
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
                rmdi, rmds = data_download.run()
                required_market_data_ids.append(rmdi)
                required_market_data_statuses.append(rmds)

                self.logger.log(
                    LogKey.EXPERIMENT_BENCHMARK_DATA_DOWNLOAD,
                    experiment_id=self.experiment_id,
                )

        benchmark_pair = create_pair(
            base_asset=self.benchmark_asset,
            quote_asset=self.experiment_config["portfolio_currency"],
        )

        with DataDownload(
            exchange=self.benchmark_exchange,
            pair=benchmark_pair,
            since=self.experiment_config["since"],
            until=self.experiment_config["until"],
            candle_interval=self.experiment_config["candle_interval"],
        ) as data_download:
            benchmark_market_data_id, benchmark_data_status = data_download.run()

        return (
            required_market_data_ids,
            benchmark_market_data_id,
            required_market_data_statuses,
            benchmark_data_status,
        )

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
        # Deep copy the config so each trial gets an independent snapshot.
        exp_config = copy.deepcopy(self.experiment_config)

        with Trial(
            experiment_config=exp_config,
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            trial_parameters=params,
            # Note: self.data is shared by reference across trials.
            # It has to stay read-only during trial execution.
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

            for trial_number in range(
                1, self.experiment_config["number_of_trials"] + 1
            ):
                params = {
                    k: v[trial_number - 1]
                    for k, v in self.experiment_config["strategy_parameters"].items()
                }
                trial_id = generate_random_id()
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

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._complete()
