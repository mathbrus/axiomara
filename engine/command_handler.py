import logging
from functools import wraps
from typing import Any, Callable, Dict

logger = logging.getLogger(__name__)


class CommandHandler:
    """Handles and registers command handlers using a decorator pattern.

    This class provides a mechanism to register and execute command handlers
    using a decorator pattern. It maintains a registry of command names to
    their corresponding handler functions, enabling dynamic command dispatch
    and execution throughout the application.

    Attributes
    ----------
        _commands: Dictionary mapping command names to their handler functions.

    """

    def __init__(self):
        """Initialize the command handler with an empty command dictionary."""
        self._commands: Dict[str, Callable] = {}

    def register(self, command_name: str) -> Callable:
        """Register a command handler.

        This method is used as a decorator to register command handler functions.
        The decorated function will be called when the specified command is handled.

        Args:
        ----
            command_name: The name of the command to register.

        Returns:
        -------
            A decorator function that registers the command handler.

        Example:
        -------
            ```python
            @command_handler.register("my_command")
            def handle_my_command(payload):
                # Handle the command
                pass
            ```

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

        Executes the registered handler function for the specified command
        with the provided payload. If the command is not registered, logs
        an error message.

        Args:
        ----
            command_name: The name of command to handle.
            payload: The payload data for the command.

        Note:
        ----
            If an exception occurs during command handling, it will be logged
            but not re-raised.

        """
        if command_name not in self._commands:
            logger.error(f"Unknown command name: {command_name}")
            return

        try:
            self._commands[command_name](payload)
        except Exception as e:
            logger.exception(f"Error handling command {command_name}: {e}")
