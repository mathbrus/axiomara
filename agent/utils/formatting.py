from typing import Dict, Any


def format_metrics(metrics: Dict[str, Any]) -> str:
    """Format metrics dictionary into a readable string.

    Args:
    ----
        metrics: Dictionary containing performance and operations metrics

    Returns:
    -------
        Formatted string representation of metrics

    """
    formatted_parts = []

    if "performance" in metrics:
        formatted_parts.append("### Performance Metrics")
        for perf in metrics["performance"]:
            formatted_parts.append(f"- ROI: {perf.get('roi', 'N/A')}")
            formatted_parts.append(f"- Net Profit: {perf.get('net_profit', 'N/A')}")
            formatted_parts.append(
                f"- Portfolio Value: {perf.get('portfolio_value', 'N/A')}"
            )

    if "operations" in metrics:
        formatted_parts.append("### Operations Metrics")
        for ops in metrics["operations"]:
            formatted_parts.append(
                f"- Total Filled Orders: {ops.get('total_filled_orders', 'N/A')}"
            )
            formatted_parts.append(
                f"- Total Fees Paid: {ops.get('total_fees_paid', 'N/A')}"
            )

    return "\n".join(formatted_parts) if formatted_parts else str(metrics)

