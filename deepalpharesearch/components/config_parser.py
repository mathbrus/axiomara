from typing import Dict, Any


class ExperimentConfig:
    """Config class that parses and transforms the config data for an experiment."""

    def __init__(self, config_data: Dict[str, Any]) -> None:
        """Initialize the experiment configuration.

        Args:
        ----
            config_data: Dictionary containing the experiment configuration.

        """
        self.config = config_data

    def get_experiment(self) -> Dict[str, Any]:
        """Get the experiment configuration section.

        Returns
        -------
            Dictionary containing experiment configuration.

        """
        return self.config.get("experiment", {})

    def get_strategy(self) -> Dict[str, Any]:
        """Get the strategy configuration section.

        Returns
        -------
            Dictionary containing strategy configuration.

        """
        return self.config.get("strategy", {})

    def get_strategy_parameters(self) -> Dict[str, Any]:
        """Get the strategy parameters configuration section.

        Returns
        -------
            Dictionary containing strategy parameters.

        """
        return self.config.get("strategy", {}).get("parameters", {})

    def get_trading_config(self) -> Dict[str, Any]:
        """Get the trading configuration section.

        Returns
        -------
            Dictionary containing trading configuration.

        """
        return self.config.get("trading", {})

    def get_time_config(self) -> Dict[str, Any]:
        """Get the time configuration section.

        Returns
        -------
            Dictionary containing time configuration.

        """
        return self.config.get("time", {})

    def get_system_config(self) -> Dict[str, Any]:
        """Get the system configuration section.

        Returns
        -------
            Dictionary containing system configuration.

        """
        return self.config.get("system", {})

    def get_data_config(self) -> Dict[str, Any]:
        """Get the data configuration section.

        Returns
        -------
            Dictionary containing data configuration.

        """
        return self.config.get("data", {})
