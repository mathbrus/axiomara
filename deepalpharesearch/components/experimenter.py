import logging

from deepalpharesearch.components.backtester import Backtester
from deepalpharesearch.components.config_parser import ExperimentConfig
from deepalpharesearch.helpers.data.data_handlers import ExperimentDataHandler
from deepalpharesearch.utils import generate_random_id

logger = logging.getLogger(__name__)


class Experimenter:
    """
    A class to manage and run experiments.

    Handles the execution of trading strategy experiments with multiple trials.
    It manages experiment configuration, parameter variations, and trial execution.

    Attributes
    ----------
        config: The experiment configuration.
        experiment_config: The experiment-specific configuration.
        experiment_id: Unique identifier for the experiment.
        number_of_trials: Number of trials to run in the experiment.
        strategy_parameters: Dictionary of strategy parameters and their values.
        strategy_name: Name of the strategy being tested.
        experiment_data_handler: Handler for experiment data storage.
    """

    def __init__(self, config: ExperimentConfig):
        """
        Initialize the experimenter with configuration.

        Args:
        ----
            config: The experiment configuration containing experiment settings,
                strategy parameters, and other configuration.

        Raises:
        ------
            ValueError: If the number of trials is greater than the number of
                parameter values for any strategy parameter.
        """
        self.config = config
        self.experiment_config = self.config.get_experiment()
        self.experiment_id = self.experiment_config["id"]
        self.number_of_trials = self.experiment_config["number_of_trials"]
        self.strategy_parameters = self.config.get_strategy_parameters()
        self.strategy_name = self.config.get_strategy()["name"]

        # Initialize experiment data handler
        self.experiment_data_handler = ExperimentDataHandler()
        self.experiment_data_handler.insert_experiment(
            experiment_id=self.experiment_id,
            strategy_name=self.strategy_name,
            num_trials=self.number_of_trials,
        )

        # Check that the number of trials is equal to the number of parameter values
        for parameter_name, parameter_values in self.strategy_parameters.items():
            if self.number_of_trials > len(parameter_values):
                raise ValueError(
                    f"Number of trials ({self.number_of_trials}) "
                    f"not equal to the number of parameter values "
                    f"({len(parameter_values)}) of parameter {parameter_name}"
                )

    def run(self):
        """
        Run the experiment with multiple trials using different parameters.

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
        """
        Run a single trial of the experiment.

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
