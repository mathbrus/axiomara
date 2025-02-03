"""
Temporary file that contains the commands, will be refactored in the future
"""
import logging
from typing import Any

logger = logging.getLogger(__name__)

def start_trading(args: dict[str, Any]) -> int:
    """
    Entry point for trading mode
    """
    # Import here to avoid loading worker module when it's not used
    from worker import Worker

    # Create and run worker
    worker = None
    try:
        logger.debug(
            f"Trading command lauching ... with args: {args}"
        )
        worker = Worker()
        worker.run()
    finally:
        if worker:
            worker.exit()
    return 0

def start_backtesting(args: dict[str, Any]) -> int:
    """
    Entry point for backtesting mode
    """
    logger.debug(
            f"Backtesting command lauching ... with args: {args}"
        )
    return 0

def start_download_data(args: dict[str, Any]) -> int:
    """
    Entry point for data-downloading mode
    """
    logger.debug(
            f"Download-data command lauching ... with args: {args}"
        )
    return 0
