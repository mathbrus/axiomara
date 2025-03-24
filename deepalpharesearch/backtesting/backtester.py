import logging

from deepalpharesearch.utils import iso8601_to_unix
from deepalpharesearch.backtesting.config import BACKTESTING_CONFIG
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.config import CONFIG
from deepalpharesearch.data.data_handler import DataHandler
from deepalpharesearch.data.types import InMemoryOHLCVData
from deepalpharesearch.strategy.utils import get_strategy

logger = logging.getLogger(__name__)


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self):

        # TODO: overwrite config file values with command line arguments
        self.backtesting_config = BACKTESTING_CONFIG
        self.config = CONFIG

        self.start_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["end"])

        self.strategy = get_strategy(self.backtesting_config)(strategy_config=self.backtesting_config)

        self.data_handler = DataHandler(self.config)
        self.complete_ohlcv_data: InMemoryOHLCVData = self.load_data()

        # For now supporting just one exchange
        self.wallet = Wallet(
            exchange=self.strategy.exchanges[0],
            initial_balances=self.strategy.initial_investment
        )

        self.refresh_rate = self.backtesting_config["granularity"]["refresh_rate"]

        self.roi = None


    def load_data(self):

        # TODO : Add a verification to check if we have the required data, and if not, download it

        # Load the ohlcv data into memory
        data = self.data_handler.load_ohlcv_data(
            exchanges=self.strategy.exchanges,
            pairs=self.strategy.pairs,
            start_ts=self.start_ts,
            end_ts=self.end_ts            
        )

        # TODO Recheck if we now have the required data

        return data


    def run(self):
        logger.info("Starting backtesting...")
        try:
            for i in range(1, self.backtesting_config["general"]["max_number_of_backtesting_cycles"]):

                logger.debug(f"Backtesting iteration number : {i}")

                start_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["start"])
                current_timestamp = start_ts + i*self.refresh_rate

                masked_ohlcv_data = self.complete_ohlcv_data.mask(
                    timestamp_to=current_timestamp
                    )
                                                
                self.strategy.update_context(masked_ohlcv_data)
                self.strategy.update_targets()
                self.strategy.identify_candidate_orders(timestamp=current_timestamp)
                self.strategy.select_new_orders()
                self.strategy.execute_orderbook()

            logger.info("Backtesting completed with the following condition : reached maximum number of backtesting cycles.")
                
        except IndexError:
            logger.info("Backtesting completed with the following condition : reached end of dataset.")
            