"""Unit tests for the performance module."""

import pandas as pd
import numpy as np
from unittest.mock import patch

from deepalpharesearch.trading.performance import Performance


class TestPerformance:
    """Test cases for Performance class."""

    def test_performance_initialization(self):
        """Test that Performance initializes correctly."""
        # Arrange
        initial_investment = 10000.0
        initial_timestamp = 1234567890

        # Act
        performance = Performance(
            initial_investment=initial_investment, initial_timestamp=initial_timestamp
        )

        # Assert
        assert performance.initial_investment == initial_investment
        assert performance.is_benchmark is False
        assert performance.roi == [0.0]
        assert performance.timestamps == [initial_timestamp]
        assert performance.net_profit == [0.0]
        assert performance.portfolio_value == [initial_investment]
        assert performance.total_fees_paid == [0.0]

    def test_performance_initialization_benchmark(self):
        """Test that Performance initializes correctly for benchmark."""
        # Arrange
        initial_investment = 1.0
        initial_timestamp = 1234567890

        # Act
        performance = Performance(
            initial_investment=initial_investment,
            initial_timestamp=initial_timestamp,
            is_benchmark=True,
        )

        # Assert
        assert performance.initial_investment == initial_investment
        assert performance.is_benchmark is True
        assert performance.roi == [0.0]
        assert performance.timestamps == [initial_timestamp]
        assert performance.net_profit == [0.0]
        assert performance.portfolio_value == [initial_investment]
        assert performance.total_fees_paid == [0.0]

    def test_performance_initialization_default_timestamp(self):
        """Test that Performance uses default timestamp when not provided."""
        # Arrange
        initial_investment = 5000.0
        default_timestamp = 0

        # Act
        performance = Performance(initial_investment=initial_investment)

        # Assert
        assert performance.initial_investment == initial_investment
        assert performance.timestamps == [default_timestamp]
        assert performance.portfolio_value == [initial_investment]

    def test_add_snapshot_positive_roi(self):
        """Test adding a snapshot with positive ROI."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        portfolio_value = 12000.0
        timestamp = 1234567890
        total_fees_paid = 50.0

        # Act
        performance.add_snapshot(
            portfolio_value=portfolio_value,
            timestamp=timestamp,
            total_fees_paid=total_fees_paid,
        )

        # Assert
        assert len(performance.portfolio_value) == 2
        assert performance.portfolio_value[-1] == portfolio_value
        assert performance.roi[-1] == 0.2  # (12000 - 10000) / 10000
        assert performance.net_profit[-1] == 2000.0  # 12000 - 10000
        assert performance.total_fees_paid[-1] == total_fees_paid
        assert performance.timestamps[-1] == timestamp

    def test_add_snapshot_negative_roi(self):
        """Test adding a snapshot with negative ROI."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        portfolio_value = 8000.0
        timestamp = 1234567890
        total_fees_paid = 30.0

        # Act
        performance.add_snapshot(
            portfolio_value=portfolio_value,
            timestamp=timestamp,
            total_fees_paid=total_fees_paid,
        )

        # Assert
        assert performance.roi[-1] == -0.2  # (8000 - 10000) / 10000
        assert performance.net_profit[-1] == -2000.0  # 8000 - 10000
        assert performance.total_fees_paid[-1] == total_fees_paid

    def test_add_snapshot_zero_fees(self):
        """Test adding a snapshot with zero fees."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        portfolio_value = 11000.0
        timestamp = 1234567890

        # Act
        performance.add_snapshot(portfolio_value=portfolio_value, timestamp=timestamp)

        # Assert
        assert performance.total_fees_paid[-1] == 0.0
        assert performance.roi[-1] == 0.1  # (11000 - 10000) / 10000

    def test_add_multiple_snapshots(self):
        """Test adding multiple snapshots."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)

        # Act
        performance.add_snapshot(
            portfolio_value=11000.0, timestamp=1000, total_fees_paid=10.0
        )
        performance.add_snapshot(
            portfolio_value=12000.0, timestamp=2000, total_fees_paid=25.0
        )
        performance.add_snapshot(
            portfolio_value=9500.0, timestamp=3000, total_fees_paid=40.0
        )

        # Assert
        assert len(performance.portfolio_value) == 4  # Initial + 3 snapshots
        assert len(performance.roi) == 4
        assert len(performance.net_profit) == 4
        assert len(performance.total_fees_paid) == 4
        assert len(performance.timestamps) == 4

        # Check specific values
        assert performance.roi[1] == 0.1  # First snapshot
        assert performance.roi[2] == 0.2  # Second snapshot
        assert performance.roi[3] == -0.05  # Third snapshot

    def test_summary_method(self):
        """Test the summary method."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        performance.add_snapshot(
            portfolio_value=12000.0, timestamp=1000, total_fees_paid=50.0
        )

        # Act
        summary = performance.summary()

        # Assert
        assert summary["initial_investment"] == 10000.0
        assert summary["portfolio_value"] == 12000.0
        assert summary["roi"] == "20.0%"  # 0.2 * 100
        assert summary["net_profit"] == 2000.0

    def test_summary_method_negative_roi(self):
        """Test the summary method with negative ROI."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        performance.add_snapshot(
            portfolio_value=8000.0, timestamp=1000, total_fees_paid=30.0
        )

        # Act
        summary = performance.summary()

        # Assert
        assert summary["roi"] == "-20.0%"  # -0.2 * 100
        assert summary["net_profit"] == -2000.0

    def test_summary_method_rounding(self):
        """Test the summary method with rounding."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        performance.add_snapshot(
            portfolio_value=12345.67, timestamp=1000, total_fees_paid=12.34
        )

        # Act
        summary = performance.summary()

        # Assert
        assert summary["roi"] == "23.4567%"  # Rounded to 6 decimal places
        assert summary["net_profit"] == 2345.67

    @patch("deepalpharesearch.trading.performance.int_timestamp_to_datetime")
    def test_to_dataframe_method(self, mock_timestamp_converter):
        """Test the to_dataframe method."""
        # Arrange
        mock_timestamp_converter.side_effect = [
            pd.Timestamp("2023-01-01"),
            pd.Timestamp("2023-01-02"),
        ]

        performance = Performance(initial_investment=10000.0, initial_timestamp=0)
        performance.add_snapshot(
            portfolio_value=12345.67, timestamp=1000, total_fees_paid=12.34
        )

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
            "total_fees_paid",
        ]

        # Check data types and rounding
        assert df["portfolio_value"].dtype == np.float64
        assert df["roi"].dtype == np.float64
        assert df["net_profit"].dtype == np.float64
        assert df["total_fees_paid"].dtype == np.float64

        # Check rounding
        assert df["portfolio_value"].iloc[0] == 10000.0
        assert df["portfolio_value"].iloc[1] == 12345.67
        assert df["roi"].iloc[1] == 0.234567  # Rounded to 6 decimals
        assert df["total_fees_paid"].iloc[1] == 12.34  # Rounded to 2 decimals

    def test_to_dataframe_empty_performance(self):
        """Test to_dataframe with only initial values."""
        # Arrange
        performance = Performance(initial_investment=10000.0, initial_timestamp=0)

        # Act
        df = performance.to_dataframe()

        # Assert
        assert len(df) == 1
        assert df["portfolio_value"].iloc[0] == 10000.0
        assert df["roi"].iloc[0] == 0.0
        assert df["net_profit"].iloc[0] == 0.0
        assert df["total_fees_paid"].iloc[0] == 0.0

    def test_performance_with_benchmark_flag(self):
        """Test performance tracking with benchmark flag."""
        # Arrange
        performance = Performance(
            initial_investment=1.0, initial_timestamp=0, is_benchmark=True
        )

        # Act
        performance.add_snapshot(portfolio_value=1.1, timestamp=1000)

        # Assert
        assert performance.is_benchmark is True
        assert performance.roi[-1] == 0.1  # (1.1 - 1.0) / 1.0
        assert performance.net_profit[-1] == 0.1  # 1.1 - 1.0

    def test_add_snapshot_with_large_numbers(self):
        """Test adding snapshot with large numbers."""
        # Arrange
        performance = Performance(initial_investment=1000000.0, initial_timestamp=0)
        portfolio_value = 1500000.0
        total_fees_paid = 1000.0

        # Act
        performance.add_snapshot(
            portfolio_value=portfolio_value,
            timestamp=1000,
            total_fees_paid=total_fees_paid,
        )

        # Assert
        assert performance.roi[-1] == 0.5  # (1500000 - 1000000) / 1000000
        assert performance.net_profit[-1] == 500000.0
        assert performance.total_fees_paid[-1] == 1000.0
