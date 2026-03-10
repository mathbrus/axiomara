#!/bin/bash
set -e

python /app/engine/startup.py

exec python engine/main.py
