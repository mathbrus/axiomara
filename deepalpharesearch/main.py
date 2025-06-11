"""
Main entry point for the DeepAlphaResearch trading engine.

It handles the initialization of the application, sets up logging, and manages the main
event loop for processing trading commands.
"""

import json
import logging
import time

from deepalpharesearch.commands_entrypoint import command_handler
from deepalpharesearch.config_parser import Config
from deepalpharesearch.logging_setup import setup_logging
from deepalpharesearch.pubsub import subscribe_to_commands

logger = logging.getLogger(__name__)
config = Config()


def main() -> None:
    """
    Initialize and run the main application.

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

    for message in pubsub.listen():
        logger.info(f"Received message: {message}")
        if message["type"] == "message":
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

                if command_type:
                    command_handler.handle(command_type, payload)
                else:
                    logger.error("Received message without command type")
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse message: {e}")
            except Exception as e:
                logger.error(f"Error processing message: {e}")


if __name__ == "__main__":
    while True:
        try:
            main()
        except Exception:
            logger.error("Error in worker:", exc_info=True)
            time.sleep(5)
