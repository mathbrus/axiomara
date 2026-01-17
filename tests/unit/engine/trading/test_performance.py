"""Unit tests for the performance module."""

import pandas as pd
import numpy as np
from unittest.mock import patch

from deepalpharesearch.trading.performance import BenchmarkPerformance, TrialPerformance


class TestBenchmarkPerformance:
    """Test cases for BenchmarkPerformance class."""

    def test_add_snapshot_positive_roi(self):
        """Test adding a snapshot with positive ROI."""
        # Arrange
        initial_timestamp = 1234567880
        performance = BenchmarkPerformance(
            initial_investment=10000.0, initial_timestamp=initial_timestamp
        )
        portfolio_value = 12000.0
        timestamp = 1234567890

        # Act
        performance.add_snapshot(portfolio_value=portfolio_value, timestamp=timestamp)

        # Assert
        assert len(performance.portfolio_value) == 2
        assert performance.portfolio_value[-1] == portfolio_value
        assert performance.roi[-1] == 0.2  # (12000 - 10000) / 10000
        assert performance.net_profit[-1] == 2000.0  # 12000 - 10000
        assert performance.timestamps[-1] == timestamp

    def test_add_snapshot_negative_roi(self):
        """Test adding a snapshot with negative ROI."""
        # Arrange
        initial_timestamp = 1234567880
        performance = BenchmarkPerformance(
            initial_investment=10000.0, initial_timestamp=initial_timestamp
        )
        portfolio_value = 8000.0
        timestamp = 1234567890

        # Act
        performance.add_snapshot(portfolio_value=portfolio_value, timestamp=timestamp)

        # Assert
        assert performance.roi[-1] == -0.2  # (8000 - 10000) / 10000
        assert performance.net_profit[-1] == -2000.0  # 8000 - 10000
        assert performance.timestamps[-1] == timestamp

    def test_add_multiple_snapshots(self):
        """Test adding multiple snapshots."""
        # Arrange
        performance = BenchmarkPerformance(
            initial_investment=10000.0, initial_timestamp=0
        )

        # Act
        performance.add_snapshot(portfolio_value=11000.0, timestamp=1000)
        performance.add_snapshot(portfolio_value=12000.0, timestamp=2000)
        performance.add_snapshot(portfolio_value=9500.0, timestamp=3000)

        # Assert
        assert len(performance.portfolio_value) == 4  # Initial + 3 snapshots
        assert len(performance.roi) == 4
        assert len(performance.net_profit) == 4
        assert len(performance.timestamps) == 4

        # Check specific values
        assert performance.roi[1] == 0.1  # First snapshot
        assert performance.roi[2] == 0.2  # Second snapshot
        assert performance.roi[3] == -0.05  # Third snapshot

    @patch("deepalpharesearch.trading.performance.int_timestamp_to_datetime")
    def test_to_dataframe_method(self, mock_timestamp_converter):
        """Test the to_dataframe method."""
        # Arrange
        mock_timestamp_converter.side_effect = [
            pd.Timestamp("2023-01-01"),
            pd.Timestamp("2023-01-02"),
        ]

        performance = BenchmarkPerformance(
            initial_investment=10000.0, initial_timestamp=0
        )
        performance.add_snapshot(portfolio_value=12345.67, timestamp=1000)

        # Act
        df = performance.to_dataframe()

        # Assert
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2  # Initial + 1 snapshot
        assert list(df.columns) == [
            "timestamp",
            "portfolio_value",
            "roi",
            "net_profit",
        ]

        # Check data types and rounding
        assert df["portfolio_value"].dtype == np.float64
        assert df["roi"].dtype == np.float64
        assert df["net_profit"].dtype == np.float64

        # Check rounding
        assert df["portfolio_value"].iloc[0] == 10000.0
        assert df["portfolio_value"].iloc[1] == 12345.67
        assert df["roi"].iloc[1] == 0.234567  # Rounded to 6 decimals
        assert df["net_profit"].iloc[1] == 2345.67  # Rounded to 2 decimals

    def test_to_dataframe_empty_performance(self):
        """Test to_dataframe with only initial values."""
        # Arrange
        performance = BenchmarkPerformance(
            initial_investment=10000.0, initial_timestamp=0
        )

        # Act
        df = performance.to_dataframe()

        # Assert
        assert len(df) == 1
        assert df["portfolio_value"].iloc[0] == 10000.0
        assert df["roi"].iloc[0] == 0.0
        assert df["net_profit"].iloc[0] == 0.0

    def test_add_snapshot_with_large_numbers(self):
        """Test adding snapshot with large numbers."""
        # Arrange
        performance = BenchmarkPerformance(
            initial_investment=1000000.0, initial_timestamp=0
        )
        portfolio_value = 1500000.0

        # Act
        performance.add_snapshot(portfolio_value=portfolio_value, timestamp=1000)

        # Assert
        assert performance.roi[-1] == 0.5  # (1500000 - 1000000) / 1000000
        assert performance.net_profit[-1] == 500000.0


class TestTrialPerformance:
    """Test cases for TrialPerformance class."""

    def test_trial_performance_initialization(self):
        """Test that TrialPerformance initializes correctly."""
        # Arrange
        initial_investment = 10000.0

        # Act
        performance = TrialPerformance(initial_investment=initial_investment)

        # Assert
        assert performance.initial_investment == initial_investment

    def test_get_roi_positive(self):
        """Test get_roi method with positive return."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 12000.0

        # Act
        roi = performance.get_roi(portfolio_value)

        # Assert
        assert roi == 0.2  # (12000 - 10000) / 10000

    def test_get_roi_negative(self):
        """Test get_roi method with negative return."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 8000.0

        # Act
        roi = performance.get_roi(portfolio_value)

        # Assert
        assert roi == -0.2  # (8000 - 10000) / 10000

    def test_get_roi_zero(self):
        """Test get_roi method with zero return."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 10000.0

        # Act
        roi = performance.get_roi(portfolio_value)

        # Assert
        assert roi == 0.0

    def test_get_net_profit_positive(self):
        """Test get_net_profit method with positive profit."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 12000.0

        # Act
        net_profit = performance.get_net_profit(portfolio_value)

        # Assert
        assert net_profit == 2000.0  # 12000 - 10000

    def test_get_net_profit_negative(self):
        """Test get_net_profit method with negative profit."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 8000.0

        # Act
        net_profit = performance.get_net_profit(portfolio_value)

        # Assert
        assert net_profit == -2000.0  # 8000 - 10000

    def test_get_net_profit_zero(self):
        """Test get_net_profit method with zero profit."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 10000.0

        # Act
        net_profit = performance.get_net_profit(portfolio_value)

        # Assert
        assert net_profit == 0.0

    def test_get_roi_with_large_numbers(self):
        """Test get_roi method with large numbers."""
        # Arrange
        performance = TrialPerformance(initial_investment=1000000.0)
        portfolio_value = 1500000.0

        # Act
        roi = performance.get_roi(portfolio_value)

        # Assert
        assert roi == 0.5  # (1500000 - 1000000) / 1000000

    def test_get_net_profit_with_large_numbers(self):
        """Test get_net_profit method with large numbers."""
        # Arrange
        performance = TrialPerformance(initial_investment=1000000.0)
        portfolio_value = 1500000.0

        # Act
        net_profit = performance.get_net_profit(portfolio_value)

        # Assert
        assert net_profit == 500000.0  # 1500000 - 1000000

    def test_get_roi_with_decimal_precision(self):
        """Test get_roi method with decimal precision."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 12345.67

        # Act
        roi = performance.get_roi(portfolio_value)

        # Assert
        assert roi == 0.234567  # (12345.67 - 10000) / 10000

    def test_get_net_profit_with_decimal_precision(self):
        """Test get_net_profit method with decimal precision."""
        # Arrange
        performance = TrialPerformance(initial_investment=10000.0)
        portfolio_value = 12345.67

        # Act
        net_profit = performance.get_net_profit(portfolio_value)

        # Assert
        assert net_profit == 2345.67  # 12345.67 - 10000
