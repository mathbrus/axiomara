from typing import Any, Dict


class ExperimentConfig:
    """Config class that parses and transforms the config data for an experiment.

    This class provides methods to access different sections of the experiment
    configuration, including experiment settings, strategy parameters, trading
    configuration, and system settings.

    Attributes
    ----------
        config: The complete configuration dictionary.

    """

    def __init__(self, config_data: Dict[str, Any]) -> None:
        """Initialize the experiment configuration.

        Args:
        ----
            config_data: Dictionary containing the experiment configuration
                with all necessary sections.

        """
        self.config = config_data

    def get_experiment(self) -> Dict[str, Any]:
        """Get the experiment configuration section.

        Returns
        -------
            Dictionary containing experiment configuration, including experiment ID,
            number of trials, and other experiment-specific settings.

        """
        return self.config.get("experiment", {})

    def get_strategy(self) -> Dict[str, Any]:
        """Get the strategy configuration section.

        Returns
        -------
            Dictionary containing strategy configuration, including strategy name
            and parameters.

        """
        return self.config.get("strategy", {})

    def get_strategy_parameters(self) -> Dict[str, Any]:
        """Get the strategy parameters configuration section.

        Returns
        -------
            Dictionary containing strategy parameters, with parameter names as keys
            and their values as values.

        """
        return self.config.get("strategy", {}).get("parameters", {})

    def get_trading_config(self) -> Dict[str, Any]:
        """Get the trading configuration section.

        Returns
        -------
            Dictionary containing trading configuration, including exchanges,
            pairs, and initial investment settings.

        """
        return self.config.get("trading", {})

    def get_time_config(self) -> Dict[str, Any]:
        """Get the time configuration section.

        Returns
        -------
            Dictionary containing time configuration, including start time,
            end time, and candle interval settings.

        """
        return self.config.get("time", {})

    def get_system_config(self) -> Dict[str, Any]:
        """Get the system configuration section.

        Returns
        -------
            Dictionary containing system configuration, including system-wide
            settings and limits.

        """
        return self.config.get("system", {})

    def get_data_config(self) -> Dict[str, Any]:
        """Get the data configuration section.

        Returns
        -------
            Dictionary containing data configuration, including data consistency
            settings and other data-related parameters.

        """
        return self.config.get("data", {})

    def get_initial_investment(self) -> Dict[str, Dict[str, float]]:
        """Get the initial investment configuration.

        Returns
        -------
            Dictionary mapping exchange names to their asset balances.
            Format: {exchange: {symbol: balance}}

        """
        trading_config = self.get_trading_config()
        initial_investment = trading_config.get("initial_investment", {})

        processed_initial_investment = {}

        for exchange, balances in initial_investment.items():
            processed_initial_investment[exchange] = balances["symbols"]

        return processed_initial_investment
