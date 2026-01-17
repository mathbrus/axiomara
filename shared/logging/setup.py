import logging
import sys


def setup_logging(main_logging_level: str, third_party_logging_level: str):
    """Configure logging for the application.

    Sets up the main logging handler and adjusts logging levels for
    third-party libraries.

    Args:
    ----
        logger: The logger to add the handler to.
        main_logging_level: Logging level for the main application
            (e.g., 'INFO', 'DEBUG', 'WARNING').
        third_party_logging_level: Logging level for third-party libraries
            (e.g., 'INFO', 'DEBUG', 'WARNING').

    Note:
    ----
        The function configures logging for the following third-party libraries:
        - ccxt
        - urllib3
        - asyncio
        - sqlalchemy

    """
    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # Always capture everything internally

    # Remove existing handlers if re-initializing
    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, main_logging_level, logging.INFO))

    console_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s:%(funcName)s:" "%(lineno)d - %(message)s"
    )
    console_handler.setFormatter(console_formatter)

    root_logger.addHandler(console_handler)
    root_logger.debug("Console logging initialized with level: %s", main_logging_level)

    logging.getLogger("ccxt").setLevel(third_party_logging_level)
    logging.getLogger("urllib3").setLevel(third_party_logging_level)
    logging.getLogger("asyncio").setLevel(third_party_logging_level)
    logging.getLogger("sqlalchemy").setLevel(third_party_logging_level)
