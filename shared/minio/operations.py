import os
import logging

from minio import Minio

from shared.minio.config import (
    MINIO_HOST,
    MINIO_PORT,
    MINIO_ACCESS_KEY,
    MINIO_SECRET_KEY,
    MINIO_BUCKET_NAME,
)

minio_client = Minio(
    f"{MINIO_HOST}:{MINIO_PORT}",
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False,
)

logger = logging.getLogger(__name__)


def download_file(remote_path: str, local_path: str) -> None:
    """Download a single file from MinIO to local filesystem.

    Args:
    ----
        remote_path: Path to the object in MinIO
        local_path: Local file path to save the downloaded file

    Raises:
    ------
        S3Error: If download operation fails
        FileNotFoundError: If the object doesn't exist

    """
    # Ensure the local directory exists
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    # Download the file
    minio_client.fget_object(MINIO_BUCKET_NAME, remote_path, local_path)


def upload_file(local_path: str, destination_path: str) -> None:
    """Upload a single file from local filesystem to MinIO.

    Args:
    ----
        local_path: Path to the local file
        destination_path: Path to the object in MinIO

    Raises:
    ------
        S3Error: If upload operation fails
        FileNotFoundError: If the local file doesn't exist

    """
    # Check if local file exists
    if not os.path.exists(local_path):
        raise FileNotFoundError(f"Local file not found: {local_path}")

    # Upload the file
    minio_client.fput_object(MINIO_BUCKET_NAME, destination_path, local_path)


def ensure_bucket_exists() -> bool:
    """Ensure a MinIO bucket exists, creating it if necessary.

    Returns
    -------
        bool: True if minio bucket was created, False if it already existed

    Raises
    ------
        S3Error: If bucket creation fails

    """
    if not minio_client.bucket_exists(MINIO_BUCKET_NAME):
        minio_client.make_bucket(MINIO_BUCKET_NAME)
        return False
    else:
        return True
