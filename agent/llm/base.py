import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict


class PolyStratLLMBase(ABC):
    """Abstract base class for PolyStrat LLM implementations with observability integration.
    
    This class defines the interface that all LLM implementations must follow
    and handles the integration with the observability system. Subclasses must
    implement the abstract methods to provide vendor-specific functionality.
    
    Attributes
    ----------
        _observability_data: Dictionary attached to response objects containing
            metrics about the LLM call (tokens, latency, etc.)
    """
    
    @abstractmethod
    def invoke(self, prompt: Any) -> Any:
        """Invoke the LLM and return a response with observability data.
        
        This method should be implemented by subclasses to call `_track_invoke`
        with the appropriate prompt.
        
        Args
        ----
            prompt: The prompt/message to send to the LLM
            
        Returns
        -------
            Response object with `_observability_data` attribute containing:
            - model: Model name
            - input_tokens: Number of input tokens
            - output_tokens: Number of output tokens
            - total_tokens: Total tokens used
            - latency_seconds: Request latency in seconds
            - timestamp: ISO timestamp of the call
            - prompt_length: Length of the prompt in characters
            - response_length: Length of the response in characters
            - system_prompt: System prompt content (if present)
            - user_prompt: User prompt content (if present)
        """
        ...
    
    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the model name.
        
        Returns
        -------
            Model name as a string
        """
        ...
    
    def _extract_prompts(self, prompt: Any) -> Dict[str, Any]:
        """Extract system and user prompts from various prompt formats.
        
        This method handles different LangChain prompt formats:
        - ChatPromptTemplate: Formats the template to extract messages
        - List of message objects: Directly extracts from message objects
        - Plain string: Treats as user prompt
        
        Args
        ----
            prompt: The prompt object in various formats
            
        Returns
        -------
            Dictionary with 'system_prompt' and 'user_prompt' keys.
            Values are None if not found or extraction fails.
        """
        system_prompt = None
        user_prompt = None
        
        try:
            # Case 1: ChatPromptTemplate (unformatted template)
            if hasattr(prompt, 'format_messages'):
                # Format the template to get actual messages
                # For templates without variables, format_messages() works with no args
                # For templates with variables, this might fail, but we handle gracefully
                try:
                    messages = prompt.format_messages()
                except Exception:
                    # Template might require variables, try with empty dict
                    try:
                        messages = prompt.format_messages({})
                    except Exception:
                        # If both fail, we can't extract - return None values
                        messages = []
                
                for msg in messages:
                    msg_type = getattr(msg, 'type', None)
                    msg_content = getattr(msg, 'content', None)
                    if msg_type == 'system':
                        system_prompt = msg_content
                    elif msg_type in ('human', 'user'):
                        user_prompt = msg_content
            
            # Case 2: Already a list of message objects
            elif isinstance(prompt, list):
                for msg in prompt:
                    msg_type = getattr(msg, 'type', None)
                    msg_content = getattr(msg, 'content', None)
                    if msg_type == 'system':
                        system_prompt = msg_content
                    elif msg_type in ('human', 'user'):
                        user_prompt = msg_content
            
            # Case 3: Plain string (fallback)
            elif isinstance(prompt, str):
                user_prompt = prompt
                
        except Exception:
            # Gracefully handle any extraction failures
            # Return None values if extraction fails
            pass
        
        return {
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
        }
    
    def _track_invoke(self, prompt: Any) -> Any:
        """Invoke LLM and add observability data to response.
        
        This method integrates with the observability system by attaching
        `_observability_data` to the response, which can then be logged by
        the observability module. It handles timing, token extraction, and
        metadata collection.
        
        Args
        ----
            prompt: The prompt/message to send to the LLM
            
        Returns
        -------
            Response object with `_observability_data` attribute attached
        """
        started_at = datetime.now(timezone.utc).isoformat()
        start_time = time.time()
        
        # Call the actual invoke (implemented by subclass)
        response = self._do_invoke(prompt)
        
        latency = time.time() - start_time
        
        # Extract token usage (vendor-specific)
        token_usage = self._extract_token_usage(response, prompt=prompt)
        
        # Extract prompt content for observability
        prompt_data = self._extract_prompts(prompt)
        
        # Store observability data (for integration with observability system)
        response._observability_data = {
            "model": self.model_name,
            "input_tokens": token_usage.get("input_tokens", 0),
            "output_tokens": token_usage.get("output_tokens", 0),
            "total_tokens": token_usage.get("total_tokens", 0),
            "latency_seconds": round(latency, 3),
            "timestamp": started_at,
            "prompt_length": len(str(prompt)) if prompt else 0,
            "response_length": len(response.content) if hasattr(response, 'content') else 0,
            "system_prompt": prompt_data.get("system_prompt"),
            "user_prompt": prompt_data.get("user_prompt"),
        }
        
        return response
    
    @abstractmethod
    def _extract_token_usage(self, response: Any, prompt: Any = None) -> Dict[str, int]:
        """Extract token usage from response (vendor-specific).
        
        This method must be implemented by subclasses to extract token usage
        information from vendor-specific response objects.
        
        Args
        ----
            response: The LLM response object (vendor-specific format)
            prompt: Optional prompt object that was sent to the LLM. Can be used
                to count input tokens when response metadata is unavailable or
                unreliable. Defaults to None.
            
        Returns
        -------
            Dictionary with keys: "input_tokens", "output_tokens", "total_tokens"
        """
        ...
    
    @abstractmethod
    def _do_invoke(self, prompt: Any) -> Any:
        """Perform the actual LLM invocation (vendor-specific).
        
        This method must be implemented by subclasses to perform the actual
        LLM API call using the vendor-specific SDK.
        
        Args
        ----
            prompt: The prompt/message to send to the LLM
            
        Returns
        -------
            Response object from the LLM (vendor-specific format)
        """
        ...
