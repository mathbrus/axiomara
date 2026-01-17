import logging
from command_handler import CommandHandler

logger = logging.getLogger(__name__)

# Create singleton instance
command_handler = CommandHandler()


@command_handler.register("create_experiment")
def create_experiment(payload: dict) -> int:
    """Entry point for experiment creation.

    This function handles the creation of experiments based on the provided
    configuration. It creates an Experiment instance and runs the experiment.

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
    from deepalpharesearch.components.experiment import Experiment
    from shared.types.data import ExperimentStatus

    with Experiment(
        number_of_trials=payload["number_of_trials"],
        strategy_name=payload["strategy_name"],
        strategy_version=payload["strategy_version"],
        strategy_parameters=payload["strategy_parameters"],
        trading_eac=payload["trading_eac"],
        benchmark_eac=payload["benchmark_eac"],
        portfolio_currency=payload["portfolio_currency"],
        since=payload["since"],
        until=payload["until"],
        candle_interval=payload["candle_interval"],
        initial_investment=payload["initial_investment"],
        backtesting_cycle_window=payload["backtesting_cycle_window"],
        max_backtesting_cycles=payload["max_backtesting_cycles"],
        test_market_data_objects_ids=payload["test_market_data_objects_ids"],
        test_benchmark_market_data_id=payload["test_benchmark_market_data_id"],
    ) as experiment:
        if experiment.ready_to_run:
            status, _ = experiment.run()
        else:
            status = ExperimentStatus.FAILED

    if status == ExperimentStatus.SUCCESS:
        return 0
    else:
        return 1


@command_handler.register("create_market_data_object")
def create_market_data_object(payload: dict) -> int:
    """Entry point for market data object creation.

    This function handles the creation of market data objects based on the provided
    configuration. It creates a DataDownload instance and runs the data download.

    """
    logger.info("Creating market data object...")
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.data_download import DataDownload
    from shared.types.data import MarketDataStatus

    with DataDownload(
        exchange=payload["exchange"],
        pair=payload["pair"],
        since=payload["since"],
        until=payload["until"],
        candle_interval=payload["candle_interval"],
    ) as data_download:
        _, status = data_download.run()
    if status == MarketDataStatus.SUCCESS:
        return 0
    else:
        return 1


@command_handler.register("insert_strategy")
def insert_strategy(payload: dict) -> int:
    """Entry point for strategy insertion.

    This function handles the insertion of a strategy based on its raw code.
    """
    logger.info("Inserting strategy...")
    # Import here to avoid loading module when it's not used
    from deepalpharesearch.components.strategy_insertion import StrategyInsertion
    from shared.types.data import StrategyInsertionStatus

    with StrategyInsertion(raw_code=payload["raw_code"]) as strategy_insertion:
        status = strategy_insertion.run()
    if status == StrategyInsertionStatus.SUCCESS:
        return 0
    else:
        return 1
