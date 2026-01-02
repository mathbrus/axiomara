"""OpenAI LLM implementation.

This module provides a PolyStrat wrapper around LangChain's ChatOpenAI
that integrates with the observability system.
"""

from typing import Any, Dict

from langchain_openai import ChatOpenAI

from agent.llm.base import PolyStratLLMBase
from agent.llm.factory import LLMConfig, LLMVendor


class PolyStratChatOpenAI(ChatOpenAI, PolyStratLLMBase):
    """PolyStrat wrapper for OpenAI ChatOpenAI.
    
    This class extends LangChain's ChatOpenAI with PolyStrat's observability
    integration. It tracks token usage, latency, and other metrics while
    maintaining full compatibility with LangChain's ChatOpenAI interface.
    
    Attributes
    ----------
        _config: LLM configuration used to create this instance
    """
    
    def __init__(self, config: LLMConfig):
        """Initialize OpenAI LLM wrapper.
        
        Args
        ----
            config: LLM configuration (must have vendor=OPENAI)
            
        Raises
        ------
            ValueError: If vendor is not OPENAI
        """
        if config.vendor != LLMVendor.OPENAI:
            raise ValueError(
                f"Invalid vendor for OpenAI implementation: {config.vendor}. "
                f"Expected: {LLMVendor.OPENAI}"
            )
        
        # Initialize ChatOpenAI parent with config values
        super().__init__(
            model=config.model,
            temperature=config.temperature,
            openai_api_key=config.api_key,
            base_url=config.base_url,
        )
        self._config = config
    
    @property
    def model_name(self) -> str:
        """Return the model name.
        
        Returns
        -------
            Model name from ChatOpenAI's model attribute or config
        """
        # ChatOpenAI stores model name in self.model attribute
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
        """Perform actual OpenAI invocation.
        
        Calls the parent ChatOpenAI's invoke method to make the actual
        API call to OpenAI.
        
        Args
        ----
            prompt: The prompt/message to send to OpenAI
            
        Returns
        -------
            Response object from OpenAI
        """
        return super().invoke(prompt)
    
    def _extract_token_usage(self, response: Any) -> Dict[str, int]:
        """Extract token usage from OpenAI response.
        
        OpenAI responses include token usage in response_metadata.token_usage.
        
        Args
        ----
            response: The OpenAI response object
            
        Returns
        -------
            Dictionary with token usage: input_tokens, output_tokens, total_tokens
        """
        # Extract token usage from response metadata
        # LangChain OpenAI responses include usage_metadata
        response_metadata = getattr(response, 'response_metadata', {})
        usage_metadata = response_metadata.get('token_usage', {})
        
        return {
            "input_tokens": usage_metadata.get('prompt_tokens', 0),
            "output_tokens": usage_metadata.get('completion_tokens', 0),
            "total_tokens": usage_metadata.get('total_tokens', 0),
        }
