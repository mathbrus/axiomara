import logging
from deepalpharesearch.command_handler import CommandHandler

logger = logging.getLogger(__name__)

# Create singleton instance
command_handler = CommandHandler()

@command_handler.register("run_experiment")
def run_experiment(payload: dict) -> int:
    """
    Entry point for experiment mode
    Args:
        payload: Dictionary containing the experiment configuration
    """
    logger.info(
            f"Launching experiment..."
        )
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.experimenter import Experimenter
    from deepalpharesearch.components.config_parser import ExperimentConfig

    try:
        config = ExperimentConfig(config_data=payload)
        experimenter = Experimenter(config=config)
        experimenter.run()

    # Integrate custom data downloader exception
    except Exception as e:
        logger.error(
            f"Failed to run experiment. {e}"
            )
        return 1
        
    return 0
