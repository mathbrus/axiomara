#!/bin/bash
set -e

echo "Uploading strategies to MinIO..."

python /app/deepalpharesearch/upload_strategies_to_minio.py

echo "Starting trading engine..."
exec python deepalpharesearch/main.py
