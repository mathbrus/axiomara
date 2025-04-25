import copy
import logging
import uuid

from deepalpharesearch.config import CONFIG
from deepalpharesearch.utils import iso8601_to_unix
from deepalpharesearch.backtesting.config import BACKTESTING_CONFIG
from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.trading.engine import TradingEngine
from deepalpharesearch.trading.order_book import Orderbook
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.datadownloading.data_downloader import DataDownloader
from deepalpharesearch.data.data_handlers import OHLCVDataHandler, ExperimentDataHandler
from deepalpharesearch.data.in_memory_ohlcv_data import InMemoryOHLCVData
from deepalpharesearch.strategy.utils import get_strategy

logger = logging.getLogger(__name__)


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self, experiment_id: str = None, trial_id: str = None, **kwargs):

        # Deepcopy avoid overwriting the global config as it might be used by other backtesters
        self.backtesting_config = copy.deepcopy(BACKTESTING_CONFIG)
        self.general_config = copy.deepcopy(CONFIG)  # Refactor this once I rework on the configs

        self.strategy_parameters = self.backtesting_config.get('strategy_parameters', {})
        for parameter_name, parameter_value in kwargs.items():
            self.strategy_parameters[parameter_name] = parameter_value

        self.start_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["end"])

        self.candle_interval = self.general_config["download_data"]["candle_interval"]

        self.base_currency = self.backtesting_config["base_currency"]

        self.strategy = get_strategy(self.backtesting_config)(
            exchanges=self.backtesting_config.get('trading').get('exchanges'),
            pairs=self.backtesting_config.get('trading').get('pairs'),  
            **self.strategy_parameters
        )

        self.ohlcv_data_handler = OHLCVDataHandler()
        self.complete_ohlcv_data: InMemoryOHLCVData = self.load_data()

        self.wallet = Wallet(
            exchanges=self.backtesting_config.get('trading').get('exchanges'),
            pairs=self.backtesting_config.get('trading').get('pairs'),
            initial_balances=self.backtesting_config.get('initial_investment'),
        )

        self.orderbook = Orderbook()
        self.engine = TradingEngine(orderbook=self.orderbook, wallet=self.wallet)

        self.refresh_rate = self.backtesting_config["granularity"]["refresh_rate"]

        self.performance = Performance(
            initial_investment=self.wallet.get_total_value(market_prices=self.complete_ohlcv_data.get_market_prices())
        )

        self.experiment_data_handler = ExperimentDataHandler()
        self.experiment_id = experiment_id if experiment_id else 'unreferenced_experiment'
        self.trial_id = trial_id if trial_id else uuid.uuid4().hex


    def load_data(self) -> InMemoryOHLCVData:

        if not self.ohlcv_data_handler.data_is_available(
                exchanges=self.strategy.exchanges,
                pairs=self.strategy.pairs,
                start_ts=self.start_ts,
                end_ts=self.end_ts,
                candle_interval=self.candle_interval
            ):
            data_downloader = DataDownloader(config=self.general_config)
            data_downloader.run()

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
            strategy_name=self.strategy.name,
            experiment_id=self.experiment_id,
            trial_id=self.trial_id,
            performance=self.performance,
        )

    def run(self) -> None:
        logger.info("Starting backtesting...")
        try:
            for i in range(1, self.backtesting_config["general"]["max_number_of_backtesting_cycles"]):

                logger.debug(f"Backtesting iteration number : {i}")

                current_timestamp = self.start_ts + i*self.refresh_rate

                masked_ohlcv_data = self.complete_ohlcv_data.mask(
                    timestamp_to=current_timestamp
                    )
                
                new_orders = self.strategy.run(data=masked_ohlcv_data, timestamp=current_timestamp)

                # TODO avoid this loop by adding a method to add multiple orders at once
                for new_order in new_orders:
                    self.orderbook.add_order(new_order)

                self.engine.execute_and_clear_orderbook()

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
        