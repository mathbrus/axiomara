"""LLM factory function.

This module provides the factory function to create LLM instances.
It uses the registry to determine which implementation to use for each vendor.
"""

from agent.llm.base import PolyStratLLMBase
from agent.llm.types import LLMConfig, LLMVendor


def create_llm(config: LLMConfig) -> PolyStratLLMBase:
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
