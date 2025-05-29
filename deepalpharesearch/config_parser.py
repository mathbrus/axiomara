import yaml

CONFIG_PATH = "config.yaml"

class Config:
    """
    Config class that parses and transforms the config.yaml file.
    """
    def __init__(self, config_path: str = CONFIG_PATH) -> None:
        self.config_path = config_path
        self.config = self._load()

    def _load(self) -> dict:
        with open(self.config_path, 'r') as file:
            return yaml.safe_load(file)
        
    def get_logging_config(self) -> dict:
        return self.config["logging"]


