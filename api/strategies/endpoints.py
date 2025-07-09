"""Strategies API endpoints.

This module contains all endpoints related to strategy management.
"""

import logging
import os
import tempfile
from typing import List

import yaml
from fastapi import APIRouter, HTTPException
from minio import Minio
from minio.error import S3Error

from api.strategies.response_models import StrategyModel, StrategyParameter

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


def download_metadata_files_from_minio(client: Minio, temp_dir: str) -> List[str]:
    """Download all metadata.yaml files from MinIO to a temporary directory.

    Args:
    ----
        client: MinIO client instance
        temp_dir: Temporary directory to download files to

    Returns:
    -------
        List of metadata file paths that were downloaded

    """
    try:
        # List all objects in the bucket
        objects = client.list_objects(MINIO_BUCKET, recursive=True)

        metadata_files = []

        for obj in objects:
            # Only download metadata.yaml files
            if obj.object_name.endswith("metadata.yaml"):
                local_path = os.path.join(temp_dir, obj.object_name)
                os.makedirs(os.path.dirname(local_path), exist_ok=True)

                client.fget_object(MINIO_BUCKET, obj.object_name, local_path)
                metadata_files.append(local_path)

                logger.debug(f"Downloaded metadata file: {obj.object_name}")

        return metadata_files

    except S3Error as e:
        logger.error(f"Error downloading metadata files from MinIO: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to download metadata files: {str(e)}"
        )


def parse_metadata_file(metadata_file_path: str) -> StrategyModel:
    """Parse a metadata YAML file and convert it to a StrategyModel.

    Args:
    ----
        metadata_file_path: Path to the metadata YAML file

    Returns:
    -------
        StrategyModel object

    Raises:
    ------
        ValueError: If metadata file cannot be parsed

    """
    try:
        with open(metadata_file_path, "r") as f:
            metadata = yaml.safe_load(f)

        # Convert parameters to StrategyParameter objects
        parameters = []
        for param_data in metadata.get("parameters", []):
            param = StrategyParameter(
                name=param_data["name"],
                param_type=param_data["type"],
                description=param_data["description"],
                default_value=param_data["default_value"],
                required=param_data["required"],
            )
            parameters.append(param)

        # Create StrategyModel
        strategy_model = StrategyModel(
            name=metadata["strategy_name"], parameters=parameters
        )

        return strategy_model

    except Exception as e:
        logger.error(f"Error parsing metadata file {metadata_file_path}: {e}")
        raise ValueError(f"Failed to parse metadata file: {str(e)}")


@router.get("/available/strategies/", response_model=List[StrategyModel])
def get_available_strategies():
    """Get all available strategies.

    Downloads metadata YAML files from MinIO and parses them to return
    strategy information including names and parameters.

    Returns
    -------
        List[StrategyModel]: A list of all available strategies with their parameters.

    Raises
    ------
        HTTPException: If there's an error downloading or parsing metadata files.

    """
    strategies = []

    # Create temporary directory for downloaded files
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Get MinIO client
            client = get_minio_client()

            # Download metadata files from MinIO
            metadata_files = download_metadata_files_from_minio(client, temp_dir)

            # Parse each metadata file
            for metadata_file_path in metadata_files:
                try:
                    strategy_model = parse_metadata_file(metadata_file_path)
                    strategies.append(strategy_model)

                    logger.info(f"Successfully loaded strategy: {strategy_model.name}")

                except Exception as e:
                    logger.warning(
                        f"Failed to parse metadata file {metadata_file_path}: {e}"
                    )
                    # Continue with other strategies instead of failing completely
                    continue

        except Exception as e:
            logger.error(f"Error in get_available_strategies: {e}")
            raise HTTPException(
                status_code=500, detail=f"Failed to retrieve strategies: {str(e)}"
            )

    logger.info(f"Returning {len(strategies)} available strategies")
    return strategies
