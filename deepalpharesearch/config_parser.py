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

    def database_url(self, asynchronous: bool = False) -> str:
        common_part = f'/{self.config["data_persistence"]["data_dir"]}/{self.config["data_persistence"]["database_path"]}'
        if asynchronous:
            database_url = self.config["data_persistence"]["database_prefix_async"] + common_part
            return database_url
        else:
            database_url = self.config["data_persistence"]["database_prefix_sync"] + common_part
            return database_url


