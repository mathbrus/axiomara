from typing import Dict, Any
import pandas as pd
import numpy as np
from utils import int_timestamp_to_datetime


class Performance:
    """Tracks and analyzes trading performance metrics.

    This class handles the collection and analysis of various performance
    metrics during trading operations.
    """

    def __init__(self, initial_investment: float, initial_timestamp: int = 0):
        """Initialize the performance tracker.

        Args:
        ----
            initial_investment: The initial investment amount.
            initial_timestamp: The initial timestamp in milliseconds.

        """
        self.initial_investment = initial_investment
        self.roi = [0.0]
        self.net_profit = [0.0]
        self.portfolio_value = [initial_investment]
        self.timestamps = [initial_timestamp]

    def add_snapshot(self, portfolio_value: float, timestamp: int) -> None:
        """Add a snapshot of the performance at a given timestamp.

        Args:
        ----
            portfolio_value: The current portfolio value.
            timestamp: The timestamp in milliseconds.

        """
        self.portfolio_value.append(portfolio_value)
        self.roi.append(
            (portfolio_value - self.initial_investment) / self.initial_investment
        )
        self.net_profit.append(portfolio_value - self.initial_investment)
        self.timestamps.append(timestamp)

    def summary(self) -> Dict[str, Any]:
        """Get a summary of the trading performance.

        Returns
        -------
            Dictionary containing performance metrics including returns,
            drawdowns, and other relevant statistics.

        """
        return {
            "initial_investment": float(self.initial_investment),
            "portfolio_value": float(self.portfolio_value[-1]),
            "roi": f"{round(float(self.roi[-1]), 6) * 100}%",
            "net_profit": float(self.net_profit[-1]),
        }

    def to_dataframe(self) -> pd.DataFrame:
        """Converts the performance data to a pandas DataFrame.
        Ensures data compatibility with PostgreSQL's constraints:
        - Timestamps are converted to datetime objects.
        - ROI is rounded to 6 decimal places.
        - Portfolio value and net profit are rounded to 2 decimal places.

        Returns
        -------
            DataFrame containing timestamped performance metrics.

        """
        # Convert millisecond timestamps to datetime objects
        timestamps = [int_timestamp_to_datetime(ts) for ts in self.timestamps]

        # Validate and round values to ensure compatibility
        df = pd.DataFrame(
            {
                "timestamp": timestamps,
                "portfolio_value": np.round(
                    self.portfolio_value, 2
                ),  # Round to 2 decimal places
                "roi": np.round(self.roi, 6),  # Round to 6 decimal places
                "net_profit": np.round(self.net_profit, 2),  # Round to 2 decimal places
            }
        )

        return df
