import logging
import os

from deepalpharesearch.data_handlers.strategy_data_handler import StrategyDataHandler
from deepalpharesearch.logging_setup import setup_logging
from deepalpharesearch.exceptions import (
    StrategyValidationError,
    StrategyMetadataGenerationError,
    StrategyUploadingError,
    StrategyMetadataInsertionError,
    StrategyLoadingError,
)
from shared.minio.operations import ensure_bucket_exists
from shared.minio.utils import read_local_strategy_as_text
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
LOCAL_STRATEGIES_DIR = os.environ["LOCAL_STRATEGIES_DIR"]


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

    logger.info("Starting startup script...")

    engine = get_database_engine()
    metadata = get_database_metadata()

    # Create the database tables if they don't exist
    maybe_create_table(engine, metadata, TableType.MASTER_MARKET_DATA)
    maybe_create_table(engine, metadata, TableType.TRIALS)
    maybe_create_table(engine, metadata, TableType.EXPERIMENTS)
    maybe_create_table(engine, metadata, TableType.STRATEGIES)

    # Ensure the minio bucket exists
    ensure_bucket_exists()

    logger.info("Uploading baked-in strategies to object store bucket...")

    # Process each strategy directory
    for strategy_name in os.listdir(LOCAL_STRATEGIES_DIR):
        strategy_path = os.path.join(LOCAL_STRATEGIES_DIR, strategy_name)

        # Skip __pycache__ and other non-strategy directories
        if (
            os.path.isdir(strategy_path)
            and not strategy_name.startswith("__")
            and not strategy_name.startswith(".")
        ):
            try:
                strategy_data_handler = StrategyDataHandler()
                local_strategy_as_text = read_local_strategy_as_text(strategy_path)
                strategy_data_handler.load_strategy_class(
                    raw_code=local_strategy_as_text
                )
                strategy_data_handler.validate()
                strategy_data_handler.generate_metadata()
                strategy_data_handler.upload()
                strategy_data_handler.insert_metadata()

                logger.info(f"✓ Strategy '{strategy_name}' inserted successfully")

            except StrategyLoadingError as e:
                logger.exception(
                    f"✗ Error while loading strategy '{strategy_name}': {e}"
                )
                continue
            except StrategyValidationError as e:
                logger.exception(
                    f"✗ Error while validating strategy '{strategy_name}': {e}"
                )
                continue
            except StrategyMetadataGenerationError as e:
                logger.exception(
                    "✗ Error while generating metadata "
                    f"for strategy '{strategy_name}': {e}"
                )
                continue
            except StrategyUploadingError as e:
                logger.exception(
                    f"✗ Error while uploading strategy '{strategy_name}': {e}"
                )
                continue
            except StrategyMetadataInsertionError as e:
                logger.exception(
                    "✗ Error while inserting metadata for strategy "
                    f"'{strategy_name}': {e}"
                )
                continue
            except Exception as e:
                logger.exception(
                    f"✗ Unknown error while loading strategy '{strategy_name}': {e}"
                )
                continue


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        exit(1)
