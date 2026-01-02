"""LLM observability instrumentation.

This module provides wrappers around LLM classes to track token usage,
latency, and other metrics.
"""

import time
from datetime import datetime, timezone
from langchain_openai import ChatOpenAI


class ObservableChatOpenAI(ChatOpenAI):
    """Wrapper around ChatOpenAI that tracks token usage and latency.

    This class instruments LLM calls to collect observability metrics
    and stores them in the response object. The data can then be extracted
    and logged or persisted separately.
    """

    def invoke(self, *args, **kwargs):
        """Invoke LLM and track observability metrics.

        Returns
        -------
            Response object with _observability_data attribute containing:
            - model: Model name
            - input_tokens: Number of input tokens
            - output_tokens: Number of output tokens
            - total_tokens: Total tokens used
            - latency_seconds: Request latency
            - timestamp: ISO timestamp of the call
            - prompt_length: Length of the prompt
            - response_length: Length of the response
        """
        started_at = datetime.now(timezone.utc).isoformat()
        start_time = time.time()

        # Call parent invoke
        response = super().invoke(*args, **kwargs)

        completed_at = datetime.now(timezone.utc).isoformat()
        latency = time.time() - start_time

        # Extract token usage from response metadata
        # LangChain OpenAI responses include usage_metadata
        usage_metadata = getattr(response, 'response_metadata', {}).get('token_usage', {})

        input_tokens = usage_metadata.get('prompt_tokens', 0)
        output_tokens = usage_metadata.get('completion_tokens', 0)
        total_tokens = usage_metadata.get('total_tokens', 0)

        # Store observability data in response for later extraction
        response._observability_data = {
            "model": self.model_name,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency_seconds": round(latency, 3),
            "timestamp": started_at,
            "prompt_length": len(str(args[0])) if args else 0,
            "response_length": len(response.content) if hasattr(response, 'content') else 0
        }

        return response

