"""
Script to start the bot.
"""
import logging
import sys
from commands import start_trading
from typing import Any

# TODO : handle this in a better way, through config
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def main() -> None:
    """
    Entry point of the application.
    :return: None
    """

    return_code: Any = 1 # Default return code is 1 (error)
    try:
        logger.info(
            f"Lauching DeepAlphaLogic ..."
        )
        # Since we do not yet parse command line arguments, we will just call the trade function here.
        return_code = start_trading()
        # TODO Parse command line arguments.
        # TODO Call subcommands.
        # TODO Raise required excelptions

    except KeyboardInterrupt:
        logger.info("SIGINT received, aborting ...")
        return_code = 0
    # TODO : remove generic exception handling
    except Exception as e:
        logger.error(
            f"An error occured: {e}"
        )
    
    finally:
        logger.info(
            f"Stopping DeepAlphaLogic ..."
        )
        sys.exit(return_code)


if __name__ == "__main__":
    main()
