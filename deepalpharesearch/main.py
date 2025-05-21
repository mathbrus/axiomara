import redis
import json
import time
import logging
from deepalpharesearch.commands_entrypoint import command_handler

logger = logging.getLogger(__name__)

def main():
    r = redis.Redis(host='redis', port=6379, decode_responses=True)
    pubsub = r.pubsub()
    pubsub.subscribe("commands_channel")

    logger.info("Trading engine is listening...")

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
