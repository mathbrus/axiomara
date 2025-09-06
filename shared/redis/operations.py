"""Redis-based publish-subscribe module.

This module provides functionality for publishing and subscribing to commands
in a Redis channel.
"""

import json

import redis

from shared.redis.config import REDIS_HOST, REDIS_PORT

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


def publish_command(command_type: str, payload: dict):
    """Publish a command to the Redis channel for processing.

    Args:
    ----
        command_type: The type of command to be executed.
        payload: The command payload containing necessary parameters.

    """
    message = json.dumps({"type": command_type, "payload": payload})
    r.publish("engine_commands_channel", message)


def subscribe_to_commands():
    """Subscribe to the engine commands channel.

    Creates a Redis PubSub connection and subscribes to the engine commands channel.
    This channel is used for receiving commands that control the trading engine.

    Returns
    -------
        A Redis PubSub object subscribed to the engine commands channel.
        This object can be used to listen for incoming messages.

    """
    pubsub = r.pubsub()
    pubsub.subscribe("engine_commands_channel")
    return pubsub
