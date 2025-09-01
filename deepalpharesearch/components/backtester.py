import logging

from deepalpharesearch.data.helpers.data_handlers import TrialDataHandler
from deepalpharesearch.data.market_data import MultiLevelMarketData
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
        market_data_handler: Handler for market data.
        complete_market_data: The loaded market data.
        wallet: The trading wallet.
        orderbook: The order book.
        engine: The trading engine.
        performance: Performance tracking instance.
        experiment_data_handler: Handler for experiment data.
        trial_data_handler: Handler for trial data.
        experiment_id: ID of the current experiment.
        trial_id: ID of the current trial.

    """

    def __init__(
        self,
        since: str,
        until: str,
        candle_interval: str,
        backtesting_cycle_window: int,
        max_backtesting_cycles: int,
        exchanges: list[str],
        pairs: list[str],
        initial_investment: dict,
        strategy_name: str,
        strategy_parameters: dict,
        experiment_id: str,
        trial_id: str,
        data: MultiLevelMarketData,
    ):
        """Initialize the backtester with configuration and experiment details.

        Args:
        ----
            since: Start time in ISO8601 format.
            until: End time in ISO8601 format.
            candle_interval: Candle interval (e.g., '1m', '1h').
            backtesting_cycle_window: Backtesting cycle window in milliseconds.
            max_backtesting_cycles: Maximum number of backtesting cycles.
            exchanges: List of exchange names to trade on.
            pairs: List of trading pair names to trade.
            initial_investment: Initial investment per exchange and pair.
            strategy_name: The name of the strategy.
            strategy_parameters: The parameters of the strategy.
            experiment_id: The ID of the experiment.
            trial_id: The ID of the trial.
            data: The market data.

        """
        # Setup experiment parameters
        self.start_ts = iso8601_to_unix(since)
        self.end_ts = iso8601_to_unix(until)
        self.candle_interval = candle_interval
        self.backtesting_cycle_window = backtesting_cycle_window
        self.max_backtesting_cycles = max_backtesting_cycles
        self.initial_investment = initial_investment

        # Temporary workaround
        self.exchanges = exchanges
        self.pairs = pairs

        # Initialize strategy
        self.strategy_name = strategy_name
        self.strategy_parameters = strategy_parameters
        self.strategy = get_strategy(self.strategy_name, minio_client)(
            exchanges=self.exchanges,
            pairs=self.pairs,
            **self.strategy_parameters,
        )

        # Load market data
        self.complete_market_data: MultiLevelMarketData = data

        # Initialize trading components
        self.wallet = Wallet(initial_balances=self.initial_investment)

        # Initialize trading engine
        self.orderbook = Orderbook()
        self.trading_engine = TradingEngine(
            orderbook=self.orderbook, wallet=self.wallet
        )

        self.performance = Performance(
            initial_investment=self.wallet.get_total_value(
                market_prices=self.complete_market_data.get_market_prices(index=0)
            )
        )

        # Setup trial data handler
        self.trial_data_handler = TrialDataHandler(
            trial_id=trial_id,
            experiment_id=experiment_id,
        )

        # We start by inserting the trial in the database
        self.trial_data_handler.insert_trial()

    def save_results(self) -> None:
        """Save the results of the backtest run to the database.

        This method persists:
        1. Performance data for the trial
        2. Order book data for the trial
        3. Updates the trial status to success
        """
        self.trial_data_handler.persist_performance_data(
            performance=self.performance,
        )

        self.trial_data_handler.persist_orderbook_data(
            orderbook=self.orderbook,
        )

        # Update trial status to success
        self.trial_data_handler.mark_trial_as_success()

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
            for i in range(1, self.max_backtesting_cycles):

                logger.debug(f"Backtesting iteration number : {i}")

                current_timestamp = self.start_ts + i * self.backtesting_cycle_window

                masked_market_data = self.complete_market_data.mask(
                    timestamp_to=current_timestamp
                )

                new_orders = self.strategy.run(
                    data=masked_market_data, timestamp=current_timestamp
                )

                logger.debug(f"New orders for cycle {i}: {new_orders}")

                # TODO avoid this loop by adding a method to add multiple orders at once
                for new_order in new_orders:
                    self.orderbook.add_order(new_order)

                self.trading_engine.execute_and_clear_orderbook(
                    timestamp=current_timestamp
                )

                self.performance.add_snapshot(
                    self.wallet.get_total_value(
                        market_prices=masked_market_data.get_market_prices()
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
        logger.info(f"Trading engine statistics : {self.trading_engine.summary()}")

        self.save_results()
