"""Configuration loader for agent service."""

import yaml
from pathlib import Path
from typing import Optional


class AgentServiceConfig:
    """Configuration for agent service.

    This class loads and provides access to configuration settings from the
    agent service YAML configuration file.

    Attributes
    ----------
        llm_model: The LLM model to use for code generation
        llm_temperature: The temperature setting for LLM generation
        max_validation_attempts: Maximum number of validation retry attempts
    """

    def __init__(self):
        """Load configuration from YAML file.

        Raises
        ------
            FileNotFoundError: If the configuration file does not exist.
            yaml.YAMLError: If the YAML file is malformed.
        """
        config_path = Path(__file__).parent / "config.yaml"

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        llm = config.get("llm")
        self.llm_model = llm.get("model")
        self.llm_temperature = llm.get("temperature")

        validation = config.get("validation")
        self.max_validation_attempts = validation.get("max_attempts")


# Global config instance
_config_instance: Optional[AgentServiceConfig] = None


def get_config() -> AgentServiceConfig:
    """Get the agent service configuration instance.

    Returns
    -------
        AgentServiceConfig: The configuration instance.
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = AgentServiceConfig()
    return _config_instance

