#!/bin/bash
set -e

python /app/deepalpharesearch/startup.py

exec python deepalpharesearch/main.py
