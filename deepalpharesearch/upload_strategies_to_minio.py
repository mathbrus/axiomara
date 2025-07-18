import logging
import os

from minio.error import S3Error

from deepalpharesearch.logging_setup import setup_logging
from shared.minio import (
    get_minio_client,
    upload_directory,
    ensure_bucket_exists,
    generate_and_upload_strategy_metadata,
)

logger = logging.getLogger(__name__)

# All configuration from environment variables
BAKED_IN_STRATEGIES_DIR = os.environ["BAKED_IN_STRATEGIES_DIR"]
BUCKET_NAME = os.environ["MINIO_STRATEGIES_BUCKET"]

client = get_minio_client()


def main():
    """Upload baked-in strategy implementations to MinIO bucket with metadata.

    Reads configuration from environment variables and uploads all files
    from the strategies directory to the specified MinIO bucket.
    Also generates and uploads metadata for each strategy using shared functions.

    Raises
    ------
        S3Error: If there's an error during MinIO operations.

    """
    # Since we do not enter this script through the main entry point
    setup_logging("INFO", "WARNING")
    logger.info("Starting baked-in strategies upload with metadata generation...")

    # Ensure the bucket exists
    ensure_bucket_exists(client, BUCKET_NAME)

    # Process each strategy directory
    for strategy_name in os.listdir(BAKED_IN_STRATEGIES_DIR):
        strategy_path = os.path.join(BAKED_IN_STRATEGIES_DIR, strategy_name)

        # Skip __pycache__ and other non-strategy directories
        if (
            os.path.isdir(strategy_path)
            and not strategy_name.startswith("__")
            and not strategy_name.startswith(".")
        ):
            try:
                # Generate and upload metadata using shared function
                logger.debug(f"Generating and uploading metadata for {strategy_name}")
                generate_and_upload_strategy_metadata(
                    client, BUCKET_NAME, strategy_path, strategy_name
                )

            except Exception as e:
                logger.warning(f"Failed to generate metadata for {strategy_name}: {e}")
                continue

    # Upload all strategy files
    logger.info("Uploading all strategy files to MinIO...")
    upload_directory(client, BUCKET_NAME, BAKED_IN_STRATEGIES_DIR, "")


if __name__ == "__main__":
    try:
        main()
    except S3Error as e:
        logger.error(f"MinIO error: {e}")
        exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        exit(1)
