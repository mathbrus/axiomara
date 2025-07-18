"""MinIO client and operations for file storage and strategy management.

This package provides utilities for interacting with MinIO object storage,
including file operations (upload/download), bucket management, and
strategy-specific operations for loading and managing trading strategies.
"""

from .client import get_minio_client
from .operations import (
    download_file,
    download_directory,
    upload_file,
    upload_directory,
    list_objects,
    ensure_bucket_exists,
)
from .strategy import (
    load_strategy_from_minio,
    list_available_strategies,
    get_strategy_metadata,
    generate_and_upload_strategy_metadata,
)

__all__ = [
    # Client
    "get_minio_client",
    # Core operations
    "download_file",
    "download_directory",
    "upload_file",
    "upload_directory",
    "list_objects",
    "ensure_bucket_exists",
    # Strategy operations
    "load_strategy_from_minio",
    "list_available_strategies",
    "get_strategy_metadata",
    "generate_and_upload_strategy_metadata",
]
