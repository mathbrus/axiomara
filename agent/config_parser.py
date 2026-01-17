import os
import yaml
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from agent.enums import LLMVendor
from agent.llm.registry import get_supported_models

CONFIG_PATH = Path("/app/agent/config.yaml")


@dataclass
class LLMConfig:
    """Configuration for an LLM instance.
    
    Attributes
    ----------
        vendor: LLM vendor to use
        model: Model name (e.g., "gpt-4", "claude-3-opus")
        temperature: Temperature setting (0.0 to 2.0)
        api_key: API key for the LLM service (read from environment variables)
        base_url: Optional custom endpoint URL
        responses: Optional list of predefined responses 
            for mock LLM (randomly selected from).
    """
    
    vendor: LLMVendor
    model: str
    temperature: float
    api_key: Optional[str] = None
    base_url: Optional[str] = None  # For custom endpoints
    responses: Optional[List[str]] = None


class LLMConfigValidator:
    """Validates LLM configuration against supported options.
    
    This class validates LLM configuration dictionaries from YAML files
    and converts them into validated LLMConfig objects. It ensures that:
    - Vendor is supported
    - Model is supported for the selected vendor
    - Temperature is within valid range (0-2)
    - Required fields are present
    """
    
    @classmethod
    def validate(cls, config: Dict[str, Any]) -> LLMConfig:
        """Validate and parse LLM configuration.
        
        Validates the configuration dictionary and returns a validated
        LLMConfig object. Performs the following validations:
        1. Vendor must be a supported LLMVendor value
        2. Model must be specified
        3. Model must be supported for the selected vendor
        4. Temperature must be a number between 0 and 2
        
        Args
        ----
            config: LLM-Section of the configuration dictionary from YAML file
            
        Returns
        -------
            Validated LLMConfig object
            
        Raises
        ------
            ValueError: If configuration is invalid or unsupported
        """
        # Validate vendor
        vendor_str = config.get("vendor")
        if not vendor_str:
            supported_vendors = [v.value for v in LLMVendor]
            raise ValueError(
                f"LLM vendor must be specified. "
                f"Supported vendors: {supported_vendors}"
            )
        
        try:
            vendor = LLMVendor(vendor_str)
        except ValueError:
            supported_vendors = [v.value for v in LLMVendor]
            raise ValueError(
                f"Unsupported LLM vendor: {vendor_str}. "
                f"Supported vendors: {supported_vendors}"
            )
        
        # Validate model
        model = config.get("model")
        if not model:
            raise ValueError("LLM model must be specified")
        
        # Validate model is supported for vendor
        supported_models = get_supported_models(vendor)
        if model not in supported_models:
            raise ValueError(
                f"Model '{model}' not supported for vendor '{vendor.value}'. "
                f"Supported models: {supported_models}"
            )
        
        # Validate temperature
        temperature = config.get("temperature", 0.1)
        if not isinstance(temperature, (int, float)):
            raise ValueError(
                f"Temperature must be a number, got {type(temperature).__name__}"
            )
        if not (0 <= temperature <= 2):
            raise ValueError(
                f"Temperature must be between 0 and 2, got {temperature}"
            )
        
        # Get API key from environment variable
        api_key = None
        if vendor == LLMVendor.OPENAI:
            api_key = os.getenv("OPENAI_API_KEY")
        # Mock vendor doesn't need an API key
        
        # Create and return validated config
        return LLMConfig(
            vendor=vendor,
            model=model,
            temperature=temperature,
            api_key=api_key,
            base_url=config.get("base_url"),
            responses=config.get("responses", []),
        )


class AgentConfig:
    """Configuration for agent.

    This class loads and provides access to configuration settings from the
    agent YAML config.

    Attributes
    ----------
        main_logging_level: Logging level for the main application
        third_party_logging_level: Logging level for third-party libraries
        llm_config: Validated LLMConfig object
        max_code_validation_attempts: Maximum number of code validation retry attempts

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
    

        validation = config.get("validation")
        self.max_code_validation_attempts = validation.get("max_attempts")

