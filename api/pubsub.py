import redis
import json

r = redis.Redis(host='redis', port=6379, decode_responses=True)

def publish_command(command_type: str, payload: dict):
    message = json.dumps({"type": command_type, "payload": payload})
    r.publish("engine_channel", message)
