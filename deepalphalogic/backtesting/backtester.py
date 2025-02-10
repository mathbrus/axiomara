from deepalphalogic.utils import iso8601_to_unix
from deepalphalogic.backtesting.config import BACKTESTING_CONFIG
from deepalphalogic.backtesting.wallet import Wallet
from deepalphalogic.strategy import Strategy


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self, strategy_name: str):

        # TODO: overwrite config file values with command line arguments
        self.config = BACKTESTING_CONFIG

        self.strategy = Strategy().load(strategy_name)
        self.wallet = Wallet(initial_balances=self.config["initial_investment"])
        self.start_ts = iso8601_to_unix(self.config["timeframe"]["start"])
        self.end_ts = iso8601_to_unix(self.config["timeframe"]["end"])

        self.data = self._load_data(self.start_ts, self.end_ts)
        self.roi = None

    def _load_data(self, start_ts, end_ts):
        pass

    def run(self):
        pass