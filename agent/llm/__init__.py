"""LLM vendor abstraction layer.

This module provides a unified interface for LLM wrappers that supports
multiple vendors, configuration validation, and observability integration.

Main exports:
    - PolyStratLLMBase: Abstract base class for all LLM implementations
    - LLMVendor: Enum of supported LLM vendors
    - LLMConfig: Configuration dataclass for LLM instances
    - create_llm: Factory function to create LLM instances
    - LLMConfigValidator: Validator for LLM configuration
"""

from agent.llm.base import PolyStratLLMBase
from agent.llm.factory import LLMConfig, LLMVendor, create_llm
from agent.llm.validator import LLMConfigValidator

__all__ = [
    "PolyStratLLMBase",
    "LLMVendor",
    "LLMConfig",
    "create_llm",
    "LLMConfigValidator",
]
