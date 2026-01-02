import yaml
from pathlib import Path
from typing import Optional

from agent.llm.base import PolyStratLLMBase
from agent.llm.factory import create_llm
from agent.llm.types import LLMConfig
from agent.llm.validator import LLMConfigValidator

CONFIG_PATH = Path("/app/agent/config.yaml")


class AgentConfig:
    """Configuration for agent.

    This class loads and provides access to configuration settings from the
    agent YAML config.

    Attributes
    ----------
        main_logging_level: Logging level for the main application
        third_party_logging_level: Logging level for third-party libraries
        llm_config: Validated LLMConfig object
        max_validation_attempts: Maximum number of validation retry attempts

    """

    def __init__(self):
        """Load configuration from YAML file."""
        with open(CONFIG_PATH, "r") as f:
            config = yaml.safe_load(f)

        logging = config.get("logging")
        self.main_logging_level = logging.get("main_logging_level")
        self.third_party_logging_level = logging.get("third_party_logging_level")

        # LLM configuration with validation
        llm_config_dict = config.get("llm")
        
        # Validate and create LLMConfig
        self.llm_config: LLMConfig = LLMConfigValidator.validate(llm_config_dict)
        
        # Lazy initialization of LLM instance
        self._llm_instance: Optional[PolyStratLLMBase] = None

        validation = config.get("validation")
        self.max_validation_attempts = validation.get("max_attempts")
    
    def get_llm(self) -> PolyStratLLMBase:
        """Get or create LLM instance.
        
        This method lazily creates the LLM instance on first access using
        the validated configuration. Subsequent calls return the same instance.
        
        Returns
        -------
            LLM instance inheriting from PolyStratLLMBase
            
        Raises
        ------
            ValueError: If LLM configuration is invalid
            ImportError: If required vendor package is not installed
        """
        if self._llm_instance is None:
            self._llm_instance = create_llm(self.llm_config)
        return self._llm_instance
