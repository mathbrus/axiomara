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
        self.strategy = Strategy().load(strategy_name)
        self.wallet = Wallet(initial_balances=self.config["initial_investment"])
        self.start_ts = iso8601_to_unix(self.config["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.config["timeframe"]["end"])

        self.roi = None

    def _load_data(self, start_ts, end_ts):
        pass

    def run(self):
        pass