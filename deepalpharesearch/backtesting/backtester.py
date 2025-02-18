from deepalpharesearch.utils import iso8601_to_unix
from deepalpharesearch.backtesting.config import BACKTESTING_CONFIG
from deepalpharesearch.backtesting.wallet import Wallet
from deepalpharesearch.config import CONFIG
from deepalpharesearch.data.data_handler import DataHandler
from deepalpharesearch.strategy import Strategy


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self, strategy_name: str):

        # TODO: overwrite config file values with command line arguments
        self.backtesting_config = BACKTESTING_CONFIG
        self.config = CONFIG

        self.data_handler = DataHandler()
        self.strategy = Strategy(strategy_name)
        self.wallet = Wallet(initial_balances=self.backtesting_config["initial_investment"])
        self.start_ts = iso8601_to_unix(self.cobacktesting_confignfig["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.backtesting_config["timeframe"]["end"])

        self.ohlcv_data = {}
        self.roi = None

    def _load_data(self):
        for exchange in self.strategy.exchanges:
            self.ohlcv_data[exchange] = {}
            for pair in self.strategy.pairs:
                self.ohlcv_data[exchange][pair] = self.data_handler.load_ohlcv_from_file(
                    exchange=exchange,
                    pair=pair, 
                    start_ts=self.start_ts,
                    end_ts=self.end_ts
                    )
                

    def run(self):
        self._load_data()
