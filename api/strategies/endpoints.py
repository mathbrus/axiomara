"""Strategies API endpoints.

This module contains all endpoints related to strategy management.
"""

import logging
import os
import tempfile
import importlib.util
import inspect
from typing import List, Dict, Any

from fastapi import APIRouter, HTTPException
from minio import Minio
from minio.error import S3Error

from api.strategies.response_models import StrategyModel, StrategyParameter
from shared.strategy.strategy import Strategy

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["strategies"])

# MinIO configuration from environment variables
MINIO_HOST = os.environ["MINIO_HOST"]
MINIO_PORT = os.environ["MINIO_PORT"]
MINIO_ACCESS_KEY = os.environ["MINIO_ROOT_USER"]
MINIO_SECRET_KEY = os.environ["MINIO_ROOT_PASSWORD"]
MINIO_BUCKET = os.environ["MINIO_STRATEGIES_BUCKET"]


def get_minio_client() -> Minio:
    """Create and return a MinIO client instance."""
    return Minio(
        f"{MINIO_HOST}:{MINIO_PORT}",
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )


def download_strategies_from_minio(client: Minio, temp_dir: str) -> List[str]:
    """Download all strategy files from MinIO to a temporary directory.

    Args:
    ----
        client: MinIO client instance
        temp_dir: Temporary directory to download files to

    Returns:
    -------
        List of strategy folder names that were downloaded

    """
    try:
        # List all objects in the bucket
        objects = client.list_objects(MINIO_BUCKET, recursive=True)

        strategy_folders = set()

        for obj in objects:
            # Download each file
            local_path = os.path.join(temp_dir, obj.object_name)
            os.makedirs(os.path.dirname(local_path), exist_ok=True)

            client.fget_object(MINIO_BUCKET, obj.object_name, local_path)

            # Track strategy folder names (first part of object path)
            folder_name = obj.object_name.split("/")[0]
            strategy_folders.add(folder_name)

        return list(strategy_folders)

    except S3Error as e:
        logger.error(f"Error downloading strategies from MinIO: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to download strategies: {str(e)}"
        )


def find_strategy_class_in_module(module) -> type:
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
    for name, obj in inspect.getmembers(module):
        if inspect.isclass(obj) and issubclass(obj, Strategy) and obj != Strategy:
            return obj

    raise ValueError("No strategy class found in module")


def extract_strategy_metadata(strategy_class: type) -> Dict[str, Any]:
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
        param = StrategyParameter(
            name=field_name,
            param_type=str(field_info.annotation),
            description=field_info.description or "",
            default_value=field_info.default,
            required=field_info.is_required(),
        )
        parameters.append(param)

    return {"name": strategy_name, "parameters": parameters}


def load_strategy_from_folder(folder_path: str) -> Dict[str, Any]:
    """Load a strategy from a folder containing implementation.py.

    Args:
    ----
        folder_path: Path to the strategy folder

    Returns:
    -------
        Strategy metadata dictionary

    Raises:
    ------
        ValueError: If strategy cannot be loaded

    """
    implementation_path = os.path.join(folder_path, "implementation.py")

    if not os.path.exists(implementation_path):
        raise ValueError(f"No implementation.py found in {folder_path}")

    try:
        # Load the module
        spec = importlib.util.spec_from_file_location(
            "strategy_implementation", implementation_path
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # Find the strategy class
        strategy_class = find_strategy_class_in_module(module)

        # Extract metadata
        return extract_strategy_metadata(strategy_class)

    except Exception as e:
        logger.error(f"Error loading strategy from {folder_path}: {e}")
        raise ValueError(f"Failed to load strategy from {folder_path}: {str(e)}")


@router.get("/available/strategies/", response_model=List[StrategyModel])
def get_available_strategies():
    """Get all available strategies.

    Downloads strategy implementations from MinIO, dynamically loads them,
    and extracts their metadata including names and parameters.

    Returns
    -------
        List[StrategyModel]: A list of all available strategies with their parameters.

    Raises
    ------
        HTTPException: If there's an error downloading or loading strategies.

    """
    strategies = []

    # Create temporary directory for downloaded files
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Get MinIO client
            client = get_minio_client()

            # Download strategies from MinIO
            strategy_folders = download_strategies_from_minio(client, temp_dir)

            # Load each strategy
            for folder_name in strategy_folders:
                folder_path = os.path.join(temp_dir, folder_name)

                try:
                    strategy_metadata = load_strategy_from_folder(folder_path)

                    strategy_model = StrategyModel(
                        name=strategy_metadata["name"],
                        parameters=strategy_metadata["parameters"],
                    )
                    strategies.append(strategy_model)

                    logger.info(
                        f"Successfully loaded strategy: {strategy_metadata['name']}"
                    )

                except Exception as e:
                    logger.warning(f"Failed to load strategy from {folder_name}: {e}")
                    # Continue with other strategies instead of failing completely
                    continue

        except Exception as e:
            logger.error(f"Error in get_available_strategies: {e}")
            raise HTTPException(
                status_code=500, detail=f"Failed to retrieve strategies: {str(e)}"
            )

    logger.info(f"Returning {len(strategies)} available strategies")
    return strategies
