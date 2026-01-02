"""LLM factory function and configuration types.

This module provides the factory function to create LLM instances
and the core types (LLMVendor enum and LLMConfig dataclass) used
for LLM configuration.
"""

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from agent.llm.base import PolyStratLLMBase


class LLMVendor(str, Enum):
    """Supported LLM vendors.
    
    Attributes
    ----------
        OPENAI: OpenAI models (GPT-4, GPT-3.5, etc.)
        ANTHROPIC: Anthropic models (Claude 3 Opus, Sonnet, Haiku)
        MOCK: Mock LLM for testing purposes
    """
    
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    MOCK = "mock"  # For testing


@dataclass
class LLMConfig:
    """Configuration for an LLM instance.
    
    Attributes
    ----------
        vendor: LLM vendor to use
        model: Model name (e.g., "gpt-4", "claude-3-opus")
        temperature: Temperature setting (0.0 to 2.0)
        api_key: Optional API key for the LLM service
        base_url: Optional custom endpoint URL
    """
    
    vendor: LLMVendor
    model: str
    temperature: float
    api_key: Optional[str] = None
    base_url: Optional[str] = None  # For custom endpoints


def create_llm(config: LLMConfig) -> "PolyStratLLMBase":
    """Create an LLM instance from configuration.
    
    Simple factory function - add new vendors here as needed.
    Lazy imports keep dependencies optional, so vendor-specific
    packages are only imported when needed.
    
    Args
    ----
        config: LLM configuration
        
    Returns
    -------
        LLM instance inheriting from PolyStratLLMBase
        
    Raises
    ------
        ValueError: If vendor is not supported
        ImportError: If required vendor package is not installed
    """
    if config.vendor == LLMVendor.OPENAI:
        from agent.llm.implementations.openai import PolyStratChatOpenAI
        return PolyStratChatOpenAI(config)
    elif config.vendor == LLMVendor.ANTHROPIC:
        from agent.llm.implementations.anthropic import PolyStratChatAnthropic
        return PolyStratChatAnthropic(config)
    elif config.vendor == LLMVendor.MOCK:
        from agent.llm.implementations.mock import PolyStratMockLLM
        return PolyStratMockLLM(config)
    else:
        supported_vendors = [v.value for v in LLMVendor]
        raise ValueError(
            f"Unsupported LLM vendor: {config.vendor}. "
            f"Supported vendors: {supported_vendors}"
        )
