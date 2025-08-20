import logging
import os

from minio.error import S3Error

from deepalpharesearch.logging_setup import setup_logging
from shared.minio import (
    get_minio_client,
    ensure_bucket_exists,
    generate_metadata_and_upload,
)
from shared.postgres.db_utils import (
    get_database_engine,
    get_database_metadata,
)
from shared.postgres.operations import (
    maybe_create_table,
)
from shared.postgres.table_types import TableType

logger = logging.getLogger(__name__)

# All configuration from environment variables
BAKED_IN_STRATEGIES_DIR = os.environ["BAKED_IN_STRATEGIES_DIR"]
BUCKET_NAME = os.environ["MINIO_STRATEGIES_BUCKET"]

client = get_minio_client()


def main():
    """Startup script to run prior to the application launch.

    Creates the database tables if they don't exist.
    Uploads baked-in strategy implementations to MinIO bucket with metadata.

    Raises
    ------
        S3Error: If there's an error during MinIO operations.

    """
    # Since we do not enter this script through the main entry point
    setup_logging("INFO", "WARNING")

    engine = get_database_engine()
    metadata = get_database_metadata()

    # Create the database tables if they don't exist
    maybe_create_table(engine, metadata, TableType.TRIALS)
    maybe_create_table(engine, metadata, TableType.EXPERIMENTS)

    # Ensure the bucket exists
    _bucket_exists = ensure_bucket_exists(client, BUCKET_NAME)
    logger.info(f"Bucket '{BUCKET_NAME}' already exists: {_bucket_exists}")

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
                # Upload strategy (metadata + files) using shared function
                logger.debug(f"Uploading strategy {strategy_name}...")
                success = generate_metadata_and_upload(
                    client, BUCKET_NAME, strategy_path, strategy_name
                )

                if success:
                    logger.info(
                        f"✓ Successfully uploaded strategy '{strategy_name}'"
                        + " (metadata + files)"
                    )
                else:
                    logger.warning(f"✗ Failed to upload strategy '{strategy_name}'")

            except Exception as e:
                logger.warning(
                    f"✗ Exception while uploading strategy '{strategy_name}': {e}"
                )
                continue


if __name__ == "__main__":
    try:
        main()
    except S3Error as e:
        logger.error(f"MinIO error: {e}")
        exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        exit(1)
