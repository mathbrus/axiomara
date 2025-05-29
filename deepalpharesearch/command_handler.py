import logging
from typing import Dict, Callable, Any
from functools import wraps

logger = logging.getLogger(__name__)


class CommandHandler:
    """A class to handle and register command handlers."""

    def __init__(self):
        """Initialize the command handler with an empty command dictionary."""
        self._commands: Dict[str, Callable] = {}

    def register(self, command_name: str) -> Callable:
        """Register a command handler.

        Args:
        ----
            command_name: The name of the command to register.

        Returns:
        -------
            A decorator function that registers the command handler.

        """

        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                return func(*args, **kwargs)

            self._commands[command_name] = wrapper
            return wrapper

        return decorator

    def handle(self, command_name: str, payload: Any) -> None:
        """Handle a command with its payload.

        Args:
        ----
            command_name: The name of command to handle.
            payload: The payload data for the command.

        """
        if command_name not in self._commands:
            logger.error(f"Unknown command name: {command_name}")
            return

        try:
            self._commands[command_name](payload)
        except Exception as e:
            logger.exception(f"Error handling command {command_name}: {e}")
