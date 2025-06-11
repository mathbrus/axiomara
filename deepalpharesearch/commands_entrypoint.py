import logging
from command_handler import CommandHandler

logger = logging.getLogger(__name__)

# Create singleton instance
command_handler = CommandHandler()


@command_handler.register("run_experiment")
def run_experiment(payload: dict) -> int:
    """
    Entry point for experiment mode.

    This function handles the execution of trading experiments based on the provided
    configuration. It creates an Experimenter instance and runs the experiment.

    Args:
    ----
        payload: Dictionary containing the experiment configuration.
            The configuration should match the structure expected by ExperimentConfig.

    Returns:
    -------
        Status code indicating the result of the experiment.
        0 if successful, 1 if failed.

    Note:
    ----
        This function is registered as a command handler for the "run_experiment"
        command type. It is called when a message with this command type is received
        through the command channel.
    """
    logger.info("Launching experiment...")
    # Import here to avoid loading module when it's not used
    from components.experimenter import Experimenter
    from components.config_parser import ExperimentConfig

    try:
        config = ExperimentConfig(config_data=payload)
        experimenter = Experimenter(config=config)
        experimenter.run()

    # Integrate custom data downloader exception
    except Exception as e:
        logger.exception(f"Failed to run experiment. {e}")
        return 1

    return 0
