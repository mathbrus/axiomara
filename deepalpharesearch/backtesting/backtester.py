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

        self.data_handler = DataHandler(self.config)
        self.complete_ohlcv_data: InMemoryOHLCVData = None

        self.start_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["end"])

        self._strategy_class = get_strategy(self.backtesting_config)
        self.strategy = self.init_strategy()

        # For now supporting just one exchange
        self.wallet = Wallet(
            exchange=self.strategy.exchanges[0],
            initial_balances=self.strategy.initial_investment
        )

        self.act_every_x_candles = self.backtesting_config["granularity"]["act_every_x_candles"]

        self.roi = None


    def init_strategy(self):

        self.strategy = self._strategy_class(strategy_config=self.backtesting_config)

        # Todo : Add a verification to check if we have the required data, and if not, download it

        # Load the ohlcv data into memory
        self.complete_ohlcv_data = self.data_handler.load_ohlcv_data(
            exchanges=self.strategy.exchanges,
            pairs=self.strategy.pairs,
            start_ts=self.start_ts,
            end_ts=self.end_ts            
        )

        # Recheck if we now have the required data
        # TODO

        return self.strategy


    def run(self):
        logger.info("Starting backtesting...")
        try:
            for i in range(0, self.backtesting_config["general"]["max_number_of_backtesting_cycles"]):

                logger.debug(f"Backtesting iteration number : {i}")

                masked_ohlcv_data = self.complete_ohlcv_data.mask(
                    index_to=i*self.act_every_x_candles
                    )
                                
                self.strategy.update_context(masked_ohlcv_data)
                self.strategy.update_targets()
                _ = self.strategy.update_orderbook()
                
        except IndexError:
            logger.info("Backtesting completed with the following condition : reached end of dataset.")
        else:
            logger.info("Backtesting completed with the following condition : reached maximum number of iterations.")
            