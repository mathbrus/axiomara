"""Anthropic LLM implementation.

This module provides a PolyStrat wrapper around LangChain's ChatAnthropic
that integrates with the observability system.
"""

from typing import Any, Dict

from langchain_anthropic import ChatAnthropic

from agent.config_parser import LLMConfig
from agent.enums import LLMVendor
from agent.llm.base import PolyStratLLMBase


class PolyStratChatAnthropic(ChatAnthropic, PolyStratLLMBase):
    """PolyStrat wrapper for Anthropic ChatAnthropic.
    
    This class extends LangChain's ChatAnthropic with PolyStrat's observability
    integration. It tracks token usage, latency, and other metrics while
    maintaining full compatibility with LangChain's ChatAnthropic interface.
    
    Attributes
    ----------
        _config: LLM configuration used to create this instance
    """
    
    def __init__(self, config: LLMConfig):
        """Initialize Anthropic LLM wrapper.
        
        Args
        ----
            config: LLM configuration (must have vendor=ANTHROPIC)
            
        Raises
        ------
            ValueError: If vendor is not ANTHROPIC
        """
        if config.vendor != LLMVendor.ANTHROPIC:
            raise ValueError(
                f"Invalid vendor for Anthropic implementation: {config.vendor}. "
                f"Expected: {LLMVendor.ANTHROPIC}"
            )
        
        # Initialize ChatAnthropic parent with config values
        # API key is read from ANTHROPIC_API_KEY environment variable by LangChain
        super().__init__(
            model=config.model,
            temperature=config.temperature,
        )
        self._config = config
    
    @property
    def model_name(self) -> str:
        """Return the model name.
        
        Returns
        -------
            Model name from ChatAnthropic's model attribute or config
        """
        # ChatAnthropic stores model name in self.model attribute
        return getattr(self, 'model', None) or self._config.model
    
    def invoke(self, prompt: Any) -> Any:
        """Invoke with observability tracking.
        
        Args
        ----
            prompt: The prompt/message to send to the LLM
            
        Returns
        -------
            Response object with observability data attached
        """
        return self._track_invoke(prompt)
    
    def _do_invoke(self, prompt: Any) -> Any:
        """Perform actual Anthropic invocation.
        
        Calls the parent ChatAnthropic's invoke method to make the actual
        API call to Anthropic.
        
        Args
        ----
            prompt: The prompt/message to send to Anthropic
            
        Returns
        -------
            Response object from Anthropic
        """
        return super().invoke(prompt)
    
    def _extract_token_usage(self, response: Any, prompt: Any = None) -> Dict[str, int]:
        """Extract token usage from Anthropic response.
        
        Anthropic responses include token usage in response_metadata.usage.
        The prompt parameter is available but not used since Anthropic provides
        accurate token counts in the response metadata.
        
        Args
        ----
            response: The Anthropic response object
            prompt: Optional prompt object (not used, Anthropic metadata is authoritative)
            
        Returns
        -------
            Dictionary with token usage: input_tokens, output_tokens, total_tokens
        """
        response_metadata = response.response_metadata
        usage = response_metadata.get('usage', {})
        
        input_tokens = usage.get('input_tokens', 0)
        output_tokens = usage.get('output_tokens', 0)
        total_tokens = usage.get('total_tokens', input_tokens + output_tokens)
        
        return {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }
