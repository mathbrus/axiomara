#!/bin/bash
set -e

python /app/agent/startup.py

exec uvicorn agent.main:app --host 0.0.0.0 --port 8001
