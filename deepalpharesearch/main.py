import json
import time
import logging
from deepalpharesearch.commands_entrypoint import command_handler
from deepalpharesearch.pubsub import subscribe_to_commands

logger = logging.getLogger(__name__)

def main():
    pubsub = subscribe_to_commands()
    logger.info(f"Trading engine is listening on Redis {redis_host}:{redis_port}...")


    for message in pubsub.listen():
        if message["type"] == "message":
            try:
                data = json.loads(message["data"])
                command_type = data.get("type")
                payload = data.get("payload", {})
                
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
        except Exception as e:
            logger.error("Error in worker:", exc_info=True)
            time.sleep(5)
