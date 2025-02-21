
from deepalpharesearch.utils import iso8601_to_unix
from deepalpharesearch.backtesting.config import BACKTESTING_CONFIG
from deepalpharesearch.trading.wallet import Wallet
from deepalpharesearch.config import CONFIG
from deepalpharesearch.data.data_handler import DataHandler
from deepalpharesearch.data.types import InMemoryOHLCVData
from deepalpharesearch.strategy.utils import get_strategy


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self):

        # TODO: overwrite config file values with command line arguments
        self.backtesting_config = BACKTESTING_CONFIG
        self.config = CONFIG

        self.data_handler = DataHandler(self.config)
        self.ohlcv_data: InMemoryOHLCVData = None

        self._strategy_class = get_strategy(self.backtesting_config)
        self.strategy = self._strategy_class()

        # TODO : remove this hardcoded binance value
        self.wallet = Wallet(exchange='binance', initial_balances=self.backtesting_config["initial_investment"])

        self.start_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["end"])

        self.roi = None

        self._init_strategy()

    def _init_strategy(self):
        self.ohlcv_data = self.data_handler.load_ohlcv_data(
            exchanges=self.strategy.exchanges,
            pairs=self.strategy.pairs,
            start_ts=self.start_ts,
            end_ts=self.end_ts            
        )


    def run(self):
        for i in range(self.ohlcv_data['binance']['BTC/USDT'].shape[0]):
            self.strategy.update_context(self.ohlcv_data['binance']['BTC/USDT'].iloc[i:i+5])
            self.strategy.update_targets()