#!/bin/bash
set -e

# Start MinIO in the background
echo "Starting MinIO server..."
minio server /data --console-address ":9001" &
MINIO_PID=$!

# Wait for MinIO to be ready
echo "Waiting for MinIO to be ready..."
until curl -f http://localhost:9000/minio/health/live; do
    echo "MinIO is not ready yet, waiting..."
    sleep 2
done

echo "MinIO is ready!"

# Wait a bit more to ensure MinIO is fully initialized
sleep 2

# Create the strategies bucket
echo "Creating strategies bucket..."
mc alias set myminio http://localhost:9000 $MINIO_ROOT_USER $MINIO_ROOT_PASSWORD
mc mb myminio/strategies --ignore-existing

echo "MinIO initialization complete!"

# Wait for the MinIO process
wait $MINIO_PID
