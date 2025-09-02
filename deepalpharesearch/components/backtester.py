import logging

from deepalpharesearch.data.helpers.data_handlers import TrialDataHandler
from deepalpharesearch.data.market_data import MultiLevelMarketData
from deepalpharesearch.trading.engine import TradingEngine
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.strategy.utils import get_strategy
from shared.minio import get_minio_client
from shared.types.data import TrialStatus

logger = logging.getLogger(__name__)

# Create MinIO client
minio_client = get_minio_client()


class Backtester:
    """Backtester class that runs the backtest for a given trial.

    This class manages the backtesting process for trading strategies, including
    strategy execution, order management, and performance tracking.

    Attributes
    ----------
        experiment_config: The experiment configuration.
        strategy: The trading strategy instance.
        data: The market data.
        wallet: The trading wallet.
        orderbook: The order book.
        trading_engine: The trading engine.
        performance: The performance tracker.
        trial_data_handler: The trial data handler.

    """

    def __init__(
        self,
        experiment_config: dict,
        experiment_id: str,
        trial_id: str,
        trial_parameters: dict,
        data: MultiLevelMarketData,
    ):
        """Initialize the backtester with configuration and experiment details.

        Args:
        ----
            experiment_config: The experiment configuration.
            experiment_id: The ID of the experiment.
            trial_id: The ID of the trial.
            trial_parameters: The strategy parameters values for the trial.
            data: The market data.

        """
        self.experiment_config = experiment_config

        # Initialize strategy
        self.strategy = get_strategy(
            self.experiment_config["strategy_name"], minio_client
        )(
            exchange_pairs=self.experiment_config["exchange_pairs"],
            **trial_parameters,
        )

        # Load market data
        self.complete_market_data: MultiLevelMarketData = data

        # Initialize trading components
        self.wallet = Wallet(
            initial_balances=self.experiment_config["initial_investment"]
        )

        # Initialize trading engine
        self.orderbook = Orderbook()
        self.trading_engine = TradingEngine(
            orderbook=self.orderbook, wallet=self.wallet
        )

        self.performance = Performance(
            initial_investment=self.wallet.get_total_value(
                market_prices=self.complete_market_data.get_current_usdt_market_prices(
                    index=0
                )
            )
        )

        # Setup trial data handler
        self.trial_data_handler = TrialDataHandler(
            trial_id=trial_id,
            experiment_id=experiment_id,
        )

        # We start by inserting the trial in the database
        self.trial_data_handler.insert_trial()

    def run(self) -> TrialStatus:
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

        start_ts = self.experiment_config["start_ts"]
        backtesting_cycle_window = self.experiment_config["backtesting_cycle_window"]
        max_backtesting_cycles = self.experiment_config["max_backtesting_cycles"]

        try:
            for i in range(1, max_backtesting_cycles):

                logger.debug(f"Backtesting iteration number : {i}")

                current_timestamp = start_ts + i * backtesting_cycle_window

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
                        market_prices=masked_market_data.get_current_usdt_market_prices()
                    ),
                    current_timestamp,
                )

            logger.debug(
                "Backtesting completed with the following condition: "
                "reached maximum number of backtesting cycles"
            )

            status = TrialStatus.SUCCESS

        except IndexError:
            logger.debug(
                "Backtesting completed with the following condition : "
                "reached end of dataset."
            )
            # TODO : this is not great, find a cleaner way to handle this
            status = TrialStatus.SUCCESS

        except Exception as e:
            logger.error(f"Backtesting failed with the following error: {e}")
            status = TrialStatus.FAILED
        finally:
            if status == TrialStatus.SUCCESS:
                self.trial_data_handler.persist_performance_data(
                    performance=self.performance,
                )
            self.trial_data_handler.complete_trial(status=status)

        return status

        # logger.info(f"Final performance : {self.performance.summary()}")
        # logger.info(f"Trading engine statistics : {self.trading_engine.summary()}")
