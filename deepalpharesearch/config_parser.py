import yaml

CONFIG_PATH = "config.yaml"


class Config:
    """Config class that parses and transforms the config.yaml file."""

    def __init__(self, config_path: str = CONFIG_PATH) -> None:
        """Initialize the main config.

        Args:
        ----
            config_path: Path to the main configuration file. Defaults to CONFIG_PATH.

        """
        self.config_path = config_path
        self.config = self._load()

    def _load(self) -> dict:
        with open(self.config_path, "r") as file:
            return yaml.safe_load(file)

    def get_logging_config(self) -> dict:
        """Get the logging configuration from the config file.

        Returns
        -------
            dict: The logging configuration settings.

        """
        return self.config["logging"]
