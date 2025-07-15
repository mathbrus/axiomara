import importlib.util
import inspect
import logging
import os
import sys
from typing import Dict, Any

import yaml
from minio import Minio
from minio.error import S3Error

from deepalpharesearch.logging_setup import setup_logging
from deepalpharesearch.strategy.strategy import Strategy

logger = logging.getLogger(__name__)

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


def _find_strategy_class_in_module(module) -> type:
    """Find the strategy class in a module that inherits from Strategy.

    Args:
    ----
        module: The imported module

    Returns:
    -------
        The strategy class if found

    Raises:
    ------
        ValueError: If no strategy class is found

    """
    for _, obj in inspect.getmembers(module):
        if inspect.isclass(obj) and issubclass(obj, Strategy) and obj != Strategy:
            return obj

    raise ValueError("No strategy class found in module")


def _get_metadata_from_strategy_class(strategy_class: type) -> Dict[str, Any]:
    """Extract metadata from a strategy class.

    Args:
    ----
        strategy_class: The strategy class to extract metadata from

    Returns:
    -------
        Dictionary containing strategy metadata

    """
    # Use class name as strategy name
    strategy_name = strategy_class.__name__

    # Get parameters model
    parameters_model = strategy_class.parameters_model

    # Extract parameter information
    parameters = []
    for field_name, field_info in parameters_model.model_fields.items():
        # Convert default_value to a serializable format
        default_value = field_info.default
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

    return {"strategy_name": strategy_name, "parameters": parameters}


def generate_strategy_metadata(strategy_folder: str) -> Dict[str, Any]:
    """Generate metadata for a strategy by importing and analyzing it.

    Args:
    ----
        strategy_folder: Path to the strategy folder

    Returns:
    -------
        Strategy metadata dictionary

    Raises:
    ------
        ValueError: If strategy cannot be loaded

    """
    implementation_path = os.path.join(strategy_folder, "implementation.py")

    if not os.path.exists(implementation_path):
        raise ValueError(f"No implementation.py found in {strategy_folder}")

    # Get the strategy folder name and parent directory
    strategy_folder_abs = os.path.abspath(strategy_folder)
    strategy_name = os.path.basename(strategy_folder_abs)
    parent_dir = os.path.dirname(strategy_folder_abs)

    # Temporarily add parent directory to sys.path
    original_path = sys.path.copy()
    sys.path.insert(0, parent_dir)

    try:
        # Load the module as a package to handle relative imports
        spec = importlib.util.spec_from_file_location(
            f"{strategy_name}.implementation", implementation_path
        )
        module = importlib.util.module_from_spec(spec)

        # Set the module's __package__ attribute to enable relative imports
        module.__package__ = strategy_name

        spec.loader.exec_module(module)

        # Find the strategy class
        strategy_class = _find_strategy_class_in_module(module)

        # Extract metadata
        metadata = _get_metadata_from_strategy_class(strategy_class)
        return metadata

    except Exception as e:
        raise ValueError(f"Failed to load strategy from {strategy_folder}: {str(e)}")
    finally:
        # Restore original sys.path
        sys.path = original_path


def upload_directory_to_minio(client, bucket_name, directory, prefix=""):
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
            logger.debug(f"Uploaded {file_path} to {bucket_name}/{object_name}")


def main():
    """Upload baked-in strategy implementations to MinIO bucket with metadata.

    Reads configuration from environment variables and uploads all files
    from the strategies directory to the specified MinIO bucket.
    Also generates and uploads metadata YAML files for each strategy.

    Raises
    ------
        S3Error: If there's an error during MinIO operations.

    """
    setup_logging("INFO", "WARNING")
    logger.info("Starting baked-in strategies upload with metadata generation...")

    # Ensure the bucket exists
    try:
        if not client.bucket_exists(BUCKET_NAME):
            logger.info(f"Creating bucket '{BUCKET_NAME}'...")
            client.make_bucket(BUCKET_NAME)
            logger.info(f"Bucket '{BUCKET_NAME}' created successfully")
        else:
            logger.info(f"Bucket '{BUCKET_NAME}' already exists")
    except S3Error as e:
        logger.error(f"Error checking/creating bucket '{BUCKET_NAME}': {e}")
        raise

    # First, generate metadata for each strategy
    for strategy_name in os.listdir(STRATEGIES_DIR):
        strategy_path = os.path.join(STRATEGIES_DIR, strategy_name)

        # Skip __pycache__ and other non-strategy directories
        if (
            os.path.isdir(strategy_path)
            and not strategy_name.startswith("__")
            and not strategy_name.startswith(".")
        ):

            try:
                # Generate metadata
                metadata = generate_strategy_metadata(strategy_path)

                # Create metadata YAML file
                metadata_file_path = os.path.join(strategy_path, "metadata.yaml")
                with open(metadata_file_path, "w") as f:
                    yaml.dump(
                        metadata,
                        f,
                        default_flow_style=False,
                        sort_keys=False,
                        Dumper=yaml.SafeDumper,
                    )

            except Exception as e:
                logger.warning(f"Failed to generate metadata for {strategy_name}: {e}")
                continue

    # Then upload all files (including the new metadata files)
    logger.info("Uploading all strategy files to MinIO...")
    upload_directory_to_minio(client, BUCKET_NAME, STRATEGIES_DIR)


if __name__ == "__main__":
    try:
        main()
    except S3Error as err:
        logger.error(f"MinIO S3 error: {err}")
        exit(1)
