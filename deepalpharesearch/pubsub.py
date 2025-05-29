import redis
import json
import os
import logging

logger = logging.getLogger(__name__)

redis_host = os.getenv('REDIS_HOST')
redis_port = int(os.getenv('REDIS_PORT'))

r = redis.Redis(
    host=redis_host,
    port=redis_port,
    decode_responses=True
)

def subscribe_to_commands():
    pubsub = r.pubsub()
    pubsub.subscribe("engine_commands_channel")
    return pubsub 