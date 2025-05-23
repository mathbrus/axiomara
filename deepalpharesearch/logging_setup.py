import logging

def setup_logging(main_logging_level : str, third_party_logging_level : str):
    # Configure rich logging
    logging.basicConfig(
        level=main_logging_level,
        format="%(asctime)s [%(levelname)s] %(name)s:%(funcName)s:%(lineno)d - %(message)s",
        datefmt="[%X]",
    )

    logging.getLogger("ccxt").setLevel(third_party_logging_level)
    logging.getLogger("urllib3").setLevel(third_party_logging_level)
    logging.getLogger("asyncio").setLevel(third_party_logging_level)
    logging.getLogger("sqlalchemy").setLevel(third_party_logging_level)