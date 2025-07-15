"""Utility functions for strategies API.

This module contains business logic functions for strategy management,
including MinIO operations and metadata parsing.
"""

import logging
import os
import tempfile
from typing import List

import yaml
from fastapi import HTTPException
from minio import Minio
from minio.error import S3Error

from api.strategies.response_models import StrategyModel, StrategyParameter

logger = logging.getLogger(__name__)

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


def _parse_metadata_file(metadata_file_path: str) -> StrategyModel:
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
            param = StrategyParameter(**param_data)
            parameters.append(param)

        # Create StrategyModel
        strategy_model = StrategyModel(
            name=metadata["strategy_name"], parameters=parameters
        )

        return strategy_model

    except Exception as e:
        logger.error(f"Error parsing metadata file {metadata_file_path}: {e}")
        raise ValueError(f"Failed to parse metadata file: {str(e)}")


def list_strategy_names() -> List[str]:
    """List all strategy names from MinIO.

    Uses MinIO client to list objects in bucket and extracts strategy names
    from object paths. Assumes objects are stored as {strategy_name}/metadata.yaml.

    Returns
    -------
        List[str]: List of strategy names

    Raises
    ------
        HTTPException: If there's an error connecting to MinIO

    """
    try:
        client = get_minio_client()

        # List all objects in the bucket
        objects = client.list_objects(MINIO_BUCKET, recursive=True)

        strategy_names = []

        for obj in objects:
            # Only process metadata.yaml files
            if obj.object_name.endswith("metadata.yaml"):
                # Extract strategy name from path: {strategy_name}/metadata.yaml
                strategy_name = obj.object_name.split("/")[0]
                strategy_names.append(strategy_name)

        # Remove duplicates and sort
        strategy_names = sorted(list(set(strategy_names)))

        return strategy_names

    except S3Error as e:
        logger.error(f"Error listing strategies from MinIO: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to list strategies: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_strategy_names: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve strategy names: {str(e)}"
        )


def _download_file(object_path: str, temp_dir: str) -> str:
    """Download a file from MinIO to a temporary directory.

    Args:
    ----
        object_path: Path to the object in MinIO bucket
        temp_dir: Temporary directory to download file to

    Returns:
    -------
        str: Local path to the downloaded file

    Raises:
    ------
        S3Error: If the file doesn't exist
        HTTPException: If there's an error downloading the file

    """
    try:
        client = get_minio_client()

        local_path = os.path.join(temp_dir, object_path)

        # Create directory structure if it doesn't exist
        os.makedirs(os.path.dirname(local_path), exist_ok=True)

        # Download the file
        client.fget_object(MINIO_BUCKET, object_path, local_path)

        return local_path

    except S3Error as e:
        if e.code == "NoSuchKey":
            logger.warning(f"File not found in MinIO: {object_path}")
            raise S3Error(f"File '{object_path}' not found", code="NoSuchKey")
        else:
            logger.error(f"Error downloading file '{object_path}': {e}")
            raise HTTPException(
                status_code=500, detail=f"Failed to download file: {str(e)}"
            )
    except Exception as e:
        logger.error(f"Unexpected error downloading file '{object_path}': {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to download file: {str(e)}"
        )


def get_strategy_metadata(strategy_name: str) -> StrategyModel:
    """Get metadata for a specific strategy.

    Downloads the metadata file for the specified strategy from MinIO,
    parses it, and returns a StrategyModel object.

    Args:
    ----
        strategy_name: Name of the strategy

    Returns:
    -------
        StrategyModel: Strategy metadata with parameters

    Raises:
    ------
        HTTPException: If strategy doesn't exist or there's an error

    """
    # Create temporary directory for downloaded file
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Construct the metadata file path and download it
            metadata_path = f"{strategy_name}/metadata.yaml"
            metadata_file_path = _download_file(metadata_path, temp_dir)

            # Parse the metadata file
            strategy_model = _parse_metadata_file(metadata_file_path)

            return strategy_model

        except S3Error as e:
            if e.code == "NoSuchKey":
                logger.warning(f"Strategy not found: {strategy_name}")
                raise HTTPException(
                    status_code=404, detail=f"Strategy '{strategy_name}' not found"
                )
            else:
                logger.error(f"MinIO error retrieving strategy '{strategy_name}': {e}")
                raise HTTPException(
                    status_code=500, detail=f"Failed to retrieve strategy: {str(e)}"
                )
        except ValueError as e:
            logger.error(f"Error parsing metadata for strategy '{strategy_name}': {e}")
            raise HTTPException(
                status_code=500, detail=f"Failed to parse strategy metadata: {str(e)}"
            )
        except Exception as e:
            logger.error(f"Unexpected error retrieving strategy '{strategy_name}': {e}")
            raise HTTPException(
                status_code=500, detail=f"Failed to retrieve strategy: {str(e)}"
            )
