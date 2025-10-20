import numpy as np
import pandas as pd

from deepalpharesearch.utils import int_timestamp_to_datetime


class Performance:
    """Tracks and analyzes trading performance metrics.

    This class handles the collection and analysis of various performance
    metrics during trading operations, including ROI, net profit, and
    portfolio value over time.

    Attributes
    ----------
        initial_investment: The initial investment amount.
        roi: List of return on investment values over time.
        net_profit: List of net profit values over time,
            only relevant if not benchmark.
        portfolio_value: List of portfolio values over time,
            only relevant if not benchmark.
        timestamps: List of timestamps in milliseconds for each measurement.
        total_fees_paid: List of total fees paid over time.

    """

    def __init__(
        self,
        initial_investment: float,
    ):
        """Initialize the performance tracker.

        Args:
        ----
            initial_investment: The initial investment amount.

        Note:
        ----
            All performance metrics are initialized with their starting values
            based on the initial investment.

        """
        self.initial_investment = initial_investment
        self.roi = [0.0]
        self.timestamps = [0]
        self.net_profit = [0.0]
        self.portfolio_value = [initial_investment]
        self.total_fees_paid = [0.0]

    def add_snapshot(
        self,
        portfolio_value: float,
        timestamp: int,
        total_fees_paid: float = 0.0,
    ) -> None:
        """Add a snapshot of the performance at a given timestamp.

        This method updates all performance metrics based on the current
        portfolio value, total fees paid and timestamp.

        Args:
        ----
            portfolio_value: The current portfolio value.
            timestamp: The timestamp in milliseconds.
            total_fees_paid: The total fees paid. Defaults to 0.0.

        Note:
        ----
            ROI and net profit are automatically calculated based on the
            initial investment and current portfolio value.

        """
        self.portfolio_value.append(portfolio_value)
        self.roi.append(
            (portfolio_value - self.initial_investment) / self.initial_investment
        )
        self.net_profit.append(portfolio_value - self.initial_investment)
        self.total_fees_paid.append(total_fees_paid)
        self.timestamps.append(timestamp)

    def to_dataframe(self) -> pd.DataFrame:
        """Convert the performance data to a pandas DataFrame.

        This method ensures data compatibility with PostgreSQL's constraints:
        - Timestamps are converted to datetime objects
        - ROI is rounded to 6 decimal places
        - Total fees paid are rounded to 2 decimal places
        - Portfolio value and net profit are rounded to 2 decimal places

        Returns
        -------
            DataFrame containing timestamped performance metrics
            with columns:
                - timestamp: Datetime objects
                - portfolio_value: Float values rounded to 2 decimals
                - roi: Float values rounded to 6 decimals
                - net_profit: Float values rounded to 2 decimals
                - total_fees_paid: Float values rounded to 2 decimals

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
                "roi": np.round(self.roi, 6),
                "net_profit": np.round(self.net_profit, 2),
                "total_fees_paid": np.round(self.total_fees_paid, 2),
            }
        )

        return df
