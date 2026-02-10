"""Strategy definitions and registry for integration tests."""

from enum import Enum

from tests.integration.data.strategies.simple_trend.config import (
    get_experiment_config as simple_trend_config,
)
from tests.integration.data.strategies.simple_trend.expected_results import (
    get_expected_results as simple_trend_expected,
)
from tests.integration.data.strategies.mean_reversion.config import (
    get_experiment_config as mean_reversion_config,
)
from tests.integration.data.strategies.mean_reversion.expected_results import (
    get_expected_results as mean_reversion_expected,
)
from tests.integration.data.strategies.momentum.config import (
    get_experiment_config as momentum_config,
)
from tests.integration.data.strategies.momentum.expected_results import (
    get_expected_results as momentum_expected,
)


class TestStrategy(str, Enum):
    """Test strategies for integration tests."""

    __test__ = False  # Tell pytest this is not a test class

    SIMPLE_TREND = "simple_trend"
    MEAN_REVERSION = "mean_reversion"
    MOMENTUM = "momentum"


STRATEGY_REGISTRY = {
    TestStrategy.SIMPLE_TREND: {
        "config": simple_trend_config,
        "expected_results": simple_trend_expected,
    },
    TestStrategy.MEAN_REVERSION: {
        "config": mean_reversion_config,
        "expected_results": mean_reversion_expected,
    },
    TestStrategy.MOMENTUM: {
        "config": momentum_config,
        "expected_results": momentum_expected,
    },
}
