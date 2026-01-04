from enum import Enum


class LLMVendor(str, Enum):
    """Supported LLM vendors.
    
    Attributes
    ----------
        OPENAI: OpenAI models (GPT-4, GPT-3.5, etc.)
        MOCK: Mock LLM for testing purposes
    """
    
    OPENAI = "openai"
    # ANTHROPIC = "anthropic"
    MOCK = "mock"  # For testing

