import logging
import os

import redis

logger = logging.getLogger(__name__)

redis_host = os.getenv("REDIS_HOST")
redis_port = int(os.getenv("REDIS_PORT"))

r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)


def subscribe_to_commands():
    """
    Subscribe to the engine commands channel.

    Creates a Redis PubSub connection and subscribes to the engine commands channel.
    This channel is used for receiving commands that control the trading engine.

    Returns:
    -------
        A Redis PubSub object subscribed to the engine commands channel.
        This object can be used to listen for incoming messages.

    Note:
    ----
        The Redis connection is configured using environment variables:
        - REDIS_HOST: The host address of the Redis server
        - REDIS_PORT: The port number of the Redis server
    """
    pubsub = r.pubsub()
    pubsub.subscribe("engine_commands_channel")
    return pubsub
