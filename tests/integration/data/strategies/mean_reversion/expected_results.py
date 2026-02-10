"""Hardcoded expected results per scenario for the MeanReversionStrategy.

Expected values are placeholders (None) until determined through test runs.
The test skips assertions when expected values are None.
"""

from tests.integration.data.scenarios import TestScenario


def get_expected_results(scenario: TestScenario) -> dict:
    """Return expected results for the specified scenario.

    Args:
        scenario: The test scenario to get expected results for.

    Returns:
        Dictionary containing expected metrics (None = skip assertion).

    """
    scenario_results = {
        TestScenario.UPTREND: {
            "final_portfolio_value": None,
            "final_roi": None,
            "final_net_profit": None,
            "total_filled_orders": None,
            "total_completed_transfers": None,
            "total_fees_paid": None,
        },
        TestScenario.DOWNTREND: {
            "final_portfolio_value": None,
            "final_roi": None,
            "final_net_profit": None,
            "total_filled_orders": None,
            "total_completed_transfers": None,
            "total_fees_paid": None,
        },
        TestScenario.FLAT_TREND: {
            "final_portfolio_value": None,
            "final_roi": None,
            "final_net_profit": None,
            "total_filled_orders": None,
            "total_completed_transfers": None,
            "total_fees_paid": None,
        },
        TestScenario.NOISY_TREND: {
            "final_portfolio_value": None,
            "final_roi": None,
            "final_net_profit": None,
            "total_filled_orders": None,
            "total_completed_transfers": None,
            "total_fees_paid": None,
        },
    }

    return scenario_results[scenario]
