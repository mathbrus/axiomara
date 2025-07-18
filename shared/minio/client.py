import os
import logging

from minio import Minio

logger = logging.getLogger(__name__)


def get_minio_client() -> Minio:
    """Create and return a MinIO client instance.

    Reads MinIO configuration from environment variables:
    - MINIO_HOST: MinIO server host
    - MINIO_PORT: MinIO server port
    - MINIO_ROOT_USER: MinIO access key
    - MINIO_ROOT_PASSWORD: MinIO secret key

    Returns
    -------
        MinIO client instance configured with the environment settings

    Raises
    ------
        KeyError: If required environment variables are missing

    """
    minio_host = os.environ["MINIO_HOST"]
    minio_port = os.environ["MINIO_PORT"]
    minio_access_key = os.environ["MINIO_ROOT_USER"]
    minio_secret_key = os.environ["MINIO_ROOT_PASSWORD"]

    return Minio(
        f"{minio_host}:{minio_port}",
        access_key=minio_access_key,
        secret_key=minio_secret_key,
        secure=False,
    )
