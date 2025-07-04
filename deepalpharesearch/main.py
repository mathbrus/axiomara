"""Main entry point for the DeepAlphaResearch trading engine.

It handles the initialization of the application, sets up logging, and manages the main
event loop for processing trading commands.
"""

import json
import logging
import signal
import time

from deepalpharesearch.commands_entrypoint import command_handler
from deepalpharesearch.config_parser import Config
from deepalpharesearch.logging_setup import setup_logging
from deepalpharesearch.pubsub import subscribe_to_commands

logger = logging.getLogger(__name__)
config = Config()

# Global flag for graceful shutdown
should_exit = False


def signal_handler(signum, frame):  # noqa
    """Handle shutdown signals gracefully."""
    global should_exit
    logger.info("Received shutdown signal. Initiating graceful shutdown...")
    should_exit = True


def process_command(command_type: str, payload: dict) -> None:
    """Process a single command with its payload.

    Args:
    ----
        command_type: The type of command to process
        payload: The command payload

    """
    if command_type:
        command_handler.handle(command_type, payload)
    else:
        logger.error("Received message without command type")


def process_message(message: dict) -> None:
    """Process a single message from the pubsub channel.

    Args:
    ----
        message: The message to process

    """
    if message["type"] != "message":
        return

    try:
        data = json.loads(message["data"])
        command_type = data.get("type")
        payload = data.get("payload", {})

        # Parse payload if it's a string
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse payload: {e}")
                payload = {}

        process_command(command_type, payload)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse message: {e}")
    except Exception as e:
        logger.error(f"Error processing message: {e}")


def main() -> None:
    """Initialize and run the main application.

    This function sets up the application environment, configures logging,
    and starts the main event loop that listens for trading commands.

    The function:
    1. Sets up logging using configuration values
    2. Subscribes to the command channel
    3. Processes incoming messages in an infinite loop
    4. Handles command parsing and execution
    5. Manages error handling and logging

    Raises
    ------
        Exception: Any unhandled exceptions during message processing will be logged
            and the function will be restarted after a delay.

    """
    # Setup logging using config values
    setup_logging(
        config.get_logging_config()["main_logging_level"],
        config.get_logging_config()["third_party_logging_level"],
    )

    pubsub = subscribe_to_commands()
    logger.info("Trading engine is listening on Redis...")

    while not should_exit:
        try:
            # Use a timeout to allow checking the should_exit flag
            message = pubsub.get_message(timeout=1)
            if message is not None:
                logger.info(f"Received message: {message}")
                process_message(message)
        except Exception as e:
            logger.error(f"Error in message processing loop: {e}")
            if should_exit:
                break


if __name__ == "__main__":
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        main()
    except Exception:
        logger.error("Error in worker:", exc_info=True)
        if not should_exit:
            time.sleep(5)
