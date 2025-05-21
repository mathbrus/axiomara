from typing import Dict, Any

class ExperimentConfig:
    """
    Config class that parses and transforms the config data for an experiment.
    """
    def __init__(self, config_data: Dict[str, Any] = None) -> None:
        self.config = config_data if config_data is not None else {}

    def get_experiment(self) -> Dict[str, Any]:
        return self.config.get("experiment", {})
    
    def get_strategy(self) -> Dict[str, Any]:
        return self.config.get("strategy", {})

    def get_strategy_parameters(self) -> Dict[str, Any]:
        return self.config.get("strategy", {}).get("parameters", {})

    def get_trading_config(self) -> Dict[str, Any]:
        return self.config.get("trading", {})

    def get_time_config(self) -> Dict[str, Any]:
        return self.config.get("time", {})

    def get_system_config(self) -> Dict[str, Any]:
        return self.config.get("system", {})
    
    def get_data_config(self) -> Dict[str, Any]:
        return self.config.get("data", {})


