import logging
from deepalpharesearch.backtesting.backtester import Backtester
from deepalpharesearch.experiment.config import EXPERIMENT_CONFIG

logger = logging.getLogger(__name__)

class Experiment:
    def __init__(self):
        self.experiment_config = EXPERIMENT_CONFIG
        self.experiment_id = self.experiment_config['experiment_id']

        # Check that the number of trials is equal to the number of parameter values
        for parameter_name, parameter_values in self.experiment_config['strategy_parameters'].items():
            if self.experiment_config['number_of_trials'] > len(parameter_values):
                raise ValueError(
                    f"""Number of trials ({self.experiment_config['number_of_trials']})
                    not equal to the number of parameter values ({len(parameter_values)}) 
                    of parameter {parameter_name}"""
                )

    def run(self):
        logger.info(f"Starting experiment {self.experiment_id} ...")
        for trial_id in range(1, self.experiment_config['number_of_trials'] + 1):
            params = {k: v[trial_id - 1] for k, v in self.experiment_config['strategy_parameters'].items()}
            logger.info(f"Launching backtester for trial {trial_id} with parameters {params}")
            self._run_trial(trial_id, params)

    def _run_trial(self, trial_id, params):
        backtester = Backtester(
            experiment_id=self.experiment_id,
            trial_id=trial_id,
            **params
        )
        backtester.run()

        del backtester