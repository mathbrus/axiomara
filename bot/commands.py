"""
Temporary file that contains the commands, will be refactored in the future
"""
import logging

logger = logging.getLogger(__name__)

def start_trading() -> int:
    """
    Entry point for trading mode
    """
    # Import here to avoid loading worker module when it's not used
    from worker import Worker

    # Create and run worker
    worker = None
    try:
        logger.debug(
            f"Trading command lauching ..."
        )
        worker = Worker()
        worker.run()
    finally:
        if worker:
            worker.exit()
    return 0

def start_backtesting() -> int:
    """
    Entry point for backtesting mode
    """
    return 0
