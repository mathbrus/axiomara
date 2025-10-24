import yaml

CONFIG_PATH = "./deepalpharesearch/config.yaml"


class Config:
    """Parses and transforms configuration settings from YAML files.

    This class handles loading and accessing configuration settings from a YAML file.
    It provides methods to access different sections of the configuration and
    ensures proper configuration validation and error handling.

    Attributes
    ----------
        config_path: Path to the configuration file.
        config: The loaded configuration data.

    """

    def __init__(self, config_path: str = CONFIG_PATH) -> None:
        """Initialize the main config.

        Args:
        ----
            config_path: Path to the main configuration file.
                Defaults to CONFIG_PATH.

        """
        self.config_path = config_path
        self.config = self._load()

    def _load(self) -> dict:
        """Load the configuration from the YAML file.

        Returns
        -------
            The parsed configuration data.

        Raises
        ------
            FileNotFoundError: If the configuration file does not exist.
            yaml.YAMLError: If the YAML file is malformed.

        """
        with open(self.config_path, "r") as file:
            return yaml.safe_load(file)

    def get_logging_config(self) -> dict:
        """Get the logging configuration from the config file.

        Returns
        -------
            The logging configuration settings containing log levels
            and other logging-related parameters.

        Raises
        ------
            KeyError: If the logging section is not found in the config.

        """
        return self.config["logging"]

    def get_data_download_config(self) -> dict:
        """Get the data download configuration from the config file.

        Returns
        -------
            The data download configuration settings.

        """
        return self.config["data_download"]
