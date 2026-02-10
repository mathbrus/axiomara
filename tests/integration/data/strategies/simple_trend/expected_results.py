"""Hardcoded expected results per scenario for the SimpleTrendStrategy.

"""

from tests.integration.data.scenarios import TestScenario


def get_expected_results(scenario: TestScenario) -> dict:
    """Return expected results for the specified scenario.

    All values must be explicitly defined (see Key Concepts).

    Args:
        scenario: The test scenario to get expected results for.

    Returns:
        Dictionary containing expected metrics:
        - final_portfolio_value: Final portfolio value (float or None)
        - final_roi: Final ROI percentage (float or None)
        - final_net_profit: Final net profit (float or None)
        - total_filled_orders: Total number of filled orders (int or None)
        - total_completed_transfers: Total number of completed transfers (int or None)
        - total_fees_paid: Total fees paid (float or None)

    """
    scenario_results = {
        TestScenario.UPTREND: {
            "final_portfolio_value": 100931.6009682457,
            "final_roi": 0.0093160097,
            "final_net_profit": 931.6009682457,
            "total_filled_orders": 11,
            "total_completed_transfers": 0,
            "total_fees_paid": 60.0428953098,
        },
        TestScenario.DOWNTREND: {
            "final_portfolio_value": 99136.9140755181,
            "final_roi": -0.0086308592,
            "final_net_profit": -863.0859244819,
            "total_filled_orders": 11,
            "total_completed_transfers": 0,
            "total_fees_paid": 59.9530918235,
        },
        TestScenario.FLAT_TREND: {
            "final_portfolio_value": 99938.8067455753,
            "final_roi": -0.0006119325,
            "final_net_profit": -61.1932544247,
            "total_filled_orders": 11,
            "total_completed_transfers": 0,
            "total_fees_paid": 59.9942123705,
        },
        TestScenario.NOISY_TREND: {
            "final_portfolio_value": 106174.5177130007,
            "final_roi": 0.0617451771,
            "final_net_profit": 6174.5177130007,
            "total_filled_orders": 11,
            "total_completed_transfers": 0,
            "total_fees_paid": 60.3001903378,
        },
    }

    return scenario_results[scenario]
