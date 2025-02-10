from typing import List

from deepalphalogic.backtesting.config import CONFIG
from deepalphalogic.backtesting.wallet import Wallet
from deepalphalogic.strategy import Strategy


class Backtester:
    """
    Backtester class that runs the backtest for a given strategy and data.
    """
    def __init__(self, strategy_name: str):

        # TODO: overwrite config file values with command line arguments
        self.config = CONFIG

        self.strategy = Strategy().load(strategy_name)
        self.wallet = Wallet(balances=self.config["initial_investment"])
        self.start_ts = self.config["start_ts"]
        self.end_ts = self.config["end_ts"]

        self.data = self._load_data(self.start_ts, self.end_ts)
        self.roi = None

    def _load_data(self, data):
        pass

    def run(self):
        self.results = self.strategy.run(self.data, self.initial_capital)
        return self.results