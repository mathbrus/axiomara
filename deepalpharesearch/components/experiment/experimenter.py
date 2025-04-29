import logging
from deepalpharesearch.components.backtest.backtester import Backtester
from deepalpharesearch.components.experiment.config_parser import ExperimentConfig

logger = logging.getLogger(__name__)

class Experimenter:
    def __init__(self, config: ExperimentConfig = None):
        self.config = config if config is not None else ExperimentConfig()
        self.experiment_config = self.config.get_experiment()
        self.experiment_id = self.experiment_config["id"]
        self.number_of_trials = self.experiment_config["number_of_trials"]
        self.strategy_parameters = self.config.get_strategy_parameters()

        # Check that the number of trials is equal to the number of parameter values
        for parameter_name, parameter_values in self.strategy_parameters.items():
            if self.number_of_trials > len(parameter_values):
                raise ValueError(
                    f"Number of trials ({self.number_of_trials}) "
                    f"not equal to the number of parameter values ({len(parameter_values)}) "
                    f"of parameter {parameter_name}"
                )

    def run(self):
        logger.info(f"Starting experiment {self.experiment_id} ...")
        for trial_id in range(1, self.number_of_trials + 1):
            params = {k: v[trial_id - 1] for k, v in self.strategy_parameters.items()}
            logger.info(f"Launching backtester for trial {trial_id} with parameters {params}")
            self._run_trial(trial_id, params)

    def _run_trial(self, trial_id, params):
        backtester = Backtester(
            config=self.config,
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            **params
        )
        backtester.run()
