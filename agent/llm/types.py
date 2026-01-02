"""LLM type definitions.

This module provides the core types used for LLM configuration:
- LLMVendor: Enum of supported LLM vendors
- LLMConfig: Dataclass for LLM configuration
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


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

