import yaml
from pathlib import Path

CONFIG_PATH = Path("/app/agent/config.yaml")


class AgentConfig:
    """Configuration for agent.

    This class loads and provides access to configuration settings from the
    agent YAML config.

    Attributes
    ----------
        main_logging_level: Logging level for the main application
        third_party_logging_level: Logging level for third-party libraries
        llm_model: The LLM model to use for code generation
        llm_temperature: The temperature setting for LLM generation
        max_validation_attempts: Maximum number of validation retry attempts

    """

    def __init__(self):
        """Load configuration from YAML file."""
        with open(CONFIG_PATH, "r") as f:
            config = yaml.safe_load(f)

        logging = config.get("logging")
        self.main_logging_level = logging.get("main_logging_level")
        self.third_party_logging_level = logging.get("third_party_logging_level")

        llm = config.get("llm")
        self.llm_model = llm.get("model")
        self.llm_temperature = llm.get("temperature")

        validation = config.get("validation")
        self.max_validation_attempts = validation.get("max_attempts")
