import os
from minio import Minio
from minio.error import S3Error

# All configuration from environment variables
STRATEGIES_DIR = os.environ["BAKED_IN_STRATEGIES_DIR"]
BUCKET_NAME = os.environ["MINIO_STRATEGIES_BUCKET"]
MINIO_HOST = os.environ["MINIO_HOST"]
MINIO_PORT = os.environ["MINIO_PORT"]
MINIO_ACCESS_KEY = os.environ["MINIO_ROOT_USER"]
MINIO_SECRET_KEY = os.environ["MINIO_ROOT_PASSWORD"]

client = Minio(
    f"{MINIO_HOST}:{MINIO_PORT}",
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False,
)


def upload_directory(client, bucket_name, directory, prefix=""):
    """Upload all files from a directory to a MinIO bucket.

    Args:
    ----
        client: MinIO client instance.
        bucket_name: Name of the target bucket.
        directory: Local directory path to upload from.
        prefix: Optional prefix to prepend to object names.

    """
    for root, _, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(root, file)
            object_name = os.path.relpath(file_path, directory)
            if prefix:
                object_name = f"{prefix}/{object_name}"
            client.fput_object(bucket_name, object_name, file_path)
            print(f"Uploaded {file_path} to {bucket_name}/{object_name}")


def main():
    """Upload strategy implementations to MinIO bucket.

    Reads configuration from environment variables and uploads all files
    from the strategies directory to the specified MinIO bucket.

    Raises
    ------
        S3Error: If there's an error during MinIO operations.

    """
    upload_directory(client, BUCKET_NAME, STRATEGIES_DIR)


if __name__ == "__main__":
    try:
        main()
    except S3Error as err:
        print(f"MinIO S3 error: {err}")
        exit(1)
