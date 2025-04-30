import logging
from deepalpharesearch.components.backtester import Backtester
from deepalpharesearch.components.config_parser import ExperimentConfig
from deepalpharesearch.helpers.data.data_handlers import ExperimentDataHandler
from deepalpharesearch.utils import generate_random_id

logger = logging.getLogger(__name__)

class Experimenter:
    def __init__(self, config: ExperimentConfig = None):
        self.config = config if config is not None else ExperimentConfig()
        self.experiment_config = self.config.get_experiment()
        self.experiment_id = self.experiment_config["id"]
        self.number_of_trials = self.experiment_config["number_of_trials"]
        self.strategy_parameters = self.config.get_strategy_parameters()
        self.strategy_name = self.config.get_strategy()["name"]

        # Initialize experiment data handler
        self.experiment_data_handler = ExperimentDataHandler()
        self._init_experiment()

        # Check that the number of trials is equal to the number of parameter values
        for parameter_name, parameter_values in self.strategy_parameters.items():
            if self.number_of_trials > len(parameter_values):
                raise ValueError(
                    f"Number of trials ({self.number_of_trials}) "
                    f"not equal to the number of parameter values ({len(parameter_values)}) "
                    f"of parameter {parameter_name}"
                )

    def _init_experiment(self) -> None:
        """Initialize the experiment in the database."""
        self.experiment_data_handler.persist_experiment(
            experiment_id=self.experiment_id,
            strategy_name=self.strategy_name,
            num_trials=self.number_of_trials
        )
        logger.info(f"Created experiment {self.experiment_id} for strategy {self.strategy_name} with {self.number_of_trials} trials")

    def run(self):
        logger.info(f"Starting experiment {self.experiment_id} ...")
        for trial_number in range(1, self.number_of_trials + 1):
            params = {k: v[trial_number - 1] for k, v in self.strategy_parameters.items()}
            trial_id = generate_random_id()
            logger.info(f"Launching backtester for trial {trial_id} with parameters {params}")
            self._run_trial(trial_id, params)

    def _run_trial(self, trial_id: str, params: dict):
        backtester = Backtester(
            config=self.config,
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            **params
        )
        backtester.run()
