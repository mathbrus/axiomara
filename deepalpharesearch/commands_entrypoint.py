import logging
from command_handler import CommandHandler

logger = logging.getLogger(__name__)

# Create singleton instance
command_handler = CommandHandler()


@command_handler.register("create_experiment")
def create_experiment(payload: dict) -> int:
    """Entry point for experiment creation.

    This function handles the creation of experiments based on the provided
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
        This function is registered as a command handler for the "create_experiment"
        command type. It is called when a message with this command type is received
        through the command channel.

    """
    logger.info("Launching experiment...")
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.experimenter import Experimenter

    try:

        experimenter = Experimenter(
            number_of_trials=payload["number_of_trials"],
            strategy_name=payload["strategy_name"],
            strategy_version=payload["strategy_version"],
            strategy_parameters=payload["strategy_parameters"],
            exchange_pairs=payload["exchange_pairs"],
            benchmark=payload["benchmark"],
            since=payload["since"],
            until=payload["until"],
            candle_interval=payload["candle_interval"],
            initial_investment=payload["initial_investment"],
            backtesting_cycle_window=payload["backtesting_cycle_window"],
            max_backtesting_cycles=payload["max_backtesting_cycles"],
        )
        experimenter.run()

    except Exception as e:
        logger.exception(f"Failed to create and run experiment. {e}")
        return 1

    return 0


@command_handler.register("create_market_data_object")
def create_market_data_object(payload: dict) -> int:
    """Entry point for market data object creation.

    This function handles the creation of market data objects based on the provided
    configuration. It creates a DataDownloader instance and runs the data download.

    """
    logger.info("Creating market data object...")
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.datadownloader import DataDownloader

    try:
        data_downloader = DataDownloader(
            exchange=payload["exchange"],
            pair=payload["pair"],
            since=payload["since"],
            until=payload["until"],
            candle_interval=payload["candle_interval"],
        )
        data_downloader.run()
    except Exception as e:
        logger.exception(f"Failed to create market data object. {e}")
        return 1
