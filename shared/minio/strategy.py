import importlib.util
import inspect
import json
import logging
import os
import sys
import tempfile
from typing import Dict, Any, List, Type

from minio import Minio

from .operations import (
    download_directory,
    list_objects,
    download_file,
    upload_directory,
    upload_file,
)

logger = logging.getLogger(__name__)


def _load_strategy_module_from_path(strategy_path: str, strategy_name: str):
    """Load a strategy module from a local path, handling relative imports properly.

    This is a reusable function that properly sets up the Python import system
    to handle relative imports in strategy modules.

    Args:
    ----
        strategy_path: Path to the strategy directory
        strategy_name: Name of the strategy (used for logging)

    Returns:
    -------
        The loaded module

    Raises:
    ------
        FileNotFoundError: If implementation.py doesn't exist
        ImportError: If module cannot be loaded

    """
    # Find implementation.py file
    implementation_path = os.path.join(strategy_path, "implementation.py")
    if not os.path.exists(implementation_path):
        raise FileNotFoundError(
            f"No implementation.py found for strategy '{strategy_name}'"
        )

    # Get the strategy folder name and parent directory
    strategy_path_abs = os.path.abspath(strategy_path)
    strategy_name_from_path = os.path.basename(strategy_path_abs)
    parent_dir = os.path.dirname(strategy_path_abs)

    # Temporarily add parent directory to sys.path to enable relative imports
    original_path = sys.path.copy()
    sys.path.insert(0, parent_dir)

    try:
        # Load the module as a package to handle relative imports
        logger.debug(f"Loading module from {implementation_path}")
        spec = importlib.util.spec_from_file_location(
            f"{strategy_name_from_path}.implementation", implementation_path
        )
        module = importlib.util.module_from_spec(spec)

        # Set the module's __package__ attribute to enable relative imports
        module.__package__ = strategy_name_from_path

        spec.loader.exec_module(module)
        return module

    finally:
        # Restore original sys.path
        sys.path = original_path


def load_strategy_from_minio(
    minio_client: Minio, bucket_name: str, strategy_name: str
) -> Type:
    """Load a strategy class from MinIO.

    Downloads the strategy files to a temporary directory, imports the strategy class,
    and returns the class. Handles temporary file cleanup properly.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        strategy_name: Name of the strategy to load

    Returns:
    -------
        Type: The loaded strategy class

    Raises:
    ------
        S3Error: If MinIO operations fail
        ImportError: If strategy class cannot be imported
        FileNotFoundError: If strategy files don't exist

    """
    temp_dir = tempfile.mkdtemp()
    logger.debug(f"Created temporary directory {temp_dir} for strategy {strategy_name}")

    try:
        # Download strategy files
        downloaded_files = download_directory(
            minio_client, bucket_name, strategy_name, temp_dir
        )

        if not downloaded_files:
            raise FileNotFoundError(
                f"No files found for strategy {strategy_name} in bucket {bucket_name}"
            )

        # Find the implementation file
        implementation_file = None
        for file_path in downloaded_files:
            if file_path.endswith("implementation.py"):
                implementation_file = file_path
                break

        if not implementation_file:
            raise FileNotFoundError(
                f"No implementation.py file found for strategy {strategy_name}"
            )

        # Load the strategy module using the reusable function
        # The files are downloaded to temp_dir/strategy_name/
        strategy_dir = os.path.join(temp_dir, strategy_name)
        module = _load_strategy_module_from_path(strategy_dir, strategy_name)

        # Find the strategy class that inherits from Strategy
        from deepalpharesearch.strategy.strategy import Strategy  # noqa

        strategy_class = None
        for _, obj in inspect.getmembers(module):
            if inspect.isclass(obj) and issubclass(obj, Strategy) and obj != Strategy:
                strategy_class = obj
                break

        if not strategy_class:
            raise ImportError(f"No strategy class found in strategy {strategy_name}")

        logger.info(f"Successfully loaded strategy {strategy_name}")
        return strategy_class

    finally:
        # Clean up temporary directory
        if temp_dir and os.path.exists(temp_dir):
            import shutil

            shutil.rmtree(temp_dir)
            logger.debug(f"Cleaned up temporary directory {temp_dir}")


def list_available_strategies(minio_client: Minio, bucket_name: str) -> List[str]:
    """List all available strategies in MinIO.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket

    Returns:
    -------
        List[str]: List of strategy names

    Raises:
    ------
        S3Error: If listing operation fails

    """
    # List all objects in the bucket
    objects = list_objects(minio_client, bucket_name)

    # Extract unique strategy names (assuming they are prefixes)
    strategy_names = set()
    for obj_name in objects:
        # Split by '/' and take the first part as strategy name
        parts = obj_name.split("/")
        if parts and parts[0]:
            strategy_names.add(parts[0])

    strategy_list = sorted(list(strategy_names))
    logger.debug(f"Found {len(strategy_list)} strategies in bucket {bucket_name}")
    return strategy_list


def get_strategy_metadata(
    minio_client: Minio, bucket_name: str, strategy_name: str
) -> Dict[str, Any]:
    """Get metadata for a specific strategy from MinIO.

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        strategy_name: Name of the strategy

    Returns:
    -------
        Dict[str, Any]: Strategy metadata

    Raises:
    ------
        S3Error: If MinIO operations fail
        FileNotFoundError: If metadata file doesn't exist
        json.JSONDecodeError: If metadata file is invalid JSON

    """
    temp_dir = tempfile.mkdtemp()

    try:
        # Download metadata file
        metadata_object_path = f"{strategy_name}/metadata.json"
        local_metadata_path = os.path.join(temp_dir, "metadata.json")

        download_file(
            minio_client, bucket_name, metadata_object_path, local_metadata_path
        )

        # Read and parse metadata
        with open(local_metadata_path, "r") as f:
            metadata = json.load(f)

        logger.debug(f"Retrieved metadata for strategy {strategy_name}")
        return metadata

    finally:
        # Clean up temporary directory
        if temp_dir and os.path.exists(temp_dir):
            import shutil

            shutil.rmtree(temp_dir)


def generate_metadata_and_upload(
    minio_client: Minio, bucket_name: str, strategy_path: str, strategy_name: str
) -> bool:
    """Generate metadata for a strategy and upload all files to MinIO.

    This function handles the complete upload of a single strategy:
    - Generates metadata for the strategy
    - Uploads the metadata to MinIO
    - Uploads all files from the strategy directory to MinIO

    Args:
    ----
        minio_client: MinIO client instance
        bucket_name: Name of the MinIO bucket
        strategy_path: Local path to the strategy directory
        strategy_name: Name for the strategy in MinIO

    Returns:
    -------
        bool: True if upload was successful, False otherwise

    Raises:
    ------
        S3Error: If upload operation fails
        FileNotFoundError: If strategy files don't exist
        ImportError: If strategy class cannot be loaded

    """
    temp_dir = tempfile.mkdtemp()

    try:
        # Load the strategy module using the reusable function
        module = _load_strategy_module_from_path(strategy_path, strategy_name)

        # Find the strategy class that inherits from Strategy
        # We import here to avoid issues in the backend
        from deepalpharesearch.strategy.strategy import Strategy  # noqa

        strategy_class = None
        for _, obj in inspect.getmembers(module):
            if inspect.isclass(obj) and issubclass(obj, Strategy) and obj != Strategy:
                strategy_class = obj
                break

        if not strategy_class:
            raise ImportError(f"No strategy class found in {strategy_path}")

        # Extract metadata using the same format as the loader
        strategy_name_from_class = strategy_class.__name__
        parameters_model = strategy_class.parameters_model

        # Extract parameter information
        parameters = []
        for field_name, field_info in parameters_model.model_fields.items():
            # Convert default_value to a serializable format
            default_value = field_info.default

            # TODO: see if we can remove this
            if hasattr(default_value, "__name__"):  # Handle enums and other objects
                default_value = default_value.__name__
            elif hasattr(default_value, "value"):  # Handle enum values
                default_value = default_value.value
            elif default_value is not None and not isinstance(
                default_value, (str, int, float, bool, list, dict)
            ):
                # Convert other complex objects to string
                default_value = str(default_value)

            param = {
                "name": field_name,
                "param_type": str(field_info.annotation),
                "description": field_info.description or "",
                "default_value": default_value,
                "required": field_info.is_required(),
            }
            parameters.append(param)

        metadata = {"strategy_name": strategy_name_from_class, "parameters": parameters}

        # Save metadata to temporary file
        metadata_file_path = os.path.join(temp_dir, "metadata.json")
        with open(metadata_file_path, "w") as f:
            json.dump(metadata, f, indent=2, default=str)

        # Upload metadata file
        metadata_object_path = f"{strategy_name}/metadata.json"
        upload_file(minio_client, bucket_name, metadata_object_path, metadata_file_path)

        # Upload all strategy files
        upload_directory(minio_client, bucket_name, strategy_path, strategy_name)

        return True

    except Exception:
        return False

    finally:
        # Clean up temporary directory
        if temp_dir and os.path.exists(temp_dir):
            import shutil

            shutil.rmtree(temp_dir)
