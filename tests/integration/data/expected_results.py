"""Hardcoded expected results per scenario.

"""

from .scenarios import TestScenario


def get_expected_results(scenario: TestScenario) -> dict:
    """Return expected results for the specified scenario.

    All values must be explicitly defined (see Key Concepts).
    For now, values are placeholders and should be replaced with actual
    expected results once they are determined through test runs or analysis.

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
            "final_portfolio_value": None,  # PLACEHOLDER
            "final_roi": None,  # PLACEHOLDER
            "final_net_profit": None,  # PLACEHOLDER
            "total_filled_orders": None,  # PLACEHOLDER
            "total_completed_transfers": None,  # PLACEHOLDER
            "total_fees_paid": None,  # PLACEHOLDER
        },
        TestScenario.DOWNTREND: {
            "final_portfolio_value": None,  # PLACEHOLDER
            "final_roi": None,  # PLACEHOLDER
            "final_net_profit": None,  # PLACEHOLDER
            "total_filled_orders": None,  # PLACEHOLDER
            "total_completed_transfers": None,  # PLACEHOLDER
            "total_fees_paid": None,  # PLACEHOLDER
        },
        TestScenario.FLAT_TREND: {
            "final_portfolio_value": None,  # PLACEHOLDER
            "final_roi": None,  # PLACEHOLDER
            "final_net_profit": None,  # PLACEHOLDER
            "total_filled_orders": None,  # PLACEHOLDER
            "total_completed_transfers": None,  # PLACEHOLDER
            "total_fees_paid": None,  # PLACEHOLDER
        },
        TestScenario.NOISY_TREND: {
            "final_portfolio_value": None,  # PLACEHOLDER
            "final_roi": None,  # PLACEHOLDER
            "final_net_profit": None,  # PLACEHOLDER
            "total_filled_orders": None,  # PLACEHOLDER
            "total_completed_transfers": None,  # PLACEHOLDER
            "total_fees_paid": None,  # PLACEHOLDER
        },
    }

    return scenario_results[scenario]
