import os
import logging
from pathlib import Path
from typing import List, Optional

from minio import Minio

logger = logging.getLogger(__name__)


def download_file(
    minio_client: Minio, bucket_name: str, object_path: str, local_path: str
) -> None:
    """Download a single file from MinIO to local filesystem.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        object_path: Path to the object in MinIO
        local_path: Local file path to save the downloaded file

    Raises:
    ------
        S3Error: If download operation fails
        FileNotFoundError: If the object doesn't exist

    """
    # Ensure the local directory exists
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    # Download the file
    minio_client.fget_object(bucket_name, object_path, local_path)
    logger.debug(f"Downloaded {object_path} from bucket {bucket_name} to {local_path}")


def download_directory(
    minio_client: Minio, bucket_name: str, prefix: str, temp_dir: str
) -> List[str]:
    """Download all files with a given prefix from MinIO to a temporary directory.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        prefix: Prefix to filter objects
        temp_dir: Local directory to save downloaded files

    Returns:
    -------
        List[str]: List of local file paths that were downloaded

    Raises:
    ------
        S3Error: If download operation fails

    """
    downloaded_files = []

    # List objects with the given prefix
    objects = minio_client.list_objects(bucket_name, prefix=prefix, recursive=True)

    for obj in objects:
        # Create local file path
        local_file_path = os.path.join(temp_dir, obj.object_name)

        # Ensure the local directory exists
        os.makedirs(os.path.dirname(local_file_path), exist_ok=True)

        # Download the file
        minio_client.fget_object(bucket_name, obj.object_name, local_file_path)
        downloaded_files.append(local_file_path)

        logger.debug(f"Downloaded {obj.object_name} to {local_file_path}")

    logger.debug(f"Downloaded {len(downloaded_files)} files from {bucket_name}")
    return downloaded_files


def upload_file(
    minio_client: Minio, bucket_name: str, object_path: str, local_path: str
) -> None:
    """Upload a single file from local filesystem to MinIO.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        object_path: Path to the object in MinIO
        local_path: Local file path to upload

    Raises:
    ------
        S3Error: If upload operation fails
        FileNotFoundError: If the local file doesn't exist

    """
    # Check if local file exists
    if not os.path.exists(local_path):
        raise FileNotFoundError(f"Local file not found: {local_path}")

    # Upload the file
    minio_client.fput_object(bucket_name, object_path, local_path)
    logger.debug(f"Uploaded {local_path} to {object_path} in bucket {bucket_name}")


def upload_directory(
    minio_client: Minio, bucket_name: str, directory: str, prefix: str
) -> List[str]:
    """Upload all files from a local directory to MinIO with a given prefix.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        directory: Local directory path to upload
        prefix: Prefix to prepend to object names in MinIO

    Returns:
    -------
        List[str]: List of object paths that were uploaded

    Raises:
    ------
        S3Error: If upload operation fails
        FileNotFoundError: If the local directory doesn't exist

    """
    if not os.path.exists(directory):
        raise FileNotFoundError(f"Local directory not found: {directory}")

    uploaded_objects = []
    directory_path = Path(directory)

    # Walk through all files in the directory
    for file_path in directory_path.rglob("*"):
        if file_path.is_file():
            # Calculate relative path from the directory
            relative_path = file_path.relative_to(directory_path)

            # Create object path with prefix
            object_path = f"{prefix}/{relative_path}" if prefix else str(relative_path)

            # Upload the file
            minio_client.fput_object(bucket_name, object_path, str(file_path))
            uploaded_objects.append(object_path)

            logger.debug(
                f"Uploaded {file_path} to {object_path} in bucket {bucket_name}"
            )

    logger.debug(f"Uploaded {len(uploaded_objects)} files to bucket {bucket_name}")
    return uploaded_objects


def list_objects(
    minio_client: Minio, bucket_name: str, prefix: Optional[str] = None
) -> List[str]:
    """List objects in a MinIO bucket with an optional prefix filter.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        prefix: Optional prefix to filter objects

    Returns:
    -------
        List[str]: List of object names in the bucket

    Raises:
    ------
        S3Error: If listing operation fails

    """
    objects = minio_client.list_objects(bucket_name, prefix=prefix, recursive=True)
    object_names = [obj.object_name for obj in objects]

    logger.debug(
        f"Listed {len(object_names)} objects in bucket {bucket_name}"
        + (f" with prefix {prefix}" if prefix else "")
    )
    return object_names


def ensure_bucket_exists(minio_client: Minio, bucket_name: str) -> bool:
    """Ensure a MinIO bucket exists, creating it if necessary.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the bucket to ensure exists

    Returns:
    -------
        bool: True if bucket was created, False if it already existed

    Raises:
    ------
        S3Error: If bucket creation fails

    """
    if not minio_client.bucket_exists(bucket_name):
        minio_client.make_bucket(bucket_name)
        return False
    else:
        return True
