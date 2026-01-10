import random
from typing import Any, Dict, List, Optional

from langchain_core.messages import AIMessage

from agent.config_parser import LLMConfig
from agent.enums import LLMVendor
from agent.llm.base import PolyStratLLMBase


class PolyStratMockLLM(PolyStratLLMBase):
    """Mock LLM for testing purposes.
    
    This class provides a mock implementation of the LLM interface that
    returns predefined responses without making actual API calls. It randomly
    selects from a list of predefined responses, making it useful for testing
    scenarios where you need predictable behavior.
    
    Attributes
    ----------
        _config: LLM configuration
        _responses: List of predefined response strings
    """
    
    def __init__(self, config: LLMConfig, responses: Optional[List[str]] = None):
        """Initialize mock LLM.
        
        Args
        ----
            config: LLM configuration (must have vendor=MOCK)
            responses: Optional list of predefined responses (randomly selected from).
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
            "Sample response\n"
        ]
    
    @property
    def model_name(self) -> str:
        """Return the model name.
        
        Returns
        -------
            Model name from config
        """
        return self._config.model
    
    def invoke(self, prompt: Any) -> Any:
        """Invoke mock LLM with observability tracking.
        
        Args
        ----
            prompt: The prompt/message to send to the LLM
            
        Returns
        -------
            AIMessage response with observability data attached
        """
        return self._track_invoke(prompt)
    
    def _do_invoke(self, prompt: Any) -> AIMessage:
        """Return mock response.
        
        Randomly selects from predefined responses.
        
        Args
        ----
            prompt: The prompt/message (ignored for mock)
            
        Returns
        -------
            AIMessage with mock response content
        """
        # Randomly select from predefined responses
        response_text = random.choice(self._responses)
        
        # Create a response object similar to LangChain's AIMessage
        response = AIMessage(content=response_text)
        return response
    
    def _extract_token_usage(self, response: AIMessage, prompt: Any = None) -> Dict[str, int]:
        """Return mock token usage.
        
        Estimates token usage based on content length using a rough
        approximation (4 characters per token). Counts input tokens from
        the extracted prompts.
        
        Args
        ----
            response: The response object (AIMessage)
            prompt: Prompt object. Extracts system and user prompts to count
                input tokens accurately.
            
        Returns
        -------
            Dictionary with estimated token usage
        """
        # Count output tokens from response (rough approximation: 4 chars per token)
        content = response.content if hasattr(response, 'content') else str(response)
        output_tokens = len(content) // 4
        
        # Count input tokens from prompt
        prompt_data = self._extract_prompts(prompt)
        system_prompt = prompt_data.get("system_prompt") or ""
        user_prompt = prompt_data.get("user_prompt") or ""
        input_tokens = (len(system_prompt) + len(user_prompt)) // 4
        
        total_tokens = input_tokens + output_tokens
        
        return {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
        }
