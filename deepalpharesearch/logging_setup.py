import logging


def setup_logging(main_logging_level: str, third_party_logging_level: str):
    """
    Configure logging for the application.

    Sets up the main logging configuration and adjusts logging levels for
    third-party libraries. Configures both the main application logging
    and specific third-party library loggers.

    Args:
    ----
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
    # Configure rich logging
    logging.basicConfig(
        level=main_logging_level,
        format=(
            "%(asctime)s [%(levelname)s] %(name)s:%(funcName)s:"
            "%(lineno)d - %(message)s"
        ),
        datefmt="[%X]",
    )

    logging.getLogger("ccxt").setLevel(third_party_logging_level)
    logging.getLogger("urllib3").setLevel(third_party_logging_level)
    logging.getLogger("asyncio").setLevel(third_party_logging_level)
    logging.getLogger("sqlalchemy").setLevel(third_party_logging_level)
