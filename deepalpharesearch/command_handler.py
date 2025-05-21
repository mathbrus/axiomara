import logging
from typing import Dict, Callable, Any
from functools import wraps

logger = logging.getLogger(__name__)

class CommandHandler:
    def __init__(self):
        self._commands: Dict[str, Callable] = {}
        
    def register(self, command_type: str) -> Callable:
        """Decorator to register a command handler"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                return func(*args, **kwargs)
            self._commands[command_type] = wrapper
            return wrapper
        return decorator
        
    def handle(self, command_type: str, payload: Any) -> None:
        """Handle a command with its payload"""
        if command_type not in self._commands:
            logger.error(f"Unknown command type: {command_type}")
            return
            
        try:
            self._commands[command_type](payload)
        except Exception as e:
            logger.exception(f"Error handling command {command_type}: {e}")