import copy
import logging
import time

from deepalpharesearch.components.config_parser import ExperimentConfig
from deepalpharesearch.components.datadownloader import DataDownloader
from deepalpharesearch.helpers.data.data_handlers import OHLCVDataHandler, ExperimentDataHandler
from deepalpharesearch.helpers.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.strategy.utils import get_strategy
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.engine import TradingEngine
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.utils import iso8601_to_unix
from shared.models import TrialsModel


logger = logging.getLogger(__name__)


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self, config: ExperimentConfig, experiment_id: str, trial_id: str, **kwargs):
        self.config = copy.deepcopy(config)  # To avoid overwriting the original config across trials
        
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
        self.strategy = get_strategy(self.config.get_strategy())(
            exchanges=self.trading_config["exchanges"],
            pairs=self.trading_config["pairs"],
            **self.strategy_parameters
        )

        # Initialize data handlers
        self.ohlcv_data_handler = OHLCVDataHandler()
        self.complete_ohlcv_data: InMemoryOHLCVData = self.load_data()

        # Initialize trading components
        self.wallet = Wallet(
            exchanges=self.trading_config["exchanges"],
            pairs=self.trading_config["pairs"],
            initial_balances=self.trading_config["initial_investment"],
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

        if not self.ohlcv_data_handler.data_is_available(
                exchanges=self.strategy.exchanges,
                pairs=self.strategy.pairs,
                start_ts=self.start_ts,
                end_ts=self.end_ts,
                candle_interval=self.candle_interval
            ):
            logger.info("Backtesting data is not available in the database, downloading it...")
            data_downloader = DataDownloader(config=self.config)
            data_downloader.run()
        else:
            logger.info("Backtesting data is available in the database, loading it...")

        # Load the ohlcv data from the database into memory
        data = self.ohlcv_data_handler.load_data(
            exchanges=self.strategy.exchanges,
            pairs=self.strategy.pairs,
            start_ts=self.start_ts,
            end_ts=self.end_ts            
        )

        return data
    
    def save_results(self) -> None:
        """
        Save the results of the backtest run.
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
        logger.info("Starting backtesting...")
        try:
            for i in range(1, self.system_config["max_backtesting_cycles"]):

                logger.debug(f"Backtesting iteration number : {i}")

                current_timestamp = self.start_ts + i*self.backtesting_cycle_window

                masked_ohlcv_data = self.complete_ohlcv_data.mask(
                    timestamp_to=current_timestamp
                    )
                
                new_orders = self.strategy.run(data=masked_ohlcv_data, timestamp=current_timestamp)

                # TODO avoid this loop by adding a method to add multiple orders at once
                for new_order in new_orders:
                    self.orderbook.add_order(new_order)

                self.engine.execute_and_clear_orderbook(timestamp=current_timestamp)

                self.performance.add_snapshot(
                    self.wallet.get_total_value(market_prices=masked_ohlcv_data.get_market_prices()),
                    current_timestamp
                )
                                                
            logger.info("Backtesting completed with the following condition : reached maximum number of backtesting cycles.")
                
        except IndexError:
            logger.info("Backtesting completed with the following condition : reached end of dataset.")

        logger.info(f"Final performance : {self.performance.summary()}")
        logger.info(f"Trading engine statistics : {self.engine.summary()}")

        self.save_results()
        