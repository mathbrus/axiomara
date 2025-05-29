"""Main entry point for the DeepAlphaResearch trading engine.
"""

import json
import time
import logging
from commands_entrypoint import command_handler
from config_parser import Config
from logging_setup import setup_logging
from pubsub import subscribe_to_commands

logger = logging.getLogger(__name__)
config = Config()


def main() -> None:
    """Initialize and run the main application.

    This function sets up the application environment,
    listens to incoming commands from the pubsub,
    and starts the main application loop.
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
