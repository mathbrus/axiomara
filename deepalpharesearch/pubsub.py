import redis
import os
import logging

logger = logging.getLogger(__name__)

redis_host = os.getenv("REDIS_HOST")
redis_port = int(os.getenv("REDIS_PORT"))

r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)


def subscribe_to_commands():
    """Subscribe to the engine commands channel.

    Returns
    -------
        redis.client.PubSub: A Redis PubSub object subscribed to
        the engine commands channel.

    """
    pubsub = r.pubsub()
    pubsub.subscribe("engine_commands_channel")
    return pubsub
