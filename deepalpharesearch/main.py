import redis
import json
import time
import logging
from deepalpharesearch.commands_entrypoint import command_handler

logger = logging.getLogger(__name__)

def main():
    r = redis.Redis(host='redis', port=6379, decode_responses=True)
    pubsub = r.pubsub()
    pubsub.subscribe("engine_channel")

    logger.info("Trading engine is listening...")

    for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            command_type = data["type"]
            payload = data["payload"]
            
            command_handler.handle(command_type, payload)

if __name__ == "__main__":
    while True:
        try:
            main()
        except Exception as e:
            logger.error("Error in worker:", exc_info=True)
            time.sleep(5)
