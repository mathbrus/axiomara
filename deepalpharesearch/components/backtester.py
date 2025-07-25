import copy
import logging

from deepalpharesearch.components.config_parser import ExperimentConfig
from deepalpharesearch.components.datadownloader import DataDownloader
from deepalpharesearch.exceptions import DataNotAvailableException
from deepalpharesearch.helpers.data.data_handlers import (
    ExperimentDataHandler,
    OHLCVDataHandler,
)
from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.trading.engine import TradingEngine
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.utils import iso8601_to_unix
from deepalpharesearch.strategy.utils import get_strategy
from shared.minio import get_minio_client

logger = logging.getLogger(__name__)

# Create MinIO client
minio_client = get_minio_client()


class Backtester:
    """Backtester class that runs the backtest for a given strategy and data.

    This class manages the backtesting process for trading strategies, including
    data loading, strategy execution, order management, and performance tracking.

    Attributes
    ----------
        config: The experiment configuration.
        trading_config: Trading-specific configuration.
        time_config: Time-related configuration.
        system_config: System-level configuration.
        start_ts: Start timestamp for backtesting.
        end_ts: End timestamp for backtesting.
        candle_interval: Interval for OHLCV candles.
        backtesting_cycle_window: Time window for each backtesting cycle.
        strategy_parameters: Parameters for the trading strategy.
        strategy: The trading strategy instance.
        ohlcv_data_handler: Handler for OHLCV data.
        complete_ohlcv_data: The loaded OHLCV data.
        wallet: The trading wallet.
        orderbook: The order book.
        engine: The trading engine.
        performance: Performance tracking instance.
        experiment_data_handler: Handler for experiment data.
        experiment_id: ID of the current experiment.
        trial_id: ID of the current trial.

    """

    def __init__(
        self, config: ExperimentConfig, experiment_id: str, trial_id: str, **kwargs
    ):
        """Initialize the backtester with configuration and experiment details.

        Args:
        ----
            config: The experiment configuration.
            experiment_id: The ID of the experiment.
            trial_id: The ID of the trial.
            **kwargs: Additional strategy parameters to be passed to the strategy.

        """
        self.config = copy.deepcopy(
            config
        )  # To avoid overwriting the original config across trials

        # Get configuration sections
        self.trading_config = self.config.get_trading_config()
        self.time_config = self.config.get_time_config()
        self.system_config = self.config.get_system_config()

        # Setup time parameters
        self.start_ts = iso8601_to_unix(self.time_config["start"])
        self.end_ts = iso8601_to_unix(self.time_config["end"])
        self.candle_interval = self.time_config["candle_interval"]
        self.backtesting_cycle_window = self.time_config["backtesting_cycle_window"]

        # Initialize strategy
        self.strategy_parameters = kwargs
        self.strategy = get_strategy(self.config.get_strategy(), minio_client)(
            exchanges=self.trading_config["exchanges"],
            pairs=self.trading_config["pairs"],
            **self.strategy_parameters,
        )

        # Initialize data handlers
        self.ohlcv_data_handler = OHLCVDataHandler()
        self.complete_ohlcv_data: InMemoryOHLCVData = self.load_data()

        # Initialize trading components
        self.wallet = Wallet(
            exchanges=self.trading_config["exchanges"],
            pairs=self.trading_config["pairs"],
            initial_balances=self.config.get_initial_investment(),
        )

        # Initialize engine
        self.orderbook = Orderbook()
        self.engine = TradingEngine(orderbook=self.orderbook, wallet=self.wallet)

        # Initialize performance tracking
        self.performance = Performance(
            initial_investment=self.wallet.get_total_value(
                market_prices=self.complete_ohlcv_data.get_market_prices()
            )
        )

        # Setup experiment tracking
        self.experiment_data_handler = ExperimentDataHandler()
        self.experiment_id = experiment_id
        self.trial_id = trial_id

        # Create trial record
        self.experiment_data_handler.insert_trial(trial_id, experiment_id)

    def load_data(self) -> InMemoryOHLCVData:
        """Load or download the required OHLCV data for backtesting.

        Attempts to load data from the database first. If not available,
        downloads the data and tries loading again.

        Returns
        -------
            The loaded OHLCV data.

        Raises
        ------
            DataNotAvailableException: If data cannot be loaded or downloaded
                after attempting both methods.

        """
        # First attempt to load the data
        data = self.ohlcv_data_handler.try_loading_data(
            exchanges=self.strategy.exchanges,
            pairs=self.strategy.pairs,
            start_ts=self.start_ts,
            end_ts=self.end_ts,
            candle_interval=self.candle_interval,
        )

        if not data:
            logger.info(
                "Backtesting data is not available in the database, "
                "downloading it..."
            )
            data_downloader = DataDownloader(config=self.config)
            data_downloader.run()

            # Second attempt after downloading
            data = self.ohlcv_data_handler.try_loading_data(
                exchanges=self.strategy.exchanges,
                pairs=self.strategy.pairs,
                start_ts=self.start_ts,
                end_ts=self.end_ts,
                candle_interval=self.candle_interval,
            )

            if not data:
                raise DataNotAvailableException(
                    "Failed to load data even after downloading."
                    "Please check the data source and try again."
                )

        logger.info("Backtesting data successfully loaded from the database.")
        return data

    def save_results(self) -> None:
        """Save the results of the backtest run to the database.

        This method persists:
        1. Performance data for the trial
        2. Order book data for the trial
        3. Updates the trial status to success
        """
        self.experiment_data_handler.persist_performance_data(
            trial_id=self.trial_id,
            performance=self.performance,
        )

        self.experiment_data_handler.persist_orderbook_data(
            trial_id=self.trial_id,
            orderbook=self.orderbook,
        )

        # Update trial status to success
        self.experiment_data_handler.mark_trial_as_success(self.trial_id)

    def run(self) -> None:
        """Run the backtesting simulation.

        This method executes the backtesting process by:
        1. Iterating through the configured number of backtesting cycles
        2. Running the strategy at each cycle
        3. Executing orders through the trading engine
        4. Tracking performance metrics

        The backtesting process continues until either:
        - The maximum number of backtesting cycles is reached
        - The end of the dataset is reached

        After completion, the results are saved to the database.
        """
        logger.info("Starting backtesting...")
        try:
            for i in range(1, self.system_config["max_backtesting_cycles"]):

                logger.debug(f"Backtesting iteration number : {i}")

                current_timestamp = self.start_ts + i * self.backtesting_cycle_window

                masked_ohlcv_data = self.complete_ohlcv_data.mask(
                    timestamp_to=current_timestamp
                )

                new_orders = self.strategy.run(
                    data=masked_ohlcv_data, timestamp=current_timestamp
                )

                logger.debug(f"New orders for cycle {i}: {new_orders}")

                # TODO avoid this loop by adding a method to add multiple orders at once
                for new_order in new_orders:
                    self.orderbook.add_order(new_order)

                self.engine.execute_and_clear_orderbook(timestamp=current_timestamp)

                self.performance.add_snapshot(
                    self.wallet.get_total_value(
                        market_prices=masked_ohlcv_data.get_market_prices()
                    ),
                    current_timestamp,
                )

            logger.info(
                "Backtesting completed with the following condition: "
                "reached maximum number of backtesting cycles"
            )

        except IndexError:
            logger.info(
                "Backtesting completed with the following condition : "
                "reached end of dataset."
            )

        logger.info(f"Final performance : {self.performance.summary()}")
        logger.info(f"Trading engine statistics : {self.engine.summary()}")

        self.save_results()
