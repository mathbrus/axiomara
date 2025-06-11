"""
Redis-based publish-subscribe module for command dispatching.

This module provides functionality for publishing commands to a Redis channel, enabling
asynchronous communication between different components of the system.
"""

import json
import os

import redis

redis_host = os.getenv("REDIS_HOST")
redis_port = int(os.getenv("REDIS_PORT"))

r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)


def publish_command(command_type: str, payload: dict):
    """
    Publish a command to the Redis channel for processing.

    Args:
    ----
        command_type: The type of command to be executed.
        payload: The command payload containing necessary parameters.
    """
    message = json.dumps({"type": command_type, "payload": payload})
    r.publish("engine_commands_channel", message)
