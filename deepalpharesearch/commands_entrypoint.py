"""
Temporary file that contains the commands, will be refactored in the future
"""
import logging
from deepalpharesearch.command_handler import CommandHandler

logger = logging.getLogger(__name__)

# Create singleton instance
command_handler = CommandHandler()

@command_handler.register("run_experiment")
def run_experiment(*args, **kwargs) -> int:
    """
    Entry point for experiment mode
    """
    logger.debug(
            f"Entering experiment mode."
        )
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.experimenter import Experimenter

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
