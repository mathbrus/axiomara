"""Scenario definitions and registry for integration tests."""

from enum import Enum


class TestScenario(str, Enum):
    """Test scenarios for integration tests."""

    UPTREND = "uptrend"  # Steady upward price movement
    DOWNTREND = "downtrend"  # Steady downward price movement
    FLAT_TREND = "flat_trend"  # No significant price movement
    NOISY_TREND = "noisy_trend"  # Volatile price with random fluctuations
    # Add more scenarios as needed


def get_all_scenarios() -> list[TestScenario]:
    """Return list of all available test scenarios."""
    return list(TestScenario)
