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
    logger.debug(
        f"Entering trading mode."
    )
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.bot.worker import Worker

    # Create and run worker
    worker = None
    try:
        worker = Worker()
        worker.run()

    # Integrate custom data downloader exception
    except Exception as e:
        logger.exception(
            f"Failed to download historic trading data. {e}"
            )
        return 1
    
    finally:
        if worker:
            worker.exit()
    return 0

def start_backtesting(args: dict[str, Any]) -> int:
    """
    Entry point for backtesting mode
    """
   # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.backtest.backtester import Backtester

    try:
        backtester = Backtester()
        backtester.run()

    # Integrate custom backtester exception
    except Exception as e:
        logger.exception(
            f"Failed to run backtester. {e}"
            )
        return 1
        
    return 0

def start_data_downloading(args: dict[str, Any]) -> int:
    """
    Entry point for data-downloading mode
    """
    logger.debug(
            f"Entering data-downloading mode."
        )
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.datadownload.datadownloader import DataDownloader

    try:
        data_downloader = DataDownloader()
        data_downloader.run()

    # Integrate custom data downloader exception
    except Exception as e:
        logger.exception(
            f"Failed to download historic trading data. {e}"
            )
        return 1
        
    return 0

def start_experiment(args: dict[str, Any]) -> int:
    """
    Entry point for experiment mode
    """
    logger.debug(
            f"Entering experiment mode."
        )
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.experiment.experimenter import Experimenter

    try:
        experimenter = Experimenter()
        experimenter.run()

    # Integrate custom data downloader exception
    except Exception as e:
        logger.exception(
            f"Failed to run experiment. {e}"
            )
        return 1
        
    return 0
