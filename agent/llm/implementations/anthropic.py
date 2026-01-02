"""Anthropic LLM implementation.

This module provides a PolyStrat wrapper around LangChain's ChatAnthropic
that integrates with the observability system.
"""

from typing import Any, Dict

from langchain_anthropic import ChatAnthropic

from agent.llm.base import PolyStratLLMBase
from agent.llm.factory import LLMConfig, LLMVendor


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
        super().__init__(
            model=config.model,
            temperature=config.temperature,
            anthropic_api_key=config.api_key,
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
    
    def invoke(self, *args: Any, **kwargs: Any) -> Any:
        """Invoke with observability tracking.
        
        Args
        ----
            *args: Positional arguments (first arg is typically the prompt)
            **kwargs: Keyword arguments
            
        Returns
        -------
            Response object with observability data attached
        """
        prompt = args[0] if args else None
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
    
    def _extract_token_usage(self, response: Any) -> Dict[str, int]:
        """Extract token usage from Anthropic response.
        
        Anthropic responses use a different metadata structure than OpenAI.
        Token usage is typically in response_metadata.usage.
        
        Args
        ----
            response: The Anthropic response object
            
        Returns
        -------
            Dictionary with token usage: input_tokens, output_tokens, total_tokens
        """
        response_metadata = getattr(response, 'response_metadata', {})
        usage_metadata = response_metadata.get('usage', {})
        
        # Anthropic may use 'input_tokens' and 'output_tokens' directly
        # or may need to be extracted differently depending on LangChain version
        input_tokens = usage_metadata.get('input_tokens', 0)
        output_tokens = usage_metadata.get('output_tokens', 0)
        total_tokens = usage_metadata.get('total_tokens', 0)
        
        # If total_tokens is not provided, calculate it
        if not total_tokens and (input_tokens or output_tokens):
            total_tokens = input_tokens + output_tokens
        
        return {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }
