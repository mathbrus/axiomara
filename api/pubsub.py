import redis
import json
import os

redis_host = os.getenv('REDIS_HOST')
redis_port = int(os.getenv('REDIS_PORT'))

r = redis.Redis(
    host=redis_host,
    port=redis_port,
    decode_responses=True
)

def publish_command(command_type: str, payload: dict):
    message = json.dumps({"type": command_type, "payload": payload})
    r.publish("engine_commands_channel", message)
