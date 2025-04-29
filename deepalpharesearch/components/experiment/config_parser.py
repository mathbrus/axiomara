import yaml
from typing import Dict, Any

CONFIG_PATH = "deepalpharesearch/components/experiment/default_config.yaml"

class ExperimentConfig:
    """
    Config class that parses and transforms the config yaml file of an experiment.
    """
    def __init__(self, config_path: str = CONFIG_PATH) -> None:
        self.config_path = config_path
        self.config = self.load()

    def _load(self) -> dict:
        with open(self.config_path, 'r') as file:
            return yaml.safe_load(file)

    def get_experiment(self) -> Dict[str, Any]:
        return self.config["experiment"]
    
    def get_strategy(self) -> Dict[str, Any]:
        return self.config["strategy"]

    def get_strategy_parameters(self) -> Dict[str, Any]:
        return self.config["strategy"]["parameters"]

    def get_trading_config(self) -> Dict[str, Any]:
        return self.config["trading"]

    def get_time_config(self) -> Dict[str, Any]:
        return self.config["time"]

    def get_system_config(self) -> Dict[str, Any]:
        return self.config["system"]
    
    def get_data_config(self) -> Dict[str, Any]:
        return self.config["data"]


