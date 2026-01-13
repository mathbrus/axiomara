import logging

from shared.logging.setup import setup_logging
from shared.postgres.operations import maybe_create_table
from shared.postgres.table_types import TableType
from shared.postgres.utils import (
    get_database_engine,
    get_database_metadata,
)

logger = logging.getLogger(__name__)


def main():
    """Startup script to run prior to the agent service launch.

    Creates the agent_sessions database table if it doesn't exist.

    """
    # Since we do not enter this script through the main entry point
    setup_logging("INFO", "WARNING")

    logger.info("Starting agent service startup script...")

    engine = get_database_engine()
    metadata = get_database_metadata()

    # Create the agent_sessions table if it doesn't exist
    maybe_create_table(engine, metadata, TableType.AGENT_SESSIONS)

    logger.info("Agent service startup script completed successfully")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        exit(1)
