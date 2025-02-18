"""
Script to start the bot.
"""
import logging
import sys
from typing import Any

from deepalpharesearch.cli import Arguments
from deepalpharesearch.logging import setup_logging
from deepalpharesearch.config import CONFIG

logger = logging.getLogger(__name__)

def main(sysargv: list[str] | None = None) -> None:
    """
    Entry point of the application.
    :return: None
    """

    return_code: Any = 1 # Default return code is 1 (error)
    try:

        # Since we do not yet parse command line arguments, we will just call the trade function here.
        arguments = Arguments(sysargv)
        args = arguments.get_parsed_arg()

        # TODO : read logging level from cl arguments
        setup_logging(CONFIG["logging"]["main_logging_level"], CONFIG["logging"]["third_party_logging_level"])

        logger.info(
            f"Lauching deepalpharesearch ..."
        )

        if "func" in args:
            # gc_set_threshold()
            return_code = args["func"](args)
        else:
            # Missing commands
            raise Exception(
                "Missing commands !"
            )
        # TODO Raise all required exceptions

    except KeyboardInterrupt:
        logger.info("SIGINT received, aborting ...")
        return_code = 0
    # TODO : remove generic exception handling
    except Exception as e:
        logger.exception(
            f"An error occured: {e}"
        )
    
    finally:
        logger.info(
            f"Stopping deepalpharesearch with exist code {return_code}."
        )
        sys.exit(return_code)


if __name__ == "__main__":
    main()
