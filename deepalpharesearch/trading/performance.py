from typing import Dict

import pandas as pd

class Performance:
    def __init__(self, initial_investment: float, initial_timestamp: int = 0):
        self.initial_investment = initial_investment
        self.roi = [0.0]
        self.net_profit = [0.0]
        self.portfolio_value = [initial_investment]
        self.timestamps = [initial_timestamp]

    def add_snapshot(self, portfolio_value: float, timestamp: int) -> None:
        """
        Adds a snapshot of the performance at a given timestamp.
        """
        self.portfolio_value.append(portfolio_value)
        self.roi.append((portfolio_value - self.initial_investment) / self.initial_investment)
        self.net_profit.append(portfolio_value - self.initial_investment)
        self.timestamps.append(timestamp)

    def summary(self) -> Dict[str, float]:
        """
        Returns a summary of the performance.
        """
        return {
            'initial_investment': self.initial_investment,
            'portfolio_value': self.portfolio_value[-1],
            'roi': self.roi[-1],
            'net_profit': self.net_profit[-1],
        }
    
    def to_dataframe(self) -> pd.DataFrame:
        """
        Converts the performance data to a pandas DataFrame.
        """
        return pd.DataFrame({
            'timestamp': self.timestamps,
            'portfolio_value': self.portfolio_value,
            'roi': self.roi,
            'net_profit': self.net_profit
        })