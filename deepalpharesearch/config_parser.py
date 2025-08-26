import yaml

CONFIG_PATH = "./deepalpharesearch/config.yaml"


class Config:
    """Config class that parses and transforms the config.yaml file.

    This class handles loading and accessing configuration settings from a YAML file.
    It provides methods to access different sections of the configuration.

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

    def get_data_downloader_config(self) -> dict:
        """Get the data downloader configuration from the config file.

        Returns
        -------
            The data downloader configuration settings.

        """
        return self.config["data_downloader"]
