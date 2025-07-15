#!/bin/bash
set -e

python /app/deepalpharesearch/upload_strategies_to_minio.py

exec python deepalpharesearch/main.py
