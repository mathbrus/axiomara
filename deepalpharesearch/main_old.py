"""
Script to start the bot.
"""
import logging
import sys
from typing import Any

from deepalpharesearch.cli import Arguments
from deepalpharesearch.logging import setup_logging
from deepalpharesearch.config_parser import Config

logger = logging.getLogger(__name__)
config = Config()

def main(sysargv: list[str] | None = None) -> None:
    """
    Entry point of the application.
    :return: None
    """
    return_code: Any = 1  # Default return code is 1 (error)
    try:
        # Since we do not yet parse command line arguments, we will just call the trade function here.
        arguments = Arguments(sysargv)
        args = arguments.get_parsed_arg()

        # Setup logging using config values
        setup_logging(
            config.get_logging_config()["main_logging_level"], 
            config.get_logging_config()["third_party_logging_level"]
        )

        logger.info("Launching deepalpharesearch ...")

        if "func" in args:
            # gc_set_threshold()
            return_code = args["func"](args)
        else:
            # Missing commands
            raise Exception("Missing commands!")

    except KeyboardInterrupt:
        logger.info("SIGINT received, aborting ...")
        return_code = 0
    except Exception as e:
        logger.exception(f"An error occurred: {e}")
    
    finally:
        logger.info(f"Stopping deepalpharesearch with exit code {return_code}.")
        sys.exit(return_code)


if __name__ == "__main__":
    main()
