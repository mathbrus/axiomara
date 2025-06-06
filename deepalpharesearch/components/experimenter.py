import logging
from components.backtester import Backtester
from components.config_parser import ExperimentConfig
from helpers.data.data_handlers import ExperimentDataHandler
from utils import generate_random_id

logger = logging.getLogger(__name__)


class Experimenter:
    """A class to manage and run experiments."""

    def __init__(self, config: ExperimentConfig):
        """Initialize the experimenter with configuration.

        Args:
        ----
            config: The experiment configuration.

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
        """Run the experiment with multiple trials using different parameters."""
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

        Args:
        ----
            trial_id: Unique identifier for the trial.
            params: Dictionary of strategy parameters for this trial.

        """
        backtester = Backtester(
            config=self.config,
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            **params,
        )
        backtester.run()
