"""Mock LLM implementation for testing purposes.

This module provides a mock LLM implementation that returns predefined
responses without making actual API calls. Useful for testing and development.
"""

from typing import Any, Dict, List, Optional

from langchain_core.messages import AIMessage

from agent.llm.base import PolyStratLLMBase
from agent.llm.factory import LLMConfig, LLMVendor


class PolyStratMockLLM(PolyStratLLMBase):
    """Mock LLM for testing purposes.
    
    This class provides a mock implementation of the LLM interface that
    returns predefined responses without making actual API calls. It cycles
    through a list of predefined responses, making it useful for testing
    scenarios where you need predictable behavior.
    
    Attributes
    ----------
        _config: LLM configuration
        _responses: List of predefined response strings
        _response_index: Current index in the response cycle
    """
    
    def __init__(self, config: LLMConfig, responses: Optional[List[str]] = None):
        """Initialize mock LLM.
        
        Args
        ----
            config: LLM configuration (must have vendor=MOCK)
            responses: Optional list of predefined responses (cycles through them).
                If not provided, uses a default mock response.
                
        Raises
        ------
            ValueError: If vendor is not MOCK
        """
        if config.vendor != LLMVendor.MOCK:
            raise ValueError(
                f"Invalid vendor for Mock implementation: {config.vendor}. "
                f"Expected: {LLMVendor.MOCK}"
            )
        
        self._config = config
        self._responses = responses or [
            "# Mock LLM Response\n\ndef strategy_function():\n    return 'mock_result'\n"
        ]
        self._response_index = 0
    
    @property
    def model_name(self) -> str:
        """Return the model name.
        
        Returns
        -------
            Model name from config, or "mock-model" as default
        """
        return self._config.model or "mock-model"
    
    def invoke(self, *args, **kwargs) -> Any:
        """Invoke mock LLM with observability tracking.
        
        Args
        ----
            *args: Positional arguments (first arg is typically the prompt)
            **kwargs: Keyword arguments
            
        Returns
        -------
            AIMessage response with observability data attached
        """
        prompt = args[0] if args else None
        return self._track_invoke(prompt)
    
    def _do_invoke(self, prompt: Any) -> AIMessage:
        """Return mock response.
        
        Cycles through predefined responses, wrapping around when the
        end is reached.
        
        Args
        ----
            prompt: The prompt/message (ignored for mock)
            
        Returns
        -------
            AIMessage with mock response content
        """
        # Cycle through predefined responses
        response_text = self._responses[self._response_index % len(self._responses)]
        self._response_index += 1
        
        # Create a response object similar to LangChain's AIMessage
        response = AIMessage(content=response_text)
        return response
    
    def _extract_token_usage(self, response: AIMessage) -> Dict[str, int]:
        """Return mock token usage.
        
        Estimates token usage based on content length using a rough
        approximation (4 characters per token).
        
        Args
        ----
            response: The response object (AIMessage)
            
        Returns
        -------
            Dictionary with estimated token usage
        """
        # Estimate tokens based on content length (rough approximation)
        content = response.content if hasattr(response, 'content') else str(response)
        estimated_tokens = len(content) // 4  # Rough estimate: 4 chars per token
        
        return {
            "input_tokens": estimated_tokens // 2,
            "output_tokens": estimated_tokens // 2,
            "total_tokens": estimated_tokens,
        }
