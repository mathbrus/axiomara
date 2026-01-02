"""LLM vendor and model registry.

This module provides a centralized registry of supported LLM vendors and models.
This knowledge is separated from validation and factory logic to maintain
clear separation of concerns.
"""

from agent.llm.types import LLMVendor


# Define supported models per vendor
# This is the single source of truth for which models are supported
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


def get_supported_models(vendor: LLMVendor) -> list[str]:
    """Get list of supported models for a vendor.
    
    Args
    ----
        vendor: The LLM vendor
        
    Returns
    -------
        List of supported model names for the vendor
    """
    return SUPPORTED_MODELS.get(vendor, [])

