import yaml
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from agent.enums import LLMVendor
from agent.llm.registry import get_supported_models, get_vendor_from_model

CONFIG_PATH = Path("/app/agent/config.yaml")


@dataclass
class LLMConfig:
    """Configuration for an LLM instance.
    
    Attributes
    ----------
        vendor: LLM vendor (auto-detected from model name)
        model: Model name (e.g., "gpt-5-nano", "mock-model")
        temperature: Temperature setting (0.0 to 2.0)
        responses: Optional list of predefined responses 
            for mock LLM (randomly selected from).
    """
    
    vendor: LLMVendor
    model: str
    temperature: float
    responses: Optional[List[str]] = None


class LLMConfigValidator:
    """Validates LLM configuration against supported options.
    
    This class validates LLM configuration dictionaries and converts them
    into validated LLMConfig objects. It ensures that:
    - Model is specified and supported
    - Temperature is within valid range (0-2)
    - Vendor is automatically determined from model name
    """
    
    @classmethod
    def validate(cls, config: Dict[str, Any]) -> LLMConfig:
        """Validate and parse LLM configuration.
        
        Validates the configuration dictionary and returns a validated
        LLMConfig object. Performs the following validations:
        1. Model must be specified
        2. Model must be supported (vendor is auto-detected)
        3. Temperature must be a number between 0 and 2
        
        Args
        ----
            config: LLM configuration dictionary
            
        Returns
        -------
            Validated LLMConfig object
            
        Raises
        ------
            ValueError: If configuration is invalid or unsupported
        """
        # Validate model
        model = config.get("model")
        if not model:
            raise ValueError("LLM model must be specified")
        
        # Auto-detect vendor from model name
        vendor = get_vendor_from_model(model)
        
        # Validate temperature
        temperature = config.get("temperature", 0.2)
        if not isinstance(temperature, (int, float)):
            raise ValueError(
                f"Temperature must be a number, got {type(temperature).__name__}"
            )
        if not (0 <= temperature <= 2):
            raise ValueError(
                f"Temperature must be between 0 and 2, got {temperature}"
            )
        
        # Create and return validated config
        return LLMConfig(
            vendor=vendor,
            model=model,
            temperature=temperature,
            responses=config.get("responses"),
        )


class AgentConfig:
    """Configuration for agent.

    This class loads and provides access to configuration settings from the
    agent YAML config.

    Attributes
    ----------
        main_logging_level: Logging level for the main application
        third_party_logging_level: Logging level for third-party libraries
        max_code_validation_attempts: Maximum number of code validation retry attempts

    """

    def __init__(self):
        """Load configuration from YAML file."""
        with open(CONFIG_PATH, "r") as f:
            config = yaml.safe_load(f)

        logging = config.get("logging")
        self.main_logging_level = logging.get("main_logging_level")
        self.third_party_logging_level = logging.get("third_party_logging_level")

        code_validation = config.get("code_validation")
        self.max_code_validation_attempts = code_validation.get("max_attempts")

