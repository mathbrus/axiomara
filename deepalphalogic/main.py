"""
Script to start the bot.
"""
import logging
import sys
from typing import Any

from deepalphalogic.cli import Arguments

# TODO : handle this in a better way, through config
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def main(sysargv: list[str] | None = None) -> None:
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
        arguments = Arguments(sysargv)
        args = arguments.get_parsed_arg()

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
            f"Stopping DeepAlphaLogic ..."
        )
        sys.exit(return_code)


if __name__ == "__main__":
    main()
