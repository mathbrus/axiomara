import pytest
import pandas as pd
import numpy as np

from deepalpharesearch.trading.performance import Performance
from deepalpharesearch.utils import int_timestamp_to_datetime


@pytest.fixture
def empty_performance():
    """
    Performance tracker with initial investment of 10000.
    """
    return Performance(initial_investment=10000.0, initial_timestamp=1000)


@pytest.fixture
def sample_performance():
    """
    Performance tracker with some sample data.
    """
    perf = Performance(initial_investment=10000.0, initial_timestamp=1000)

    # Add some snapshots
    perf.add_snapshot(portfolio_value=10500.0, timestamp=1100)  # +5% ROI
    perf.add_snapshot(portfolio_value=10800.0, timestamp=1200)  # +8% ROI
    perf.add_snapshot(portfolio_value=9800.0, timestamp=1300)  # -2% ROI

    return perf


def test_performance_initialization(empty_performance):
    """
    Test performance tracker initialization.
    """
    assert empty_performance.initial_investment == 10000.0
    assert empty_performance.roi == [0.0]
    assert empty_performance.net_profit == [0.0]
    assert empty_performance.portfolio_value == [10000.0]
    assert empty_performance.timestamps == [1000]


def test_add_single_snapshot(empty_performance):
    """
    Test adding a single snapshot.
    """
    empty_performance.add_snapshot(portfolio_value=11000.0, timestamp=1100)

    assert len(empty_performance.portfolio_value) == 2
    assert empty_performance.portfolio_value[-1] == 11000.0
    assert empty_performance.timestamps[-1] == 1100
    assert empty_performance.roi[-1] == 0.1  # 10% increase
    assert empty_performance.net_profit[-1] == 1000.0


def test_add_multiple_snapshots(sample_performance):
    """
    Test multiple snapshots were added correctly.
    """
    # Check lengths
    assert len(sample_performance.portfolio_value) == 4  # Initial + 3 snapshots
    assert len(sample_performance.timestamps) == 4
    assert len(sample_performance.roi) == 4
    assert len(sample_performance.net_profit) == 4

    # Check values
    assert sample_performance.portfolio_value == [10000.0, 10500.0, 10800.0, 9800.0]
    assert sample_performance.timestamps == [1000, 1100, 1200, 1300]

    # Check ROI calculations (with small floating point tolerance)
    expected_roi = [0.0, 0.05, 0.08, -0.02]
    assert np.allclose(sample_performance.roi, expected_roi)

    # Check net profit calculations
    expected_profit = [0.0, 500.0, 800.0, -200.0]
    assert sample_performance.net_profit == expected_profit


def test_performance_summary(sample_performance):
    """
    Test performance summary generation.
    """
    summary = sample_performance.summary()

    assert isinstance(summary, dict)
    assert summary["initial_investment"] == 10000.0
    assert summary["portfolio_value"] == 9800.0
    assert summary["roi"] == "-2.0%"
    assert summary["net_profit"] == -200.0


def test_to_dataframe(sample_performance):
    """
    Test conversion to DataFrame.
    """
    df = sample_performance.to_dataframe()

    # Check DataFrame properties
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 4
    assert list(df.columns) == ["timestamp", "portfolio_value", "roi", "net_profit"]

    # Check DataFrame values
    expected_timestamps = [
        int_timestamp_to_datetime(ts) for ts in [1000, 1100, 1200, 1300]
    ]
    assert df["timestamp"].tolist() == expected_timestamps
    assert df["portfolio_value"].tolist() == [10000.0, 10500.0, 10800.0, 9800.0]
    assert np.allclose(df["roi"].tolist(), [0.0, 0.05, 0.08, -0.02])
    assert df["net_profit"].tolist() == [0.0, 500.0, 800.0, -200.0]


def test_edge_cases():
    """
    Test edge cases and potential error conditions.
    """
    # Test with zero initial investment
    perf = Performance(initial_investment=0.0, initial_timestamp=0)
    with pytest.raises(ZeroDivisionError):
        perf.add_snapshot(portfolio_value=100.0, timestamp=100)

    # Test with negative portfolio value
    perf = Performance(initial_investment=1000.0, initial_timestamp=0)
    perf.add_snapshot(portfolio_value=-500.0, timestamp=100)
    assert perf.roi[-1] == -1.5  # -150% ROI

    # Test with same timestamp
    perf = Performance(initial_investment=1000.0, initial_timestamp=100)
    perf.add_snapshot(portfolio_value=1100.0, timestamp=100)
    assert len(perf.timestamps) == 2
    assert perf.timestamps == [100, 100]


def test_floating_point_precision(empty_performance):
    """
    Test handling of floating point precision.
    """
    # Test with small changes
    empty_performance.add_snapshot(portfolio_value=10000.1, timestamp=1100)
    summary = empty_performance.summary()
    assert summary["roi"] == "0.001%"

    # Test with large numbers
    empty_performance.add_snapshot(portfolio_value=1000000.0, timestamp=1200)
    summary = empty_performance.summary()
    assert float(summary["roi"].rstrip("%")) == 9900.0  # 9900% increase


def test_summary_formatting(empty_performance):
    """
    Test summary formatting.
    """
    # Test positive ROI
    empty_performance.add_snapshot(portfolio_value=11000.0, timestamp=1100)
    summary = empty_performance.summary()
    assert summary["roi"] == "10.0%"

    # Test negative ROI
    empty_performance.add_snapshot(portfolio_value=9000.0, timestamp=1200)
    summary = empty_performance.summary()
    assert summary["roi"] == "-10.0%"

    # Test zero ROI
    empty_performance.add_snapshot(portfolio_value=10000.0, timestamp=1300)
    summary = empty_performance.summary()
    assert summary["roi"] == "0.0%"
