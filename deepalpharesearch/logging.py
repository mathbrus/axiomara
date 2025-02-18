import logging

from rich.logging import RichHandler


def setup_logging(main_logging_level : str, third_party_logging_level : str):
    # Configure rich logging
    logging.basicConfig(
        level=main_logging_level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True)]
    )

    logging.getLogger("ccxt").setLevel(third_party_logging_level)
    logging.getLogger("urllib3").setLevel(third_party_logging_level)
    logging.getLogger("aiosqlite").setLevel(third_party_logging_level)
    logging.getLogger("asyncio").setLevel(third_party_logging_level)
    logging.getLogger("sqlalchemy").setLevel(third_party_logging_level)  # or INFO, WARNING, ERROR