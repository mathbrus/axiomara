"""Enums for agent state and workflow management."""

from enum import Enum


class AgentStatus(str, Enum):
    """Status of agent processing.

    Attributes
    ----------
        PENDING: Processing has not completed yet
        COMPLETED: Processing completed successfully
        FAILED: Processing failed with errors
    """

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentScenario(str, Enum):
    """Scenario type for agent workflow.

    Attributes
    ----------
        NEW_STRATEGY: Creating a new strategy from scratch
        EXISTING_STRATEGY: Modifying an existing strategy
    """

    NEW_STRATEGY = "new_strategy"
    EXISTING_STRATEGY = "existing_strategy"


class CodeValidationDecision(str, Enum):
    """Decision result from code validation retry logic.

    Attributes
    ----------
        RETRY: Code validation failed, should retry
        SUCCESS: Code validation passed
        MAX_ATTEMPTS: Maximum code validation attempts reached
    """

    RETRY = "retry"
    SUCCESS = "success"
    MAX_ATTEMPTS = "max_attempts"


class EventType(str, Enum):
    """Event types for structured logging.

    Attributes
    ----------
        NODE_EXECUTION: Node execution events
        LLM_CALL: LLM call events
        CODE_VALIDATION_ERROR: Code validation error events
    """

    NODE_EXECUTION = "node_execution"
    LLM_CALL = "llm_call"
    CODE_VALIDATION_ERROR = "code_validation_error"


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

