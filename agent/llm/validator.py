"""LLM configuration validator.

This module provides validation logic for LLM configuration dictionaries,
ensuring that only supported vendors and models are used, and that
configuration values are within acceptable ranges.
"""

from typing import Any, Dict

from agent.llm.factory import LLMConfig, LLMVendor


class LLMConfigValidator:
    """Validates LLM configuration against supported options.
    
    This class validates LLM configuration dictionaries from YAML files
    and converts them into validated LLMConfig objects. It ensures that:
    - Vendor is supported
    - Model is supported for the selected vendor
    - Temperature is within valid range (0-2)
    - Required fields are present
    
    Attributes
    ----------
        SUPPORTED_MODELS: Dictionary mapping vendors to their supported models
    """
    
    # Define supported models per vendor
    SUPPORTED_MODELS = {
        LLMVendor.OPENAI: [
            "gpt-4",
            "gpt-4-turbo",
            "gpt-3.5-turbo",
            "gpt-4o",
            "gpt-4o-mini",
        ],
        LLMVendor.ANTHROPIC: [
            "claude-3-opus",
            "claude-3-sonnet",
            "claude-3-haiku",
            "claude-3-5-sonnet",
            "claude-3-5-haiku",
        ],
        LLMVendor.MOCK: ["mock-model"],  # Mock doesn't care about model name
    }
    
    @classmethod
    def validate(cls, config: Dict[str, Any]) -> LLMConfig:
        """Validate and parse LLM configuration.
        
        Validates the configuration dictionary and returns a validated
        LLMConfig object. Performs the following validations:
        1. Vendor must be a supported LLMVendor value
        2. Model must be specified
        3. Model must be supported for the selected vendor (except MOCK)
        4. Temperature must be a number between 0 and 2
        
        Args
        ----
            config: Configuration dictionary from YAML file
            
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
        
        # Validate model is supported for vendor (skip for MOCK)
        if vendor != LLMVendor.MOCK:
            supported_models = cls.SUPPORTED_MODELS.get(vendor, [])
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
        
        # Create and return validated config
        return LLMConfig(
            vendor=vendor,
            model=model,
            temperature=float(temperature),  # Ensure it's a float
            api_key=config.get("api_key"),
            base_url=config.get("base_url"),
        )
