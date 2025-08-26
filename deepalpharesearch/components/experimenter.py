import logging

from deepalpharesearch.components.backtester import Backtester
from deepalpharesearch.data.helpers.data_handlers import ExperimentDataHandler
from deepalpharesearch.utils import generate_random_id

logger = logging.getLogger(__name__)


class Experimenter:
    """A class to manage and run experiments.

    Handles the execution of trading strategy experiments with multiple trials.

    Attributes
    ----------
        number_of_trials: Number of trials to run in the experiment.
        strategy_name: Name of the strategy being tested.
        strategy_parameters: Dictionary of strategy parameters and their values.
        pairs: Dictionary of pairs to trade.
        benchmark: Tuple of exchange and pair for the benchmark.
        since: Start time in ISO8601 format.
        until: End time in ISO8601 format.
        candle_interval: Candle interval for OHLCV data.
        initial_investment: Initial investment configuration per exchange and pair.
        backtesting_cycle_window: Backtesting cycle window in milliseconds.
        max_backtesting_cycles: Maximum number of backtesting cycles to run.
        experiment_id: Unique identifier for the experiment.
        experiment_data_handler: Handler for experiment data storage.

    """

    def __init__(
        self,
        number_of_trials: int,
        strategy_name: str,
        strategy_parameters: dict,
        pairs: dict,
        benchmark: tuple[str, str],
        since: str,
        until: str,
        candle_interval: str,
        initial_investment: dict,
        backtesting_cycle_window: int,
        max_backtesting_cycles: int,
    ):
        """Initialize the experimenter.

        Args:
        ----
            number_of_trials: Number of trials to run in the experiment.
            strategy_name: Name of the strategy being tested.
            strategy_parameters: Dictionary of strategy parameters and their values.
            pairs: Dictionary of pairs to trade.
            benchmark: Tuple of exchange and pair for the benchmark.
            since: Start time in ISO8601 format.
            until: End time in ISO8601 format.
            candle_interval: Candle interval for OHLCV data.
            initial_investment: Initial investment configuration per exchange and pair.
            backtesting_cycle_window: Backtesting cycle window in milliseconds.
            max_backtesting_cycles: Maximum number of backtesting cycles to run.

        Raises:
        ------
            ValueError: If the number of trials is greater than the number of
                parameter values for any strategy parameter or if
                the backtesting cycle window is smaller than the candle interval.

        """
        self.number_of_trials = number_of_trials
        self.strategy_name = strategy_name
        self.strategy_parameters = strategy_parameters
        self.pairs = pairs
        self.benchmark = benchmark
        self.since = since
        self.until = until
        self.candle_interval = candle_interval
        self.initial_investment = initial_investment
        self.backtesting_cycle_window = backtesting_cycle_window
        self.max_backtesting_cycles = max_backtesting_cycles
        self.experiment_id = generate_random_id()

        # Check that the number of trials is equal to the number of parameter values
        for parameter_name, parameter_values in self.strategy_parameters.items():
            if self.number_of_trials > len(parameter_values):
                raise ValueError(
                    f"Number of trials ({self.number_of_trials}) "
                    f"not equal to the number of parameter values "
                    f"({len(parameter_values)}) of parameter {parameter_name}"
                )

        # Check that the backtesting cycle window is larger than the candle interval
        if self.backtesting_cycle_window < self.candle_interval:
            raise ValueError(
                f"Backtesting cycle window ({self.backtesting_cycle_window}) "
                f"is smaller than the candle interval ({self.candle_interval})"
            )

        # Initialize experiment data handler
        self.experiment_data_handler = ExperimentDataHandler()

        # Create experiments table entry
        self.experiment_data_handler.create_experiments_table_entry(
            experiment_id=self.experiment_id,
            strategy_name=self.strategy_name,
            num_trials=self.number_of_trials,
            benchmark_market_data_id=self.benchmark_market_data_id,
            required_market_data_ids=self.required_market_data_ids,
            since=self.since,
            until=self.until,
        )

    def run(self):
        """Run the experiment with multiple trials using different parameters.

        This method executes the experiment by running multiple trials with
        different parameter combinations. Each trial is executed using a
        Backtester instance with its own unique trial ID.

        Note:
        ----
            The number of trials must match the number of parameter values
            for each strategy parameter.

        """
        logger.info(f"Starting experiment {self.experiment_id} ...")
        for trial_number in range(1, self.number_of_trials + 1):
            params = {
                k: v[trial_number - 1] for k, v in self.strategy_parameters.items()
            }
            trial_id = generate_random_id()
            logger.info(
                f"Launching backtester for trial {trial_id} "
                f"with parameters {params}"
            )
            self._run_trial(trial_id, params)

    def _run_trial(self, trial_id: str, params: dict):
        """Run a single trial of the experiment.

        Creates and runs a Backtester instance for a single trial with
        specific strategy parameters.

        Args:
        ----
            trial_id: Unique identifier for the trial.
            params: Dictionary of strategy parameters for this trial.
                Each parameter should have a single value for this trial.

        """
        backtester = Backtester(
            config=self.config,
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            **params,
        )
        backtester.run()
